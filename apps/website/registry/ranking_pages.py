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
