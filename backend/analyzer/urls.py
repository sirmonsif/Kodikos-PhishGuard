from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import applications, views

router = DefaultRouter()
router.register("domains", views.TrustedDomainViewSet)
router.register("patterns", views.PatternRuleViewSet)
router.register("applications", applications.ApplicationViewSet)
router.register("hashes", applications.HashRuleViewSet)
router.register("headers", applications.HeaderRuleViewSet)
router.register("logs", views.LogViewSet, basename="log")

urlpatterns = [
    path("login/", views.LoginView.as_view()),
    path("analyze/", views.analyze),
    path("apply/", applications.PublicApplyView.as_view()),
    path("settings/", views.rule_settings),
    path("stats/", views.stats),
    path("", include(router.urls)),
]
