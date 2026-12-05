from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("analyzer", "0002_seed")]
    operations = [
        migrations.CreateModel(
            name="PatternRule",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100, unique=True)),
                ("pattern", models.CharField(max_length=500)),
                ("is_regex", models.BooleanField(default=False)),
                ("active", models.BooleanField(default=True)),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.AddField(
            model_name="analysislog",
            name="matched_rules",
            field=models.JSONField(blank=True, default=list),
        ),
    ]
