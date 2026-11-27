"""
GuRuKuL शिक्षा — Authentic Educational Seed Data Generator.
Populates realistic Nepali & English courses, subjects, study materials,
questions with explanations, student attempts, and announcements.
"""

import os
import sys
import django
from django.utils import timezone
from datetime import timedelta

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gurukul_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from courses.models import Category, Course, Subject, Chapter, StudyMaterial, Enrollment
from examinations.models import Exam, Question, QuestionOption, ExamSession, StudentAnswer
from analytics.models import Announcement, StudyLog

User = get_user_model()


def create_sample_pdf(filepath):
    """Generate a clean, minimal valid PDF file for the PDF viewer."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    pdf_content = (
        b"%PDF-1.4\n"
        b"1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
        b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
        b"3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Parent 2 0 R/Resources<<>>/Contents 4 0 R>>endobj\n"
        b"4 0 obj<</Length 84>>stream\n"
        b"BT\n"
        b"/F1 18 Tf\n"
        b"50 720 Td\n"
        b"(GuRuKuL Shikshya - Official Study Material - Nepal) Tj\n"
        b"ET\n"
        b"endstream\n"
        b"endobj\n"
        b"xref\n"
        b"0 5\n"
        b"0000000000 65535 f \n"
        b"0000000009 00000 n \n"
        b"0000000052 00000 n \n"
        b"0000000101 00000 n \n"
        b"0000000188 00000 n \n"
        b"trailer<</Size 5/Root 1 0 R>>\n"
        b"startxref\n"
        b"322\n"
        b"%%EOF\n"
    )
    with open(filepath, 'wb') as f:
        f.write(pdf_content)
    return filepath


def run_seed():
    print("🌱 Starting GuRuKuL शिक्षा database seeding...")

    # 1. Create Users
    admin_user, _ = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@gurukul.edu.np',
            'first_name': 'प्रशासक',
            'last_name': 'एडमिन',
            'role': User.Role.ADMIN,
            'is_staff': True,
            'is_superuser': True,
        }
    )
    admin_user.set_password('admin123')
    admin_user.save()

    instructor_user, _ = User.objects.get_or_create(
        username='ram_sharma',
        defaults={
            'email': 'ram.sharma@gurukul.edu.np',
            'first_name': 'राम',
            'last_name': 'शर्मा',
            'role': User.Role.INSTRUCTOR,
            'institution_or_grade': 'प्रा. डा. - काठमाडौँ विश्वविद्यालय',
            'bio': 'गणित र भौतिक विज्ञानमा १५ वर्षको अध्यापन अनुभव।',
            'phone': '9841234567',
            'is_staff': True,
        }
    )
    instructor_user.set_password('instructor123')
    instructor_user.save()

    student_user, _ = User.objects.get_or_create(
        username='roshan_student',
        defaults={
            'email': 'roshan@example.com',
            'first_name': 'रोशन',
            'last_name': 'श्रेष्ठ',
            'role': User.Role.STUDENT,
            'student_id': 'GUR-2026-089',
            'institution_or_grade': 'कक्षा १० (Grade 10 SEE)',
            'address': 'पाटन, ललितपुर',
            'phone': '9812345678',
        }
    )
    student_user.set_password('student123')
    student_user.save()

    print(f"✓ Created Users: Admin ({admin_user.username}), Instructor ({instructor_user.username}), Student ({student_user.username})")

    # 2. Create Categories
    cat_see, _ = Category.objects.get_or_create(
        slug='see-grade-10',
        defaults={
            'name': 'कक्षा १० (SEE)',
            'name_en': 'Grade 10 (SEE Preparation)',
            'icon': 'graduation-cap',
            'description': 'माध्यमिक शिक्षा परीक्षा (SEE) का लागि पूर्ण पाठ्यक्रम तथा तयारी कक्षाहरू।',
            'description_en': 'Complete syllabus, notes and mock exams for Secondary Education Examination (SEE).',
            'order': 1
        }
    )

    cat_plus2, _ = Category.objects.get_or_create(
        slug='plus-two-science',
        defaults={
            'name': '+२ विज्ञान (Science)',
            'name_en': '+2 Science (Physics/Math)',
            'icon': 'atom',
            'description': 'कक्षा ११ र १२ का लागि NEB पाठ्यक्रम अनुसारको स्तरिय भौतिक तथा गणितीय पाठ्यसामग्री।',
            'description_en': 'NEB curriculum aligned study materials for grade 11 & 12 Science students.',
            'order': 2
        }
    )

    cat_ioe, _ = Category.objects.get_or_create(
        slug='engineering-entrance',
        defaults={
            'name': 'इन्जिनियरिङ प्रवेश परीक्षा (IOE)',
            'name_en': 'Engineering Entrance (IOE)',
            'icon': 'cpu',
            'description': 'त्रिभुवन विश्वविद्यालय र पुल्चोक क्याम्पसको इन्जिनियरिङ प्रवेश परीक्षा विशेष तयारी।',
            'description_en': 'Comprehensive preparation and mock tests for IOE Pulchowk Engineering Entrance.',
            'order': 3
        }
    )

    cat_loksewa, _ = Category.objects.get_or_create(
        slug='loksewa-aayog',
        defaults={
            'name': 'लोकसेवा आयोग (Loksewa Aayog)',
            'name_en': 'Public Service Commission (Loksewa)',
            'icon': 'award',
            'description': 'नायब सुब्बा, खरिदार तथा अधिकृत पदका लागि सामान्य ज्ञान तथा बौद्धिक परीक्षण।',
            'description_en': 'GK, IQ and current affairs for Nepal Public Service Commission examinations.',
            'order': 4
        }
    )

    print("✓ Created Categories (SEE, +2 Science, IOE, Loksewa)")

    # 3. Create Sample PDF file
    sample_pdf_path = os.path.join('media', 'materials', 'pdfs', 'see_math_sets.pdf')
    create_sample_pdf(sample_pdf_path)

    # 4. Create Courses, Subjects, Chapters & Materials
    course_math, _ = Course.objects.get_or_create(
        slug='see-compulsory-mathematics',
        defaults={
            'category': cat_see,
            'instructor': instructor_user,
            'title': 'SEE अनिवार्य गणित (Compulsory Mathematics)',
            'title_en': 'SEE Compulsory Mathematics Preparation',
            'description': 'SEE परीक्षालाई लक्षित गरी समूह, अङ्कगणित, बीजगणित र ज्यामितिका सम्पूर्ण सूत्र र समाधानहरू।',
            'description_en': 'Comprehensive guide covering Sets, Arithmetic, Algebra, Geometry, and Statistics for SEE students.',
            'level': Course.Level.INTERMEDIATE,
            'duration_weeks': 14,
            'is_featured': True,
            'is_published': True,
        }
    )

    # Subject 1 for Math
    sub_sets, _ = Subject.objects.get_or_create(
        course=course_math,
        name='समूह तथा अङ्कगणित (Sets & Arithmetic)',
        defaults={
            'name_en': 'Sets and Arithmetic',
            'code': 'MTH-101',
            'order': 1
        }
    )

    chap_sets, _ = Chapter.objects.get_or_create(
        subject=sub_sets,
        title='इकाई १: समूह (Sets & Venn Diagrams)',
        defaults={
            'title_en': 'Unit 1: Sets and Venn Diagrams',
            'order': 1
        }
    )

    StudyMaterial.objects.get_or_create(
        subject=sub_sets,
        chapter=chap_sets,
        title='समूहका आधारभूत नियमहरू र भेनचित्र नोट (PDF)',
        defaults={
            'title_en': 'Sets Formula Sheet and Venn Diagram Solved Notes (PDF)',
            'material_type': StudyMaterial.MaterialType.PDF,
            'pdf_file': 'materials/pdfs/see_math_sets.pdf',
            'content': 'यस नोटमा दुई र तीन वटा समूह सम्बन्धी सम्पूर्ण भेनचित्र समस्याहरूको चरणबद्ध समाधान दिइएको छ।',
            'is_downloadable': True,
        }
    )

    StudyMaterial.objects.get_or_create(
        subject=sub_sets,
        chapter=chap_sets,
        title='समूहको सारांश तथा मुख्य सूत्रहरू (Digital Notes)',
        defaults={
            'title_en': 'Key Concepts and Formula Summary',
            'material_type': StudyMaterial.MaterialType.NOTES,
            'content': (
                "१. n(A ∪ B) = n(A) + n(B) - n(A ∩ B)\n"
                "२. n(U) = n(A ∪ B) + n(A ∪ B)'\n"
                "३. यदि A र B परस्पर विमुख (Disjoint) समूह हुन् भने, n(A ∩ B) = 0 हुन्छ।\n"
                "४. तीनवटा समूह भएका अवस्थामा: n(A ∪ B ∪ C) = n(A) + n(B) + n(C) - n(A ∩ B) - n(B ∩ C) - n(C ∩ A) + n(A ∩ B ∩ C)."
            ),
            'is_downloadable': True,
        }
    )

    # Course 2: IOE Physics
    course_ioe, _ = Course.objects.get_or_create(
        slug='ioe-physics-mechanics',
        defaults={
            'category': cat_ioe,
            'instructor': instructor_user,
            'title': 'IOE भौतिक विज्ञान: मेकानिक्स र ताप (Physics Mechanics)',
            'title_en': 'IOE Physics: Mechanics and Thermodynamics',
            'description': 'पुल्चोक क्याम्पस प्रवेश परीक्षाका लागि मेकानिक्स, ताप र तरंगका कठिन वस्तुगत प्रश्नहरूको विश्लेषण।',
            'description_en': 'In-depth problem solving for IOE engineering entrance targeting Mechanics and Thermodynamics.',
            'level': Course.Level.ADVANCED,
            'duration_weeks': 10,
            'is_featured': True,
            'is_published': True,
        }
    )

    # Course 3: Loksewa GK
    course_loksewa, _ = Course.objects.get_or_create(
        slug='loksewa-gk-nepal',
        defaults={
            'category': cat_loksewa,
            'instructor': instructor_user,
            'title': 'नेपालको भूगोल, इतिहास र समसामयिक ज्ञान (Loksewa GK)',
            'title_en': 'Geography, History & Current Affairs of Nepal',
            'description': 'लोकसेवा आयोगको प्रथम पत्रका लागि नेपालको भूगोल, संविधान र राष्ट्रिय घटनाक्रमको तयारी।',
            'description_en': 'Comprehensive General Knowledge and Constitution of Nepal for Public Service candidates.',
            'level': Course.Level.BEGINNER,
            'duration_weeks': 8,
            'is_featured': True,
            'is_published': True,
        }
    )

    # Student enrollment
    Enrollment.objects.get_or_create(
        student=student_user,
        course=course_math,
        defaults={'progress_percent': 65.0}
    )
    Enrollment.objects.get_or_create(
        student=student_user,
        course=course_ioe,
        defaults={'progress_percent': 40.0}
    )

    print("✓ Created Courses, Subjects, Chapters and Student Enrollments")

    # 5. Create Realistic Examinations with Questions & Explanations
    exam1, _ = Exam.objects.get_or_create(
        title='SEE अनिवार्य गणित नमुना परीक्षा - सेट १',
        defaults={
            'title_en': 'SEE Compulsory Mathematics Mock Test 1',
            'course': course_math,
            'subject': sub_sets,
            'exam_type': Exam.ExamType.MOCK,
            'duration_minutes': 25,
            'pass_percentage': 50.0,
            'negative_marking': 0.0,
            'is_active': True,
            'description': 'SEE परीक्षाको नयाँ ढाँचा अनुसार तयार पारिएको वस्तुगत प्रश्नोत्तर सेट।',
            'description_en': 'Model question set prepared according to the latest SEE examination specification grid.',
        }
    )

    # Questions for Exam 1
    q1_data = {
        'question_text': 'यदि n(U) = 100, n(A) = 60, n(B) = 50 र n(A ∩ B) = 25 भए, n(A ∪ B)\' को मान कति हुन्छ?',
        'question_text_en': 'If n(U) = 100, n(A) = 60, n(B) = 50 and n(A ∩ B) = 25, what is the value of n(A ∪ B)\'?',
        'explanation': 'n(A ∪ B) = n(A) + n(B) - n(A ∩ B) = 60 + 50 - 25 = 85. त्यसैले n(A ∪ B)\' = n(U) - n(A ∪ B) = 100 - 85 = 15.',
        'explanation_en': 'n(A ∪ B) = 60 + 50 - 25 = 85. Hence n(A ∪ B)\' = 100 - 85 = 15.',
        'marks': 1.0,
        'order': 1,
        'options': [
            ('15', '15', True),
            ('25', '25', False),
            ('35', '35', False),
            ('10', '10', False),
        ]
    }

    q2_data = {
        'question_text': 'कुनै वस्तुको अंकित मूल्य रु. ५००० मा २०% छुट दिई १३% भ्याट जोड्दा उक्त वस्तुको मूल्य कति हुन्छ?',
        'question_text_en': 'What is the selling price of an article with marked price Rs. 5000 after 20% discount and 13% VAT?',
        'explanation': 'छुट पछिको मूल्य = ५००० को ८०% = रु. ४०००। १३% भ्याट जोड्दा = ४००० + (४००० × ०.१३) = रु. ४५२०।',
        'explanation_en': 'Price after 20% discount = 5000 * 0.80 = Rs. 4000. Price with 13% VAT = 4000 * 1.13 = Rs. 4520.',
        'marks': 1.0,
        'order': 2,
        'options': [
            ('रु. ४५२० (Rs. 4520)', 'Rs. 4520', True),
            ('रु. ४४०० (Rs. 4400)', 'Rs. 4400', False),
            ('रु. ४६५० (Rs. 4650)', 'Rs. 4650', False),
            ('रु. ५००० (Rs. 5000)', 'Rs. 5000', False),
        ]
    }

    q3_data = {
        'question_text': 'वर्ग समीकरण (Quadratic Equation) ax² + bx + c = 0 का मूलहरू (roots) वास्तविक र बराबर हुन कुन शर्त आवश्यक छ?',
        'question_text_en': 'What condition must be satisfied for the roots of ax² + bx + c = 0 to be real and equal?',
        'explanation': 'विविक्तकर (Discriminant) D = b² - 4ac = 0 हुँदा मात्र वर्ग समीकरणका मूलहरू वास्तविक र बराबर हुन्छन्।',
        'explanation_en': 'The roots are real and equal if and only if the discriminant b² - 4ac = 0.',
        'marks': 1.0,
        'order': 3,
        'options': [
            ('b² - 4ac = 0', 'b² - 4ac = 0', True),
            ('b² - 4ac > 0', 'b² - 4ac > 0', False),
            ('b² - 4ac < 0', 'b² - 4ac < 0', False),
            ('b² + 4ac = 0', 'b² + 4ac = 0', False),
        ]
    }

    q4_data = {
        'question_text': 'एउटा अर्धगोलाको अर्धव्यास ७ सेमी भए, यसको सम्पूर्ण सतहको क्षेत्रफल कति हुन्छ? (π = 22/7)',
        'question_text_en': 'If the radius of a solid hemisphere is 7 cm, what is its total surface area? (π = 22/7)',
        'explanation': 'अर्धगोलाको सम्पूर्ण सतहको क्षेत्रफल = 3πr² = 3 × (22/7) × 7 × 7 = 3 × 22 × 7 = ४६२ वर्ग सेमी।',
        'explanation_en': 'Total surface area of hemisphere = 3πr² = 3 * (22/7) * 7 * 7 = 462 cm².',
        'marks': 1.0,
        'order': 4,
        'options': [
            ('४६२ वर्ग सेमी (462 cm²)', '462 cm²', True),
            ('३०८ वर्ग सेमी (308 cm²)', '308 cm²', False),
            ('१५४ वर्ग सेमी (154 cm²)', '154 cm²', False),
            ('६१६ वर्ग सेमी (616 cm²)', '616 cm²', False),
        ]
    }

    q5_data = {
        'question_text': 'कुनै त्रिभुजका तीनवटै कोणहरूको अनुपात १:२:३ भए, सबैभन्दा ठूलो कोणको नाप कति हुन्छ?',
        'question_text_en': 'If the angles of a triangle are in the ratio 1:2:3, what is the measure of the largest angle?',
        'explanation': 'x + 2x + 3x = 180° ⇒ 6x = 180° ⇒ x = 30°। सबैभन्दा ठूलो कोण = 3x = 3 × 30° = ९०°।',
        'explanation_en': '1x + 2x + 3x = 180° implies 6x = 180°, so x = 30°. The largest angle is 3x = 90°.',
        'marks': 1.0,
        'order': 5,
        'options': [
            ('९०° (90°)', '90°', True),
            ('६०° (60°)', '60°', False),
            ('१२०° (120°)', '120°', False),
            ('४५° (45°)', '45°', False),
        ]
    }

    for qd in [q1_data, q2_data, q3_data, q4_data, q5_data]:
        q, _ = Question.objects.get_or_create(
            exam=exam1,
            order=qd['order'],
            defaults={
                'question_text': qd['question_text'],
                'question_text_en': qd['question_text_en'],
                'explanation': qd['explanation'],
                'explanation_en': qd['explanation_en'],
                'marks': qd['marks'],
            }
        )
        for opt_text, opt_text_en, is_corr in qd['options']:
            QuestionOption.objects.get_or_create(
                question=q,
                option_text=opt_text,
                defaults={
                    'option_text_en': opt_text_en,
                    'is_correct': is_corr
                }
            )

    # Exam 2: IOE Physics Mock
    exam2, _ = Exam.objects.get_or_create(
        title='IOE भौतिक विज्ञान प्रवेश परीक्षा अभ्यास',
        defaults={
            'title_en': 'IOE Physics Entrance Practice Test',
            'course': course_ioe,
            'exam_type': Exam.ExamType.PRACTICE,
            'duration_minutes': 30,
            'pass_percentage': 40.0,
            'negative_marking': 0.25,
            'is_active': True,
            'description': 'मेकानिक्स र न्युटनको गतिका नियमहरूमा आधारित वस्तुगत प्रश्नहरू।',
            'description_en': 'Newtonian mechanics, work-energy, and gravitation MCQs with negative marking.',
        }
    )

    q_ioe1, _ = Question.objects.get_or_create(
        exam=exam2,
        order=1,
        defaults={
            'question_text': 'पृथ्वीको केन्द्रमा गुरुत्व प्रवेग (g) को मान कति हुन्छ?',
            'question_text_en': 'What is the acceleration due to gravity (g) at the center of the Earth?',
            'explanation': 'पृथ्वीको केन्द्रमा चारैतर्फको पिण्डले सन्तुलित आकर्षण गर्ने हुनाले परिणामी गुरुत्व प्रवेग शून्य (0 m/s²) हुन्छ।',
            'explanation_en': 'Due to symmetrical mass distribution, gravitational field cancels out at the center, so g = 0 m/s².',
            'marks': 1.0,
        }
    )
    for opt_t, opt_e, is_c in [
        ('० मी/से² (0 m/s²)', '0 m/s²', True),
        ('९.८ मी/से² (9.8 m/s²)', '9.8 m/s²', False),
        ('अनन्त (Infinity)', 'Infinity', False),
        ('४.९ मी/से² (4.9 m/s²)', '4.9 m/s²', False),
    ]:
        QuestionOption.objects.get_or_create(
            question=q_ioe1,
            option_text=opt_t,
            defaults={'option_text_en': opt_e, 'is_correct': is_c}
        )

    print("✓ Created Examinations and Question Banks with Bilingual Explanations")

    # 6. Create realistic completed Exam Session for student so Chart.js shows real stats!
    session1, _ = ExamSession.objects.get_or_create(
        student=student_user,
        exam=exam1,
        status=ExamSession.Status.COMPLETED,
        defaults={
            'started_at': timezone.now() - timedelta(hours=2),
            'submitted_at': timezone.now() - timedelta(hours=1, minutes=45),
            'score_obtained': 4.0,
            'total_score': 5.0,
            'percentage': 80.0,
            'is_passed': True,
        }
    )

    # Attach student answers for session1
    for q in exam1.questions.all():
        correct_opt = q.options.filter(is_correct=True).first()
        if q.order <= 4:
            # Student got first 4 correct
            StudentAnswer.objects.get_or_create(
                session=session1,
                question=q,
                defaults={
                    'selected_option': correct_opt,
                    'is_correct': True,
                    'marks_awarded': 1.0
                }
            )
        else:
            # Student got 5th wrong
            wrong_opt = q.options.filter(is_correct=False).first()
            StudentAnswer.objects.get_or_create(
                session=session1,
                question=q,
                defaults={
                    'selected_option': wrong_opt,
                    'is_correct': False,
                    'marks_awarded': 0.0
                }
            )

    # Create a second practice attempt for trend comparison in Chart.js
    session2, _ = ExamSession.objects.get_or_create(
        student=student_user,
        exam=exam2,
        status=ExamSession.Status.COMPLETED,
        defaults={
            'started_at': timezone.now() - timedelta(days=1),
            'submitted_at': timezone.now() - timedelta(days=1, minutes=-20),
            'score_obtained': 1.0,
            'total_score': 1.0,
            'percentage': 100.0,
            'is_passed': True,
        }
    )

    # 7. Create Announcements
    Announcement.objects.get_or_create(
        title='SEE २०८२/२०८३ विशेष नमुना परीक्षा तालिका प्रकाशन',
        defaults={
            'title_en': 'SEE 2026 Special Model Examination Routine Published',
            'content': 'आगामी SEE परीक्षालाई मध्यनजर गर्दै GuRuKuL शिक्षामा प्रत्येक शनिबार बिहान ८:०० बजे सम्पूर्ण अनिवार्य विषयहरूको अनलाइन नमुना परीक्षा सञ्चालन हुनेछ।',
            'content_en': 'Online mock tests for all compulsory SEE subjects will be conducted every Saturday at 8:00 AM on GuRuKuL platform.',
            'category': Announcement.Category.EXAM,
            'is_urgent': True,
            'is_active': True,
        }
    )

    Announcement.objects.get_or_create(
        title='IOE इन्जिनियरिङ प्रवेश परीक्षा तयारी कक्षा सञ्चालन',
        defaults={
            'title_en': 'IOE Engineering Entrance Preparation Classes Started',
            'content': 'पुल्चोक क्याम्पस र त्रिवि सम्बद्ध कलेजहरूका लागि भौतिक शास्त्र र गणितका विशेष डिजिटल नोटहरू तथा प्रश्न बैंक अपलोड गरिएको छ।',
            'content_en': 'Special digital notes and question banks for IOE Pulchowk Engineering Entrance are now accessible under the courses section.',
            'category': Announcement.Category.ACADEMIC,
            'is_urgent': False,
            'is_active': True,
        }
    )

    print("✓ Created Student Exam Sessions and Bilingual Announcements")
    print("🎉 GuRuKuL शिक्षा seed completed successfully!")


if __name__ == '__main__':
    run_seed()
