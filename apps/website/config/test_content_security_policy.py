import re

from django.test import TestCase, modify_settings


@modify_settings(MIDDLEWARE={"prepend": "config.middleware.ContentSecurityPolicyMiddleware"})
class ContentSecurityPolicyTests(TestCase):
    def test_public_html_authorizes_only_the_rendered_bootstrap_and_expected_origins(self):
        nonces = []
        for path in ("/", "/signup/", "/login/", "/resend/"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200)
            policy = response["Content-Security-Policy"]
            nonce = re.search(r"'nonce-([A-Za-z0-9_-]+)'", policy).group(1)
            self.assertContains(response, f'<script nonce="{nonce}">')
            self.assertIn(f"script-src 'self' 'nonce-{nonce}' https://challenges.cloudflare.com", policy)
            self.assertIn("frame-src https://challenges.cloudflare.com", policy)
            self.assertIn("object-src 'none'", policy)
            self.assertIn("base-uri 'none'", policy)
            self.assertNotIn("unsafe-inline", policy)
            nonces.append(nonce)
        self.assertEqual(len(set(nonces)), len(nonces))

    def test_admin_retains_existing_scripts_and_embeds(self):
        response = self.client.get("/admin/login/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Security-Policy"], "object-src 'none'; base-uri 'none'")
