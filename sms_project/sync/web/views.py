from django.conf import settings
from django.utils import timezone
import requests
from sync.models import SyncLog,SyncQueue
from requests.exceptions import (Timeout,ConnectionError,HTTPError,RequestException)
from sync.utils import create_headers 

class PUshUnsyncedData:

    def __init__(self,endpoint=f"{settings.CLOUD_URL}/sync/cloud-data-endpoint/",source=settings.SOURCE,
                 batch_quantity = settings.SYNC_BATCH,timeout = settings.SYNC_TIMEOUT):

        self.endpoint = endpoint
        self.source = source
        self.batch_quantity = batch_quantity
        self.timeout = timeout

    def mark_logs(self,log,status,message,synced=0,failed=0):
        log.status = status
        log.message= message
        log.synced_count = synced
        log.failed_count = failed
        log.finished_at = timezone.now()
        log.save(update_fields = [
            "status",
            "message",
            "synced_count",
            "failed_count",
            "finished_at"
        ])

    def mark_items(self,items,status,error_message):
        for item in items:
            item.status = status
            item.error_message= error_message
            item.last_attempt = timezone.now()
            item.save(update_fields = [
                "status",
                "error_message",
                "last_attempt"
            ])
    def send_batch(self,batch,batch_items,headers):

        failed = 0
        synced = 0
        missing = 0
        try:

            response = requests.post(self.endpoint,headers=headers,json=batch,
                                     params={"source":self.source},timeout=self.timeout)
            response.raise_for_status()
            results = response.json()

            for result in results:
                try:
                    item = SyncQueue.objects.get(id = result.get("queue_id"))
                except SyncQueue.DoesNotExist:
                    missing += 1

                item.last_attempt = timezone.now()

                if result.get("success"):
                    synced += 1
                    item.delete()
                    continue
                else:
                    failed += 1

                    item.error_message = result.get("message")
                    item.status = (SyncQueue.PENDING
                                    if result.get("retry") else
                                    SyncQueue.FAILED)
                item.save(update_fields= [
                        "last_attempt",
                        "error_message"
                        "status"
                    ])
            return failed,synced,missing

        except Timeout:
            error = "Connection time to the cloud is out"
            self.mark_items(batch_items,error,SyncQueue.PENDING)
            return len(batch_items),0,0
        except ConnectionError:
            error = "Unable to connect to the cloud server .Please check your network"
            self.mark_iems(batch_items,error,SyncQueue.PENDING)
            return len(batch_items),0,0
        except HTTPError as e:
            error = str(e)
            self.mark_items(batch_items,error,SyncQueue.FAILED)
            return len(batch_items),0,0
        except RequestException as e:
            error = str(e)
            self.mark_items(batch_items,error,SyncQueue.FAILED)
            return len(batch_items),0,0
        except Exception as e:
            error = str(e)
            self.mark_items(batch_items,error,SyncQueue.FAILED)
            return len(batch_items),0,0

    def send_data(self,request):
        headers = create_headers(request)
        items = SyncQueue.objects.filter(status__in = [SyncQueue.PENDING,SyncQueue.FAILED ])
        log = SyncLog.objects.create(status = SyncLog.RUNNING)

        if not items.exists():
            self.mark_logs(log,SyncLog.SUCCESS,"No items available to be synchronized")

        batch = []
        batch_items = []

        total_failed = 0
        total_synced = 0
        total_missing = 0
        for item in items.iterator():
            batch.append({
                "queue_id":str(item.id),
                "app_label":item.app_label,
                "model_name":item.model_name,
                "object_id":str(item.object_id),
                "action":item.action,
                "payload":item.payload

            })

            batch_items.append(item)

            if len(batch) == self.batch_quantity:
                failed,synced,missing = self.send_batch(batch,batch_items,headers)

                total_synced += synced
                total_failed += failed
                total_missing += missing

                batch= []
                batch_items = []
        if batch:
            failed,synced,missing = self.send_batch(batch.batch_items,headers)
            total_failed += failed
            total_synced += synced
            total_missing += missing

        if total_failed > 0:
            log_status = SyncLog.PARTIAL
        elif total_missing > 0:
            log_status = SyncLog.PARTIAL
        else:
            log_status = SyncLog.SUCCESS

        message = (f"{total_synced} item(s) were successfully synced\n",
                   f"{total_failed} items(s) failed\n",
                   f"{total_missing} items were missing\n")
        self.mark_logs(log,log_status,message,synced = total_synced,failed=total_failed)


def trigger_sync(request):
    pusher = PUshUnsyncedData()
    return pusher.send_data
            
                           
                    
            
            
                    
            

            

        
        




# Create your views here.
