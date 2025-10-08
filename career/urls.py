from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    JobOpeningViewSet,
    JobPortalViewSet,
    RecommendationViewSet,
    ResumeViewSet,
    openings_list_page,
    opening_detail_page,
)

router = DefaultRouter()
router.register(r'resumes', ResumeViewSet, basename='resume')
router.register(r'portals', JobPortalViewSet, basename='portal')
router.register(r'openings', JobOpeningViewSet, basename='opening')
router.register(r'recommendations', RecommendationViewSet, basename='recommendation')

urlpatterns = [
    # path('', include(router.urls)),
    path('openings/page/', openings_list_page, name='openings-list-page'),
    path('openings/<int:pk>/page/', opening_detail_page, name='opening-detail-page'),
]


from django.urls import path
from . import views

urlpatterns = urlpatterns + [
    path("resumes/", views.resume_list, name="resume-list"),
    path("resumes/<int:pk>/", views.resume_detail, name="resume-detail"),
    path("resumes/<int:pk>/set-as-main", views.resume_set_as_main, name="resume-set-as-main"),
    path('resume/<int:pk>/edit/', views.edit_resume, name='resume-edit'),
    path("resumes/upload/", views.resume_upload, name="resume-upload"),
]
