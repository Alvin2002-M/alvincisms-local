from sync.models import SyncQueue,SyncLog
import requests
from django.utils import timezone
from sync.services import create_headers
from requests.exceptions import (Timeout,ConnectionError,RequestException,HTTPError)
from django import settings


class PushUnsyncedData():

    

    def __init__(self,endpoint=settings.CLOUD_URL,source=settings.SOURCE):
        self.endpoint =endpoint
        self.source = source

    def mark_items(self,items, message, status):
          for item in items:
            item.last_attempt = timezone.now()
            item.error_message = message
            item.status = status
            item.save(update_fields =[
                "last_attempt",
                "error_message",
                "status"
            ])
    def mark_logs(self,log,status,message,failed_count=0,synced_count=0):
        log.status = status
        log.message = message
        log.failed_count = failed_count
        log.synced_count = synced_count
        log.finished_at = timezone.now()
        log.save(update_fields =[
            "status",
            "message",
            "failed_count",
            "synced_count",
            "finished_at"
        ])

    def send_data(self,request):
        headers = create_headers(request)
        items = SyncQueue.objects.filter(status__in = [SyncQueue.PENDING,SyncQueue.FAILED])
        log = SyncLog.objects.create(status = SyncLog.RUNNING)

        if not items.exists():
            self.mark_logs(log,SyncLog.SUCCESS,"No items available for synchronization")
            return

        batch = []

        for item in items:
            batch.append({
                "queue_id":str(item.id),
                "source":self.source,
                "app":item.app_label,
                "model":item.model_name,
                "action":item.action,
                "object_id":item.object_id,
                "data":item.payload
            })

        try:
            response = requests.post(self.endpoint,json=batch,headers=headers,timeout = 45)
            response.raise_for_status()
            results = response.json()

            failed =0
            synced = 0

            for result in results:
                try:
                    item = SyncQueue.objects.get(id=result["queue_id"])
                except SyncQueue.DoesNotExist:
                    continue
                
                item.last_attempt = timezone.now()

                if result.get("success"):
                        synced += 1

                        item.delete()
                        continue
                else:
                        failed += 1

                        item.error_message = result["message"]
                        item.status = (
                            "FAILED"
                            if result.get("retry") else
                            "PENDING"
                        )
                item.save(update_fields=[
                    "last_attempt",
                    "error_message",
                    "status"
                ])
            log_status = SyncLog.SUCCESS if failed == 0 else SyncLog.PARTIAL

            self.mark_logs(log,log_status,
                           f"{synced} record(s) successfuly synced\n"
                           f"{failed} record(s) failed",
                           failed_count=failed,
                           synced_count=synced)
            

        except Timeout:
            error = "connection timeout"
            self.mark_items(items,error,SyncQueue.PENDING) 
            self.mark_logs(log,SyncLog.FAILED,error,failed_count=items.count())
        except ConnectionError:
            error = "Unable to connect to the cloud server"
            self.mark_items(items,error,SyncQueue.PENDING)
            self.mark_logs(log,SyncLog.FAILED,error,failed_count=items.count())
        except HTTPError as e:
            error = str(e)
            self.mark_items(items,error,SyncQueue.FAILED)
            self.mark_logs(log,SyncLog.FAILED,error,failed_count=items.count())

        except RequestException as e:
            error = str(e)
            self.mark_items(items,error,SyncQueue.FAILED) 
            self.mark_logs(log,SyncLog.FAILED,error,failed_count=items.count())
       
        except Exception as e:
            error = str(e)
            self.mark_items(items,error,SyncQueue.FAILED)
            self.mark_logs(log,SyncLog.FAILED,error,failed_count=items.count())

        
        




# Create your views here.
