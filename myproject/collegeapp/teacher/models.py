from django.db import models


class Teacher(models.Model):
    name = models.CharField(max_length=100)
    username = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=15)

    def __str__(self):
        return self.name
