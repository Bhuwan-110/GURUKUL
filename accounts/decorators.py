from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.utils.translation import gettext_lazy as _


def role_required(allowed_roles):
    """
    Decorator to enforce backend role checks.
    Redirects with a clear error message or raises PermissionDenied if user does not have permission.
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped_view(request, *args, **kwargs):
            user = request.user
            user_roles = [user.role]
            # Account for lowercase/legacy equivalents
            if user.role == 'student' or user.role == 'STUDENT':
                user_roles.extend(['student', 'STUDENT'])
            elif user.role in ['instructor', 'TEACHER', 'teacher']:
                user_roles.extend(['instructor', 'TEACHER', 'teacher'])
            elif user.role in ['admin', 'SUPER_ADMIN', 'super_admin']:
                user_roles.extend(['admin', 'SUPER_ADMIN', 'super_admin'])

            # Superusers always pass
            if user.is_superuser:
                return view_func(request, *args, **kwargs)

            has_role = any(r in user_roles for r in allowed_roles)
            if not has_role:
                messages.error(request, _('तपाईंलाई यो पृष्ठ हेर्ने अनुमति छैन। Access denied.'))
                return redirect('analytics:dashboard')
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator


def student_required(view_func):
    return role_required(['STUDENT', 'student'])(view_func)


def teacher_required(view_func):
    return role_required(['TEACHER', 'teacher', 'instructor'])(view_func)


def super_admin_required(view_func):
    return role_required(['SUPER_ADMIN', 'admin', 'super_admin'])(view_func)


def verified_required(view_func):
    """
    Decorator requiring email verification before accessing sensitive actions.
    """
    @wraps(view_func)
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if not getattr(request.user, 'is_verified', True):
            messages.warning(request, _('कृपया पहिले आफ्नो इमेल प्रमाणीकरण गर्नुहोस्। Please verify your email.'))
            return redirect('accounts:verification_pending')
        return view_func(request, *args, **kwargs)
    return _wrapped_view
