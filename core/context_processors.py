import datetime
from django.utils.translation import get_language


def global_context(request):
    """
    Global template context processor for GuRuKuL platform.
    Provides application branding, active language, theme, and user metadata.
    """
    current_lang = get_language() or 'ne'
    return {
        'PLATFORM_NAME': 'GuRuKuL शिक्षा',
        'PLATFORM_TAGLINE': 'ज्ञानम् परमं बलम् | Excellence in Learning',
        'CURRENT_YEAR': datetime.date.today().year,
        'CURRENT_LANGUAGE': current_lang,
        'IS_NEPALI': current_lang == 'ne',
    }
