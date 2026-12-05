from datetime import timedelta
from unittest.mock import patch

from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Participant


NAVIGATION = {"HTTP_SEC_FETCH_MODE": "navigate", "HTTP_SEC_FETCH_DEST": "document"}


@override_settings(SITE_MAINTENANCE_MODE=False)
class ParticipantActivityTests(TestCase):
    def setUp(self):
        self.racer = Participant.objects.create_user("activity@example.invalid", "Activity Racer", "password")
        self.client.force_login(self.racer)
        self.now = timezone.now().replace(microsecond=0)

    def last_activity(self):
        self.racer.refresh_from_db()
        return self.racer.last_page_activity_at

    def test_only_signed_in_document_navigation_updates_at_most_once_a_minute(self):
        with patch("registry.activity.timezone.now", return_value=self.now):
            self.assertEqual(self.client.get("/", **NAVIGATION).status_code, 200)
        self.assertEqual(self.last_activity(), self.now)
        with patch("registry.activity.timezone.now", return_value=self.now + timedelta(seconds=59)):
            self.client.get("/", **NAVIGATION)
        self.assertEqual(self.last_activity(), self.now)
        with patch("registry.activity.timezone.now", return_value=self.now + timedelta(minutes=1)):
            self.client.get("/", **NAVIGATION)
        self.assertEqual(self.last_activity(), self.now + timedelta(minutes=1))

    def test_anonymous_prefetch_health_and_background_requests_do_not_track(self):
        Client().get("/", **NAVIGATION)
        self.client.get("/")
        self.client.get("/", HTTP_SEC_FETCH_MODE="cors", HTTP_SEC_FETCH_DEST="empty")
        self.client.get("/", **NAVIGATION, HTTP_SEC_PURPOSE="prefetch")
        self.client.get("/health/ready/", **NAVIGATION)
        self.client.get("/account/dashboard/fragment/", HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertIsNone(self.last_activity())

    def test_admin_column_labels_unknown_recent_and_inactive(self):
        admin = Participant.objects.create_superuser("activity-admin@example.invalid", "Activity Admin", "password")
        self.client.force_login(admin)
        target = reverse("admin:registry_participant_changelist")
        with patch("registry.admin.timezone.now", return_value=self.now):
            unknown = self.client.get(target)
            self.assertContains(unknown, 'aria-label="Inactive. No activity recorded"')
            Participant.objects.filter(pk=self.racer.pk).update(last_page_activity_at=self.now - timedelta(minutes=5))
            recent = self.client.get(target)
            self.assertContains(recent, 'participant-activity is-active" tabindex="0"')
            self.assertContains(recent, "Last seen")
            Participant.objects.filter(pk=self.racer.pk).update(last_page_activity_at=self.now - timedelta(minutes=5, seconds=1))
            stale = self.client.get(target)
            self.assertNotContains(stale, 'participant-activity is-active" tabindex="0"')
            self.assertContains(stale, "prefers-reduced-motion: no-preference")
