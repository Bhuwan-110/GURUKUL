from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from .models import Exam, Question, QuestionOption, ExamSession, StudentAnswer
from courses.models import Course


def exam_list_view(request):
    """
    Search and filter examinations.
    """
    course_slug = request.GET.get('course', '').strip()
    exam_type = request.GET.get('type', '').strip()

    exams = Exam.objects.filter(is_active=True).select_related('course', 'subject')

    if course_slug:
        exams = exams.filter(course__slug=course_slug)

    if exam_type:
        exams = exams.filter(exam_type=exam_type)

    courses = Course.objects.filter(is_published=True)

    context = {
        'exams': exams,
        'courses': courses,
        'selected_course': course_slug,
        'selected_type': exam_type,
    }
    return render(request, 'examinations/exam_list.html', context)


@login_required
def exam_detail_view(request, pk):
    """
    Exam Overview and pre-exam instructions before beginning attempt.
    """
    exam = get_object_or_404(
        Exam.objects.prefetch_related('questions'),
        pk=pk,
        is_active=True
    )
    user_attempts = ExamSession.objects.filter(student=request.user, exam=exam).order_by('-started_at')
    
    context = {
        'exam': exam,
        'user_attempts': user_attempts,
        'last_attempt': user_attempts.first(),
    }
    return render(request, 'examinations/exam_detail.html', context)


@login_required
def take_exam_view(request, pk):
    """
    Real-time examination room with timer, question palette, and options.
    """
    exam = get_object_or_404(Exam, pk=pk, is_active=True)
    questions = list(exam.questions.prefetch_related('options').all())

    if not questions:
        messages.warning(request, _('यस परीक्षामा हाल कुनै प्रश्न उपलब्ध छैन। No questions available.'))
        return redirect('examinations:detail', pk=exam.pk)

    # Create or retrieve in-progress session
    session = ExamSession.objects.filter(
        student=request.user,
        exam=exam,
        status=ExamSession.Status.IN_PROGRESS
    ).first()

    if not session:
        session = ExamSession.objects.create(
            student=request.user,
            exam=exam,
            status=ExamSession.Status.IN_PROGRESS
        )

    # Calculate remaining seconds based on duration
    elapsed_seconds = (timezone.now() - session.started_at).total_seconds()
    total_seconds = exam.duration_minutes * 60
    seconds_left = max(0, int(total_seconds - elapsed_seconds))

    if seconds_left <= 0:
        # Time expired, auto-submit
        return redirect('examinations:submit_exam', session_id=session.pk)

    context = {
        'exam': exam,
        'session': session,
        'questions': questions,
        'seconds_left': seconds_left,
    }
    return render(request, 'examinations/take_exam.html', context)


@login_required
def submit_exam_view(request, session_id):
    """
    Evaluates responses, calculates marks, records pass/fail, and finalizes session.
    """
    session = get_object_or_404(
        ExamSession.objects.select_related('exam'),
        pk=session_id,
        student=request.user
    )

    if session.status == ExamSession.Status.COMPLETED:
        return redirect('examinations:result_detail', pk=session.pk)

    exam = session.exam
    questions = exam.questions.prefetch_related('options').all()

    total_possible_marks = 0
    total_score = 0

    for q in questions:
        total_possible_marks += float(q.marks)
        selected_option_id = request.POST.get(f'question_{q.id}')

        selected_opt = None
        is_correct = False
        marks_awarded = 0.0

        if selected_option_id:
            try:
                selected_opt = q.options.get(id=selected_option_id)
                if selected_opt.is_correct:
                    is_correct = True
                    marks_awarded = float(q.marks)
                    total_score += marks_awarded
                else:
                    is_correct = False
                    if exam.negative_marking > 0:
                        marks_awarded = -float(exam.negative_marking)
                        total_score += marks_awarded
            except QuestionOption.DoesNotExist:
                pass

        StudentAnswer.objects.update_or_create(
            session=session,
            question=q,
            defaults={
                'selected_option': selected_opt,
                'is_correct': is_correct,
                'marks_awarded': marks_awarded
            }
        )

    # Guard total_score from negative
    total_score = max(0.0, total_score)
    percentage = (total_score / total_possible_marks * 100) if total_possible_marks > 0 else 0.0
    is_passed = percentage >= float(exam.pass_percentage)

    session.score_obtained = total_score
    session.total_score = total_possible_marks
    session.percentage = round(percentage, 2)
    session.is_passed = is_passed
    session.status = ExamSession.Status.COMPLETED
    session.submitted_at = timezone.now()
    session.save()

    messages.success(request, _('परीक्षा सफलतापूर्वक सम्पन्न भयो! तपाईंको नतिजा तयार छ। Exam submitted successfully.'))
    return redirect('examinations:result_detail', pk=session.pk)


@login_required
def result_detail_view(request, pk):
    """
    Detailed performance analysis & answer review with correct options & explanations.
    """
    session = get_object_or_404(
        ExamSession.objects.select_related('exam', 'student', 'exam__course'),
        pk=pk
    )
    # Check permissions: only student or instructor/admin can view
    if session.student != request.user and not request.user.is_instructor:
        messages.error(request, _('तपाईंलाई यो नतिजा हेर्ने अनुमति छैन। Access denied.'))
        return redirect('examinations:my_results')

    student_answers = session.student_answers.select_related('question', 'selected_option').prefetch_related('question__options')

    context = {
        'session': session,
        'exam': session.exam,
        'student_answers': student_answers,
    }
    return render(request, 'examinations/result_detail.html', context)


@login_required
def my_results_view(request):
    """
    List of all examination attempts and results for the current student.
    """
    sessions = ExamSession.objects.filter(
        student=request.user,
        status=ExamSession.Status.COMPLETED
    ).select_related('exam', 'exam__course').order_by('-submitted_at')

    context = {
        'sessions': sessions,
        'active_tab': 'results',
    }
    return render(request, 'examinations/my_results.html', context)
