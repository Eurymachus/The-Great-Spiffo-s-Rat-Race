from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("registry", "0006_participant_verification_revision")]
    operations = [
        migrations.AddField(
            model_name="participant",
            name="last_page_activity_at",
            field=models.DateTimeField(blank=True, editable=False, null=True),
        ),
    ]
