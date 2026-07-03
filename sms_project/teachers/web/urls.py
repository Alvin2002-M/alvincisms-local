from django.urls import path
from teachers.web import views
app_name = 'teachers'

urlpatterns =[path('teacher_assignments/',views.teachers_assignments,name='teachers_assignments'),
              path('add_teacher_assignment/',views.add_teacher_assignment,name='add_teacher_assignment'),
              path('edit_teacher_assignment/<uuid:assignment_id>/',views.edit_teacher_assignment,name='edit_teacher_assignment'),
              path('teachers_list/',views.teachers_list,name='teachers_list'),
              path('add_teacher/',views.add_teacher,name='add_teacher'),
              path('edit_teacher/<uuid:teacher_id>/',views.edit_teacher,name='edit_teacher'),
              path('delete_teacher/<uuid:teacher_id>/',views.delete_teacher,name='delete_teacher'),
              path('class_teachers_list/',views.class_teachers_list,name='class_teachers_list'),
              path('edit_class_teacher/<uuid:class_teacher_id>/',views.edit_class_teacher,name='edit_class_teacher'),
              path('class_teachers_list/',views.class_teachers_list,name='class_teachers_list'),
              path('add_class_teacher/',views.add_class_teacher,name='add_class_teacher'),
              path('delete_class_teacher/<uuid:class_teacher_id>/',views.delete_class_teacher,name='delete_class_teacher'),
              path('add_class/',views.add_class,name='add_class'),
              path('edit_class/<uuid:class_id>/',views.edit_class,name='edit_class'),
              path('add_stream/',views.add_stream,name='add_stream'),
              path('edit_stream/<uuid:stream_id>/',views.edit_stream,name='edit_stream'),
              path('stream_list/',views.stream_list,name='stream_list'),
              path('class_list/',views.class_list,name='class_list'),
              path('delete_class/<uuid:class_id>/',views.delete_class,name='delete_class'),
              path('delete_stream/<uuid:stream_id>/',views.delete_stream,name='delete_stream'),
              path('load_sujects/',views.load_subjects,name='load_subjects')]