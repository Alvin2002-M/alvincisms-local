from django.db.models.signals import post_save,post_delete
from django.dispatch import receiver
from .sync_utils import queue_sync
from sync.models import SyncQueue
from sms_project.sync.utils import build_payload

@receiver(post_save)
def generic_post_save(sender,instance,created,**kwargs):

        if sender.__name____in == ["SyncQueue","SyncLog","SmsLog","LogDelivery",
                                   "License","SmsAccount","OutGoingSms"] :
            pass
        else:
            action = "CREATE" if created else "UPDATE"
            queue_sync(instance,action)
      

@receiver(post_delete)
def generic_post_delete(sender,instance,**kwargs):
      if sender.__name____in == ["SyncQueue","SyncLog","SmsLog","LogDelivery",
                                   "License","SmsAccount","OutGoingSms"]  :
            pass
      else:
            SyncQueue.objects.create(
                  app_label = sender.instance._meta.app_label,
                  model_name = sender.instance.__name__,
                  action = "DELETE",
                  object_id = instance.pk,
                  payload =build_payload(instance)
            )
            