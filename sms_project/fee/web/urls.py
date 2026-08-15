from django.urls import path
from fee.web import views
app_name = 'fees'

urlpatterns =[path('fee_list/<uuid:feelist_id>/',views.fee_list,name = 'fee_list'),
              path('add_feelist/<uuid:fee_category_id>/',views.add_feelist,name='add_feelist'),
              path('make_payment/<uuid:student_id>/<uuid:feelist_id>/', views.make_payment,name='make_payment'),
              path('list_storage/<uuid:fee_category_id>/',views.list_storage,name ='list_storage'),
              path('student_fee/',views.student_fee,name='student_fee'),
              path('delete-feelist/<uuid:fee_category_id>/<int:feelist_id>/',views.delete_feelist,name='delete_feelist'),
              path('fee_category_list_fees/',views.fee_category_list_fees,name='fee_category_list_fees'),
              path('add_fee_category/',views.add_fee_category,name='add_fee_category'),
              path('edit_fee_category/<uuid:fee_category_id>/',views.edit_fee_category,name='edit_fee_category'),
              path('delete_fee_category/<uuid:fee_category_id>/',views.delete_fee_category,name='delete_fee_category'),
              path('fee_category_list/',views.fee_category_list,name='fee_category_list'),
              path('fee-reminder/<uuid:feelist_id>/',views.send_fee_balance_reminder,name="fee_reminder")]
