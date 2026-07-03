from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser,Staff
from students.models import Student


class UserRegisterForm(forms.Form):

    role = forms.ChoiceField(choices = CustomUser.ROLE_CHOICES)
    admission_num = forms.CharField(required = False)
    staff_no = forms.CharField(required = False)
    password1 = forms.CharField(widget = forms.PasswordInput)
    password2 = forms.CharField(widget = forms.PasswordInput)

    
    
    def clean(self):
        cleaned_data = super().clean()

        role = cleaned_data.get("role")
        admission_num = cleaned_data.get("admission_num")
        staff_no = cleaned_data.get("staff_no")
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")


        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("kindly repeat the passwords they dont match")

        if role == "student" and not admission_num:
            raise forms.ValidationError("admission_num", "admission_num required for students")
        if role != "student" and not staff_no:
            raise forms.ValidationError("staff_no", "Staff no required for all Staff members")

        return cleaned_data



    