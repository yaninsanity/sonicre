"""
API Views for Learning Materials
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from .models import LearningCategory, LearningMaterial, UserMaterialProgress
from .serializers import (
    LearningCategorySerializer,
    LearningMaterialSerializer,
    UserMaterialProgressSerializer
)


class LearningCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only viewset for learning categories"""
    queryset = LearningCategory.objects.all()
    serializer_class = LearningCategorySerializer
    permission_classes = [IsAuthenticated]


class LearningMaterialViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only viewset for learning materials"""
    queryset = LearningMaterial.objects.filter(is_active=True)
    serializer_class = LearningMaterialSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['category', 'content_type', 'difficulty_level']
    search_fields = ['title', 'summary']
    ordering_fields = ['order', 'difficulty_level', 'created_at']
    ordering = ['order']


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def user_progress(request):
    """
    GET: List user's material progress
    POST: Mark material as completed
    """
    if request.method == 'GET':
        progress = UserMaterialProgress.objects.filter(user=request.user)
        serializer = UserMaterialProgressSerializer(progress, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        material_id = request.data.get('material_id')
        is_completed = request.data.get('is_completed', True)
        notes = request.data.get('notes', '')
        
        if not material_id:
            return Response({
                'error': 'material_id is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            material = LearningMaterial.objects.get(id=material_id)
        except LearningMaterial.DoesNotExist:
            return Response({
                'error': 'Material not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        progress, created = UserMaterialProgress.objects.get_or_create(
            user=request.user,
            material=material,
            defaults={'notes': notes}
        )
        
        progress.is_completed = is_completed
        progress.notes = notes
        if is_completed:
            progress.completion_date = timezone.now()
        progress.save()
        
        return Response(
            UserMaterialProgressSerializer(progress).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def materials_by_genre(request, genre):
    """
    Get learning materials for a specific genre
    """
    try:
        category = LearningCategory.objects.get(name__iexact=genre)
    except LearningCategory.DoesNotExist:
        # Return empty list if category not found
        return Response([])
    
    materials = LearningMaterial.objects.filter(
        category=category,
        is_active=True
    ).order_by('order', 'difficulty_level')[:5]  # Top 5 recommendations
    
    serializer = LearningMaterialSerializer(materials, many=True)
    return Response(serializer.data)
