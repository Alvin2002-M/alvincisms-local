from django.contrib import admin
from .models import StudentFee,FeePayment,FeeList,FeeCategory

# Register your models here.
admin.site.register(StudentFee)
class AdminStudentfee(admin.ModelAdmin):
    list_display = ['student','fee_amount','fee_paid','balance']
admin.site.register(FeePayment)
admin.site.register(FeeList)
admin.site.register(FeeCategory)