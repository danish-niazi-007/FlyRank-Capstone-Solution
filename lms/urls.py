from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token

from . import views

urlpatterns = [
    path("auth/login/", obtain_auth_token, name="api-login"),
    path("courses/", views.CourseListView.as_view(), name="course-list"),
    path("courses/top-performers/", views.TopPerformersView.as_view(), name="top-performers"),
    path("courses/<int:pk>/", views.CourseDetailView.as_view(), name="course-detail"),
    path("assignments/", views.AssignmentListView.as_view(), name="assignment-list"),
    path("submissions/", views.SubmissionCreateView.as_view(), name="submission-create"),
    path("students/<int:student_id>/result-card/", views.ResultCardView.as_view(), name="result-card"),
]
