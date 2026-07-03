from django.contrib import admin
from .models import Subject ,AssessmentType, AssessmentResults,Exam

admin.site.register(Subject)
admin.site.register(AssessmentType)
admin.site.register(AssessmentResults)
admin.site.register(Exam)

# Register your models here.
