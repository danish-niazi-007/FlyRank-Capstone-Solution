from decimal import Decimal

from django.core.cache import cache
from django.db.models import Avg
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Assignment, Course, Enrollment, Student
from .permissions import IsEnrolledStudent
from .serializers import AssignmentSerializer, CourseSerializer, SubmissionCreateSerializer

COURSES_CACHE_KEY = "all_courses"
TOP_PERFORMERS_CACHE_KEY = "top_performers"
CACHE_TIMEOUT = 60 * 15


class CourseListView(generics.ListAPIView):
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def list(self, request, *args, **kwargs):
        cached_data = cache.get(COURSES_CACHE_KEY)
        if cached_data is not None:
            return Response(cached_data)

        queryset = Course.objects.select_related("teacher__user").all()
        data = CourseSerializer(queryset, many=True).data
        cache.set(COURSES_CACHE_KEY, data, timeout=CACHE_TIMEOUT)
        return Response(data)


class CourseDetailView(generics.RetrieveAPIView):
    queryset = Course.objects.select_related("teacher__user").all()
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated]


class TopPerformersView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        cached_data = cache.get(TOP_PERFORMERS_CACHE_KEY)
        if cached_data is not None:
            return Response(cached_data)

        ranked = (
            Enrollment.objects.values(
                "student__roll_no",
                "student__user__first_name",
                "student__user__last_name",
            )
            .annotate(average_marks=Avg("total_marks"))
            .order_by("-average_marks")[:5]
        )
        data = list(ranked)
        cache.set(TOP_PERFORMERS_CACHE_KEY, data, timeout=CACHE_TIMEOUT)
        return Response(data)


class AssignmentListView(generics.ListAPIView):
    serializer_class = AssignmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Assignment.objects.select_related("course")
        course_id = self.request.query_params.get("course")
        if course_id:
            queryset = queryset.filter(course_id=course_id)
        return queryset


class SubmissionCreateView(generics.CreateAPIView):
    serializer_class = SubmissionCreateSerializer
    permission_classes = [permissions.IsAuthenticated, IsEnrolledStudent]

    def perform_create(self, serializer):
        student = self.request.user.student_profile
        assignment = serializer.validated_data["assignment"]
        is_enrolled = Enrollment.objects.filter(student=student, course=assignment.course).exists()
        if not is_enrolled:
            raise PermissionDenied("You are not enrolled in this course.")
        serializer.save(student=student)


class ResultCardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, student_id):
        try:
            student = Student.objects.select_related("user").get(id=student_id)
        except Student.DoesNotExist:
            return Response({"detail": "Student not found."}, status=status.HTTP_404_NOT_FOUND)

        if request.user != student.user and not request.user.is_staff:
            return Response({"detail": "You cannot view another student's result card."}, status=status.HTTP_403_FORBIDDEN)

        enrollments = Enrollment.objects.filter(student=student).select_related("course")

        response = HttpResponse(content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{student.roll_no}_result_card.pdf"'

        pdf = canvas.Canvas(response, pagesize=A4)
        width, height = A4

        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(50, height - 60, "University of Mianwali")
        pdf.setFont("Helvetica", 12)
        pdf.drawString(50, height - 82, "Semester Result Card")

        pdf.setFont("Helvetica", 10)
        pdf.drawString(50, height - 115, f"Student Name: {student.user.get_full_name()}")
        pdf.drawString(50, height - 130, f"Roll No: {student.roll_no}")
        pdf.drawString(50, height - 145, f"Department: {student.department}")
        pdf.drawString(50, height - 160, f"Semester: {student.semester}")

        y = height - 195
        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawString(50, y, "Course")
        pdf.drawString(280, y, "Credit Hours")
        pdf.drawString(380, y, "Marks")
        pdf.drawString(460, y, "Grade")
        y -= 12
        pdf.line(50, y, 545, y)
        y -= 18

        pdf.setFont("Helvetica", 10)
        total = Decimal("0")
        for enrollment in enrollments:
            pdf.drawString(50, y, f"{enrollment.course.code} - {enrollment.course.title}")
            pdf.drawString(280, y, str(enrollment.course.credit_hours))
            pdf.drawString(380, y, str(enrollment.total_marks))
            pdf.drawString(460, y, enrollment.grade or "-")
            total += enrollment.total_marks
            y -= 18

        count = enrollments.count()
        average = (total / count) if count else Decimal("0")
        y -= 10
        pdf.line(50, y, 545, y)
        y -= 20
        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawString(50, y, f"Average Marks: {average:.2f}")

        pdf.showPage()
        pdf.save()
        return response
