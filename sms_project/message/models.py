from django.db import models
from core.models import BaseModel



class OutGoingSms(BaseModel):

    PENDING = "PENDING"
    FAILED = "FAILED"
    SENT = "SENT"
    DELIVERED = "DELIVERED"
    NOT_DELIVERED = "NOT_DELIVERED"
    PROCESSED = "PROCESSED"

    STATUS_CHOICE = (("PENDING","pending"),
                     ("FAILED","failed"),
                     ("SENT","sent"),
                     ("PROCESSED","Processed"))

    DELIVERY_CHOICE = (("NOT_DELIVERED","Not_delivered"),
                       ("DELIVERED","Delivered"),
                       ("PENDING","Pending"),
                       ("PROCESSED","Processed"))

    phone = models.CharField()
    message = models.CharField(blank=True,null=True)
    message_id = models.CharField(blank=True)
    status = models.CharField(max_length=10,choices=STATUS_CHOICE,default="PENDING")
    delivery_status = models.CharField(max_length=20,choices=DELIVERY_CHOICE,default="PENDING")
    delivery_updated_at = models.DateTimeField(null=True)
    network_provider = models.CharField(blank=True)
    failure_reason = models.CharField(null=True,blank=True)
    

class SmsLogs(BaseModel):

    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"

    STATUS_CHOICE = [("RUNNING","running"),
                     ("SUCCESS","success"),
                     ("PARTIAL","partial"),
                     ("FAILED","failed")]


    started_at = models.DateTimeField(auto_now_add=True)
    message = models.TextField(blank=True,null=True)
    finished_at = models.DateTimeField(blank=True,null=True)
    synced_count = models.PositiveIntegerField()
    failed_count = models.PositiveIntegerField()
    status = models.CharField(max_length=20,default="RUNNING")

    
           
class SmsAccount(BaseModel):
    sms_balance = models.PositiveBigIntegerField(default=0)
    credit_balance = models.DecimalField(max_digits=12,decimal_places=2,default=0)
    total_amount = models.DecimalField(max_digits=12,decimal_places=2,default=0)



class LogDelivery(BaseModel):

    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"

    STATUS_CHOICE = (("RUNNING","Running"),
                     ("SUCCESS","Success"),
                     ("PARTIAL","Partial"),
                     ("FAILED","Failed"))

    last_verified = models.DateTimeField(blank = True,null=True)
    started_at = models.DateTimeField(auto_now_add=True,null=True)
    last_checked = models.DateTimeField(blank=True,null=True) 
    status = models.CharField(default="RUNNING")
    delivered_count = models.PositiveIntegerField(default=0)
    not_delivered_count = models.PositiveIntegerField(default=0)
    failed_count = models.PositiveIntegerField(default=0)
    message = models.CharField(blank=True,null=True)
    total = models.PositiveIntegerField(default=0)
    


# Create your models here.
