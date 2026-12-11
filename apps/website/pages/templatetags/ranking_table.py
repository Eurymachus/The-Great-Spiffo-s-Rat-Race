from django import template

from pages.ranking_config import validate_ranking_config
from registry.leaderboard import LEADERBOARD_CATEGORY_WEIGHTS, build_ranking_table
from registry.models import LegacyRun, LegacyRunClaim
from config.release_controls import enabled


register = template.Library()

ORDER_LABELS = {
    "weighted_completion": "weighted progress",
    "kills": "zombie kills",
    "outposts": "completed outposts",
    "skills": "maxed skills",
    "verified_at": "most recent approval or verification",
    "source_rank": "imported rank",
}
MODE_METRIC_COLUMNS = ("outposts", "kills", "skills", "day", "verified")


def progress_help(source):
    if source != "verified_runs":
        return (
            "Website-calculated updates weight zombie kills at 50%, completed outposts at 25%, "
            "and maxed skills at 25%. Imported records keep their recorded progress."
        )
    total = sum(LEADERBOARD_CATEGORY_WEIGHTS.values())
    weights = {
        category: f"{weight / total:.0%}"
        for category, weight in LEADERBOARD_CATEGORY_WEIGHTS.items()
    }
    return (
        f"Weighted progress combines zombie kills ({weights['kills']}), outposts ({weights['outposts']}), "
        f"and skills ({weights['skills']}). If a category is unavailable, the remaining weights "
        "are adjusted proportionally."
    )


@register.inclusion_tag("registry/includes/ranking_explanation.html", takes_context=True)
def ranking_explanation(context, tab):
    config = validate_ranking_config(tab["block"].ranking_config)
    return {
        "tab": tab,
        "config": config,
        "order_label": ORDER_LABELS[config["ordering"]],
        "sample": context.get("sample"),
        "offshoot": context.get("offshoot"),
        "legacy_updates": config["source"] != "verified_runs"
        and enabled("rr1_submissions", context["request"].user),
    }


@register.inclusion_tag("registry/blocks/ranking_table.html", takes_context=True)
def managed_ranking_table(context, block, combined=False):
    config = validate_ranking_config(block.ranking_config)
    show_inline_build = False
    if combined:
        columns = config["columns"]
        show_inline_build = config["show_build"] and "build" in columns and "survivor" in columns
        config["columns"] = [
            column for column in columns if column != "build" and column not in MODE_METRIC_COLUMNS
        ] + [
            column for column in MODE_METRIC_COLUMNS if column in columns
        ]
    request = context["request"]
    sample = context.get("sample") if combined else None
    if sample == "sample":
        count = 46 if context["tab"]["id"] == "leaderboard" else 27
        entries = [
            {
                "rank": rank, "racer": f"Sample Racer {rank:02}", "survivor": f"Sample Survivor {rank:02}",
                "completion": 100 - rank, "kills": (100 - rank) * 1000,
                "outposts_completed": 0, "outposts_total": 13,
                "maxed_skills": 0, "skills_total": 35, "in_game_day": 101 - rank,
            }
            for rank in range(1, count + 1)
        ]
    elif sample == "empty":
        entries = []
    else:
        entries = build_ranking_table(config, user=request.user)
    is_legacy_source = config["source"] in {
        "legacy_leaderboard",
        "legacy_hall_of_fame",
    }
    rr1_intake_open = is_legacy_source and enabled("rr1_submissions", request.user)
    page = context.get("managed_page")
    claim_journey_complete = False
    if request.user.is_authenticated and is_legacy_source:
        claim_journey_complete = (
            LegacyRun.objects.filter(claimed_participant=request.user).exists()
            or LegacyRunClaim.objects.filter(
                participant=request.user,
                status=LegacyRunClaim.Status.APPROVED,
            ).exists()
        )
    show_legacy_claims = (
        request.user.is_authenticated
        and rr1_intake_open
        and not claim_journey_complete
        and not sample
    )
    if show_legacy_claims:
        claims = {
            claim.run_id: claim
            for claim in LegacyRunClaim.objects.filter(participant=request.user)
        }
        has_other_link = LegacyRun.objects.filter(
            claimed_participant=request.user
        ).exists()
        has_other_open_claim = LegacyRunClaim.objects.filter(
            participant=request.user,
            status__in=(LegacyRunClaim.Status.PENDING, LegacyRunClaim.Status.APPROVED),
        ).exists()
        for entry in entries:
            legacy_run = entry["legacy_run"]
            claim = claims.get(legacy_run.pk)
            if legacy_run.identity_removed:
                entry["claim_state"] = "unavailable"
            elif legacy_run.claimed_participant_id == request.user.pk:
                entry["claim_state"] = "claimed"
            elif legacy_run.claimed_participant_id:
                entry["claim_state"] = "unavailable"
            elif claim and claim.status == LegacyRunClaim.Status.PENDING:
                entry["claim_state"] = "pending"
            elif claim and claim.status == LegacyRunClaim.Status.APPROVED:
                entry["claim_state"] = "claimed"
            elif has_other_link or has_other_open_claim:
                entry["claim_state"] = "unavailable"
            else:
                entry["claim_state"] = "available"
    return {
        "request": request,
        "ranking_query": context.get("ranking_query", ""),
        "block": block,
        "config": config,
        "entries": entries,
        "combined": combined,
        "show_inline_build": show_inline_build,
        "show_build_dialogs": config["show_build"] and (not combined or show_inline_build),
        "progress_help": progress_help(config["source"]) if combined else "",
        "page_sizes": ("10", "20", "50", "100", "All"),
        "sample": sample,
        "column_count": 1 + len(config["columns"]) + int(show_legacy_claims),
        "use_stock_header": not combined and page is not None and (page.slug, config["source"]) in {
            ("current-leaderboard", "verified_runs"),
            ("hall-of-fame", "verified_runs"),
            ("legacy-leaderboard", "legacy_leaderboard"),
            ("legacy-hall-of-fame", "legacy_hall_of_fame"),
        },
        "stock_header_breadcrumb": page.title if page is not None else "",
        "stock_header_heading": config["heading"] if config["show_heading"] else "",
        "show_legacy_claims": show_legacy_claims,
        "show_legacy_update_invitation": (
            rr1_intake_open
            and page is not None
            and page.slug in {"legacy-leaderboard", "legacy-hall-of-fame"}
        ),
        "ranking_available": is_legacy_source or enabled("rr2", request.user),
        "registration_enabled": enabled("registration", request.user),
    }
