from django.shortcuts import render
from django.views.decorators.http import require_GET


@require_GET
def login_page(request):
    return render(request, "login.html")


@require_GET
def dashboard_page(request):
    return render(request, "dashboard.html")


@require_GET
def students_page(request):
    return render(request, "students.html")


@require_GET
def courses_page(request):
    return render(request, "courses.html")


@require_GET
def audit_logs_page(request):
    return render(request, "audit_logs.html")


@require_GET
def student_portal_page(request):
    return render(request, "student_portal.html")
