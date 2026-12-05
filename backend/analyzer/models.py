from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class TrustedDomain(models.Model):
    domain = models.CharField(max_length=253, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["domain"]

    def __str__(self):
        return self.domain


class RuleSettings(models.Model):
    """Single row holding the alert threshold."""
    threshold = models.FloatField(
        default=0.65, validators=[MinValueValidator(0.0), MaxValueValidator(1.0)])

    @classmethod
    def load(cls):
        return cls.objects.get_or_create(pk=1)[0]


class AnalysisLog(models.Model):
    VERDICTS = [("safe", "Safe"), ("alert", "Alert")]

    address = models.CharField(max_length=320)
    subject = models.CharField(max_length=998, blank=True)
    body = models.TextField(blank=True)
    domain = models.CharField(max_length=253)
    verdict = models.CharField(max_length=5, choices=VERDICTS, db_index=True)
    closest_domain = models.CharField(max_length=253, blank=True)
    score = models.FloatField()
    threshold = models.FloatField()
    bert_score = models.FloatField(null=True, blank=True)
    matched_rules = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at", "-id"]


class PatternRule(models.Model):
    name = models.CharField(max_length=100, unique=True)
    pattern = models.CharField(max_length=500)
    is_regex = models.BooleanField(default=False)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class HashRule(models.Model):
    name = models.CharField(max_length=100)
    sha256 = models.CharField(max_length=64, unique=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]


class HeaderRule(models.Model):
    name = models.CharField(max_length=100, unique=True)
    value = models.CharField(max_length=64)
    is_hex = models.BooleanField(default=False)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]


class JobApplication(models.Model):
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    position = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    cv_name = models.CharField(max_length=255)
    cv_size = models.PositiveIntegerField()
    cv_sha256 = models.CharField(max_length=64, db_index=True)
    verdict = models.CharField(max_length=5, choices=AnalysisLog.VERDICTS, db_index=True)
    reasons = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
