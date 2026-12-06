"""Capture an explicitly isolated Rat Race recovery source on Windows."""
import argparse
from contextlib import contextmanager
import msvcrt
from pathlib import Path
import sys

from host_artifacts import capture, checked, read_environment
from staging_backup import verify_latest


SOURCE_NAMES = (
    "MEDIA_ROOT", "AVATAR_QUARANTINE_ROOT", "PZ_REFERENCE_ROOT",
    "LEADERBOARD_PACKAGE_ROOT", "APP_RELEASE_ROOT",
)


@contextmanager
def isolated_operation(root):
    """Serialize capture and source lifecycle operations in the isolated root."""
    with checked(root / ".operation-lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            raise RuntimeError("Another isolated source operation is active.") from None
        try:
            yield
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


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
        sources = [checked(values[name]) for name in SOURCE_NAMES]
        if any(not path.is_relative_to(root) or path == root for path in sources):
            raise ValueError("All recovery sources must be contained in the isolated root.")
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

        backups = checked(root / "backups")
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
            )
        if verify_latest(backups) != target:
            raise ValueError("The latest verified package is not this capture.")
        return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--pg-bin", required=True, type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps" / "website"))
    try:
        print(capture_source(args.root, args.pg_bin).name)
    except Exception as exc:
        print("Isolated online capture failed: " + type(exc).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
