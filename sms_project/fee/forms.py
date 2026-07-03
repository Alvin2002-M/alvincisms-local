from django import forms
from .models import FeePayment ,FeeList,FeeCategory

class PaymentForm(forms.ModelForm):
    class Meta:
        model = FeePayment
        fields ="__all__"


class FeeForm(forms.ModelForm):
    class Meta:
        model = FeeList
        fields = "__all__"

class AddFeeCategoryForm(forms.ModelForm):
    class Meta:
        model = FeeCategory
        fields = "__all__"