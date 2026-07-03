from django.urls import path
from grading.web import views


app_name = 'grading'

urlpatterns = [path('academic_settings/',views.academic_settings,name='academic_settings'),
               path('settings/',views.settings,name='settings'),
               path('level_boundary_list/',views.level_boundary_list,name='level_boundary_list'),
               path('add_assessment/',views.add_assessment,name='add_assessment'),
               path('assessment_list/',views.assessment_list,name='assessment_list'),
               path('result_settings/',views.result_settings,name='result_settings'),
               path('view_results_settings/',views.results_settings_view,name='view_results_settings'),
              # path('det_results_boundaries/',views.det_results_boundaries,name='det_results_boundaries'),
               path('academic_settings_list/',views.academic_settings_list,name='academic_settings_list'),
               path('grade_boundary_list/',views.grade_boundary_list,name='grade_boundary_list'),
               path('boundary_list/',views.boundary_list,name='boundary_list'),
               path('add_level_boundary/',views.add_level_boundary,name='add_level_boundary'),
               path('add_grade_boundary/',views.add_grade_boundary,name='add_grade_boundary'),
               path('delete_level/<uuid:level_id>/',views.delete_level,name='delete_level'),
               path('delete_grade/<uuid:grade_id>',views.delete_grade,name='delete_grade'),
               path('edit_level/<uuid:level_id>/',views.edit_level_boundary,name='edit_level'),
               path('edit_grade/<uuid:grade_id>/',views.edit_grade_boundary,name='edit_grade'),
               path('edit_assessment/<uuid:assessment_id>/',views.edit_assessment,name="edit_assessment"),
               path('delete_assessment/<uuid:assessment_id>/',views.delete_assessment,name="delete_assessment"),
               path('fee_settings/',views.fee_settings,name='fee_settings')]