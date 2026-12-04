from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from unittest import skipUnless

from django.db import close_old_connections, connection, connections
from django.test import Client, TestCase, TransactionTestCase, override_settings
from django.utils import timezone

from operations.models import RateLimitBucket
from registry.models import Participant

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

    def test_simultaneous_requests_cannot_exceed_pair_budget(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            statuses = list(pool.map(self.attempt, range(NETWORK_ACCOUNT_LIMIT + 4)))
        self.assertEqual(statuses.count(400), NETWORK_ACCOUNT_LIMIT)
        self.assertEqual(statuses.count(429), 4)
