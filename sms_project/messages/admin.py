from django.contrib import admin
from .models import OutGoingSms,SmsLogs,LogDelivery

admin.site.register(OutGoingSms)
admin.site.register(SmsLogs)
admin.site.register(LogDelivery)

# Register your models here.
