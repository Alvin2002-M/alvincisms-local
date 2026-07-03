from django import forms
from results.models import Exam,Subject


class ExamForm(forms.ModelForm):
    class Meta:
         model = Exam
         fields = ['name','term','year']

class SubjectForm(forms.ModelForm):
     class Meta:
          model = Subject
          fields ='__all__'

   