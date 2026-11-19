from django.db import models
from students.models import Student
from core.models import BaseModel
#from grading.models import School


class Subject(BaseModel):
    name = models.CharField(max_length=50)
    code = models.CharField(max_length=50,unique=True)


    def __str__(self):
        return self.name



    

class Assessment(BaseModel):
     #school = models.ForeignKey(School,on_delete=models.CASCADE)
     name = models.CharField(max_length=50)
     description = models.CharField(blank=True,null=True)
     date = models.DateTimeField(auto_now_add = True)
     subject = models.ForeignKey("results.Subject",on_delete=models.CASCADE)
     stream = models.ForeignKey("teachers.Stream",on_delete=models.CASCADE)
     is_delete = models.BooleanField(default=False)

     SCORING_CHOICES = [("direct","DIRECT"),
                        ('tasks',"TASKS")] 

     scoring_method = models.CharField(max_length=10,choices=SCORING_CHOICES,default="DIRECT")
     max_score = models.DecimalField(decimal_places=2,max_digits=5)
     order = models.PositiveIntegerField()

     def __str__(self):
         return f"({self.name})({self.description})"

class Task(BaseModel):
    name = models.CharField(max_length = 50)
    assessment = models.ForeignKey(Assessment,on_delete=models.CASCADE,related_name = "tasks")
    max_score = models.PositiveIntegerField()
    date = models.DateTimeField(auto_now_add=True)
    is_delete = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} {self.assessment.name}"

class TaskResults(BaseModel):
    student = models.ForeignKey("students.Student",on_delete = models.CASCADE,related_name="task_results")
    task = models.ForeignKey(Task,on_delete=models.CASCADE,related_name="results")
    score = models.DecimalField(max_digits=5,decimal_places=2)

    def __str__(self):
        return f"{self.student.name} {self.task.name}"

class AssessResults(BaseModel):
    student = models.ForeignKey("students.Student",on_delete=models.CASCADE)
    assessment = models.ForeignKey(Assessment,on_delete=models.CASCADE)
    score = models.DecimalField(max_digits=5,decimal_places=2)

    def __str__(self):
        return f"{self.student.name} {self.assessment.name}"




class Exam(BaseModel):
    name = models.CharField(max_length=50)
    term = models.CharField(max_length=50)
    year = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.name}-{self.year}-{self.term}"



class AssessmentResults(BaseModel):
    student = models.ForeignKey(Student,on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject,on_delete=models.CASCADE)
    assessmenttype = models.ForeignKey(Assessment,on_delete=models.CASCADE)
    score = models.FloatField(default=0)
    exam = models.ForeignKey(Exam,on_delete=models.CASCADE,null=True)

    class meta:
        unique_together = ["student","subject","assessmenttype","exam"]

    def __str__(self):
        return f"{self.student}-{self.subject}-{self.assessmenttype}:{self.exam}"




# Create your models here.
