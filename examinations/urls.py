from django.urls import path
from . import views

app_name = 'examinations'

urlpatterns = [
    path('', views.exam_list_view, name='list'),
    path('my-results/', views.my_results_view, name='my_results'),
    path('<int:pk>/', views.exam_detail_view, name='detail'),
    path('<int:pk>/take/', views.take_exam_view, name='take_exam'),
    path('session/<int:session_id>/submit/', views.submit_exam_view, name='submit_exam'),
    path('result/<int:pk>/', views.result_detail_view, name='result_detail'),
]
