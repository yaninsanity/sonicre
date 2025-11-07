"""
Serializers for Learning Materials
"""
from rest_framework import serializers
from .models import LearningCategory, LearningMaterial, UserMaterialProgress


class LearningCategorySerializer(serializers.ModelSerializer):
    """Serializer for learning categories"""
    material_count = serializers.IntegerField(source='materials.count', read_only=True)
    
    class Meta:
        model = LearningCategory
        fields = ['id', 'name', 'description', 'icon', 'material_count']


class LearningMaterialSerializer(serializers.ModelSerializer):
    """Serializer for learning materials"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    difficulty_display = serializers.CharField(source='get_difficulty_level_display', read_only=True)
    
    class Meta:
        model = LearningMaterial
        fields = [
            'id',
            'category',
            'category_name',
            'title',
            'content_type',
            'content',
            'summary',
            'difficulty_level',
            'difficulty_display',
            'order',
            'created_at',
        ]


class UserMaterialProgressSerializer(serializers.ModelSerializer):
    """Serializer for user progress"""
    material = LearningMaterialSerializer(read_only=True)
    material_id = serializers.UUIDField(write_only=True)
    
    class Meta:
        model = UserMaterialProgress
        fields = [
            'id',
            'material',
            'material_id',
            'is_completed',
            'completion_date',
            'notes',
            'created_at',
        ]
