"""Privacy-preserving account lifecycle diagnostics."""

import json
import logging
from datetime import datetime, timezone
from smtplib import SMTPResponseException
from urllib.error import HTTPError
from uuid import UUID, uuid4


OPERATIONS = {
    "registry:register": "signup",
    "registry:login": "signin",
    "admin:login": "admin-signin",
    "registry:thanks": "correct-email",
    "registry:resend": "resend",
    "registry:verify": "verify-email",
    "registry:password_reset": "password-reset",
    "registry:password_reset_confirm": "confirm-password-reset",
}
logger = logging.getLogger("ratrace.account")


def operation_for(request):
    match = getattr(request, "resolver_match", None)
    return OPERATIONS.get(getattr(match, "view_name", None))


def request_id(request):
    if not hasattr(request, "account_audit_id"):
        request.account_audit_id = uuid4().hex
    return request.account_audit_id


def record(request, outcome, *, status=None, participant=None, error=None):
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "request_id": request_id(request),
        "operation": operation_for(request) or "account-request",
        "outcome": outcome,
    }
    participant_id = getattr(participant, "pk", None)
    if isinstance(participant_id, UUID):
        event["participant_id"] = str(participant_id)
    if status is not None:
        event["http_status"] = status
    if error is not None:
        event["failure_class"] = type(error).__name__
        if isinstance(error, HTTPError) and type(error.code) is int:
            event["provider_status"] = error.code
        elif isinstance(error, SMTPResponseException) and type(error.smtp_code) is int:
            event["provider_status"] = error.smtp_code
    logger.log(logging.WARNING if error or outcome.startswith("email-failed") else logging.INFO,
               "%s", json.dumps(event, separators=(",", ":")))


class AccountAuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        operation = operation_for(request)
        if operation and (request.method == "POST" or operation in {"verify-email", "confirm-password-reset"}):
            outcome = getattr(request, "account_audit_outcome", None)
            if response.status_code >= 500:
                outcome = "server-error"
            elif outcome is None:
                if operation == "admin-signin" and response.status_code == 200:
                    outcome = "validation-rejected"
                else:
                    outcome = {400: "invalid-request", 403: "denied", 429: "rate-limited"}.get(
                        response.status_code, "request-completed",
                    )
            record(request, outcome, status=response.status_code,
                   participant=getattr(request, "account_audit_participant", None))
            response["X-Request-ID"] = request_id(request)
        return response


class SafeRequestLogFilter(logging.Filter):
    """Keep framework warnings useful without raw URLs or exception text."""

    def filter(self, entry):
        request = getattr(entry, "request", None)
        event = {"event": "framework-request",
                 "operation": operation_for(request) or "other-request"}
        if request is not None:
            event["request_id"] = request_id(request)
        if type(getattr(entry, "status_code", None)) is int:
            event["http_status"] = entry.status_code
        if entry.exc_info:
            event["failure_class"] = entry.exc_info[0].__name__
        entry.msg = json.dumps(event, separators=(",", ":"))
        entry.args = ()
        entry.exc_info = entry.exc_text = entry.stack_info = None
        return True
