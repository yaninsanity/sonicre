"""
Admin interface for Users
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model
from .models import UserProfile

User = get_user_model()


class UserProfileInline(admin.StackedInline):
    """Inline profile in User admin"""
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fields = ['is_unlimited', 'max_quota', 'used_quota', 'last_login_at']
    readonly_fields = ['last_login_at']


class UserAdmin(BaseUserAdmin):
    """Extended User admin with profile inline"""
    inlines = (UserProfileInline,)


# Re-register User with extended admin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin for UserProfile"""
    list_display = [
        'user',
        'is_unlimited',
        'used_quota',
        'max_quota',
        'quota_percentage',
        'last_login_at',
    ]
    list_filter = ['is_unlimited', 'created_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['id', 'created_at', 'updated_at', 'jwt_token', 'refresh_token']
    
    fieldsets = (
        ('User', {
            'fields': ('user',),
        }),
        ('Quota', {
            'fields': ('is_unlimited', 'max_quota', 'used_quota'),
        }),
        ('Tokens', {
            'fields': ('jwt_token', 'refresh_token'),
            'classes': ('collapse',),
        }),
        ('Timestamps', {
            'fields': ('last_login_at', 'created_at', 'updated_at'),
        }),
    )
    
    def quota_percentage(self, obj):
        """Display quota usage percentage"""
        if obj.is_unlimited:
            return 'Unlimited'
        if obj.max_quota == 0:
            return '0%'
        percentage = (obj.used_quota / obj.max_quota) * 100
        return f"{percentage:.1f}%"
    
    quota_percentage.short_description = 'Quota %'
