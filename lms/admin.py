from django.contrib import admin

from .models import Assignment, Course, Enrollment, Student, Submission, Teacher

admin.site.register(Teacher)
admin.site.register(Course)
admin.site.register(Student)
admin.site.register(Enrollment)
admin.site.register(Assignment)
admin.site.register(Submission)
