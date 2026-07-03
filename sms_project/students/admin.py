from django.contrib import admin 
from .models import Student,EducationLevel,LevelSubject,ClassSubject


admin.site.register(Student)
admin.site.register(EducationLevel)
admin.site.register(LevelSubject)
admin.site.register(ClassSubject)


# Register your models here.
