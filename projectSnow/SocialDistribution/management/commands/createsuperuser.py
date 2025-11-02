"""
Custom createsuperuser command to prevent creating multiple superusers.
Only u7002 can be a superuser in both production and dev environments.
"""
from django.core.management.base import CommandError
from django.contrib.auth.management.commands import createsuperuser as BaseCreatesuperuser


class Command(BaseCreatesuperuser.Command):
    """
    Override createsuperuser to prevent creating multiple superusers.
    """
    
    def handle(self, *args, **options):
        """Override to check if superuser creation is allowed"""
        from django.contrib.auth.models import User
        
        # Always check if u7002 already exists as superuser first
        try:
            existing_superuser = User.objects.get(username='u7002', is_superuser=True)
            # If --username is not u7002, deny
            if 'username' in options and options.get('username'):
                if options['username'] != 'u7002':
                    raise CommandError(
                        'Error: Only "u7002" can be a superuser. '
                        'Superuser "u7002" already exists. '
                        'Only one superuser is allowed per system.'
                    )
            else:
                raise CommandError(
                    'Error: Superuser "u7002" already exists. '
                    'Only one superuser is allowed per system.'
                )
        except User.DoesNotExist:
            # u7002 doesn't exist yet
            if 'username' in options and options.get('username'):
                if options['username'] != 'u7002':
                    raise CommandError(
                        'Error: Only "u7002" can be created as a superuser. '
                        'Please use: python manage.py createsuperuser --username u7002'
                    )
        
        # Call the parent command
        super().handle(*args, **options)
    
    def _create_user(self, username, email, password, database):
        from django.contrib.auth.models import User
        
        # Check if trying to create a different superuser than u7002
        if username != 'u7002':
            raise CommandError(
                f'Error: Cannot create superuser "{username}". '
                'Only "u7002" can be a superuser. '
                'Only one superuser is allowed per system.'
            )
        
        # Check if u7002 already exists as superuser
        try:
            existing_superuser = User.objects.using(database).get(username='u7002', is_superuser=True)
            raise CommandError(
                'Error: Superuser "u7002" already exists. '
                'Only one superuser is allowed per system.'
            )
        except User.DoesNotExist:
            pass
        
        # Call parent to create the user
        return super()._create_user(username, email, password, database)

