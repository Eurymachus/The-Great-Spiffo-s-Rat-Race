from collections import Counter
from datetime import timedelta
from urllib.parse import urlsplit

from django.db.models import F, Q
from django.utils import timezone

from .models import ChallengeRun, Participant, RunSubmission, WorkshopMod
from .steam_workshop import (
    PROJECT_ZOMBOID_APP_ID,
    SteamWorkshopError,
    fetch_workshop_details,
    workshop_catalogue_metadata,
)


PUBLIC_RULINGS = (WorkshopMod.Ruling.REQUIRED, WorkshopMod.Ruling.ALLOWED, WorkshopMod.Ruling.DISALLOWED)


def refresh_workshop_metadata():
    now = timezone.now()
    due = WorkshopMod.objects.filter(ruling__in=PUBLIC_RULINGS).filter(
        Q(steam_metadata_attempted_at__isnull=True) | Q(steam_metadata_attempted_at__lte=now - timedelta(hours=24))
    )
    ids = list(due.order_by(F("steam_metadata_attempted_at").asc(nulls_first=True), "pk")
               .values_list("workshop_id", flat=True)[:50])
    if not ids:
        return 0
    WorkshopMod.objects.filter(workshop_id__in=ids).update(steam_metadata_attempted_at=now)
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
        if not updates:
            continue
        preview = str(item.get("preview_url") or "")
        try:
            url = urlsplit(preview)
        except ValueError:
            url = urlsplit("")
        if len(preview) <= 1000 and url.scheme == "https" and url.hostname and url.hostname.endswith((".steamusercontent.com", ".steamstatic.com")):
            updates["preview_url"] = preview
        refreshed += WorkshopMod.objects.filter(
            workshop_id=workshop_id, ruling__in=PUBLIC_RULINGS,
            steam_metadata_attempted_at=now,
        ).update(steam_metadata_refreshed_at=now, **updates)
    return refreshed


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
