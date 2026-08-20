from rest_framework.permissions import BasePermission


class IsEnrolledStudent(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and hasattr(request.user, "student_profile"))
