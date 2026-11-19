from django.contrib import admin
from .models import Subject ,Assessment, AssessmentResults,Exam,Task,TaskResults,AssessResults

admin.site.register(Subject)
admin.site.register(Assessment)
admin.site.register(AssessmentResults)
admin.site.register(Exam)
admin.site.register(Task)
admin.site.register(TaskResults)
admin.site.register(AssessResults)

# Register your models here.
