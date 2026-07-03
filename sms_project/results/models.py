from django.db import models
from students.models import Student
from core.models import BaseModel
#from grading.models import School


class Subject(BaseModel):
    name = models.CharField(max_length=50)
    code = models.CharField(max_length=50,unique=True)


    def __str__(self):
        return self.name

class AssessmentType(BaseModel):
     #school = models.ForeignKey(School,on_delete=models.CASCADE)
     name = models.CharField(max_length=50)
     weight = models.FloatField(default=0)
     order = models.IntegerField(default=1)

     def __str__(self):
         return f"({self.name})({self.weight})"

    

class Exam(BaseModel):
    name = models.CharField(max_length=50)
    term = models.CharField(max_length=50)
    year = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.name}-{self.year}-{self.term}"



class AssessmentResults(BaseModel):
    student = models.ForeignKey(Student,on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject,on_delete=models.CASCADE)
    assessmenttype = models.ForeignKey(AssessmentType,on_delete=models.CASCADE)
    score = models.FloatField(default=0)
    exam = models.ForeignKey(Exam,on_delete=models.CASCADE,null=True)

    class meta:
        unique_together = ["student","subject","assessmenttype","exam"]

    def __str__(self):
        return f"{self.student}-{self.subject}-{self.assessmenttype}:{self.exam}"




# Create your models here.
