from django.urls import path
from .views import (
    RegisterView,
    LoginView,
    PasswordResetRequestView,
    OTPVerifyView,
    PasswordResetConfirmView,
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('register', RegisterView.as_view(), name='register-no-slash'),
    path('login/', LoginView.as_view(), name='login'),
    path('login', LoginView.as_view(), name='login-no-slash'),
    path(
        'password-reset-request/',
        PasswordResetRequestView.as_view(),
        name='password_reset_request',
    ),
    path('otp-verify/', OTPVerifyView.as_view(), name='otp_verify'),
    path(
        'password-reset-confirm/',
        PasswordResetConfirmView.as_view(),
        name='password_reset_confirm',
    ),
]