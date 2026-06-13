from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.teacher_index, name='teacher_index'),
    path('register/', views.teacher_register, name='teacher_register'),
    path('login/', views.teacher_login, name='teacher_login'),

    # Home (course cards)
    path('home/', views.teacher_home, name='teacher_home'),

    # Course → students list
    path('course/<str:course_slug>/', views.teacher_course, name='teacher_course'),

    # Student detail hub
    path('student/<int:student_id>/', views.teacher_student_detail, name='teacher_student_detail'),

    # POST handlers
    path('student/<int:student_id>/attendance/', views.teacher_update_attendance, name='teacher_update_attendance'),
    path('student/<int:student_id>/marks/',      views.teacher_update_marks,      name='teacher_update_marks'),
    path('student/<int:student_id>/status/',     views.teacher_update_status,     name='teacher_update_status'),
]
