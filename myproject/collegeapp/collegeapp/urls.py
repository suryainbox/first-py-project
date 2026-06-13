
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('student.urls')),
    path('teacher/', include('teacher.urls')),
    path('college-admin/', include('college_admin.urls')),
]
