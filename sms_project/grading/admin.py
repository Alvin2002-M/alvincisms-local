from django.contrib import admin
from .models import AcademicSetting,GradeBoundary,LevelBoundary,SchoolConfig


#admin.site.register(School)
admin.site.register(AcademicSetting)
admin.site.register(GradeBoundary)
admin.site.register(LevelBoundary)
admin.site.register(SchoolConfig)
# Register your models here.
