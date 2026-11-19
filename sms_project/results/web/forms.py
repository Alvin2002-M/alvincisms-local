from django import forms
from results.models import Exam,Subject,Assessment,Task


class ExamForm(forms.ModelForm):
    class Meta:
         model = Exam
         fields = ['name','term','year']

class SubjectForm(forms.ModelForm):
     class Meta:
          model = Subject
          fields ='__all__'

class AssessForm(forms.ModelForm):
     class Meta:
          model = Assessment
          fields = '__all__'

class TaskForm(forms.ModelForm):
     class Meta:
          model = Task
          fields = '__all__'

   