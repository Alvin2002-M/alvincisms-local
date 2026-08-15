from django.db import models
from core.models import BaseModel

class License(BaseModel):
    STATUS_CHOICE = (("ACTIVE","ACTIVE"),
                     ("GRACE","GRACE"),
                     ("EXPIRED","EXPIRED"))
     
    expiry_date = models.DateField()
    status = models.CharField(max_length=30,choices=STATUS_CHOICE)
    grace_days = models.IntegerField(default=5)
    last_verified = models.DateTimeField(null=True)

     





# Create your models here.
