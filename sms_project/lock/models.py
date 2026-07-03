from django.db import models
from core.models import BaseModel
from grading.models import School



class Subscription(BaseModel):

    STATUS_CHOICE = (("ACTIVE","ACTIVE"),
                     ("GRACE","GRACE"),
                     ("EXPIRED","EXPIRED"))
    
    school = models.OneToOneField(School,on_delete=models.CASCADE)
    expiry_date = models.DateField()
    status = models.CharField(max_length=30,choices=STATUS_CHOICE)
    grace_days = models.IntegerField(default=5)

class License(BaseModel):
    STATUS_CHOICE = (("ACTIVE","ACTIVE"),
                     ("GRACE","GRACE"),
                     ("EXPIRED","EXPIRED"))
     
    expiry_date = models.DateField()
    status = models.CharField(max_length=30,choices=STATUS_CHOICE)
    grace_days = models.IntegerField(default=5)
    last_verified = models.DateTimeField(null=True)

     





# Create your models here.
