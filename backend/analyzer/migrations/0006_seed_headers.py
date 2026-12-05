from django.db import migrations

HEADERS = [
    ("Windows executable (MZ)", "4D5A"),
    ("Linux executable (ELF)", "7F454C46"),
    ("macOS executable (Mach-O)", "CFFAEDFE"),
    ("Script (shebang)", "2321"),
    ("Windows shortcut (LNK)", "4C00000001140200"),
]


def seed(apps, schema_editor):
    HeaderRule = apps.get_model("analyzer", "HeaderRule")
    for name, value in HEADERS:
        HeaderRule.objects.get_or_create(name=name, defaults={"value": value, "is_hex": True})


class Migration(migrations.Migration):
    dependencies = [("analyzer", "0005_applications")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
