from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("administration", "0006_releaseconfiguration_rules")]

    operations = [
        migrations.AddField(
            model_name="releaseconfiguration",
            name="ip_preview_enabled",
            field=models.BooleanField(default=False, verbose_name="Enable IP preview"),
        ),
        migrations.AddField(
            model_name="releaseconfiguration",
            name="ip_preview_addresses",
            field=models.TextField(blank=True, max_length=4096, verbose_name="Public IP addresses"),
        ),
    ]
