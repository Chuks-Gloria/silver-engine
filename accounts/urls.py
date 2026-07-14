from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from . import views
from .forms import LoginForm

urlpatterns = [
    # Authentication
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html",
            authentication_form=LoginForm,
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("password-change/", views.password_change, name="password_change"),
    # Password reset via email
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="registration/password_reset_form.html",
            email_template_name="registration/password_reset_email.html",
            subject_template_name="registration/password_reset_subject.txt",
            success_url=reverse_lazy("password_reset_done"),
        ),
        name="password_reset",
    ),
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="registration/password_reset_done.html"
        ),
        name="password_reset_done",
    ),
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="registration/password_reset_confirm.html",
            success_url=reverse_lazy("password_reset_complete"),
        ),
        name="password_reset_confirm",
    ),
    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="registration/password_reset_complete.html"
        ),
        name="password_reset_complete",
    ),
    # Admin: user management
    path("manage/users/", views.user_list, name="user_list"),
    path("manage/teachers/new/", views.teacher_create, name="teacher_create"),
    path("manage/students/new/", views.student_create, name="student_create"),
    path("manage/users/<int:pk>/edit/", views.user_edit, name="user_edit"),
    path("manage/users/<int:pk>/reset-password/", views.user_reset_password, name="user_reset_password"),
    path("manage/users/<int:pk>/toggle-active/", views.user_toggle_active, name="user_toggle_active"),
    # Admin: classes
    path("manage/classes/", views.class_list, name="class_list"),
    path("manage/classes/new/", views.class_create, name="class_create"),
    path("manage/classes/<int:pk>/edit/", views.class_edit, name="class_edit"),
    path("manage/classes/<int:pk>/delete/", views.class_delete, name="class_delete"),
    # Admin: subjects
    path("manage/subjects/", views.subject_list, name="subject_list"),
    path("manage/subjects/new/", views.subject_create, name="subject_create"),
    path("manage/subjects/<int:pk>/edit/", views.subject_edit, name="subject_edit"),
    path("manage/subjects/<int:pk>/delete/", views.subject_delete, name="subject_delete"),
    # Admin: teaching assignments
    path("manage/assignments/", views.assignment_list, name="assignment_list"),
    path("manage/assignments/new/", views.assignment_create, name="assignment_create"),
    path("manage/assignments/<int:pk>/delete/", views.assignment_delete, name="assignment_delete"),
]
