import json
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from courses.models import Course, Enrollment, StudyMaterial
from examinations.models import Exam, ExamSession
from .models import Announcement, StudyLog


@login_required
def dashboard_view(request):
    """
    Centralized Educational Dashboard.
    Provides authentic database metrics, Chart.js performance trends,
    enrolled courses, and upcoming exams.
    """
    user = request.user
    enrolled_courses = Enrollment.objects.filter(student=user).select_related('course')
    completed_sessions = ExamSession.objects.filter(
        student=user,
        status=ExamSession.Status.COMPLETED
    ).select_related('exam').order_by('submitted_at')

    # Real calculated statistics
    total_enrolled = enrolled_courses.count()
    exams_taken = completed_sessions.count()
    
    avg_score = completed_sessions.aggregate(avg=Avg('percentage'))['avg'] or 0.0
    avg_score = round(avg_score, 1)

    passed_exams_count = completed_sessions.filter(is_passed=True).count()
    pass_rate = round((passed_exams_count / exams_taken * 100), 1) if exams_taken > 0 else 0.0

    # Chart 1 Data: Score Progression Over Time
    chart_labels = []
    chart_scores = []
    for s in completed_sessions[:10]:
        chart_labels.append(s.exam.get_title()[:15])
        chart_scores.append(float(s.percentage))

    # Upcoming examinations for user's courses
    upcoming_exams = Exam.objects.filter(is_active=True).select_related('course')[:5]

    # Recent announcements
    recent_announcements = Announcement.objects.filter(is_active=True).order_by('-published_at')[:4]

    context = {
        'active_tab': 'dashboard',
        'total_enrolled': total_enrolled,
        'exams_taken': exams_taken,
        'avg_score': avg_score,
        'pass_rate': pass_rate,
        'enrolled_courses': enrolled_courses[:4],
        'recent_sessions': completed_sessions.reverse()[:5],
        'upcoming_exams': upcoming_exams,
        'recent_announcements': recent_announcements,
        'chart_labels_json': json.dumps(chart_labels),
        'chart_scores_json': json.dumps(chart_scores),
    }
    return render(request, 'analytics/dashboard.html', context)


def announcements_view(request):
    """
    Bilingual announcement and routine notice board.
    """
    category = request.GET.get('category', '').strip()
    announcements = Announcement.objects.filter(is_active=True)

    if category:
        announcements = announcements.filter(category=category)

    context = {
        'announcements': announcements,
        'selected_category': category,
        'active_tab': 'announcements',
    }
    return render(request, 'analytics/announcements.html', context)
