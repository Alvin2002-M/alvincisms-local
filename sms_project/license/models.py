from django.db import models
from core.models import BaseModel

class License(BaseModel):
    STATUS_CHOICE = (("ACTIVE","ACTIVE"),
                     ("GRACE","GRACE"),
                     ("EXPIRED","EXPIRED"))

    FAILED = "FAILED"
    SUCCESS = "SUCCESS"

    CHECK_CHOICE = (("FAILED","failed"),
                    ("SUCCESS","success"))
     
    expiry_date = models.DateField()
    status = models.CharField(max_length=30,choices=STATUS_CHOICE,default="GRACE")
    grace_days = models.IntegerField(default=5)
    last_verified = models.DateTimeField(null=True)
    last_checked = models.DateTimeField(null=True)
    check_status = models.CharField(null=True,choices=CHECK_CHOICE)
    error = models.CharField(blank=True,null=True)

     





# Create your models here.
