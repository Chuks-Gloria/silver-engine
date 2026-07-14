from django.core import mail
from django.test import TestCase
from django.urls import reverse

from academics.models import Enrollment, SchoolClass
from .models import Role, User


class AuthenticationTests(TestCase):
    def setUp(self):
        self.password = "test-password-123"
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password=self.password,
            role=Role.ADMIN,
        )
        self.teacher = User.objects.create_user(
            username="teacher",
            email="teacher@example.com",
            password=self.password,
            role=Role.TEACHER,
        )
        self.student = User.objects.create_user(
            username="student",
            email="student@example.com",
            password=self.password,
            role=Role.STUDENT,
        )

    def test_login_with_username(self):
        response = self.client.post(
            reverse("login"),
            {"username": self.teacher.username, "password": self.password},
        )
        self.assertRedirects(response, reverse("dashboard"))

    def test_login_with_email(self):
        response = self.client.post(
            reverse("login"),
            {"username": self.teacher.email, "password": self.password},
        )
        self.assertRedirects(response, reverse("dashboard"))

    def test_dashboard_is_role_specific(self):
        cases = [
            (self.admin, "Admin Dashboard"),
            (self.teacher, "Teacher Dashboard"),
            (self.student, "Student Dashboard"),
        ]
        for user, heading in cases:
            with self.subTest(role=user.role):
                self.client.force_login(user)
                response = self.client.get(reverse("dashboard"))
                self.assertContains(response, heading)
                self.client.logout()

    def test_only_admin_can_manage_users(self):
        for user in (self.teacher, self.student):
            with self.subTest(role=user.role):
                self.client.force_login(user)
                response = self.client.get(reverse("user_list"))
                self.assertEqual(response.status_code, 403)
                self.client.logout()

        self.client.force_login(self.admin)
        response = self.client.get(reverse("user_list"))
        self.assertEqual(response.status_code, 200)

    def test_admin_can_create_student_with_class(self):
        school_class = SchoolClass.objects.create(name="JSS1")
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("student_create"),
            {
                "username": "newstudent",
                "first_name": "Ada",
                "last_name": "Okoro",
                "email": "ada@example.com",
                "new_password": self.password,
                "school_class": school_class.pk,
            },
        )
        self.assertRedirects(response, reverse("user_list"))
        student = User.objects.get(username="newstudent")
        self.assertEqual(student.role, Role.STUDENT)
        self.assertEqual(
            Enrollment.objects.get(student=student).school_class,
            school_class,
        )

    def test_password_reset_sends_email_for_known_address(self):
        response = self.client.post(
            reverse("password_reset"),
            {"email": self.teacher.email},
        )
        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("password reset", mail.outbox[0].subject.lower())

# Create your tests here.
