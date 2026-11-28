from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core import mail
from accounts.decorators import role_required, student_required, teacher_required, super_admin_required
from django.http import HttpResponse

User = get_user_model()


class AccountsTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.student = User.objects.create_user(
            username='teststudent',
            password='Password123!',
            email='student@example.com',
            role=User.Role.STUDENT,
            first_name='Hari',
            last_name='Thapa'
        )
        self.teacher = User.objects.create_user(
            username='testteacher',
            password='Password123!',
            email='teacher@example.com',
            role=User.Role.TEACHER,
            first_name='Geeta',
            last_name='Sharma'
        )
        self.admin = User.objects.create_user(
            username='testadmin',
            password='Password123!',
            email='admin@example.com',
            role=User.Role.SUPER_ADMIN,
            is_staff=True,
            is_superuser=True
        )

    def test_user_creation_and_properties(self):
        # Student checks
        self.assertTrue(self.student.is_student)
        self.assertFalse(self.student.is_teacher)
        self.assertFalse(self.student.is_super_admin)
        self.assertEqual(self.student.display_name, 'Hari Thapa')
        self.assertEqual(self.student.role_badge_class, 'badge-student')

        # Teacher checks
        self.assertTrue(self.teacher.is_teacher)
        self.assertFalse(self.teacher.is_student)
        self.assertEqual(self.teacher.role_badge_class, 'badge-instructor')

        # Admin checks
        self.assertTrue(self.admin.is_super_admin)
        self.assertEqual(self.admin.role_badge_class, 'badge-admin')

    def test_login_and_logout(self):
        response = self.client.post(reverse('accounts:login'), {
            'username': 'teststudent',
            'password': 'Password123!'
        })
        self.assertEqual(response.status_code, 302)

        response = self.client.get(reverse('accounts:logout'))
        self.assertEqual(response.status_code, 302)

    def test_student_and_teacher_registration(self):
        # Student registration
        response = self.client.post(reverse('accounts:register'), {
            'username': 'newstudent',
            'email': 'newstudent@example.com',
            'first_name': 'Sita',
            'last_name': 'Karki',
            'role': User.Role.STUDENT,
            'institution_or_grade': 'Class 10',
            'phone': '9800000000',
            'password': 'StrongPassword123!',
            'confirm_password': 'StrongPassword123!',
        })
        self.assertEqual(response.status_code, 302)
        new_student = User.objects.get(username='newstudent')
        self.assertTrue(new_student.is_student)
        self.assertTrue(new_student.is_verified)

        # Teacher registration
        self.client.logout()
        response2 = self.client.post(reverse('accounts:register'), {
            'username': 'newteacher',
            'email': 'newteacher@example.com',
            'first_name': 'Bikash',
            'last_name': 'Adhikari',
            'role': User.Role.TEACHER,
            'institution_or_grade': 'Kathmandu College',
            'phone': '9811111111',
            'password': 'StrongPassword123!',
            'confirm_password': 'StrongPassword123!',
        })
        self.assertEqual(response2.status_code, 302)
        new_teacher = User.objects.get(username='newteacher')
        self.assertTrue(new_teacher.is_teacher)

    def test_password_reset_flow(self):
        # 1. Access reset page
        response = self.client.get(reverse('accounts:password_reset'))
        self.assertEqual(response.status_code, 200)

        # 2. Submit email
        response = self.client.post(reverse('accounts:password_reset'), {
            'email': 'student@example.com'
        })
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('accounts:password_reset_done'))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('पासवर्ड रिसेट', mail.outbox[0].subject)

    def test_account_activation(self):
        user = User.objects.create_user(
            username='unverified_user',
            password='Password123!',
            is_verified=False,
            verification_token='sample-activation-token-123'
        )
        self.assertFalse(user.is_verified)

        # Activate
        response = self.client.get(reverse('accounts:activate', kwargs={'token': 'sample-activation-token-123'}))
        self.assertEqual(response.status_code, 302)
        user.refresh_from_db()
        self.assertTrue(user.is_verified)
        self.assertIsNone(user.verification_token)

    def test_update_theme_api(self):
        self.client.login(username='teststudent', password='Password123!')
        response = self.client.post(
            reverse('accounts:update_theme_api'),
            data={'theme': 'dark'},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.student.refresh_from_db()
        self.assertEqual(self.student.theme_preference, 'dark')

    def test_role_decorators(self):
        from django.test import RequestFactory
        factory = RequestFactory()

        @student_required
        def dummy_student_view(request):
            return HttpResponse('OK Student')

        @teacher_required
        def dummy_teacher_view(request):
            return HttpResponse('OK Teacher')

        # Student accesses student view -> OK
        req_student = factory.get('/')
        req_student.user = self.student
        res = dummy_student_view(req_student)
        self.assertEqual(res.status_code, 200)

        # Student accesses teacher view -> Redirect with error
        from django.contrib.messages.storage.fallback import FallbackStorage
        setattr(req_student, 'session', 'session')
        messages = FallbackStorage(req_student)
        setattr(req_student, '_messages', messages)
        res_denied = dummy_teacher_view(req_student)
        self.assertEqual(res_denied.status_code, 302)
