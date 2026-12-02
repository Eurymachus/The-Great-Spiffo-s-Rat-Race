from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("administration", "0005_releaseconfiguration_youtube_connect_and_more")]

    operations = [
        migrations.AddField(
            model_name="releaseconfiguration",
            name="rules",
            field=models.BooleanField(
                "Rules", default=False,
                help_text="Open Rules and Exploits pages and their navigation links.",
            ),
        ),
        migrations.AddField(
            model_name="releaseconfiguration",
            name="rules_admin_preview",
            field=models.BooleanField("Allow admin preview", default=False),
        ),
    ]
