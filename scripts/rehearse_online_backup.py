"""Exercise the online recovery workflow on a disposable Windows Django installation."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
import hashlib
import io
from importlib.metadata import version
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
from threading import Event, Thread
import time
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import zipfile

import psycopg

from capture_isolated_online_backup import SOURCE_NAMES, isolated_operation
from host_artifacts import copy_tree, digest, inventory, io_path, protect, read_environment
from staging_backup import verify_latest
from windows_operation_mutex import isolated_mutex_name


WEB = Path(__file__).resolve().parents[1] / "apps" / "website"
DATABASE = "rr_online_source"
RESTORED = "rr_online_restore"
ACCOUNT_PASSWORD = "Isolated-rehearsal-password-482!"


def django_settings(root, database, port, password, secret, release, *, coordinated=True, static_root=None):
    release_root = root / "release"
    shipped_app = release_root / "apps" / "website"
    sys.path.insert(0, str(shipped_app if shipped_app.is_dir() else release_root))
    from config import settings_test
    from django.conf import settings

    values = {name: getattr(settings_test, name) for name in dir(settings_test) if name.isupper()}
    values.update(
        DATABASES={"default": {
            "ENGINE": "django.db.backends.postgresql", "NAME": database,
            "HOST": "127.0.0.1", "PORT": port, "USER": "rrfixture", "PASSWORD": password,
        }},
        SECRET_KEY=secret, ALLOWED_HOSTS=["testserver", "127.0.0.1"], DEBUG=False,
        STAGING_ENVIRONMENT=False, FILE_CHECKPOINT_COORDINATION=coordinated,
        SECURE_SSL_REDIRECT=False, SESSION_COOKIE_SECURE=False, CSRF_COOKIE_SECURE=False,
        RELEASE_ID=release,
        MEDIA_ROOT=root / "media", AVATAR_QUARANTINE_ROOT=root / "quarantine",
        PZ_REFERENCE_ROOT=root / "reference", LEADERBOARD_PACKAGE_ROOT=root / "leaderboard",
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
        RUNTIME_STATE_BACKEND="database",
        CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}},
        STATIC_ROOT=static_root or root / "static-generated",
        MIDDLEWARE=[
            *(["config.file_checkpoint.FileCheckpointMiddleware"] if coordinated else []),
            "whitenoise.middleware.WhiteNoiseMiddleware",
            *values["MIDDLEWARE"],
        ],
        STORAGES={
            "default": {"BACKEND": (
                "config.file_checkpoint.CheckpointStorage" if coordinated else
                "django.core.files.storage.FileSystemStorage"
            )},
            "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
        },
    )
    settings.configure(**values)
    (root / "static-generated").mkdir(exist_ok=True)
    from django import setup
    setup()


def signup(client, suffix, password=ACCOUNT_PASSWORD):
    from django.urls import reverse
    start = time.monotonic()
    path = reverse("registry:register")
    response = client.post(path, {
        "age_gate_submission": "1", "date_of_birth_year": "1984",
        "date_of_birth_month": "4", "date_of_birth_day": "25",
    })
    assert response.status_code == 302, response.status_code
    with patch("registry.views.validate_turnstile", return_value=True):
        response = client.post(path, {
            "nickname": "Fixture " + suffix, "email": suffix + "@example.invalid",
            "password": password, "password_confirmation": password,
            "acknowledge_privacy": True, "registration_submission": "1",
        })
    assert response.status_code == 302, response.status_code
    assert response.url == reverse("registry:thanks")
    return time.monotonic() - start


def seed_source(source):
    from django.core.management import call_command
    from django.core.files.uploadedfile import SimpleUploadedFile
    from django.test import Client
    from django.urls import reverse
    from PIL import Image
    from registry.models import Participant
    from registry.views import create_verification_token

    call_command("migrate", interactive=False, verbosity=0)
    client = Client()
    avatar_url = reverse("registry:upload_avatar")
    for label, outcome in (("public", "approved"), ("private", "pending")):
        signup(Client(), label)
        participant = Participant.objects.get(email=label + "@example.invalid")
        verify = reverse("registry:verify", kwargs={"token": create_verification_token(participant)})
        assert client.get(verify).status_code == 200
        participant.refresh_from_db()
        assert participant.status == Participant.Status.VERIFIED
        client.force_login(participant)
        image = io.BytesIO()
        Image.new("RGB", (96, 96), color="#345678").save(image, format="PNG")
        picture = SimpleUploadedFile("fixture.png", image.getvalue(), content_type="image/png")
        with patch("registry.avatar_moderation.moderate_avatar", return_value=(outcome, "fixture")):
            assert client.post(avatar_url, {"avatar": picture}).status_code == 302
        participant.refresh_from_db()
        assert participant.avatar if label == "public" else participant.avatar_review_path
    (source / "reference" / "fixture.txt").write_text("Reference fixture", encoding="utf-8")
    (source / "leaderboard" / "fixture.txt").write_text("Leaderboard fixture", encoding="utf-8")
    return client


def capture_under_load(root, pg_bin, client, *, representative=False):
    from config.file_checkpoint import FileCheckpointBusy, checkpoint_connection, exported_snapshot, file_writer, LOCK_KEY
    from django.core.files.base import ContentFile
    from django.core.files.storage import default_storage
    from django.core.management import call_command
    from django.db import connection, connections, transaction
    from django.test import Client
    from django.urls import reverse
    from registry.models import Participant

    try:
        default_storage.save("outside-fence.txt", ContentFile(b"blocked"))
    except RuntimeError as exc:
        assert "outside the recovery checkpoint fence" in str(exc)
    else:
        raise AssertionError("An uncoordinated media save succeeded.")
    assert not default_storage.exists("outside-fence.txt")

    def command(binary_dir=pg_bin):
        return [
            sys.executable, str(Path(__file__).with_name("capture_isolated_online_backup.py")),
            str(root), "--pg-bin", str(binary_dir),
        ]

    def assert_exclusive_blocked():
        with checkpoint_connection() as observer:
            assert not observer.execute("SELECT pg_try_advisory_lock(%s)", (LOCK_KEY,)).fetchone()[0]

    with file_writer(), file_writer():
        with transaction.atomic():
            transaction.on_commit(assert_exclusive_blocked)
            child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(1)"])
            try:
                assert_exclusive_blocked()
            finally:
                assert child.wait(timeout=10) == 0
        failure = subprocess.run(command(), capture_output=True, timeout=30)
        assert failure.returncode == 1 and b"FileCheckpointBusy" in failure.stderr
    with isolated_operation(root):
        failure = subprocess.run(command(), capture_output=True, timeout=30)
        assert failure.returncode == 1 and b"OperationBusy" in failure.stderr
    assert not list((root / "backups").iterdir())

    if not representative:
        missing_binaries = root / "no-postgresql-binaries"
        missing_binaries.mkdir()
        failure = subprocess.run(command(missing_binaries), capture_output=True, timeout=30)
        assert failure.returncode == 1 and b"FileNotFoundError" in failure.stderr, failure.stderr
        incomplete, = (root / "backups").iterdir()
        assert not (incomplete / "artifact.json").exists()
        assert not (incomplete / ".pgpass").exists()

    class ScenarioError(Exception):
        pass

    try:
        with exported_snapshot():
            raise ScenarioError
    except ScenarioError:
        pass
    with ThreadPoolExecutor(max_workers=1) as pool:
        def writer_available():
            with file_writer():
                return True
        assert pool.submit(writer_available).result()

    start = time.monotonic()
    # Hold only a synthetic table so pg_dump waits while the application can commit.
    with connection.cursor() as cursor:
        cursor.execute("CREATE TABLE zz_rehearsal_hold (id integer)")
    with subprocess.Popen(command(), stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
        with checkpoint_connection() as observer, checkpoint_connection() as blocker:
            blocker.execute("BEGIN")
            blocker.execute("LOCK TABLE zz_rehearsal_hold IN ACCESS EXCLUSIVE MODE")
            while time.monotonic() - start < 30:
                locked = observer.execute(
                    "SELECT count(*) FROM pg_locks WHERE locktype='advisory' "
                    "AND database=(SELECT oid FROM pg_database WHERE datname=current_database()) "
                    "AND classid=%s AND objid=%s AND mode='ExclusiveLock' AND granted",
                    (LOCK_KEY >> 32, LOCK_KEY & 0xffffffff),
                ).fetchone()[0]
                if locked:
                    break
                assert proc.poll() is None, "Candidate capture exited before acquiring the fence."
                time.sleep(0.02)
            else:
                raise RuntimeError("Timed out observing the candidate's exclusive fence.")
            probe = subprocess.run(
                ["powershell.exe", "-NoProfile", "-Command",
                 "$m=New-Object Threading.Mutex($false,$env:RR_REHEARSAL_MUTEX); "
                 "if($m.WaitOne(0)){$m.ReleaseMutex();exit 1};$m.Dispose()"],
                env=dict(os.environ, RR_REHEARSAL_MUTEX=isolated_mutex_name(root)),
                timeout=15,
            )
            assert probe.returncode == 0, "Deployment acquired the mutex during capture."
            # The exporter holds the lock before beginning the transaction. Wait for dump or copy.
            while not observer.execute(
                "SELECT EXISTS (SELECT FROM pg_stat_activity WHERE datname=current_database() "
                "AND application_name='ratrace-backup' AND wait_event_type='Lock')"
            ).fetchone()[0]:
                assert proc.poll() is None and time.monotonic() - start < (1800 if representative else 30)
                time.sleep(0.10)
            assert client.post(reverse("registry:delete_avatar")).status_code == 503
            assert client.post(reverse("registry:upload_avatar"), {}).status_code == 503
            anonymous = Client()
            for _ in range(25):
                assert anonymous.get(reverse("registry:register")).status_code == 200
                assert anonymous.get(reverse("health-live")).status_code == 200
            call_command("run_reference_update_worker", once=True, stdout=io.StringIO())
            signup_seconds = signup(anonymous, "during")
            assert Participant.objects.filter(email="during@example.invalid").exists()
            try:
                with file_writer():
                    raise AssertionError("Capture completed before concurrent signup committed.")
            except FileCheckpointBusy:
                pass
            blocker.execute("COMMIT")
        stdout, stderr = proc.communicate(timeout=3600 if representative else 120)
        assert proc.returncode == 0, stderr.decode(errors="replace")
    capture_seconds = time.monotonic() - start
    target = verify_latest(root / "backups")
    assert stdout.decode().strip() == target.name
    assert client.post(reverse("registry:delete_avatar")).status_code == 302
    assert not Participant.objects.get(email="private@example.invalid").avatar_review_path
    connections.close_all()
    return target, capture_seconds, signup_seconds


@contextmanager
def running_recovery_app():
    import uvicorn
    from django.core.asgi import get_asgi_application

    with closing(socket.socket()) as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(
            get_asgi_application(), lifespan="off", log_level="warning",
        ))
        thread = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()
        try:
            deadline = time.monotonic() + 10
            while not server.started and thread.is_alive() and time.monotonic() < deadline:
                time.sleep(0.05)
            if not server.started:
                raise RuntimeError("The isolated ASGI process did not start.")
            yield f"http://127.0.0.1:{port}"
        finally:
            server.should_exit = True
            thread.join(10)
        assert not thread.is_alive()


def verify_application(root, state):
    block_outbound_actions()
    runtime = json.loads((root / "release/runtime-versions.json").read_text(encoding="utf-8"))
    assert runtime == runtime_versions()
    django_settings(root, RESTORED, state["port"], state["password"], state["secret"], state["release"])
    from django.core.management import call_command
    from django.test import Client
    from django.urls import reverse
    from registry.models import Participant
    from django.conf import settings

    assert not Participant.objects.filter(email="during@example.invalid").exists()
    public = Participant.objects.get(email="public@example.invalid")
    private = Participant.objects.get(email="private@example.invalid")
    assert (settings.MEDIA_ROOT / public.avatar.name).is_file()
    assert (settings.AVATAR_QUARANTINE_ROOT / private.avatar_review_path).is_file()
    if state.get("representative"):
        assert Participant.objects.count() == state["source_account_count"] + 2
        from django.apps import apps
        from django.db import models
        from operations.models import ReferenceSource
        from operations.reference_paths import resolved_reference_paths
        from operations.reference_update import installed_build_id
        relationships = []
        for model in apps.get_models():
            for field in model._meta.concrete_fields:
                if isinstance(field, models.FileField):
                    names = model._default_manager.exclude(**{field.name: ""}).values_list(field.name, flat=True)
                    relationships.append(file_references(settings.MEDIA_ROOT, names))
        relationships.append(file_references(
            settings.AVATAR_QUARANTINE_ROOT,
            Participant.objects.exclude(avatar_review_path="").values_list("avatar_review_path", flat=True),
        ))
        assert all(item["missing"] == 0 for item in relationships)
        paths = resolved_reference_paths()
        recovered_build = installed_build_id(paths.install_root)
        installed = set(ReferenceSource.objects.exclude(installed_build_id="").values_list("installed_build_id", flat=True))
        decompiled = set(ReferenceSource.objects.exclude(decompiled_build_id="").values_list("decompiled_build_id", flat=True))
        assert not installed or installed == {recovered_build}
        for build in decompiled:
            decompile_root = paths.decompiled_root(build)
            assert decompile_root and (decompile_root / ".tgsrr-build-id").read_text().strip() == build
        print(json.dumps({
            "restored_file_relationships": sum(item["checked"] for item in relationships),
            "installed_build": recovered_build,
            "verified_decompiled_builds": sorted(decompiled),
        }))
    client = Client()
    response = client.post(reverse("registry:login"), {
        "username": public.email, "password": ACCOUNT_PASSWORD,
    })
    assert response.status_code == 302, response.status_code
    assert client.get(reverse("registry:account")).status_code == 200
    assert Client().get(reverse("registry:register")).status_code == 200
    call_command("collectstatic", interactive=False, verbosity=0)
    if state.get("representative"):
        with running_recovery_app() as base:
            for path in ("/health/live/", "/signup/", "/static/registry/site.css"):
                with urlopen(base + path, timeout=5) as response:
                    assert response.status == 200
        return
    stop_worker = Event()
    worker_path = "operations.management.commands.run_reference_update_worker.stop_requested"
    with patch(worker_path, side_effect=stop_worker.is_set), ThreadPoolExecutor(max_workers=1) as pool:
        worker = pool.submit(call_command, "run_reference_update_worker", poll_interval=0.25)
        try:
            with running_recovery_app() as base:
                from operations.runtime_state import get_worker_heartbeat_state
                deadline = time.monotonic() + 10
                while not get_worker_heartbeat_state() and time.monotonic() < deadline:
                    if worker.done():
                        worker.result()
                    time.sleep(0.05)
                with urlopen(base + "/health/ready/", timeout=5) as response:
                    health = json.load(response)
                    assert health["status"] == "ready" and all(health["checks"].values())
                    assert health["release"] == state["release"]
                with urlopen(base + "/signup/", timeout=5) as response:
                    assert response.status == 200
                with urlopen(base + "/static/registry/site.css", timeout=5) as response:
                    assert response.status == 200 and response.read()
        finally:
            stop_worker.set()
        worker.result(timeout=10)


def runtime_versions():
    return {
        "Python": sys.version.split()[0],
        **{name: version(name) for name in ("Django", "psycopg", "uvicorn", "whitenoise", "Pillow")},
    }


def block_outbound_actions():
    def audit(event, arguments):
        if event == "socket.connect":
            address = arguments[1]
            if not isinstance(address, tuple) or address[0] != "127.0.0.1":
                raise PermissionError("Outgoing network connections are blocked in recovery.")
        if event == "socket.getaddrinfo" and arguments[0] != "127.0.0.1":
            raise PermissionError("External name resolution is blocked in recovery.")
        if event in {"subprocess.Popen", "os.system", "os.startfile"}:
            raise PermissionError("External processes are blocked in recovery.")
    sys.addaudithook(audit)


def verify_existing_application(root, state):
    block_outbound_actions()
    django_settings(root, RESTORED, state["port"], state["password"], state["secret"],
                    state["release"], coordinated=False)
    from django.apps import apps
    from django.core.management import call_command
    from django.db import connection, models
    from django.db.migrations.executor import MigrationExecutor
    from django.test import Client
    from django.urls import reverse
    from registry.models import Participant
    from registry.views import create_verification_token
    from django.conf import settings

    executor = MigrationExecutor(connection)
    pending = len(executor.migration_plan(executor.loader.graph.leaf_nodes()))
    if pending:
        raise RuntimeError("The archived release requires unapplied migrations.")
    with connection.cursor() as cursor:
        cursor.execute("SELECT count(*) FROM pg_constraint WHERE NOT convalidated")
        assert cursor.fetchone()[0] == 0
    references = {}
    for model in apps.get_models():
        for field in model._meta.concrete_fields:
            if not isinstance(field, models.FileField):
                continue
            names = model._default_manager.exclude(**{field.name: ""}).values_list(field.name, flat=True)
            references[f"{model._meta.label_lower}.{field.name}"] = file_references(settings.MEDIA_ROOT, names)
    quarantine = Participant.objects.exclude(avatar_review_path="").values_list("avatar_review_path", flat=True)
    references["avatar_quarantine"] = file_references(settings.AVATAR_QUARANTINE_ROOT, quarantine)
    original_accounts = Participant.objects.count()
    client = Client(HTTP_HOST="127.0.0.1")
    alias = secrets.token_hex(4)
    signup_status = Client().get(reverse("registry:register")).status_code
    assert signup_status in {200, 503}
    participant = Participant.objects.create_user(
        alias + "@example.invalid", "Recovery " + alias, ACCOUNT_PASSWORD, is_active=False,
    )
    token = create_verification_token(participant)
    assert client.get(reverse("registry:verify", kwargs={"token": token})).status_code == 200
    assert client.post(reverse("registry:login"), {
        "username": participant.email, "password": ACCOUNT_PASSWORD,
    }).status_code == 302
    assert client.get(reverse("registry:account")).status_code == 200
    call_command("collectstatic", interactive=False, verbosity=0)
    with running_recovery_app() as base:
        for path, expected in (
            ("/health/live/", 200), ("/signup/", signup_status), ("/static/registry/site.css", 200),
        ):
            try:
                with urlopen(Request(base + path, headers={"Host": "testserver"}), timeout=5) as response:
                    assert response.status == expected
            except HTTPError as response:
                assert response.code == expected
    print(json.dumps({
        "restored_accounts": original_accounts, "field_relationships": references,
        "pending_migrations": pending, "synthetic_account_workflow_verified": True,
        "worker_started": False, "preserved_signup_status": signup_status,
    }))


def file_references(root, names):
    result = {"checked": 0, "missing": 0}
    root = Path(root).resolve()
    for name in names.iterator():
        if name:
            target = (root / name).resolve()
            if not target.is_relative_to(root):
                raise ValueError("A recovered file path escapes the isolated root.")
            result["checked"] += 1
            result["missing"] += not target.is_file()
    return result


def verify_hosted_application(root, state):
    block_outbound_actions()
    static_root = root / "release" / "collected-static"
    if not static_root.is_dir():
        raise ValueError("The hosted package lacks its collected static release.")
    django_settings(root, RESTORED, state["port"], state["password"], state["secret"],
                    state["release"], static_root=static_root)
    from django.apps import apps
    from django.conf import settings
    from django.db import connection, models
    from django.db.migrations.executor import MigrationExecutor
    from django.test import Client
    from django.urls import reverse
    from operations.models import ReferenceSource
    from operations.reference_paths import resolved_reference_paths
    from operations.reference_update import installed_build_id
    from registry.models import Participant

    executor = MigrationExecutor(connection)
    assert not executor.migration_plan(executor.loader.graph.leaf_nodes())
    assert not Participant.objects.filter(email=state["during"]).exists()
    participant = Participant.objects.get(email=state["before"], status=Participant.Status.VERIFIED)
    assert participant.avatar and participant.avatar.storage.exists(participant.avatar.name)
    paths = resolved_reference_paths()
    actual_build = installed_build_id(paths.install_root)
    expected_builds = set(ReferenceSource.objects.exclude(installed_build_id="").values_list("installed_build_id", flat=True))
    expected_decompiles = set(ReferenceSource.objects.exclude(decompiled_build_id="").values_list("decompiled_build_id", flat=True))
    assert not expected_builds or expected_builds == {actual_build}
    for build in expected_decompiles:
        path = paths.decompiled_root(build)
        assert path and (path / ".tgsrr-build-id").read_text().strip() == build

    references = []
    for model in apps.get_models():
        for field in model._meta.concrete_fields:
            if isinstance(field, models.FileField):
                names = model._default_manager.exclude(**{field.name: ""}).values_list(field.name, flat=True)
                references.append(file_references(settings.MEDIA_ROOT, names))
    references.append(file_references(settings.AVATAR_QUARANTINE_ROOT, Participant.objects.exclude(
        avatar_review_path="",
    ).values_list("avatar_review_path", flat=True)))
    assert all(result["missing"] == 0 for result in references)

    client = Client(HTTP_HOST="127.0.0.1")
    assert client.post(reverse("registry:login"), {
        "username": participant.email, "password": state["account_password"],
    }).status_code == 302
    assert client.get(reverse("registry:account")).status_code == 200
    with running_recovery_app() as base:
        for path in ("/health/live/", "/static/registry/site.css"):
            with urlopen(base + path, timeout=5) as response:
                assert response.status == 200
        try:
            with urlopen(Request(base + "/signup/", headers={"Host": "testserver"}), timeout=5):
                raise AssertionError("The captured public staging signup gate unexpectedly opened.")
        except HTTPError as response:
            assert response.code in (403, 503)
    print(json.dumps({
        "restored_file_relationships": sum(result["checked"] for result in references),
        "installed_build": actual_build, "decompiled_builds": sorted(expected_decompiles),
        "account_login_verified": True, "public_signup_gate_preserved": True,
        "post_snapshot_signup_excluded": True,
    }), flush=True)


def restore_hosted(root, receipt, pg, port, password, secret, clean_env):
    stage = Path(r"G:\RatRace_Staging")
    receipt = receipt.resolve(strict=True)
    if not receipt.is_relative_to(stage / "backup-operations") or not receipt.name.startswith("hosted-online-rehearsal-"):
        raise ValueError("An exact protected hosted staging receipt is required.")
    evidence = json.loads(receipt.read_text(encoding="utf-8"))
    if evidence.get("state") != "captured" or not evidence.get("cleanup"):
        raise ValueError("The hosted capture and synthetic cleanup must be complete.")
    start = time.monotonic()
    package = verify_latest(stage / "backups")
    if package.name != evidence["package"]:
        raise ValueError("The target package is no longer the newest verified staging capture.")
    manifest = json.loads((package / "artifact.json").read_text(encoding="utf-8"))
    if manifest["consistency"] != "coordinated-postgresql-snapshot-and-files-v1" or manifest["release"] != evidence["release"]:
        raise ValueError("The package lacks the expected hosted coordination evidence.")
    print("Verified hosted package " + package.name, flush=True)
    restore = root / "restored"
    directories = ("media", "quarantine", "reference", "leaderboard", "release")
    for index, directory in enumerate(directories):
        key = f"files-{index}"
        assert manifest["sources"][key] == SOURCE_NAMES[index]
        print("Restoring hosted package root " + directory, flush=True)
        copy_tree(package / key, restore / directory)
        expected = {name[len(key) + 1:]: digest for name, digest in manifest["files"].items()
                    if name.startswith(key + "/") and name != key + "/"}
        assert inventory(restore / directory) == expected
    for name in ("protected.env", "protected-worker.env"):
        shutil.copyfile(package / name, root / name)
        assert digest(root / name) == manifest["files"][name]
    pg("pg_restore", "--exit-on-error", "--single-transaction", "--no-owner",
       "--no-privileges", "--dbname", RESTORED, str(package / "database.dump"), authenticate=True)
    state = root / "recovery-state.json"
    state.write_text(json.dumps({
        "port": port, "password": password, "secret": secret, "release": evidence["release"],
        "before": evidence["before"], "during": evidence["during"],
        "account_password": evidence.get("account_password", ACCOUNT_PASSWORD),
    }), encoding="utf-8")
    subprocess.run([sys.executable, __file__, "--verify-hosted", str(state)], env=clean_env,
                   check=True, timeout=120)
    print(json.dumps({"hosted_package": package.name, "entries": len(manifest["files"]),
                      "restore_seconds": round(time.monotonic() - start, 2)}), flush=True)


def restore_existing(root, backup_root, pg, port, password, secret, clean_env):
    start = time.monotonic()
    package = verify_latest(backup_root)
    manifest = json.loads((package / "artifact.json").read_text(encoding="utf-8"))
    restore = root / "restored"
    restore.mkdir()
    copy = root / "package-copy"
    shutil.copytree(package, copy)
    assert inventory(package) == inventory(copy)
    backups = [copy / "files-0", copy / "files-1"]
    for directory, destination in zip(backups, (restore / "media", restore / "private")):
        shutil.copytree(directory, destination)
        assert inventory(directory) == inventory(destination)
    quarantine = restore / "private" / "avatars"
    if quarantine.is_dir():
        shutil.copytree(quarantine, restore / "quarantine")
    else:
        (restore / "quarantine").mkdir()
    (restore / "reference" / "tgsrr_decompiled").mkdir(parents=True)
    (restore / "leaderboard").mkdir()
    pg("pg_restore", "--exit-on-error", "--single-transaction", "--no-owner",
       "--no-privileges", "--dbname", RESTORED, str(copy / "database.dump"), authenticate=True)
    release = manifest["release"]
    if not 7 <= len(release) <= 40 or any(letter not in "0123456789abcdef" for letter in release):
        raise ValueError("Backup release is not a commit identifier.")
    archived = subprocess.check_output(
        ["git", "archive", "--format=zip", release, "apps/website"], cwd=WEB.parents[1],
    )
    with zipfile.ZipFile(io.BytesIO(archived)) as archive:
        for item in archive.infolist():
            member = Path(item.filename)
            if item.is_dir():
                continue
            relative = member.relative_to(Path("apps") / "website")
            if ".." in relative.parts:
                raise ValueError("Unexpected path in release archive.")
            destination = restore / "release" / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(archive.read(item))
    state_path = root / "recovery-state.json"
    state_path.write_text(json.dumps({
        "port": port, "password": password, "secret": secret, "release": release,
    }), encoding="utf-8")
    subprocess.run(
        [sys.executable, __file__, "--verify-existing", str(state_path)],
        check=True, env=clean_env, timeout=120,
    )
    print(json.dumps({
        "existing_backup": package.name, "package_entries": len(manifest["files"]),
        "release": release, "restore_and_verify_seconds": round(time.monotonic() - start, 2),
    }))


def prepare_release(destination):
    repository = WEB.parents[1]
    paths = subprocess.check_output(
        ["git", "ls-files", "-z", "--", "apps/website"], cwd=repository,
    ).decode("utf-8").strip("\0").split("\0")
    paths = set(paths) | {"apps/website/config/file_checkpoint.py"}
    for item in sorted(paths):
        source = repository / item
        if not source.is_file() or source.is_symlink():
            raise ValueError("An application release file is missing or is a link.")
        target = destination / source.relative_to(WEB)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    (destination / "runtime-versions.json").write_text(json.dumps(runtime_versions()), encoding="utf-8")
    # Candidate ID describes the actual copied worktree, including uncommitted edits.
    payload = json.dumps(inventory(destination), sort_keys=True).encode()
    return hashlib.sha256(payload).hexdigest()[:12]


@contextmanager
def rehearsal_scratch(parent):
    root = Path(tempfile.mkdtemp(prefix="rr-online-backup-", dir=parent)).resolve(strict=True)
    if root.parent != parent or not root.name.startswith("rr-online-backup-"):
        raise ValueError("Unexpected scratch location.")
    try:
        yield root
    finally:
        shutil.rmtree(io_path(root))


def rehearse(scratch_parent, pg_bin, existing_backups=None, representative_backups=None,
             reference_source=None, leaderboard_source=None, hosted_receipt=None):
    with rehearsal_scratch(scratch_parent) as root:
        protect(root)
        (root / ".isolated-source").touch()
        password = secrets.token_urlsafe(32)
        secret = secrets.token_urlsafe(48)
        cluster = root / "postgres"
        bootstrap = root / "bootstrap.txt"
        bootstrap.write_text(password + "\n", encoding="ascii")
        with closing(socket.socket()) as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        if port < 49152:
            raise RuntimeError("The operating system did not allocate an isolated high port.")

        clean_env = {key: value for key, value in os.environ.items() if key.upper() in {
            "SYSTEMROOT", "WINDIR", "PATH", "TEMP", "TMP", "COMSPEC",
        }}
        password_env = dict(clean_env, PGHOST="127.0.0.1", PGPORT=str(port),
                            PGUSER="rrfixture", PGPASSWORD=password)

        def pg(tool, *arguments, authenticate=False):
            quiet = subprocess.DEVNULL if tool == "pg_ctl" else subprocess.PIPE
            result = subprocess.run(
                [str(pg_bin / (tool + ".exe")), *arguments],
                env=password_env if authenticate else clean_env, stdin=subprocess.DEVNULL,
                stdout=quiet, stderr=quiet, timeout=90, creationflags=subprocess.CREATE_NO_WINDOW,
            )
            if result.returncode:
                raise RuntimeError(
                    tool + ": " + (result.stderr or b"").decode(errors="replace").replace(password, "[redacted]")
                )

        pg("initdb", "-D", str(cluster), "-U", "rrfixture", "--auth=scram-sha-256",
           "--pwfile=" + str(bootstrap), "--locale=C", "--encoding=UTF8")
        bootstrap.unlink()
        try:
            pg("pg_ctl", "-D", str(cluster), "-l", str(root / "postgres.log"),
               "-o", f"-h 127.0.0.1 -p {port}", "-w", "start")
            with psycopg.connect(host="127.0.0.1", port=port, user="rrfixture",
                                 password=password, dbname="postgres", autocommit=True) as db:
                db.execute("CREATE DATABASE rr_online_source")
                db.execute("CREATE DATABASE rr_online_restore")
            if hosted_receipt:
                restore_hosted(root, hosted_receipt, pg, port, password, secret, clean_env)
                return
            if existing_backups:
                restore_existing(root, existing_backups, pg, port, password, secret, clean_env)
                return
            source = root / "source"
            restored = root / "restored"
            (root / "backups").mkdir()
            directories = ("media", "quarantine", "reference", "leaderboard", "release")
            for name in directories:
                (source / name).mkdir(parents=True)
            if representative_backups:
                prior = verify_latest(representative_backups)
                print("Verified representative staging package " + prior.name, flush=True)
                pg("pg_restore", "--exit-on-error", "--single-transaction", "--no-owner",
                   "--no-privileges", "--dbname", DATABASE, str(prior / "database.dump"), authenticate=True)
                for original, destination in (
                    (prior / "files-0", source / "media"),
                    (prior / "files-1" / "avatars", source / "quarantine"),
                    (reference_source, source / "reference"),
                    (leaderboard_source, source / "leaderboard"),
                ):
                    if original is not None and original.is_dir():
                        print("Copying isolated recovery root " + destination.name, flush=True)
                        copy_tree(original, destination, dirs_exist_ok=True)
                        assert inventory(original) == inventory(destination)
            (source / "reference" / "tgsrr_decompiled").mkdir(exist_ok=True)
            release_id = prepare_release(source / "release")
            values = dict(
                FILE_CHECKPOINT_COORDINATION="1", POSTGRES_HOST="127.0.0.1",
                POSTGRES_PORT=str(port), POSTGRES_DB=DATABASE, POSTGRES_USER="rrfixture",
                POSTGRES_PASSWORD=password, DJANGO_SECRET_KEY=secret, RELEASE_ID=release_id,
            )
            values.update({key: str(source / name) for key, name in zip(SOURCE_NAMES, directories)})
            environment = root / "source.env"
            environment.write_text("".join(f"{key}={value}\n" for key, value in values.items()), encoding="utf-8")
            django_settings(source, DATABASE, port, password, secret, release_id)
            source_account_count = 0
            if representative_backups:
                from administration.models import ReleaseConfiguration
                from registry.models import Participant
                source_account_count = Participant.objects.count()
                ReleaseConfiguration.objects.filter(pk=1).update(construction=False, registration=True)
            client = seed_source(source)
            print("Starting coordinated capture and concurrent signup checks", flush=True)
            package, capture_seconds, signup_seconds = capture_under_load(
                root, pg_bin, client, representative=representative_backups is not None,
            )
            restore_start = time.monotonic()
            pg("pg_restore", "--exit-on-error", "--single-transaction", "--no-owner",
               "--no-privileges", "--dbname", RESTORED, str(package / "database.dump"), authenticate=True)
            manifest = json.loads((package / "artifact.json").read_text(encoding="utf-8"))
            assert manifest["consistency"] == "coordinated-postgresql-snapshot-and-files-v1"
            for name in directories:
                index = directories.index(name)
                files = package / f"files-{index}"
                assert manifest["sources"][files.name] == SOURCE_NAMES[index]
                copy_tree(files, restored / name)
                assert inventory(files) == inventory(restored / name)
            assert digest(environment) == digest(package / "protected.env")
            recovered_config = read_environment(package / "protected.env")
            state_path = root / "recovery-state.json"
            state_path.write_text(json.dumps({
                "port": port, "password": recovered_config["POSTGRES_PASSWORD"],
                "secret": recovered_config["DJANGO_SECRET_KEY"],
                "release": recovered_config["RELEASE_ID"],
                "representative": representative_backups is not None,
                "source_account_count": source_account_count,
            }), encoding="utf-8")
            subprocess.run(
                [sys.executable, __file__, "--verify-restored", str(state_path)],
                check=True, env=clean_env, timeout=45,
            )
            print(json.dumps({
                "capture_seconds": round(capture_seconds, 2), "signup_seconds": round(signup_seconds, 2),
                "restore_seconds": round(time.monotonic() - restore_start, 2),
                "package_entries": len(manifest["files"]), "account_login_verified": True,
                "signup_probes_during_capture": 25, "liveness_probes_during_capture": 25,
                "release": release_id,
            }))
        finally:
            if (cluster / "postmaster.pid").exists():
                pg("pg_ctl", "-D", str(cluster), "-m", "fast", "-w", "stop")


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scratch-parent", type=Path)
    parser.add_argument("--pg-bin", type=Path)
    parser.add_argument("--verify-restored", type=Path)
    parser.add_argument("--existing-backups", type=Path)
    parser.add_argument("--verify-existing", type=Path)
    parser.add_argument("--verify-hosted", type=Path)
    parser.add_argument("--hosted-receipt", type=Path)
    parser.add_argument("--representative-backups", type=Path)
    parser.add_argument("--reference-source", type=Path)
    parser.add_argument("--leaderboard-source", type=Path)
    opts = parser.parse_args()
    if opts.verify_restored or opts.verify_existing or opts.verify_hosted:
        state_path = (opts.verify_restored or opts.verify_existing or opts.verify_hosted).resolve(strict=True)
        if state_path.name != "recovery-state.json" or not (state_path.parent / ".isolated-source").is_file():
            parser.error("Verification requires an isolated recovery state.")
        verify = (verify_hosted_application if opts.verify_hosted else
                  verify_existing_application if opts.verify_existing else verify_application)
        verify(state_path.parent / "restored", json.loads(state_path.read_text(encoding="utf-8")))
    elif opts.scratch_parent and opts.pg_bin:
        rehearse(opts.scratch_parent.resolve(strict=True), opts.pg_bin.resolve(strict=True),
                 opts.existing_backups.resolve(strict=True) if opts.existing_backups else None,
                 opts.representative_backups.resolve(strict=True) if opts.representative_backups else None,
                 opts.reference_source.resolve(strict=True) if opts.reference_source else None,
                 opts.leaderboard_source.resolve(strict=True) if opts.leaderboard_source else None,
                 opts.hosted_receipt.resolve(strict=True) if opts.hosted_receipt else None)
    else:
        parser.error("The scratch parent and PostgreSQL binaries are required.")
