from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("analyzer", "0004_seed_patterns")]
    operations = [
        migrations.CreateModel(
            name="HashRule",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100)),
                ("sha256", models.CharField(max_length=64, unique=True)),
                ("active", models.BooleanField(default=True)),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="HeaderRule",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100, unique=True)),
                ("value", models.CharField(max_length=64)),
                ("is_hex", models.BooleanField(default=False)),
                ("active", models.BooleanField(default=True)),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="JobApplication",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("full_name", models.CharField(max_length=150)),
                ("email", models.EmailField(max_length=254)),
                ("phone", models.CharField(max_length=30)),
                ("position", models.CharField(max_length=150)),
                ("description", models.TextField(blank=True)),
                ("cv_name", models.CharField(max_length=255)),
                ("cv_size", models.PositiveIntegerField()),
                ("cv_sha256", models.CharField(db_index=True, max_length=64)),
                ("verdict", models.CharField(choices=[("safe", "Safe"), ("alert", "Alert")], db_index=True, max_length=5)),
                ("reasons", models.JSONField(blank=True, default=list)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["-created_at", "-id"]},
        ),
    ]
