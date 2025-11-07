"""
API Views for User authentication
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.utils import timezone
from .models import UserProfile
from .serializers import (
    UserRegistrationSerializer,
    UserProfileSerializer,
    LoginResponseSerializer
)
import logging

logger = logging.getLogger('sonicre.users')


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """
    User registration endpoint
    Creates new user and auto-creates profile via signal
    """
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        logger.info(f"New user registered: {user.username}")
        
        # Generate tokens
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)
        
        # Update profile with tokens
        profile = user.profile
        profile.update_tokens(access_token, refresh_token)
        profile.last_login_at = timezone.now()
        profile.save()
        
        return Response({
            'access': access_token,
            'refresh': refresh_token,
            'user': UserProfileSerializer(profile).data
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """
    User login endpoint
    Returns JWT tokens and user profile
    Invalidates previous tokens
    """
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response({
            'error': 'Username and password required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    user = authenticate(username=username, password=password)
    
    if user is None:
        return Response({
            'error': 'Invalid credentials'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    # Generate new tokens
    refresh = RefreshToken.for_user(user)
    access_token = str(refresh.access_token)
    refresh_token = str(refresh)
    
    # Update profile (invalidates old tokens)
    profile = user.profile
    profile.update_tokens(access_token, refresh_token)
    profile.last_login_at = timezone.now()
    profile.save()
    
    logger.info(f"User logged in: {user.username}")
    
    return Response({
        'access': access_token,
        'refresh': refresh_token,
        'user': UserProfileSerializer(profile).data
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    """
    User logout endpoint
    Clears JWT tokens from profile
    """
    profile = request.user.profile
    profile.clear_tokens()
    
    logger.info(f"User logged out: {request.user.username}")
    
    return Response({
        'message': 'Logged out successfully'
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile(request):
    """
    Get current user profile
    """
    profile = request.user.profile
    return Response(UserProfileSerializer(profile).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def quota_status(request):
    """
    Get current quota status
    """
    profile = request.user.profile
    
    return Response({
        'is_unlimited': profile.is_unlimited,
        'max_quota': profile.max_quota,
        'used_quota': profile.used_quota,
        'remaining': 'unlimited' if profile.is_unlimited else profile.max_quota - profile.used_quota,
        'has_quota': profile.has_quota_available()
    })
