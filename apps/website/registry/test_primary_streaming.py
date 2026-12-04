from importlib import import_module
from types import SimpleNamespace
from unittest.mock import patch

from django.apps import apps
from django.db import connection
from django.test import TestCase
from django.urls import reverse

from .models import Participant, StreamingAccount
from .streaming import apply_twitch_credentials
from .youtube_integration import apply_youtube_credentials, invalidate_youtube_consent


class PrimaryStreamingTests(TestCase):
    def setUp(self):
        self.racer = Participant.objects.create_user(
            "streamer@example.invalid", "Racer", "password",
            is_active=True, status=Participant.Status.VERIFIED,
        )
        self.client.force_login(self.racer)

    def account(self, provider, *, persist=True):
        account = StreamingAccount(
            participant=self.racer, provider=provider,
            provider_identity=provider, channel_identity=provider,
            display_name=provider, channel_url=f"https://example.invalid/{provider}",
        )
        if persist:
            account.save()
        return account

    def assert_primary(self, account):
        self.racer.refresh_from_db()
        self.assertEqual(self.racer.primary_streaming_account_id, account.pk if account else None)

    @patch("registry.youtube_integration.encrypt_token", return_value="fixture")
    @patch("registry.streaming.encrypt_token", return_value="fixture")
    def test_first_link_defaults_and_later_links_preserve_choice(self, twitch_encrypt, youtube_encrypt):
        self.account("discord")
        self.assert_primary(None)
        youtube = self.account("youtube", persist=False)
        apply_youtube_credentials(youtube, {"access_token": "fixture"},
                                  {"sub": "youtube"}, {"id": "youtube", "snippet": {"title": "YouTube"}})
        self.assert_primary(youtube)
        twitch = self.account("twitch", persist=False)
        apply_twitch_credentials(twitch, {"access_token": "fixture"}, {"user_id": "twitch", "login": "twitch"})
        self.assert_primary(youtube)

    def test_switch_repeat_and_legacy_blank_keep_valid_primary(self):
        twitch = self.account("twitch")
        youtube = self.account("youtube")
        path = reverse("registry:set_primary_streaming_channel")
        self.client.post(path, {"account_id": ""})
        self.assert_primary(twitch)
        self.client.post(path, {"account_id": youtube.pk})
        self.assert_primary(youtube)
        for data in ({"account_id": youtube.pk}, {"account_id": ""}):
            self.assertEqual(self.client.post(path, data).status_code, 302)
            self.assert_primary(youtube)
        response = self.client.get(reverse("registry:account_settings"))
        self.assertContains(response, '<span class="streaming-primary streaming-provider-action">Primary</span>', html=True)
        self.assertContains(response, "Set as primary", count=1)
        self.assertContains(response, f'action="{path}"', count=1)

    @patch("registry.views.revoke_twitch_account")
    @patch("registry.views.revoke_youtube_account")
    def test_disconnect_falls_back_then_leaves_none_when_only_discord_remains(self, revoke_youtube, revoke_twitch):
        twitch = self.account("twitch")
        youtube = self.account("youtube")
        self.account("discord")
        self.client.post(reverse("registry:set_primary_streaming_channel"), {"account_id": youtube.pk})
        self.client.post(reverse("registry:disconnect_youtube"))
        self.assert_primary(twitch)
        self.client.post(reverse("registry:disconnect_twitch"))
        self.assert_primary(None)

    def test_consent_loss_falls_back(self):
        twitch = self.account("twitch")
        youtube = self.account("youtube")
        self.client.post(reverse("registry:set_primary_streaming_channel"), {"account_id": youtube.pk})
        invalidate_youtube_consent(youtube)
        self.assert_primary(twitch)

    def test_data_repair_chooses_oldest_and_preserves_valid_selection(self):
        self.account("discord")
        twitch = self.account("twitch")
        youtube = self.account("youtube")
        migrate = import_module("registry.migrations.0005_restore_primary_streaming_channels").restore_primary_channels
        migrate(apps, SimpleNamespace(connection=connection))
        self.assert_primary(twitch)
        self.client.post(reverse("registry:set_primary_streaming_channel"), {"account_id": youtube.pk})
        migrate(apps, SimpleNamespace(connection=connection))
        self.assert_primary(youtube)
