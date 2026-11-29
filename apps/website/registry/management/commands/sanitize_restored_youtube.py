"""Offline restore prerequisite. Never contacts Google or modifies source backups."""
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from registry.models import StreamingAccount, StreamingMedia, YouTubeRevocation


class Command(BaseCommand):
    help = "Preview removal of restored YouTube connections and obsolete revocation jobs."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true")
        parser.add_argument("--isolated-restore", action="store_true")

    def handle(self, *args, **options):
        counts = {
            "accounts": StreamingAccount.objects.filter(provider="youtube").count(),
            "media": StreamingMedia.objects.filter(account__provider="youtube").count(),
            "revocations": YouTubeRevocation.objects.count(),
        }
        self.stdout.write(str(counts))
        if not options["apply"]:
            return
        if not options["isolated_restore"] or not getattr(settings, "YOUTUBE_RESTORE_SANITIZATION_ALLOWED", False):
            raise CommandError("Requires an isolated restore with YOUTUBE_RESTORE_SANITIZATION_ALLOWED=True; stop web and worker first.")
        with transaction.atomic():
            StreamingAccount.objects.filter(provider="youtube").delete()
            # Old jobs may revoke newer grants. Reconcile current requests separately.
            YouTubeRevocation.objects.all().delete()
        self.stdout.write("Restored YouTube data removed. Reconcile current deletion requests before reopening.")
