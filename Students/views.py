from decouple import config
from django.db.models import Q
from google import genai
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from Authentication.permissions import IsAdminOrTeacherOrReadOnly
from Library.models import Book
from .models import Student, Task, RankSheet
from .serializers import StudentSerializer, TaskSerializer, RankSheetSerializer
from .models import Student, Task, RankSheet, Course
from .serializers import StudentSerializer, TaskSerializer, RankSheetSerializer, CourseSerializer
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action, api_view, permission_classes, throttle_classes
from rest_framework.throttling import UserRateThrottle


class AIRateThrottle(UserRateThrottle):
    scope = 'ai'


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all().order_by('id')
    serializer_class = StudentSerializer
    permission_classes = [IsAdminOrTeacherOrReadOnly]
    search_fields = ['name', 'grade', 'email']
    filterset_fields = ['grade', 'age']
    ordering_fields = ['id', 'name', 'age']

    def get_queryset(self):
        user = self.request.user
        if user.role == 'student' and not user.is_superuser:
            return Student.objects.filter(
                Q(name__iexact=user.username) | Q(email__iexact=user.email)
            ).order_by('id')
        return Student.objects.all().order_by('id')

    @action(detail=True, methods=['get'], url_path='ai-report', throttle_classes=[AIRateThrottle])
    def ai_report(self, request, pk=None):
        student = self.get_object()
        latest_rank = student.rank_sheets.last()
        pending_tasks = list(
            student.all_task.filter(is_completed=False).values_list('task_name', flat=True)
        )
        available_books = list(
            Book.objects.filter(available_copies__gt=0).values_list('title', 'author')
        )

        if not latest_rank:
            return Response(
                {"error": "No rank sheet found for this student. Add marks first to generate an AI report."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        api_key = config('GEMINI_API_KEY', default='')
        if not api_key:
            return Response(
                {"error": "GEMINI_API_KEY is missing in .env file."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        prompt = f"""
        You are an expert school academic mentor. Analyze this student's performance and provide a concise, structured report:

        Student Name: {student.name}
        Grade: {student.grade or 'Not specified'}
        Marks (out of 100):
        - Tamil: {latest_rank.tamil}
        - English: {latest_rank.english}
        - Maths: {latest_rank.maths}
        - Science: {latest_rank.science}
        - Social Science: {latest_rank.social_science}
        Total: {latest_rank.total} | Average: {latest_rank.average}% | Result: {'Pass' if latest_rank.result else 'Fail'}

        Pending Tasks: {pending_tasks if pending_tasks else 'None'}
        Available School Library Books: {available_books if available_books else 'No books currently available'}

        Provide the response in clear sections:
        1. Performance Summary (Strong & Weak subjects)
        2. 7-Day Personalized Study Plan
        3. Recommended Library Books (pick from the available books list if relevant, otherwise suggest general topics)
        4. Short Encouraging Note for Teacher/Parent
        """

        try:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model='gemini-3.5-flash-lite',
                contents=prompt,
            )
            return Response({
                "student": student.name,
                "total": latest_rank.total,
                "average": latest_rank.average,
                "result": "Pass" if latest_rank.result else "Fail",
                "ai_report": response.text,
            })
        except Exception as e:
            return Response(
                {"error": f"AI generation failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all().order_by('id')
    serializer_class = TaskSerializer
    permission_classes = [IsAdminOrTeacherOrReadOnly]
    search_fields = ['task_name', 'description']
    filterset_fields = ['student_reference', 'is_completed']

    def get_queryset(self):
        user = self.request.user
        if user.role == 'student' and not user.is_superuser:
            return Task.objects.filter(
                Q(student_reference__name__iexact=user.username) |
                Q(student_reference__email__iexact=user.email)
            ).order_by('id')
        return Task.objects.all().order_by('id')


class RankSheetViewSet(viewsets.ModelViewSet):
    queryset = RankSheet.objects.all().order_by('-total')
    serializer_class = RankSheetSerializer
    permission_classes = [IsAdminOrTeacherOrReadOnly]
    filterset_fields = ['student', 'result']
    ordering_fields = ['total', 'average']

    def get_queryset(self):
        user = self.request.user
        if user.role == 'student' and not user.is_superuser:
            return RankSheet.objects.filter(
                Q(student__name__iexact=user.username) |
                Q(student__email__iexact=user.email)
            ).order_by('-total')
        return RankSheet.objects.all().order_by('-total')


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all().order_by('-id')
    serializer_class = CourseSerializer
    permission_classes = [IsAdminOrTeacherOrReadOnly]
    search_fields = ['title', 'subject_code', 'instructor', 'grade']
    filterset_fields = ['grade']


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@throttle_classes([AIRateThrottle])
def ai_chat(request):
    question = request.data.get('message', '').strip()
    if not question:
        return Response({"error": "Please enter a question."}, status=status.HTTP_400_BAD_REQUEST)

    api_key = config('GEMINI_API_KEY', default='')
    if not api_key:
        return Response({"error": "GEMINI_API_KEY is missing in .env file."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # Pull student context if logged-in user is a student
    user = request.user
    student_context = f"User: {user.username} (Role: {user.role})"
    if user.role == 'student':
        student = Student.objects.filter(
            Q(name__iexact=user.username) | Q(email__iexact=user.email)
        ).first()
        if student:
            latest_rank = student.rank_sheets.last()
            marks_info = (
                f"Tamil: {latest_rank.tamil}, English: {latest_rank.english}, "
                f"Maths: {latest_rank.maths}, Science: {latest_rank.science}, "
                f"Social: {latest_rank.social_science}"
                if latest_rank else "No marks recorded yet"
            )
            student_context = f"Student Name: {student.name}, Grade: {student.grade or 'General'}, Recent Marks: {marks_info}"

    prompt = f"""
    You are a friendly, clear AI Academic Tutor inside a School Management Portal.
    Context: {student_context}

    Student's Question: {question}

    Give a concise, easy-to-understand explanation with a simple example if helpful. Use bullet points or short paragraphs.
    """

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model='gemini-3.5-flash-lite',
            contents=prompt,
        )
        return Response({"reply": response.text})
    except Exception as e:
        return Response({"error": f"AI Tutor error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)