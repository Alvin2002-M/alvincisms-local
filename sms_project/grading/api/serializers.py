from rest_framework import serializers
from grading.models import AcademicSettings,GradeBoundary,LevelBoundary

class AcademicSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicSettings
        fields = "__all__"

class GradeBoundarySerializer(serializers.ModelSerializer):
    class Meta:
        model = GradeBoundary
        fields = "__all__"

class LevelBoundarySerializer(serializers.ModelSerializer):
    class Meta:
        model = LevelBoundary
        fields = "__all__"


