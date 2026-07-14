from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from academics.models import SchoolClass, Subject, TeachingAssignment
from accounts.models import Role, User


@login_required
def home(request):
    user = request.user
    if user.is_admin_role:
        return _admin_dashboard(request)
    if user.is_teacher_role:
        return _teacher_dashboard(request)
    return _student_dashboard(request)


def _admin_dashboard(request):
    context = {
        "num_teachers": User.objects.filter(role=Role.TEACHER).count(),
        "num_students": User.objects.filter(role=Role.STUDENT).count(),
        "num_classes": SchoolClass.objects.count(),
        "num_subjects": Subject.objects.count(),
    }
    return render(request, "dashboard/admin.html", context)


def _teacher_dashboard(request):
    assignments = (
        TeachingAssignment.objects.filter(teacher=request.user)
        .select_related("school_class", "subject")
    )
    context = {"assignments": assignments}
    return render(request, "dashboard/teacher.html", context)


def _student_dashboard(request):
    context = {"school_class": request.user.school_class}
    return render(request, "dashboard/student.html", context)
