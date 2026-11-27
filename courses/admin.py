from django.contrib import admin
from .models import Category, Course, Subject, Chapter, StudyMaterial, Enrollment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'name_en', 'slug', 'icon', 'order')
    search_fields = ('name', 'name_en')
    prepopulated_fields = {'slug': ('name_en',)}


class SubjectInline(admin.TabularInline):
    model = Subject
    extra = 1


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'title_en', 'category', 'instructor', 'level', 'is_featured', 'is_published', 'created_at')
    list_filter = ('category', 'level', 'is_featured', 'is_published')
    search_fields = ('title', 'title_en', 'description')
    prepopulated_fields = {'slug': ('title_en',)}
    inlines = [SubjectInline]


class ChapterInline(admin.TabularInline):
    model = Chapter
    extra = 1


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'name_en', 'course', 'code', 'order')
    list_filter = ('course__category', 'course')
    search_fields = ('name', 'name_en', 'code')
    inlines = [ChapterInline]


@admin.register(StudyMaterial)
class StudyMaterialAdmin(admin.ModelAdmin):
    list_display = ('title', 'title_en', 'subject', 'chapter', 'material_type', 'is_downloadable', 'uploaded_at')
    list_filter = ('material_type', 'is_downloadable', 'subject__course')
    search_fields = ('title', 'title_en', 'content')


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'enrolled_at', 'progress_percent', 'is_completed')
    list_filter = ('is_completed', 'course')
    search_fields = ('student__username', 'course__title')
