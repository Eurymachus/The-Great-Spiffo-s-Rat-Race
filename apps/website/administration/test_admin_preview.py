from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse

from config.release_controls import enabled, release_state, destination_available
from pages.models import Page
from registry.models import Participant
from .models import ReleaseConfiguration


@override_settings(ALLOWED_HOSTS=["testserver", "dev.example.test"])
class AdminPreviewTests(TestCase):
    def setUp(self):
        self.owner = Participant.objects.create_superuser("preview@example.invalid", "Preview", "password")
        self.staff = Participant.objects.create_user("staff@example.invalid", "Staff", "password", is_staff=True)
        self.member = Participant.objects.create_user("member@example.invalid", "Member", "password")
        self.controls = ReleaseConfiguration.objects.create(construction=True)

    def test_defaults_and_independent_superuser_only_policy(self):
        self.assertFalse(enabled("rr2", self.owner))
        self.controls.rr2_admin_preview = True
        self.controls.save()
        self.assertTrue(enabled("rr2", self.owner))
        self.assertTrue(enabled("construction", self.owner))
        self.assertFalse(enabled("registration", self.owner))
        for user in (None, self.staff, self.member):
            self.assertFalse(enabled("rr2", user))
        self.owner.is_active = False
        self.assertFalse(enabled("rr2", self.owner))
        self.assertFalse(release_state()["rr2"])

    def test_construction_and_rr2_require_separate_overrides_and_no_cache(self):
        self.client.force_login(self.owner)
        path = reverse("registry:submit_run")
        self.assertEqual(self.client.get(path, HTTP_HOST="dev.example.test").status_code, 503)
        self.controls.construction_admin_preview = True
        self.controls.save()
        self.assertEqual(self.client.get(path, HTTP_HOST="dev.example.test").status_code, 403)
        self.controls.rr2_admin_preview = True
        self.controls.save()
        response = self.client.get(path, HTTP_HOST="dev.example.test")
        self.assertContains(response, "Admin preview: release closed")
        self.assertContains(response, "Tracker export")
        self.assertIn("no-store", response["Cache-Control"])
        for user in (self.staff, self.member):
            self.client.force_login(user)
            self.assertEqual(self.client.get(path, HTTP_HOST="dev.example.test").status_code, 503)
        self.client.logout()
        self.assertEqual(self.client.get(path, HTTP_HOST="dev.example.test").status_code, 503)
        self.controls.construction = False
        self.controls.save()
        self.assertEqual(self.client.get(path).status_code, 403)
        self.assertEqual(self.client.post(path, {}).status_code, 403)

    def test_navigation_and_managed_page_follow_viewer_not_public_state(self):
        self.controls.rr2_admin_preview = True
        self.controls.save()
        page = Page.objects.create(title="Preview rules", slug="preview-rules", public_path="preview-rules", required_release="rr2")
        self.assertTrue(page.is_visible_to(self.owner))
        self.assertFalse(page.is_visible_to(self.staff))
        self.assertTrue(destination_available("/account/submit/", self.owner))
        self.assertFalse(destination_available("/account/submit/", self.member))
        self.assertFalse(enabled("rr2"))

    def test_callback_reaches_validation_only_for_preview_superuser(self):
        self.controls.youtube_connect_admin_preview = True
        self.controls.construction_admin_preview = True
        self.controls.save()
        self.client.force_login(self.owner)
        with patch("registry.views.consume_youtube_state") as state, patch("registry.views.exchange_youtube_code") as exchange:
            response = self.client.get(reverse("registry:youtube_callback"), {"error": "access_denied", "state": "test"}, HTTP_HOST="dev.example.test")
            self.assertEqual(response.status_code, 302)
            state.assert_called_once()
            exchange.assert_not_called()
            self.client.force_login(self.member)
            self.assertEqual(self.client.get(reverse("registry:youtube_callback"), HTTP_HOST="dev.example.test").status_code, 503)
            self.assertEqual(state.call_count, 1)

    def test_overrides_saved_with_admin_audit_and_revoke_immediately(self):
        self.client.force_login(self.owner)
        url = reverse("admin:administration_releaseconfiguration_change", args=[1])
        response = self.client.post(url, {"construction": "on", "construction_admin_preview": "on", "rr2_admin_preview": "on"})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(enabled("rr2", self.owner))
        self.assertFalse(enabled("rr2"))
        self.client.post(url, {"construction": "on"})
        self.assertFalse(enabled("rr2", self.owner))

    def test_registration_preview_get_preserves_signed_in_account(self):
        self.controls.construction_admin_preview = True
        self.controls.registration_admin_preview = True
        self.controls.save()
        self.client.force_login(self.owner)
        response = self.client.get(reverse("registry:register"), HTTP_HOST="dev.example.test")
        self.assertContains(response, "Sign Up")
        self.assertContains(response, "Admin preview: release closed")
        self.assertContains(response, "This preview cannot create an account.")
        self.assertNotContains(response, "registration_validation.js")
        self.assertNotContains(response, "data-validation-url")
        self.assertContains(response, '<button type="submit" disabled>Create account</button>')
        self.assertEqual(self.client.session["_auth_user_id"], str(self.owner.pk))
