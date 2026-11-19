from django.urls import path
from students.web import views

app_name = 'students'


urlpatterns =[path('student_list', views.student_list, name = "student_list"),
              path('add/',views.student_create, name = 'student_add'),
              path('edit/<uuid:student_id>/',views.student_update, name = 'student_edit'),
              path('delete/<uuid:student_id>/',views.student_delete, name='student_delete'),
              path('promoted/',views.promote_students, name='student_promote'),
              path('activate/<uuid:student_id>',views.reactivate_student, name ='student_activate'),
              path('upload/',views.upload_students,name='student_upload'),
              path('add_edlevel/',views.add_edlevel,name='add_edlevel'),
              path('ed_list/',views.ed_list,name='ed_list'),
              path("delete_edlevel/<uuid:edlevel_id>/",views.delete_edlevel,name="delete_edlevel"),
              path("edit_edlevel/<uuid:edlevel_id>/",views.edit_edlevel,name="edit_edlevel"),
              path("import-students/",views.upload_students,name="upload_students"),
              path("mapping-columns/",views.students_column_mapping,name="students_column_mapping"),
              path("file-preview/",views.students_preview,name="students_preview"),
              path("creating-students/",views.student_create_import,name="students_import")]