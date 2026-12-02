from django.db import migrations, models
from django.db.models import Q


def stock_rules_pages(apps, schema_editor):
    return apps.get_model("pages", "Page").objects.using(schema_editor.connection.alias).filter(
        Q(slug="challenge-rules", public_path="rules")
        | Q(slug="exploits", public_path="exploits")
    )


def use_rules_release(apps, schema_editor):
    stock_rules_pages(apps, schema_editor).update(required_release="rules")


def restore_rr2_release(apps, schema_editor):
    stock_rules_pages(apps, schema_editor).filter(required_release="rules").update(required_release="rr2")


class Migration(migrations.Migration):
    dependencies = [
        ("pages", "0001_launch_schema"),
        ("administration", "0006_releaseconfiguration_rules"),
    ]

    operations = [
        migrations.AlterField(
            model_name="page",
            name="required_release",
            field=models.CharField(
                max_length=16, blank=True, default="",
                choices=[("", "Always available"), ("rr2", "Rat Race 2.0"), ("rules", "Rules")],
                help_text="Keep this page and its navigation hidden until the selected release is enabled.",
            ),
        ),
        migrations.RunPython(use_rules_release, restore_rr2_release),
    ]
