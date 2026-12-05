import django.core.validators
from django.db import migrations, models


def pk():
    return models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="TrustedDomain",
            fields=[
                ("id", pk()),
                ("domain", models.CharField(max_length=253, unique=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["domain"]},
        ),
        migrations.CreateModel(
            name="RuleSettings",
            fields=[
                ("id", pk()),
                ("threshold", models.FloatField(default=0.65, validators=[
                    django.core.validators.MinValueValidator(0.0),
                    django.core.validators.MaxValueValidator(1.0)])),
            ],
        ),
        migrations.CreateModel(
            name="AnalysisLog",
            fields=[
                ("id", pk()),
                ("address", models.CharField(max_length=320)),
                ("subject", models.CharField(blank=True, max_length=998)),
                ("body", models.TextField(blank=True)),
                ("domain", models.CharField(max_length=253)),
                ("verdict", models.CharField(choices=[("safe", "Safe"), ("alert", "Alert")], db_index=True, max_length=5)),
                ("closest_domain", models.CharField(blank=True, max_length=253)),
                ("score", models.FloatField()),
                ("threshold", models.FloatField()),
                ("bert_score", models.FloatField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
            ],
            options={"ordering": ["-created_at", "-id"]},
        ),
    ]
