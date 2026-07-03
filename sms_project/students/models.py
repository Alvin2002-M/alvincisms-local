from django.db import models
from accounts.models import CustomUser
from sync.models import SyncQueue
from core.models import BaseModel




class Student(BaseModel):

    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE,null=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    full_name = models.CharField(max_length=200,null=True)
    admission_num = models.CharField(max_length=10,unique=True)
    age = models.IntegerField()
    admission_date = models.DateField(null=True)
    student_class = models.ForeignKey('teachers.Class',on_delete=models.CASCADE,null=True)
    stream = models.CharField(max_length=20)
    parent_phone = models.IntegerField()
    date_of_birth = models.DateField()
    active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
       self.full_name = f"{self.first_name} {self.last_name}"
       super().save(*args, **kwargs)



    @property  
    def ed_level(self):
         if self.student_class and self.student_class.education_level:
            return self.student_class.education_level.name
         return "Not assigned"

    

    def __str__(self):
          return f"{self.first_name}{self.last_name}({self.admission_num})"

class EducationLevel(BaseModel):
   LEVEL_CHOICES = [('PRE PRIMARY','PRE PRIMARY'),
                    ('PRIMARY','PRIMARY'),
                    ('JUNIOR SECONDARY','JUNIOR SECONDARY'),
                    ('SENIOR SECONDARY','SENIOR SECONDARY')]

   name = models.CharField(choices=LEVEL_CHOICES)
   subject_no = models.IntegerField(null=True)
   

   def __str__(self):
       return self.name

class LevelSubject(BaseModel):
    level = models.ForeignKey('students.EducationLevel', on_delete=models.CASCADE,related_name='level_subjects')
    subject = models.ForeignKey('results.Subject', on_delete=models.CASCADE)

    class Meta:
        unique_together = ('level', 'subject')

class ClassSubject(BaseModel):
    grade = models.ForeignKey('teachers.Class', on_delete=models.CASCADE,related_name='class_subjects')
    subject = models.ForeignKey('results.Subject', on_delete=models.CASCADE)

    class Meta:
        unique_together = ('grade', 'subject')


    



    


    
   





# Create your models here.
