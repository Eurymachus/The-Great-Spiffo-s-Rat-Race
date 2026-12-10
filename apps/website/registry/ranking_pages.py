from urllib.parse import parse_qs, urlencode, urlsplit

from django.urls import reverse
from config.release_controls import enabled


RANKING_MODES = {
    "rr2": {
        "standard": ("Standard", "TGSRR"),
        "cdda": ("CDDA", "TGSRR_CDDA"),
        "sprinters": ("Sprinters", "TGSRR_Sprinters"),
    },
    "rr1": {"standard": ("Standard", None)},
}
RANKING_EDITIONS = {"rr2": "Rat Race 2.0", "rr1": "Rat Race 1.0"}

RANKING_TABS = {"leaderboard": "leaderboard", "hall-of-fame": "Hall of Fame"}
RANKING_SORTS = {"rank", "participant", "survivor", "progress", "outposts", "kills", "skills", "day", "verified"}


def ranking_origin(request):
    """Rebuild a board return URL from an exact known path and bounded state."""
    origin = request.GET.get("board", "")
    if not origin or len(origin) > 512:
        return None
    try:
        parts = urlsplit(origin)
    except ValueError:
        return None
    if parts.scheme or parts.netloc or parts.fragment not in {"", *RANKING_TABS}:
        return None
    for edition, modes in RANKING_MODES.items():
        for mode, (label, _) in modes.items():
            path = reverse("registry:mode_rankings", args=(edition, mode))
            if parts.path != path:
                continue
            if not enabled("rr2" if edition == "rr2" else "rr1_submissions", request.user):
                return None
            state = {}
            for key, values in parse_qs(parts.query).items():
                if len(values) != 1:
                    continue
                value = values[0]
                if (key == "sort" and value in RANKING_SORTS
                    or key == "direction" and value in {"ascending", "descending"}
                    or key == "size" and value in {"10", "20", "50", "100", "all"}
                    or key in {"page", "y", "x"} and value.isascii() and value.isdigit() and len(value) <= 6):
                    state[key] = value
            tab = parts.fragment or "leaderboard"
            url = path + (f"?{urlencode(state)}" if state else "") + f"#{tab}"
            return {"url": url, "label": f"Back to {label} {RANKING_TABS[tab]}", "query": urlencode({"board": url})}
    return None


def run_board(run):
    if run.challenge_mode_id:
        for slug, (label, key) in RANKING_MODES["rr2"].items():
            if run.challenge_mode.key == key:
                return {
                    "url": reverse("registry:mode_rankings", args=("rr2", slug)),
                    "label": f"View {label} leaderboard",
                    "mode": label,
                }
    return None


def ranking_menu(user, active_path):
    return [
        {
            "label": RANKING_EDITIONS[edition],
            "links": [
                {"label": label, "url": url, "current": url == active_path}
                for mode, (label, _) in modes.items()
                for url in [reverse("registry:mode_rankings", args=(edition, mode))]
            ],
        }
        for edition, modes in RANKING_MODES.items()
        if enabled("rr2" if edition == "rr2" else "rr1_submissions", user)
    ]
