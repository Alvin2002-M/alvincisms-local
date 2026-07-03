from api.serializers import AttendanceSerializer,AttlistSerializer,StatusSerializer

SYNC_SERIALIZERS = {"Attendance":AttendanceSerializer,
                    "Attlist":AttlistSerializer,
                    "Status":StatusSerializer}