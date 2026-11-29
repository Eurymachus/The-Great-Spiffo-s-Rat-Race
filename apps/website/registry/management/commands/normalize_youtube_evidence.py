"""Preview or remove redundant metadata from submitted YouTube references."""
from django.core.management.base import BaseCommand
from django.db import transaction
from registry.models import LegacyRunSubmission, RunSubmission, RunSubmissionEvidenceRevision


class Command(BaseCommand):
    help = "Preview minimal YouTube evidence conversion; use --apply after backup."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true")

    def handle(self, *args, **options):
        with transaction.atomic():
            for model in (LegacyRunSubmission, RunSubmission, RunSubmissionEvidenceRevision):
                rows = model.objects.order_by("pk")
                if options["apply"]:
                    rows = rows.select_for_update()
                count = 0
                for row in rows.iterator():
                    changed = row.normalize_evidence()
                    if changed:
                        count += 1
                        if options["apply"]:
                            row.save(update_fields=changed)
                self.stdout.write(f"{model.__name__}: {count} {'updated' if options['apply'] else 'would change'}")
