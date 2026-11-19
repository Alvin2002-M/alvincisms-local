from django.urls import path
from results.web import views

app_name = 'results'

urlpatterns = [path('enter-results/<uuid:exam_id>/', views.teacher_enter_scores, name = 'enter_result'),
               path('add-exam/',views.add_exam, name ="add_exam"),
               path('generate-report/<uuid:student_id>/<uuid:exam_id>/',views.generate_report,name="report_card"),
               path('student_results/', views.student_results, name = 'student_results'),
               path('exam_storage/',views.exam_storage,name='exam_storage'),
               path('delete_exam/<uuid:exam_id>/',views.delete_exam,name='delete_exam'),
               path('view_results/<uuid:exam_id>/',views.view_results,name="view_results"),
               path('class_results/<uuid:exam_id>',views.class_results,name='class_results'),
               path('class_exam_storage/',views.class_exam_storage,name='class_exam_storage'),
               path('teacher_exam_storage/',views.teacher_exam_storage,name='teacher_exam_storage'),
               path('subject_performance/<uuid:exam_id>/',views.subject_performance,name='subject_performance'),
               path('subject_exam_storage/',views.subject_exam_storage,name='subject_exam_storage'),
               path('add_subject/',views.add_subject,name='add_subject'),
               path('edit_subject/<uuid:subject_id>/',views.edit_subject,name='edit_subject'),
               path('subjects_list/',views.subjects_list,name='subjects_list'),
               path('delete_subject/<uuid:subject_id>/',views.delete_subject,name='delete_subject'),
               path('exams_list/',views.exams_list,name='exams_list'),
               path('exams_by_class/<uuid:class_id>',views.exams_by_class,name='exams_by_class'),
               path('results_by_class/<uuid:class_id>/<uuid:exam_id>/',views.results_by_class,name='results_by_class'),
               path('school_results/',views.school_results,name='school_results'),
               path('class_list_exams/<uuid:edlevel_id>/',views.class_list_exams,name='class_list_exams'),
               path('education_level_exams/',views.edlist_exams,name='edlist_exams'),
               path('results/create_assessment/',views.create_assessment,name = "create_assessment"),
               path('results/edit_assessment/<uuid:assessment_id>/',views.edit_assessment,name="edit_assessment"),
               path('results/delete_assessment/<uuid:assessment_id>/',views.delete_assessment,name="delete_assessment"),
               path('results/assessment_list/',views.assessment_list,name="assessment_list"),
               path('results/edit_task/<uuid:task_id>/',views.edit_task,name='edit_task'),
               path('results/delete_task/<uuid:task_id>/',views.delete_task,name='delete_task'),
               path('results/teacher_assessment_results/<uuid:assessment_id>/',views.teacher_assessment_results,name="teacher_assessment_results"),]
 
