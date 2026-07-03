from django.urls import path
from .import views 

urlpatterns = [path('accountants_list/',views.accountants_list,name='accountants_list'),
               path('add_accountant/',views.add_accountant,name='add_accountant'),
               path('edit_accountant/',views.edit_accountant,name='edit_accountant'),
               path('delete_accountant/',views.delete_accountant,name='delete_accountant')]