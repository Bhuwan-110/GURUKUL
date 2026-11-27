from django.shortcuts import render, redirect
from django.utils import translation
from django.conf import settings
from django.http import HttpResponseRedirect
from courses.models import Course, Category
from examinations.models import Exam
from analytics.models import Announcement


def home_view(request):
    """
    Landing / Homepage for GuRuKuL शिक्षा.
    Displays featured courses, upcoming examinations, and latest announcements.
    """
    featured_courses = Course.objects.filter(is_published=True).select_related('category', 'instructor')[:6]
    upcoming_exams = Exam.objects.filter(is_active=True).select_related('course')[:4]
    announcements = Announcement.objects.filter(is_active=True).order_by('-published_at')[:3]
    categories = Category.objects.all()

    context = {
        'featured_courses': featured_courses,
        'upcoming_exams': upcoming_exams,
        'announcements': announcements,
        'categories': categories,
    }
    return render(request, 'core/home.html', context)


def set_language_view(request):
    """
    Universal language switcher for GuRuKuL.
    Accepts 'language' or 'lang' via GET or POST, updates session, cookie, and user preference.
    """
    lang_code = request.POST.get('language') or request.GET.get('lang')
    next_url = request.POST.get('next') or request.GET.get('next') or request.META.get('HTTP_REFERER') or '/'

    if lang_code and translation.check_for_language(lang_code):
        translation.activate(lang_code)
        session_key = getattr(translation, 'LANGUAGE_SESSION_KEY', '_language')
        request.session[session_key] = lang_code
        
        if request.user.is_authenticated:
            request.user.language_preference = lang_code
            request.user.save(update_fields=['language_preference'])

        response = HttpResponseRedirect(next_url)
        response.set_cookie(
            settings.LANGUAGE_COOKIE_NAME,
            lang_code,
            max_age=365 * 24 * 60 * 60,
            path='/'
        )
        return response

    return HttpResponseRedirect(next_url)


def about_view(request):
    return render(request, 'core/about.html')


def contact_view(request):
    return render(request, 'core/contact.html')
