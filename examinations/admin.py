from django.contrib import admin
from .models import Exam, Question, QuestionOption, ExamSession, StudentAnswer


class QuestionOptionInline(admin.TabularInline):
    model = QuestionOption
    extra = 4


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('question_text', 'exam', 'marks', 'order')
    list_filter = ('exam',)
    search_fields = ('question_text', 'question_text_en')
    inlines = [QuestionOptionInline]


class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1
    show_change_link = True


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ('title', 'title_en', 'course', 'subject', 'exam_type', 'duration_minutes', 'pass_percentage', 'is_active')
    list_filter = ('exam_type', 'is_active', 'course')
    search_fields = ('title', 'title_en')


class StudentAnswerInline(admin.TabularInline):
    model = StudentAnswer
    extra = 0
    readonly_fields = ('question', 'selected_option', 'is_correct', 'marks_awarded')


@admin.register(ExamSession)
class ExamSessionAdmin(admin.ModelAdmin):
    list_display = ('student', 'exam', 'score_obtained', 'total_score', 'percentage', 'is_passed', 'status', 'started_at')
    list_filter = ('status', 'is_passed', 'exam')
    search_fields = ('student__username', 'exam__title')
    inlines = [StudentAnswerInline]
