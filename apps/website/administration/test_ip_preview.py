from django.core.exceptions import ValidationError
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from config.ip_preview import normalize_addresses

from pages.models import NavigationItem, Page
from registry.models import Participant

from .models import ReleaseConfiguration


TOKEN = "a" * 64


@override_settings(
    ALLOWED_HOSTS=["tgsrr.com"],
    IP_PREVIEW_EDGE_TOKEN=TOKEN,
    TRUST_CLOUDFLARE_CONNECTING_IP=True,
)
class IPPreviewTests(TestCase):
    def setUp(self):
        self.controls = ReleaseConfiguration.objects.create(
            construction=True,
            construction_admin_preview=True,
            registration_admin_preview=True,
            ip_preview_enabled=True,
            ip_preview_addresses="1.1.1.1\n2606:4700:4700::1111",
        )
        self.headers = {
            "HTTP_HOST": "tgsrr.com",
            "HTTP_CF_CONNECTING_IP": "1.1.1.1",
            "HTTP_X_RATRACE_PREVIEW_INGRESS": TOKEN,
        }

    def test_matching_anonymous_addresses_get_signup_age_gate_without_account(self):
        for ip in ("1.1.1.1", "2606:4700:4700:0:0:0:0:1111"):
            with self.subTest(ip=ip):
                response = self.client.get(reverse("registry:register"), **{
                    **self.headers, "HTTP_CF_CONNECTING_IP": ip,
                })
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context["show_age_gate"])
                self.assertContains(response, "Admin preview: release closed")
                self.assertEqual(response["Cache-Control"], "private, no-store")
        self.assertFalse(Participant.objects.exists())

    def test_preview_age_gate_posts_and_then_renders_signup_form(self):
        response = self.client.post("/signup/", {
            "age_gate_submission": "1",
            "date_of_birth": "1980-01-02",
        }, **self.headers, follow=True)
        self.assertEqual(response.redirect_chain, [("/signup/", 302)])
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="email"')
        self.assertContains(response, "data-validation-url")
        response = self.client.post(reverse("registry:validate_registration_field"), {
            "field": "nickname", "value": "Preview Racer",
        }, **self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["valid"])
        self.assertFalse(Participant.objects.exists())

    def test_ipv6_subnet_matches_rotating_addresses_but_still_requires_ingress_and_gates(self):
        self.controls.ip_preview_addresses = "2606:4700:4700:101::/64"
        self.controls.save()
        for ip, proof, expected in (
            ("2606:4700:4700:101::1", TOKEN, 200),
            ("2606:4700:4700:101:dead:beef:feed:cafe", TOKEN, 200),
            ("2606:4700:4700:102::1", TOKEN, 503),
            ("2606:4700:4700:101::1", "", 503),
            ("2606:4700:4700:101::1", "b" * 64, 503),
        ):
            with self.subTest(ip=ip, expected=expected):
                response = self.client.get("/signup/", **{
                    **self.headers,
                    "HTTP_CF_CONNECTING_IP": ip,
                    "HTTP_X_RATRACE_PREVIEW_INGRESS": proof,
                })
                self.assertEqual(response.status_code, expected)
                self.assertFalse(response.wsgi_request.user.is_authenticated)
        self.controls.registration_admin_preview = False
        self.controls.save()
        self.assertEqual(self.client.get("/signup/", **{
            **self.headers, "HTTP_CF_CONNECTING_IP": "2606:4700:4700:101::1",
        }).status_code, 403)

    def test_network_validation_preserves_exact_public_addresses(self):
        self.assertEqual(
            normalize_addresses("1.1.1.1\n2606:4700::0111\n2606:4700:4700:0101::/64"),
            "1.1.1.1\n2606:4700::111\n2606:4700:4700:101::/64",
        )
        for entry in (
            "2606:4700:4700:101::/63", "2606:4700:4700:101::/65",
            "2606:4700:4700:101::1/64", "2606:4700:4700:101::/064",
            "2001:db8::/64", "fc00::/64", "ff00::/64", "1.1.1.0/24", "bad/64",
        ):
            with self.subTest(entry=entry), self.assertRaises(ValidationError):
                normalize_addresses(entry)

    def test_spoof_nonmatching_and_missing_edge_configuration_fail_closed(self):
        for address, token in (
            ("1.1.1.1", ""), ("1.1.1.1", "b" * 64), ("8.8.8.8", TOKEN),
            ("1.1.1.1, 8.8.8.8", TOKEN), ("", TOKEN),
        ):
            with self.subTest(address=address, token_present=bool(token)):
                response = self.client.get(reverse("registry:register"), **{
                    **self.headers,
                    "HTTP_CF_CONNECTING_IP": address,
                    "HTTP_X_RATRACE_PREVIEW_INGRESS": token,
                    "HTTP_X_FORWARDED_FOR": "1.1.1.1",
                    "REMOTE_ADDR": "127.0.0.1",
                })
                self.assertEqual(response.status_code, 503)
                self.assertIn("no-store", response["Cache-Control"])
        for settings in ({"IP_PREVIEW_EDGE_TOKEN": ""}, {"TRUST_CLOUDFLARE_CONNECTING_IP": False}):
            with override_settings(**settings):
                self.assertEqual(self.client.get(reverse("registry:register"), **self.headers).status_code, 503)

    def test_off_switch_empty_list_and_independent_feature_flags(self):
        self.controls.ip_preview_addresses = ""
        self.controls.save()
        self.assertEqual(self.client.get("/signup/", **self.headers).status_code, 503)
        self.controls.ip_preview_addresses = "1.1.1.1"
        self.controls.ip_preview_enabled = False
        self.controls.save()
        self.assertEqual(self.client.get("/signup/", **self.headers).status_code, 503)
        self.controls.ip_preview_enabled = True
        self.controls.registration_admin_preview = False
        self.controls.save()
        self.assertEqual(self.client.get("/signup/", **self.headers).status_code, 403)
        self.controls.construction_admin_preview = False
        self.controls.registration_admin_preview = True
        self.controls.save()
        self.assertEqual(self.client.get("/signup/", **self.headers).status_code, 503)

    def test_preview_keeps_admin_login_account_ownership_and_csrf(self):
        self.controls.rr2_admin_preview = True
        self.controls.save()
        self.assertRedirects(self.client.get("/admin/", **self.headers),
                             "/admin/login/?next=/admin/", fetch_redirect_response=False)
        self.assertRedirects(self.client.get("/account/submit/", **self.headers),
                             "/login/?next=/account/submit/", fetch_redirect_response=False)
        self.assertEqual(self.client.get("/rules/", **self.headers).status_code, 403)
        self.assertEqual(Client(enforce_csrf_checks=True).post("/signup/", **self.headers).status_code, 403)
        self.assertFalse(Participant.objects.exists())

    def test_rr1_rankings_follow_claims_and_updates_including_ip_preview(self):
        routes = ("/legacyleaderboard/", "/legacyhalloffame/")
        slugs = ("legacy-leaderboard", "legacy-hall-of-fame")
        aliases = tuple(f"/pages/{slug}/" for slug in slugs)
        for route, slug in zip(routes, slugs):
            page, _ = Page.objects.update_or_create(
                slug=slug,
                defaults={"title": "Rat Race 1.0 ranking", "public_path": route.strip("/"),
                          "is_published": True},
            )
            NavigationItem.objects.get_or_create(page=page, label="Rat Race 1.0 ranking")
        for route in (*routes, *aliases):
            with self.subTest(route=route):
                self.assertEqual(self.client.get(route, **self.headers).status_code, 403)
        homepage = self.client.get("/", **self.headers)
        for route in routes:
            self.assertNotContains(homepage, f'href="{route}"')
        self.controls.rr1_submissions_admin_preview = True
        self.controls.save(update_fields=["rr1_submissions_admin_preview"])
        homepage = self.client.get("/", **self.headers)
        for route, alias in zip(routes, aliases):
            self.assertContains(self.client.get(route, **self.headers), "Admin preview: release closed")
            self.assertContains(homepage, f'href="{route}"')
            self.assertRedirects(self.client.get(alias, **self.headers), route, status_code=301,
                                 fetch_redirect_response=False)
        self.controls.construction = False
        self.controls.rr1_submissions = True
        self.controls.save(update_fields=["construction", "rr1_submissions"])
        for route in routes:
            self.assertEqual(self.client.get(route, HTTP_HOST="tgsrr.com").status_code, 200)

    def test_admin_input_normalizes_and_rejects_invalid_or_empty_enabled_list(self):
        self.controls.ip_preview_addresses = " 1.1.1.1\n2606:4700:4700:0::1111\n1.1.1.1 "
        self.controls.full_clean()
        self.assertEqual(self.controls.ip_preview_addresses, "1.1.1.1\n2606:4700:4700::1111")
        for invalid in ("", "192.168.0.1", "fe80::1", "1.1.1.0/24", "1.1.1.1 8.8.8.8", "invalid"):
            with self.subTest(invalid=invalid):
                self.controls.ip_preview_addresses = invalid
                with self.assertRaises(ValidationError) as error:
                    self.controls.full_clean()
                self.assertIn("ip_preview_addresses", error.exception.message_dict)
