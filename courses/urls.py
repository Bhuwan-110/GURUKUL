from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('', views.course_list_view, name='list'),
    path('my-courses/', views.my_courses_view, name='my_courses'),
    path('<slug:slug>/', views.course_detail_view, name='detail'),
    path('<slug:slug>/enroll/', views.enroll_course_view, name='enroll'),
    path('material/<int:pk>/', views.study_material_detail_view, name='material_detail'),
]
