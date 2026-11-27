from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _, get_language


class Announcement(models.Model):
    class Category(models.TextChoices):
        GENERAL = 'general', _('General / सामान्य')
        EXAM = 'exam', _('Exam / परीक्षा सूचना')
        ROUTINE = 'routine', _('Routine / तालिका')
        ACADEMIC = 'academic', _('Academic / शैक्षिक')

    title = models.CharField(max_length=200, verbose_name=_('Title (Nepali)'))
    title_en = models.CharField(max_length=200, blank=True, verbose_name=_('Title (English)'))
    content = models.TextField(verbose_name=_('Notice Body (Nepali)'))
    content_en = models.TextField(blank=True, verbose_name=_('Notice Body (English)'))
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.GENERAL)
    is_active = models.BooleanField(default=True)
    is_urgent = models.BooleanField(default=False, verbose_name=_('Urgent Notice'))
    published_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Announcement')
        verbose_name_plural = _('Announcements')
        ordering = ['-published_at']

    def __str__(self):
        return self.get_title()

    def get_title(self):
        if get_language() == 'en' and self.title_en:
            return self.title_en
        return self.title

    def get_content(self):
        if get_language() == 'en' and self.content_en:
            return self.content_en
        return self.content


class StudyLog(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='study_logs')
    material = models.ForeignKey('courses.StudyMaterial', on_delete=models.CASCADE, related_name='logs')
    duration_seconds = models.PositiveIntegerField(default=60)
    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Study Log')
        verbose_name_plural = _('Study Logs')
        ordering = ['-viewed_at']

    def __str__(self):
        return f"{self.student.username} read {self.material.get_title()} for {self.duration_seconds}s"
