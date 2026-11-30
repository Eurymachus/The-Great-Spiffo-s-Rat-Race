import os
import subprocess
import sys
from pathlib import Path
from unittest import TestCase

from cryptography.fernet import Fernet
from django.http import HttpResponse
from django.test import RequestFactory, SimpleTestCase, TestCase as DjangoTestCase, override_settings

from .middleware import MaintenanceModeMiddleware
from .staging import StagingNoIndexMiddleware, robots_txt
from .production_environment import (
    TURNSTILE_TEST_SITE_KEY,
    validate_production_environment,
)


@override_settings(
    SITE_MAINTENANCE_MODE=True,
    ALLOWED_HOSTS=["tgsrr.com", "127.0.0.1"],
)
class MaintenanceModeMiddlewareTests(DjangoTestCase):
    def setUp(self):
        self.requests = RequestFactory()
        self.middleware = MaintenanceModeMiddleware(
            lambda request: HttpResponse("application")
        )

    def test_public_homepage_receives_successful_construction_page(self):
        response = self.middleware(
            self.requests.get("/", HTTP_HOST="tgsrr.com")
        )
        response.render()

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Retry-After", response)
        self.assertEqual(response["Cache-Control"], "no-store, max-age=0")
        self.assertContains(
            response,
            "We're preparing the starting line.",
            status_code=200,
        )

    def test_only_safe_homepage_requests_return_success(self):
        for method, path, expected in (
            ("head", "/", 200), ("get", "/?review=google", 200),
            ("post", "/", 503), ("get", "/account/submit/", 503),
            ("get", "/account/streaming/youtube/connect/", 503),
        ):
            with self.subTest(method=method, path=path):
                response = self.middleware(getattr(self.requests, method)(path, HTTP_HOST="tgsrr.com"))
                self.assertEqual(response.status_code, expected)
                self.assertEqual("Retry-After" in response, expected == 503)
                self.assertContains(response, "We're preparing the starting line.", status_code=expected)

    def test_local_request_reaches_application(self):
        response = self.middleware(
            self.requests.get("/", HTTP_HOST="127.0.0.1:8000")
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"application")

    def test_health_checks_remain_available_on_public_host(self):
        for path in ("/health/live/", "/health/ready/"):
            with self.subTest(path=path):
                response = self.middleware(
                    self.requests.get(path, HTTP_HOST="tgsrr.com")
                )
                self.assertEqual(response.status_code, 200)


@override_settings(SITE_MAINTENANCE_MODE=True, ALLOWED_HOSTS=["dev.tgsrr.com"])
class PublicHostMaintenanceAdminTests(DjangoTestCase):
    def test_about_is_readable_without_script_and_does_not_open_other_routes(self):
        response = self.client.get("/", HTTP_HOST="dev.tgsrr.com")
        self.assertContains(response, 'data-about-modal', status_code=200)
        response = self.client.get("/about/", HTTP_HOST="dev.tgsrr.com")
        self.assertContains(response, "open data-about-auto-open")
        self.assertContains(response, "Twitch and YouTube access is read-only")
        self.assertContains(response, "We're preparing the starting line.")
        self.assertNotContains(response, 'id="primary-menu"')
        self.assertEqual(self.client.head("/about/", HTTP_HOST="dev.tgsrr.com").status_code, 200)
        self.assertEqual(self.client.post("/about/", HTTP_HOST="dev.tgsrr.com").status_code, 503)
        self.assertEqual(self.client.get("/about/other/", HTTP_HOST="dev.tgsrr.com").status_code, 503)

    @override_settings(SITE_MAINTENANCE_MODE=False)
    def test_about_survives_construction_switch(self):
        from pages.models import Page
        Page.objects.update_or_create(slug="home", defaults={"title": "Home", "is_published": True})
        response = self.client.get("/about/", HTTP_HOST="dev.tgsrr.com")
        self.assertTemplateUsed(response, "registry/home.html")
        self.assertContains(response, "open data-about-auto-open")
        self.assertContains(response, "suggest Workshop mods for review")
        self.assertNotContains(response, "We're preparing the starting line.")

    def test_privacy_is_public_during_construction_but_other_routes_are_closed(self):
        response = self.client.get("/", HTTP_HOST="dev.tgsrr.com")
        self.assertContains(response, 'href="/privacy/"', status_code=200)
        response = self.client.get("/privacy/", HTTP_HOST="dev.tgsrr.com")
        self.assertContains(response, "Participant privacy notice")
        self.assertContains(response, "Who is responsible for your information")
        self.assertContains(response, "We're preparing the starting line.")
        self.assertContains(response, "open data-privacy-auto-open")
        self.assertNotContains(response, 'id="primary-menu"')
        self.assertEqual(self.client.head("/privacy/", HTTP_HOST="dev.tgsrr.com").status_code, 200)
        for path in ("/privacy/other/", "/account/submit/", "/register/", "/development/"):
            self.assertEqual(self.client.get(path, HTTP_HOST="dev.tgsrr.com").status_code, 503)
        self.assertEqual(self.client.post("/privacy/", HTTP_HOST="dev.tgsrr.com").status_code, 503)

    @override_settings(SITE_MAINTENANCE_MODE=False)
    def test_privacy_uses_published_homepage_when_construction_is_off(self):
        from pages.models import Page
        Page.objects.update_or_create(slug="home", defaults={"title": "Home", "is_published": True})
        response = self.client.get("/privacy/", HTTP_HOST="dev.tgsrr.com")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "registry/home.html")
        self.assertContains(response, "open data-privacy-auto-open")
        self.assertContains(response, "Who is responsible for your information")
        self.assertNotContains(response, "We're preparing the starting line.")

    def test_admin_login_is_reachable_but_anonymous_admin_is_protected(self):
        response = self.client.get("/admin/", HTTP_HOST="dev.tgsrr.com")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response.url)
        response = self.client.get("/admin/login/", HTTP_HOST="dev.tgsrr.com")
        self.assertContains(response, 'name="password"')

    def test_admin_can_login_while_public_and_similar_paths_stay_closed(self):
        from registry.models import Participant
        owner = Participant.objects.create_superuser(
            email="construction@example.test", nickname="ConstructionAdmin", password="test-only-password",
        )
        response = self.client.post("/admin/login/?next=/admin/", {
            "username": owner.email, "password": "test-only-password", "next": "/admin/",
        }, HTTP_HOST="dev.tgsrr.com")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get("/admin/", HTTP_HOST="dev.tgsrr.com").status_code, 200)
        for path in ("/", "/account/", "/administrator/", "/admin-other/"):
            with self.subTest(path=path):
                response = self.client.get(path, HTTP_HOST="dev.tgsrr.com")
                self.assertContains(response, "We're preparing the starting line.", status_code=200 if path == "/" else 503)


class StagingIsolationTests(SimpleTestCase):
    def test_staging_responses_are_not_indexable(self):
        middleware = StagingNoIndexMiddleware(lambda request: HttpResponse("ok"))

        response = middleware(RequestFactory().get("/"))

        self.assertEqual(response["X-Robots-Tag"], "noindex, nofollow, noarchive")

    def test_staging_robots_disallows_everything(self):
        response = robots_txt(RequestFactory().get("/robots.txt"))

        self.assertEqual(response.content, b"User-agent: *\nDisallow: /\n")

def valid_environment():
    return {
        "DJANGO_SECRET_KEY": "a-strong-production-secret-key-with-more-than-fifty-characters",
        "DJANGO_ALLOWED_HOSTS": "tgsrr.com,www.tgsrr.com",
        "DJANGO_CSRF_TRUSTED_ORIGINS": "https://tgsrr.com,https://www.tgsrr.com",
        "SITE_PUBLIC_URL": "https://tgsrr.com",
        "POSTGRES_DB": "rat_race",
        "POSTGRES_USER": "rat_race",
        "POSTGRES_PASSWORD": "database-secret",
        "POSTGRES_HOST": "database",
        "POSTGRES_PORT": "5432",
        "REDIS_URL": "redis://cache:6379/0",
        "MICROSOFT_GRAPH_TENANT_ID": "tenant-id",
        "MICROSOFT_GRAPH_CLIENT_ID": "client-id",
        "MICROSOFT_GRAPH_CLIENT_SECRET": "mail-secret",
        "MICROSOFT_GRAPH_SENDER": "support@tgsrr.com",
        "MICROSOFT_GRAPH_REPLY_TO": "support@tgsrr.com",
        "DEFAULT_FROM_EMAIL": "Rat Race <no-reply@tgsrr.com>",
        "TURNSTILE_SITE_KEY": "live-site-key",
        "TURNSTILE_SECRET_KEY": "live-secret-key",
        "OPENAI_API_KEY": "openai-key",
        "STREAMING_TOKEN_ENCRYPTION_KEY": Fernet.generate_key().decode("ascii"),
        "TWITCH_CLIENT_ID": "twitch-id",
        "TWITCH_CLIENT_SECRET": "twitch-secret",
        "TWITCH_REDIRECT_URI": "https://tgsrr.com/account/streaming/twitch/callback/",
        "DISCORD_CLIENT_ID": "discord-id",
        "DISCORD_CLIENT_SECRET": "discord-secret",
        "DISCORD_REDIRECT_URI": "https://tgsrr.com/account/connections/discord/callback/",
        "YOUTUBE_CLIENT_ID": "youtube-id",
        "YOUTUBE_CLIENT_SECRET": "youtube-secret",
        "YOUTUBE_REDIRECT_URI": "https://tgsrr.com/account/streaming/youtube/callback/",
        "STEAMCMD_EXECUTABLE": "/opt/steamcmd/steamcmd.sh",
        "STEAMCMD_USERNAME": "steam-user",
        "STEAM_WEB_API_KEY": "steam-api-key",
        "PZ_REFERENCE_ROOT": "/srv/tgsrr/reference",
        "JAVA_EXECUTABLE": "/srv/tgsrr/reference/jre64/bin/java",
        "VINEFLOWER_JAR": "/opt/vineflower/vineflower.jar",
        "STATIC_ROOT": "/srv/tgsrr/static",
        "MEDIA_ROOT": "/srv/tgsrr/media",
        "AVATAR_QUARANTINE_ROOT": "/srv/tgsrr/private/avatars",
        "RELEASE_ID": "abcdef12",
    }


class ProductionEnvironmentTests(TestCase):
    def test_complete_environment_is_normalised(self):
        result = validate_production_environment(valid_environment())

        self.assertEqual(result["postgres_port"], 5432)
        self.assertEqual(result["postgres_conn_max_age"], 0)
        self.assertEqual(result["secure_hsts_seconds"], 3600)
        self.assertTrue(result["trust_cloudflare_connecting_ip"])
        self.assertEqual(result["runtime_state_backend"], "cache")
        self.assertEqual(result["allowed_hosts"], ["tgsrr.com", "www.tgsrr.com"])

    def test_persistent_database_connections_are_rejected_for_asgi(self):
        environment = valid_environment()
        environment["POSTGRES_CONN_MAX_AGE"] = "60"

        with self.assertRaisesRegex(RuntimeError, "must be 0.*ASGI"):
            validate_production_environment(environment)

    def test_missing_variables_are_reported_by_name_without_values(self):
        environment = valid_environment()
        del environment["POSTGRES_PASSWORD"]
        del environment["VINEFLOWER_JAR"]

        with self.assertRaisesRegex(
            RuntimeError, "POSTGRES_PASSWORD, VINEFLOWER_JAR"
        ):
            validate_production_environment(environment)

    def test_turnstile_test_credentials_are_rejected(self):
        environment = valid_environment()
        environment["TURNSTILE_SITE_KEY"] = TURNSTILE_TEST_SITE_KEY

        with self.assertRaisesRegex(RuntimeError, "localhost test key"):
            validate_production_environment(environment)

    def test_turnstile_test_credentials_are_allowed_for_staging(self):
        environment = valid_environment()
        environment["STAGING_ENVIRONMENT"] = "true"
        environment["TURNSTILE_SITE_KEY"] = TURNSTILE_TEST_SITE_KEY
        environment["TURNSTILE_SECRET_KEY"] = (
            "1x0000000000000000000000000000000AA"
        )

        validate_production_environment(environment)

    def test_invalid_encryption_key_is_rejected(self):
        environment = valid_environment()
        environment["STREAMING_TOKEN_ENCRYPTION_KEY"] = "not-a-fernet-key"

        with self.assertRaisesRegex(RuntimeError, "valid Fernet key"):
            validate_production_environment(environment)

    def test_production_urls_must_use_https(self):
        environment = valid_environment()
        environment["DISCORD_REDIRECT_URI"] = "http://tgsrr.com/callback/"

        with self.assertRaisesRegex(RuntimeError, "DISCORD_REDIRECT_URI"):
            validate_production_environment(environment)

    def test_public_host_must_be_allowed(self):
        environment = valid_environment()
        environment["DJANGO_ALLOWED_HOSTS"] = "internal.example.com"

        with self.assertRaisesRegex(RuntimeError, "SITE_PUBLIC_URL host"):
            validate_production_environment(environment)

    def test_development_secret_key_is_rejected(self):
        environment = valid_environment()
        environment["DJANGO_SECRET_KEY"] = "django-insecure-not-for-production"

        with self.assertRaisesRegex(RuntimeError, "production-only"):
            validate_production_environment(environment)

    def test_database_runtime_state_does_not_require_redis(self):
        environment = valid_environment()
        environment["RUNTIME_STATE_BACKEND"] = "database"
        del environment["REDIS_URL"]

        result = validate_production_environment(environment)

        self.assertEqual(result["runtime_state_backend"], "database")

    def test_runtime_state_backend_is_validated(self):
        environment = valid_environment()
        environment["RUNTIME_STATE_BACKEND"] = "filesystem"

        with self.assertRaisesRegex(RuntimeError, "cache or database"):
            validate_production_environment(environment)


class ProductionSettingsImportTests(TestCase):
    def test_complete_environment_loads_production_settings(self):
        website_root = Path(__file__).resolve().parents[1]
        environment = os.environ.copy()
        environment.update(valid_environment())
        environment["DJANGO_SETTINGS_MODULE"] = "config.settings_production"
        environment["PYTHONPATH"] = str(website_root)

        result = subprocess.run(
            [
                sys.executable,
                "-c",
                "import django; django.setup(); "
                "from django.conf import settings; "
                "print(settings.DEBUG, settings.RELEASE_ID, "
                "settings.MEDIA_URL, "
                "'whitenoise.middleware.WhiteNoiseMiddleware' in settings.MIDDLEWARE)",
            ],
            cwd=website_root,
            env=environment,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "False abcdef12 /media/ True")

    def test_windows_production_settings_use_database_runtime_state(self):
        website_root = Path(__file__).resolve().parents[1]
        environment = os.environ.copy()
        environment.update(valid_environment())
        environment.pop("REDIS_URL")
        environment["DJANGO_SETTINGS_MODULE"] = "config.settings_windows_production"
        environment["PYTHONPATH"] = str(website_root)

        result = subprocess.run(
            [
                sys.executable,
                "-c",
                "import django; django.setup(); "
                "from django.conf import settings; "
                "print(settings.RUNTIME_STATE_BACKEND, "
                "settings.CACHES['default']['BACKEND'])",
            ],
            cwd=website_root,
            env=environment,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            "database django.core.cache.backends.locmem.LocMemCache",
        )
