from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


class AccountsTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='teststudent',
            password='Password123!',
            email='student@example.com',
            role=User.Role.STUDENT,
            first_name='Hari',
            last_name='Thapa'
        )

    def test_user_creation_and_properties(self):
        self.assertTrue(self.user.is_student)
        self.assertFalse(self.user.is_instructor)
        self.assertFalse(self.user.is_admin_user)
        self.assertEqual(self.user.display_name, 'Hari Thapa')

    def test_login_and_logout(self):
        # Login
        response = self.client.post(reverse('accounts:login'), {
            'username': 'teststudent',
            'password': 'Password123!'
        })
        self.assertEqual(response.status_code, 302)

        # Logout
        response = self.client.get(reverse('accounts:logout'))
        self.assertEqual(response.status_code, 302)

    def test_registration(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'newstudent',
            'email': 'new@example.com',
            'first_name': 'Sita',
            'last_name': 'Karki',
            'role': User.Role.STUDENT,
            'institution_or_grade': 'Class 10',
            'phone': '9800000000',
            'password': 'StrongPassword123!',
            'confirm_password': 'StrongPassword123!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newstudent').exists())

    def test_update_theme_api(self):
        self.client.login(username='teststudent', password='Password123!')
        response = self.client.post(
            reverse('accounts:update_theme_api'),
            data={'theme': 'dark'},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.theme_preference, 'dark')
