from django.contrib import admin
from .models import Teacher,Class,Stream,TeacherAssignment,ClassTeacher

admin.site.register(Teacher)
admin.site.register(Class)
admin.site.register(Stream)
admin.site.register(TeacherAssignment)
admin.site.register(ClassTeacher)

# Register your models here.
