from django.apps import AppConfig
from django.conf import settings
import os


class SocialdistributionConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'SocialDistribution'
    
    def ready(self):
        """Enforce single superuser rule on app startup"""
        # Skip during migrations and tests to avoid errors
        if os.environ.get('SKIP_SUPERUSER_CHECK') == '1':
            return
        
        # Only run if database is ready (not during migrations)
        if self._is_database_ready():
            try:
                self._enforce_single_superuser()
            except Exception:
                # Silently fail if database is not ready or during migrations
                pass
    
    def _is_database_ready(self):
        """Check if database is ready"""
        from django.db import connection
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            return True
        except Exception:
            return False
    
    def _enforce_single_superuser(self):
        """Ensure only u7002 is a superuser"""
        from django.contrib.auth.models import User
        
        # Get all superusers
        all_superusers = User.objects.filter(is_superuser=True)
        
        for user in all_superusers:
            if user.username != 'u7002':
                # Remove superuser status
                user.is_superuser = False
                user.is_staff = False
                user.save(update_fields=['is_superuser', 'is_staff'])
        
        # Ensure u7002 exists and is superuser
        try:
            u7002 = User.objects.get(username='u7002')
            if not u7002.is_superuser:
                u7002.is_superuser = True
                u7002.is_staff = True
                u7002.save(update_fields=['is_superuser', 'is_staff'])
        except User.DoesNotExist:
            # u7002 doesn't exist yet, will be created through proper channels
            pass
