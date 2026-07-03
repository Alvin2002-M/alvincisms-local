from django.urls import path
from fee.web import views
app_name = 'fees'

urlpatterns =[path('fee_list/<int:feelist_id>/',views.fee_list,name = 'fee_list'),
              path('add_feelist/<int:fee_category_id>/',views.add_feelist,name='add_feelist'),
              path('make_payment/<int:student_id>/<int:feelist_id>/', views.make_payment,name='make_payment'),
              path('list_storage/<int:fee_category_id>/',views.list_storage,name ='list_storage'),
              path('student_fee/',views.student_fee,name='student_fee'),
              path('delete-feelist/<int:fee_category_id>/<int:feelist_id>/',views.delete_feelist,name='delete_feelist'),
              path('fee_category_list_fees/',views.fee_category_list_fees,name='fee_category_list_fees'),
              path('add_fee_category/',views.add_fee_category,name='add_fee_category'),
              path('edit_fee_category/<int:fee_category_id>/',views.edit_fee_category,name='edit_fee_category'),
              path('delete_fee_category/<int:fee_category_id>/',views.delete_fee_category,name='delete_fee_category'),
              path('fee_category_list/',views.fee_category_list,name='fee_category_list')]
