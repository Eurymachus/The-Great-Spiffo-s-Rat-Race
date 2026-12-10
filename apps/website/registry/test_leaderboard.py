import re
from datetime import datetime, timezone

from django.test import TestCase, override_settings
from django.urls import reverse
from pages.models import NavigationItem, Page, PageBlock, PageSection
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
    StreamingMedia,
)


class LeaderboardTests(TestCase):
    @override_settings(RR2_ENABLED=True)
    def test_racer_journey_preserves_board_origin_and_shows_approved_attempts_only(self):
        mode = ChallengeMode.objects.get(key="TGSRR")
        runs = [self.create_run(suffix, {"skills": .1, "outposts": .1, "kills": .1}) for suffix in ("51", "52")]
        for run in runs:
            run.challenge_mode = mode
            run.character_name = "Same Survivor"
            run.save(update_fields=("challenge_mode", "character_name"))
        run = runs[0]
        run.approved_submission.evidence_url = "https://www.twitch.tv/videos/1234?private_token=hidden"
        run.approved_submission.save(update_fields=("evidence_url",))
        channel = StreamingAccount.objects.create(
            participant=self.racer, provider="twitch", provider_identity="123",
            channel_identity="123", channel_url="https://www.twitch.tv/test_racer",
        )
        video = StreamingMedia.objects.create(
            account=channel, kind=StreamingMedia.Kind.VIDEO, provider_media_id="1234",
            canonical_url="https://www.twitch.tv/videos/1234", metadata_snapshot={"viewable": "public"},
        )
        pending = self.create_run("53", {"skills": .1, "outposts": .1, "kills": .1}, official=False)
        RunSubmission.objects.filter(pk=pending.approved_submission_id).update(
            run=run, status=RunSubmission.Status.RECEIVED, current_kills=987654321,
            review_note="private review text", evidence_url="https://www.twitch.tv/videos/9876",
        )

        profile_url = reverse("registry:participant_profile", args=[self.racer.pk])
        run_url = reverse("registry:public_run_detail", args=[run.pk])
        self.assertEqual(self.client.get(profile_url).status_code, 302)
        self.assertEqual(self.client.get(run_url).status_code, 302)
        self.client.force_login(self.racer)
        origin = "/rankings/rr2/standard/?sort=kills&direction=ascending&size=10&page=2&y=420&x=10#hall-of-fame"
        profile = self.client.get(profile_url, {"board": origin})
        self.assertContains(profile, "Back to Standard Hall of Fame")
        self.assertContains(profile, "Same Survivor", count=2)
        self.assertContains(profile, "Attempt 1")
        self.assertContains(profile, "Attempt 2")
        self.assertContains(profile, channel.channel_url)
        for attempt in runs:
            self.assertContains(profile, reverse("registry:public_run_detail", args=[attempt.pk]) + "?board=")
        self.assertNotContains(profile, "Survivor 53")

        detail = self.client.get(run_url, {"board": origin})
        self.assertEqual(detail.context["board_link"]["url"], origin)
        self.assertTrue(detail.context["participant_profile_url"].startswith(profile_url + "?board="))
        self.assertContains(detail, "Run by")
        for tab in ("progress", "build", "history", "evidence"):
            self.assertContains(detail, f'data-tab-slug="{tab}"')
        self.assertContains(detail, 'href="https://www.twitch.tv/videos/1234"')
        for private in ("private_token", "private review text", "/videos/9876", "987654321"):
            self.assertNotContains(detail, private)
        StreamingMedia.objects.filter(pk=video.pk).update(metadata_snapshot={"viewable": "private"})
        private_recording = self.client.get(run_url)
        self.assertContains(private_recording, "No public recording")
        self.assertNotContains(private_recording, "/videos/1234")
        for invalid in ("//outside.invalid/rankings/rr2/standard/", "https://outside.invalid/", "/admin/"):
            with self.subTest(invalid=invalid):
                direct = self.client.get(run_url, {"board": invalid})
                self.assertContains(direct, "View Standard leaderboard")
                self.assertNotContains(direct, invalid)

    def publish_ranking_tables(self):
        for slug, path in (
            ("current-leaderboard", "leaderboard"),
            ("hall-of-fame", "hall-of-fame"),
            ("legacy-leaderboard", "legacyleaderboard"),
            ("legacy-hall-of-fame", "legacyhalloffame"),
        ):
            page, _ = Page.objects.get_or_create(public_path=path, defaults={"title": slug})
            Page.objects.filter(pk=page.pk).update(slug=slug, is_published=True)
            if not PageBlock.objects.filter(section__page=page, block_type="ranking_table").exists():
                section = PageSection.objects.create(page=page)
                PageBlock.objects.create(section=section, block_type="ranking_table")

    @override_settings(RR2_ENABLED=True, RR1_SUBMISSIONS_ENABLED=True)
    def test_mode_rankings_isolate_modes_and_show_both_tabs(self):
        NavigationItem.objects.get_or_create(label="Rankings", parent=None)
        self.publish_ranking_tables()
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
            self.assertEqual(self.client.get(f"/{path}/").status_code, 200)
        sections = next(
            node["ranking_sections"] for node in response.context["site_navigation_items"]
            if "ranking_sections" in node
        )
        self.assertEqual(
            [(section["label"], [link["label"] for link in section["links"]]) for section in sections],
            [("Rat Race 2.0", ["Standard", "CDDA", "Sprinters"]), ("Rat Race 1.0", ["Standard"])],
        )

    @override_settings(RR2_ENABLED=True, STAGING_ENVIRONMENT=True)
    def test_rankings_examples_are_staging_superuser_only_and_keep_rank_values(self):
        self.publish_ranking_tables()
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
        self.assertContains(sample, 'role="tooltip" hidden>Weighted progress combines zombie kills (50%), outposts (25%), and skills (25%).', count=2)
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
        self.assertEqual(entry["completion"], round(25 * 1.5 / 13, 2))
        from .run_public import build_public_run_context
        from .models import RunOutpost
        progress = next(item for item in build_public_run_context(run)["progress"] if item["id"] == "outposts")
        self.assertEqual(progress["percent"], 11.5)
        RunOutpost.objects.create(run=run, raw_outpost_id="partial", discovered=True, progress=0.333333)
        progress = next(item for item in build_public_run_context(run)["progress"] if item["id"] == "outposts")
        self.assertEqual(progress["current"], 0)
        self.assertAlmostEqual(progress["ratio"], 0.333333 / 13)


    def test_weighted_completion_gives_kills_half_of_the_score(self):
        progress = [
            {"id": "kills", "ratio": 1},
            {"id": "outposts", "ratio": 0},
            {"id": "skills", "ratio": 0},
            {"id": "landmarks", "ratio": 1},
        ]
        self.assertEqual(weighted_completion(progress), 50.0)

    def test_sparse_export_uses_approved_progress_and_ignores_old_summary(self):
        run = self.create_run("1", {"kills": 0.2, "outposts": 0, "skills": 0.5})
        submission = run.approved_submission
        submission.projection.pop("challengeProgress")
        submission.save(update_fields=("projection",))
        self.assertEqual(build_current_leaderboard()[0]["completion"], round(10 + 12.5 + 25 / 13, 2))
        submission.projection["challengeProgress"] = {"categories": {
            key: {"available": True, "progress": 1}
            for key in ("kills", "outposts", "skills")
        }}
        submission.save(update_fields=("projection",))
        self.assertEqual(build_current_leaderboard()[0]["completion"], round(10 + 12.5 + 25 / 13, 2))

    def test_weighted_completion_preserves_precision_and_missing_categories(self):
        self.assertEqual(weighted_completion([]), 0.0)
        self.assertEqual(weighted_completion([
            {"id": "kills", "ratio": 0.056222},
            {"id": "skills", "ratio": 0.3},
            {"id": "outposts", "ratio": 0},
        ]), 10.31)

    def test_leaderboard_uses_active_personal_best_from_approved_snapshot(self):
        self.create_run("1", {"kills": 0.2, "outposts": 0.2, "skills": 0.2})
        best = self.create_run("2", {"kills": 0.8, "outposts": 0.8, "skills": 0.8})
        self.create_run("3", {"kills": 1, "outposts": 1, "skills": 1}, lifecycle="deceased")
        self.create_run("4", {"kills": 1, "outposts": 1, "skills": 1}, official=False)

        entries = build_current_leaderboard()

        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["run"], best)
        self.assertEqual(entries[0]["completion"], round(40 + 20 + 25 / 13, 2))
        self.assertEqual(entries[0]["outposts_completed"], 1)
        self.assertEqual(entries[0]["maxed_skills"], 0)

    def test_public_page_prompts_guests_and_shows_build_to_participants(self):
        run = self.create_run("5", {"kills": 0.5, "outposts": 0.5, "skills": 0.5})
        url = reverse("registry:leaderboard")

        guest = self.client.get(url)
        self.assertEqual(guest.status_code, 200)
        self.assertContains(guest, "Sign in to view survivor details")
        self.assertNotContains(guest, "View survivor record")

        self.client.force_login(self.racer)
        signed_in = self.client.get(url)
        self.assertContains(signed_in, "Show Build")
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

    @override_settings(RR2_ENABLED=True)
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
        mode = ChallengeMode.objects.get(key="TGSRR")
        ChallengeRun.objects.filter(pk__in=[active.pk, past.pk, hidden.pk]).update(challenge_mode=mode)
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
        self.assertContains(response, "Rat Race 2.0 runs")
        self.assertContains(response, "Most kills in")
        self.assertContains(response, 'class="profile-run-card"', count=2)
        self.assertContains(response, active.character_name)
        self.assertContains(response, past.character_name)
        self.assertNotContains(response, hidden.character_name)
        self.assertContains(
            response, reverse("registry:public_run_detail", args=(active.pk,))
        )
        self.assertNotContains(response, "Return to dashboard")

        self.client.force_login(self.racer)
        own_profile = self.client.get(url)
        self.assertContains(own_profile, reverse("registry:account"))
        self.assertContains(own_profile, "Return to dashboard")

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
