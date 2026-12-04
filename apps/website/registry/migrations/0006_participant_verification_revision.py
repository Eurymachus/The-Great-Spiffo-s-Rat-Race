from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("registry", "0005_restore_primary_streaming_channels")]
    operations = [
        migrations.AddField(
            model_name="participant",
            name="verification_revision",
            field=models.UUIDField(blank=True, editable=False, null=True),
        ),
    ]
