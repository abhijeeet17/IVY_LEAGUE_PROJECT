import feedparser
from django.utils import timezone
from .models import IvyNews

IVY_RSS_FEEDS = {
    "Harvard University": "https://news.harvard.edu/gazette/feed/",
    "MIT": "https://news.mit.edu/rss/feed",
    "Princeton University": "https://www.princeton.edu/news/rss.xml",
    "Yale University": "https://news.yale.edu/rss.xml",
    "Columbia University": "https://news.columbia.edu/rss",
    "Cornell University": "https://news.cornell.edu/rss.xml",
    "Brown University": "https://www.brown.edu/news/rss",
    "Dartmouth College": "https://home.dartmouth.edu/rss.xml",
}

def fetch_ivy_news():
    for university, url in IVY_RSS_FEEDS.items():
        feed = feedparser.parse(url)

        for entry in feed.entries[:5]:
            if not IvyNews.objects.filter(title=entry.title).exists():
                IvyNews.objects.create(
                    university=university,
                    title=entry.title,
                    summary=entry.summary if 'summary' in entry else '',
                    link=entry.link,
                    published_at=timezone.now()
                )