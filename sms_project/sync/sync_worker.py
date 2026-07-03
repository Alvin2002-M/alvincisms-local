from rest_framework import status
from django import requests
from requests.exceptions import (Timeout,ConnectionError,HTTPError,RequestException)
from rest_framework.response import Response
from .models import SyncLog,SyncQueue
from django import timezone
    
class SyncPusher():
    CLOUD_URL = "https://"
    
    def __init__(self,endpoint = CLOUD_URL,token = None,source = "local-server"):
        self.endpoint = endpoint
        self.token = token
        self.source = source

    def push_unsynced_data(self):

        log = SyncLog.objects.create(status = 'RUNNING')
        items = SyncQueue.objects.filter(status__in =["PENDING","FAILED"])

        if not items:
            log.status = "SUCCESS"
            log.finished_at = timezone.now()
            log.message = "No items available for syncing"
            log.save()

            return Response({"message":log.message},
                            status = status.HTTP_200_OK)
        
        batch = []

        for item in items:
            batch.append({
                "queue_id":str(item.id),
                "app":item.app_label,
                "model":item.model_name,
                "object_id":str(item.object_id),
                "action":item.sction,
                "data":item.payload,
                "source":self.source
            })
        
        headers = {"content-type":"Application/json"}

        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        try:
            response = requests.post(self.endpoint,json=batch,headers = headers,timeout=10)
            response.raise_for_status()
            results = response.json()

            failed = 0
            synced = 0

            for result in results:
                try:
                   item = SyncQueue.objects.get(id = result["queue_id"])
                   item.last_attempt = timezone.now()
    
                   if result["success"]:
                      item.delete()
                      synced += 1
                   else:
                      failed += 1

                      item.error_message = result.get("message","")
                      item.status = (
                          "FAILED"
                          if item.error_message not in[] else
                          "PENDING"
                      )

                      item.save()
                except SyncQueue.DoesNotExist:
                    continue
            
            log.status = "SUCCESS" if failed == 0 else "CONNECTED"
            log.finished_at = timezone.now()
            log.failed_count = failed 
            log.synced_count = synced
            log.message = (
                f"{synced} record(s) have been synchronized"
                f"{failed} record(s) have failed"
            )
            log.save()

            return Response({"message":log.message},
                            status = status.HTTP_200_OK)
        
        except Timeout:
            error = "Connection timeout"
        except ConnectionError:
            error = "Unable to connect to the cloud server"
        except HTTPError as e:
            error = str(e)
        except RequestException as e:
            error = str(e)
        except Exception as e:
            error = str(e)

        for item in items:
            item.last_attempt = timezone.now()

            item.error_message = error
            item.status




