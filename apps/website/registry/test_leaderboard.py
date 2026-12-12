import re
from datetime import datetime, timezone

from django.test import TestCase, override_settings
from django.urls import reverse
from pages.models import NavigationItem, Page
from rankings.models import RankingTable
from zomboid_catalogue.models import CatalogueEntry, TraitDetails

from .leaderboard import build_current_leaderboard, build_ranking_table, weighted_completion
from .models import (
    ChallengeRun,
    ChallengeMode,
    LegacyRun,
    LegacyRunSubmission,
    Participant,
    RunSkill,
    RunSubmission,
    StreamingAccount,
)


class LeaderboardTests(TestCase):
    @override_settings(RR2_ENABLED=True, RR1_SUBMISSIONS_ENABLED=True)
    def test_mode_rankings_isolate_modes_and_show_both_tabs(self):
        NavigationItem.objects.get_or_create(label="Rankings", parent=None)
        from pages.navigation_upgrade import upgrade_navigation
        upgrade_navigation(NavigationItem.objects, Page.objects)
        for key, suffix in (("TGSRR", "41"), ("TGSRR_CDDA", "42"), ("TGSRR_Sprinters", "43")):
            run = self.create_run(suffix, {"skills": .1, "outposts": .1, "kills": .1})
            run.challenge_mode = ChallengeMode.objects.get(key=key)
            run.save(update_fields=["challenge_mode"])
            if suffix == "42":
                submission = run.approved_submission
                submission.projection.pop("character")
                submission.save(update_fields=["projection"])
            if suffix == "41":
                standard = run
        for edition, mode, title, survivor in (
            ("rr2", "standard", "Rat Race 2.0 Standard", "41"),
            ("rr2", "cdda", "Rat Race 2.0 CDDA", "42"),
            ("rr2", "sprinters", "Rat Race 2.0 Sprinters", "43"),
            ("rr1", "standard", "Rat Race 1.0 Standard", None),
        ):
            with self.subTest(edition=edition, mode=mode):
                response = self.client.get(f"/rankings/{edition}/{mode}/")
                self.assertContains(response, title)
                self.assertContains(response, f"<h2>{title.split()[-1]}</h2>")
                self.assertNotContains(response, 'class="managed-ranking-build"')
                for tab in ("leaderboard", "hall-of-fame"):
                    self.assertContains(response, f'data-tab-slug="{tab}"')
                for suffix in ("41", "42", "43"):
                    if suffix == survivor:
                        self.assertContains(response, f"Survivor {suffix}")
                    else:
                        self.assertNotContains(response, f"Survivor {suffix}")
                if survivor == "42":
                    self.assertNotContains(response, "data-build-open")
                    self.assertContains(response, '<span class="ranking-survivor-label">')
        path = "/rankings/rr2/standard/"
        guest = self.client.get(path)
        self.assertContains(guest, 'aria-label="Show Survivor 41 build" aria-haspopup="dialog"')
        self.assertContains(guest, 'data-access-title="Sign in to view survivor builds"')
        self.client.force_login(self.racer)
        signed_in = self.client.get(path).content.decode()
        cell = re.search(r'<td class="managed-ranking-column-survivor" data-sort-value="Survivor 41">(.*?)</td>', signed_in, re.S)
        self.assertIsNotNone(cell)
        dialog_id = re.search(r'data-build-open="([^"]+)"', cell[1])[1]
        self.assertTrue(dialog_id.endswith(str(standard.pk)))
        self.assertIn(f'id="{dialog_id}" aria-labelledby="{dialog_id}-title"', signed_in)
        self.assertIn('<span class="ranking-survivor-label">', cell[1])
        self.assertIn("Profession_custom.png", cell[1])
        self.assertIn("Profession_custom.png", signed_in.split(f'id="{dialog_id}"', 1)[1].split("</dialog>", 1)[0])
        self.assertLess(cell[1].index("data-build-open"), cell[1].index(">Survivor 41</a>"))
        self.assertEqual(self.client.get("/rankings/rr1/cdda/").status_code, 404)
        for path in ("leaderboard", "hall-of-fame", "legacyleaderboard", "legacyhalloffame"):
            self.assertEqual(self.client.get(f"/{path}/").status_code, 301)
        sections = next(
            node["children"] for node in response.context["site_navigation_items"]
            if node["item"].label == "Rankings"
        )
        self.assertEqual(
            [(section["item"].label, [link["item"].label for link in section["children"]]) for section in sections],
            [("Rat Race 2.0", ["Standard", "CDDA", "Sprinters"]), ("Rat Race 1.0", ["Standard"])],
        )

    @override_settings(RR2_ENABLED=True, RR1_SUBMISSIONS_ENABLED=True)
    def test_rankings_show_only_visible_tabs(self):
        for edition, active, history in (
            ("rr1", "legacy-leaderboard", "legacy-hall-of-fame"),
            ("rr2", "current-leaderboard", "hall-of-fame"),
        ):
            url = f"/rankings/{edition}/standard/"
            RankingTable.objects.filter(board=active).update(is_visible=False)
            response = self.client.get(url)
            self.assertContains(response, 'id="ranking-tab-hall-of-fame"')
            self.assertNotContains(response, 'id="ranking-tab-leaderboard"')
            self.assertNotContains(response, 'data-ranking-explanation="leaderboard"')
            RankingTable.objects.filter(board=history).update(audience="signed_in")
            response = self.client.get(url)
            self.assertContains(response, "Rankings are currently unavailable.")
            self.assertNotContains(response, "data-leaderboard-page")
            self.assertNotContains(response, "How rankings work")
            RankingTable.objects.filter(board=history).update(is_visible=False)
            self.assertContains(self.client.get(url), "Rankings are currently unavailable.")
            RankingTable.objects.filter(board=active).update(is_visible=True)
            response = self.client.get(url)
            self.assertContains(response, 'id="ranking-tab-leaderboard"')
            self.assertNotContains(response, 'id="ranking-tab-hall-of-fame"')

    @override_settings(RR2_ENABLED=True, RR1_SUBMISSIONS_ENABLED=True)
    def test_retired_pages_redirect_and_rankings_work_without_pages(self):
        from .ranking_pages import RETIRED_RANKING_PATHS, ranking_context
        from django.test import RequestFactory
        self.assertFalse(Page.objects.filter(slug__in=RankingTable.Board.values).exists())
        self.assertEqual(RankingTable.objects.count(), 4)
        for path, (edition, mode, tab) in RETIRED_RANKING_PATHS.items():
            response = self.client.get(f"/{path}/")
            self.assertEqual(response.status_code, 301)
            fragment = "" if path == "leaderboard" else f"#{tab}"
            self.assertEqual(response.url, f"/rankings/{edition}/{mode}/{fragment}")
        for edition in ("rr1", "rr2"):
            response = self.client.get(f"/rankings/{edition}/standard/")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.context["journey_items"][1]["label"], "Rat Race 1.0" if edition == "rr1" else "Rat Race 2.0")
        factory = RequestFactory()
        self.assertEqual(ranking_context(factory.get("/?board=rr1/standard"))["ranking_query"], "?board=rr1/standard")
        self.assertEqual(ranking_context(factory.get("/?board=https://evil.example"))["ranking_query"], "?board=rr2/standard")

    @override_settings(RR2_ENABLED=True)
    def test_return_actions_follow_board_profile_and_dashboard(self):
        run = self.create_run("45", {"kills": .1, "outposts": .1, "skills": .1})
        self.client.force_login(self.racer)
        profile = reverse("registry:participant_profile", args=(self.racer.pk,))
        detail = reverse("registry:public_run_detail", args=(run.pk,))
        board = "/rankings/rr2/cdda/"
        response = self.client.get(profile + "?board=rr2/cdda")
        self.assertEqual(response.context["return_url"], board)
        response = self.client.get(detail + "?board=rr2/cdda")
        self.assertEqual(response.context["return_url"], board)
        response = self.client.get(detail + "?board=rr2/cdda&origin=profile")
        self.assertEqual(response.context["return_url"], profile + "?board=rr2/cdda")
        response = self.client.get(profile + "?origin=dashboard")
        self.assertEqual(response.context["return_url"], reverse("registry:account"))
        response = self.client.get(detail + "?board=rr2/cdda&origin=profile&profile_origin=dashboard")
        self.assertEqual(response.context["return_url"], profile + "?board=rr2/cdda&origin=dashboard")

    @override_settings(RR2_ENABLED=True, STAGING_ENVIRONMENT=False)
    def test_sample_preview_requires_development_and_superuser(self):
        owner = Participant.objects.create_superuser("local-preview@example.invalid", "Local preview", "test-password")
        self.client.force_login(owner)
        with self.settings(DEBUG=False):
            self.assertNotContains(self.client.get("/rankings/rr2/standard/?preview=sample"), "Sample Racer")
        with self.settings(DEBUG=True):
            self.assertContains(self.client.get("/rankings/rr2/standard/?preview=sample"), "Sample Racer")
            self.client.force_login(self.racer)
            self.assertNotContains(self.client.get("/rankings/rr2/standard/?preview=sample"), "Sample Racer")

    @override_settings(RR2_ENABLED=True, STAGING_ENVIRONMENT=True)
    def test_rankings_examples_are_staging_superuser_only_and_keep_rank_values(self):
        path = "/rankings/rr2/standard/"
        self.client.force_login(self.racer)
        self.assertNotContains(self.client.get(path, {"preview": "sample"}), "Sample Racer")
        owner = Participant.objects.create_superuser(
            "rankings-preview@example.invalid", "Rankings preview", "test-password",
        )
        self.client.force_login(owner)
        sample = self.client.get(path, {"preview": "sample"})
        self.assertContains(sample, 'title="Sample Racer', count=73)
        self.assertNotContains(sample, "data-build-open")
        self.assertNotContains(sample, 'class="managed-ranking-build"')
        self.assertContains(sample, 'data-sort-value="46"><strong>46</strong>')
        self.assertContains(sample, 'data-ranking-page-size="20" aria-pressed="true"', count=2)
        self.assertNotContains(sample, "data-ranking-sort")
        self.assertContains(sample, 'data-sort-key="progress"', count=2)
        metric_keys = ["outposts", "kills", "skills", "day", "verified"]
        tables = re.findall(r"<thead>(.*?)</thead>\s*<tbody>(.*?)</tbody>", sample.content.decode(), re.S)
        self.assertEqual(len(tables), 2)
        for header, rows in tables:
            self.assertEqual(re.findall(r'data-sort-key="([^"]+)"', header)[-5:], metric_keys)
            first_row = rows.split("</tr>", 1)[0]
            metrics = re.findall(r'class="managed-ranking-column-(outposts|kills|skills|day|verified)" data-sort-value="([^"]*)"', first_row)
            self.assertEqual(metrics, list(zip(metric_keys, ["0", "99000", "0", "100", "0"])))
        for label in ("Outposts", "Kills", "Skills", "Days", "Updated"):
            self.assertContains(sample, f'>{label}<span class="managed-ranking-sort-indicator"', count=2)
        self.assertContains(sample, 'data-ranking-progress-info', count=2)
        self.assertContains(sample, 'role="tooltip" hidden>Weighted progress combines zombie kills (40%), skills (25%), outposts (20%), and expeditions (15%).', count=2)
        self.assertNotContains(sample, '<small>(weighted)</small>')
        self.assertContains(sample, 'data-tabs-instant')
        self.assertContains(sample, 'aria-controls="ranking-panel-hall-of-fame"')
        self.assertNotContains(sample, 'id="hall-of-fame"')
        self.assertContains(sample, 'aria-label="Previous page"', count=2)
        self.assertContains(sample, 'aria-label="Next page"', count=2)
        self.assertContains(sample, 'popover="auto"')
        self.assertContains(sample, 'data-ranking-explanation="hall-of-fame"')
        self.assertNotContains(sample, "Search racers")
        self.assertContains(sample, "How rankings work", count=2)
        empty = self.client.get(path, {"preview": "empty"})
        self.assertContains(empty, "<thead>", count=2)
        self.assertContains(empty, 'colspan="9"', count=2)
        self.assertContains(empty, "No eligible records yet.", count=2)
        self.assertNotContains(empty, "Sample Racer")
        self.assertFalse(ChallengeRun.objects.exists())
        with self.settings(STAGING_ENVIRONMENT=False):
            self.assertNotContains(self.client.get(path, {"preview": "sample"}), "Sample Racer")

    def setUp(self):
        self.racer = Participant.objects.create_user(
            email="leader@example.com",
            nickname="Leader",
            password="test-password",
            status=Participant.Status.VERIFIED,
            is_active=True,
        )
        positive_trait = CatalogueEntry.objects.create(
            kind=CatalogueEntry.Kind.TRAIT,
            stable_id="base:fit",
            display_name="Fit",
        )
        TraitDetails.objects.create(
            entry=positive_trait,
            point_cost=6,
            description="Improved fitness.<br>Can run for longer.",
        )
        negative_trait = CatalogueEntry.objects.create(
            kind=CatalogueEntry.Kind.TRAIT,
            stable_id="base:unfit",
            display_name="Unfit",
        )
        TraitDetails.objects.create(entry=negative_trait, point_cost=-6)
        self.aiming_skill = CatalogueEntry.objects.create(
            kind=CatalogueEntry.Kind.SKILL,
            stable_id="Aiming",
            display_name="Aiming",
        )

    def create_run(self, suffix, completion, *, lifecycle="active", official=True):
        projection = {
            "character": {
                "current": {"displayName": f"Survivor {suffix}", "professionId": "unemployed"},
                "selectedStartingTraits": ["base:fit", "base:unfit"],
                "currentEffectiveTraits": ["base:fit"],
            },
            "challengeProgress": {
                "categories": {
                    key: {"available": True, "progress": value}
                    for key, value in completion.items()
                }
            },
            "outposts": [
                {"id": "one", "complete": True, "progress": 1},
                {"id": "two", "complete": False, "progress": 0},
            ],
            "skills": [{"id": "Aiming", "categoryId": "Firearm", "level": 10}],
        }
        recorded = datetime(2026, 7, 31, 12, int(suffix), tzinfo=timezone.utc)
        run = ChallengeRun.objects.create(
            participant=self.racer,
            run_id=f"leaderboard-{suffix}",
            status=ChallengeRun.Status.OFFICIAL if official else ChallengeRun.Status.PENDING,
            lifecycle_status=lifecycle,
            export_format=3,
            generated_at=recorded,
            current_kills=int(completion["kills"] * 1_000_000),
            event_sequence=int(suffix),
            event_hash=str(suffix) * 64,
            character_name=f"Survivor {suffix}",
            latest_projection={"challengeProgress": {"categories": {}}},
            latest_events=[{"world_age_hours": 48}],
        )
        submission = RunSubmission.objects.create(
            run=run,
            submitter=self.racer,
            status=RunSubmission.Status.APPROVED,
            checksum=f"{int(suffix) + 1:064x}",
            raw_export=f"export-{suffix}",
            export_format=3,
            generated_at=recorded,
            current_kills=int(completion["kills"] * 1_000_000),
            event_sequence=int(suffix),
            event_hash=str(suffix) * 64,
            projection=projection,
            reviewed_at=recorded,
        )
        run.approved_submission = submission
        run.save(update_fields=("approved_submission",))
        RunSkill.objects.create(
            run=run,
            raw_skill_id="Aiming",
            raw_category_id="Firearm",
            catalogue_entry=self.aiming_skill,
            level=int(completion["skills"] * 10),
            xp=0,
        )
        return run

    def test_partial_outposts_contribute_without_counting_as_completed(self):
        run = self.create_run("1", {"kills": 0, "skills": 0, "outposts": 0})
        submission = run.approved_submission
        submission.projection["outposts"] = [
            {"id": str(i), "complete": False, "progress": 0.5, "discovered": True}
            for i in range(3)
        ]
        submission.save(update_fields=("projection",))
        entry = build_current_leaderboard()[0]
        self.assertEqual(entry["outposts_completed"], 0)
        self.assertEqual(entry["completion"], round(20 * 1.5 / 13, 2))
        from .run_public import build_public_run_context
        from .models import RunOutpost
        progress = next(item for item in build_public_run_context(run)["progress"] if item["id"] == "outposts")
        self.assertEqual(progress["percent"], 11.5)
        RunOutpost.objects.create(run=run, raw_outpost_id="partial", discovered=True, progress=0.333333)
        progress = next(item for item in build_public_run_context(run)["progress"] if item["id"] == "outposts")
        self.assertEqual(progress["current"], 0)
        self.assertAlmostEqual(progress["ratio"], 0.333333 / 13)


    def test_weighted_completion_gives_kills_forty_percent_of_the_score(self):
        progress = [
            {"id": "kills", "ratio": 1},
            {"id": "outposts", "ratio": 0},
            {"id": "skills", "ratio": 0},
            {"id": "landmarks", "ratio": 1},
        ]
        self.assertEqual(weighted_completion(progress), 40.0)

    def test_sparse_export_uses_approved_progress_and_ignores_old_summary(self):
        run = self.create_run("1", {"kills": 0.2, "outposts": 0, "skills": 0.5})
        submission = run.approved_submission
        submission.projection.pop("challengeProgress")
        submission.save(update_fields=("projection",))
        self.assertEqual(build_current_leaderboard()[0]["completion"], round(8 + 12.5 + 20 / 13, 2))
        submission.projection["challengeProgress"] = {"categories": {
            key: {"available": True, "progress": 1}
            for key in ("kills", "outposts", "skills")
        }}
        submission.save(update_fields=("projection",))
        self.assertEqual(build_current_leaderboard()[0]["completion"], round(8 + 12.5 + 20 / 13, 2))

    def test_weighted_completion_preserves_precision_and_missing_categories(self):
        self.assertEqual(weighted_completion([]), 0.0)
        self.assertEqual(weighted_completion([{"id": "expeditions", "ratio": 1}]), 15.0)
        self.assertEqual(weighted_completion([{"id": key, "ratio": 1} for key in ("kills", "skills", "outposts", "expeditions")]), 100.0)
        self.assertEqual(weighted_completion([{"id": key, "ratio": 1} for key in ("kills", "skills", "outposts")]), 85.0)
        self.assertEqual(weighted_completion([
            {"id": "kills", "ratio": 0.056222},
            {"id": "skills", "ratio": 0.3},
            {"id": "outposts", "ratio": 0},
        ]), 9.75)

    def test_leaderboard_uses_active_personal_best_from_approved_snapshot(self):
        self.create_run("1", {"kills": 0.2, "outposts": 0.2, "skills": 0.2})
        best = self.create_run("2", {"kills": 0.8, "outposts": 0.8, "skills": 0.8})
        self.create_run("3", {"kills": 1, "outposts": 1, "skills": 1}, lifecycle="deceased")
        self.create_run("4", {"kills": 1, "outposts": 1, "skills": 1}, official=False)

        entries = build_current_leaderboard()

        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["run"], best)
        self.assertEqual(entries[0]["completion"], round(32 + 20 + 20 / 13, 2))
        self.assertEqual(entries[0]["outposts_completed"], 1)
        self.assertEqual(entries[0]["maxed_skills"], 0)

    def test_public_page_prompts_guests_and_shows_build_to_participants(self):
        run = self.create_run("5", {"kills": 0.5, "outposts": 0.5, "skills": 0.5})
        run.challenge_mode = ChallengeMode.objects.get(key="TGSRR")
        run.save(update_fields=["challenge_mode"])
        url = reverse("registry:mode_rankings", args=("rr2", "standard"))

        guest = self.client.get(url)
        self.assertEqual(guest.status_code, 200)
        self.assertContains(guest, "Sign in to view survivor details")
        self.assertNotContains(guest, "View survivor record")

        self.client.force_login(self.racer)
        signed_in = self.client.get(url)
        self.assertContains(signed_in, "data-build-open")
        self.assertContains(signed_in, "Selected starting traits")
        self.assertContains(signed_in, "Negative traits")
        self.assertContains(signed_in, "Positive traits")
        self.assertContains(signed_in, "+6")
        self.assertContains(signed_in, "-6")
        self.assertContains(signed_in, "Improved fitness.<br>Can run for longer.")
        self.assertContains(signed_in, "registry/images/Profession_custom.png")
        self.assertContains(signed_in, reverse("registry:public_run_detail", args=(run.pk,)))
        self.assertContains(
            signed_in,
            reverse("registry:participant_profile", args=(self.racer.pk,)),
        )

    def test_participant_profile_is_signed_in_and_shows_only_approved_runs(self):
        active = self.create_run(
            "1", {"kills": 0.4, "outposts": 0.4, "skills": 0.4}
        )
        past = self.create_run(
            "2",
            {"kills": 0.7, "outposts": 0.7, "skills": 0.7},
            lifecycle=ChallengeRun.Lifecycle.DECEASED,
        )
        hidden = self.create_run(
            "3",
            {"kills": 1, "outposts": 1, "skills": 1},
            official=False,
        )
        url = reverse("registry:participant_profile", args=(self.racer.pk,))

        guest = self.client.get(url)
        self.assertRedirects(guest, f"{reverse('registry:login')}?next={url}")

        viewer = Participant.objects.create_user(
            email="viewer@example.com",
            nickname="Viewer",
            password="test-password",
            status=Participant.Status.VERIFIED,
            is_active=True,
        )
        self.client.force_login(viewer)
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Rat Racer profile")
        self.assertContains(response, 'aria-label="Breadcrumb"')
        self.assertContains(response, reverse("registry:mode_rankings", args=("rr2", "standard")))
        self.assertContains(response, "Personal Best")
        self.assertContains(response, "Active Runs")
        self.assertContains(response, "Past Runs")
        self.assertContains(response, 'class="profile-run-progress"', count=2)
        self.assertContains(response, 'class="profile-run-card"', count=3)
        self.assertContains(response, active.character_name)
        self.assertContains(response, past.character_name)
        self.assertNotContains(response, hidden.character_name)
        self.assertContains(
            response, reverse("registry:public_run_detail", args=(active.pk,))
        )
        self.assertNotContains(response, "Back to dashboard")

        self.client.force_login(self.racer)
        own_profile = self.client.get(url)
        self.assertContains(own_profile, reverse("registry:account"))
        self.assertContains(own_profile, "Back to dashboard")

    def test_participant_profile_shows_the_linked_legacy_record(self):
        legacy_run = LegacyRun.objects.create(
            source_key="profile-legacy",
            legacy_participant_name="Historic Leader",
            claimed_participant=self.racer,
            lifecycle=LegacyRun.Lifecycle.ACTIVE,
        )
        legacy_submission = LegacyRunSubmission.objects.create(
            run=legacy_run,
            status=LegacyRunSubmission.Status.APPROVED,
            source=LegacyRunSubmission.Source.PARTICIPANT,
            character_name="Legacy Survivor",
            zombie_kills=40927,
            survival_days="759",
            outposts_cleared=3,
            maxed_skills=4,
            challenge_progress="12.5",
        )
        legacy_run.current_submission = legacy_submission
        legacy_run.best_submission = legacy_submission
        legacy_run.save(update_fields=("current_submission", "best_submission"))
        viewer = Participant.objects.create_user(
            email="legacy-viewer@example.com",
            nickname="LegacyViewer",
            password="test-password",
            status=Participant.Status.VERIFIED,
            is_active=True,
        )
        self.client.force_login(viewer)

        response = self.client.get(
            reverse("registry:participant_profile", args=(self.racer.pk,))
        )

        self.assertContains(response, "Rat Race 1.0")
        self.assertContains(response, "Historic Leader")
        self.assertContains(response, "Legacy Survivor")
        self.assertContains(response, "40927")

    def test_ranking_table_filters_lifecycle_and_supports_all_rows(self):
        active = self.create_run("6", {"kills": 0.2, "outposts": 0.2, "skills": 0.2})
        deceased = self.create_run(
            "7", {"kills": 0.9, "outposts": 0.9, "skills": 0.9}, lifecycle="deceased"
        )

        entries = build_ranking_table({
            "lifecycles": ["deceased"],
            "selection": "all",
            "ordering": "weighted_completion",
            "limit": 10,
        })

        self.assertEqual([entry["run"] for entry in entries], [deceased])
        self.assertNotIn(active, [entry["run"] for entry in entries])

    def test_ranking_table_can_select_latest_run_per_participant(self):
        self.create_run("8", {"kills": 1, "outposts": 1, "skills": 1})
        latest = self.create_run("9", {"kills": 0.1, "outposts": 0.1, "skills": 0.1})

        entries = build_ranking_table({
            "lifecycles": ["active"],
            "selection": "latest_per_participant",
            "ordering": "weighted_completion",
            "limit": 10,
        })

        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["run"], latest)

    def test_ranking_table_uses_participants_selected_primary_channel(self):
        account = StreamingAccount.objects.create(
            participant=self.racer,
            provider=StreamingAccount.Provider.TWITCH,
            provider_identity="leader-twitch",
            channel_identity="leader-twitch",
            display_name="Leader Live",
            channel_url="https://www.twitch.tv/leaderlive",
        )
        self.racer.primary_streaming_account = account
        self.racer.save(update_fields=("primary_streaming_account",))
        self.create_run("1", {"kills": 0.2, "outposts": 0.2, "skills": 0.2})

        entries = build_ranking_table()

        self.assertEqual(entries[0]["stream_provider"], "twitch")
        self.assertEqual(entries[0]["source_url"], "https://www.twitch.tv/leaderlive")
