from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from courses.models import Category, Course, Subject, Chapter, StudyMaterial, Enrollment
from analytics.models import StudyLog

User = get_user_model()


class CoursesTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.instructor = User.objects.create_user(
            username='instructor_test',
            password='Password123!',
            role=User.Role.INSTRUCTOR
        )
        self.student = User.objects.create_user(
            username='student_test',
            password='Password123!',
            role=User.Role.STUDENT
        )
        self.category = Category.objects.create(
            name='SEE तयारी',
            name_en='SEE Preparation',
            slug='see-prep'
        )
        self.course = Course.objects.create(
            category=self.category,
            instructor=self.instructor,
            title='SEE अनिवार्य गणित',
            title_en='SEE Compulsory Math',
            slug='see-math',
            description='गणितको पूर्ण तयारी कक्षा',
            is_published=True
        )
        self.subject = Subject.objects.create(
            course=self.course,
            name='समूह',
            name_en='Sets'
        )
        self.chapter = Chapter.objects.create(
            subject=self.subject,
            title='अध्याय १'
        )
        self.material = StudyMaterial.objects.create(
            subject=self.subject,
            chapter=self.chapter,
            title='समूहका सूत्रहरू',
            content='सूत्र सूची'
        )

    def test_course_list_and_search(self):
        response = self.client.get(reverse('courses:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'SEE अनिवार्य गणित')

        # Filter by category
        response_filtered = self.client.get(reverse('courses:list') + '?category=see-prep')
        self.assertContains(response_filtered, 'SEE अनिवार्य गणित')

        # Search query
        response_search = self.client.get(reverse('courses:list') + '?q=गणित')
        self.assertContains(response_search, 'SEE अनिवार्य गणित')

    def test_course_detail(self):
        response = self.client.get(reverse('courses:detail', kwargs={'slug': 'see-math'}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'SEE अनिवार्य गणित')
        self.assertContains(response, 'समूह')

    def test_course_enrollment(self):
        self.client.login(username='student_test', password='Password123!')
        response = self.client.get(reverse('courses:enroll', kwargs={'slug': 'see-math'}))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Enrollment.objects.filter(student=self.student, course=self.course).exists())

    def test_study_material_view_and_logging(self):
        self.client.login(username='student_test', password='Password123!')
        response = self.client.get(reverse('courses:material_detail', kwargs={'pk': self.material.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'समूहका सूत्रहरू')
        self.assertTrue(StudyLog.objects.filter(student=self.student, material=self.material).exists())
