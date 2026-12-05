from django.test import override_settings
from rest_framework.test import APITestCase

from analyzer.models import AnalysisLog


@override_settings(API_KEY="test-key", USE_BERT=False)
class ApiTests(APITestCase):
    payload = {"subject": "Hi", "body": "Text", "address": "security@paypa1.com"}

    def test_requires_key(self):
        r = self.client.post("/api/analyze/", self.payload, format="json")
        self.assertIn(r.status_code, (401, 403))

    def test_analyze_and_log(self):
        r = self.client.post("/api/analyze/", self.payload, format="json",
                             HTTP_X_API_KEY="test-key")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["verdict"], "alert")
        self.assertEqual(r.data["closest_domain"], "paypal.com")
        self.assertEqual(AnalysisLog.objects.count(), 1)

    def test_bad_address(self):
        r = self.client.post("/api/analyze/", {"address": "nope"}, format="json",
                             HTTP_X_API_KEY="test-key")
        self.assertEqual(r.status_code, 400)

    def test_admin_pages_protected(self):
        for url in ["/api/logs/", "/api/stats/", "/api/domains/", "/api/settings/"]:
            self.assertIn(self.client.get(url).status_code, (401, 403))

    def test_pattern_rule_raises_alert(self):
        r = self.client.post(
            "/api/analyze/",
            {"address": "a@paypal.com", "body": "Your account has been suspended"},
            format="json", HTTP_X_API_KEY="test-key")
        self.assertEqual(r.data["verdict"], "alert")
        self.assertIn("Account threat", r.data["matched_rules"])
