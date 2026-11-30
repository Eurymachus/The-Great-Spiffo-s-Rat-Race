from datetime import timedelta
from unittest.mock import patch
from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from .models import LegacyRun, LegacyRunSubmission, Participant, StreamingAccount, StreamingMedia
from .youtube_integration import expire_youtube_picker_cache, refresh_youtube_media
from .evidence_storage import minimal_clips, presented_clips


class YouTubeEvidenceStorageTests(TestCase):
    def setUp(self):
        self.owner = Participant.objects.create_user(email="yt@example.com", nickname="YT")
        self.account = StreamingAccount.objects.create(participant=self.owner, provider="youtube",
            provider_identity="google", channel_identity="channel")
        self.run = LegacyRun.objects.create(source_key="test", legacy_participant_name="YT", normalized_legacy_name="yt")

    def submission(self):
        return LegacyRunSubmission.objects.create(run=self.run, source="participant", review_note="Keep note",
            evidence_provider="youtube", evidence_media_id="abcdefghijk", evidence_url="https://youtu.be/abcdefghijk",
            evidence_title="Cached title", evidence_start_seconds=12, evidence_end_seconds=42)

    def media(self, media_id="abcdefghijk"):
        return StreamingMedia.objects.create(account=self.account, kind="video", provider_media_id=media_id,
            title="Picker title", canonical_url=f"https://www.youtube.com/watch?v={media_id}")

    def test_submission_survives_expiry_and_disconnect_without_metadata(self):
        sub = self.submission()
        item = self.media()
        now = timezone.now()
        StreamingMedia.objects.filter(pk=item.pk).update(refreshed_at=now-timedelta(days=29))
        self.assertEqual(expire_youtube_picker_cache(now=now), 1)
        self.account.delete()
        sub.refresh_from_db()
        self.assertEqual((sub.evidence_title, sub.evidence_url), ("", ""))
        self.assertEqual(sub.resolved_evidence_url, "https://www.youtube.com/watch?v=abcdefghijk")
        self.assertEqual((sub.evidence_start_seconds, sub.evidence_end_seconds, sub.review_note), (12, 42, "Keep note"))

    def test_expiry_preserves_fresh_and_other_provider_media(self):
        item = self.media()
        other = StreamingAccount.objects.create(participant=self.owner, provider="twitch", provider_identity="t", channel_identity="t")
        twitch = StreamingMedia.objects.create(account=other, kind="video", provider_media_id="123")
        StreamingMedia.objects.filter(pk=twitch.pk).update(refreshed_at=timezone.now()-timedelta(days=40))
        self.assertEqual(expire_youtube_picker_cache(), 0)
        self.assertTrue(StreamingMedia.objects.filter(pk=item.pk).exists())

    @patch("registry.youtube_integration.get_valid_youtube_token", return_value="test")
    @patch("registry.youtube_integration._youtube_api")
    def test_refresh_replaces_cache_and_drops_nonpublic_videos(self, api, token):
        self.media("oldoldold01")
        self.media("private0001")
        self.media("unlisted001")
        api.side_effect = [
            {"items": [{"contentDetails": {"relatedPlaylists": {"uploads": "uploads"}}}]},
            {"items": [{"contentDetails": {"videoId": "abcdefghijk"}}, {"contentDetails": {"videoId": "private0001"}}]},
            {"items": [{"id": "abcdefghijk", "status": {"privacyStatus": "public"}, "snippet": {"title": "Fresh"}},
                       {"id": "unlisted001", "status": {"privacyStatus": "unlisted"}},
                       {"id": "private0001", "status": {"privacyStatus": "private"}}]},
        ]
        self.assertEqual(refresh_youtube_media(self.account), (1, 0))
        self.assertEqual(list(self.account.media.values_list("provider_media_id", flat=True)), ["abcdefghijk"])

    def test_picker_rejects_cached_nonpublic_and_unknown_visibility(self):
        from .forms import RunEvidenceUpdateForm
        for visibility in ("public", "unlisted", "private", None):
            with self.subTest(visibility=visibility):
                item = self.media()
                item.published_at = timezone.now()
                item.metadata_snapshot = {"status": {"privacyStatus": visibility}}
                item.save()
                form = RunEvidenceUpdateForm(data={"evidence_provider": "youtube",
                    "evidence_video": str(item.pk)}, participant=self.owner)
                self.assertEqual(str(item.pk) in form.media_by_id, visibility == "public")
                self.assertEqual(form.is_valid(), visibility == "public", form.errors)
                item.delete()

    @patch("registry.youtube_integration.get_valid_youtube_token", return_value="test")
    @patch("registry.youtube_integration._youtube_api")
    def test_empty_playlist_clears_cache(self, api, token):
        self.media()
        api.side_effect = [{"items": [{"contentDetails": {"relatedPlaylists": {"uploads": "u"}}}]}, {"items": []}]
        self.assertEqual(refresh_youtube_media(self.account), (0, 0))
        self.assertFalse(StreamingMedia.objects.exists())

    def test_manual_url_and_additional_references_are_minimal(self):
        sub = LegacyRunSubmission.objects.create(run=self.run, source="participant", evidence_url="https://youtu.be/abcdefghijk")
        self.assertEqual(sub.evidence_media_id, "abcdefghijk")
        clips = minimal_clips([{"provider": "youtube", "media_id": "abcdefghijk", "url": sub.resolved_evidence_url,
                                "kind": "video", "title": "Remove", "thumbnail": "Remove", "notes": "Keep"}])
        self.assertEqual(clips, [{"kind": "video", "notes": "Keep", "provider": "youtube", "media_id": "abcdefghijk"}])
        self.assertEqual(presented_clips(clips)[0]["url"], sub.resolved_evidence_url)

    def test_existing_conversion_is_preview_first_and_idempotent(self):
        sub = self.submission()
        LegacyRunSubmission.objects.filter(pk=sub.pk).update(evidence_title="Old", evidence_url="https://youtu.be/abcdefghijk")
        call_command("normalize_youtube_evidence", stdout=StringIO())
        sub.refresh_from_db(); self.assertEqual(sub.evidence_title, "Old")
        call_command("normalize_youtube_evidence", apply=True, stdout=StringIO())
        sub.refresh_from_db(); self.assertEqual(sub.evidence_title, "")
        output = StringIO()
        call_command("normalize_youtube_evidence", apply=True, stdout=output)
        self.assertNotIn("1 updated", output.getvalue())

    def test_rr2_revision_and_embed_survive_disconnect(self):
        from .models import ChallengeRun, RunSubmission, RunSubmissionEvidenceRevision
        from .test_run_exports import make_export
        from .run_exports import decode_run_export
        from .submission_evidence import record_evidence_revision
        from .vod_evidence import evidence_presentation
        raw = make_export()
        decoded = decode_run_export(raw)
        run = ChallengeRun.objects.create(run_id=decoded.run_id, participant=self.owner,
            export_format=decoded.format, generated_at=decoded.generated_at)
        sub = RunSubmission.objects.create(run=run, submitter=self.owner, raw_export=raw,
            checksum=decoded.checksum, export_format=decoded.format, generated_at=decoded.generated_at,
            evidence_provider="youtube", evidence_media_id="abcdefghijk", evidence_title="Remove",
            evidence_url="https://youtu.be/abcdefghijk", evidence_start_seconds=12,
            evidence_clips=[{"provider": "youtube", "media_id": "lmnopqrstuv", "kind": "video",
                             "url": "https://youtu.be/lmnopqrstuv", "title": "Remove"}])
        revision = record_evidence_revision(sub, RunSubmissionEvidenceRevision.Source.INITIAL)
        self.account.delete()
        sub.refresh_from_db(); revision.refresh_from_db()
        self.assertEqual(revision.evidence_url, "")
        self.assertEqual(revision.evidence_title, "")
        self.assertEqual(revision.resolved_evidence_url, sub.resolved_evidence_url)
        self.assertEqual(revision.evidence_clips, [{"provider": "youtube", "media_id": "lmnopqrstuv", "kind": "video"}])
        self.assertIn("abcdefghijk", str(evidence_presentation(sub, "testserver")))
        self.assertIn("start=12", str(evidence_presentation(sub, "testserver")))

    @patch("registry.youtube_integration.get_valid_youtube_token", return_value="test")
    @patch("registry.youtube_integration._youtube_api")
    def test_failed_refresh_keeps_fresh_cache(self, api, token):
        from .youtube_integration import YouTubeIntegrationError
        item = self.media()
        api.side_effect = YouTubeIntegrationError("Temporary failure")
        with self.assertRaises(YouTubeIntegrationError):
            refresh_youtube_media(self.account)
        self.assertTrue(StreamingMedia.objects.filter(pk=item.pk).exists())

    def test_pasted_link_timestamps_survive_conversion(self):
        sub = LegacyRunSubmission.objects.create(run=self.run, source="participant",
            evidence_url="https://youtu.be/abcdefghijk?t=1m12s&end=120")
        sub.refresh_from_db()
        self.assertEqual((sub.evidence_start_seconds, sub.evidence_end_seconds), (72, 120))
        self.assertEqual(sub.evidence_url, "")

    def test_expired_media_is_not_selectable(self):
        from .forms import RunEvidenceUpdateForm
        item = self.media()
        StreamingMedia.objects.filter(pk=item.pk).update(refreshed_at=timezone.now()-timedelta(days=30))
        form = RunEvidenceUpdateForm(data={"evidence_provider": "youtube", "evidence_video": str(item.pk)}, participant=self.owner)
        self.assertFalse(form.is_valid())
        self.assertIn("evidence_video", form.errors)

    @patch("registry.youtube_integration._provider_credentials")
    @patch("registry.youtube_integration.decrypt_token", return_value="refresh")
    @patch("registry.youtube_integration.encrypt_token", return_value="encrypted")
    @patch("registry.youtube_integration._json_request", return_value={"access_token": "test", "expires_in": 3600})
    def test_token_refresh_does_not_refresh_metadata_age(self, request, encrypt, decrypt, credentials):
        from .youtube_integration import refresh_youtube_token
        old = timezone.now()-timedelta(days=20)
        self.account.refreshed_at = old
        self.account.save(update_fields=("refreshed_at",))
        refresh_youtube_token(self.account)
        self.account.refresh_from_db()
        self.assertEqual(self.account.refreshed_at, old)
        self.assertIsNotNone(self.account.token_validated_at)
