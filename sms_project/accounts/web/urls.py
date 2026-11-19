from django.urls import path
from accounts.web import views

app_name = 'accounts'



urlpatterns =[path('home/', views.home, name='home'),
              path('register/', views.register, name='register'),
              path('student-dashboard/',views.student_dashboard, name="student_dashboard"),
              path('teacher_dashboard/',views.teacher_dashboard,name='teacher_dashboard'),
              path('admin_dashboard/',views.admin_dashboard,name='admin_dashboard'),
              path('accountant_dashboard/',views.accountant_dashboard,name='accountant_dashboard'),
              path('class_teacher_dashboard/',views.class_teacher_dashboard,name='class_teacher_dashboard'),
              path("sync/manual-sync-data/",views.trigger_sync_view,name="trigger_sync_view")]