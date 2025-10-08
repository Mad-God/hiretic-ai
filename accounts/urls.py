from django.urls import path

from . import views

urlpatterns = [
    path('', views.homepage, name='homepage'),
    path('signup/', views.signup, name='signup'),
    path('signup/page/', views.signup_page, name='signup-page'),
    path('login/', views.login_view, name='login'),
    path('login/page/', views.login_page, name='login-page'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/page/', views.profile_page, name='profile-page'),
    path('profile/edit/', views.profile_edit, name='profile-edit'),
    path('profile/edit/page/', views.profile_edit_page, name='profile-edit-page'),
    path('verify-email/', views.verify_email, name='verify-email'),
    path('password-reset/', views.request_password_reset, name='password-reset'),
    path('password-reset/page/', views.password_reset_page, name='password-reset-page'),
    path('password-reset/confirm/', views.password_reset_confirm, name='password-reset-confirm'),
    path('password-reset/confirm/page/', views.password_reset_confirm_page, name='password-reset-confirm-page'),
]

