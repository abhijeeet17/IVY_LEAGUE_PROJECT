"""
Real-Time Opportunity Extraction Module
=========================================
This is the core scraping engine that:
  1. Monitors Ivy League university websites
  2. Detects new or updated opportunities
  3. Parses and stores them in the database
  4. Classifies each opportunity using the AI Domain Classifier
  5. Triggers alerts for matching student profiles

Supported extraction methods:
  - HTML scraping (BeautifulSoup)
  - RSS/Atom feed parsing
  - Change detection via content hashing

Usage:
    from ivy_intelligence.apps.opportunities.scraper import IvyLeagueScraper
    scraper = IvyLeagueScraper()
    scraper.run_full_scrape()
"""

import hashlib
import logging
import re
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlparse

from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)


# ── Opportunity type keyword detection ───────────────────────────────────────
TYPE_KEYWORDS = {
    'HACKATHON':    ['hackathon', 'hack day', 'code sprint', 'coding challenge'],
    'SCHOLARSHIP':  ['scholarship', 'bursary', 'grant', 'financial aid', 'fellowship award'],
    'FELLOWSHIP':   ['fellowship', 'fellow', 'fellow program'],
    'RESEARCH':     ['research internship', 'undergraduate research', 'urop', 'summer research',
                     'research opportunity', 'research position', 'research assistant'],
    'CONFERENCE':   ['conference', 'symposium', 'summit', 'colloquium', 'workshop conference'],
    'WORKSHOP':     ['workshop', 'bootcamp', 'training program', 'short course', 'seminar'],
    'COMPETITION':  ['competition', 'contest', 'prize', 'award', 'challenge', 'olympiad'],
    'EXCHANGE':     ['exchange program', 'study abroad', 'international program'],
    'SEMINAR':      ['seminar', 'lecture series', 'talk', 'webinar'],
    'GRANT':        ['grant', 'funding', 'sponsorship'],
}

# Patterns that suggest a deadline
DEADLINE_PATTERNS = [
    r'deadline[:\s]+([A-Z][a-z]+ \d{1,2},?\s+\d{4})',
    r'apply by[:\s]+([A-Z][a-z]+ \d{1,2},?\s+\d{4})',
    r'applications? due[:\s]+([A-Z][a-z]+ \d{1,2},?\s+\d{4})',
    r'closes?[:\s]+([A-Z][a-z]+ \d{1,2},?\s+\d{4})',
    r'(\d{1,2}/\d{1,2}/\d{4})',
    r'(\d{4}-\d{2}-\d{2})',
]


class IvyLeagueScraper:
    """
    Main scraper class for extracting opportunities from Ivy League websites.
    
    Each scrape session:
      - Fetches the target URL
      - Parses HTML to extract opportunity cards, listings, links
      - Computes a content hash for deduplication
      - Classifies the domain using AI
      - Saves new/updated records to the database
      - Logs the result in ScraperLog
    """

    def __init__(self):
        self.sources = settings.IVY_LEAGUE_SOURCES
        self.session = self._create_session()
        try:
            from ivy_intelligence.apps.opportunities.classifier import get_classifier
            self.classifier = get_classifier()
        except Exception:
            self.classifier = None

    def _create_session(self):
        """Create a requests Session with appropriate headers."""
        try:
            import requests
            session = requests.Session()
            session.headers.update({
                'User-Agent': (
                    'Mozilla/5.0 (compatible; IvyOpportunityBot/1.0; '
                    '+https://ivy-intelligence.edu/bot)'
                ),
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'DNT': '1',
            })
            session.timeout = 15
            return session
        except ImportError:
            logger.error("requests library not installed. Install it: pip install requests")
            return None

    def run_full_scrape(self):
        """
        Run a complete scrape cycle across all configured Ivy League sources.
        Called by the scheduler every SCRAPER_INTERVAL_SECONDS.
        """
        logger.info("=" * 60)
        logger.info("Starting full Ivy League scrape cycle")
        logger.info("=" * 60)

        total_new = 0
        total_updated = 0

        for source in self.sources:
            try:
                new, updated = self.scrape_source(source)
                total_new += new
                total_updated += updated
                time.sleep(2)  # Polite delay between requests
            except Exception as e:
                logger.error("Error scraping %s: %s", source['university'], e)

        logger.info(
            "Scrape complete. New: %d | Updated: %d",
            total_new, total_updated
        )
        return total_new, total_updated

    def scrape_source(self, source: Dict) -> tuple:
        """
        Scrape a single university source.
        Returns (new_count, updated_count).
        """
        from ivy_intelligence.apps.opportunities.models import ScraperLog

        log = ScraperLog.objects.create(
            university_name=source['university'],
            url_scraped=source['opportunities_url'],
            status='RUNNING',
            started_at=timezone.now()
        )

        new_count = 0
        updated_count = 0

        try:
            # Try RSS first (more structured), then HTML
            opportunities = []

            if source.get('rss'):
                opportunities = self._scrape_rss(source)

            if not opportunities:
                opportunities = self._scrape_html(source)

            for opp_data in opportunities:
                opp_data['university_name'] = source['university']
                was_new, was_updated = self._save_opportunity(opp_data)
                if was_new:
                    new_count += 1
                elif was_updated:
                    updated_count += 1

            log.status = 'SUCCESS'
            log.opportunities_found = len(opportunities)
            log.new_opportunities = new_count
            log.updated_opportunities = updated_count

        except Exception as e:
            logger.error("Scrape failed for %s: %s", source['university'], e)
            log.status = 'FAILED'
            log.error_message = str(e)

        finally:
            log.finished_at = timezone.now()
            log.duration_seconds = (
                log.finished_at - log.started_at
            ).total_seconds()
            log.save()

        return new_count, updated_count

    def _scrape_rss(self, source: Dict) -> List[Dict]:
        """
        Parse an RSS/Atom feed to extract opportunities.
        RSS feeds are well-structured and preferred over raw HTML.
        """
        if not self.session:
            return []

        opportunities = []
        rss_url = source['rss']

        try:
            response = self.session.get(rss_url, timeout=15)
            response.raise_for_status()

            try:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(response.content, 'xml')
            except ImportError:
                try:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(response.content, 'html.parser')
                except ImportError:
                    logger.error("BeautifulSoup4 not installed.")
                    return []

            items = soup.find_all('item') or soup.find_all('entry')

            for item in items[:20]:  # Cap at 20 per source per cycle
                title = self._get_tag_text(item, ['title'])
                description = self._get_tag_text(item, ['description', 'summary', 'content'])
                link = self._get_tag_text(item, ['link', 'guid'])
                pub_date = self._get_tag_text(item, ['pubDate', 'published', 'updated'])

                if not title or len(title) < 5:
                    continue

                # Filter for opportunity-related content
                combined = f"{title} {description}".lower()
                if not self._is_opportunity(combined):
                    continue

                opp = {
                    'title': title.strip()[:500],
                    'description': self._clean_html(description)[:3000],
                    'source_url': link or rss_url,
                    'source_page': rss_url,
                    'opportunity_type': self._detect_type(combined),
                    'deadline': self._extract_deadline(combined),
                    'application_url': link or '',
                }
                opportunities.append(opp)

        except Exception as e:
            logger.warning("RSS scrape error for %s: %s", source['university'], e)

        return opportunities

    def _scrape_html(self, source: Dict) -> List[Dict]:
        """
        Scrape raw HTML from the university opportunities page.
        Looks for common patterns: cards, list items, tables.
        """
        if not self.session:
            return []

        opportunities = []
        url = source['opportunities_url']

        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()

            try:
                from bs4 import BeautifulSoup
            except ImportError:
                logger.error("BeautifulSoup4 not installed.")
                return []

            soup = BeautifulSoup(response.text, 'html.parser')

            # Remove navigation, footer, scripts
            for tag in soup(['nav', 'footer', 'script', 'style', 'header']):
                tag.decompose()

            # Strategy 1: Look for cards / listings
            cards = (
                soup.find_all(class_=re.compile(r'opport|listing|card|item|result', re.I))
                or soup.find_all(['article', 'li', 'div'], limit=50)
            )

            for card in cards[:30]:
                title_tag = (
                    card.find(['h1', 'h2', 'h3', 'h4'])
                    or card.find(class_=re.compile(r'title|heading|name', re.I))
                )
                if not title_tag:
                    continue

                title = title_tag.get_text(strip=True)
                if len(title) < 8 or len(title) > 300:
                    continue

                description = card.get_text(separator=' ', strip=True)
                if len(description) < 30:
                    continue

                link_tag = card.find('a', href=True)
                link = ''
                if link_tag:
                    href = link_tag['href']
                    link = urljoin(url, href)

                combined = f"{title} {description}".lower()
                if not self._is_opportunity(combined):
                    continue

                opp = {
                    'title': title[:500],
                    'description': description[:3000],
                    'source_url': link or url,
                    'source_page': url,
                    'opportunity_type': self._detect_type(combined),
                    'deadline': self._extract_deadline(combined),
                    'application_url': link or '',
                }
                opportunities.append(opp)

        except Exception as e:
            logger.warning("HTML scrape error for %s: %s", url, e)

        return opportunities

    def _is_opportunity(self, text: str) -> bool:
        """
        Heuristic filter: does this text actually describe an opportunity?
        Avoids saving unrelated news articles or navigation items.
        """
        opportunity_signals = [
            'internship', 'scholarship', 'fellowship', 'hackathon',
            'workshop', 'conference', 'research', 'apply', 'application',
            'deadline', 'opportunity', 'program', 'competition', 'grant',
            'seminar', 'summer', 'funded', 'stipend', 'undergraduate',
            'graduate', 'phd', 'postdoc',
        ]
        return any(signal in text for signal in opportunity_signals)

    def _detect_type(self, text: str) -> str:
        """Detect the opportunity type from text."""
        for type_code, keywords in TYPE_KEYWORDS.items():
            if any(kw in text for kw in keywords):
                return type_code
        return 'OTHER'

    def _extract_deadline(self, text: str) -> Optional[datetime.date]:
        """
        Try to extract a deadline date from text using multiple patterns.
        """
        for pattern in DEADLINE_PATTERNS:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                date_str = match.group(1)
                for fmt in ['%B %d, %Y', '%B %d %Y', '%m/%d/%Y', '%Y-%m-%d']:
                    try:
                        return datetime.strptime(date_str.strip(), fmt).date()
                    except ValueError:
                        continue
        return None

    def _compute_hash(self, title: str, url: str) -> str:
        """
        Compute SHA-256 hash for deduplication.
        Based on title + source URL so we detect same opportunity from different paths.
        """
        content = f"{title.lower().strip()}|{url}"
        return hashlib.sha256(content.encode('utf-8')).hexdigest()

    def _classify(self, title: str, description: str) -> tuple:
        """Classify the opportunity using the AI classifier."""
        if self.classifier:
            text = f"{title} {description}"
            return self.classifier.classify(text)
        return 'OTH', 0.0

    def _save_opportunity(self, data: Dict) -> tuple:
        """
        Save or update an opportunity in the database.
        Returns (is_new, is_updated).
        """
        from ivy_intelligence.apps.opportunities.models import Opportunity, University

        title = data.get('title', '').strip()
        source_url = data.get('source_url', '').strip()

        if not title or not source_url:
            return False, False

        content_hash = self._compute_hash(title, source_url)

        # AI classification
        domain, confidence = self._classify(title, data.get('description', ''))

        # Get or create University
        university_obj = None
        if data.get('university_name'):
            university_obj, _ = University.objects.get_or_create(
                name=data['university_name'],
                defaults={'website': data.get('source_page', '')}
            )

        # Build defaults
        defaults = {
            'title': title,
            'description': data.get('description', ''),
            'university': university_obj,
            'university_name': data.get('university_name', ''),
            'domain': domain,
            'domain_confidence': confidence,
            'opportunity_type': data.get('opportunity_type', 'OTHER'),
            'source_page': data.get('source_page', ''),
            'application_url': data.get('application_url', ''),
            'deadline': data.get('deadline'),
            'last_checked': timezone.now(),
        }

        obj, created = Opportunity.objects.get_or_create(
            content_hash=content_hash,
            defaults={'source_url': source_url, **defaults}
        )

        if not created:
            # Update fields that might have changed
            for field, value in defaults.items():
                setattr(obj, field, value)
            obj.save(update_fields=list(defaults.keys()) + ['last_checked'])

        return created, not created

    @staticmethod
    def _get_tag_text(tag, names: List[str]) -> str:
        """Try multiple tag names and return the first match's text."""
        for name in names:
            found = tag.find(name)
            if found:
                return found.get_text(strip=True)
        return ''

    @staticmethod
    def _clean_html(html: str) -> str:
        """Strip HTML tags and clean whitespace."""
        clean = re.sub(r'<[^>]+>', ' ', html)
        clean = re.sub(r'\s+', ' ', clean)
        return clean.strip()


def run_scraper():
    """Entry point called by the scheduler."""
    logger.info("Scheduler triggered: running IvyLeagueScraper")
    scraper = IvyLeagueScraper()
    scraper.run_full_scrape()
