from rest_framework import APIView
from rest_framework.response import Response
from license.models import Subscription
from django.conf import settings
import requests
from sms_project.sync.utils import create_headers
from license.models import License
from requests.exceptions import (Timeout,ConnectionError,HTTPError,RequestException)
from django.utils import timezone

class LicenseEndpoint:
    def __init__(self,endpoint=f"{settings.CLOUD_URL}/license/push-license/",source = settings.SOURCE,timeout=settings.SYNC_TIMEOUT):
        self.endpoint = endpoint
        self.source = source
        self.timeout = timeout

    def mark_license(self,license,check_status,error):
        license.check_status = check_status
        license.error = error
        license.last_checked = timezone.now()
        license.save(update_fields =[
            "check_status",
            "error",
            "last_checked"
        ])


    def get_license(self,request):
        headers = create_headers(request)
        license = License.objects.first()
        try:
            response = requests.get(self.endpoint,params={"source":self.source},headers=headers,timeout=self.timeout)
            response.raise_for_status()
            data = response.json()

            expiry = data.get("expiry")
            grace = data.get("grace")
            status = data.get("status")

            license.expiry_date = expiry
            license.grace_days = grace
            license.status = status
            license.last_verified = timezone.now()
            license.check_status = License.SUCCESS
            license.last_checked = timezone.now()

            license.save(update_fields=[
                "expiry_date",
                "grace_days",
                "status",
                "last_verified",
                "check_status",
                "last_checked"

            ])

        except Timeout:
            self.mark_license(license,License.FAILED,"Your network is slow ,Connection time expired")
        except ConnectionError:
            self.mark_license(license,License.FAILED,"Could not connect to the cloud server.Please check your network.")
        except HTTPError as e:
            self.mark_license(license,License.FAILED,str(e))
        except RequestException as e:
            self.mark_license(license,License.FAILED,str(e))
        except ValueError as e:
            self.mark_license(license,License.FAILED,str(e))
        except Exception as e:
            self.mark_license(license,License.FAILED,str(e)) 



# Create your views here.
