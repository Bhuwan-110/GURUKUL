from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils.translation import gettext_lazy as _
from .models import Course, Category, Subject, Chapter, StudyMaterial, Enrollment
from analytics.models import StudyLog


def course_list_view(request):
    """
    Search and filter courses across categories and difficulty levels.
    """
    query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '').strip()
    level = request.GET.get('level', '').strip()

    courses = Course.objects.filter(is_published=True).select_related('category', 'instructor')

    if query:
        courses = courses.filter(
            Q(title__icontains=query) |
            Q(title_en__icontains=query) |
            Q(description__icontains=query) |
            Q(description_en__icontains=query)
        )

    if category_slug:
        courses = courses.filter(category__slug=category_slug)

    if level:
        courses = courses.filter(level=level)

    categories = Category.objects.all()

    context = {
        'courses': courses,
        'categories': categories,
        'selected_category': category_slug,
        'selected_level': level,
        'search_query': query,
    }
    return render(request, 'courses/course_list.html', context)


def course_detail_view(request, slug):
    """
    Comprehensive course syllabus view: subjects, chapters, and materials.
    """
    course = get_object_or_404(
        Course.objects.prefetch_related('subjects__chapters__materials', 'exams'),
        slug=slug,
        is_published=True
    )
    is_enrolled = False
    enrollment = None
    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
        is_enrolled = enrollment is not None

    context = {
        'course': course,
        'is_enrolled': is_enrolled,
        'enrollment': enrollment,
    }
    return render(request, 'courses/course_detail.html', context)


@login_required
def enroll_course_view(request, slug):
    course = get_object_or_404(Course, slug=slug, is_published=True)
    enrollment, created = Enrollment.objects.get_or_create(student=request.user, course=course)
    
    if created:
        messages.success(request, _('तपाईं सफलतापूर्वक यस पाठ्यक्रममा भर्ना हुनुभएको छ! Successfully enrolled.'))
    else:
        messages.info(request, _('तपाईं पहिले नै यस पाठ्यक्रममा भर्ना भइसक्नुभएको छ। Already enrolled.'))

    return redirect('courses:detail', slug=course.slug)


@login_required
def my_courses_view(request):
    """
    Dashboard of student's enrolled courses.
    """
    enrollments = Enrollment.objects.filter(student=request.user).select_related('course', 'course__category')
    return render(request, 'courses/my_courses.html', {
        'enrollments': enrollments,
        'active_tab': 'my_courses'
    })


@login_required
def study_material_detail_view(request, pk):
    """
    In-browser study viewer for notes, PDF documents (via PDF.js), and videos.
    Automatically logs a study session in analytics.
    """
    material = get_object_or_404(
        StudyMaterial.objects.select_related('subject', 'subject__course', 'chapter'),
        pk=pk
    )
    # Log study access
    StudyLog.objects.create(student=request.user, material=material, duration_seconds=120)

    # Check if student is enrolled, if not prompt or auto-enroll
    Enrollment.objects.get_or_create(student=request.user, course=material.subject.course)

    context = {
        'material': material,
        'course': material.subject.course,
        'subject': material.subject,
    }
    return render(request, 'courses/study_material_detail.html', context)
