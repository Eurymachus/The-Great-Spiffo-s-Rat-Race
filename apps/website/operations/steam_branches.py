"""Discover Steam branch metadata without updating the game installation."""
import re
import subprocess

from django.conf import settings
from django.utils import timezone

from .models import ReferenceUpdateJob
from .reference_paths import resolved_reference_paths
from .steam_lock import SteamBusy, steam_lock

SAFE_BRANCH = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z")
LABELS = dict(ReferenceUpdateJob.Branch.choices)


def parse_object(text, key):
    """Read one complete quoted KeyValues object from console output."""
    match = re.search(r'"' + re.escape(key) + r'"\s*\{', text)
    if not match:
        raise ValueError("Steam did not return the requested metadata.")
    tokens = iter(re.findall(r'"((?:\\.|[^"\\])*)"|([{}])', text[match.end():]))

    def read(depth=0):
        if depth > 32:
            raise ValueError("Steam metadata nesting is invalid.")
        result = {}
        for name, symbol in tokens:
            if symbol == "}":
                return result
            if symbol:
                raise ValueError("Steam metadata is malformed.")
            value, symbol = next(tokens, (None, None))
            if symbol == "{":
                result[name] = read(depth + 1)
            elif symbol or value is None:
                raise ValueError("Steam metadata is incomplete.")
            else:
                result[name] = value
        raise ValueError("Steam metadata is incomplete.")

    return read()


def parse_branches(output):
    app = parse_object(output, "108600")
    depots = app.get("depots")
    if not isinstance(depots, dict) or not isinstance(depots.get("branches"), dict):
        raise ValueError("Steam did not return branch metadata.")
    branches = depots["branches"]
    rows = []
    for name, info in branches.items():
        if not SAFE_BRANCH.fullmatch(name) or not isinstance(info, dict):
            continue
        build = info.get("buildid", "")
        if not isinstance(build, str):
            raise ValueError("Steam returned an invalid build ID.")
        protected = info.get("pwdrequired", "0") != "0"
        if not protected and not build.isdecimal():
            raise ValueError("Steam returned a branch without a valid build ID.")
        rows.append({"name": name, "build_id": build if build.isdecimal() else "",
                     "protected": protected})
    if not any(row["name"] == "public" and not row["protected"] for row in rows):
        raise ValueError("Steam did not return a complete public branch list.")
    return sorted(rows, key=lambda row: (row["name"] != "public", row["name"]))


def branch_choices(source):
    if not source.branches_refreshed_at:
        return [(name, f"{label} (not yet refreshed)") for name, label in LABELS.items()]
    return [(row["name"], f'{LABELS.get(row["name"], row["name"])} ({row["name"]}) - build {row["build_id"]}')
            for row in source.steam_branches if not row["protected"]]


def installed_branch():
    root = resolved_reference_paths().install_root
    candidates = [root / "steamapps" / "appmanifest_108600.acf",
                  root.parent.parent / "appmanifest_108600.acf"]
    paths = sorted((p for p in candidates if p.is_file()), key=lambda p: p.stat().st_mtime_ns, reverse=True)
    if not paths:
        return ""
    try:
        state = parse_object(paths[0].read_text(encoding="utf-8", errors="replace"), "AppState")
        config = state.get("UserConfig", {})
        # MountedConfig reflects the installed branch if UserConfig is pending.
        config = state.get("MountedConfig", config)
        return config.get("BetaKey", config.get("betakey", "public")) or "public"
    except (ValueError, OSError):
        return ""


def refresh_branches(job):
    source = job.source
    executable = resolved_reference_paths().steamcmd_executable
    username = (source.account_name or settings.STEAMCMD_USERNAME).strip() or "anonymous"
    try:
        with steam_lock(executable):
            result = subprocess.run(
                [str(executable), "+login", username, "+app_info_update", "1",
                 "+app_info_print", "108600", "+quit"],
                cwd=executable.parent, stdin=subprocess.DEVNULL, capture_output=True,
                text=True, encoding="utf-8", errors="replace", timeout=120,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        if result.returncode:
            raise ValueError("Steam metadata lookup failed. Check the Steam connection and retry.")
        rows = parse_branches(result.stdout)
    except SteamBusy:
        job.status = ReferenceUpdateJob.Status.QUEUED
        job.started_at = None
        job.summary = "Waiting for SteamCMD to become available."
        job.save(update_fields=("status", "started_at", "summary"))
        return job
    except (OSError, subprocess.TimeoutExpired, ValueError) as exc:
        source.branches_error = (str(exc) if isinstance(exc, ValueError) else
                                 "Steam branch refresh failed or timed out. Retry when Steam is available.")
        source.save(update_fields=("branches_error",))
        job.status = ReferenceUpdateJob.Status.FAILED
        job.summary = source.branches_error + " The previous list was retained."
    else:
        source.steam_branches = rows
        source.branches_refreshed_at = timezone.now()
        source.branches_error = ""
        source.save(update_fields=("steam_branches", "branches_refreshed_at", "branches_error"))
        job.status = ReferenceUpdateJob.Status.UPDATED
        job.summary = f"Refreshed {len(rows)} Steam branches. No game files were installed."
    job.finished_at = timezone.now()
    job.save(update_fields=("status", "summary", "finished_at"))
    return job
