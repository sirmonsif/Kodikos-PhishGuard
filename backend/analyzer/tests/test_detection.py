import unittest

from analyzer.detection import analyze_domain, extract_domain, sim

TRUSTED = """paypal.com google.com facebook.com amazon.com microsoft.com apple.com
netflix.com instagram.com linkedin.com binance.com whatsapp.com twitter.com youtube.com
baridimob.dz poste.dz ooredoo.dz djezzy.dz mobilis.dz""".split()


class DetectionTests(unittest.TestCase):
    def verdict(self, address, **kw):
        return analyze_domain(extract_domain(address), TRUSTED, **kw)["verdict"]

    def test_exact_and_subdomain_are_safe(self):
        self.assertEqual(self.verdict("a@paypal.com"), "safe")
        self.assertEqual(self.verdict("Google <a@mail.google.com>"), "safe")

    def test_typosquats_alert(self):
        for d in ["paypa1.com", "g00gle.com", "rnicrosoft.com", "instagram-login.com",
                  "linkedin.co", "baridimob-dz.com", "p0ste.dz", "mail.paypa1.com"]:
            with self.subTest(d):
                self.assertEqual(self.verdict(f"x@{d}"), "alert")

    def test_unrelated_is_safe(self):
        self.assertEqual(self.verdict("x@kali.org"), "safe")

    def test_closest_domain(self):
        r = analyze_domain("paypa1.com", TRUSTED)
        self.assertEqual((r["closest_domain"], r["score"]), ("paypal.com", 1.0))

    def test_threshold_is_inclusive(self):
        score = sim("google.com", "goggle.com")
        self.assertEqual(analyze_domain("goggle.com", ["google.com"], score)["verdict"], "alert")

    def test_two_level_suffix(self):
        self.assertEqual(extract_domain("a@news.bbc.co.uk"), "bbc.co.uk")

    def test_invalid_address(self):
        for bad in ["", "no-at-sign", "@paypal.com", "a@localhost", "a@x..com"]:
            with self.subTest(bad), self.assertRaises(ValueError):
                extract_domain(bad)

    def test_empty_trusted_list(self):
        self.assertEqual(analyze_domain("x.com", [])["verdict"], "safe")
