from django import forms
from .models import Attlist

class AttForm(forms.ModelForm):
    class Meta:
        model = Attlist
        fields = ['name','date','term','year']