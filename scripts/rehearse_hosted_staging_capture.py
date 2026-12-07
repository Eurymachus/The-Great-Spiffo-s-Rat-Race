"""Validate the deployed staging writer fence without changing its public gates."""
import io
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time
from unittest.mock import patch
from urllib.request import Request, urlopen

from host_artifacts import checked, read_environment
from rehearse_online_backup import signup


ROOT = Path(r"G:\RatRace_Staging")


def main(release):
    if len(release) != 8 or any(char not in "0123456789abcdef" for char in release):
        raise ValueError("An exact staging release is required.")
    state = checked(ROOT / "backup-operations" / f"paired-deploy-{release}")
    values = read_environment(state / "staging.env")
    if (
        values.get("POSTGRES_HOST") != "127.0.0.1" or values.get("POSTGRES_PORT") != "5433"
        or values.get("RELEASE_ID") != release or values.get("FILE_CHECKPOINT_COORDINATION") != "1"
        or values.get("DJANGO_SETTINGS_MODULE") != "config.settings_windows_staging"
    ):
        raise ValueError("Expected the coordinated staging configuration.")
    sys.path.insert(0, str(checked(ROOT / "releases" / release / "apps/website")))
    child_env = dict(os.environ)
    os.environ.update(values)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.dont_write_bytecode = True

    import django
    django.setup()
    from config import middleware
    from config.file_checkpoint import LOCK_KEY, checkpoint_connection, file_writer
    from django.core.files.uploadedfile import SimpleUploadedFile
    from django.db import transaction
    from django.test import Client, override_settings
    from django.urls import reverse
    from PIL import Image
    from registry.models import Participant
    from registry.tokens import create_verification_token

    client_args = {"HTTP_HOST": "dev.tgsrr.com", "HTTP_X_FORWARDED_PROTO": "https",
                   "REMOTE_ADDR": "192.0.2." + str(10 + secrets.randbelow(230))}
    actor = Client(**client_args)
    prefix = "hosted" + secrets.token_hex(4)
    marker = state / f"hosted-online-rehearsal-{prefix[6:]}.json"
    before, during = (prefix + tag for tag in ("before", "during"))
    accounts = [before + "@example.invalid", during + "@example.invalid"]
    account_password = secrets.token_urlsafe(24) + "!a1"
    saved = {"release": release, "before": accounts[0], "during": accounts[1], "state": "prepared",
             "account_password": account_password}
    marker.write_text(json.dumps(saved), encoding="utf-8")
    protected_enabled = middleware.enabled

    def rehearsal_gate(control, *args, **kwargs):
        if control in {"registration", "construction"}:
            return control == "registration"
        return protected_enabled(control, *args, **kwargs)

    def probe():
        request = Request("http://127.0.0.1:8009/health/ready/", headers={
            "Host": "dev.tgsrr.com", "X-Forwarded-Proto": "https",
        })
        with urlopen(request, timeout=5) as response:
            data = json.load(response)
        assert data["status"] == "ready" and data["file_checkpoint_coordination"]
        assert data["release"] == release and not data["features"]["registration"]

    def discard_synthetic_accounts():
        with transaction.atomic():
            for participant in Participant.objects.select_for_update().filter(email__in=accounts):
                participant.delete()

    proc = None
    try:
        with override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"), patch.object(
            middleware, "enabled", side_effect=rehearsal_gate,
        ):
            probe()
            signup(Client(**client_args), before, account_password)
            participant = Participant.objects.get(email=accounts[0])
            verified = actor.get(reverse("registry:verify", kwargs={"token": create_verification_token(participant)}))
            assert verified.status_code == 200
            participant.refresh_from_db()
            assert participant.status == Participant.Status.VERIFIED
            actor.force_login(participant)
            image = io.BytesIO()
            Image.new("RGB", (96, 96), color="#345678").save(image, format="PNG")
            upload = SimpleUploadedFile("hosted-rehearsal.png", image.getvalue(), content_type="image/png")
            with patch("registry.avatar_moderation.moderate_avatar", return_value=("approved", "staging rehearsal")):
                assert actor.post(reverse("registry:upload_avatar"), {"avatar": upload}).status_code == 302
            participant.refresh_from_db()
            assert participant.avatar and participant.avatar.storage.exists(participant.avatar.name)
            print("Prepared the synthetic staging account and avatar.", flush=True)
            runner = Path(__file__).resolve().parents[1] / "deployment/windows/Run-RatRaceStagingBackup.ps1"
            start = time.monotonic()
            proc = subprocess.Popen(
                ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                 str(runner), "-Mode", "OnlineCapture"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=child_env,
            )
            with checkpoint_connection() as observer:
                while time.monotonic() - start < 90:
                    locked = observer.execute(
                        "SELECT EXISTS (SELECT FROM pg_locks WHERE locktype='advisory' "
                        "AND database=(SELECT oid FROM pg_database WHERE datname=current_database()) "
                        "AND classid=%s AND objid=%s AND mode='ExclusiveLock' AND granted)",
                        (LOCK_KEY >> 32, LOCK_KEY & 0xffffffff),
                    ).fetchone()[0]
                    if locked:
                        break
                    if proc.poll() is not None:
                        raise RuntimeError("Hosted launcher exited before acquiring its PostgreSQL fence.")
                    time.sleep(0.2)
                else:
                    raise RuntimeError("Hosted coordinator did not acquire the file checkpoint fence.")
            assert actor.post(reverse("registry:delete_avatar")).status_code == 503
            assert actor.post(reverse("registry:upload_avatar"), {}).status_code == 503
            test_client = Client(**client_args)
            for _ in range(25):
                assert test_client.get(reverse("registry:register")).status_code == 200
            signup_seconds = signup(test_client, during, account_password)
            assert Participant.objects.filter(email=accounts[1]).exists()
            with checkpoint_connection() as observer:
                assert not observer.execute(
                    "SELECT pg_try_advisory_lock_shared(%s)", (LOCK_KEY,),
                ).fetchone()[0]
            print(json.dumps({"concurrent_signup_seconds": round(signup_seconds, 2),
                              "signup_probes": 25, "file_mutations_deferred": 2}), flush=True)
            while proc.poll() is None:
                probe()
                time.sleep(5)
            stdout, stderr = proc.communicate()
            if proc.returncode:
                raise RuntimeError("Hosted capture failed: " + stderr.decode(errors="replace")[-280:])
            package = stdout.decode().strip().splitlines()[-1]
            assert package.startswith("backup-")
            saved.update(state="captured", package=package, capture_seconds=round(time.monotonic() - start, 2),
                         signup_seconds=round(signup_seconds, 2), signup_probes=25)
            assert actor.post(reverse("registry:delete_avatar")).status_code == 302
            participant.refresh_from_db()
            assert not participant.avatar
            with file_writer():
                discard_synthetic_accounts()
            saved["cleanup"] = not Participant.objects.filter(email__in=accounts).exists()
            assert saved["cleanup"]
            marker.write_text(json.dumps(saved), encoding="utf-8")
            print(json.dumps({key: value for key, value in saved.items()
                              if key not in {"before", "during", "account_password"}}))
    finally:
        if proc is not None and proc.poll() is None:
            proc.communicate(timeout=3600)
        if not saved.get("cleanup"):
            for participant in Participant.objects.filter(email__in=accounts):
                if participant.avatar:
                    with file_writer():
                        from registry.avatar_moderation import remove_avatar
                        remove_avatar(participant)
            with file_writer():
                discard_synthetic_accounts()


if __name__ == "__main__":
    main(sys.argv[1])
