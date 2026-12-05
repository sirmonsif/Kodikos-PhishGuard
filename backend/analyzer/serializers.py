import re

from rest_framework import serializers

from .detection import registrable_domain
from .models import AnalysisLog, PatternRule, RuleSettings, TrustedDomain


class AnalyzeSerializer(serializers.Serializer):
    address = serializers.CharField(max_length=320)
    subject = serializers.CharField(max_length=998, required=False, allow_blank=True, default="")
    body = serializers.CharField(max_length=200_000, required=False, allow_blank=True,
                                 default="", trim_whitespace=False)


class TrustedDomainSerializer(serializers.ModelSerializer):
    domain = serializers.CharField(max_length=253)

    class Meta:
        model = TrustedDomain
        fields = ["id", "domain", "created_at"]

    def validate_domain(self, value):
        try:
            value = registrable_domain(value)
        except ValueError as e:
            raise serializers.ValidationError(str(e))
        others = TrustedDomain.objects.filter(domain=value)
        if self.instance:
            others = others.exclude(pk=self.instance.pk)
        if others.exists():
            raise serializers.ValidationError("This domain is already trusted.")
        return value


class RuleSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = RuleSettings
        fields = ["threshold"]


class AnalysisLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalysisLog
        fields = "__all__"


class PatternRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = PatternRule
        fields = ["id", "name", "pattern", "is_regex", "active"]

    def validate(self, data):
        pattern = data.get("pattern", getattr(self.instance, "pattern", ""))
        if data.get("is_regex", getattr(self.instance, "is_regex", False)):
            try:
                re.compile(pattern)
            except re.error as e:
                raise serializers.ValidationError({"pattern": f"Invalid regex: {e}"})
        return data
