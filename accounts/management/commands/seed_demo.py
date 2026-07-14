from django.core.management.base import BaseCommand
from django.db import transaction

from academics.models import (
    CLASS_CHOICES,
    Enrollment,
    SchoolClass,
    Subject,
    TeachingAssignment,
)
from accounts.models import Role, User

SUBJECTS = [
    "Mathematics", "English Language", "Basic Science", "Civic Education",
    "Agricultural Science", "Computer Studies",
]

DEMO_PASSWORD = "password123"


class Command(BaseCommand):
    help = "Seed demo classes, subjects and accounts for testing."

    @transaction.atomic
    def handle(self, *args, **options):
        for name, _ in CLASS_CHOICES:
            SchoolClass.objects.get_or_create(name=name)
        for name in SUBJECTS:
            Subject.objects.get_or_create(name=name)

        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "first_name": "School",
                "last_name": "Admin",
                "email": "admin@cbtschool.local",
                "role": Role.ADMIN,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin.set_password(DEMO_PASSWORD)
            admin.save()

        teacher, created = User.objects.get_or_create(
            username="teacher1",
            defaults={
                "first_name": "Grace",
                "last_name": "Okafor",
                "email": "teacher1@cbtschool.local",
                "role": Role.TEACHER,
            },
        )
        if created:
            teacher.set_password(DEMO_PASSWORD)
            teacher.save()

        jss1 = SchoolClass.objects.get(name="JSS1")
        maths = Subject.objects.get(name="Mathematics")
        english = Subject.objects.get(name="English Language")
        for subj in (maths, english):
            TeachingAssignment.objects.get_or_create(
                teacher=teacher, school_class=jss1, subject=subj
            )

        for i in range(1, 4):
            student, created = User.objects.get_or_create(
                username=f"student{i}",
                defaults={
                    "first_name": f"Student{i}",
                    "last_name": "Test",
                    "email": f"student{i}@cbtschool.local",
                    "role": Role.STUDENT,
                },
            )
            if created:
                student.set_password(DEMO_PASSWORD)
                student.save()
            Enrollment.objects.get_or_create(
                student=student, defaults={"school_class": jss1}
            )

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
        self.stdout.write(f"Admin:   admin / {DEMO_PASSWORD}")
        self.stdout.write(f"Teacher: teacher1 / {DEMO_PASSWORD}")
        self.stdout.write(f"Student: student1 / {DEMO_PASSWORD}")
