from unittest.mock import patch
from django.test import TestCase, override_settings
from django.urls import reverse
from config.release_controls import enabled
from registry.models import Participant
from .models import ReleaseConfiguration

@override_settings(ALLOWED_HOSTS=['testserver'])
class YouTubeReleaseTests(TestCase):
    def setUp(self):
        self.controls = ReleaseConfiguration.objects.create(construction=False)
        self.member = Participant.objects.create_user('yt-release@example.test', 'YouTube Tester')
        self.client.force_login(self.member)

    def test_closed_routes_do_not_reach_google_and_settings_show_unavailable(self):
        for route in ('connect_youtube', 'youtube_callback'):
            response = self.client.get(reverse('registry:' + route))
            self.assertEqual(response.status_code, 403)
        response = self.client.get(reverse('registry:account_settings'))
        self.assertContains(response, 'Currently Unavailable')
        self.assertNotContains(response, 'href="' + reverse('registry:connect_youtube') + '"')
        self.assertNotEqual(self.client.post(reverse('registry:disconnect_youtube')).status_code, 403)

    def test_preview_is_independent_and_superuser_only(self):
        self.controls.youtube_connect_admin_preview = True
        self.controls.save()
        self.assertFalse(enabled('youtube_connect', self.member))
        self.member.is_staff = True
        self.member.save()
        self.assertFalse(enabled('youtube_connect', self.member))
        self.member.is_superuser = True
        self.member.save()
        self.assertTrue(enabled('youtube_connect', self.member))
        with patch('registry.views.begin_youtube_authorization', return_value='https://accounts.google.com/test'):
            response = self.client.get(reverse('registry:connect_youtube'))
        self.assertNotEqual(response.status_code, 403)
        self.controls.youtube_connect_admin_preview = False
        self.controls.youtube_connect = True
        self.controls.save()
        self.assertTrue(enabled('youtube_connect'))
