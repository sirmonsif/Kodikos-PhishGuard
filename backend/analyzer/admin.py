from django.contrib import admin

from .models import AnalysisLog, PatternRule, RuleSettings, TrustedDomain

admin.site.register([TrustedDomain, RuleSettings, PatternRule])


@admin.register(AnalysisLog)
class AnalysisLogAdmin(admin.ModelAdmin):
    list_display = ["created_at", "address", "verdict", "closest_domain", "score"]
    list_filter = ["verdict"]
    search_fields = ["address", "subject", "domain"]
