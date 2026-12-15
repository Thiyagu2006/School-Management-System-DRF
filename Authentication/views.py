from rest_framework import generics, permissions
from rest_framework_simplejwt.views import TokenObtainPairView
from .models import User
from .serializers import (
    RegisterSerializer,
    UserProfileSerializer,
    CustomTokenObtainPairSerializer,
)
from Students.models import Student


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer):
        user = serializer.save()
        if getattr(user, 'role', '').lower() == 'student':
            raw_age = self.request.data.get('age')
            try:
                age = int(raw_age) if raw_age else 0
            except (ValueError, TypeError):
                age = 0
            grade = self.request.data.get('grade') or 'Not Set'

            Student.objects.get_or_create(
                name=user.username,
                defaults={
                    'email': user.email,
                    'age': age,
                    'grade': grade,
                }
            )


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [permissions.AllowAny]


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user