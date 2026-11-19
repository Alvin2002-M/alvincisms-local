from django.db import models
from core.models import BaseModel

class SyncQueue(BaseModel):
    ACTION_CHOICES = (
        ("CREATE", "CREATE"),
        ("UPDATE", "UPDATE"),
        ("DELETE", "DELETE"),
    )
    SYNCED = "SYNCED"
    RUNNING = "RUNNING"
    FAILED = "FAILED"
    PENDING = "PENDING"

    STATUS_CHOICES = (("SYNCED","Synced"),
                      ("FAILED","Failed"),
                      ("PENDING","Pending"),
                      )

    

    app_label = models.CharField(max_length=100,null=True)
    model_name = models.CharField(max_length=100)
    object_id = models.UUIDField()
    action = models.CharField(max_length=10, choices=ACTION_CHOICES)
    status = models.CharField(max_length=100,choices=STATUS_CHOICES,default="PENDING")
    payload = models.JSONField()
    retry_count = models.IntegerField(default=0)
    error_message = models.TextField(blank=True,null=True)
    last_attempt = models.DateTimeField(auto_now_add=True,null=True,
                                        blank=True)
    max_retries = models.IntegerField(default=3)



    def __str__(self):
        return f"{self.action} {self.model_name} {self.object_id}"
    
class SyncLog(BaseModel):

    SUCCESS = "SUCCESS"
    PARTIAL = 'PARTIAL'
    RUNNING = "RUNNING"
    FAILED = "FAILED"

    LOG_CHOICES = (("RUNNING","Running"),
                   ("PARTIAL","Partial"),
                   ("FAILED","Failed"),
                   ("SUCCESS","Success"))
    
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True,blank=True)
    message = models.TextField(blank=True,null=True)
    synced_count = models.PositiveIntegerField(default=0)
    failed_count = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=30)


# Create your models here.
