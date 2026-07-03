from rest_framework import APIView
from rest_framework.response import Response
from lock.models import Subscription


class LicenseEndpoint(APIView):

    def get_license(self,request):
        api_key = request.headers.get("API_KEY")
        school = school.objects.get(api_key=api_key)
        subscription = Subscription.objects.get(school=school)

        return Response({"status":subscription.status,
                         "expiry":subscription.expiry_date,
                         "grace":subscription.grace_days})