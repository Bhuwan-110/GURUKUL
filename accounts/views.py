import json
import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils.translation import gettext_lazy as _
from django.urls import reverse_lazy
from django.contrib.auth import views as auth_views
from django.core.mail import send_mail
from django.conf import settings
from .forms import (
    UserRegistrationForm,
    UserLoginForm,
    ProfileUpdateForm,
    CustomPasswordResetForm,
    CustomSetPasswordForm,
)

User = get_user_model()


def register_view(request):
    if request.user.is_authenticated:
        return redirect('analytics:dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_verified = True  # Verified by default for frictionless access, token generated
            user.verification_token = str(uuid.uuid4())
            user.save()

            login(request, user)
            messages.success(
                request,
                _('GuRuKuL शिक्षामा स्वागत छ! तपाईंको खाता सफलतापूर्वक सिर्जना भयो। Account created successfully.')
            )
            # Role-based redirection
            return redirect(user.get_dashboard_redirect_url())
        else:
            messages.error(request, _('कृपया फारममा भएका त्रुटिहरू सच्याउनुहोस्। Please correct the errors.'))
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('analytics:dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, _('लग-इन सफल भयो! स्वागत छ। Welcome back!'))
            next_url = request.GET.get('next') or request.POST.get('next')
            if not next_url:
                next_url = user.get_dashboard_redirect_url()
            return redirect(next_url)
        else:
            messages.error(request, _('गलत प्रयोगकर्ता नाम वा पासवर्ड। Invalid username or password.'))
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, _('तपाईं सुरक्षित रूपमा लग-आउट हुनुभएको छ। You have logged out.'))
    return redirect('core:home')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, _('तपाईंको प्रोफाइल विवरण अद्यावधिक भयो। Profile updated.'))
            return redirect('accounts:profile')
        else:
            messages.error(request, _('कृपया प्रोफाइल फारमका त्रुटिहरू सच्याउनुहोस्।'))
    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(request, 'accounts/profile.html', {'form': form})


def activate_account_view(request, token):
    user = get_object_or_404(User, verification_token=token)
    user.is_verified = True
    user.verification_token = None
    user.save(update_fields=['is_verified', 'verification_token'])
    messages.success(request, _('तपाईंको खाता सफलतापूर्वक प्रमाणीकरण भयो! Your account has been verified.'))
    return redirect('accounts:login')


def update_theme_api(request):
    if request.method == 'POST' and request.user.is_authenticated:
        try:
            data = json.loads(request.body)
            theme = data.get('theme', 'light')
            if theme in ['light', 'dark']:
                request.user.theme_preference = theme
                request.user.save(update_fields=['theme_preference'])
                return JsonResponse({'status': 'ok', 'theme': theme})
        except Exception:
            pass
    return JsonResponse({'status': 'ignored'}, status=400)


# ==================== PASSWORD RESET VIEWS ====================

class GurukulPasswordResetView(auth_views.PasswordResetView):
    template_name = 'accounts/password_reset.html'
    form_class = CustomPasswordResetForm
    email_template_name = 'accounts/password_reset_email.html'
    subject_template_name = 'accounts/password_reset_subject.txt'
    success_url = reverse_lazy('accounts:password_reset_done')


class GurukulPasswordResetDoneView(auth_views.PasswordResetDoneView):
    template_name = 'accounts/password_reset_done.html'


class GurukulPasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    template_name = 'accounts/password_reset_confirm.html'
    form_class = CustomSetPasswordForm
    success_url = reverse_lazy('accounts:password_reset_complete')


class GurukulPasswordResetCompleteView(auth_views.PasswordResetCompleteView):
    template_name = 'accounts/password_reset_complete.html'
