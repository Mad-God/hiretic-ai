from django.urls import path
from . import views

urlpatterns = [
    # Dummy test endpoints
    path('test/', views.dummy_view, name='jobs-test'),
    path('api/test/', views.api_dummy_view, name='jobs-api-test'),
    
    # Main job views
    path('dashboard/', views.jobs_dashboard, name='jobs-dashboard'),
    path('list/', views.jobs_list, name='jobs-list'),
    path('detail/', views.fetch_job_detail, name='job-detail'),
    path('api/openings/<int:pk>/', views.fetch_job_detail, name='fetch-job-detail'),
    path('ai-suggestions/', views.job_ai_suggestions, name='job-ai-suggestions'),
]
