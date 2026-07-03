from django.urls import path,include
from  attendance.web import views

app_name = 'attendance'

urlpatterns =[path('attendance-list/<int:attlist_id>/',views.attendance_list,name="attendance_list"),
              path('student-attendance/',views.student_attendance,name='student_attendance'),
              path('att-storage/',views.att_storage,name='att_storage'),
              path('add-attlist/',views.add_attlist,name='add_attlist'),
              path('class_attendance/<int:attlist_id>/',views.class_attendance,name='class_attendance'),
              path('class_att_storage/',views.class_att_storage,name='class_att_storage'),
              path('class_admin_att_storage/<uuid:class_teacher_id>/',views.class_admin_att_storage,name='class_admin_att_storage'),
              path('class_admin_attendance/<uuid:class_teacher_id>/<int:attlist_id>/',views.class_admin_attendance,name='class_admin_attendance')]