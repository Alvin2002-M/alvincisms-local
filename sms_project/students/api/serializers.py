from rest_framework import serializers
from students.models import Student,EducationLevel,LevelSubject,ClassSubject


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = "__all__"

class EducationLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = EducationLevel
        fields = "__all__"

class LevelSubject(serializers.ModelSerializer):
    class Meta:
        model = LevelSubject
        fields = "__all__"

class ClassSubject(serializers.ModelSerializer):
    class Meta:
        model = ClassSubject
        fields = "__all__"