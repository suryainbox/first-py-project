from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('login/', views.admin_login, name='admin_login'),
    path('logout/', views.admin_logout, name='admin_logout'),
    
    # Dashboard
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # Students
    path('students/', views.admin_students, name='admin_students'),
    path('students/add/', views.admin_add_student, name='admin_add_student'),
    path('students/delete/<int:student_id>/', views.admin_delete_student, name='admin_delete_student'),
    path('students/<int:student_id>/fees/', views.admin_student_report, name='admin_student_fees'),
    
    # Teachers
    path('teachers/', views.admin_teachers, name='admin_teachers'),
    path('teachers/add/', views.admin_add_teacher, name='admin_add_teacher'),
    path('teachers/delete/<int:teacher_id>/', views.admin_delete_teacher, name='admin_delete_teacher'),
    
    # Subjects and Classes
    path('classes/', views.admin_classes, name='admin_classes'),
    path('classes/add/', views.admin_add_class, name='admin_add_class'),
    path('classes/delete/<int:class_id>/', views.admin_delete_class, name='admin_delete_class'),
    path('classes/subject/add/', views.admin_add_subject, name='admin_add_subject'),
    path('classes/subject/delete/<int:subject_id>/', views.admin_delete_subject, name='admin_delete_subject'),
    
    # Assignments
    path('assignments/', views.admin_assignments, name='admin_assignments'),
    path('assignments/add/', views.admin_add_assignment, name='admin_add_assignment'),
    path('assignments/delete/<int:assignment_id>/', views.admin_delete_assignment, name='admin_delete_assignment'),

    # Fees
    path('fees/', views.admin_fees, name='admin_fees'),
    path('fees/add/', views.admin_add_fee, name='admin_add_fee'),
    path('fees/delete/<int:fee_id>/', views.admin_delete_fee, name='admin_delete_fee'),
    path('fees/mark-paid/<int:fee_id>/', views.admin_mark_fee_paid, name='admin_mark_fee_paid'),
    # Courses & Subjects Management
    path('courses/', views.admin_courses, name='admin_courses'),
    path('courses/add/', views.admin_add_course, name='admin_add_course'),
    path('courses/edit/<int:class_id>/', views.admin_edit_course, name='admin_edit_course'),
    path('courses/delete/<int:class_id>/', views.admin_delete_course, name='admin_delete_course'),
    path('subjects/', views.admin_subjects, name='admin_subjects'),
    path('subjects/edit/<int:subject_id>/', views.admin_edit_subject, name='admin_edit_subject'),
    path('subjects/delete/<int:subject_id>/', views.admin_delete_subject, name='admin_delete_subject'),

    # Reports & System Wide Search
    path('reports/', views.admin_reports, name='admin_reports'),
    path('student/<int:student_id>/report/', views.admin_student_report, name='admin_student_report'),
]
