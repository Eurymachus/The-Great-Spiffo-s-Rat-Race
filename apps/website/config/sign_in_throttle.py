"""Rate limit password authentication before Django checks credentials."""

import math
from ipaddress import ip_address, ip_network

from django.conf import settings
from django.http import JsonResponse
from django.template.response import TemplateResponse
from django.utils import timezone

from operations.runtime_state import rate_limit_exceeded, rate_limit_retry_at

from .ip_preview import trusted_preview_address


WINDOW_SECONDS = 15 * 60
NETWORK_LIMIT = 30
NETWORK_ACCOUNT_LIMIT = 8
MESSAGE = "Too many sign-in attempts. Please wait and try again."
SIGN_IN_VIEWS = {"registry:login", "admin:login"}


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
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        view = request.resolver_match.view_name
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
