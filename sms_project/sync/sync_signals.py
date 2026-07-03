from django.db.models.signals import post_save,post_delete
from django.dispatch import receiver
from .sync_utils import queue_sync
from .models import SyncQueue
from .payload_builder import build_payload

@receiver(post_save)
def generic_post_save(sender,instance,created,**kwargs):

        if sender.__name__ == "SyncQueue" :
            action = "CREATE" if created else "UPDATE"
            queue_sync(instance,action)
      

@receiver(post_delete)
def generic_post_delete(sender,instance,**kwargs):
      if sender.__name__ == "SyncQueue":
            SyncQueue.objects.create(
                  app_label = sender.instance._meta.app_label,
                  model_name = sender.instance.__name__,
                  action = "DELETE",
                  object_id = instance.pk,
                  payload =build_payload(instance)
            )
            