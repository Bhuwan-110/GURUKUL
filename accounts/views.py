import json
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils.translation import gettext_lazy as _
from .forms import StudentRegistrationForm, UserLoginForm, ProfileUpdateForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect('analytics:dashboard')

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, _('Welcome to GuRuKuL शिक्षा! Your account has been created successfully.'))
            return redirect('analytics:dashboard')
        else:
            messages.error(request, _('Please correct the errors below.'))
    else:
        form = StudentRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('analytics:dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, _('Logged in successfully. Welcome back!'))
            next_url = request.GET.get('next') or request.POST.get('next') or 'analytics:dashboard'
            return redirect(next_url)
        else:
            messages.error(request, _('Invalid username or password.'))
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, _('You have been logged out safely.'))
    return redirect('core:home')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, _('Your profile has been updated successfully.'))
            return redirect('accounts:profile')
        else:
            messages.error(request, _('Please correct the errors in the profile form.'))
    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(request, 'accounts/profile.html', {'form': form})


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
