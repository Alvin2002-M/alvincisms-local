from django.db import models
import uuid
import secrets

class BaseModel(models.Model):
    id = models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    created_at = models.DateTimeField(auto_now_add=True,null=True)
    updated_at = models.DateTimeField(auto_now_add=True,null=True)

    class Meta:
        abstract = True


class Device(BaseModel):
    school = models.CharField(max_length = 50)
    device_key = models.CharField(max_length=100)

    def save_device_key(self):
        if not self.device_key:
            self.device_key = secrets.token_urlsafe(60)
            print(self.device_key)
        super().save()


# Create your models here.
