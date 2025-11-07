"""
System Configuration Model
Singleton model for global system settings
"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.cache import cache
from fernet_fields import EncryptedCharField

User = get_user_model()


class SystemConfig(models.Model):
    """
    Singleton configuration model for Sonicre
    Only one record should exist in the database
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # User Defaults
    default_unlimited = models.BooleanField(
        default=False,
        help_text="Whether new users start with unlimited privileges"
    )
    default_quota_max = models.IntegerField(
        default=100,
        help_text="Default maximum quota for new users"
    )
    
    # JWT Configuration
    jwt_access_ttl_minutes = models.IntegerField(
        default=60,
        help_text="Access token lifetime in minutes (minimum 5)"
    )
    jwt_refresh_ttl_days = models.IntegerField(
        default=7,
        help_text="Refresh token lifetime in days (minimum 1)"
    )
    
    # API Keys (encrypted)
    musicapi_api_key = EncryptedCharField(
        max_length=500,
        blank=True,
        help_text="Encrypted Music Generation API key"
    )
    
    # Rate Limiting
    rate_limit_per_minute = models.IntegerField(
        default=0,
        help_text="Global rate limit per minute (0 = unlimited)"
    )
    
    # Audit Fields
    updated_by_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='config_updates'
    )
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'system_config'
        verbose_name = 'System Configuration'
        verbose_name_plural = 'System Configuration'
    
    def __str__(self):
        return f"System Config (Updated: {self.updated_at})"
    
    def save(self, *args, **kwargs):
        """
        Enforce singleton pattern and validate fields
        """
        # Validation
        if self.jwt_access_ttl_minutes < 5:
            raise ValidationError("JWT access token TTL must be at least 5 minutes")
        if self.jwt_refresh_ttl_days < 1:
            raise ValidationError("JWT refresh token TTL must be at least 1 day")
        if self.default_quota_max < 0:
            raise ValidationError("Default quota max cannot be negative")
        
        # Enforce singleton
        if not self.pk and SystemConfig.objects.exists():
            raise ValidationError("Only one SystemConfig instance is allowed")
        
        super().save(*args, **kwargs)
        
        # Clear cache to force reload
        cache.delete('system_config_singleton')
    
    @classmethod
    def get_config(cls):
        """
        Get the singleton SystemConfig instance (cached)
        Raises SystemConfigMissingError if not found
        """
        from sonicre.exceptions import SystemConfigMissingError
        
        config = cache.get('system_config_singleton')
        if config is None:
            try:
                config = cls.objects.first()
                if config is None:
                    raise SystemConfigMissingError(
                        "SystemConfig not initialized. Please create one via admin panel."
                    )
                cache.set('system_config_singleton', config, timeout=300)  # 5 minutes
            except cls.DoesNotExist:
                raise SystemConfigMissingError(
                    "SystemConfig not initialized. Please create one via admin panel."
                )
        return config
