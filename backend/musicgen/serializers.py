"""
Serializers for Music Generation
"""
from rest_framework import serializers
from .models import MusicGenSession
from learning_material.serializers import LearningMaterialSerializer


class MusicGenSessionSerializer(serializers.ModelSerializer):
    """Serializer for music generation sessions"""
    username = serializers.CharField(source='user.username', read_only=True)
    recommended_materials = LearningMaterialSerializer(many=True, read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = MusicGenSession
        fields = [
            'id',
            'username',
            'genre',
            'user_prompt',
            'output_path',
            'duration_in',
            'duration_out',
            'cost_usd',
            'recommended_materials',
            'status',
            'status_display',
            'error_message',
            'created_at',
            'completed_at',
        ]
        read_only_fields = [
            'id',
            'username',
            'output_path',
            'duration_out',
            'cost_usd',
            'status',
            'error_message',
            'created_at',
            'completed_at',
        ]


class MusicGenCreateSerializer(serializers.Serializer):
    """Serializer for creating new music generation session"""
    genre = serializers.CharField(max_length=100)
    user_prompt = serializers.CharField()
    audio_file = serializers.FileField()
    
    def validate_audio_file(self, value):
        """Validate audio file format and size"""
        # Check file extension
        allowed_extensions = ['.wav', '.mp3', '.m4a', '.flac']
        import os
        ext = os.path.splitext(value.name)[1].lower()
        if ext not in allowed_extensions:
            raise serializers.ValidationError(
                f"Unsupported file format. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Check file size (max 50MB)
        max_size = 50 * 1024 * 1024  # 50MB
        if value.size > max_size:
            raise serializers.ValidationError(
                f"File too large. Maximum size: 50MB"
            )
        
        return value
