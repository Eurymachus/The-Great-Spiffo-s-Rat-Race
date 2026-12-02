from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from registry.models import Participant


@override_settings(DEBUG=False, SITE_MAINTENANCE_MODE=False)
class MissingPageTests(TestCase):
    def setUp(self):
        user = Participant.objects.create_user(
            email="missing@example.test", nickname="MissingPageTester",
            password="test-only", status="verified",
        )
        self.client.force_login(user)

    def test_missing_routes_and_records_use_branded_404(self):
        for path in (
            "/participants/",
            "/participants/00000000-0000-0000-0000-000000000000/",
            "/missing-page",
        ):
            with self.subTest(path=path):
                response = self.client.get(path, follow=True)
                self.assertTemplateUsed(response, "404.html")
                self.assertTemplateUsed(response, "registry/base.html")
                self.assertTemplateUsed(response, "registry/includes/stock_page_header.html")
                self.assertContains(response, "Page not found", status_code=404)
                self.assertContains(response, "Return to home", status_code=404)
                self.assertEqual(response["Cache-Control"], "no-store")

    @override_settings(SITE_MAINTENANCE_MODE=True)
    def test_construction_still_hides_missing_public_pages(self):
        response = self.client.get("/participants/")
        self.assertEqual(response.status_code, 503)
        self.assertTemplateUsed(response, "maintenance.html")

    @override_settings(RULES_ENABLED=False)
    def test_closed_rules_uses_stock_header_with_release_message(self):
        response = self.client.get("/rules/")
        self.assertTemplateUsed(response, "release_closed.html")
        self.assertTemplateUsed(response, "registry/includes/stock_page_header.html")
        self.assertContains(response, "Page unavailable", status_code=403)
        self.assertContains(response, "Not open yet", status_code=403)
        self.assertContains(response, "Rules and Exploits are currently unavailable.", status_code=403)
        self.assertContains(response, "Return to home", status_code=403)
        self.assertEqual(response["Cache-Control"], "no-store")


@override_settings(DEBUG=False)
class AdminPermissionPageTests(TestCase):
    def setUp(self):
        call_command("bootstrap_roles", verbosity=0)
        self.user = Participant.objects.create_user(
            email="reviewer@example.test", nickname="Reviewer", password="test-only", status="verified"
        )
        self.user.groups.add(Group.objects.get(name="Workshop Mod Approver"))
        self.client.force_login(self.user)

    def test_denial_keeps_admin_layout_and_restricted_navigation(self):
        response = self.client.get(reverse("admin:registry_participant_changelist"))
        self.assertEqual(response.status_code, 403)
        self.assertTemplateUsed(response, "admin/permission_denied.html")
        self.assertContains(response, "permission to view participants", status_code=403)
        self.assertContains(response, "Return to dashboard", status_code=403)
        self.assertContains(response, reverse("admin:registry_workshopmod_changelist"), status_code=403)
        self.assertNotContains(response, 'href="' + reverse("admin:registry_participant_changelist") + '"', status_code=403)
        self.assertEqual(response["Cache-Control"], "no-store")

    def test_nonstaff_and_anonymous_still_require_admin_login(self):
        self.user.groups.clear()
        response = self.client.get(reverse("admin:registry_participant_changelist"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("admin:login"), response.url)
        self.client.logout()
        response = self.client.get(reverse("admin:registry_participant_changelist"))
        self.assertEqual(response.status_code, 302)


# Isolated routes exercise Django's actual exception dispatch without exposing
# deliberate failures on the deployed website.
from django.core.exceptions import PermissionDenied, SuspiciousOperation
from django.http import HttpResponse
from django.test import Client, SimpleTestCase
from django.urls import path
from config.urls import handler400, handler403, handler404, handler500


def denied(request):
    raise PermissionDenied("private diagnostic")


def broken(request):
    raise RuntimeError("private diagnostic")


def malformed(request):
    raise SuspiciousOperation("private diagnostic")


def form_target(request):
    return HttpResponse("ok")


urlpatterns = [path("denied/", denied), path("broken/", broken),
               path("malformed/", malformed), path("form/", form_target)]


@override_settings(DEBUG=False, SITE_MAINTENANCE_MODE=False)
class OtherErrorPageTests(TestCase):
    def test_public_permission_and_csrf_pages(self):
        from config.error_views import permission_denied
        from django.test import RequestFactory
        from django.contrib.auth.models import AnonymousUser
        request = RequestFactory().get("/private/")
        request.user = AnonymousUser()
        response = permission_denied(request, PermissionDenied("private diagnostic"))
        self.assertContains(response, "Access denied", status_code=403)
        self.assertNotContains(response, "private diagnostic", status_code=403)
        response = Client(enforce_csrf_checks=True).post("/account/login/", {})
        self.assertContains(response, "Please refresh and try again", status_code=403)
        self.assertEqual(response["Cache-Control"], "no-store")


@override_settings(DEBUG=False, ROOT_URLCONF=__name__, MIDDLEWARE=[])
class StandaloneErrorPageTests(SimpleTestCase):
    def test_server_and_bad_request_handlers_need_no_database(self):
        client = Client(raise_request_exception=False)
        for url, status, title in (("/broken/", 500, "Something went wrong"),
                                   ("/malformed/", 400, "Request not understood")):
            with self.subTest(status=status):
                response = client.get(url)
                self.assertContains(response, title, status_code=status)
                self.assertContains(response, "Return to home", status_code=status)
                self.assertContains(response, "The Great Spiffo", status_code=status)
                self.assertNotContains(response, "private diagnostic", status_code=status)
                self.assertEqual(response["Cache-Control"], "no-store")
