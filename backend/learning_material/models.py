"""
Learning Material Models
Static educational resources assigned by music genre
"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class LearningCategory(models.Model):
    """
    Music genre categories for learning materials
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="Music genre name (e.g., Rock, Jazz, Electronic)"
    )
    description = models.TextField(blank=True)
    icon = models.CharField(
        max_length=50,
        blank=True,
        help_text="UI icon identifier"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'learning_categories'
        ordering = ['name']
        verbose_name = 'Learning Category'
        verbose_name_plural = 'Learning Categories'
    
    def __str__(self):
        return self.name


class LearningMaterial(models.Model):
    """
    Static learning resources (text, video, PDF, links)
    """
    CONTENT_TYPE_CHOICES = [
        ('text', 'Text Tutorial'),
        ('video', 'Video Link'),
        ('pdf', 'PDF Document'),
        ('link', 'External Link'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(
        LearningCategory,
        on_delete=models.CASCADE,
        related_name='materials'
    )
    title = models.CharField(max_length=200)
    content_type = models.CharField(
        max_length=10,
        choices=CONTENT_TYPE_CHOICES
    )
    content = models.TextField(
        help_text="Tutorial content, URL, or file path"
    )
    summary = models.TextField(
        blank=True,
        help_text="Brief description"
    )
    difficulty_level = models.IntegerField(
        default=1,
        choices=[(1, 'Beginner'), (2, 'Intermediate'), (3, 'Advanced')],
        help_text="Difficulty level"
    )
    order = models.IntegerField(
        default=0,
        help_text="Display order within category"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this material is visible"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'learning_materials'
        ordering = ['category', 'order', 'difficulty_level']
        verbose_name = 'Learning Material'
        verbose_name_plural = 'Learning Materials'
    
    def __str__(self):
        return f"{self.category.name} - {self.title}"


class UserMaterialProgress(models.Model):
    """
    Tracks user progress through learning materials
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='material_progress'
    )
    material = models.ForeignKey(
        LearningMaterial,
        on_delete=models.CASCADE
    )
    is_completed = models.BooleanField(default=False)
    completion_date = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(
        blank=True,
        help_text="User notes on this material"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_material_progress'
        unique_together = ['user', 'material']
        verbose_name = 'User Material Progress'
        verbose_name_plural = 'User Material Progress'
    
    def __str__(self):
        status = '✓' if self.is_completed else '○'
        return f"{status} {self.user.username} - {self.material.title}"
