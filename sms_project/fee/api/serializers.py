from rest_framework import serializers
from fee.models import StudentFee,FeeCategory,FeePayment,FeeList

class StudentFeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentFee
        fields = "__all__"

class FeeCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = FeeCategory
        fields = "__all__"

class FeeListSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeeList
        fields = "__all__"

class FeePaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeePayment
        fields = "__all__"



