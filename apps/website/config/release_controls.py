"""Database-backed release policy shared by HTTP, presentation and workers."""
from urllib.parse import urlsplit

from django.conf import settings
from django.urls import Resolver404, resolve


CONTROLS = {
    "registration": "REGISTRATION_ENABLED",
    "workshop_submissions": "WORKSHOP_SUBMISSIONS_ENABLED",
    "rules": "RULES_ENABLED",
    "rr1_submissions": "RR1_SUBMISSIONS_ENABLED",
    "rr2": "RR2_ENABLED",
    "youtube_connect": "YOUTUBE_CONNECT_ENABLED",
}
PREVIEW_FIELDS = tuple(f"{control}_admin_preview" for control in ("construction", *CONTROLS))

MESSAGES = {
    "youtube_connect": "YouTube connection is currently unavailable.",
    "registration": "New account registration is currently closed. Existing accounts can still sign in.",
    "workshop_submissions": "New Workshop mod requests are currently closed. Published rulings remain available.",
    "rules": "Rules and Exploits are currently unavailable.",
    "rr1_submissions": "Rat Race 1.0 rankings, claims and updates are currently closed.",
    "rr2": "Rat Race 2.0 is in development and is not open yet.",
}
RR2_MODELS = frozenset({
    "registry.challengemode", "registry.challengemodealias",
    "registry.participantchallengemodelimit", "registry.challengerun",
    "registry.runsubmission", "registry.submissionaudit",
    "operations.dailyleaderboardschedule", "operations.dailyleaderboardjob",
    "operations.rundatadangerzone",
})
ROUTE_CONTROLS = {
    "registry:connect_youtube": "youtube_connect",
    "registry:youtube_callback": "youtube_connect",
    "registry:register": "registration",
    "registry:validate_registration_field": "registration",
    "registry:workshop_mod_lookup": "workshop_submissions",
    "registry:claim_legacy_run": "rr1_submissions",
    "registry:submit_legacy_run": "rr1_submissions",
    "registry:submit_run": "rr2",
    "registry:update_run_submission_evidence": "rr2",
    "registry:deactivate_run": "rr2",
    "registry:public_run_detail": "rr2",
    "registry:leaderboard": "rr2",
    "registry:exploits": "rules",
}


def parse_release_control(value, *, name):
    value = str(value).strip().lower()
    if value in {"1", "true", "yes", "on"}:
        return True
    if value in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{name} must be true or false.")


def environment_state():
    # Bootstrap only: saving an admin record makes the database authoritative.
    return {"construction": settings.SITE_MAINTENANCE_MODE is True,
            **{key: getattr(settings, name, False) is True for key, name in CONTROLS.items()}}


def current_state():
    from administration.models import ReleaseConfiguration
    from django.db.utils import OperationalError, ProgrammingError

    try:
        record = ReleaseConfiguration.objects.filter(pk=1).values(
            "construction", *CONTROLS, *PREVIEW_FIELDS, "ip_preview_enabled", "ip_preview_addresses"
        ).first()
    except (OperationalError, ProgrammingError):
        # An unavailable database must never open public access.
        return {"construction": True, **dict.fromkeys(CONTROLS, False)}
    return record if record is not None else environment_state()


def admin_preview(control, user=None, state=None):
    if not (user and (getattr(user, "_ip_release_preview", False)
                      or (user.is_authenticated and user.is_active and user.is_superuser))):
        return False
    state = current_state() if state is None else state
    closed = state[control] if control == "construction" else not state[control]
    return closed and state.get(f"{control}_admin_preview", False) is True


def enabled(control, user=None):
    state = current_state()
    if control == "construction":
        return state[control] is True and not admin_preview(control, user, state)
    return state[control] is True or admin_preview(control, user, state)


def release_state(user=None):
    state = current_state()
    return {control: state[control] or admin_preview(control, user, state) for control in CONTROLS}


def model_available(label, user=None):
    return enabled("rr2", user) or label.lower() not in RR2_MODELS


def route_control(match, method="GET"):
    if match.view_name == "registry:mode_rankings":
        return {"rr1": "rr1_submissions", "rr2": "rr2"}.get(match.kwargs.get("edition"))
    if match.view_name == "registry:page":
        page_path = match.kwargs.get("page_path", "").strip("/")
        if page_path == "rules":
            return "rules"
        if page_path in {"legacyleaderboard", "legacyhalloffame"}:
            return "rr1_submissions"
    if match.view_name == "registry:legacy_page" and match.kwargs.get("slug") in {
        "legacy-leaderboard", "legacy-hall-of-fame"
    }:
        return "rr1_submissions"
    if match.view_name == "registry:mods" and method not in {"GET", "HEAD", "OPTIONS"}:
        return "workshop_submissions"
    if match.namespace == "admin":
        for label in RR2_MODELS:
            if (match.url_name or "").startswith(label.replace(".", "_") + "_"):
                return "rr2"
    return ROUTE_CONTROLS.get(match.view_name)


def destination_available(destination, user=None):
    """Filter known internal feature links without editing managed content."""
    parts = urlsplit(destination or "")
    if parts.netloc and parts.netloc != urlsplit(settings.SITE_PUBLIC_URL).netloc:
        return True
    if not parts.path.startswith("/"):
        return True
    try:
        match = resolve(parts.path)
    except Resolver404:
        return True
    control = route_control(match)
    if control:
        return enabled(control, user)
    if match.view_name == "registry:page" or match.func.__name__ == "media_page":
        controls = release_state(user)
        closed = [name for name in ("rr2", "rules") if not controls[name]]
        if not closed:
            return True
        from pages.models import Page

        return not Page.objects.filter(public_path=parts.path.strip("/"), required_release__in=closed).exists()
    return True
