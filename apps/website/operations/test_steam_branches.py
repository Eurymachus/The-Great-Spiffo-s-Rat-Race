import subprocess
from contextlib import nullcontext
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from registry.models import Participant
from .models import ReferenceSource, ReferenceUpdateJob
from .queue import enqueue_reference_update
from .steam_branches import parse_branches, refresh_branches


OUTPUT = '''Steam Console Client
"108600" { "depots" { "branches" {
"public" { "buildid" "100" }
"future-test" { "buildid" "200" "pwdrequired" "0" }
"secret" { "pwdrequired" "1" }
} } }
'''


class SteamBranchTests(TestCase):
    def setUp(self):
        self.source = ReferenceSource.objects.create(installed_build_id="99", decompiled_build_id="99")

    def test_parse_real_shape_and_reject_incomplete_results(self):
        rows = parse_branches(OUTPUT)
        self.assertEqual(rows[0]["name"], "public")
        self.assertTrue(rows[-1]["protected"])
        for bad in (OUTPUT[:-8], '"108600" { "depots" {} }', 'No app info found'):
            with self.assertRaises(ValueError):
                parse_branches(bad)

    def test_dynamic_choices_and_queue_reject_protected_and_unknown_branches(self):
        self.source.steam_branches = parse_branches(OUTPUT)
        self.source.branches_refreshed_at = timezone.now()
        self.source.save()
        job, _ = enqueue_reference_update(self.source, steam_branch="future-test")
        self.assertEqual(job.steam_branch, "future-test")
        for name in ("secret", "unstable", "+quit", "future-test\n+quit"):
            with self.assertRaises(ValueError):
                enqueue_reference_update(self.source, steam_branch=name)

    @patch("operations.steam_branches.steam_lock", return_value=nullcontext())
    @patch("operations.steam_branches.subprocess.run")
    def test_refresh_never_updates_game_and_failure_retains_success(self, run, lock):
        job, _ = enqueue_reference_update(self.source, operation="branches")
        run.return_value = subprocess.CompletedProcess([], 0, OUTPUT, "")
        refresh_branches(job)
        args = run.call_args.args[0]
        self.assertIn("+app_info_print", args)
        self.assertNotIn("+app_update", args)
        self.assertNotIn("+force_install_dir", args)
        self.source.refresh_from_db()
        self.assertEqual(self.source.installed_build_id, "99")
        self.assertEqual(self.source.decompiled_build_id, "99")
        stamp = self.source.branches_refreshed_at
        run.return_value = subprocess.CompletedProcess([], 0, "Steam unavailable", "")
        refresh_branches(job)
        self.source.refresh_from_db()
        self.assertEqual(self.source.branches_refreshed_at, stamp)
        self.assertEqual(len(self.source.steam_branches), 3)
        self.assertTrue(self.source.branches_error)
        self.assertEqual(job.status, "failed")

    def test_refresh_is_explicit_superuser_post_and_displays_builds(self):
        url = reverse("admin:operations_referencesource_check_updates", args=[self.source.pk])
        user = Participant.objects.create_superuser(email="branches@example.com", nickname="Branches", password="test-password")
        self.client.force_login(user)
        self.client.get(url)
        self.assertFalse(ReferenceUpdateJob.objects.exists())
        self.client.post(url, {"action": "refresh_branches"})
        self.assertEqual(ReferenceUpdateJob.objects.get().operation, "branches")
        self.source.steam_branches = parse_branches(OUTPUT)
        self.source.branches_refreshed_at = timezone.now()
        self.source.save()
        response = self.client.get(url)
        self.assertContains(response, "build 200")
        self.assertContains(response, "Password-protected")
        self.assertNotContains(response, 'value="secret"')
        user.is_superuser = False
        user.save()
        self.assertEqual(self.client.post(url, {"action": "refresh_branches"}).status_code, 403)
