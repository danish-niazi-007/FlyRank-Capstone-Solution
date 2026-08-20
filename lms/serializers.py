from rest_framework import serializers

from .models import Assignment, Course, Student, Submission, Teacher


class TeacherSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = Teacher
        fields = ["id", "name", "employee_id", "department", "designation"]


class CourseSerializer(serializers.ModelSerializer):
    teacher = TeacherSerializer(read_only=True)

    class Meta:
        model = Course
        fields = ["id", "code", "title", "credit_hours", "teacher"]


class StudentSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = Student
        fields = ["id", "name", "roll_no", "department", "semester"]


class AssignmentSerializer(serializers.ModelSerializer):
    course_code = serializers.CharField(source="course.code", read_only=True)

    class Meta:
        model = Assignment
        fields = ["id", "title", "description", "due_date", "max_marks", "course", "course_code"]


class SubmissionSerializer(serializers.ModelSerializer):
    student_roll_no = serializers.CharField(source="student.roll_no", read_only=True)

    class Meta:
        model = Submission
        fields = ["id", "assignment", "student", "student_roll_no", "content", "submitted_at", "marks_obtained"]
        read_only_fields = ["student", "submitted_at", "marks_obtained"]


class SubmissionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Submission
        fields = ["id", "assignment", "content"]
