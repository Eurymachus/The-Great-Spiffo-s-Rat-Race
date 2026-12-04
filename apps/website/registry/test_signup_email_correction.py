from unittest.mock import patch

from django.core import mail, signing
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import Participant
from .tokens import VERIFICATION_SALT, create_verification_token


@override_settings(SITE_MAINTENANCE_MODE=False, EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class SignupEmailCorrectionTests(TestCase):
    def setUp(self):
        gate = patch("registry.views.registration_email_correction_enabled", return_value=True)
        self.gate = gate.start()
        self.addCleanup(gate.stop)
        self.participant = Participant.objects.create_user("typo@example.invalid", "Racer", "password", is_active=False)
        session = self.client.session
        session["registered_nickname"] = self.participant.nickname
        session["registered_participant_id"] = str(self.participant.pk)
        session.save()
        self.thanks = reverse("registry:thanks")

    def verify(self, token):
        return self.client.get(reverse("registry:verify", kwargs={"token": token}))

    @patch("registry.views.enabled", return_value=True)
    def test_pending_browser_cannot_correct_before_drain_gate_opens(self, enabled):
        self.gate.return_value = False
        self.assertNotContains(self.client.get(self.thanks), "Update email and send verification")
        self.assertEqual(self.client.post(self.thanks, {"email": "new@example.invalid"}).status_code, 403)
        self.participant.refresh_from_db()
        self.assertEqual(self.participant.email, "typo@example.invalid")

    @patch("registry.views.enabled", return_value=True)
    def test_corrects_address_not_account_and_invalidates_legacy_and_cycled_links(self, enabled):
        old = signing.dumps({"participant_id": str(self.participant.pk), "email": self.participant.email},
                            salt=VERIFICATION_SALT, compress=True)
        self.assertContains(self.client.get(self.thanks), self.participant.email)
        self.assertRedirects(self.client.post(self.thanks, {"email": "Right@Example.Invalid"}), self.thanks)
        self.participant.refresh_from_db()
        self.assertEqual(self.participant.email, "right@example.invalid")
        self.assertEqual(mail.outbox[0].to, ["right@example.invalid"])
        self.assertEqual(self.verify(old).status_code, 400)
        intermediate = create_verification_token(self.participant)
        self.assertRedirects(self.client.post(self.thanks, {"email": "typo@example.invalid"}), self.thanks)
        self.participant.refresh_from_db()
        self.assertEqual(self.verify(old).status_code, 400)
        self.assertEqual(self.verify(intermediate).status_code, 400)
        self.assertEqual(self.verify(create_verification_token(self.participant)).status_code, 200)
        self.participant.refresh_from_db()
        self.assertTrue(self.participant.is_active)

    @patch("registry.views.enabled", return_value=True)
    def test_no_foreign_or_verified_account_changes(self, enabled):
        verified = Participant.objects.create_user("taken@example.invalid", "Other", "password",
                                                   status=Participant.Status.VERIFIED)
        other = Client()
        self.assertEqual(other.post(self.thanks, {"email": verified.email, "participant_id": self.participant.pk}).status_code, 302)
        self.assertContains(self.client.post(self.thanks, {"email": "TAKEN@example.invalid"}),
                            "We couldn’t use that address.", status_code=400)
        self.participant.refresh_from_db()
        self.assertEqual(self.participant.email, "typo@example.invalid")
        self.participant.status = Participant.Status.VERIFIED
        self.participant.is_active = True
        self.participant.save(update_fields=("status", "is_active"))
        self.client.post(self.thanks, {"email": "new@example.invalid"})
        self.participant.refresh_from_db()
        self.assertEqual(self.participant.email, "typo@example.invalid")

    @patch("registry.views.enabled", return_value=True)
    @patch("registry.views.send_verification_email", side_effect=OSError)
    def test_failed_delivery_keeps_corrected_address_and_resend_route(self, send, enabled):
        self.assertRedirects(self.client.post(self.thanks, {"email": "new@example.invalid"}), self.thanks)
        self.participant.refresh_from_db()
        self.assertEqual(self.participant.email, "new@example.invalid")
        self.assertIsNone(self.participant.verification_sent_at)
        self.assertContains(self.client.get(self.thanks), "Resend verification email")

    @patch("registry.views.enabled", return_value=True)
    @patch("registry.views.exceeded")
    def test_existing_ip_and_recipient_limits_prevent_change(self, exceeded, enabled):
        for limited in ("resend-ip", "resend-email"):
            exceeded.side_effect = lambda scope, *args: scope == limited
            response = self.client.post(self.thanks, {"email": "new@example.invalid"})
            self.assertContains(response, "Too many requests.", status_code=429)
        self.participant.refresh_from_db()
        self.assertEqual(self.participant.email, "typo@example.invalid")
