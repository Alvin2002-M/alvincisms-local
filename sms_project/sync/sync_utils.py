from .models import SyncQueue
from .payload_builder import build_payload

def queue_sync(instance,action):
    payload = build_payload(instance)

    SyncQueue.objects.update_or_create(
        app_label = instance._meta.app_label,
        model_name = instance.__class__.__name__,
        object_id = str(instance.pk),
        defaults={
            'payload':payload,
            'action':action,
            'status':'PENDING'
        }
    )