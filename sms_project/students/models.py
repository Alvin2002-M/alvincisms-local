from django.db import models
from accounts.models import CustomUser
from sync.models import SyncQueue
from core.models import BaseModel






class Student(BaseModel):

    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE,null=True)
    name = models.CharField(max_length=200,null=True)
    admission_num = models.CharField(max_length=10,unique=True)
    gender = models.CharField(blank=True,null=True)
    age = models.IntegerField()
    admission_date = models.DateField(null=True)
    student_class = models.ForeignKey("teachers.Class",on_delete=models.CASCADE,null=True)
    stream = models.ForeignKey("teachers.Stream",on_delete=models.CASCADE ,max_length=20,null=True)
    parent_phone = models.IntegerField()
    parent_name = models.CharField(blank=True,null=True)
    parent_relationship = models.CharField(blank=True,null=True)
    date_of_birth = models.DateField(null= True)
    medical_notes = models.CharField(blank=True,null=True)
    special_needs = models.CharField(blank=True,null=True)
    home_area = models.CharField(blank=True,null=True)
    alternative_phone = models.CharField(blank=True,null=True)
    active = models.BooleanField(default=True)
    

    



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



class AdmissionSettings(BaseModel):

    prefix = models.CharField(max_length=10,default = "ADM")
    digits = models.PositiveIntegerField(default=4)
    separator = models.CharField(default="/")
    


    



    


    
   





# Create your models here.
