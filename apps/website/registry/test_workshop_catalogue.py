from datetime import timedelta
from importlib import import_module
from types import SimpleNamespace
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import ChallengeRun, Participant, RunSubmission, WorkshopMod
from .steam_workshop import SteamWorkshopError, declared_mod_ids, plain_workshop_description
from .workshop_catalogue import approved_workshop_usage, refresh_workshop_metadata, refresh_workshop_usage, run_mod_review_reasons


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

    def test_only_explicit_footer_declarations_are_accepted(self):
        description = "<p>Mod ID: ExampleOnly</p>Prose mentions Mod ID: arbitrary.<br><b>Workshop ID:</b> 3586216562<br>[b]Mod ID:[/b] REORDER_CONTAINERS\nMod IDs: EURY_CONTAINERS, REORDER_CONTAINERS"
        self.assertEqual(declared_mod_ids(description, "3586216562"), ["REORDER_CONTAINERS", "EURY_CONTAINERS"])
        self.assertEqual(
            declared_mod_ids("Workshop ID: 2335368829\nMod ID: Example Variant - Current\nMod ID: ExampleBackpacks+\nMap Folder: ExampleSpawn", "2335368829"),
            ["Example Variant - Current", "ExampleBackpacks+"],
        )
        for bad, reason in (
            ("Example: Mod ID: abc", "No Mod ID"),
            ("Mod ID: abc\nThanks for reading", "No Mod ID"),
            ("Workshop ID: 123456\nMod ID: abc", "conflicts"),
            ("Mod ID: invalid / identifier", "invalid"),
        ):
            with self.subTest(bad=bad), self.assertRaisesMessage(SteamWorkshopError, reason):
                declared_mod_ids(bad, "3586216562")

    def test_workshop_description_removes_steam_headings_from_new_and_cached_text(self):
        description = "[h1]Features[/h1][h2]Options[/h2] &lt;b&gt;Details&lt;/b&gt;\nMod ID: Example"
        self.assertEqual(plain_workshop_description(description), "Features Options Details")
        self.mod.steam_description = description
        self.mod.mod_id = "Example"
        self.mod.save(update_fields=["steam_description", "mod_id"])
        response = self.client.get(reverse("registry:mods"))
        self.assertContains(response, "Features Options Details")
        self.assertNotContains(response, "[h1]")

    @patch("registry.views.fetch_project_zomboid_workshop_item")
    @patch("registry.views.exceeded", return_value=False)
    def test_submit_siblings_and_reject_missing_invalid_and_duplicate_selections(self, rate_limit, fetch):
        user = Participant.objects.create_user(email="variant@example.test", nickname="Variant user", status="verified")
        self.client.force_login(user)
        url = reverse("registry:mods")
        data = {"workshop_id": "3586216562", "reason": "Separate sibling reviews"}
        metadata = {"workshop_id": "3586216562", "title": "Bundle", "steam_url": "https://steamcommunity.com/sharedfiles/filedetails/?id=3586216562"}
        fetch.side_effect = lambda _: {**metadata, "mod_ids": []}
        self.assertContains(self.client.post(url, data), "No Mod ID was found")
        fetch.side_effect = lambda _: {**metadata, "mod_ids": ["One", "Two", "Three"]}
        self.assertContains(self.client.post(url, data), "Select at least one")
        self.assertContains(self.client.post(url, {**data, "mod_ids": ["one"]}), "no longer match")
        self.assertRedirects(self.client.post(url, {**data, "mod_ids": ["One", "Two"]}), url)
        rows = WorkshopMod.objects.filter(workshop_id="3586216562")
        rows.filter(mod_id="One").update(ruling="allowed")
        self.assertContains(self.client.post(url, {**data, "mod_ids": ["One"]}), "already has a review")
        self.assertRedirects(self.client.post(url, {**data, "mod_ids": ["Three"]}), url)
        self.assertCountEqual(rows.values_list("mod_id", "ruling"), [("One", "allowed"), ("Two", "pending"), ("Three", "pending")])

    def test_group_same_rulings_and_keep_history_from_authorizing_a_variant(self):
        self.mod.declared_mod_ids = ["One", "Two", "Three", "Four", "NeverSubmitted"]
        self.mod.save(update_fields=["declared_mod_ids"])
        for mod_id, ruling in (("One", "allowed"), ("Two", "allowed"), ("Three", "disallowed"), ("Four", "pending")):
            WorkshopMod.objects.create(workshop_id=self.mod.workshop_id, mod_id=mod_id, title=self.mod.title, ruling=ruling)
        url = reverse("registry:mods")
        page = self.client.get(url, {"view": "list", "q": "Steam mod"})
        for text in ("One · Two", "Three"):
            self.assertContains(page, text)
        for text in ("Four", "NeverSubmitted", "Needs review"):
            self.assertNotContains(page, text)
        self.assertContains(page, ">Steam mod</a>", count=2)
        page = self.client.get(url, {"ruling": "allowed", "q": "Steam mod"})
        self.assertContains(page, "One · Two")
        self.assertNotContains(page, ">Three<")

    def test_all_pending_item_does_not_supply_a_public_category_or_featured_row(self):
        self.mod.steam_categories = ["PrivateCandidateTag"]
        self.mod.is_recommended = True
        self.mod.save(update_fields=["steam_categories", "is_recommended"])
        WorkshopMod.objects.create(workshop_id=self.mod.workshop_id, mod_id="PendingSibling", title=self.mod.title, ruling="pending")
        for view in ("cards", "list"):
            page = self.client.get(reverse("registry:mods"), {"view": view})
            for value in (">Steam mod</a>", "PendingSibling", "PrivateCandidateTag", "Needs review"):
                self.assertNotContains(page, value)

    def test_run_review_checks_exact_pairs_and_current_rulings(self):
        required = {"workshopId": "3554864233", "modId": "TGSRR"}
        variant = {"workshopId": self.mod.workshop_id, "modId": "One"}
        self.assertIn("no approved ruling", run_mod_review_reasons({"activeMods": [required, variant]})[0])
        row = WorkshopMod.objects.create(workshop_id=self.mod.workshop_id, mod_id="One", title=self.mod.title, ruling="allowed")
        self.assertEqual(run_mod_review_reasons({"activeMods": [required, variant]}), [])
        row.ruling = "disallowed"
        row.save(update_fields=["ruling"])
        reasons = " ".join(run_mod_review_reasons({"activeMods": [
            variant, {"workshopId": "987654", "modId": "One"}, {"workshopId": "", "modId": "Local"},
        ]}))
        for expected in ("Disallowed mod", "does not match", "missing or invalid Steam Workshop ID", "Required Rat Race mod is missing"):
            self.assertIn(expected, reasons)

    def test_migration_maps_only_the_official_required_mod_and_keeps_history(self):
        from django.apps import apps
        from django.db import connection

        self.mod.public_rationale = "Historical reason"
        self.mod.save(update_fields=["public_rationale"])
        required = WorkshopMod.objects.get(workshop_id="3554864233")
        WorkshopMod.objects.filter(pk=required.pk).update(mod_id="", declared_mod_ids=[])
        migration = import_module("registry.migrations.0004_workshop_mod_variants")
        migration.map_official_mod(apps, SimpleNamespace(connection=connection))
        self.mod.refresh_from_db()
        required.refresh_from_db()
        self.assertEqual((required.mod_id, required.declared_mod_ids), ("TGSRR", ["TGSRR"]))
        self.assertEqual((self.mod.mod_id, self.mod.ruling, self.mod.public_rationale), ("", "allowed", "Historical reason"))
