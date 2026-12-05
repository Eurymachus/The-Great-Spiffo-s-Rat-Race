"""Account-wide password challenge shared by the two sign-in views."""

import hashlib
import unicodedata
from contextlib import contextmanager
from threading import RLock

from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.core.exceptions import PermissionDenied
from django.db import connection, transaction
from django.http.request import split_domain_port

from operations.runtime_state import (
    clear_rate_limit, increment_rate_limit, rate_limit_attempts, rate_limit_exceeded,
)
from registry.turnstile import validate_turnstile

from .ip_preview import trusted_preview_address


SIGN_IN_VIEWS = {"registry:login", "admin:login"}
FAILURE_SCOPE = "sign-in-failures"
TURNSTILE_ACTION = "password_sign_in"
FAILURE_LIMIT = 3
FAILURE_WINDOW = 15 * 60
_development_lock = RLock()


@contextmanager
def lock_sign_in_account(account):
    if connection.vendor != "postgresql":
        # Local development and SQLite tests run in one process.
        with _development_lock:
            yield
        return
    lock_id = int.from_bytes(
        hashlib.sha256(f"rat-race:password-sign-in:{account}".encode()).digest()[:8],
        byteorder="big", signed=True,
    )
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [lock_id])
        yield


class SignInChallengeBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        match = getattr(request, "resolver_match", None)
        if not match or match.view_name not in SIGN_IN_VIEWS:
            return None  # Preserve the legacy backend for other callers and existing sessions.
        if not username or password is None:
            raise PermissionDenied

        account = unicodedata.normalize("NFKC", username.strip()).casefold()
        with lock_sign_in_account(account):
            needs_challenge = rate_limit_attempts(FAILURE_SCOPE, account) >= FAILURE_LIMIT
            if not needs_challenge:
                user = self.check_password(request, account, username, password, match.view_name)
        if not needs_challenge:
            if user is None:
                raise PermissionDenied
            return user

        # Siteverify may be slow. Do not hold the per-account lock during its network call.
        token = request.POST.get("cf-turnstile-response", "")
        hostname, _ = split_domain_port(request.get_host())
        if (not validate_turnstile(token, trusted_preview_address(request),
                                   action=TURNSTILE_ACTION, hostname=hostname)
                or rate_limit_exceeded("sign-in-used-token", hashlib.sha256(token.encode()).hexdigest(), 1, 300)):
            request.sign_in_challenge_required = True
            request.account_audit_outcome = "captcha-rejected" if token else "captcha-required"
            raise PermissionDenied
        with lock_sign_in_account(account):
            user = self.check_password(request, account, username, password, match.view_name)
        if user is None:
            request.sign_in_challenge_required = True
            raise PermissionDenied
        return user

    def check_password(self, request, account, username, password, view):
        user_model = get_user_model()
        try:
            user = user_model._default_manager.get_by_natural_key(username.strip().casefold())
        except user_model.DoesNotExist:
            user_model().set_password(password)  # Match Django's unknown-user hashing behavior.
        else:
            if user.check_password(password):
                if self.user_can_authenticate(user) and (view != "admin:login" or user.is_staff):
                    clear_rate_limit(FAILURE_SCOPE, account)
                    request.account_audit_outcome = "credentials-accepted"
                    request.account_audit_participant = user
                    return user
                request.account_audit_outcome = "credentials-rejected"
                return None  # Correct password on an ineligible account is not a failed password.
        request.account_audit_outcome = "credentials-rejected"
        if increment_rate_limit(FAILURE_SCOPE, account, FAILURE_WINDOW) >= FAILURE_LIMIT:
            request.sign_in_challenge_required = True
        return None
