from django.urls import path
from .views import (
    RegisterView,
    ProfileView,
    ChangePasswordView,
    LogoutView,
    PasswordResetView,
    PasswordResetConfirmView,
    VerifyEmailView,
    UserListView
)

urlpatterns = [
    path(
        "register/",
        RegisterView.as_view()
    ),
    path(
        "profile/",
        ProfileView.as_view()
    ),

    path(
        "change-password/",
        ChangePasswordView.as_view()
    ),
    path(
        "logout/",
        LogoutView.as_view()
    ),
    path(
        "password-reset/",
        PasswordResetView.as_view()
    ),
    path(
        "password-reset-confirm/",
        PasswordResetConfirmView.as_view()
    ),
    path(
    "verify-email/",
    VerifyEmailView.as_view()
    ),
    path(
    "users/",
    UserListView.as_view()
    ),
]