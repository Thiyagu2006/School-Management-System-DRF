from rest_framework import serializers
from .models import Student, Task, RankSheet, Course


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = '__all__'


class RankSheetSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)

    class Meta:
        model = RankSheet
        fields = [
            'id',
            'student',
            'student_name',
            'tamil',
            'english',
            'maths',
            'science',
            'social_science',
            'total',
            'average',
            'result',
        ]
        read_only_fields = ['total', 'average', 'result']


class StudentSerializer(serializers.ModelSerializer):
    all_task = TaskSerializer(many=True, read_only=True)
    rank_sheets = RankSheetSerializer(many=True, read_only=True)

    class Meta:
        model = Student
        fields = ['id', 'name', 'age', 'grade', 'email', 'all_task', 'rank_sheets']


class StudentSerializer(serializers.ModelSerializer):
    all_task = TaskSerializer(many=True, read_only=True)
    rank_sheets = RankSheetSerializer(many=True, read_only=True)

    class Meta:
        model = Student
        fields = ['id', 'name', 'age', 'grade', 'email', 'all_task', 'rank_sheets']

    def validate(self, data):
        name = data.get('name')
        email = data.get('email')
        if name and Student.objects.filter(name__iexact=name).exists():
            raise serializers.ValidationError({"name": "இந்தப் பெயரில் Student ஏற்கனவே உள்ளார்."})
        if email and Student.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError({"email": "இந்த Email ஏற்கனவே பதிவு செய்யப்பட்டுள்ளது."})
        return data


class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = '__all__'