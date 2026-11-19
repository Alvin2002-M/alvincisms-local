from django.urls import path
from message.web.views import (PushMessage,DeliveryMessage,create_multiple_messages,
                               create_class_messages,create_stream_messages,list_for_messaging)

app_name = "message"


def send_message(request):
    service = PushMessage()
    return service.push_sms(request)

def deliver_message(request):
    service = DeliveryMessage()
    return service.get_delivery(request)


urlpatterns = [path("message/send-message",send_message,name="push_message"),
               path("message/get-message-delivery",deliver_message,name="deliver_message"),
               path("message/send-stream-message/<uuid:stream_id>/",create_stream_messages,name="create_stream_messages"),
               path("message/send-class-message/<uuid:class_id>/",create_class_messages,name="create_class_messages"),
               path("message/send-multiple-message/",create_multiple_messages,name="create_multiple_messages"),
               path("message/listing_send_message/",list_for_messaging,name="list_for_messaging")]