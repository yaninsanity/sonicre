"""
Admin interface for Learning Materials
"""
from django.contrib import admin
from .models import LearningCategory, LearningMaterial, UserMaterialProgress


@admin.register(LearningCategory)
class LearningCategoryAdmin(admin.ModelAdmin):
    """Admin for learning categories"""
    list_display = ['name', 'icon', 'material_count', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    def material_count(self, obj):
        return obj.materials.count()
    material_count.short_description = 'Materials'


@admin.register(LearningMaterial)
class LearningMaterialAdmin(admin.ModelAdmin):
    """Admin for learning materials"""
    list_display = [
        'title',
        'category',
        'content_type',
        'difficulty_level',
        'order',
        'is_active',
        'created_at',
    ]
    list_filter = ['category', 'content_type', 'difficulty_level', 'is_active']
    search_fields = ['title', 'content', 'summary']
    list_editable = ['order', 'is_active']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('category', 'title', 'content_type'),
        }),
        ('Content', {
            'fields': ('content', 'summary'),
        }),
        ('Settings', {
            'fields': ('difficulty_level', 'order', 'is_active'),
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(UserMaterialProgress)
class UserMaterialProgressAdmin(admin.ModelAdmin):
    """Admin for user progress tracking"""
    list_display = [
        'user',
        'material',
        'is_completed',
        'completion_date',
        'created_at',
    ]
    list_filter = ['is_completed', 'material__category']
    search_fields = ['user__username', 'material__title']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Progress', {
            'fields': ('user', 'material', 'is_completed', 'completion_date'),
        }),
        ('Notes', {
            'fields': ('notes',),
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
