"""
URL Configuration for Music Generation
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'sessions', views.MusicGenSessionViewSet, basename='session')

app_name = 'musicgen'

urlpatterns = [
    path('', include(router.urls)),
    path('create/', views.create_session, name='create_session'),
    path('status/<uuid:session_id>/', views.session_status, name='session_status'),
    path('history/', views.user_history, name='user_history'),
]
