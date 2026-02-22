from django.apps import AppConfig


class OpportunitiesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ivy_intelligence.apps.opportunities'
    label = 'opportunities'
    verbose_name = 'Opportunities'

    def ready(self):
        """
        Start the background scheduler when Django is ready.
        The scheduler continuously monitors Ivy League websites
        and extracts new opportunities automatically.
        """
        import os
        # Only start scheduler in the main process, not in management commands
        if os.environ.get('RUN_MAIN') or os.environ.get('DJANGO_RUN_SCHEDULER', 'false') == 'true':
            from ivy_intelligence.apps.opportunities.scheduler import start_scheduler
            start_scheduler()
