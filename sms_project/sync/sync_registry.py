from students.sync import SYNC_SERIALIZERS as STUDENT_SYNC
from teachers.sync import SYNC_SERIALIZERS as TEACHER_SYNC
from accounts.sync import SYNC_SERIALIZERS as ACCOUNTS_SYNC
from accountant.sync import SYNC_SERIALIZERS as ACCOUNTANT_SYNC
from results.sync import SYNC_SERIALIZERS  as RESULT_SYNC
from fee.sync import SYNC_SERIALIZERS as FEE_SYNC
from grading.sync import SYNC_SERIALIZERS as GRADING_SYNC
from attendance.sync import SYNC_SERIALIZERS as ATTENDANCE_SYNC

from rest_framework import serializers

SERIALIZERS_MAP = {
    "students.Student":STUDENT_SYNC["Student"],
    "students.EducationLevel":STUDENT_SYNC["EducationLevel"],
    "teachers.Class":TEACHER_SYNC["Class"],
    "teachers.Stream":TEACHER_SYNC["Stream"],
    "teachers.Teacher":TEACHER_SYNC["Teacher"],
    "teachers.ClassTeacher":TEACHER_SYNC["ClassTeacher"],
    "teachers.TeacherAssignment":TEACHER_SYNC["TeacherAssignment"],
    "accounts.Staff":ACCOUNTS_SYNC["Staff"],
    "accounts.CustomUser":ACCOUNTS_SYNC["CustomUser"],
    "accountant.Accountant":ACCOUNTANT_SYNC["Accountant"],
    "results.Subject":RESULT_SYNC["Subject"],
    "results.Exam":RESULT_SYNC["Exam"],
    "results.AssessmentType":RESULT_SYNC["AssessmentType"],
    "results.AssessmentResults":RESULT_SYNC["AssessmentResults"],
    "fees.FeeCategory":FEE_SYNC["FeeCategory"],
    "fees.FeeList":FEE_SYNC["FeeList"],
    "fees.FeePayment":FEE_SYNC["FeePayment"],
    "fees.StudentFee":FEE_SYNC["StudentFee"],
    "grading.AcademicSettings":GRADING_SYNC["AcademicSettings"],
    "grading.GradeBoundary":GRADING_SYNC["GradeBoundary"],
    "grading.LevelBoundary":GRADING_SYNC["LevelBoundary"],
    "attendance.Attlist":ATTENDANCE_SYNC["Attlist"],
    "attendance.Attendance":ATTENDANCE_SYNC["Attendance"],
    "attendance.Status":ATTENDANCE_SYNC["Status"]
    

}

class SyncSerializer(serializers.Serializer):
    source = serializers.CharField(max_length =30)  
    queue_id = serializers.UUIDField() 
    app_label = serializers.CharField()
    model_name = serializers.CharField()
    object_id = serializers.UUIDField(required=False,allow_null=True)
    action = serializers.ChoiceField(choices = ["CREATE","UPDATE","DELETE"])
    payload = serializers.JSONField(required=False)