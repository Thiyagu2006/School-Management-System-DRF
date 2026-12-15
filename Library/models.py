from django.db import models
from Students.models import Student


class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=150, default="Unknown")
    description = models.TextField()
    available_copies = models.PositiveIntegerField(default=1)
    resource_url = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.title


class BookIssue(models.Model):
    book = models.ForeignKey(Book, related_name='issues', on_delete=models.CASCADE)
    student = models.ForeignKey(Student, related_name='borrowed_books', on_delete=models.CASCADE)
    issued_date = models.DateField(auto_now_add=True)
    return_date = models.DateField(null=True, blank=True)
    is_returned = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.student.name} - {self.book.title}"