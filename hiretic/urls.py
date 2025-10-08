"""
hiretic/urls.py

Main URL configuration for the Hiretic Django project.

This file defines how URL routes are mapped to different Django apps.
It uses both API routes (for REST endpoints) and standard web routes.

Documentation:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/

Key Sections:
    - Admin routes
    - API routes (accounts, career, jobs)
    - Frontend routes (fallbacks)
    - Static & media handling for development
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static


# ------------------------------------------------------------------------------
# URL PATTERNS
# ------------------------------------------------------------------------------

#: Core URL configuration for the entire project.
urlpatterns = [
    # Django admin interface
    path('admin/', admin.site.urls),

    # API endpoints — typically consumed by frontend clients or external apps
    path('api/accounts/', include('accounts.urls')),  # User authentication, registration, etc.
    path('api/career/', include('career.urls')),      # Career-related endpoints
    path('api/jobs/', include('jobs.urls')),          # Job listing and application endpoints

    # Frontend routes — for browser-based rendering (if using templates)
    path('', include('accounts.urls')),  # Homepage or account-based landing routes
    path('career/', include('career.urls')),
    path('jobs/', include('jobs.urls')),
]


# ------------------------------------------------------------------------------
# STATIC & MEDIA FILES (Development Only)
# ------------------------------------------------------------------------------

if settings.DEBUG:
    """
    When DEBUG=True, serve media files from MEDIA_ROOT through Django.
    This is suitable for local development but not production.
    """
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
