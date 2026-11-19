from django.urls import path
from sync.web.views import PushUnsyncedData,trigger_sync

app_name = "sync"

def push_data(request):
    service = PushUnsyncedData()
    return service.send_data(request)

urlpatterns = [path("sync/push-data/",push_data,name="push_data"),
               path("sync/manual-syncing-data/",trigger_sync,name="trigger_sync")]