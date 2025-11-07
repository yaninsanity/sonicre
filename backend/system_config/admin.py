"""
Admin interface for System Configuration
"""
from django.contrib import admin
from .models import SystemConfig


@admin.register(SystemConfig)
class SystemConfigAdmin(admin.ModelAdmin):
    """
    Admin interface for SystemConfig singleton
    """
    list_display = [
        'id',
        'default_unlimited',
        'default_quota_max',
        'jwt_access_ttl_minutes',
        'jwt_refresh_ttl_days',
        'rate_limit_per_minute',
        'updated_by_user',
        'updated_at',
    ]
    
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('User Defaults', {
            'fields': ('default_unlimited', 'default_quota_max'),
        }),
        ('JWT Configuration', {
            'fields': ('jwt_access_ttl_minutes', 'jwt_refresh_ttl_days'),
        }),
        ('API Keys', {
            'fields': ('musicapi_api_key',),
            'classes': ('collapse',),
        }),
        ('Rate Limiting', {
            'fields': ('rate_limit_per_minute',),
        }),
        ('Audit', {
            'fields': ('updated_by_user', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    
    def has_add_permission(self, request):
        """Only allow adding if no instance exists"""
        return not SystemConfig.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of SystemConfig"""
        return False
    
    def save_model(self, request, obj, form, change):
        """Auto-set updated_by_user"""
        obj.updated_by_user = request.user
        super().save_model(request, obj, form, change)
