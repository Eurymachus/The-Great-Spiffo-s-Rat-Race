from django.db import migrations
from django.db.models import Exists, OuterRef, Q, Subquery


def restore_primary_channels(apps, schema_editor):
    alias = schema_editor.connection.alias
    participants = apps.get_model("registry", "Participant").objects.using(alias)
    channels = apps.get_model("registry", "StreamingAccount").objects.using(alias)
    eligible = channels.filter(
        participant_id=OuterRef("pk"),
        provider__in=("twitch", "youtube"),
        status="connected",
    ).order_by("connected_at", "pk")
    participants.filter(Q(Exists(eligible)) | Q(primary_streaming_account__isnull=False)).exclude(
        Exists(eligible.filter(pk=OuterRef("primary_streaming_account_id")))
    ).update(primary_streaming_account_id=Subquery(eligible.values("pk")[:1]))


class Migration(migrations.Migration):
    dependencies = [("registry", "0004_workshop_mod_variants")]
    operations = [migrations.RunPython(restore_primary_channels, migrations.RunPython.noop)]
