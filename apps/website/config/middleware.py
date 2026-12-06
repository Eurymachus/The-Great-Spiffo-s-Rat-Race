from secrets import token_urlsafe

from django.conf import settings
from django.http.request import split_domain_port
from django.template.response import TemplateResponse
from django.urls import reverse
from .ip_preview import matches_preview_address, trusted_preview_address
from .release_controls import MESSAGES, current_state, enabled, model_available, route_control


class ContentSecurityPolicyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.csp_nonce = token_urlsafe(24)
        response = self.get_response(request)
        if response.get("Content-Type", "").split(";", 1)[0] != "text/html":
            return response

        policy = ["object-src 'none'", "base-uri 'none'"]
        match = getattr(request, "resolver_match", None)
        if not match or match.namespace != "admin":
            turnstile = "https://challenges.cloudflare.com"
            policy.extend((
                f"script-src 'self' 'nonce-{request.csp_nonce}' {turnstile}",
                f"frame-src {turnstile}",
            ))
        response.setdefault("Content-Security-Policy", "; ".join(policy))
        return response


class ReleaseControlMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        user = getattr(request, "user", None)
        if user and user.is_authenticated and user.is_superuser:
            response["Cache-Control"] = "private, no-store"
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        match = request.resolver_match
        control = route_control(match, request.method)
        model_admin = getattr(view_func, "model_admin", None)
        if model_admin and not model_available(model_admin.model._meta.label_lower, request.user):
            control = "rr2"
        # Autocomplete uses one generic admin URL for every model.
        if match.view_name == "admin:autocomplete":
            label = f"{request.GET.get('app_label', '')}.{request.GET.get('model_name', '')}"
            if not model_available(label, request.user):
                control = "rr2"
        if control and not enabled(control, request.user):
            response = TemplateResponse(request, "release_closed.html", {
                "release_message": MESSAGES[control],
            }, status=403)
            response["Cache-Control"] = "no-store"
            return response
        return None


class MaintenanceModeMiddleware:
    """Hold public pages while retaining authenticated admin and health access."""

    health_paths = frozenset({"/health/live/", "/health/ready/"})
    local_hosts = frozenset({"localhost", "127.0.0.1", "[::1]"})

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host, _ = split_domain_port(request.get_host().lower())
        if request.path != "/admin" and not request.path.startswith("/admin/"):
            address = trusted_preview_address(request)
            if address:
                state = current_state()
                if state.get("ip_preview_enabled") and matches_preview_address(
                    address, state.get("ip_preview_addresses", "")
                ):
                    request.user._ip_release_preview = True
                    response = self.respond(request, host)
                    response["Cache-Control"] = "private, no-store"
                    return response
        return self.respond(request, host)

    def respond(self, request, host):
        if (
            request.path in self.health_paths
            or (request.method in {"GET", "HEAD"} and request.path in {reverse("registry:privacy"), reverse("registry:about")})
            or host in self.local_hosts
            # Django admin still enforces login, permissions and CSRF downstream.
            or request.path == "/admin"
            or request.path.startswith("/admin/")
            or not enabled("construction", getattr(request, "user", None))
        ):
            return self.get_response(request)

        public_homepage = request.path == "/" and request.method in {"GET", "HEAD"}
        response = TemplateResponse(
            None,
            "maintenance.html",
            status=200 if public_homepage else 503,
        )
        if not public_homepage:
            response["Retry-After"] = "3600"
        response["Cache-Control"] = "no-store, max-age=0"
        return response.render()


class DevelopmentNoStoreMiddleware:
    """Prevent browser caching from obscuring local frontend changes."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if settings.DEBUG:
            response["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
            response["Pragma"] = "no-cache"
            response["Expires"] = "0"
        return response
