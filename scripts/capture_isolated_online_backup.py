"""Capture a coordinated isolated or hosted Rat Race recovery source on Windows."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

from host_artifacts import capture, checked, io_path, read_environment
from staging_backup import verify_latest
from windows_operation_mutex import HOST_MUTEXES, isolated_mutex_name, operation_mutex


SOURCE_NAMES = (
    "MEDIA_ROOT", "AVATAR_QUARANTINE_ROOT", "PZ_REFERENCE_ROOT",
    "LEADERBOARD_PACKAGE_ROOT", "APP_RELEASE_ROOT",
)


def isolated_operation(root):
    return operation_mutex(isolated_mutex_name(checked(root)))


def capture_source(root, pg_bin):
    root = checked(root)
    if not root.name.startswith("rr-online-backup-") or not (root / ".isolated-source").is_file():
        raise ValueError("An explicitly prepared isolated source root is required.")
    with isolated_operation(root):
        environment = checked(root / "source.env")
        values = read_environment(environment)
        if (
            values.get("FILE_CHECKPOINT_COORDINATION") != "1"
            or values.get("POSTGRES_HOST") != "127.0.0.1"
            or values.get("POSTGRES_DB") != "rr_online_source"
            or not values.get("POSTGRES_PORT", "").isdigit()
            or not 49152 <= int(values["POSTGRES_PORT"]) <= 65535
        ):
            raise ValueError("A coordinated isolated PostgreSQL source is required.")
        return capture_coordinated(root, environment, checked(root / "backups"), pg_bin, values)


def capture_coordinated(root, environment, backups, pg_bin, values, *, worker_environment=None):
    sources = [checked(values[name]) for name in SOURCE_NAMES]
    if any(not path.is_relative_to(root) or path == root for path in sources):
        raise ValueError("All recovery sources must be contained in the installation root.")
    if any(first.is_relative_to(second) for first in sources for second in sources if first != second):
        raise ValueError("Recovery roots must not overlap.")
    if len(set(sources)) != len(sources):
        raise ValueError("Recovery roots must be distinct.")

    from django.conf import settings

    settings.configure(FILE_CHECKPOINT_COORDINATION=True, DATABASES={"default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": values["POSTGRES_DB"], "USER": values["POSTGRES_USER"],
        "PASSWORD": values["POSTGRES_PASSWORD"], "HOST": values["POSTGRES_HOST"],
        "PORT": values["POSTGRES_PORT"], "OPTIONS": {
            "sslmode": values.get("POSTGRES_SSLMODE", "prefer"),
        },
    }})
    from config.file_checkpoint import exported_snapshot

    with exported_snapshot() as (snapshot, exporter):
        for table, statuses in (
            ("operations_referenceupdatejob", ("running",)),
            ("operations_pzwikiartworksyncjob", ("running",)),
            ("operations_dailyleaderboardjob", ("running", "uncertain")),
            ("operations_catalogueimportreview", ("generating",)),
        ):
            active = exporter.execute(
                f"SELECT EXISTS (SELECT FROM {table} WHERE status = ANY(%s))",
                (list(statuses),),
            ).fetchone()[0]
            if active:
                raise RuntimeError("An external job is active or its outcome is unresolved.")
        target = capture(
            backups, environment, pg_bin, sources, values["RELEASE_ID"],
            snapshot=snapshot, source_names=SOURCE_NAMES,
            validate_checkpoint=lambda: exporter.execute("SELECT 1"),
            worker_environment=worker_environment,
        )
    if verify_latest(backups) != target:
        raise ValueError("The latest verified package is not this capture.")
    return target


def capture_hosted(profile):
    root = checked(Path(r"G:\RatRace_Staging" if profile == "staging" else r"G:\RatRace"))
    helper = Path(__file__).resolve().parents[1] / "deployment/windows/Get-RatRaceOnlineBackupInputs.ps1"
    with operation_mutex(HOST_MUTEXES[profile]):
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
             str(helper), "-Environment", profile.capitalize()],
            capture_output=True, check=True, timeout=30,
        )
        inputs = json.loads(result.stdout)
        environment = checked(inputs["web_environment"])
        worker_environment = checked(inputs["worker_environment"])
        release = checked(inputs["release_root"])
        if checked(sys.executable) != checked(inputs["python"]):
            raise ValueError("Use the selected hosted application runtime.")
        for path in (environment, worker_environment, release):
            if not path.is_relative_to(root):
                raise ValueError("Hosted source escapes its installation.")
        values = read_environment(environment)
        worker = read_environment(worker_environment)
        keys = ("POSTGRES_HOST", "POSTGRES_PORT", "POSTGRES_DB", "POSTGRES_USER",
                "POSTGRES_PASSWORD", "FILE_CHECKPOINT_COORDINATION", "RELEASE_ID", *SOURCE_NAMES[:-1])
        if (
            any(values.get(key) != worker.get(key) or not values.get(key) for key in keys)
            or values["POSTGRES_HOST"] != "127.0.0.1"
            or values["POSTGRES_PORT"] != ("5433" if profile == "staging" else "5432")
            or values["FILE_CHECKPOINT_COORDINATION"] != "1"
            or release.name != values["RELEASE_ID"]
            or release.parent != root / "releases"
        ):
            raise ValueError("Hosted database, release or writer configuration is inconsistent.")
        values["APP_RELEASE_ROOT"] = str(release)
        backups = checked(root / ("backups" if profile == "staging" else "backup-operations/packages"))
        source_paths = [checked(values[name]) for name in SOURCE_NAMES]
        if any(not path.is_dir() or not path.is_relative_to(root) for path in source_paths):
            raise ValueError("The hosted recovery roots are unconfigured or out of scope.")
        source_size = sum(file.stat().st_size for source in source_paths
                          for file in io_path(source).rglob("*") if file.is_file())
        reserve = (2 if profile == "staging" else 12) * 1024**3
        if shutil.disk_usage(backups).free < source_size + reserve:
            raise RuntimeError("Insufficient disk space to copy the hosted recovery roots.")
        return capture_coordinated(
            root, environment, backups, root / "postgres/runtime/pgsql/bin", values,
            worker_environment=worker_environment,
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path)
    parser.add_argument("--pg-bin", type=Path)
    parser.add_argument("--hosted", choices=HOST_MUTEXES)
    args = parser.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps" / "website"))
    try:
        if args.hosted and not (args.root or args.pg_bin):
            target = capture_hosted(args.hosted)
        elif args.root and args.pg_bin and not args.hosted:
            target = capture_source(args.root, args.pg_bin)
        else:
            parser.error("Supply an isolated root and binaries, or one hosted profile.")
        print(target.name)
    except Exception as exc:
        print("Online capture failed: " + type(exc).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
