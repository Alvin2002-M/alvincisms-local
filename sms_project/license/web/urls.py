from django.urls import path
from license.web.views import LicenseEndpoint

app_name = "lock"


def fetch_license(request):
    service = LicenseEndpoint()
    return service.get_license(request)

urlpatterns = [path("license/get-license",fetch_license,name="fetch_license")]