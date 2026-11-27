from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


class CoreTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='corestudent',
            password='Password123!',
            language_preference='ne'
        )

    def test_home_page(self):
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'GuRuKuL शिक्षा')

    def test_language_switch_endpoint(self):
        self.client.login(username='corestudent', password='Password123!')
        
        # Switch to English
        response = self.client.post(reverse('core:set_language'), {
            'language': 'en',
            'next': '/'
        })
        self.assertEqual(response.status_code, 302)

        # Verify user preference updated
        self.user.refresh_from_db()
        self.assertEqual(self.user.language_preference, 'en')

        # Switch back to Nepali
        response = self.client.get(reverse('core:set_language') + '?lang=ne&next=/')
        self.assertEqual(response.status_code, 302)
        self.user.refresh_from_db()
        self.assertEqual(self.user.language_preference, 'ne')
