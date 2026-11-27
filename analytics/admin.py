from django.contrib import admin
from .models import Announcement, StudyLog


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'title_en', 'category', 'is_urgent', 'is_active', 'published_at')
    list_filter = ('category', 'is_urgent', 'is_active')
    search_fields = ('title', 'title_en', 'content')


@admin.register(StudyLog)
class StudyLogAdmin(admin.ModelAdmin):
    list_display = ('student', 'material', 'duration_seconds', 'viewed_at')
    list_filter = ('student', 'material__material_type')
    search_fields = ('student__username', 'material__title')
