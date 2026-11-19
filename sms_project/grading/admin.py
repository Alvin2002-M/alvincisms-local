from django.contrib import admin
from .models import AcademicSetting,GradeBoundary,LevelBoundary


#admin.site.register(School)
admin.site.register(AcademicSetting)
admin.site.register(GradeBoundary)
admin.site.register(LevelBoundary)

# Register your models here.
