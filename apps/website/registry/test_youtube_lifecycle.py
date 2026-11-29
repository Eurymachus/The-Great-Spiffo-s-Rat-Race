from datetime import timedelta
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import patch
from urllib.error import HTTPError

from cryptography.fernet import Fernet
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Participant, StreamingAccount, StreamingMedia, YouTubeRevocation
from .streaming import encrypt_token, decrypt_token
from . import youtube_integration as yt


@override_settings(STREAMING_TOKEN_ENCRYPTION_KEY=Fernet.generate_key().decode(),
                   YOUTUBE_CLIENT_ID="test", YOUTUBE_CLIENT_SECRET="test")
class YouTubeLifecycleTests(TestCase):
    def setUp(self):
        self.owner = Participant.objects.create_user(email="lifecycle@example.com", nickname="Lifecycle",
                                                     is_active=True, status=Participant.Status.VERIFIED)
        self.account = StreamingAccount.objects.create(participant=self.owner, provider="youtube",
            provider_identity="google", channel_identity="channel", display_name="Old title",
            channel_url="https://www.youtube.com/channel/channel", provider_metadata={"channel": {"old": True}},
            encrypted_access_token=encrypt_token("access"), encrypted_refresh_token=encrypt_token("refresh"),
            refreshed_at=timezone.now()-timedelta(days=2), token_validated_at=timezone.now()-timedelta(days=2))
        self.media = StreamingMedia.objects.create(account=self.account, kind="video", provider_media_id="abcdefghijk")
        self.owner.primary_streaming_account = self.account
        self.owner.save(update_fields=("primary_streaming_account",))

    def test_oauth_string_error_classified(self):
        error = HTTPError(yt.YOUTUBE_TOKEN_URL, 400, "Bad request", {}, BytesIO(b'{"error":"invalid_grant"}'))
        with patch.object(yt, "urlopen", side_effect=error), self.assertRaises(yt.YouTubeIntegrationError) as caught:
            yt._json_request(yt.YOUTUBE_TOKEN_URL)
        self.assertEqual(caught.exception.reason, "invalid_grant")

    @patch.object(yt, "_json_request", side_effect=yt.YouTubeIntegrationError("revoked", status=400, reason="invalid_grant"))
    def test_revoked_consent_cleans_cache_and_credentials(self, request):
        result = yt.maintain_youtube_accounts()
        self.account.refresh_from_db(); self.owner.refresh_from_db()
        self.assertEqual(result["failed"], 1)
        self.assertEqual(self.account.status, "reconnect_required")
        self.assertEqual(self.account.encrypted_refresh_token, "")
        self.assertEqual(self.account.encrypted_access_token, "")
        self.assertEqual(self.account.provider_metadata, {})
        self.assertFalse(self.account.media.exists())
        self.assertIsNone(self.owner.primary_streaming_account)

    @patch.object(yt, "_json_request", side_effect=yt.YouTubeIntegrationError("quota", status=403, reason="quotaExceeded"))
    def test_temporary_failure_preserves_connection_and_fresh_metadata(self, request):
        yt.maintain_youtube_accounts()
        self.account.refresh_from_db()
        self.assertEqual(self.account.status, "connected")
        self.assertEqual(decrypt_token(self.account.encrypted_refresh_token), "refresh")
        self.assertEqual(self.account.display_name, "Old title")
        self.assertTrue(self.account.media.exists())

    @patch.object(yt, "_json_request", side_effect=yt.YouTubeIntegrationError("offline"))
    def test_inactive_stale_metadata_expires_during_outage(self, request):
        StreamingAccount.objects.filter(pk=self.account.pk).update(refreshed_at=timezone.now()-timedelta(days=29))
        yt.maintain_youtube_accounts()
        self.account.refresh_from_db()
        self.assertEqual(self.account.display_name, "YouTube")
        self.assertEqual(self.account.provider_metadata, {})
        self.assertFalse(self.account.media.exists())
        self.assertEqual(self.account.status, "connected")

    @patch.object(yt, "_json_request")
    def test_daily_check_refreshes_actual_channel_metadata(self, request):
        request.side_effect = [{"access_token":"renewed", "expires_in":3600},
            {"items":[{"id":"channel", "snippet":{"title":"Renamed"}}]}]
        result = yt.maintain_youtube_accounts()
        self.account.refresh_from_db()
        self.assertEqual(result["checked"], 1)
        self.assertEqual(self.account.display_name, "Renamed")
        self.assertGreater(self.account.refreshed_at, timezone.now()-timedelta(minutes=1))
        yt.maintain_youtube_accounts()
        self.assertEqual(request.call_count, 2)

    @patch.object(yt, "_json_request", side_effect=yt.YouTubeIntegrationError("offline", status=503))
    def test_disconnect_removes_local_data_but_persists_encrypted_retry(self, request):
        self.client.force_login(self.owner)
        response = self.client.post(reverse("registry:disconnect_youtube"))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(StreamingAccount.objects.filter(pk=self.account.pk).exists())
        self.assertFalse(StreamingMedia.objects.filter(pk=self.media.pk).exists())
        job = YouTubeRevocation.objects.get()
        self.assertNotEqual(job.encrypted_token, "refresh")
        self.assertEqual(decrypt_token(job.encrypted_token), "refresh")
        self.assertEqual(job.attempts, 1)
        self.assertEqual(job.last_status, 503)
        with self.assertRaises(yt.YouTubeIntegrationError):
            yt.begin_youtube_authorization(SimpleNamespace(user=self.owner))

    @patch.object(yt, "_json_request", return_value={})
    def test_retry_success_deletes_secret_and_is_idempotent(self, request):
        job = YouTubeRevocation.objects.create(participant=self.owner, encrypted_token=encrypt_token("old"))
        yt.attempt_revocation(job)
        self.assertFalse(YouTubeRevocation.objects.exists())
        StreamingAccount.objects.all().delete()
        yt.maintain_youtube_accounts()
        self.assertEqual(request.call_count, 1)

    @patch.object(yt, "_json_request", side_effect=yt.YouTubeIntegrationError("already gone", status=400, reason="invalid_token"))
    def test_already_invalid_revocation_completes(self, request):
        job = YouTubeRevocation.objects.create(participant=self.owner, encrypted_token=encrypt_token("old"))
        yt.attempt_revocation(job)
        self.assertFalse(YouTubeRevocation.objects.exists())

    @patch.object(yt, "_json_request", side_effect=yt.YouTubeIntegrationError("revoked", status=400, reason="invalid_grant"))
    def test_interactive_cleanup_commits_before_error(self, request):
        with self.assertRaises(yt.YouTubeIntegrationError):
            yt.refresh_youtube_media(self.account)
        self.account.refresh_from_db()
        self.assertEqual(self.account.status, "reconnect_required")
        self.assertFalse(self.account.media.exists())

    @patch.object(yt, "_json_request", side_effect=yt.YouTubeIntegrationError("client", status=401, reason="invalid_client"))
    def test_invalid_client_does_not_delete_consent(self, request):
        yt.maintain_youtube_accounts()
        self.account.refresh_from_db()
        self.assertEqual(self.account.status, "connected")
        self.assertTrue(self.account.encrypted_refresh_token)

    @patch.object(yt, "_refresh_youtube_media")
    @patch.object(yt, "refresh_youtube_token", return_value="renewed")
    def test_access_token_401_retries_once_without_revoking(self, refresh, media):
        media.side_effect = [yt.YouTubeIntegrationError("expired", status=401), (2, 0)]
        self.assertEqual(yt.refresh_youtube_media(self.account), (2, 0))
        refresh.assert_called_once()
        self.account.refresh_from_db()
        self.assertEqual(self.account.status, "connected")

    def test_callback_cannot_reconnect_with_pending_revoke(self):
        YouTubeRevocation.objects.create(participant=self.owner, encrypted_token=encrypt_token("old"))
        with self.assertRaises(yt.YouTubeIntegrationError):
            yt.apply_youtube_credentials(self.account, {}, {}, {})
        self.account.refresh_from_db()
        self.assertEqual(decrypt_token(self.account.encrypted_access_token), "access")

    @patch.object(yt, "_json_request")
    def test_future_retry_is_not_sent_early(self, request):
        StreamingAccount.objects.all().delete()
        YouTubeRevocation.objects.create(participant=self.owner, encrypted_token=encrypt_token("old"),
                                        next_attempt_at=timezone.now()+timedelta(hours=1))
        self.assertEqual(yt.maintain_youtube_accounts()["pending_revocations"], 1)
        request.assert_not_called()

    @patch.object(yt, "_json_request")
    def test_closure_request_cleanup_does_not_wait_for_history_review(self, request):
        self.owner.retention_hold = True
        self.owner.save(update_fields=("retention_hold",))
        yt.disconnect_youtube_for_closure(self.owner)
        self.assertFalse(StreamingAccount.objects.filter(pk=self.account.pk).exists())
        self.assertEqual(YouTubeRevocation.objects.count(), 1)
        request.assert_not_called()

    @patch.object(yt, "_json_request")
    def test_direct_account_deletion_queues_revocation_without_remote_side_effect(self, request):
        self.owner.delete()
        job = YouTubeRevocation.objects.get()
        self.assertIsNone(job.participant_id)
        self.assertEqual(decrypt_token(job.encrypted_token), "refresh")
        request.assert_not_called()

    def test_pending_revocation_does_not_block_account_deletion(self):
        yt.disconnect_youtube_for_closure(self.owner)
        self.owner.delete()
        self.assertIsNone(YouTubeRevocation.objects.get().participant_id)

    def test_rolled_back_closure_restores_connection_and_removes_job(self):
        from django.db import transaction
        try:
            with transaction.atomic():
                yt.disconnect_youtube_for_closure(self.owner)
                raise ValueError("rollback")
        except ValueError:
            pass
        self.assertTrue(StreamingAccount.objects.filter(pk=self.account.pk).exists())
        self.assertFalse(YouTubeRevocation.objects.exists())

    @patch.object(yt, "_json_request")
    def test_restore_preview_guard_and_idempotent_cleanup(self, request):
        from django.core.management import call_command, CommandError
        from io import StringIO
        yt.queue_youtube_revocation(self.account)
        call_command("sanitize_restored_youtube", stdout=StringIO())
        self.assertTrue(StreamingAccount.objects.filter(pk=self.account.pk).exists())
        with self.assertRaises(CommandError):
            call_command("sanitize_restored_youtube", apply=True, isolated_restore=True, stdout=StringIO())
        with override_settings(YOUTUBE_RESTORE_SANITIZATION_ALLOWED=True):
            for _ in range(2):
                call_command("sanitize_restored_youtube", apply=True, isolated_restore=True, stdout=StringIO())
        self.assertFalse(StreamingAccount.objects.filter(pk=self.account.pk).exists())
        self.assertFalse(YouTubeRevocation.objects.exists())
        request.assert_not_called()

    def test_closure_post_disconnects_youtube_and_blocks_reconnect(self):
        self.owner.set_password("Test-password-123!")
        self.owner.save(update_fields=("password",))
        self.client.force_login(self.owner)
        response = self.client.post(reverse("registry:account_closure"),
            {"current_password":"Test-password-123!", "confirm":True, "note":"Please close"})
        self.assertEqual(response.status_code, 302)
        self.owner.refresh_from_db()
        self.assertIsNotNone(self.owner.deletion_requested_at)
        self.assertFalse(StreamingAccount.objects.filter(pk=self.account.pk).exists())
        self.assertEqual(YouTubeRevocation.objects.count(), 1)
        with self.assertRaises(yt.YouTubeIntegrationError):
            yt.begin_youtube_authorization(SimpleNamespace(user=self.owner))

    @override_settings(YOUTUBE_RESTORE_SANITIZATION_ALLOWED=True)
    def test_restore_cleanup_preserves_evidence_and_other_providers(self):
        from django.core.management import call_command
        from io import StringIO
        from .models import LegacyRun, LegacyRunSubmission
        run = LegacyRun.objects.create(source_key="restore-test", normalized_legacy_name="restored", legacy_participant_name="Restored")
        evidence = LegacyRunSubmission.objects.create(run=run, source="participant", evidence_provider="youtube",
            evidence_media_id="abcdefghijk", evidence_start_seconds=12, review_note="Preserve")
        twitch = StreamingAccount.objects.create(participant=self.owner, provider="twitch",
            provider_identity="other", channel_identity="other")
        call_command("sanitize_restored_youtube", apply=True, isolated_restore=True, stdout=StringIO())
        evidence.refresh_from_db()
        self.assertEqual(evidence.evidence_media_id, "abcdefghijk")
        self.assertEqual(evidence.evidence_start_seconds, 12)
        self.assertEqual(evidence.review_note, "Preserve")
        self.assertTrue(StreamingAccount.objects.filter(pk=twitch.pk).exists())

    @patch("registry.views.exchange_youtube_code")
    def test_callback_started_before_closure_does_not_exchange_code(self, exchange):
        self.client.force_login(self.owner)
        session = self.client.session
        session[yt.YOUTUBE_STATE_SESSION_KEY] = {"value":"before-closure", "created_at":timezone.now().timestamp()}
        session.save()
        Participant.objects.filter(pk=self.owner.pk).update(deletion_requested_at=timezone.now())
        response = self.client.get(reverse("registry:youtube_callback"), {"state":"before-closure", "code":"unused"})
        self.assertEqual(response.status_code, 302)
        exchange.assert_not_called()

    @patch("registry.views.exchange_youtube_code")
    def test_callback_started_before_disconnect_does_not_exchange_code(self, exchange):
        self.client.force_login(self.owner)
        session = self.client.session
        session[yt.YOUTUBE_STATE_SESSION_KEY] = {"value":"before-disconnect", "created_at":timezone.now().timestamp()}
        session.save()
        yt.queue_youtube_revocation(self.account)
        response = self.client.get(reverse("registry:youtube_callback"), {"state":"before-disconnect", "code":"unused"})
        self.assertEqual(response.status_code, 302)
        exchange.assert_not_called()
