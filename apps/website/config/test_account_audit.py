import json
import logging
from unittest.mock import patch
from urllib.error import HTTPError

from django.test import Client, TestCase, override_settings
from django.urls import reverse

from registry.models import Participant
from .account_audit import SafeRequestLogFilter


@override_settings(SITE_MAINTENANCE_MODE=False)
class AccountAuditTests(TestCase):
    @patch("registry.views.validate_turnstile", return_value=True)
    @patch("registry.views.send_verification_email")
    def test_resend_links_provider_failure_to_request_without_logging_personal_data(self, send, verify):
        racer = Participant.objects.create_user("private@example.invalid", "Private", "unused", is_active=False)
        send.side_effect = HTTPError("https://example.invalid/private-token", 429, "private provider text", {}, None)
        with self.assertLogs("ratrace.account", level="INFO") as logs:
            response = self.client.post(reverse("registry:resend"), {
                "email": racer.email, "cf-turnstile-response": "secret-captcha",
            }, HTTP_X_REQUEST_ID="spoofed")
        failed, completed = [json.loads(record.getMessage()) for record in logs.records]
        self.assertEqual(response.status_code, 200)
        self.assertEqual(failed["request_id"], completed["request_id"])
        self.assertEqual(response["X-Request-ID"], failed["request_id"])
        self.assertEqual(failed["participant_id"], str(racer.pk))
        self.assertEqual(failed["operation"], "resend")
        self.assertEqual(failed["provider_status"], 429)
        self.assertEqual(failed["failure_class"], "HTTPError")
        self.assertTrue(failed["timestamp"].endswith("+00:00"))
        for private in (racer.email, "private-token", "secret-captcha", "spoofed", "private provider text"):
            self.assertNotIn(private, str(logs.output))

    def test_csrf_rejection_has_a_safe_distinct_reason(self):
        with self.assertLogs("ratrace.account", level="INFO") as logs:
            response = Client(enforce_csrf_checks=True).post(reverse("registry:login"), {"password": "secret-password"})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(json.loads(logs.records[0].getMessage())["outcome"], "csrf-rejected")
        self.assertNotIn("secret-password", str(logs.output))

    @patch("registry.views.validate_turnstile", return_value=True)
    @patch("registry.views.send_password_reset_email", return_value=0)
    def test_reset_with_no_backend_acceptance_is_not_reported_as_sent(self, send, verify):
        racer = Participant.objects.create_user("reset@example.invalid", "Reset", "unused",
                                                is_active=True, status=Participant.Status.VERIFIED)
        with self.assertLogs("ratrace.account", level="INFO") as logs:
            response = self.client.post(reverse("registry:password_reset"), {"email": racer.email})
        self.assertEqual(response.status_code, 200)
        message = json.loads(logs.records[0].getMessage())
        self.assertEqual(message["operation"], "password-reset")
        self.assertEqual(message["outcome"], "email-failed-no-acceptance")
        self.assertNotIn(racer.email, str(logs.output))

    def test_framework_filter_strips_url_and_exception_contents(self):
        try:
            raise ValueError("body-secret")
        except ValueError:
            import sys
            entry = logging.LogRecord("django.request", 40, "", 1, "Error %s", ("/verify/token-secret/",), sys.exc_info())
        entry.status_code = 500
        self.assertTrue(SafeRequestLogFilter().filter(entry))
        output = logging.Formatter().format(entry)
        self.assertIn("ValueError", output)
        self.assertNotIn("token-secret", output)
        self.assertNotIn("body-secret", output)
