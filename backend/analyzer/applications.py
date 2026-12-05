"""Job application API: submit, scan, list, download."""
import re

from django.conf import settings
from django.http import FileResponse
from rest_framework import mixins, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework.response import Response

from .cvscan import MAX_SIZE, header_bytes, scan, sha256
from .models import HashRule, HeaderRule, JobApplication, PatternRule
from .patterns import find_matches
from .permissions import HasApiKeyOrIsAdmin


class ApplicationSerializer(serializers.ModelSerializer):
    cv = serializers.FileField(write_only=True)

    class Meta:
        model = JobApplication
        fields = "__all__"
        read_only_fields = ["cv_name", "cv_size", "cv_sha256", "verdict", "reasons"]

    def validate_phone(self, value):
        if not re.fullmatch(r"\+?[0-9 ().-]{6,30}", value):
            raise serializers.ValidationError("Invalid phone number.")
        return value

    def validate_cv(self, f):
        if f.size > MAX_SIZE:
            raise serializers.ValidationError("CV must be 5 MB or smaller.")
        return f

    def create(self, data):
        f = data.pop("cv")
        content = f.read()
        digest = sha256(content)
        headers = [(r.name, header_bytes(r.value, r.is_hex))
                   for r in HeaderRule.objects.filter(active=True)]
        hashes = HashRule.objects.filter(active=True).values_list("name", "sha256")
        reasons = scan(f.name, content, hashes, headers)
        patterns = PatternRule.objects.filter(active=True).values_list("name", "pattern", "is_regex")
        reasons += [f"Pattern: {n}" for n in
                    find_matches(patterns, data["position"], data.get("description", ""))]

        # Stored under its hash, outside any public URL.
        settings.CV_DIR.mkdir(exist_ok=True)
        (settings.CV_DIR / f"{digest}.bin").write_bytes(content)
        return JobApplication.objects.create(
            **data, cv_name=f.name[:255], cv_size=len(content), cv_sha256=digest,
            reasons=reasons, verdict="alert" if reasons else "safe")


class ApplicationViewSet(mixins.CreateModelMixin, mixins.ListModelMixin,
                         mixins.DestroyModelMixin, viewsets.GenericViewSet):
    queryset = JobApplication.objects.all()
    serializer_class = ApplicationSerializer

    def get_permissions(self):
        return [HasApiKeyOrIsAdmin() if self.action == "create" else IsAdminUser()]

    @action(detail=True)
    def download(self, request, pk=None):
        item = self.get_object()
        path = settings.CV_DIR / f"{item.cv_sha256}.bin"
        # A rule added after submission also blocks the download.
        blocked = HashRule.objects.filter(active=True, sha256=item.cv_sha256).exists()
        if item.verdict != "safe" or blocked or not path.exists():
            return Response({"detail": "This file is not available."}, status=403)
        return FileResponse(path.open("rb"), as_attachment=True, filename=item.cv_name,
                            content_type="application/octet-stream")

    @action(detail=True, methods=["post"])
    def block(self, request, pk=None):
        item = self.get_object()
        HashRule.objects.update_or_create(
            sha256=item.cv_sha256,
            defaults={"name": f"Blocked: {item.cv_name}"[:100], "active": True})
        same = JobApplication.objects.filter(cv_sha256=item.cv_sha256)
        for other in same:
            if not any(r.startswith("Known bad hash") for r in other.reasons):
                other.reasons = [*other.reasons, "Known bad hash: blocked by admin"]
            other.verdict = "alert"
            other.save(update_fields=["reasons", "verdict"])
        return Response({"blocked": same.count()})


class PublicApplyView(APIView):
    """Public form. The applicant is never told the verdict."""
    authentication_classes = []
    permission_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "apply"

    def post(self, request):
        s = ApplicationSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        s.save()
        return Response({"detail": "Application received."}, status=201)


class HashRuleSerializer(serializers.ModelSerializer):
    sha256 = serializers.CharField(max_length=64)

    class Meta:
        model = HashRule
        fields = ["id", "name", "sha256", "active"]

    def validate_sha256(self, value):
        value = value.strip().lower()
        if not re.fullmatch(r"[0-9a-f]{64}", value):
            raise serializers.ValidationError("A SHA-256 hash has 64 hexadecimal characters.")
        others = HashRule.objects.filter(sha256=value)
        if self.instance:
            others = others.exclude(pk=self.instance.pk)
        if others.exists():
            raise serializers.ValidationError("This hash already exists.")
        return value


class HeaderRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = HeaderRule
        fields = ["id", "name", "value", "is_hex", "active"]

    def validate(self, data):
        value = data.get("value", getattr(self.instance, "value", ""))
        is_hex = data.get("is_hex", getattr(self.instance, "is_hex", False))
        try:
            header_bytes(value, is_hex)
        except ValueError:
            raise serializers.ValidationError({"value": "Invalid header value."})
        return data


class HashRuleViewSet(viewsets.ModelViewSet):
    queryset = HashRule.objects.all()
    serializer_class = HashRuleSerializer
    pagination_class = None


class HeaderRuleViewSet(viewsets.ModelViewSet):
    queryset = HeaderRule.objects.all()
    serializer_class = HeaderRuleSerializer
    pagination_class = None
