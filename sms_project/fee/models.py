from django.db import models
from students.models import Student
from django.utils import timezone
from core.models import BaseModel

# Create your models here.
class FeeCategory(BaseModel):
    name = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.name}"

    
class FeeList(BaseModel):
    date = models.DateTimeField(default=timezone.now)
    category =models.ForeignKey(FeeCategory,on_delete=models.CASCADE,null=True)
    term = models.CharField(max_length=20)
    year = models.IntegerField()

    def __str__(self):
       return f"{self.term}-{self.year}"


class StudentFee(BaseModel):
    student = models.ForeignKey(Student,on_delete=models.CASCADE,related_name='fee_account')
    fee_amount = models.DecimalField(decimal_places=2,max_digits=8,default=0)
    fee_paid = models.DecimalField(decimal_places=2,max_digits=8,default=0)
    fee_list = models.ForeignKey(FeeList, on_delete=models.CASCADE)
    
    @property
    def balance(self):
        return self.fee_amount - self.fee_paid
    
    def __str__(self):
        return f"{self.student}-{self.balance}"

class FeePayment(BaseModel):
    student_fee = models.ForeignKey(StudentFee,on_delete=models.CASCADE,related_name='payments')
    amount = models.DecimalField(max_digits=10,decimal_places=2)
    date_paid = models.DateTimeField(default=timezone.now)

    def __str__(self):
       return f"{self.student}-{self.amount}"