from rest_framework import serializers
from results.models import Exam,Subject,AssessmentType,AssessmentResults


class ExamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exam
        fields = "__all__"

class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        modell = Subject
        fields = "__all__"

class AssessmentTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssessmentType
        fields = "__all__"

class AssessmentResultsSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssessmentResults
        fields = "__all__"
        