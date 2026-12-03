import os
import re
import tempfile
from pathlib import Path

from django.conf import settings
from django.db import connection
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from operations.runtime_state import (
    get_worker_heartbeat_state,
    runtime_state_ready,
    uses_database_runtime_state,
)
from operations.reference_paths import resolved_reference_paths
from .release_controls import release_state


def _database_ready():
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        return cursor.fetchone() == (1,)


def _directory_writable(value):
    directory = Path(value)
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=directory, prefix=".health-", delete=True):
        return True


@never_cache
@require_GET
def liveness(request):
    return JsonResponse(
        {
            "status": "alive",
            "release": settings.RELEASE_ID,
            "features": release_state(),
        }
    )


@never_cache
@require_GET
def readiness(request):
    checks = {}
    state_check_name = "runtime_state" if uses_database_runtime_state() else "cache"
    operations = {
        "database": _database_ready,
        state_check_name: runtime_state_ready,
        "media_storage": lambda: _directory_writable(settings.MEDIA_ROOT),
        "private_storage": lambda: _directory_writable(
            settings.AVATAR_QUARANTINE_ROOT
        ),
        "reference_storage": lambda: _directory_writable(settings.PZ_REFERENCE_ROOT),
        "decompiled_storage": lambda: _directory_writable(
            resolved_reference_paths().decompiled_parent
        ),
    }
    for name, operation in operations.items():
        try:
            checks[name] = bool(operation())
        except Exception:
            checks[name] = False

    heartbeat = get_worker_heartbeat_state()
    compatible_worker = os.environ.get("RATRACE_COMPATIBLE_WORKER_RELEASE", "")
    worker_releases = {settings.RELEASE_ID}
    if re.fullmatch(r"[a-f0-9]{7,40}", compatible_worker):
        worker_releases.add(compatible_worker)
    checks["reference_worker"] = bool(
        heartbeat and heartbeat.get("release_id") in worker_releases
    )
    ready = all(checks.values())
    return JsonResponse(
        {
            "status": "ready" if ready else "unavailable",
            "release": settings.RELEASE_ID,
            "checks": checks,
            "features": release_state(),
        },
        status=200 if ready else 503,
    )
