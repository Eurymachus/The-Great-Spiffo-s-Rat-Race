from unittest.mock import patch
from django.test import TestCase
from django.utils import timezone
from pages.community_stats import build_community_stats
from registry.models import ChallengeRun, LegacyRun, LegacyRunSubmission, Participant, RunSubmission


class CombinedCommunityStatsTests(TestCase):
    def setUp(self):
        participant = Participant.objects.create_user(email="stats@example.com", nickname="Stats")
        run = ChallengeRun.objects.create(run_id="stats", participant=participant,
            status=ChallengeRun.Status.OFFICIAL, export_format=4,
            generated_at=timezone.now(), event_hash="a" * 64,
            latest_events=[{"world_age_hours": 48}])
        submission = RunSubmission.objects.create(run=run, submitter=participant,
            export_format=4, generated_at=timezone.now(), event_hash="a" * 64,
            checksum="b" * 64, current_kills=100,
            projection={"activeGameplay": {"milliseconds": 3600000}, "outposts": [{"complete": True}]})
        run.approved_submission = submission
        run.save()
        self.legacy = LegacyRun.objects.create(source_key="legacy", legacy_participant_name="Legacy", normalized_legacy_name="legacy")
        self.current = LegacyRunSubmission.objects.create(run=self.legacy,
            status="approved", source="import_leaderboard", zombie_kills=200,
            survival_days=8, outposts_cleared=2)
        self.best = LegacyRunSubmission.objects.create(run=self.legacy,
            status="approved", source="import_hall_of_fame", zombie_kills=900,
            survival_days=20, outposts_cleared=9)
        self.legacy.current_submission = self.current
        self.legacy.best_submission = self.best
        self.legacy.save()

    def test_public_strip_tracks_available_editions(self):
        for rr1, rr2, kills in ((True, False, 200), (False, True, 100), (True, True, 300), (False, False, None)):
            with self.subTest(rr1=rr1, rr2=rr2), self.settings(
                RR1_SUBMISSIONS_ENABLED=rr1, RR2_ENABLED=rr2, SITE_MAINTENANCE_MODE=False,
            ):
                response = self.client.get("/")
                if kills is None:
                    self.assertNotContains(response, 'class="community-stats"')
                    continue
                self.assertContains(response, 'class="community-stats"', count=1)
                self.assertContains(response, f"<dd>{kills}</dd>")
                self.assertEqual(b"community-stat-real_hours_raced" in response.content, rr2)

    def stats(self, rr1=True, rr2=True):
        with patch("pages.community_stats.enabled", side_effect=lambda key, user: rr2 if key == "rr2" else rr1):
            return {row["key"]: row for row in build_community_stats()["metrics"]}

    def test_combined_current_results_without_duplicate_best_or_pending_updates(self):
        LegacyRunSubmission.objects.create(run=self.legacy, source="participant", zombie_kills=9999)
        rows = self.stats()
        for key, expected in {"total_kills": "300", "total_days": "10", "outposts_claimed": "3", "active_runs": "2", "average_kills_per_day": "30.0", "real_hours_raced": "1.0"}.items():
            self.assertEqual(rows[key]["value"], expected)
        self.assertIn("RR2", rows["real_hours_raced"]["label"])

    def test_release_gates_and_unknown_rr1_playtime(self):
        self.assertEqual(self.stats(rr2=False)["total_kills"]["value"], "200")
        self.assertNotIn("real_hours_raced", self.stats(rr2=False))
        self.assertEqual(self.stats(rr1=False)["total_kills"]["value"], "100")
        self.assertEqual(self.stats(False, False), {})

    def test_hall_of_fame_only_and_deceased_record(self):
        self.legacy.current_submission = None
        self.legacy.lifecycle = "deceased"
        self.legacy.save()
        rows = self.stats(rr2=False)
        self.assertEqual(rows["total_kills"]["value"], "900")
        self.assertEqual(rows["fallen_survivors"]["value"], "1")
        self.assertEqual(rows["active_runs"]["value"], "0")

    def test_unapproved_current_is_excluded(self):
        self.current.status = "received"
        self.current.save()
        self.assertEqual(self.stats(rr2=False)["total_kills"]["value"], "0")
