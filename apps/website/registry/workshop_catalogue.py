from collections import Counter
from copy import copy
from datetime import timedelta
from urllib.parse import urlsplit

from django.conf import settings
from django.db.models import F, Min, Q
from django.utils import timezone

from .models import ChallengeRun, Participant, RunSubmission, WorkshopMod
from .steam_workshop import (
    PROJECT_ZOMBOID_APP_ID,
    SteamWorkshopError,
    declared_mod_ids,
    MOD_ID_PATTERN,
    WORKSHOP_ID_PATTERN,
    fetch_workshop_details,
    plain_workshop_description,
    workshop_catalogue_metadata,
)


PUBLIC_RULINGS = (WorkshopMod.Ruling.REQUIRED, WorkshopMod.Ruling.ALLOWED, WorkshopMod.Ruling.DISALLOWED)
REQUIRED_MOD = ("3554864233", "TGSRR")


def run_mod_review_reasons(projection):
    snapshot = projection.get("activeMods")
    if not isinstance(snapshot, list):
        return ["Active mod evidence is missing or invalid. Confirm the required TGSRR mod and the complete mod list."]
    pairs = set()
    reasons = []
    for entry in snapshot:
        mod_id = entry.get("modId") if isinstance(entry, dict) else None
        workshop_id = entry.get("workshopId") if isinstance(entry, dict) else None
        if not isinstance(mod_id, str) or not MOD_ID_PATTERN.fullmatch(mod_id):
            reasons.append("An active mod has a missing or invalid internal Mod ID.")
        elif not isinstance(workshop_id, str) or not WORKSHOP_ID_PATTERN.fullmatch(workshop_id):
            reasons.append(f"{mod_id}: missing or invalid Steam Workshop ID.")
        else:
            pairs.add((workshop_id, mod_id))
    if REQUIRED_MOD not in pairs:
        reasons.append("Required Rat Race mod is missing: TGSRR (Workshop 3554864233).")
    candidates = WorkshopMod.objects.filter(
        mod_id__in={mod_id for _, mod_id in pairs},
    ).values_list("workshop_id", "mod_id", "ruling")
    rulings = {(workshop_id, mod_id): ruling for workshop_id, mod_id, ruling in candidates}
    known_ids = {mod_id for _, mod_id in rulings}
    for workshop_id, mod_id in sorted(pairs):
        ruling = rulings.get((workshop_id, mod_id))
        if ruling == WorkshopMod.Ruling.DISALLOWED:
            reason = "Disallowed mod"
        elif ruling in {WorkshopMod.Ruling.ALLOWED, WorkshopMod.Ruling.REQUIRED}:
            continue
        elif ruling is None and mod_id in known_ids:
            reason = "Mod ID does not match the recorded Workshop item"
        else:
            reason = "Mod ID has no approved ruling for this Workshop item"
        reasons.append(f"{reason}: {mod_id} (Workshop {workshop_id}).")
    return list(dict.fromkeys(reasons))


def refresh_workshop_metadata():
    now = timezone.now()
    canonical = WorkshopMod.objects.order_by().values("workshop_id").annotate(first=Min("pk")).values("first")
    public_ids = WorkshopMod.objects.filter(ruling__in=PUBLIC_RULINGS).values("workshop_id")
    due = WorkshopMod.objects.filter(
        pk__in=canonical, workshop_id__in=public_ids,
    ).filter(
        Q(steam_metadata_attempted_at__isnull=True) | Q(steam_metadata_attempted_at__lte=now - timedelta(hours=24))
    )
    ids = list(due.order_by(F("steam_metadata_attempted_at").asc(nulls_first=True), "pk")
               .values_list("workshop_id", flat=True)[:50])
    if not ids:
        return 0
    parents = WorkshopMod.objects.filter(pk__in=canonical, workshop_id__in=ids)
    parents.update(steam_metadata_attempted_at=now)
    try:
        details = fetch_workshop_details(ids)
    except SteamWorkshopError:
        return 0
    refreshed = 0
    for item in details:
        if not isinstance(item, dict):
            continue
        workshop_id = str(item.get("publishedfileid", ""))
        if workshop_id not in ids or item.get("result") != 1 or str(item.get("consumer_app_id")) != str(PROJECT_ZOMBOID_APP_ID):
            continue
        updates = workshop_catalogue_metadata(item)
        try:
            updates["declared_mod_ids"] = declared_mod_ids(str(item.get("description") or ""), workshop_id)
        except SteamWorkshopError:
            pass
        if not updates:
            continue
        preview = str(item.get("preview_url") or "")
        try:
            url = urlsplit(preview)
        except ValueError:
            url = urlsplit("")
        if len(preview) <= 1000 and url.scheme == "https" and url.hostname and url.hostname.endswith((".steamusercontent.com", ".steamstatic.com")):
            updates["preview_url"] = preview
        refreshed += parents.filter(
            workshop_id=workshop_id,
            steam_metadata_attempted_at=now,
        ).update(steam_metadata_refreshed_at=now, **updates)
    return refreshed


def public_workshop_entries():
    rows_by_workshop = {}
    for row in WorkshopMod.objects.exclude(workshop_id__in=settings.WORKSHOP_CATALOGUE_HIDDEN_IDS).order_by("pk"):
        rows_by_workshop.setdefault(row.workshop_id, []).append(row)
    entries = []
    for rows in rows_by_workshop.values():
        if not any(row.ruling in PUBLIC_RULINGS for row in rows):
            continue
        parent = rows[0]
        grouped = {}
        known = set()
        for row in rows:
            if not row.mod_id:
                continue
            known.add(row.mod_id)
            ruling = row.ruling if row.ruling in PUBLIC_RULINGS else "unreviewed"
            grouped.setdefault(ruling, []).append(row)
        for mod_id in parent.declared_mod_ids:
            if mod_id not in known:
                unreviewed = copy(parent)
                unreviewed.mod_id = mod_id
                unreviewed.public_rationale = ""
                grouped.setdefault("unreviewed", []).append(unreviewed)
        if not grouped:
            grouped["unreviewed"] = [parent]
        for ruling, variants in grouped.items():
            entry = copy(parent)
            entry.steam_description = plain_workshop_description(parent.steam_description)
            entry.ruling = ruling
            entry.is_recommended = ruling == WorkshopMod.Ruling.ALLOWED and any(row.is_recommended for row in variants)
            entry.displayed_mod_ids = sorted({row.mod_id for row in variants if row.mod_id}, key=str.casefold)
            entry.variant_reasons = [(row.mod_id, row.public_rationale) for row in variants
                                     if row.public_rationale and ruling != "unreviewed"]
            reasons = {text for _, text in entry.variant_reasons}
            entry.public_rationale = (
                entry.variant_reasons[0][1]
                if len(reasons) == 1 and len(entry.variant_reasons) == len(variants)
                else ""
            )
            entries.append(entry)
    return sorted(entries, key=lambda row: (row.title.casefold(), row.workshop_id, row.ruling))


def approved_workshop_usage():
    runs = ChallengeRun.objects.filter(
        status=ChallengeRun.Status.OFFICIAL,
        lifecycle_status=ChallengeRun.Lifecycle.ACTIVE,
        participant__is_active=True,
        participant__status=Participant.Status.VERIFIED,
        approved_submission__status=RunSubmission.Status.APPROVED,
        approved_submission__run_id=F("pk"),
    ).order_by("participant_id").values_list("participant_id", "approved_submission__projection__activeMods")
    users_by_mod = {}
    for index, (participant_id, snapshot) in enumerate(runs[:501].iterator(chunk_size=20)):
        if index == 500:
            return None
        if not isinstance(snapshot, list):
            return None
        for entry in snapshot:
            if not isinstance(entry, dict) or "workshopId" not in entry:
                return None
            workshop_id = str(entry["workshopId"])
            if not workshop_id:
                continue
            if not workshop_id.isascii() or not workshop_id.isdecimal() or len(workshop_id) > 20:
                return None
            users_by_mod.setdefault(workshop_id, set()).add(participant_id)
    return Counter({key: len(value) for key, value in users_by_mod.items()}) if users_by_mod else None


def refresh_workshop_usage():
    counts = approved_workshop_usage()
    mods = list(WorkshopMod.objects.filter(ruling__in=PUBLIC_RULINGS))
    changed = []
    for mod in mods:
        value = counts[mod.workshop_id] if counts is not None else None
        if value != mod.participant_usage:
            mod.participant_usage = value
            changed.append(mod)
    WorkshopMod.objects.bulk_update(changed, ["participant_usage"])
