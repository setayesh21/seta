from django.core.exceptions import PermissionDenied
from django.test import TestCase
from django.urls import reverse

from .exercise_views import require_exercise_admin
from .views import can_review_expert_verification
from .forms import SignupForm
from .local_forms import ExerciseTemplateForm
from .models import PasswordResetCode, User


class ExerciseAdminPermissionTests(TestCase):
    def test_staff_without_admin_profile_is_denied(self):
        staff = User.objects.create_user(
            username='staff-without-profile',
            password='StrongPass!2026',
            role='athlete',
            is_staff=True,
        )
        with self.assertRaises(PermissionDenied):
            require_exercise_admin(staff)

    def test_staff_with_allowed_admin_role_is_allowed(self):
        from .models import AdminProfile
        staff = User.objects.create_user(
            username='program-admin',
            password='StrongPass!2026',
            role='athlete',
            is_staff=True,
        )
        AdminProfile.objects.create(user=staff, role='programs')
        require_exercise_admin(staff)


class ExpertVerificationPrivacyTests(TestCase):
    def test_staff_without_expert_review_role_cannot_review_identity_documents(self):
        staff = User.objects.create_user(
            username='content-staff',
            password='StrongPass!2026',
            role='athlete',
            is_staff=True,
        )
        self.assertFalse(can_review_expert_verification(staff))

    def test_expert_review_role_can_review_identity_documents(self):
        from .models import AdminProfile
        staff = User.objects.create_user(
            username='expert-reviewer',
            password='StrongPass!2026',
            role='athlete',
            is_staff=True,
        )
        AdminProfile.objects.create(user=staff, role='experts')
        self.assertTrue(can_review_expert_verification(staff))


class AdminPrivilegeBoundaryTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            username='ordinary-staff',
            password='StrongPass!2026',
            role='athlete',
            is_staff=True,
        )
        self.other_staff = User.objects.create_user(
            username='other-staff',
            password='StrongPass!2026',
            role='athlete',
            is_staff=True,
        )

    def test_staff_cannot_open_admin_management(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse('first:admin_management'))
        self.assertEqual(response.status_code, 302)

    def test_staff_cannot_disable_another_staff_account(self):
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse('first:toggle_user_active', args=[self.other_staff.pk])
        )
        self.other_staff.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertTrue(self.other_staff.is_active)

    def test_staff_cannot_disable_superuser_account(self):
        root = User.objects.create_superuser(
            username='root-admin',
            email='root@example.com',
            password='StrongPass!2026',
            role='athlete',
        )
        self.client.force_login(self.staff)
        self.client.post(reverse('first:toggle_user_active', args=[root.pk]))
        root.refresh_from_db()
        self.assertTrue(root.is_active)


class PasswordAndExerciseFormTests(TestCase):
    def test_signup_rejects_short_numeric_password(self):
        form = SignupForm(data={
            'username': '09123456789',
            'first_name': 'Test',
            'last_name': 'User',
            'email': 'test@example.com',
            'role': 'athlete',
            'password1': '1234',
            'password2': '1234',
        })
        self.assertFalse(form.is_valid())
        self.assertIn('password1', form.errors)

    def test_signup_accepts_strong_password(self):
        form = SignupForm(data={
            'username': '09123456789',
            'first_name': 'Test',
            'last_name': 'User',
            'email': 'test@example.com',
            'role': 'athlete',
            'password1': 'StrongPass!2026',
            'password2': 'StrongPass!2026',
        })
        self.assertTrue(form.is_valid(), form.errors)

    def test_exercise_form_includes_video_upload_field(self):
        self.assertIn('video', ExerciseTemplateForm().fields)

    def test_password_reset_codes_are_six_digits(self):
        code = PasswordResetCode.generate_code()
        self.assertEqual(len(code), 6)
        self.assertTrue(code.isdigit())
