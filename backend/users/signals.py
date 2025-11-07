"""
Django signals for User Profile
Handles auto-creation on first login and audit logging
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from django.utils import timezone
from system_config.models import SystemConfig
from sonicre.exceptions import SystemConfigMissingError
import logging

User = get_user_model()
logger = logging.getLogger('sonicre.users')


@receiver(post_save, sender=User)
def create_user_profile_on_first_login(sender, instance, created, **kwargs):
    """
    Auto-create UserProfile when a new User is created
    Initialize with SystemConfig defaults
    """
    from .models import UserProfile
    
    if created:
        try:
            config = SystemConfig.get_config()
        except SystemConfigMissingError:
            logger.error(f"Cannot create profile for {instance.username}: SystemConfig missing")
            # In production, this should raise an error
            # For development, use fallback defaults
            config = None
        
        if config:
            UserProfile.objects.create(
                user=instance,
                is_unlimited=config.default_unlimited,
                max_quota=config.default_quota_max,
                used_quota=0,
                last_login_at=timezone.now()
            )
            logger.info(f"Created profile for user: {instance.username}")
        else:
            # Fallback for development
            UserProfile.objects.create(
                user=instance,
                is_unlimited=False,
                max_quota=100,
                used_quota=0,
                last_login_at=timezone.now()
            )
            logger.warning(f"Created profile with fallback defaults for: {instance.username}")
