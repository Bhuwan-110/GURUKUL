from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _, get_language


class Exam(models.Model):
    class ExamType(models.TextChoices):
        PRACTICE = 'practice', _('Practice Quiz / अभ्यास')
        MOCK = 'mock', _('Mock Test / नमुना परीक्षा')
        TERM = 'term', _('Term Examination / आवधिक परीक्षा')

    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.CASCADE,
        related_name='exams',
        verbose_name=_('Course')
    )
    subject = models.ForeignKey(
        'courses.Subject',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='exams',
        verbose_name=_('Subject')
    )
    title = models.CharField(max_length=200, verbose_name=_('Exam Title (Nepali)'))
    title_en = models.CharField(max_length=200, blank=True, verbose_name=_('Exam Title (English)'))
    description = models.TextField(blank=True, verbose_name=_('Instructions / Details'))
    description_en = models.TextField(blank=True, verbose_name=_('Instructions (English)'))
    exam_type = models.CharField(max_length=20, choices=ExamType.choices, default=ExamType.PRACTICE)
    duration_minutes = models.PositiveIntegerField(default=30, verbose_name=_('Duration (Minutes)'))
    pass_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=40.0, verbose_name=_('Pass Mark %'))
    negative_marking = models.DecimalField(max_digits=4, decimal_places=2, default=0.0, verbose_name=_('Negative Mark Per Error'))
    randomize_questions = models.BooleanField(default=True, verbose_name=_('Shuffle Questions'))
    is_active = models.BooleanField(default=True, verbose_name=_('Active & Available'))
    start_time = models.DateTimeField(null=True, blank=True, verbose_name=_('Scheduled Start Time'))
    end_time = models.DateTimeField(null=True, blank=True, verbose_name=_('Scheduled End Time'))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Examination')
        verbose_name_plural = _('Examinations')
        ordering = ['-created_at']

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

    @property
    def total_marks(self):
        return sum(q.marks for q in self.questions.all()) or 0

    @property
    def total_questions_count(self):
        return self.questions.count()


class Question(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField(verbose_name=_('Question (Nepali)'))
    question_text_en = models.TextField(blank=True, verbose_name=_('Question (English)'))
    explanation = models.TextField(blank=True, verbose_name=_('Answer Explanation (Nepali)'))
    explanation_en = models.TextField(blank=True, verbose_name=_('Answer Explanation (English)'))
    marks = models.DecimalField(max_digits=4, decimal_places=1, default=1.0)
    order = models.PositiveIntegerField(default=1)

    class Meta:
        verbose_name = _('Question')
        verbose_name_plural = _('Questions')
        ordering = ['order', 'id']

    def __str__(self):
        return f"Q{self.order}: {self.get_question_text()[:60]}..."

    def get_question_text(self):
        if get_language() == 'en' and self.question_text_en:
            return self.question_text_en
        return self.question_text

    def get_explanation(self):
        if get_language() == 'en' and self.explanation_en:
            return self.explanation_en
        return self.explanation


class QuestionOption(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')
    option_text = models.CharField(max_length=500, verbose_name=_('Option Text (Nepali)'))
    option_text_en = models.CharField(max_length=500, blank=True, verbose_name=_('Option Text (English)'))
    is_correct = models.BooleanField(default=False, verbose_name=_('Is Correct Answer?'))
    order = models.PositiveIntegerField(default=1)

    class Meta:
        verbose_name = _('Option')
        verbose_name_plural = _('Options')
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.get_option_text()} ({'✓' if self.is_correct else '✗'})"

    def get_option_text(self):
        if get_language() == 'en' and self.option_text_en:
            return self.option_text_en
        return self.option_text


class ExamSession(models.Model):
    class Status(models.TextChoices):
        IN_PROGRESS = 'in_progress', _('In Progress / जारी')
        COMPLETED = 'completed', _('Completed / सम्पन्न')
        TIMED_OUT = 'timed_out', _('Timed Out / समय समाप्त')

    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='sessions')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='exam_sessions')
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    score_obtained = models.DecimalField(max_digits=6, decimal_places=2, default=0.0)
    total_score = models.DecimalField(max_digits=6, decimal_places=2, default=0.0)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    is_passed = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.IN_PROGRESS)

    class Meta:
        verbose_name = _('Exam Session')
        verbose_name_plural = _('Exam Sessions')
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.student.username} - {self.exam.get_title()} ({self.status})"

    @property
    def duration_taken_minutes(self):
        if self.submitted_at and self.started_at:
            delta = self.submitted_at - self.started_at
            return round(delta.total_seconds() / 60, 1)
        return 0


class StudentAnswer(models.Model):
    session = models.ForeignKey(ExamSession, on_delete=models.CASCADE, related_name='student_answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.ForeignKey(QuestionOption, on_delete=models.SET_NULL, null=True, blank=True)
    is_correct = models.BooleanField(default=False)
    marks_awarded = models.DecimalField(max_digits=4, decimal_places=2, default=0.0)

    class Meta:
        verbose_name = _('Student Answer')
        verbose_name_plural = _('Student Answers')
        unique_together = ('session', 'question')

    def __str__(self):
        return f"{self.session.student.username} - Q{self.question.id} ({'Correct' if self.is_correct else 'Wrong'})"
