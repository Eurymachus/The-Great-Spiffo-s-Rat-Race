from datetime import timedelta
from unittest.mock import patch

from django.test import TestCase
from django.utils import timezone

from .models import ChallengeRun, Participant, RunSubmission, WorkshopMod
from .steam_workshop import SteamWorkshopError
from .workshop_catalogue import approved_workshop_usage, refresh_workshop_metadata, refresh_workshop_usage


class WorkshopCatalogueTests(TestCase):
    def setUp(self):
        WorkshopMod.objects.update(steam_metadata_attempted_at=timezone.now())
        self.mod = WorkshopMod.objects.create(workshop_id="123456", title="Steam mod", ruling="allowed")

    @patch("registry.workshop_catalogue.fetch_workshop_details")
    def test_caches_steam_metadata_and_preserves_last_good_on_failure(self, fetch):
        fetch.return_value = [{
            "publishedfileid": self.mod.workshop_id, "result": 1, "consumer_app_id": 108600,
            "subscriptions": 0, "description": "[b]Summary[/b]\nWorkshop ID: 123456",
            "tags": [{"tag": "Build 42"}, {"tag": "Hardmode"}, {"tag": "hardmode"}],
        }]
        self.assertEqual(refresh_workshop_metadata(), 1)
        self.mod.refresh_from_db()
        self.assertEqual(self.mod.steam_categories, ["Hardmode"])
        self.assertEqual(self.mod.steam_subscribers, 0)
        self.assertEqual(self.mod.steam_description, "Summary")
        last_good = self.mod.steam_metadata_refreshed_at
        self.assertEqual(refresh_workshop_metadata(), 0)
        fetch.assert_called_once_with(["123456"])
        WorkshopMod.objects.update(steam_metadata_attempted_at=timezone.now() - timedelta(days=2))
        fetch.side_effect = SteamWorkshopError
        self.assertEqual(refresh_workshop_metadata(), 0)
        self.mod.refresh_from_db()
        self.assertEqual(self.mod.steam_metadata_refreshed_at, last_good)
        self.assertEqual(self.mod.steam_categories, ["Hardmode"])
        self.assertEqual(self.mod.steam_subscribers, 0)

    def run_snapshot(self, user, number, *, lifecycle="active", status="approved", projection=None):
        run = ChallengeRun.objects.create(
            participant=user, run_id=f"workshop-usage-{number}", status="official",
            lifecycle_status=lifecycle, export_format=4, generated_at=timezone.now(),
            event_hash="0" * 64,
        )
        run.approved_submission = RunSubmission.objects.create(
            run=run, submitter=user, status=status, raw_export="isolated fixture",
            checksum=str(number).zfill(64), export_format=4, generated_at=timezone.now(),
            event_hash="0" * 64,
            projection={"activeMods": [{"workshopId": "123456"}, {"workshopId": "123456"}, {"workshopId": ""}]}
            if projection is None else projection,
        )
        run.save(update_fields=["approved_submission"])

    def test_usage_deduplicates_active_approved_racers_and_rejects_incomplete_evidence(self):
        owner = Participant.objects.create_user(email="usage-owner@example.test", nickname="Usage owner", status="verified", is_active=True)
        other = Participant.objects.create_user(email="usage-other@example.test", nickname="Usage other", status="verified", is_active=True)
        self.assertIsNone(approved_workshop_usage())
        self.run_snapshot(owner, 1)
        self.run_snapshot(owner, 2)
        self.run_snapshot(other, 3, lifecycle="completed")
        self.run_snapshot(other, 4, status="received")
        refresh_workshop_usage()
        self.mod.refresh_from_db()
        self.assertEqual(self.mod.participant_usage, 1)
        self.run_snapshot(other, 5)
        self.assertEqual(approved_workshop_usage()["123456"], 2)
        self.run_snapshot(other, 6, projection={})
        refresh_workshop_usage()
        self.mod.refresh_from_db()
        self.assertIsNone(self.mod.participant_usage)
