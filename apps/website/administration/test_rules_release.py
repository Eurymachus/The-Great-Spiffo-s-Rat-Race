from django.test import TestCase, override_settings
from django.urls import reverse

from pages.models import Page
from registry.models import Participant

from .models import ReleaseConfiguration


@override_settings(ALLOWED_HOSTS=["testserver", "localhost", "rules.example.test"])
class RulesReleaseTests(TestCase):
    routes = ("/rules/", "/exploits/")

    def setUp(self):
        self.controls = ReleaseConfiguration.objects.create(construction=False)
        self.owner = Participant.objects.create_superuser("rules-owner@example.test", "Rules owner")
        self.staff = Participant.objects.create_user("rules-staff@example.test", "Rules staff", is_staff=True)

    def assert_rules_navigation(self, visible, *, host="testserver"):
        response = self.client.get("/", HTTP_HOST=host)
        for route in self.routes:
            assertion = self.assertContains if visible else self.assertNotContains
            assertion(response, f'href="{route}"')

    def test_closed_even_with_rr2_on(self):
        self.controls.rr2 = True
        self.controls.save()
        for route in self.routes:
            self.assertEqual(self.client.get(route, HTTP_HOST="localhost").status_code, 403)
        response = self.client.get("/exploits/", HTTP_HOST="localhost")
        self.assertNotContains(response, "When in doubt, ask before acting.", status_code=403)
        self.assertNotContains(response, "Running skill abuse", status_code=403)
        self.assert_rules_navigation(False)
        self.assertQuerySetEqual(
            Page.objects.filter(public_path__in=["rules", "exploits"]).values_list("required_release", flat=True),
            ["rules", "rules"],
            ordered=False,
        )

    def test_public_rules_open_without_opening_rr2(self):
        self.controls.rules = True
        self.controls.save()
        for route in self.routes:
            self.assertEqual(self.client.get(route).status_code, 200)
        response = self.client.get("/exploits/")
        self.assertContains(response, "When in doubt, ask before acting.")
        self.assertContains(response, "Running skill abuse")
        self.assert_rules_navigation(True)
        self.assertEqual(self.client.get("/leaderboard/").status_code, 403)
        self.assertFalse(self.client.get(reverse("health-live")).json()["features"]["rr2"])

    def test_rules_preview_requires_superuser_and_construction_preview(self):
        self.controls.construction = True
        self.controls.rules_admin_preview = True
        self.controls.save()
        host = "rules.example.test"
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get("/rules/", HTTP_HOST=host).status_code, 503)
        self.controls.construction_admin_preview = True
        self.controls.save()
        for route in self.routes:
            self.assertContains(self.client.get(route, HTTP_HOST=host), "Admin preview: release closed")
        self.assert_rules_navigation(True, host=host)
        self.assertEqual(self.client.get("/leaderboard/", HTTP_HOST=host).status_code, 403)
        self.client.force_login(self.staff)
        for route in self.routes:
            self.assertEqual(self.client.get(route, HTTP_HOST=host).status_code, 503)
            self.assertEqual(self.client.get(route, HTTP_HOST="localhost").status_code, 403)
        self.client.logout()
        self.controls.rules = True
        self.controls.save()
        for route in self.routes:
            self.assertEqual(self.client.get(route, HTTP_HOST=host).status_code, 503)
