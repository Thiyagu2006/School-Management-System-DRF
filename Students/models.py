from django.db import models


class Student(models.Model):
    name = models.CharField(max_length=200)
    age = models.IntegerField(default=0)
    grade = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)

    def __str__(self):
        return self.name


class Task(models.Model):
    student_reference = models.ForeignKey(
        Student, related_name='all_task', null=True, on_delete=models.CASCADE
    )
    task_name = models.CharField(max_length=200)
    description = models.TextField()
    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return self.task_name


class RankSheet(models.Model):
    student = models.ForeignKey(
        Student, related_name='rank_sheets', null=True, on_delete=models.CASCADE
    )
    tamil = models.IntegerField()
    english = models.IntegerField()
    maths = models.IntegerField()
    science = models.IntegerField()
    social_science = models.IntegerField()
    total = models.IntegerField(editable=False, default=0)
    average = models.FloatField(editable=False, default=0.0)
    result = models.BooleanField(editable=False, default=False)

    def save(self, *args, **kwargs):
        self.total = (
            self.tamil + self.english + self.maths + self.science + self.social_science
        )
        self.average = round(self.total / 5, 2)
        self.result = all(
            mark >= 35
            for mark in [
                self.tamil,
                self.english,
                self.maths,
                self.science,
                self.social_science,
            ]
        )
        super().save(*args, **kwargs)

    def __str__(self):
        student_name = self.student.name if self.student else "Unknown"
        return f"{student_name} - Total: {self.total}"


class Course(models.Model):
    title = models.CharField(max_length=150)
    subject_code = models.CharField(max_length=20)
    grade = models.CharField(max_length=50, blank=True, default='')
    instructor = models.CharField(max_length=100)
    description = models.TextField(blank=True, default='')
    syllabus_url = models.URLField(blank=True, null=True)
    video_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.subject_code} - {self.title}"