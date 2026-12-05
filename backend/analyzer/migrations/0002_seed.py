from django.db import migrations

DOMAINS = """paypal.com google.com facebook.com amazon.com microsoft.com apple.com
netflix.com instagram.com linkedin.com binance.com whatsapp.com twitter.com youtube.com
baridimob.dz poste.dz ooredoo.dz djezzy.dz mobilis.dz""".split()


def seed(apps, schema_editor):
    TrustedDomain = apps.get_model("analyzer", "TrustedDomain")
    for domain in DOMAINS:
        TrustedDomain.objects.get_or_create(domain=domain)
    apps.get_model("analyzer", "RuleSettings").objects.get_or_create(pk=1)


class Migration(migrations.Migration):
    dependencies = [("analyzer", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
