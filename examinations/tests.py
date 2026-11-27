from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from courses.models import Category, Course
from examinations.models import Exam, Question, QuestionOption, ExamSession, StudentAnswer

User = get_user_model()


class ExaminationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='exam_student',
            password='Password123!',
            role=User.Role.STUDENT
        )
        self.category = Category.objects.create(name='SEE', slug='see')
        self.course = Course.objects.create(
            category=self.category,
            instructor=self.user,
            title='SEE Math',
            slug='see-math-test'
        )
        self.exam = Exam.objects.create(
            course=self.course,
            title='गणित नमुना परीक्षा',
            title_en='Math Mock Test',
            duration_minutes=30,
            pass_percentage=50.0,
            negative_marking=0.25,
            is_active=True
        )
        self.q1 = Question.objects.create(
            exam=self.exam,
            question_text='२ + २ = ?',
            order=1,
            marks=1.0,
            explanation='२ मा २ जोड्दा ४ हुन्छ।'
        )
        self.opt_correct = QuestionOption.objects.create(
            question=self.q1,
            option_text='४ (Four)',
            is_correct=True
        )
        self.opt_wrong = QuestionOption.objects.create(
            question=self.q1,
            option_text='५ (Five)',
            is_correct=False
        )

    def test_exam_list_and_detail(self):
        response = self.client.get(reverse('examinations:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'गणित नमुना परीक्षा')

        self.client.login(username='exam_student', password='Password123!')
        response_detail = self.client.get(reverse('examinations:detail', kwargs={'pk': self.exam.pk}))
        self.assertEqual(response_detail.status_code, 200)
        self.assertContains(response_detail, 'निर्देशनहरू')

    def test_exam_session_creation_and_submission(self):
        self.client.login(username='exam_student', password='Password123!')
        
        # Take exam starts/loads in-progress session
        response = self.client.get(reverse('examinations:take_exam', kwargs={'pk': self.exam.pk}))
        self.assertEqual(response.status_code, 200)

        session = ExamSession.objects.filter(student=self.user, exam=self.exam).first()
        self.assertIsNotNone(session)
        self.assertEqual(session.status, ExamSession.Status.IN_PROGRESS)

        # Submit exam with correct answer
        submit_url = reverse('examinations:submit_exam', kwargs={'session_id': session.pk})
        post_response = self.client.post(submit_url, {
            f'question_{self.q1.id}': self.opt_correct.id
        })
        self.assertEqual(post_response.status_code, 302)

        session.refresh_from_db()
        self.assertEqual(session.status, ExamSession.Status.COMPLETED)
        self.assertEqual(session.score_obtained, 1.0)
        self.assertEqual(session.percentage, 100.0)
        self.assertTrue(session.is_passed)

        # Verify answer review detail page
        result_url = reverse('examinations:result_detail', kwargs={'pk': session.pk})
        res_page = self.client.get(result_url)
        self.assertEqual(res_page.status_code, 200)
        self.assertContains(res_page, 'बधाई छ! तपाईं उत्तीर्ण हुनुभएको छ।')
        self.assertContains(res_page, '२ मा २ जोड्दा ४ हुन्छ।')
