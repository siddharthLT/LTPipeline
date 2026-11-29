"""Emailed one-time sign-in codes (the sharepoint deployment). A code is 6 digits, lasts 10 minutes, allows 5 tries and works once."""
import hashlib
import hmac
import os
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model, login
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from .models import LoginCode

CODE_TTL = timedelta(minutes=10)
MAX_TRIES = 5
RESEND_AFTER = timedelta(seconds=30)
MAX_CODES, WINDOW = 5, timedelta(minutes=15)  # at most 5 emails per address per 15 minutes
BACKEND = 'accounts.backends.OTPBackend'

DENIED, TOO_MANY, WAIT, SEND_FAILED = 'denied', 'too_many', 'wait', 'send_failed'


def clean(email):
    return (email or '').strip().lower()


def allowed_user(email):
    """The active user behind this address, or None. Team members and customer logins are both just users."""
    return get_user_model().objects.filter(email__iexact=clean(email), is_active=True).first()


def _hash(email, code):
    return hmac.new(settings.SECRET_KEY.encode(), ('%s:%s' % (clean(email), code)).encode(), hashlib.sha256).hexdigest()


def _message(code):
    text = ('Your Lunartree sign-in code is %s.\n\nIt works once and expires in 10 minutes. '
            "If you did not try to sign in, you can ignore this email." % code)
    html = ('<!doctype html><html><body style="margin:0;padding:0;background:#F4F7F7;"><table role="presentation" width="100%%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:28px 12px;">'
            '<table role="presentation" width="480" cellpadding="0" cellspacing="0" style="width:100%%;max-width:480px;background:#FFFFFF;border:1px solid #E3E8E8;border-radius:16px;font-family:Geist,-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif;">'
            '<tr><td style="padding:28px 32px 8px;font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#035F62;">Lunartree</td></tr>'
            '<tr><td style="padding:0 32px;font-size:20px;font-weight:700;color:#292D2E;">Your sign-in code</td></tr>'
            '<tr><td style="padding:18px 32px;"><div style="background:#F0F9F9;border-radius:12px;padding:18px;text-align:center;font-size:34px;font-weight:700;letter-spacing:.3em;color:#035F62;">%s</div></td></tr>'
            '<tr><td style="padding:0 32px 28px;font-size:13px;line-height:1.5;color:#5D6668;">It works once and expires in 10 minutes. If you did not try to sign in, you can ignore this email.</td></tr>'
            '</table></td></tr></table></body></html>' % code)
    return 'Your Lunartree sign-in code: %s' % code, html, text


def _deliver(email, code):
    subject, html, text = _message(code)
    if settings.DEBUG and os.environ.get('OTP_CONSOLE'):  # local testing: print the code instead of emailing a real person
        print('OTP for %s: %s' % (email, code))
        return
    from pipeline.digest_email import send  # the same Resend key and sender the digest uses
    send(email, subject, html, text)


def request_code(email):
    """Email a fresh code. Returns None when sent, else DENIED, TOO_MANY, WAIT or SEND_FAILED."""
    email = clean(email)
    if not allowed_user(email):
        return DENIED
    now = timezone.now()
    recent = LoginCode.objects.filter(email=email, created_at__gte=now - WINDOW)
    if recent.count() >= MAX_CODES:
        return TOO_MANY
    if recent.filter(created_at__gte=now - RESEND_AFTER).exists():
        return WAIT
    code = '%06d' % secrets.randbelow(10 ** 6)
    with transaction.atomic():
        LoginCode.objects.filter(email=email, used=False).update(used=True)  # a new code replaces the old one
        row = LoginCode.objects.create(email=email, code_hash=_hash(email, code))
    try:
        _deliver(email, code)
    except Exception:
        row.delete()
        return SEND_FAILED
    return None


def verify(request, email, code):
    """Check the code and, if right, sign the person in. Returns True or False."""
    email, code = clean(email), (code or '').strip().replace(' ', '')
    user = allowed_user(email)
    if not user or not (code.isdigit() and len(code) == 6):
        return False
    with transaction.atomic():
        row = LoginCode.objects.select_for_update().filter(email=email, used=False, created_at__gte=timezone.now() - CODE_TTL).first()
        if not row or row.attempts >= MAX_TRIES:
            return False
        LoginCode.objects.filter(pk=row.pk).update(attempts=F('attempts') + 1)
        if not hmac.compare_digest(row.code_hash, _hash(email, code)):
            return False
        row.used = True
        row.save(update_fields=['used'])
    login(request, user, backend=BACKEND)
    return True
