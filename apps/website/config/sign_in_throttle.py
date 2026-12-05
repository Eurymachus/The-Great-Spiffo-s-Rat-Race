"""Rate limit password authentication before Django checks credentials."""

import math
from ipaddress import ip_address, ip_network
from urllib.parse import urlencode

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from django.template.response import TemplateResponse
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from operations.runtime_state import rate_limit_exceeded, rate_limit_retry_at
from registry.turnstile import turnstile_site_key

from .ip_preview import trusted_preview_address
from .sign_in_challenge import SIGN_IN_VIEWS, TURNSTILE_ACTION


WINDOW_SECONDS = 15 * 60
NETWORK_LIMIT = 30
NETWORK_ACCOUNT_LIMIT = 8
MESSAGE = "Too many sign-in attempts. Please wait and try again."
CHALLENGE_MESSAGE = "Complete the security check to continue signing in."


def client_network(request):
    address = trusted_preview_address(request)
    if address is None:
        # Behind the origin proxy, ASGI's remote address may already have been
        # derived from forwarded headers. Use a separate fail-closed bucket.
        if settings.SECURE_PROXY_SSL_HEADER or settings.TRUST_CLOUDFLARE_CONNECTING_IP:
            return "unverified-ingress"
        address = request.META.get("REMOTE_ADDR", "")
    try:
        ip = ip_address(address)
    except ValueError:
        return "unverified-ingress"
    if ip.version == 6 and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    return str(ip) if ip.version == 4 else str(ip_network((ip, 64), strict=False))


class SignInThrottleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if getattr(request, "sign_in_challenge_required", False):
            return self.challenge_response(request)
        return response

    def challenge_response(self, request, *, status=403):
        view = request.resolver_match.view_name
        next_url = request.POST.get("next") or request.GET.get("next", "")
        if not url_has_allowed_host_and_scheme(next_url, {request.get_host()}, require_https=request.is_secure()):
            next_url = ""
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            query = urlencode({"human_check": "1", "next": next_url})
            response = JsonResponse({
                "signed_in": False, "error": CHALLENGE_MESSAGE,
                "challenge_url": f"{reverse(view)}?{query}",
            }, status=403)
        else:
            response = render(request, "sign_in_challenge.html", {
                "challenge_message": CHALLENGE_MESSAGE,
                "sign_in_view": view,
                "next_url": next_url,
                "email": request.POST.get("username", "")[:320],
                "site_key": turnstile_site_key(),
                "action": TURNSTILE_ACTION,
            }, status=status)
        response["Cache-Control"] = "private, no-store"
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        view = request.resolver_match.view_name
        if view in SIGN_IN_VIEWS and request.GET.get("human_check") == "1":
            if request.method == "GET" or (request.method == "POST" and not request.POST.get("password")):
                return self.challenge_response(request, status=200)
        if request.method != "POST" or view not in SIGN_IN_VIEWS:
            return None
        if view == "registry:login" and request.user.is_authenticated:
            return None

        network = client_network(request)
        account = request.POST.get("username", "")[:320].strip().casefold()
        limits = [("sign-in-network", network, NETWORK_LIMIT)]
        if account:
            limits.append(("sign-in-network-account", f"{network}|{account}", NETWORK_ACCOUNT_LIMIT))
        for scope, identifier, limit in limits:
            if rate_limit_exceeded(scope, identifier, limit, WINDOW_SECONDS):
                request.account_audit_outcome = "rate-limited"
                until = rate_limit_retry_at(scope, identifier, limit, WINDOW_SECONDS)
                delay = max(1, math.ceil((until - timezone.now()).total_seconds())) if until else 1
                if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                    response = JsonResponse({"signed_in": False, "error": MESSAGE}, status=429)
                else:
                    response = TemplateResponse(request, "sign_in_throttled.html", {
                        "sign_in_message": MESSAGE,
                        "sign_in_view": view,
                    }, status=429)
                response["Retry-After"] = str(delay)
                response["Cache-Control"] = "private, no-store"
                return response
        return None
