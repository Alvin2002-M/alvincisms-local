from api.serializers import SubjectSerializer,AssessmentTypeSerializer,AssessmentResultsSerializer,ExamSerializer

SYNC_SERIALIZERS = {"Subject":SubjectSerializer,
                    "AssessmentType":AssessmentTypeSerializer,
                    "AssessmentResults":AssessmentResultsSerializer,
                    "Exam":ExamSerializer}