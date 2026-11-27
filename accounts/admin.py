from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('GuRuKuL Profile Details', {
            'fields': (
                'role',
                'phone',
                'avatar',
                'bio',
                'student_id',
                'institution_or_grade',
                'date_of_birth',
                'address',
                'theme_preference',
                'language_preference',
            )
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Role & Student Info', {
            'fields': (
                'role',
                'phone',
                'student_id',
                'institution_or_grade',
            )
        }),
    )
    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'role',
        'student_id',
        'institution_or_grade',
        'is_active',
    )
    list_filter = ('role', 'is_staff', 'is_superuser', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'student_id')
