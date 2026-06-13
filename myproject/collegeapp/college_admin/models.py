from django.db import models
from teacher.models import Teacher

class CollegeClass(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True, default='')

    def __str__(self):
        return self.name

class Subject(models.Model):
    name = models.CharField(max_length=100)
    college_class = models.ForeignKey(CollegeClass, on_delete=models.CASCADE, related_name='subjects')

    def __str__(self):
        return f"{self.name} ({self.college_class.name})"

class TeacherAssignment(models.Model):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, related_name='assignments')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='assignments')

    def __str__(self):
        return f"{self.teacher.name} -> {self.subject.name} ({self.subject.college_class.name})"
