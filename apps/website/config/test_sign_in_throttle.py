from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from html import escape
from io import BytesIO
from unittest import skipUnless
from unittest.mock import patch

from django.db import close_old_connections, connection, connections
from django.test import Client, TestCase, TransactionTestCase, override_settings
from django.utils import timezone

from operations.models import RateLimitBucket
from operations.runtime_state import rate_limit_attempts
from registry.models import Participant
from registry.turnstile import validate_turnstile

from .sign_in_challenge import FAILURE_SCOPE, TURNSTILE_ACTION
from .sign_in_throttle import MESSAGE, NETWORK_ACCOUNT_LIMIT, NETWORK_LIMIT


TOKEN = "a" * 64


def ingress(ip):
    return {"HTTP_CF_CONNECTING_IP": ip, "HTTP_X_RATRACE_PREVIEW_INGRESS": TOKEN}


def attempt(client, account, source=None, password="invalid-password", route="/login/"):
    return client.post(route, {"username": account, "password": password},
                       HTTP_X_REQUESTED_WITH="XMLHttpRequest", **(source or {}))


@override_settings(
    SITE_MAINTENANCE_MODE=False,
    RUNTIME_STATE_BACKEND="database",
    TRUST_CLOUDFLARE_CONNECTING_IP=True,
    IP_PREVIEW_EDGE_TOKEN=TOKEN,
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
)
@patch("config.sign_in_challenge.FAILURE_LIMIT", 100)
class SignInThrottleTests(TestCase):
    def test_pair_limit_is_generic_for_known_and_unknown_accounts(self):
        Participant.objects.create_user("racer@example.invalid", "Racer", "strong-password",
                                        is_active=True, status=Participant.Status.VERIFIED)
        for account in ("racer@example.invalid", "unknown@example.invalid"):
            for _ in range(NETWORK_ACCOUNT_LIMIT):
                self.assertEqual(attempt(self.client, account, ingress("1.1.1.1")).status_code, 400)
            response = attempt(Client(), account.upper(), ingress("1.1.1.1"))
            self.assertEqual(response.status_code, 429)
            self.assertEqual(response.json(), {"signed_in": False, "error": MESSAGE})
            self.assertEqual(response["Cache-Control"], "private, no-store")
            self.assertTrue(0 < int(response["Retry-After"]) <= 900)
        other_network = attempt(Client(), "racer@example.invalid", ingress("8.8.8.8"), "strong-password")
        self.assertTrue(other_network.json()["signed_in"])

    def test_network_limit_counts_rotated_accounts_and_ipv6_hosts(self):
        for i in range(NETWORK_LIMIT):
            with self.subTest(attempt=i):
                response = attempt(Client(), f"unknown{i}@example.invalid", ingress(f"2606:4700:4700::{i + 1}"))
                self.assertEqual(response.status_code, 400)
        self.assertEqual(attempt(Client(), "another@example.invalid",
                                 ingress("2606:4700:4700::f")).status_code, 429)

    def test_cooldown_does_not_extend_and_legitimate_login_recovers(self):
        Participant.objects.create_user("racer@example.invalid", "Racer", "strong-password",
                                        is_active=True, status=Participant.Status.VERIFIED)
        source = ingress("1.1.1.1")
        for _ in range(NETWORK_ACCOUNT_LIMIT):
            attempt(self.client, "racer@example.invalid", source)
        bucket = RateLimitBucket.objects.get(key__startswith="sign-in-network-account:")
        for _ in range(2):
            self.assertEqual(attempt(self.client, "racer@example.invalid", source).status_code, 429)
        bucket.refresh_from_db()
        expiry = bucket.expires_at
        self.assertEqual(attempt(self.client, "racer@example.invalid", source).status_code, 429)
        bucket.refresh_from_db()
        self.assertEqual(bucket.expires_at, expiry)
        RateLimitBucket.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        self.assertTrue(attempt(self.client, "racer@example.invalid", source, "strong-password").json()["signed_in"])

    def test_admin_and_participant_auth_share_budgets_and_recovery_stays_open(self):
        source = ingress("1.1.1.1")
        for _ in range(NETWORK_ACCOUNT_LIMIT):
            self.assertEqual(attempt(self.client, "staff@example.invalid", source).status_code, 400)
        blocked = self.client.post("/admin/login/", {"username": "staff@example.invalid", "password": "wrong"}, **source)
        self.assertContains(blocked, MESSAGE, status_code=429)
        self.assertContains(blocked, 'href="/password-reset/"', status_code=429)
        self.assertEqual(self.client.get("/password-reset/").status_code, 200)

    def test_forged_headers_and_remote_addresses_do_not_evade_unverified_budget(self):
        for i in range(NETWORK_ACCOUNT_LIMIT):
            source = {"HTTP_CF_CONNECTING_IP": f"8.8.8.{i + 1}", "HTTP_X_FORWARDED_FOR": f"1.1.1.{i + 1}",
                      "HTTP_X_RATRACE_PREVIEW_INGRESS": "invalid", "REMOTE_ADDR": f"1.1.1.{i + 1}"}
            self.assertEqual(attempt(self.client, "target@example.invalid", source).status_code, 400)
        self.assertEqual(attempt(self.client, "target@example.invalid", {"REMOTE_ADDR": "8.8.8.8"}).status_code, 429)
        self.assertEqual(attempt(self.client, "target@example.invalid", ingress("1.1.1.1")).status_code, 400)


@skipUnless(connection.vendor == "postgresql", "Requires isolated PostgreSQL")
@override_settings(SITE_MAINTENANCE_MODE=False, RUNTIME_STATE_BACKEND="database",
                   PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class ConcurrentSignInThrottleTests(TransactionTestCase):
    @staticmethod
    def attempt(_):
        close_old_connections()
        try:
            return attempt(Client(), "unknown@example.invalid").status_code
        finally:
            connections.close_all()

    @patch("config.sign_in_challenge.FAILURE_LIMIT", 100)
    def test_simultaneous_requests_cannot_exceed_pair_budget(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            statuses = list(pool.map(self.attempt, range(NETWORK_ACCOUNT_LIMIT + 4)))
        self.assertEqual(statuses.count(400), NETWORK_ACCOUNT_LIMIT)
        self.assertEqual(statuses.count(429), 4)

    def test_only_three_concurrent_attempts_can_check_password_without_proof(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            statuses = list(pool.map(self.attempt, range(8)))
        self.assertEqual(statuses.count(400), 2)
        self.assertEqual(statuses.count(403), 6)
        self.assertEqual(rate_limit_attempts(FAILURE_SCOPE, "unknown@example.invalid"), 3)


@override_settings(
    SITE_MAINTENANCE_MODE=False, RUNTIME_STATE_BACKEND="database",
    TRUST_CLOUDFLARE_CONNECTING_IP=True, IP_PREVIEW_EDGE_TOKEN=TOKEN,
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
)
class SignInChallengeTests(TestCase):
    account = "racer@example.invalid"

    def setUp(self):
        self.user = Participant.objects.create_superuser(self.account, "Racer", "strong-password")

    def fail_three_times(self, account):
        for i, route in enumerate(("/login/", "/admin/login/", "/login/"), start=1):
            response = attempt(Client(), account.upper() if i == 2 else account, ingress(f"8.8.8.{i}"), route=route)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["challenge_url"], "/login/?human_check=1&next=")

    @patch("config.sign_in_throttle.turnstile_site_key", return_value="test-site-key")
    @patch("config.sign_in_challenge.validate_turnstile", side_effect=lambda token, *args, **kwargs: token == "valid")
    def test_cross_network_admin_and_participant_and_success_reset(self, verify, site_key):
        self.fail_three_times(self.account)
        self.assertEqual(rate_limit_attempts(FAILURE_SCOPE, self.account), 3)
        direct = Client().post("/admin/login/", {"username": self.account, "password": "strong-password"})
        self.assertContains(direct, 'data-action="password_sign_in"', status_code=403)
        self.assertEqual(direct["Cache-Control"], "private, no-store")
        self.assertContains(Client().get("/login/?human_check=1"), "test-site-key")
        challenged = Client().post("/admin/login/", {
            "username": self.account, "password": "strong-password", "cf-turnstile-response": "valid",
        }, **ingress("8.8.4.4"))
        self.assertEqual(challenged.status_code, 302)
        verify.assert_called_with("valid", "8.8.4.4", action=TURNSTILE_ACTION, hostname="testserver")
        self.assertEqual(rate_limit_attempts(FAILURE_SCOPE, self.account), 0)

    @patch("config.sign_in_challenge.validate_turnstile", return_value=True)
    def test_replay_is_rejected_even_if_provider_accepts_it_twice(self, verify):
        self.fail_three_times(self.account)
        data = {"username": self.account, "password": "wrong", "cf-turnstile-response": "valid"}
        self.assertEqual(Client().post("/login/", data).status_code, 403)
        self.assertEqual(rate_limit_attempts(FAILURE_SCOPE, self.account), 4)
        data["password"] = "strong-password"
        self.assertEqual(Client().post("/login/", data).status_code, 403)
        self.assertEqual(rate_limit_attempts(FAILURE_SCOPE, self.account), 4)

    @patch("config.sign_in_throttle.turnstile_site_key", return_value="test-site-key")
    @patch("config.sign_in_challenge.validate_turnstile", side_effect=lambda token, *args, **kwargs: token.startswith("valid-"))
    def test_challenge_retains_email_but_never_password(self, verify, site_key):
        for route in ("/login/", "/admin/login/"):
            account = f"{route.strip('/').replace('/', '-')}@example.invalid"
            password = "never-echo-this-password"
            data = {"username": account, "password": password}
            client = Client()
            for _ in range(3):
                response = client.post(route, data)
            self.assertContains(response, f'value="{account}"', status_code=403)
            self.assertNotContains(response, password, status_code=403)
            for token in ("expired", f"valid-{account}"):
                response = client.post(route, {**data, "cf-turnstile-response": token})
                self.assertContains(response, f'value="{account}"', status_code=403)
                self.assertNotContains(response, password, status_code=403)
            self.assertEqual(rate_limit_attempts(FAILURE_SCOPE, account), 4)

        email = 'test" onclick="unexpected'
        response = Client().post("/login/?human_check=1", {"username": email, "password": ""})
        self.assertContains(response, f'value="{escape(email, quote=True)}"')
        self.assertEqual(rate_limit_attempts(FAILURE_SCOPE, email), 0)

    def test_unknown_account_expiry_and_invalid_form_are_generic(self):
        account = "unknown@example.invalid"
        self.fail_three_times(account)
        self.assertEqual(attempt(Client(), account).status_code, 403)
        self.assertEqual(attempt(Client(), "not-an-email").status_code, 400)
        self.assertEqual(rate_limit_attempts(FAILURE_SCOPE, "not-an-email"), 0)
        RateLimitBucket.objects.filter(key__startswith=FAILURE_SCOPE).update(
            expires_at=timezone.now() - timedelta(seconds=1),
        )
        self.assertEqual(attempt(Client(), account).status_code, 400)
        self.assertEqual(rate_limit_attempts(FAILURE_SCOPE, account), 1)

    def test_csrf_rejection_does_not_check_or_count_password(self):
        response = attempt(Client(enforce_csrf_checks=True), self.account)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(rate_limit_attempts(FAILURE_SCOPE, self.account), 0)

    def test_legacy_session_and_correct_password_on_disabled_account(self):
        client = Client()
        client.force_login(self.user, backend="django.contrib.auth.backends.ModelBackend")
        self.assertTrue(client.get("/login/").wsgi_request.user.is_authenticated)
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        self.assertEqual(attempt(Client(), self.account, password="strong-password").status_code, 400)
        self.assertEqual(rate_limit_attempts(FAILURE_SCOPE, self.account), 0)

    @patch("registry.turnstile.urlopen")
    def test_siteverify_checks_action_hostname_and_provider_rejection(self, urlopen):
        for payload, expected in (
            (b'{"success": true, "action": "password_sign_in", "hostname": "testserver"}', True),
            (b'{"success": true, "action": "register", "hostname": "testserver"}', False),
            (b'{"success": true, "action": "password_sign_in", "hostname": "other.example"}', False),
            (b'{"success": false, "error-codes": ["timeout-or-duplicate"]}', False),
        ):
            urlopen.return_value = BytesIO(payload)
            self.assertEqual(validate_turnstile("token", None, action=TURNSTILE_ACTION, hostname="testserver"),
                             expected)
