from api.serializers import ClassSerializer,StreamSerializer,TeacherAssignmentSerializer,TeacherSerializer,ClassTeacherSerializer

SYNC_SERIALIZERS = {"Class":ClassSerializer,
                    "Stream":StreamSerializer,
                    "TeacherAssignment":TeacherAssignmentSerializer,
                    "Teacher":TeacherSerializer,
                    "ClassTeacher":ClassTeacherSerializer}