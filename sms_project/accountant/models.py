from django.db import models
from core.models import BaseModel


class Accountant(BaseModel):
    user = models.OneToOneField("accounts.CustomUser",on_delete=models.CASCADE,null=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    fullname = models.CharField(max_length=200,null=True)
    staff_no = models.CharField(max_length=20,unique=True)

    def save(self,*args,**kwargs):
        self.full_name= f"{self.first_name} {self.last_name}"
        super.save(*args,**kwargs)

    def __str__(self):
        return f"{self.first_name} {self.last_name}-{self.accountant_num}"

# Create your models here.
