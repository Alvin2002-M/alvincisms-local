from django import forms
from .models import Student,EducationLevel
from results.models import Subject


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['first_name','last_name','admission_num','age','student_class',
                  'stream','parent_phone','date_of_birth']
class StudentUploadForm(forms.Form):
    fields = forms.FileField

class StudentAdd(forms.ModelForm):
    class Meta:
        model = Student
        fields = "__all__"

class EducationlevelForm(forms.ModelForm):
      subjects = forms.ModelMultipleChoiceField(
        queryset = Subject.objects.all(),  
        widget = forms.CheckboxSelectMultiple()
      )

      class Meta:
         model = EducationLevel
         fields = ["name","subject_no"]

      def clean(self):
            cleaned_data = super().clean()

            subjects = cleaned_data.get("subjects")
            subjects_no = cleaned_data.get("subject_no")

        
            if subjects and len(subjects)  != subjects_no:
                raise forms.ValidationError(f"please select {subjects_no} subjects as required")
            
            return cleaned_data
      def __init__(self,*args,**kwargs):
         super().__init__(*args,kwargs)

         subjects_exists = Subject.objects.exists()

         if not subjects_exists:
            self.fields["subjects"].queryset = Subject.objects.none()
            self.fields["subjects"].help_text = "Please add subjects to create education levels"
         


