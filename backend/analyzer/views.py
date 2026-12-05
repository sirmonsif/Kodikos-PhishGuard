from datetime import timedelta

from django.conf import settings
from django.db.models import Count, F, Q
from django.utils import timezone
from rest_framework import mixins, viewsets
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from .models import AnalysisLog, PatternRule, RuleSettings, TrustedDomain
from .permissions import HasApiKeyOrIsAdmin
from .serializers import (AnalysisLogSerializer, AnalyzeSerializer, PatternRuleSerializer,
                          RuleSettingsSerializer, TrustedDomainSerializer)
from .services import analyze_email


class LoginView(ObtainAuthToken):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"


@api_view(["POST"])
@permission_classes([HasApiKeyOrIsAdmin])
def analyze(request):
    data = AnalyzeSerializer(data=request.data)
    data.is_valid(raise_exception=True)
    try:
        return Response(analyze_email(**data.validated_data))
    except ValueError as e:
        return Response({"detail": str(e)}, status=400)


class TrustedDomainViewSet(viewsets.ModelViewSet):
    queryset = TrustedDomain.objects.all()
    serializer_class = TrustedDomainSerializer
    pagination_class = None


class PatternRuleViewSet(viewsets.ModelViewSet):
    queryset = PatternRule.objects.all()
    serializer_class = PatternRuleSerializer
    pagination_class = None


@api_view(["GET", "PUT"])
def rule_settings(request):
    obj = RuleSettings.load()
    if request.method == "PUT":
        s = RuleSettingsSerializer(obj, data=request.data)
        s.is_valid(raise_exception=True)
        s.save()
    return Response(RuleSettingsSerializer(obj).data)


class LogViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = AnalysisLogSerializer

    def get_queryset(self):
        qs = AnalysisLog.objects.all()
        verdict = self.request.query_params.get("verdict")
        search = self.request.query_params.get("search")
        if verdict in ("safe", "alert"):
            qs = qs.filter(verdict=verdict)
        if search:
            qs = qs.filter(Q(address__icontains=search) | Q(subject__icontains=search))
        return qs


@api_view(["GET"])
def stats(request):
    logs = AnalysisLog.objects.all()
    today = timezone.localdate()
    days = []
    for offset in range(6, -1, -1):
        day = today - timedelta(days=offset)
        day_logs = logs.filter(created_at__date=day)
        days.append({"date": day.isoformat(), "total": day_logs.count(),
                     "alerts": day_logs.filter(verdict="alert").count()})
    # Only domain-based alerts count as imitation, not pattern-only ones.
    imitations = logs.filter(
        Q(score__gte=F("threshold")) | Q(bert_score__gte=settings.BERT_THRESHOLD),
        verdict="alert",
    ).exclude(closest_domain=F("domain")).exclude(closest_domain="")
    targets = (imitations.values("closest_domain")
               .annotate(count=Count("id")).order_by("-count")[:5])
    return Response({
        "total": logs.count(),
        "alerts": logs.filter(verdict="alert").count(),
        "safe": logs.filter(verdict="safe").count(),
        "days": days,
        "top_targets": list(targets),
    })
