from django.contrib import admin 
from .models import Student,EducationLevel,LevelSubject,ClassSubject,AdmissionSettings


admin.site.register(Student)
admin.site.register(EducationLevel)
admin.site.register(LevelSubject)
admin.site.register(ClassSubject)
admin.site.register(AdmissionSettings)


# Register your models here.
