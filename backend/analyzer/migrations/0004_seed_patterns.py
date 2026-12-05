from django.db import migrations

RULES = [
    ('Urgent action', r'\b(urgent(ly)?|immediately|within 24 hours)\b'),
    ('Account threat', r'account\b.{0,40}\b(suspended|locked|limited|disabled)'),
    ('Credential request', r'\b(verify|confirm|update|reset)\b.{0,30}\b(password|account|identity|login)\b'),
    ('Link to IP address', r'https?://\d{1,3}(\.\d{1,3}){3}'),
    ('Prize scam', r"\b(you(\s+have|'ve)? won|claim your (prize|reward|gift))\b"),
    ('French credential request', r'\b(vérifiez|confirmez|mettez à jour)\b.{0,30}\b(compte|mot de passe|identité)\b'),
]


def seed(apps, schema_editor):
    PatternRule = apps.get_model("analyzer", "PatternRule")
    for name, pattern in RULES:
        PatternRule.objects.get_or_create(name=name, defaults={"pattern": pattern, "is_regex": True})


class Migration(migrations.Migration):
    dependencies = [("analyzer", "0003_pattern_rules")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
