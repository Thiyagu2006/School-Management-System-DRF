from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Book, BookIssue
from .serializer import BookSerializer, BookIssueSerializer
from Authentication.permissions import IsAdminOrTeacherOrReadOnly


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all().order_by('id')
    serializer_class = BookSerializer
    permission_classes = [IsAdminOrTeacherOrReadOnly]
    search_fields = ['title', 'author']
    ordering_fields = ['id', 'title', 'available_copies']


class BookIssueViewSet(viewsets.ModelViewSet):
    queryset = BookIssue.objects.all().order_by('-issued_date')
    serializer_class = BookIssueSerializer
    permission_classes = [IsAdminOrTeacherOrReadOnly]
    filterset_fields = ['student', 'book', 'is_returned']