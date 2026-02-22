"""
Background Scheduler for Real-Time Opportunity Monitoring
===========================================================
Uses APScheduler to run the web scraper at regular intervals
without requiring Celery/Redis for simple deployments.

For production, prefer Celery + Redis (see docs/celery_setup.md).

The scheduler:
  - Starts automatically when Django boots (via apps.py ready())
  - Runs the full scrape cycle every SCRAPER_INTERVAL_SECONDS
  - Logs next run time to console
  - Handles errors gracefully without crashing the server
"""

import logging
from django.conf import settings

logger = logging.getLogger(__name__)

_scheduler = None


def start_scheduler():
    """Initialize and start the APScheduler background scheduler."""
    global _scheduler

    if _scheduler is not None and _scheduler.running:
        logger.info("Scheduler already running.")
        return

    try:
        from apscheduler.schedulers.background import BackgroundScheduler
        from apscheduler.triggers.interval import IntervalTrigger
        from apscheduler.events import EVENT_JOB_ERROR, EVENT_JOB_EXECUTED

        interval = getattr(settings, 'SCRAPER_INTERVAL_SECONDS', 3600)

        _scheduler = BackgroundScheduler(
            job_defaults={
                'coalesce': True,       # Merge missed executions into one
                'max_instances': 1,      # Only one scrape at a time
                'misfire_grace_time': 60 # Allow up to 60s delay
            }
        )

        # Register the scraper job
        _scheduler.add_job(
            func=_run_scraper_job,
            trigger=IntervalTrigger(seconds=interval),
            id='ivy_league_scraper',
            name='Ivy League Opportunity Scraper',
            replace_existing=True,
        )

        # Log job execution results
        def on_job_executed(event):
            if event.job_id == 'ivy_league_scraper':
                logger.info("Scraper job completed successfully.")

        def on_job_error(event):
            if event.job_id == 'ivy_league_scraper':
                logger.error("Scraper job failed: %s", event.exception)

        _scheduler.add_listener(on_job_executed, EVENT_JOB_EXECUTED)
        _scheduler.add_listener(on_job_error, EVENT_JOB_ERROR)

        _scheduler.start()
        logger.info(
            "Background scheduler started. Scraper will run every %d seconds.",
            interval
        )

    except ImportError:
        logger.warning(
            "APScheduler not installed. Background scraping disabled. "
            "Run: pip install apscheduler"
        )
    except Exception as e:
        logger.error("Failed to start scheduler: %s", e)


def _run_scraper_job():
    """Wrapper for the scraper job with error handling."""
    try:
        import django
        from ivy_intelligence.apps.opportunities.scraper import run_scraper
        run_scraper()
    except Exception as e:
        logger.error("Scraper job exception: %s", e, exc_info=True)


def stop_scheduler():
    """Gracefully stop the background scheduler."""
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("Background scheduler stopped.")


def get_scheduler_status():
    """Return current scheduler status as a dict (used in admin dashboard)."""
    if _scheduler is None:
        return {'running': False, 'jobs': []}

    jobs = []
    for job in _scheduler.get_jobs():
        jobs.append({
            'id': job.id,
            'name': job.name,
            'next_run': str(job.next_run_time) if job.next_run_time else 'N/A',
        })

    return {
        'running': _scheduler.running,
        'jobs': jobs,
    }
