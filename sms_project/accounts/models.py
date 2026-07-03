from django.db import models
from django.contrib.auth.models import AbstractUser
from core.models import BaseModel

class CustomUser(AbstractUser):

    ROLE_CHOICES =[('admin','Admin'),
                   ('student','Student'),
                   ('teacher','Teacher'),
                   ('class_teacher','Classteacher'),
                   ('accountant','Accountant')]
    
    role = models.CharField(max_length=20,choices=ROLE_CHOICES,default='student')
    username = models.CharField(max_length=20,unique=True)
    password = models.CharField(max_length=30,unique=True)

 

    def __str__(self):
        return f"{self.username} ({self.role})"

class Staff(BaseModel):

    POSITION_CHOICE =[('admin','Admin'),
                   ('student','Student'),
                   ('teacher','Teacher'),
                   ('class_teacher','Classteacher'),
                   ('accountant','Accountant')] 
   
    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE)
    staff_no = models.CharField(max_length=20,unique=True)
    position = models.CharField(max_length=20,choices=POSITION_CHOICE)

# Create your models here.
