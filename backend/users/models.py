"""
User Profile Model
Extends Django's built-in User with quota and JWT token management
"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

User = get_user_model()


class UserProfile(models.Model):
    """
    Extended user profile with quota tracking and JWT token management
    One-to-one relationship with Django's User model
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    
    # Quota Management
    is_unlimited = models.BooleanField(
        default=False,
        help_text="User is exempt from quota limits"
    )
    max_quota = models.IntegerField(
        default=100,
        help_text="Maximum usage quota (ignored if unlimited)"
    )
    used_quota = models.IntegerField(
        default=0,
        help_text="Current quota consumed"
    )
    
    # JWT Token Storage (single active session)
    jwt_token = models.TextField(
        blank=True,
        help_text="Current active access token"
    )
    refresh_token = models.TextField(
        blank=True,
        help_text="Current active refresh token"
    )
    
    # Timestamps
    last_login_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_profiles'
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
    
    def __str__(self):
        return f"{self.user.username} - Quota: {self.used_quota}/{self.max_quota}"
    
    def has_quota_available(self, amount=1):
        """
        Check if user has enough quota available
        Unlimited users always have quota
        """
        if self.is_unlimited:
            return True
        return (self.used_quota + amount) <= self.max_quota
    
    def consume_quota(self, amount=1):
        """
        Consume quota (only for non-unlimited users)
        Raises ValidationError if quota exceeded
        """
        if self.is_unlimited:
            # Still track usage for unlimited users (audit)
            self.used_quota += amount
            self.save(update_fields=['used_quota', 'updated_at'])
            return
        
        if not self.has_quota_available(amount):
            raise ValidationError(
                f"Quota exceeded. Used: {self.used_quota}, Max: {self.max_quota}"
            )
        
        self.used_quota += amount
        self.save(update_fields=['used_quota', 'updated_at'])
    
    def clear_tokens(self):
        """Clear JWT tokens (on logout)"""
        self.jwt_token = ''
        self.refresh_token = ''
        self.save(update_fields=['jwt_token', 'refresh_token', 'updated_at'])
    
    def update_tokens(self, access_token, refresh_token):
        """Update JWT tokens (on login)"""
        self.jwt_token = access_token
        self.refresh_token = refresh_token
        self.save(update_fields=['jwt_token', 'refresh_token', 'updated_at'])
