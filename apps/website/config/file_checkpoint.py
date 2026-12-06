"""PostgreSQL coordination for recoverable filesystem mutations."""

from contextlib import contextmanager
from contextvars import ContextVar

import psycopg
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.http import HttpResponse
from django.urls import Resolver404, resolve


LOCK_KEY = 0x52415446494C4553
_writer_connection = ContextVar("checkpoint_writer_connection", default=None)
FILE_ROUTES = {
    "registry:upload_avatar", "registry:delete_avatar",
    "admin:branding_managedimage_library",
    "admin:registry_participant_avatar_approve", "admin:registry_participant_avatar_decline",
}
FILE_ADMIN_MODELS = {
    "branding.managedimage", "branding.sitebranding",
    "registry.participant", "zomboid_catalogue.catalogueasset",
}


class FileCheckpointBusy(RuntimeError):
    pass


def coordination_enabled():
    return getattr(settings, "FILE_CHECKPOINT_COORDINATION", False)


def require_file_writer():
    if coordination_enabled():
        connection = _writer_connection.get()
        if connection is None:
            raise RuntimeError("Filesystem mutation outside the recovery checkpoint fence.")
        connection.execute("SELECT 1")


class CheckpointStorage(FileSystemStorage):
    def _save(self, name, content):
        require_file_writer()
        return super()._save(name, content)

    def delete(self, name):
        require_file_writer()
        return super().delete(name)

    def _open(self, name, mode="rb"):
        if any(flag in mode for flag in "wax+"):
            require_file_writer()
        return super()._open(name, mode)


class FileCheckpointMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not coordination_enabled() or request.method in {"GET", "HEAD", "OPTIONS"}:
            return self.get_response(request)
        try:
            route = resolve(request.path_info, getattr(request, "urlconf", None))
        except Resolver404:
            return self.get_response(request)
        model_admin = getattr(route.func, "model_admin", None)
        file_admin = model_admin is not None and model_admin.model._meta.label_lower in FILE_ADMIN_MODELS
        if not file_admin and route.view_name not in FILE_ROUTES:
            return self.get_response(request)
        try:
            with file_writer():
                return self.get_response(request)
        except FileCheckpointBusy:
            return HttpResponse(
                "File changes are temporarily paused for a recovery checkpoint.",
                status=503, headers={"Retry-After": "30"},
            )


def checkpoint_connection():
    database = settings.DATABASES["default"]
    if database["ENGINE"] != "django.db.backends.postgresql":
        raise RuntimeError("File checkpoints require PostgreSQL.")
    return psycopg.connect(
        dbname=database["NAME"], host=database["HOST"], port=database["PORT"],
        user=database["USER"], password=database["PASSWORD"],
        sslmode=database.get("OPTIONS", {}).get("sslmode", "prefer"),
        autocommit=True, connect_timeout=5,
    )


@contextmanager
def file_writer():
    """Hold the shared fence through both the filesystem and database commits."""
    if not coordination_enabled() or _writer_connection.get() is not None:
        yield
        return

    with checkpoint_connection() as connection:
        acquired = connection.execute(
            "SELECT pg_try_advisory_lock_shared(%s)", (LOCK_KEY,),
        ).fetchone()[0]
        if not acquired:
            raise FileCheckpointBusy("A recovery checkpoint is in progress.")
        token = _writer_connection.set(connection)
        try:
            yield
        finally:
            _writer_connection.reset(token)


@contextmanager
def exported_snapshot():
    """Acquire the exclusive fence before establishing the database snapshot."""
    if not coordination_enabled() or _writer_connection.get() is not None:
        raise RuntimeError("A coordinated writer configuration is required.")

    with checkpoint_connection() as connection:
        acquired = connection.execute(
            "SELECT pg_try_advisory_lock(%s)", (LOCK_KEY,),
        ).fetchone()[0]
        if not acquired:
            raise FileCheckpointBusy("A file writer or another checkpoint is active.")
        with connection.transaction():
            connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            snapshot = connection.execute("SELECT pg_export_snapshot()").fetchone()[0]
            yield snapshot, connection
