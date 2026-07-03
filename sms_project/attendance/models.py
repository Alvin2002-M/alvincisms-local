from django.db import models
from students.models import Student
from django.utils import timezone
from core.models import BaseModel



class Attlist(BaseModel):
    name = models.CharField(max_length=20 ,null=True)
    date = models.DateField(default= timezone.now)
    term = models.CharField(max_length=20)
    year = models.IntegerField(null=True)

    def __str__(self):
        return f'{self.name}-{self.term}'
                                          

class Status(BaseModel):
    name = models.CharField(max_length=20,null=True)

    def __str__(self):
        return self.name




class Attendance(BaseModel):
    student = models.ForeignKey(Student,on_delete=models.CASCADE)   
    status = models.ForeignKey(Status,on_delete=models.CASCADE,null=True)
    attlist = models.ForeignKey(Attlist,on_delete=models.CASCADE,null=True)   
    tick = models.CharField(max_length=20,null=True)

    class Meta:
        unique_together = ["student","status","attlist"]


    def __str__(self):
        return f"{self.student}-{self.attlist}-{self.status}"
    



# Create your models here.
