import tempfile
from pathlib import Path
from unittest.mock import patch

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from operations.worker_health import HEARTBEAT_CACHE_KEY
from registry.models import Participant


class HealthEndpointTests(TestCase):
    @override_settings(RELEASE_ID="715d2fd")
    @patch.dict("os.environ", RATRACE_COMPATIBLE_WORKER_RELEASE="85c6550")
    def test_dashboard_distinguishes_current_compatible_unexpected_and_missing_worker(self):
        owner = Participant.objects.create_superuser("health@example.invalid", "Health User", "unused")
        self.client.force_login(owner)
        cases = (
            ("715d2fd", "Heartbeat matches this release", True),
            ("85c6550", "Heartbeat from the configured compatible worker", True),
            ("884b5b8", "Heartbeat from an unexpected worker release", False),
            (None, "No current worker heartbeat", False),
        )
        for release, detail, ready in cases:
            with self.subTest(release=release), patch(
                "config.health.get_worker_heartbeat_state",
                return_value={"release_id": release} if release else None,
            ):
                response = self.client.get(reverse("admin:index"))
                self.assertContains(response, detail)
                self.assertContains(response, "Heartbeat current" if ready else "Needs attention")

    def test_liveness_identifies_release_without_dependency_checks(self):
        with override_settings(
            RELEASE_ID="release-123", REGISTRATION_ENABLED=True,
            WORKSHOP_SUBMISSIONS_ENABLED=True, RR1_SUBMISSIONS_ENABLED=False,
            RR2_ENABLED=False, RULES_ENABLED=False, YOUTUBE_CONNECT_ENABLED=False,
        ):
            response = self.client.get(reverse("health-live"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "status": "alive", "release": "release-123",
            "features": {"registration": True, "workshop_submissions": True,
                         "rr1_submissions": False, "rr2": False,
                         "rules": False, "youtube_connect": False},
        })

    def test_readiness_checks_database_cache_storage_and_worker(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            with override_settings(
                RELEASE_ID="release-123",
                MEDIA_ROOT=root / "media",
                AVATAR_QUARANTINE_ROOT=root / "private",
                PZ_REFERENCE_ROOT=root / "reference",
            ):
                cache.set(
                    HEARTBEAT_CACHE_KEY,
                    {"release_id": "release-123"},
                    timeout=60,
                )
                response = self.client.get(reverse("health-ready"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ready")
        self.assertTrue(all(response.json()["checks"].values()))

    def test_readiness_rejects_missing_or_old_worker(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            with override_settings(
                RELEASE_ID="current-release",
                MEDIA_ROOT=root / "media",
                AVATAR_QUARANTINE_ROOT=root / "private",
                PZ_REFERENCE_ROOT=root / "reference",
            ):
                cache.set(
                    HEARTBEAT_CACHE_KEY,
                    {"release_id": "previous-release"},
                    timeout=60,
                )
                response = self.client.get(reverse("health-ready"))

        self.assertEqual(response.status_code, 503)
        self.assertFalse(response.json()["checks"]["reference_worker"])

    def test_only_the_configured_fresh_compatible_worker_can_keep_web_ready(self):
        with tempfile.TemporaryDirectory() as root, override_settings(
            RELEASE_ID="715d2fd",
            MEDIA_ROOT=Path(root) / "media",
            AVATAR_QUARANTINE_ROOT=Path(root) / "private",
            PZ_REFERENCE_ROOT=Path(root) / "reference",
        ), patch.dict("os.environ", RATRACE_COMPATIBLE_WORKER_RELEASE="85c6550"):
            for release, status in (("85c6550", 200), ("715d2fd", 200), ("884b5b8", 503)):
                with self.subTest(release=release):
                    cache.set(HEARTBEAT_CACHE_KEY, {"release_id": release}, timeout=60)
                    self.assertEqual(self.client.get(reverse("health-ready")).status_code, status)
            cache.delete(HEARTBEAT_CACHE_KEY)
            self.assertEqual(self.client.get(reverse("health-ready")).status_code, 503)
