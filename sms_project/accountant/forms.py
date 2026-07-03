from django import forms 
from .models import Accountant

class AddAccountantForm(forms.ModelForm):
    class Meta:
        model = Accountant
        fields = ['first_name','last_name','accountant_num']

class EditAccountantForm(forms.ModelForm):
    class Meta:
        model = Accountant
        fields = ['first_name','last_name','accountant_num']





