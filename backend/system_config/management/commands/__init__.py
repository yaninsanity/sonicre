"""
Management command to initialize system configuration
"""
from django.core.management.base import BaseCommand
from system_config.models import SystemConfig


class Command(BaseCommand):
    help = 'Initialize SystemConfig with default values'
    
    def handle(self, *args, **kwargs):
        if SystemConfig.objects.exists():
            self.stdout.write(
                self.style.WARNING('SystemConfig already exists. Skipping.')
            )
            config = SystemConfig.objects.first()
            self.stdout.write(f'Current config: {config}')
            return
        
        config = SystemConfig.objects.create(
            default_unlimited=False,
            default_quota_max=100,
            jwt_access_ttl_minutes=60,
            jwt_refresh_ttl_days=7,
            musicapi_api_key='',  # Must be set via admin
            rate_limit_per_minute=0
        )
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created SystemConfig: {config.id}')
        )
        self.stdout.write(
            self.style.WARNING('⚠️  Remember to set musicapi_api_key via admin panel!')
        )
