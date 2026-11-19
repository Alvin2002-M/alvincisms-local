from django.db import models
from core.models import BaseModel
import secrets




class AcademicSetting(BaseModel):
    CALCULATION_METHODS = [
        ('weighted', 'Weighted'),
        ('average', 'Average'),
        ('sum', 'Sum'),
    ]

    #RANK_MODES = [
       # ('none', 'No Ranking'),
        #('mean', 'Mean Score'),
        #('points', 'Grade Points'),
        #('total', 'Total Marks'),
        #('competency', 'Competency Level'),
    #]

    CURRICULUM_TYPES = [
        ('cbc', 'CBC'),
        ('844', '8-4-4'),
        ('igcse', 'IGCSE'),
        ('other', 'Other'),
    ]

    SCHOOL_TYPES = [('pre primary','PRE PRIMARY'),
                    ('primary','PRIMARY'),
                    ('junior secondary','JUNIOR SECONDARY'),
                    ('senior secondary','SENIOR SECONDARY'),
                    ('comprehensive','COMPREHENSIVE')]

    #ROUNDING_MODES = [
        #('whole', 'Whole Number'),
        #('one_decimal', '1 Decimal Place'),
        #('two_decimal', '2 Decimal Places'),
        #('none', 'No Rounding'),
    #]

    school_type = models.CharField(max_length=30,choices = SCHOOL_TYPES,default='comprehensive')
    
    school_name = models.CharField(max_length=500,null=True)
    
    curriculum_type = models.CharField(
        max_length=20,
        choices=CURRICULUM_TYPES,
        default='cbc'
    )

    calculation_method = models.CharField(
        max_length=20,
        choices=CALCULATION_METHODS,
        default='weighted'
    )

    school_motto = models.CharField(max_length = 1000,null=True,blank=True)
    school_vision = models.CharField(max_length = 1000,null=True,blank=True)


    expected_levels = models.PositiveBigIntegerField(null=True,blank=True)
    expected_subjects = models.PositiveIntegerField(null=True,blank=True)
    expected_classes  = models.PositiveIntegerField(null=True,blank=True)
    expected_streams = models.PositiveIntegerField(null=True,blank=True)

    phone = models.CharField(max_length=50,unique=True,blank=True,null=True)

    email = models.CharField(max_length=50,unique=True,blank=True,null=True)

    api_token = models.CharField(max_length =100,unique=True,blank=True,null=True)

    def save_api_key(self,*args,**kwargs):
           if not self.api_token:
               self.api_token = secrets.token_urlsafe(50)
           super().save(self,**kwargs)
    

    #rank_mode = models.CharField(
        #max_length=20,
        #choices=RANK_MODES,
        #default='none'
    #)

    #show_position = models.BooleanField(default=False)

    #round_scores = models.BooleanField(default=True)

    ##rounding_mode = models.CharField(
        #max_length=20,
        #choices=ROUNDING_MODES,
        #default='whole'
    #)

    #pass_mark = models.DecimalField(
        #max_digits=5,
        #decimal_places=2,
        #default=None
    #)

    #use_subject_weights = models.BooleanField(default=True)

    #include_attendance_in_report = models.BooleanField(default=True)

    #include_teacher_comments = models.BooleanField(default=True)

    #auto_publish_results = models.BooleanField(default=False)

    #created_at = models.DateTimeField(auto_now_add=True)

    #updated_at = models.DateTimeField(auto_now=True)

    #class Meta:
        #verbose_name = "School Result Setting"
        #verbose_name_plural = "School Result Settings"

    def __str__(self):
        return f" Result Settings-{self.curriculum_type}"
    

    
       
class GradeBoundary(BaseModel):
    #school = models.ForeignKey(School, on_delete=models.CASCADE)

    grade = models.CharField(max_length=5)
    min_score = models.FloatField()
    max_score = models.FloatField(null=True) 
    points = models.IntegerField(default=0)

class LevelBoundary(BaseModel):
    #school = models.ForeignKey(School, on_delete=models.CASCADE)
    LEVEL_NAMES = [('EXCEEDING EXPECTATION', 'exceeding expectation'),
                   ('MEETING EXPECTATION', 'meeting expectation'),
                   ('APPROACHING EXPECTATION', 'approaching expectation'),
                   ('BELOW EXPECTATION', 'below expectation'),
                   ('NOT APPLICABLE', 'not applicable')
    ]

    level = models.CharField(max_length=50)
    min_score = models.FloatField()
    max_score = models.FloatField(null=True)
    meaning = models.CharField(max_length=50,choices = LEVEL_NAMES ,default="not applicable")
    points = models.IntegerField(default=0)
# Create your models here.

