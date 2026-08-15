from .models import License
from datetime import date,timedelta
from grading.models import SchoolConfig
from rest_framework.response import Response
from rest_framework.decorators import api_view

def license_status():


       license = License.objects.first()

       if not license:
           pass
       else:
         today = date.today
         grace_end = today + timedelta(days=license.grace_days)




         if today <= license.expiry_date:
            return "ACTIVE"
    
         elif today <= grace_end:
            return "GRACE"
    
         return "EXPIRED"

    


    