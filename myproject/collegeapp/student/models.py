from django.db import models

class students(models.Model):
    name=models.CharField(max_length=100)
    regno=models.CharField(max_length=20)
    phone=models.IntegerField()
    email=models.EmailField()
    password=models.CharField(max_length=15)
    course=models.CharField(max_length=100, default='B.Sc. Computer Science')
    behaviour_status=models.CharField(max_length=100, default='Good')
    academic_status=models.CharField(max_length=100, default='Active')

class Attendance(models.Model):
    student = models.ForeignKey(students, on_delete=models.CASCADE, related_name='attendances')
    subject = models.CharField(max_length=100)
    total_classes = models.IntegerField(default=0)
    present_classes = models.IntegerField(default=0)

    @property
    def percentage(self):
        if self.total_classes == 0:
            return 0.0
        return round((self.present_classes / self.total_classes) * 100, 2)

class Mark(models.Model):
    student = models.ForeignKey(students, on_delete=models.CASCADE, related_name='marks')
    semester = models.CharField(max_length=50, default='Current Semester') # e.g. 'Semester 1', 'Semester 2'
    subject = models.CharField(max_length=100)
    internal_marks = models.IntegerField(default=0)
    external_marks = models.IntegerField(default=0)

    @property
    def total_marks(self):
        return self.internal_marks + self.external_marks

class Notification(models.Model):
    CATEGORY_CHOICES = [
        ('Exam Dates', 'Exam Dates'),
        ('Result Publications', 'Result Publications'),
        ('College Programmes', 'College Programmes'),
    ]
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.category}] {self.title}"

class Fee(models.Model):
    student = models.ForeignKey(students, on_delete=models.CASCADE, related_name='fees')
    fee_type = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=[('Pending', 'Pending'), ('Paid', 'Paid'), ('Overdue', 'Overdue')], default='Pending')

    def __str__(self):
        return f"{self.student.name} - {self.fee_type} ({self.status})"

