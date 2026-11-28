from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    class Role(models.TextChoices):
        SUPER_ADMIN = 'SUPER_ADMIN', _('Super Admin / प्रशासक')
        TEACHER = 'TEACHER', _('Teacher / शिक्षक')
        STUDENT = 'STUDENT', _('Student / विद्यार्थी')
        # Compatibility aliases for previously saved records:
        ADMIN_LEGACY = 'admin', _('Super Admin (Legacy)')
        INSTRUCTOR_LEGACY = 'instructor', _('Teacher (Legacy)')
        STUDENT_LEGACY = 'student', _('Student (Legacy)')

    # Class-level aliases for backward compatibility
    Role.INSTRUCTOR = Role.TEACHER
    Role.ADMIN = Role.SUPER_ADMIN

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.STUDENT,
        verbose_name=_('Role'),
        db_index=True
    )
    phone = models.CharField(
        max_length=25,
        blank=True,
        verbose_name=_('Phone Number')
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        null=True,
        blank=True,
        verbose_name=_('Profile Picture')
    )
    bio = models.TextField(
        blank=True,
        verbose_name=_('Bio / Summary')
    )
    student_id = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        unique=True,
        verbose_name=_('Student / Employee ID')
    )
    institution_or_grade = models.CharField(
        max_length=120,
        blank=True,
        verbose_name=_('Class / Grade / Institution')
    )
    date_of_birth = models.DateField(
        null=True,
        blank=True,
        verbose_name=_('Date of Birth')
    )
    address = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_('Address / City')
    )
    theme_preference = models.CharField(
        max_length=10,
        default='light',
        choices=[('light', _('Light')), ('dark', _('Dark'))],
        verbose_name=_('Theme Preference')
    )
    language_preference = models.CharField(
        max_length=10,
        default='ne',
        choices=[('ne', _('Nepali')), ('en', _('English'))],
        verbose_name=_('Language Preference')
    )
    is_verified = models.BooleanField(
        default=True,
        verbose_name=_('Email Verified / Active')
    )
    verification_token = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name=_('Verification Token')
    )

    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        ordering = ['-date_joined']

    def __str__(self):
        full_name = self.get_full_name()
        if full_name:
            return f"{full_name} ({self.get_role_display()})"
        return f"{self.username} ({self.get_role_display()})"

    @property
    def is_student(self):
        return self.role in [self.Role.STUDENT, 'student']

    @property
    def is_teacher(self):
        return self.role in [self.Role.TEACHER, 'instructor', 'teacher'] or self.is_staff

    @property
    def is_instructor(self):
        # Alias for backward compatibility across courses/exams
        return self.is_teacher

    @property
    def is_super_admin(self):
        return self.role in [self.Role.SUPER_ADMIN, 'admin', 'super_admin'] or self.is_superuser

    @property
    def is_admin_user(self):
        # Alias for backward compatibility
        return self.is_super_admin

    @property
    def display_name(self):
        return self.get_full_name() or self.username

    @property
    def role_badge_class(self):
        if self.is_super_admin:
            return 'badge-admin'
        if self.is_teacher:
            return 'badge-instructor'
        return 'badge-student'

    def get_dashboard_redirect_url(self):
        """Returns appropriate dashboard route based on user role."""
        if self.is_super_admin:
            return 'analytics:dashboard'
        elif self.is_teacher:
            return 'analytics:dashboard'
        return 'analytics:dashboard'
