from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import StudentViewSet, TaskViewSet, RankSheetViewSet
from .views import StudentViewSet, TaskViewSet, RankSheetViewSet, CourseViewSet
from .views import StudentViewSet, TaskViewSet, RankSheetViewSet, CourseViewSet, ai_chat

router = DefaultRouter()
router.register(r'students', StudentViewSet)
router.register(r'tasks', TaskViewSet)
router.register(r'ranksheets', RankSheetViewSet)
router.register(r'courses', CourseViewSet, basename='course')

urlpatterns = [
    path('ai-chat/', ai_chat, name='ai-chat'),
    path('', include(router.urls)),
]