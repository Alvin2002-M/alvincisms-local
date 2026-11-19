from django.core.exceptions import PermissionDenied
from .models import CustomUser
from django.http import HttpResponseForbidden
from license.services import license_status

def role_required(role):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if request.user.is_authenticated and request.user.role == role:
               return view_func(request, *args, **kwargs)
            raise PermissionDenied()
        return wrapper
    return decorator


def require_active_license(view_func):
    def wrapper(request,*args,**kwargs):
        status = license_status()
        if status == "EXPIRED":
            return HttpResponseForbidden(
                "System currently not allowimg writing"
            )
        return view_func(request,*args,**kwargs)
    return wrapper  

            
            
            
            