from django import forms
from .models import AcademicSetting,GradeBoundary,LevelBoundary
from results.models import Assessment

class AcademicSettingsForm(forms.ModelForm):
    class Meta:
        model = AcademicSetting
        fields = "__all__"#,'show_position','pass_mark']

class LevelBoundaryForm(forms.ModelForm):
    class Meta:
        model = LevelBoundary
        fields = "__all__"


class GradeBoundaryForm(forms.ModelForm):
    class Meta:
        model = GradeBoundary
        fields = "__all__"

class AddAssessmentForm(forms.ModelForm):
    class Meta:
        model = Assessment
        fields = "__all__"

