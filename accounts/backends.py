from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class PasswordBackend(ModelBackend):
    """Email and password sign-in for the Lunartree team (pipeline, usage, admin). Customer logins never get in this way."""

    def user_can_authenticate(self, user):
        return super().user_can_authenticate(user) and not user.is_external


class OTPBackend:
    """Sessions created by the emailed code. Only the sharepoint deployment honours them, so a customer session is worthless anywhere else."""

    def authenticate(self, request, **kwargs):
        return None  # sessions are created by accounts.otp.verify, never by authenticate()

    def get_user(self, user_id):
        if settings.APP_MODE != 'sharepoint':
            return None
        user = get_user_model().objects.filter(pk=user_id).first()
        return user if user and user.is_active else None
