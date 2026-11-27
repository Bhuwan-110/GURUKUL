from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = 'student', _('Student')
        INSTRUCTOR = 'instructor', _('Instructor')
        ADMIN = 'admin', _('Administrator')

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
        verbose_name=_('Student / ID Number')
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
        return self.role == self.Role.STUDENT

    @property
    def is_instructor(self):
        return self.role == self.Role.INSTRUCTOR or self.is_staff

    @property
    def is_admin_user(self):
        return self.role == self.Role.ADMIN or self.is_superuser

    @property
    def display_name(self):
        return self.get_full_name() or self.username

    @property
    def role_badge_class(self):
        if self.is_admin_user:
            return 'badge-admin'
        if self.is_instructor:
            return 'badge-instructor'
        return 'badge-student'
