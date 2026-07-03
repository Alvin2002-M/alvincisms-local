from rest_framework import serializers
from attendance.models import Attlist,Status,Attendance


class AttlistSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attlist
        fields = "__all__"

class StatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Status
        fields = "__all__"

class AttendanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = "__all__"

