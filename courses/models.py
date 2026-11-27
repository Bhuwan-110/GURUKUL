from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _, get_language
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=150, verbose_name=_('Category Name (Nepali)'))
    name_en = models.CharField(max_length=150, blank=True, verbose_name=_('Category Name (English)'))
    slug = models.SlugField(unique=True, blank=True)
    icon = models.CharField(max_length=50, default='book-open', help_text=_('Lucide icon name, e.g. book-open, award, cpu'))
    description = models.TextField(blank=True, verbose_name=_('Description'))
    description_en = models.TextField(blank=True, verbose_name=_('Description (English)'))
    order = models.PositiveIntegerField(default=1)

    class Meta:
        verbose_name = _('Category')
        verbose_name_plural = _('Categories')
        ordering = ['order', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = self.name_en if self.name_en else self.name
            self.slug = slugify(base_slug) or 'cat'
        super().save(*args, **kwargs)

    def __str__(self):
        return self.get_name()

    def get_name(self):
        if get_language() == 'en' and self.name_en:
            return self.name_en
        return self.name


class Course(models.Model):
    class Level(models.TextChoices):
        BEGINNER = 'beginner', _('Beginner / आधारभूत')
        INTERMEDIATE = 'intermediate', _('Intermediate / मध्यम')
        ADVANCED = 'advanced', _('Advanced / उच्च')

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='courses',
        verbose_name=_('Category')
    )
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='instructed_courses',
        verbose_name=_('Instructor')
    )
    title = models.CharField(max_length=200, verbose_name=_('Course Title (Nepali)'))
    title_en = models.CharField(max_length=200, blank=True, verbose_name=_('Course Title (English)'))
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(verbose_name=_('Course Description (Nepali)'))
    description_en = models.TextField(blank=True, verbose_name=_('Course Description (English)'))
    thumbnail = models.ImageField(upload_to='courses/thumbnails/', null=True, blank=True)
    level = models.CharField(max_length=20, choices=Level.choices, default=Level.INTERMEDIATE)
    duration_weeks = models.PositiveIntegerField(default=12, verbose_name=_('Duration (Weeks)'))
    is_featured = models.BooleanField(default=False, verbose_name=_('Featured on Homepage'))
    is_published = models.BooleanField(default=True, verbose_name=_('Published'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Course')
        verbose_name_plural = _('Courses')
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = self.title_en if self.title_en else self.title
            self.slug = slugify(base_slug) or f"course-{self.pk or Course.objects.count() + 1}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.get_title()

    def get_title(self):
        if get_language() == 'en' and self.title_en:
            return self.title_en
        return self.title

    def get_description(self):
        if get_language() == 'en' and self.description_en:
            return self.description_en
        return self.description


class Subject(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='subjects')
    name = models.CharField(max_length=150, verbose_name=_('Subject Name (Nepali)'))
    name_en = models.CharField(max_length=150, blank=True, verbose_name=_('Subject Name (English)'))
    code = models.CharField(max_length=30, blank=True, verbose_name=_('Subject Code'))
    order = models.PositiveIntegerField(default=1)

    class Meta:
        verbose_name = _('Subject')
        verbose_name_plural = _('Subjects')
        ordering = ['order', 'name']

    def __str__(self):
        return f"{self.course.get_title()} - {self.get_name()}"

    def get_name(self):
        if get_language() == 'en' and self.name_en:
            return self.name_en
        return self.name


class Chapter(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='chapters')
    title = models.CharField(max_length=200, verbose_name=_('Chapter / Unit Title'))
    title_en = models.CharField(max_length=200, blank=True, verbose_name=_('Chapter Title (English)'))
    order = models.PositiveIntegerField(default=1)

    class Meta:
        verbose_name = _('Chapter / Unit')
        verbose_name_plural = _('Chapters / Units')
        ordering = ['order']

    def __str__(self):
        return f"{self.subject.get_name()} - {self.get_title()}"

    def get_title(self):
        if get_language() == 'en' and self.title_en:
            return self.title_en
        return self.title


class StudyMaterial(models.Model):
    class MaterialType(models.TextChoices):
        PDF = 'pdf', _('PDF Document / पाठ्यपुस्तक')
        NOTES = 'notes', _('Digital Notes / डिजिटल नोट')
        VIDEO = 'video', _('Video Lecture / भिडियो')
        LINK = 'link', _('Reference Link / सन्दर्भ')

    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='materials')
    chapter = models.ForeignKey(Chapter, on_delete=models.SET_NULL, null=True, blank=True, related_name='materials')
    title = models.CharField(max_length=200, verbose_name=_('Title (Nepali)'))
    title_en = models.CharField(max_length=200, blank=True, verbose_name=_('Title (English)'))
    material_type = models.CharField(max_length=20, choices=MaterialType.choices, default=MaterialType.PDF)
    pdf_file = models.FileField(upload_to='materials/pdfs/', null=True, blank=True)
    content = models.TextField(blank=True, verbose_name=_('Note Content / Summary'))
    video_url = models.URLField(blank=True, verbose_name=_('Video URL'))
    is_downloadable = models.BooleanField(default=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Study Material')
        verbose_name_plural = _('Study Materials')
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.get_title()} ({self.get_material_type_display()})"

    def get_title(self):
        if get_language() == 'en' and self.title_en:
            return self.title_en
        return self.title


class Enrollment(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    progress_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    is_completed = models.BooleanField(default=False)

    class Meta:
        verbose_name = _('Enrollment')
        verbose_name_plural = _('Enrollments')
        unique_together = ('student', 'course')

    def __str__(self):
        return f"{self.student.username} -> {self.course.get_title()}"
