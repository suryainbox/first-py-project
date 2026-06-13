from django.urls import path
# pyrefly: ignore [missing-import]
from . import views


urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('home/', views.home, name='home'),
    path('profile/', views.profile, name='profile'),
    path('attendance/', views.attendance, name='attendance'),
    path('marks/', views.marks, name='marks'),
    path('courses/', views.courses, name='courses'),
    path('notifications/', views.notifications, name='notifications'),
    path('status/', views.status, name='status'),
    path('fees/', views.fees, name='fees'),
    path('fees/pay/<int:fee_id>/', views.pay_fee, name='pay_fee'),
]