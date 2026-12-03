"""Live-only backup and retention preview operations for OSWALD."""
import argparse
import json
from pathlib import Path

from host_artifacts import MANIFEST, capture, checked, digest, eligible, read_environment
from staging_backup import verify_latest

ROOT = Path(r"G:\RatRace")


def verify_database(values, *, stopped):
    import psycopg

    with psycopg.connect(
        host="127.0.0.1", port=5432, dbname=values["POSTGRES_DB"],
        user=values["POSTGRES_USER"], password=values["POSTGRES_PASSWORD"],
        connect_timeout=10, options="-c default_transaction_read_only=on",
    ) as connection, connection.cursor() as cursor:
        for table in ("operations_referenceupdatejob", "operations_pzwikiartworksyncjob",
                      "operations_dailyleaderboardjob", "operations_catalogueimportreview"):
            cursor.execute(f"SELECT count(*) FROM {table} WHERE status IN ('queued','running','generating','uncertain')")
            if cursor.fetchone()[0]:
                raise ValueError("Background queue is not idle")
        if stopped:
            cursor.execute("SELECT count(*) FROM pg_stat_activity WHERE datname=current_database() "
                           "AND pid<>pg_backend_pid() AND backend_type='client backend'")
            if cursor.fetchone()[0]:
                raise ValueError("Other live database clients remain")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("preflight", "capture", "check", "preview"))
    parser.add_argument("--environment", required=True, type=Path)
    parser.add_argument("--backups", required=True, type=Path)
    parser.add_argument("--logs", required=True, type=Path)
    args = parser.parse_args()
    try:
        root = checked(ROOT)
        environment = checked(args.environment)
        backups = checked(args.backups)
        logs = checked(args.logs)
        if not all(path.is_relative_to(root) for path in (environment, backups, logs)):
            raise ValueError("Non-live paths")
        values = read_environment(environment)
        if (values.get("POSTGRES_HOST"), values.get("POSTGRES_PORT"),
                values.get("DJANGO_SETTINGS_MODULE")) != ("127.0.0.1", "5432", "config.settings_windows_production"):
            raise ValueError("Non-live environment")
        if args.mode == "preview":
            print(json.dumps({"eligible_backups": len(eligible(backups)),
                              "eligible_logs": len(eligible(logs)), "deletion": False}))
            return 0
        if args.mode == "preflight":
            verify_database(values, stopped=False)
            return 0
        if args.mode == "capture":
            verify_database(values, stopped=True)
            sources = [checked(Path(values[name])) for name in
                       ("MEDIA_ROOT", "AVATAR_QUARANTINE_ROOT")]
            if not all(path.is_relative_to(root) for path in sources):
                raise ValueError("Non-live source")
            target = capture(backups, environment, root / "postgres/runtime/pgsql/bin",
                             sources, values["RELEASE_ID"])
        else:
            target = None
        verified = verify_latest(backups)
        if target is not None and verified != target:
            raise ValueError("Latest backup is not this capture")
        manifest = verified / MANIFEST
        print(json.dumps({"package": verified.name, "manifest_sha256": digest(manifest),
                          "entries": len(json.loads(manifest.read_text(encoding="utf-8"))["files"])}))
        return 0
    except Exception as exc:
        print("Live maintenance failed: " + type(exc).__name__)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
