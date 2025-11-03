from django.apps import AppConfig


class SocialdistributionConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'SocialDistribution'
    
    def ready(self):
        """Import signals or other initialization code that doesn't access the database"""
        # NOTE: Database access during app initialization is discouraged
        # Any superuser enforcement should be done through management commands
        # or middleware, not in AppConfig.ready()
        pass
