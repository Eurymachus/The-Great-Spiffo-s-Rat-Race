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


RETIRED_RANKING_PATHS = {
    "leaderboard": ("rr2", "standard", "leaderboard"),
    "hall-of-fame": ("rr2", "standard", "hall-of-fame"),
    "halloffame": ("rr2", "standard", "hall-of-fame"),
    "legacyleaderboard": ("rr1", "standard", "leaderboard"),
    "legacyhalloffame": ("rr1", "standard", "hall-of-fame"),
}


def ranking_context(request, run=None):
    board = request.GET.get("board", "")
    edition, _, mode = board.partition("/")
    if mode not in RANKING_MODES.get(edition, {}):
        edition, mode = "rr2", "standard"
        if run and run.challenge_mode:
            mode = next((slug for slug, (_, key) in RANKING_MODES["rr2"].items()
                         if key == run.challenge_mode.key), "standard")
    url = reverse("registry:mode_rankings", args=(edition, mode))
    return {
        "ranking_query": f"?board={edition}/{mode}",
        "ranking_url": url,
        "ranking_label": f"{RANKING_EDITIONS[edition]} {RANKING_MODES[edition][mode][0]}",
        "ranking_ancestors": (
            {"label": "Home", "url": reverse("registry:home")},
            {"label": RANKING_EDITIONS[edition], "url": ""},
            {"label": RANKING_MODES[edition][mode][0], "url": url},
        ),
    }
