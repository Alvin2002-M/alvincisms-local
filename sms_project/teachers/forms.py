from django import forms
from .models import TeacherAssignment,Teacher,ClassTeacher,Class,Stream
from results.models import Subject
from django.urls import reverse_lazy
from uuid import UUID
from students.models import EducationLevel

class TeacherForm(forms.ModelForm):
    class Meta:
        model = TeacherAssignment
        fields = "__all__"

    def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs)

            classes_exists = Class.Objects.exists()
            subject_exists = Subject.objects.exists()

            if not classes_exists :
                self.fields["student_class"].queryset = Class.objects.none()
                self.fields["student_class"].help_text = "no classes available. please create classes first."
            

            if not subject_exists:
                self.fields["subject"].queryset= Subject.objects.none()
                self.fields["subject"].help_text = "no subjects available .please create subjects"


    
            self.fields["subject"].queryset = Subject.objects.none()

            student_class_id = self.data.get("student_class")

            if student_class_id:
                try:
                    class_obj = Class.objects.get(uuid=UUID(student_class_id))
                    self.fields["subject"].queryset = Subject.objects.filter(
                        level_subjects__level = class_obj.education_level
                    )
                except (ValueError,Class.DoesNotExist):
                    self.fields["subject"].queryset = Subject.objects.none()
                    self.add_error("student_class","Invalid class selected")
            elif self.instance and getattr(self.instance,"student_class",None):
                class_obj = self.instance.student_class
                self.fields["subject"].queryset = Subject.objects.filter(
                    level_subjects__level = class_obj.education_level
                )

        

class AddTeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = "__all__"
class EditTeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = "__all__"
class EditAssignmentForm(forms.ModelForm):
    class Meta:
        model = TeacherAssignment
        fields = "__all__"
class EditClassTeacherForm(forms.ModelForm):
    class Meta:
        model = ClassTeacher
        fields = "__all__"
class AddClassTeacherForm(forms.ModelForm):
    class Meta:
        model = ClassTeacher
        fields = "__all__"
class AddClassForm(forms.ModelForm):
    class Meta:
        model = Class
        fields = '__all__'

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)

        level_exists = EducationLevel.objects.exists()

        if not level_exists:
            self.fields["education_level"].queryset = EducationLevel.objects.none()
            self.fields["education_level"].help_text ="please add education levels"

        

        

    
class AddStreamForm(forms.ModelForm):
    class Meta:
        model = Stream
        fields = '__all__'



