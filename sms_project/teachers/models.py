from django.db import models
from accounts.models import CustomUser
from results.models import Subject
from core.models import BaseModel


class Teacher(BaseModel):
    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE,null=True,blank=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    full_name = models.CharField(max_length=200,null=True)
    phone = models.IntegerField(unique=True,null=True)
    staff_no = models.CharField(max_length=20,unique=True)

    def save(self, *args, **kwargs):
          
          self.full_name = f"{self.first_name} {self.last_name}"
          super().save(*args, **kwargs)
          



    def __str__(self):
      return f"{self.first_name}-{self.last_name}-({self.staff_no})"

class Class(BaseModel):
    name = models.CharField(max_length=10)
    education_level = models.ForeignKey(
        "students.EducationLevel",
        on_delete=models.CASCADE,
        related_name='grades',
        null=True
    )
    next_class = models.ForeignKey("self",
                                   on_delete=models.SET_NULL,
                                   blank=True,
                                   null=True,
                                   related_name="previous_class")

    
    def __str__(self):
        return self.name

class Stream(BaseModel):
    name = models.CharField(max_length=20)
    student_class = models.ForeignKey(Class,on_delete=models.CASCADE)

    def __str__(self):
        return self.name
    

    
class TeacherAssignment(BaseModel):
    teacher = models.ForeignKey(Teacher,on_delete=models.CASCADE)
    student_class = models.ForeignKey(Class,on_delete=models.CASCADE)
    stream = models.CharField(max_length=20,null=True)
    subject = models.ForeignKey(Subject,on_delete=models.CASCADE)
    
    @property
    def ed_level(self):
        return self.student_class.education_level


    

    def __str__(self):
        return f"{self.subject}-{self.student_class}-{self.stream}"

class ClassTeacher(BaseModel):
    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE,null=True,blank=True)
    teacher = models.ForeignKey(Teacher,on_delete=models.CASCADE,null=True)
    staff_no = models.CharField(max_length=20,unique=True)
    class_assigned = models.CharField(max_length=10)
    stream = models.CharField(max_length=10)
    phone  = models.IntegerField(null=True,unique=True)

    def __str__(self):
        return f"{self.teacher}-{self.class_assigned}-{self.stream}"

# Create your models here.
