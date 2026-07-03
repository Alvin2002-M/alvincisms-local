from django.shortcuts import render,redirect,get_object_or_404
from django.views.decorators.csrf import csrf_exempt
import json
from students.models import Student
from django.http import JsonResponse
from django import requests

@csrf_exempt 
def sync_endpoint(request):
    if request.method == "POST":
        data = json.loads(request.body)

        model = data["model"]
        payload = data["data"]

        if model == "Student":
            Student.objects.update_or_create(
                id = payload["id"],
                defaults = {"name":payload["name"],
                            "admission_num":payload["admission_num"],
                            "student_class":payload["student_class"],
                            "stream":payload["stream"],
                            "phone_no":payload["phone_no"]
                }
            )
                                                          
    return JsonResponse({"status":"ok"})


# Create your views here.
