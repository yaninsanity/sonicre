"""
Music Generation Models
Manages music sessions with learning material recommendations
"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model
from learning_material.models import LearningMaterial

User = get_user_model()


class MusicGenSession(models.Model):
    """
    Music generation session with learning material recommendations
    Replaces mentor feedback with static educational content
    """
    STATUS_CHOICES = [
        ('QUEUED', 'Queued'),
        ('RUNNING', 'Running'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='music_sessions'
    )
    
    # Audio paths
    input_path = models.CharField(
        max_length=500,
        help_text="Local path to uploaded audio"
    )
    output_path = models.CharField(
        max_length=500,
        blank=True,
        help_text="Local path to generated audio"
    )
    
    # Music parameters
    genre = models.CharField(
        max_length=100,
        help_text="Music genre for learning material matching"
    )
    user_prompt = models.TextField(
        help_text="User's creative instruction"
    )
    system_prompt = models.TextField(
        blank=True,
        help_text="System-level prompt from config"
    )
    
    # MusicAPI interaction
    music_api_endpoint = models.CharField(
        max_length=200,
        help_text="API endpoint used"
    )
    music_api_payload = models.JSONField(
        help_text="Payload sent to MusicAPI"
    )
    music_api_result = models.JSONField(
        null=True,
        blank=True,
        help_text="Raw API response"
    )
    
    # Duration & cost
    duration_in = models.FloatField(
        help_text="Input audio duration (seconds)"
    )
    duration_out = models.FloatField(
        null=True,
        blank=True,
        help_text="Output audio duration (seconds)"
    )
    cost_usd = models.DecimalField(
        max_digits=8,
        decimal_places=4,
        default=0,
        help_text="API cost in USD"
    )
    
    # Learning materials (replaces mentor_feedback)
    recommended_materials = models.ManyToManyField(
        LearningMaterial,
        related_name='sessions',
        blank=True,
        help_text="Auto-assigned learning materials"
    )
    
    # Status & retry
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='QUEUED'
    )
    retry_count = models.IntegerField(
        default=0,
        help_text="Number of retry attempts"
    )
    error_message = models.TextField(
        blank=True,
        help_text="Error details if failed"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'musicgen_sessions'
        ordering = ['-created_at']
        verbose_name = 'Music Generation Session'
        verbose_name_plural = 'Music Generation Sessions'
    
    def __str__(self):
        return f"{self.user.username} - {self.genre} - {self.status}"
    
    def assign_learning_materials(self):
        """
        Auto-assign learning materials based on genre
        """
        from learning_material.models import LearningCategory
        
        try:
            category = LearningCategory.objects.get(name__iexact=self.genre)
        except LearningCategory.DoesNotExist:
            # Try to find a "General" category
            try:
                category = LearningCategory.objects.get(name__iexact='General')
            except LearningCategory.DoesNotExist:
                # No materials to assign
                return
        
        # Get top 5 materials for this genre
        materials = LearningMaterial.objects.filter(
            category=category,
            is_active=True
        ).order_by('order', 'difficulty_level')[:5]
        
        self.recommended_materials.set(materials)
