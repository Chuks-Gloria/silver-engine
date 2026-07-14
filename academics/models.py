from django.conf import settings
from django.db import models

CLASS_CHOICES = [
    ("JSS1", "JSS1"),
    ("JSS2", "JSS2"),
    ("JSS3", "JSS3"),
    ("SS1", "SS1"),
    ("SS2", "SS2"),
    ("SS3", "SS3"),
]


class Term(models.IntegerChoices):
    FIRST = 1, "1st Term"
    SECOND = 2, "2nd Term"
    THIRD = 3, "3rd Term"


class SchoolClass(models.Model):
    name = models.CharField(max_length=20, unique=True)

    class Meta:
        verbose_name = "Class"
        verbose_name_plural = "Classes"
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def student_count(self):
        return self.enrollments.count()


class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Enrollment(models.Model):
    """Links a student to exactly one class."""

    student = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="enrollment",
    )
    school_class = models.ForeignKey(
        SchoolClass, on_delete=models.CASCADE, related_name="enrollments"
    )

    class Meta:
        ordering = ["school_class__name", "student__first_name"]

    def __str__(self):
        return f"{self.student.full_name} - {self.school_class.name}"


class TeachingAssignment(models.Model):
    """A teacher teaches a subject to a class."""

    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="teaching_assignments",
    )
    school_class = models.ForeignKey(
        SchoolClass, on_delete=models.CASCADE, related_name="teaching_assignments"
    )
    subject = models.ForeignKey(
        Subject, on_delete=models.CASCADE, related_name="teaching_assignments"
    )

    class Meta:
        unique_together = ("teacher", "school_class", "subject")
        ordering = ["school_class__name", "subject__name"]

    def __str__(self):
        return f"{self.teacher.full_name}: {self.subject.name} @ {self.school_class.name}"
