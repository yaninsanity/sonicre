"""
API Views for Music Generation
"""
import os
import uuid
from rest_framework import status, viewsets
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.conf import settings
from django.core.exceptions import ValidationError
from .models import MusicGenSession
from .serializers import MusicGenSessionSerializer, MusicGenCreateSerializer
from .tasks import process_music_generation
from system_config.models import SystemConfig
import logging

logger = logging.getLogger('sonicre.musicgen')


class MusicGenSessionViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for music generation sessions"""
    serializer_class = MusicGenSessionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return MusicGenSession.objects.filter(user=self.request.user)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_session(request):
    """
    Create new music generation session
    Checks quota before dispatching task
    """
    serializer = MusicGenCreateSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    # Check quota
    profile = request.user.profile
    if not profile.has_quota_available():
        return Response({
            'error': 'Quota exceeded',
            'detail': f'Used: {profile.used_quota}/{profile.max_quota}'
        }, status=status.HTTP_402_PAYMENT_REQUIRED)
    
    # Get SystemConfig
    try:
        config = SystemConfig.get_config()
    except Exception as e:
        return Response({
            'error': 'System configuration missing',
            'detail': str(e)
        }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    
    # Save uploaded file
    audio_file = serializer.validated_data['audio_file']
    session_id = uuid.uuid4()
    user_dir = settings.MEDIA_ROOT / 'music_sessions' / str(request.user.id) / str(session_id)
    user_dir.mkdir(parents=True, exist_ok=True)
    
    input_path = user_dir / f'input{os.path.splitext(audio_file.name)[1]}'
    with open(input_path, 'wb+') as destination:
        for chunk in audio_file.chunks():
            destination.write(chunk)
    
    # Get audio duration (simplified)
    try:
        from mutagen import File as MutagenFile
        audio_info = MutagenFile(str(input_path))
        duration_in = audio_info.info.length if audio_info else 0
    except:
        duration_in = 0
    
    # Create session
    session = MusicGenSession.objects.create(
        id=session_id,
        user=request.user,
        input_path=str(input_path),
        output_path='',
        genre=serializer.validated_data['genre'],
        user_prompt=serializer.validated_data['user_prompt'],
        system_prompt='',  # TODO: Get from SystemConfig
        music_api_endpoint='https://musicapi.example.com/extend-music',  # TODO: Configure
        music_api_payload={
            'input_path': str(input_path),
            'genre': serializer.validated_data['genre'],
            'prompt': serializer.validated_data['user_prompt']
        },
        duration_in=duration_in,
        status='QUEUED'
    )
    
    logger.info(f"Created session {session.id} for user {request.user.username}")
    
    # Dispatch task (inline in Phase 1)
    process_music_generation.delay(str(session.id))
    
    return Response(
        MusicGenSessionSerializer(session).data,
        status=status.HTTP_201_CREATED
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def session_status(request, session_id):
    """
    Get status of a specific session
    """
    try:
        session = MusicGenSession.objects.get(id=session_id, user=request.user)
    except MusicGenSession.DoesNotExist:
        return Response({
            'error': 'Session not found'
        }, status=status.HTTP_404_NOT_FOUND)
    
    return Response(MusicGenSessionSerializer(session).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_history(request):
    """
    Get user's music generation history
    """
    sessions = MusicGenSession.objects.filter(user=request.user).order_by('-created_at')[:20]
    serializer = MusicGenSessionSerializer(sessions, many=True)
    return Response(serializer.data)
