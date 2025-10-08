from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .forms import (
    LoginForm,
    PasswordResetConfirmForm,
    PasswordResetRequestForm,
    ProfileEditForm,
    SignupForm,
)
from .models import EmailVerificationToken, PasswordResetToken, User
from .serializers import LoginSerializer, ProfileSerializer, SignupSerializer


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def signup(request):
    serializer = SignupSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()

    token = EmailVerificationToken.objects.create(user=user, token=EmailVerificationToken.generate_token())
    verify_url = request.build_absolute_uri(reverse("verify-email") + f"?token={token.token}")
    send_mail(
        subject="Verify your email",
        message=f"Click to verify your email: {verify_url}",
        from_email=None,
        recipient_list=[user.email],
        fail_silently=True,
    )
    return Response({"detail": "Signup successful. Check your email to verify."}, status=status.HTTP_201_CREATED)


def signup_page(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                name=form.cleaned_data.get('name', ''),
            )
            token = EmailVerificationToken.objects.create(user=user, token=EmailVerificationToken.generate_token())
            verify_url = request.build_absolute_uri(reverse("verify-email") + f"?token={token.token}")
            send_mail(
                subject="Verify your email",
                message=f"Click to verify your email: {verify_url}",
                from_email=None,
                recipient_list=[user.email],
                fail_silently=True,
            )
            return redirect('login-page')
    else:
        form = SignupForm()
    return render(request, 'accounts/signup.html', {'form': form})


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.validated_data["user"]
    login(request, user)
    return Response({"detail": "Logged in"})


def login_page(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(email=form.cleaned_data['email'], password=form.cleaned_data['password'])
            if user:
                login(request, user)
                return redirect('homepage')
            else:
                messages.error(request, 'Invalid email or password')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


@api_view(["POST"])
def logout_view2(request):
    logout(request)
    return Response({"detail": "Logged out"})



def logout_view(request):
    logout(request)  # Logs the user out
    messages.success(request, "You have been logged out successfully.")  
    return redirect('login-page')  # Redirect to login or home page




@api_view(["GET"])
def profile(request):
    serializer = ProfileSerializer(request.user)
    return Response(serializer.data)


@login_required
def profile_page(request):
    return render(request, 'accounts/profile.html', {'user': request.user})


@api_view(["PATCH"])
def profile_edit(request):
    serializer = ProfileSerializer(request.user, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


@login_required
def profile_edit_page(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST)
        if form.is_valid():
            request.user.name = form.cleaned_data.get('name', request.user.name)
            request.user.save(update_fields=['name'])
            return redirect('profile-page')
    else:
        form = ProfileEditForm(initial={'name': request.user.name})
    return render(request, 'accounts/profile_edit.html', {'form': form})


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def verify_email(request):
    token_value = request.query_params.get("token")
    token = get_object_or_404(EmailVerificationToken, token=token_value, is_used=False)
    token.is_used = True
    token.save(update_fields=["is_used"])
    token.user.email_verified = True
    token.user.save(update_fields=["email_verified"])
    return Response({"detail": "Email verified"})


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def request_password_reset(request):
    email = request.data.get("email")
    user = get_object_or_404(User, email=email)
    token = PasswordResetToken.objects.create(user=user, token=PasswordResetToken.generate_token())
    reset_url = request.build_absolute_uri(reverse("password-reset-confirm") + f"?token={token.token}")
    send_mail(
        subject="Password reset",
        message=f"Click to reset password: {reset_url}",
        from_email=None,
        recipient_list=[user.email],
        fail_silently=True,
    )
    return Response({"detail": "Password reset email sent"})


def password_reset_page(request):
    if request.method == 'POST':
        form = PasswordResetRequestForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            user = get_object_or_404(User, email=email)
            token = PasswordResetToken.objects.create(user=user, token=PasswordResetToken.generate_token())
            reset_url = request.build_absolute_uri(reverse("password-reset-confirm") + f"?token={token.token}")
            send_mail(
                subject="Password reset",
                message=f"Click to reset password: {reset_url}",
                from_email=None,
                recipient_list=[user.email],
                fail_silently=True,
            )
            return redirect('login-page')
    else:
        form = PasswordResetRequestForm()
    return render(request, 'accounts/password_reset.html', {'form': form})


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def password_reset_confirm(request):
    token_value = request.query_params.get("token")
    new_password = request.data.get("password")
    token = get_object_or_404(PasswordResetToken, token=token_value, is_used=False)
    user = token.user
    user.set_password(new_password)
    user.save(update_fields=["password"])
    token.is_used = True
    token.save(update_fields=["is_used"])
    return Response({"detail": "Password reset successful"})


def password_reset_confirm_page(request):
    token_value = request.GET.get('token')
    if request.method == 'POST':
        form = PasswordResetConfirmForm(request.POST)
        if form.is_valid():
            token = get_object_or_404(PasswordResetToken, token=token_value, is_used=False)
            user = token.user
            user.set_password(form.cleaned_data['password'])
            user.save(update_fields=['password'])
            token.is_used = True
            token.save(update_fields=['is_used'])
            return redirect('login-page')
    else:
        form = PasswordResetConfirmForm()
    return render(request, 'accounts/password_reset_confirm.html', {'form': form})


def homepage(request):
    if not request.user.is_authenticated:
        return redirect('login-page')
    main_resume = request.user.resumes.filter(is_main_resume=True)
    if not main_resume:
        main_resume = {}
    else:
        main_resume = main_resume.first()
    return render(request, 'homepage.html', {'user': request.user, "main_resume": main_resume})
