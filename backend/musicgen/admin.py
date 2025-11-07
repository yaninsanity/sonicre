"""
Admin interface for Music Generation
"""
from django.contrib import admin
from .models import MusicGenSession


@admin.register(MusicGenSession)
class MusicGenSessionAdmin(admin.ModelAdmin):
    """Admin for music generation sessions"""
    list_display = [
        'id',
        'user',
        'genre',
        'status',
        'cost_usd',
        'retry_count',
        'created_at',
        'completed_at',
    ]
    list_filter = ['status', 'genre', 'created_at']
    search_fields = ['user__username', 'genre', 'user_prompt']
    readonly_fields = [
        'id',
        'user',
        'input_path',
        'output_path',
        'music_api_result',
        'created_at',
        'completed_at',
    ]
    filter_horizontal = ['recommended_materials']
    
    fieldsets = (
        ('Session Info', {
            'fields': ('id', 'user', 'status', 'error_message'),
        }),
        ('Music Parameters', {
            'fields': ('genre', 'user_prompt', 'system_prompt'),
        }),
        ('Files', {
            'fields': ('input_path', 'output_path'),
        }),
        ('API Details', {
            'fields': ('music_api_endpoint', 'music_api_payload', 'music_api_result'),
            'classes': ('collapse',),
        }),
        ('Metrics', {
            'fields': ('duration_in', 'duration_out', 'cost_usd', 'retry_count'),
        }),
        ('Learning Materials', {
            'fields': ('recommended_materials',),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'completed_at'),
        }),
    )
    
    def has_add_permission(self, request):
        """Prevent manual creation"""
        return False
