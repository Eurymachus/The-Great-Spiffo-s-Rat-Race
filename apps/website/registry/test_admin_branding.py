from types import SimpleNamespace
from unittest.mock import patch

from django.core.files.base import ContentFile
from django.test import TestCase, override_settings
from django.urls import reverse

from registry.models import Participant


@override_settings(SITE_MAINTENANCE_MODE=True)
class AdminBrandingTests(TestCase):
    def setUp(self):
        self.user = Participant.objects.create_user(
            email="brand@example.test", nickname="BrandTester",
            password="test-only", status="verified", is_staff=True,
        )
        self.url = reverse("admin:branding_logo")
        self.image = ContentFile(b"\x89PNG\r\n\x1a\nlogo", name="logo.png")
        self.brand = SimpleNamespace(
            enable_header_logo=True, header_logo_asset=None, header_logo=self.image,
            enable_favicon=False, favicon_asset=None, favicon=None,
        )

    def test_staff_can_load_logo_while_public_routes_remain_closed(self):
        self.client.force_login(self.user)
        with patch("branding.models.SiteBranding.current", return_value=self.brand):
            response = self.client.get(self.url)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response["Content-Type"], "image/png")
            self.assertIn("no-store", response["Cache-Control"])
            self.assertIn("private", response["Cache-Control"])
            self.assertEqual(b"".join(response.streaming_content), b"\x89PNG\r\n\x1a\nlogo")
        self.assertEqual(self.client.get("/").status_code, 503)

    def test_anonymous_nonstaff_and_inactive_users_cannot_fetch_logo(self):
        self.assertEqual(self.client.get(self.url).status_code, 302)
        for staff, active in ((False, True), (True, False)):
            self.user.is_staff, self.user.is_active = staff, active
            self.user.save(update_fields=["is_staff", "is_active"])
            self.client.force_login(self.user)
            self.assertEqual(self.client.get(self.url).status_code, 302)

    def test_favicon_fallback_and_missing_configuration(self):
        self.client.force_login(self.user)
        self.brand.enable_header_logo = False
        self.brand.enable_favicon = True
        self.brand.favicon = self.image
        with patch("branding.models.SiteBranding.current", return_value=self.brand):
            response = self.client.get(self.url)
            self.assertEqual(response.status_code, 200)
            response.close()
        with patch("branding.models.SiteBranding.current", return_value=None):
            self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_route_does_not_accept_arbitrary_paths_or_writes(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(self.url).status_code, 405)
        self.assertNotEqual(self.client.get(self.url + "other.png").status_code, 200)

