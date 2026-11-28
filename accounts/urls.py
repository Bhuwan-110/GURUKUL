from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('activate/<str:token>/', views.activate_account_view, name='activate'),
    path('update-theme/', views.update_theme_api, name='update_theme_api'),

    # Password Reset
    path('password-reset/', views.GurukulPasswordResetView.as_view(), name='password_reset'),
    path('password-reset/done/', views.GurukulPasswordResetDoneView.as_view(), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', views.GurukulPasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('password-reset-complete/', views.GurukulPasswordResetCompleteView.as_view(), name='password_reset_complete'),
]
