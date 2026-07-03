from rest_framework import serializers
from accountant.models import Accountant

class AccountantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Accountant
        fields = "__all__"