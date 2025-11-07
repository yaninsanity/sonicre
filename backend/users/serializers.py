"""
Serializers for User authentication and profile
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import UserProfile

User = get_user_model()


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for UserProfile"""
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    quota_remaining = serializers.SerializerMethodField()
    
    class Meta:
        model = UserProfile
        fields = [
            'id',
            'username',
            'email',
            'is_unlimited',
            'max_quota',
            'used_quota',
            'quota_remaining',
            'last_login_at',
            'created_at',
        ]
        read_only_fields = ['id', 'username', 'email', 'used_quota', 'created_at']
    
    def get_quota_remaining(self, obj):
        if obj.is_unlimited:
            return 'unlimited'
        return obj.max_quota - obj.used_quota


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    password_confirm = serializers.CharField(write_only=True, style={'input_type': 'password'})
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm']
    
    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Passwords do not match")
        return data
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class LoginResponseSerializer(serializers.Serializer):
    """Serializer for login response"""
    access = serializers.CharField()
    refresh = serializers.CharField()
    user = UserProfileSerializer()
