from django.urls import path

from . import views

app_name = "frontend"

urlpatterns = [
    path("", views.login_page, name="login"),
    path("login/", views.login_page, name="login_page"),
    path("dashboard/", views.dashboard_page, name="dashboard"),
    path("students/", views.students_page, name="students"),
    path("courses/", views.courses_page, name="courses"),
    path("audit-logs/", views.audit_logs_page, name="audit_logs"),
    path("student-portal/", views.student_portal_page, name="student_portal"),
]
