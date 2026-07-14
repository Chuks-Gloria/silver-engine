import secrets
import string

from django import forms
from django.contrib.auth.forms import AuthenticationForm

from academics.models import Enrollment, SchoolClass, Subject, TeachingAssignment
from .models import Role, User


def generate_password(length=8):
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Username or Email",
        widget=forms.TextInput(attrs={"autofocus": True, "autocapitalize": "none"}),
    )


class BaseAccountForm(forms.ModelForm):
    """Shared create/edit form for teacher & student accounts."""

    new_password = forms.CharField(
        label="Password",
        required=False,
        widget=forms.PasswordInput(render_value=False),
        help_text="Leave blank to auto-generate (create) or keep unchanged (edit).",
    )

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.generated_password = None

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        qs = User.objects.filter(username__iexact=username)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("That username is already taken.")
        return username

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip()
        if email:
            qs = User.objects.filter(email__iexact=email)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError("That email is already in use.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = self.role
        password = self.cleaned_data.get("new_password")
        if not user.pk and not password:
            password = generate_password()
            self.generated_password = password
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user


class TeacherForm(BaseAccountForm):
    role = Role.TEACHER


class StudentForm(BaseAccountForm):
    role = Role.STUDENT

    school_class = forms.ModelChoiceField(
        queryset=SchoolClass.objects.all(),
        label="Class",
        empty_label="— Select class —",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            enrollment = getattr(self.instance, "enrollment", None)
            if enrollment:
                self.fields["school_class"].initial = enrollment.school_class_id

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            Enrollment.objects.update_or_create(
                student=user,
                defaults={"school_class": self.cleaned_data["school_class"]},
            )
        return user


class ResetPasswordForm(forms.Form):
    """Admin-triggered password reset for a managed account."""

    new_password = forms.CharField(
        label="New password",
        required=False,
        widget=forms.PasswordInput,
        help_text="Leave blank to auto-generate a password.",
    )


class SchoolClassForm(forms.ModelForm):
    class Meta:
        model = SchoolClass
        fields = ["name"]


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ["name"]


class TeachingAssignmentForm(forms.ModelForm):
    class Meta:
        model = TeachingAssignment
        fields = ["teacher", "school_class", "subject"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["teacher"].queryset = User.objects.filter(role=Role.TEACHER)
