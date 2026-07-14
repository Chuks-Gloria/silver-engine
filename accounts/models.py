from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.TextChoices):
    ADMIN = "ADMIN", "Admin"
    TEACHER = "TEACHER", "Teacher"
    STUDENT = "STUDENT", "Student"


class User(AbstractUser):
    """Single user model for all three roles.

    Class membership for students lives on academics.Enrollment (see the
    ``school_class`` convenience property below) to keep the auth app free of
    dependencies on the academics app.
    """

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT)

    class Meta:
        ordering = ["first_name", "last_name", "username"]

    @property
    def is_admin_role(self):
        return self.role == Role.ADMIN or self.is_superuser

    @property
    def is_teacher_role(self):
        return self.role == Role.TEACHER

    @property
    def is_student_role(self):
        return self.role == Role.STUDENT

    @property
    def school_class(self):
        enrollment = getattr(self, "enrollment", None)
        return enrollment.school_class if enrollment else None

    @property
    def full_name(self):
        name = self.get_full_name()
        return name or self.username

    def __str__(self):
        return f"{self.full_name} ({self.get_role_display()})"
