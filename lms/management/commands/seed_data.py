from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from lms.models import Assignment, Course, Enrollment, Student, Teacher


class Command(BaseCommand):
    help = "Seeds the database with dummy University of Mianwali data"

    def handle(self, *args, **options):
        self.stdout.write("Seeding database...")

        admin, _ = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@uom.edu.pk", "is_staff": True, "is_superuser": True},
        )
        admin.set_password("admin123")
        admin.save()

        teacher_user, _ = User.objects.get_or_create(
            username="dr.asif",
            defaults={"first_name": "Asif", "last_name": "Mehmood", "email": "asif.mehmood@uom.edu.pk"},
        )
        teacher_user.set_password("teacher123")
        teacher_user.save()
        teacher, _ = Teacher.objects.get_or_create(
            user=teacher_user,
            defaults={"employee_id": "UOM-T-101", "department": "Computer Science", "designation": "Assistant Professor"},
        )

        teacher_user2, _ = User.objects.get_or_create(
            username="dr.sana",
            defaults={"first_name": "Sana", "last_name": "Riaz", "email": "sana.riaz@uom.edu.pk"},
        )
        teacher_user2.set_password("teacher123")
        teacher_user2.save()
        teacher2, _ = Teacher.objects.get_or_create(
            user=teacher_user2,
            defaults={"employee_id": "UOM-T-102", "department": "Computer Science", "designation": "Lecturer"},
        )

        course1, _ = Course.objects.get_or_create(
            code="CS-401",
            defaults={"title": "Web Application Development", "credit_hours": 3, "teacher": teacher},
        )
        course2, _ = Course.objects.get_or_create(
            code="CS-402",
            defaults={"title": "Database Systems", "credit_hours": 3, "teacher": teacher2},
        )
        course3, _ = Course.objects.get_or_create(
            code="CS-403",
            defaults={"title": "Software Engineering", "credit_hours": 3, "teacher": teacher},
        )

        students_data = [
            ("danish.khan", "Muhammad Danish", "Hassan Khan", "UOM-BSCS-021", 85.5),
            ("ali.raza", "Ali", "Raza", "UOM-BSCS-022", 78.0),
            ("hina.shah", "Hina", "Shah", "UOM-BSCS-023", 91.25),
            ("bilal.ahmed", "Bilal", "Ahmed", "UOM-BSCS-024", 66.75),
        ]

        students = []
        for username, first_name, last_name, roll_no, base_marks in students_data:
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={"first_name": first_name, "last_name": last_name, "email": f"{username}@uom.edu.pk"},
            )
            user.set_password("student123")
            user.save()
            student, _ = Student.objects.get_or_create(
                user=user,
                defaults={"roll_no": roll_no, "department": "Computer Science", "semester": 7},
            )
            students.append((student, base_marks))

        for course in (course1, course2, course3):
            for student, base_marks in students:
                marks = min(100, base_marks)
                grade = "A" if marks >= 85 else "B" if marks >= 70 else "C"
                Enrollment.objects.get_or_create(
                    student=student,
                    course=course,
                    defaults={"total_marks": marks, "grade": grade},
                )

        Assignment.objects.get_or_create(
            course=course1,
            title="Build a REST API with Django",
            defaults={
                "description": "Implement a basic CRUD API using Django REST Framework.",
                "due_date": date.today() + timedelta(days=14),
                "max_marks": 100,
            },
        )
        Assignment.objects.get_or_create(
            course=course2,
            title="Normalize a University Database Schema",
            defaults={
                "description": "Design a normalized schema for a student record system, up to 3NF.",
                "due_date": date.today() + timedelta(days=10),
                "max_marks": 50,
            },
        )
        Assignment.objects.get_or_create(
            course=course3,
            title="Write SRS for a Campus Management System",
            defaults={
                "description": "Produce a Software Requirements Specification document.",
                "due_date": date.today() + timedelta(days=21),
                "max_marks": 50,
            },
        )

        self.stdout.write(self.style.SUCCESS("Done. Sample login: danish.khan / student123"))
