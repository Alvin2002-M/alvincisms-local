from django.shortcuts import render
from .models import OutGoingSms,SmsLogs,LogDelivery,SmsAccount
import requests
from sync.services import create_headers
from django.utils import timezone
from requests.exceptions import(Timeout,ConnectionError,RequestException,HTTPError)
from django import settings
from rest_framework.decorators import api_view
from rest_framework import status


class PushMessage():
    

    def __init__(self,endpoint=settings.CLOUD_URL,source="alvincisms.local"):
        self.endpoint = endpoint
        self.source = source

    def mark_items(self, items, message, status):
        for item in items:
            item.last_attempt = timezone.now()
            item.error_message = message
            item.status = status
            item.save(update_fields = [
                "last_attempt",
                "error_message",
                "status",
                
            ])

    def fill_logs(self,log,status,message,failed_count=0,synced_count=0):
        log.status = status
        log.message = message
        log.finished_at = timezone.now()
        log.failed_count = failed_count
        log.synced_count = synced_count
        log.save(update_fields = [
            "status",
            "message",
            "finished_at",
            "failed_count",
            "synced_count",

        ])
         

    def push_sms(self,request):
        log = SmsLogs.objects.create(status = SmsLogs.RUNNING)
        items = OutGoingSms.objects.filter(status__in = [OutGoingSms.PENDING,OutGoingSms.FAILED])
        account = SmsAccount.objects.first()
        headers = create_headers(request)

        if not items.exists():
            self.fill_logs(log,SmsLogs.SUCCESS,"No items found for synchronization"
                           )
            return {
                "success":True,
                "message":"No items found for synchronization"
            }
        
        batch = []
        for item in items:
           batch.append({
                "message_id":item.id,
                "phone":item.phone,
                'message':item.message,
            })

        try:
           response = requests.post(self.endpoint,json=batch,headers=headers,timeout=45)
           response.raise_for_status()
           info=response.json()
          
           

           failed = 0
           synced = 0
           results = info.get("results",[])
           summary = info.get("summary",{})

           
           for result in results:
               try:
                 item = OutGoingSms.objects.get(id = result.get("return_id"))
                 
               except OutGoingSms.DoesNotExist:
                            continue
               item.last_attempt = timezone.now()
               item.message_id = result.get("message_id")

               if result.get("success"):
                   synced += 1
                   item.status = OutGoingSms.PROCESSED
                   item.error_message = ""
                   
               else:
                    failed += 1

                    message = result.get("status","Uknown status")

                    item.error_message = message
                    item.status = (
                            OutGoingSms.PENDING
                            if result.get("retry") else
                            OutGoingSms.FAILED
                        )
               item.save(update_fields=["last_attempt",
                                        "message_id",
                                        "status",
                                        "error_message"])
           account.sms_balance = summary.get("sms_remaining",account.sms_balance)
           account.credit_balance = summary.get("credit_remaining",account.credit_balance)
                      
           account.save(update_fields=[
                           "sms_balance",
                           "credit_balance"
                      ])
           log_status = (SmsLogs.SUCCESS if failed == 0 else
                         SmsLogs.PARTIAL)
               
               
           self.fill_logs(log,log_status,
                          f"{synced} record(s) have been successfully sent\n"
                          f"{failed} record(s) failed",failed_count=failed,synced_count=synced)
    

        except Timeout:
            error = "connection timeout"
            self.mark_items(items,error,OutGoingSms.PENDING) 

            self.fill_logs(log,SmsLogs.FAILED,error,failed_count=items.count())
        except ConnectionError:
            error = "Unable to connect to the cloud server"
            self.mark_items(items,error,OutGoingSms.PENDING)

            self.fill_logs(log,SmsLogs.FAILED,error,failed_count=items.count())

        except HTTPError as e:
            error = str(e)
            self.mark_items(items,error,OutGoingSms.FAILED)

            self.fill_logs(log,SmsLogs.FAILED,error,failed_count=items.count())

        except RequestException as e:
            error = str(e)
            self.mark_items(items,error,OutGoingSms.FAILED) 

            self.fill_logs(log,SmsLogs.FAILED,error,failed_count=items.count())
       
        except Exception as e:
            error = str(e)
            self.mark_items(items,error,OutGoingSms.FAILED)

            self.fill_logs(log,SmsLogs.FAILED,error,failed_count=items.count())


class DeliveryMessage():
   def __init__(self,endpoint=settings.CLOUD_URL,source="alvincisms.local"):
       self.endpoint = endpoint
       self.source = source

   def mark_logs(self,log,status,message,delivered_count=0,not_delivered_count=0,failed=0,total = 0):
       log.status = status
       log.message = message
       log.delivered_count = delivered_count
       log.not_delivered_count = not_delivered_count
       log.failed_count = failed
       log.last_checked = timezone.now()
       log.total = total
       log.save(update_fields = [
            "status",
            "message",
            "delivered_count",
            "not_delivered_count",
            "failed_count",
            "last_checked",
            "total"
       ])

   def get_delivery(self,request):
       headers = create_headers(request)
       log = LogDelivery.objects.create(status=LogDelivery.RUNNING)

       delivered = 0
       not_delivered = 0
       missing =0
       total_count = 0
       infos = []

       try:
           response = requests.get(self.endpoint,headers=headers,timeout=45) 

           response.raise_for_status()

           data = response.json()

           infos = data.get("messages",[])

           
           
           for info in infos:
              total_count += 1
              try:

                 sms = OutGoingSms.objects.get(message_id = info.get("message_id"))
              except OutGoingSms.DoesNotExist:
                               missing += 1

              sms.delivery_status = info.get("status")
              sms.status = OutGoingSms.SENT
              sms.save(update_fields=["delivery_status",
                                         "status"])

              if info.get("status") == "Success":
                   delivered += 1
              else:
                   not_delivered += 1

              
           message = (f"{delivered} messages were sent and delivered\n"
                          f"{not_delivered} messages were sent and were not delivered\n")
           if missing > 0:
                  message += (f"\n{missing} message(s) do not exist due to bad message_id\n"
                              "hence no delivery report")

           self.mark_logs(log,LogDelivery.PARTIAL if missing > 0  else LogDelivery.SUCCESS,
                          message,                    
                          delivered_count=delivered,
                          not_delivered_count=not_delivered,
                          failed = missing,
                          total = total_count)


           return {
                "success":True,
                "message":"Delivery status synchronized successfully",
                "count":len(infos)
            }

       except Timeout:
          self.mark_logs(log,LogDelivery.FAILED,"Cloud server request time out hence not able to get delivery report")
          return{
              "success":False,
              "message":"Cloud server request time out"
          }
       except ConnectionError:
          self.mark_logs(log,LogDelivery.FAILED,"Could not connect to cloud server hence not able to get delivery report")
          return{
              "success":False,
              "message":"Could not connect to cloud server"
          }
       except HTTPError as e:
           self.mark_logs(log,LogDelivery.FAILED,"cloud server return an HTTP error hence not able to get delivery report")
           return{
               "success":False,
               "message":"cloud server return an HTTP error",
               "error":str(e)
           }
       except RequestException as e:
           self.mark_logs(log,LogDelivery.FAILED,"request to cloud server failed hence not able to get delivery report")
           return {
               "success":False,
               "message":"request to cloud server failed",
               "error":str(e)
           }

       except Exception as e:
           self.mark_logs(log,LogDelivery.FAILED,"unexpected error occurred hence not able to get a delivery report")
           return {
               "success":False,
               "message":"unexpected error occurred",
               "error":str(e)
           }
               


       

    
        
        


                   
               







# Create your views h