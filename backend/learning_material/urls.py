"""
URL Configuration for Learning Materials
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'categories', views.LearningCategoryViewSet, basename='category')
router.register(r'materials', views.LearningMaterialViewSet, basename='material')

app_name = 'learning_material'

urlpatterns = [
    path('', include(router.urls)),
    path('progress/', views.user_progress, name='user_progress'),
    path('genre/<str:genre>/', views.materials_by_genre, name='materials_by_genre'),
]
