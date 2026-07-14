from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from academics.models import SchoolClass, Subject, TeachingAssignment
from .decorators import admin_required
from .forms import (
    ResetPasswordForm,
    SchoolClassForm,
    StudentForm,
    SubjectForm,
    TeacherForm,
    TeachingAssignmentForm,
    generate_password,
)
from .models import Role, User


@login_required
def password_change(request):
    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Your password has been changed.")
            return redirect("dashboard")
    else:
        form = PasswordChangeForm(request.user)
    return render(request, "accounts/password_change.html", {"form": form})


# ---------------------------------------------------------------------------
# User management (admin only)
# ---------------------------------------------------------------------------
@admin_required
def user_list(request):
    role = request.GET.get("role", "")
    query = request.GET.get("q", "").strip()
    users = User.objects.all()
    if role in Role.values:
        users = users.filter(role=role)
    if query:
        users = users.filter(
            Q(username__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(email__icontains=query)
        )
    users = users.select_related("enrollment__school_class")
    context = {
        "users": users,
        "role": role,
        "query": query,
        "roles": Role.choices,
    }
    return render(request, "accounts/user_list.html", context)


def _create_account(request, form_class, title, role_label):
    if request.method == "POST":
        form = form_class(request.POST)
        if form.is_valid():
            user = form.save()
            if form.generated_password:
                messages.success(
                    request,
                    f"{role_label} '{user.username}' created. "
                    f"Temporary password: {form.generated_password} "
                    "(share it with them; they can change it after login).",
                )
            else:
                messages.success(request, f"{role_label} '{user.username}' created.")
            return redirect("user_list")
    else:
        form = form_class()
    return render(
        request,
        "accounts/account_form.html",
        {"form": form, "title": title},
    )


@admin_required
def teacher_create(request):
    return _create_account(request, TeacherForm, "Add Teacher", "Teacher")


@admin_required
def student_create(request):
    return _create_account(request, StudentForm, "Add Student", "Student")


@admin_required
def user_edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    form_class = StudentForm if user.role == Role.STUDENT else TeacherForm
    if request.method == "POST":
        form = form_class(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f"Account '{user.username}' updated.")
            return redirect("user_list")
    else:
        form = form_class(instance=user)
    return render(
        request,
        "accounts/account_form.html",
        {"form": form, "title": f"Edit {user.full_name}"},
    )


@admin_required
def user_reset_password(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            password = form.cleaned_data["new_password"] or generate_password()
            user.set_password(password)
            user.save()
            messages.success(
                request,
                f"Password for '{user.username}' reset. New password: {password}",
            )
            return redirect("user_list")
    else:
        form = ResetPasswordForm()
    return render(
        request,
        "accounts/account_form.html",
        {"form": form, "title": f"Reset password: {user.full_name}"},
    )


@admin_required
def user_toggle_active(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST" and user != request.user:
        user.is_active = not user.is_active
        user.save(update_fields=["is_active"])
        state = "enabled" if user.is_active else "disabled"
        messages.success(request, f"Account '{user.username}' {state}.")
    return redirect("user_list")


# ---------------------------------------------------------------------------
# Generic CRUD helpers for classes & subjects
# ---------------------------------------------------------------------------
def _simple_create(request, form_class, title, redirect_name, success):
    if request.method == "POST":
        form = form_class(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, success)
            return redirect(redirect_name)
    else:
        form = form_class()
    return render(request, "accounts/simple_form.html", {"form": form, "title": title})


def _simple_edit(request, instance, form_class, title, redirect_name, success):
    if request.method == "POST":
        form = form_class(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, success)
            return redirect(redirect_name)
    else:
        form = form_class(instance=instance)
    return render(request, "accounts/simple_form.html", {"form": form, "title": title})


@admin_required
def class_list(request):
    classes = SchoolClass.objects.all()
    return render(request, "accounts/class_list.html", {"classes": classes})


@admin_required
def class_create(request):
    return _simple_create(request, SchoolClassForm, "Add Class", "class_list", "Class added.")


@admin_required
def class_edit(request, pk):
    obj = get_object_or_404(SchoolClass, pk=pk)
    return _simple_edit(request, obj, SchoolClassForm, "Edit Class", "class_list", "Class updated.")


@admin_required
def class_delete(request, pk):
    obj = get_object_or_404(SchoolClass, pk=pk)
    if request.method == "POST":
        obj.delete()
        messages.success(request, "Class deleted.")
    return redirect("class_list")


@admin_required
def subject_list(request):
    subjects = Subject.objects.all()
    return render(request, "accounts/subject_list.html", {"subjects": subjects})


@admin_required
def subject_create(request):
    return _simple_create(request, SubjectForm, "Add Subject", "subject_list", "Subject added.")


@admin_required
def subject_edit(request, pk):
    obj = get_object_or_404(Subject, pk=pk)
    return _simple_edit(request, obj, SubjectForm, "Edit Subject", "subject_list", "Subject updated.")


@admin_required
def subject_delete(request, pk):
    obj = get_object_or_404(Subject, pk=pk)
    if request.method == "POST":
        obj.delete()
        messages.success(request, "Subject deleted.")
    return redirect("subject_list")


@admin_required
def assignment_list(request):
    assignments = TeachingAssignment.objects.select_related(
        "teacher", "school_class", "subject"
    )
    return render(request, "accounts/assignment_list.html", {"assignments": assignments})


@admin_required
def assignment_create(request):
    if request.method == "POST":
        form = TeachingAssignmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Teaching assignment added.")
            return redirect("assignment_list")
    else:
        form = TeachingAssignmentForm()
    return render(
        request, "accounts/simple_form.html", {"form": form, "title": "Assign Teacher"}
    )


@admin_required
def assignment_delete(request, pk):
    obj = get_object_or_404(TeachingAssignment, pk=pk)
    if request.method == "POST":
        obj.delete()
        messages.success(request, "Assignment removed.")
    return redirect("assignment_list")
