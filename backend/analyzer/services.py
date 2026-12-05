from django.conf import settings

from .detection import analyze_domain, extract_domain
from .models import AnalysisLog, PatternRule, RuleSettings, TrustedDomain
from .patterns import find_matches


def analyze_email(address, subject="", body=""):
    domain = extract_domain(address)
    trusted = list(TrustedDomain.objects.values_list("domain", flat=True))
    result = analyze_domain(domain, trusted, RuleSettings.load().threshold)

    if settings.USE_BERT and trusted and domain not in trusted:
        from .bert import best_match

        score, closest = best_match(domain, trusted)
        result.update(bert_score=round(score, 4), bert_closest_domain=closest,
                      bert_threshold=settings.BERT_THRESHOLD)
        if score >= settings.BERT_THRESHOLD:
            result["verdict"] = "alert"

    rules = PatternRule.objects.filter(active=True).values_list("name", "pattern", "is_regex")
    matched = find_matches(rules, subject, body)
    reasons = []
    if result["verdict"] == "alert":
        reasons.append("Suspicious sender domain")
    if matched:
        result["verdict"] = "alert"
        reasons += [f"Pattern: {name}" for name in matched]
    result.update(matched_rules=matched, reasons=reasons)

    AnalysisLog.objects.create(
        address=address, subject=subject, body=body, domain=domain,
        verdict=result["verdict"], closest_domain=result["closest_domain"] or "",
        score=result["score"], threshold=result["threshold"],
        bert_score=result.get("bert_score"), matched_rules=matched,
    )
    return result
