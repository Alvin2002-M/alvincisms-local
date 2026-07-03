from rest_framework import APIView
from .sync_registry import SERIALIZERS_MAP,SyncSerializer
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
from .models import SyncQueue



class SyncAPIview(APIView):

    def post(self,request):

        serializer = SyncSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        app_label = data.get("app")
        model_name = data.get("model")
        object_id = data.get("object_id")
        action = data.get("action")
        payload = data.get("data")

        key = f"{app_label}.{model_name}"

        serializer_class = SERIALIZERS_MAP.get(key)
        results = []

        if not serializer_class:
            return Response(
                {"error":"Model not allowed"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            with transaction.atomic():
                model = serializer_class.Meta.model

                if action == "CREATE":
                    ser = serializer_class(data=payload)
                    ser.is_valid(raise_exception = True)
                    obj = ser.save()

                    results.append({
                        "action":"CREATE",
                        "status":"SYNCED",
                        "object_id":str(obj.id)
                    })

                elif action == "UPDATE":
                    instance = model.objects.get(id=object_id)

                    ser = serializer_class(instance,data=payload,partial=True)
                    ser.is_valid(raise_exception = True)
                    obj = ser.save()

                    results.append({
                        "action":"UPDATE",
                        "status":"SYNCED",
                        "Object_id":str(obj.id)
                    })

                elif action == "DELETE":
                    instance = model.objects.get(id=object_id)
                    instance.delete()

                    results.append({
                        "action":"DELETE",
                        "status":"SYNCED",
                        "object_id":str(object_id)

                    })
                # create log
                SyncQueue.objects.create(
                    app_label = app_label,
                    model_name = model_name,
                    object_id = object_id,
                    action = action,
                    payload = payload,
                    status = "SYNCED",
                )

        except Exception as e:
            results.append(
                {
                    "status":"FAILED",
                    "action":action,
                    "error":str(e)
                }
            )

            SyncQueue.objects.create(
                    app_label = app_label,
                    model_name = model_name,
                    object_id = object_id,
                    action = action,
                    payload = payload,
                    status = "FAILED",
                    error_message = str(e)
                )
            
            return Response(results,status=status.HTTP_400_BAD_REQUEST)
        return Response(results,status=status.HTTP_200_OK)



