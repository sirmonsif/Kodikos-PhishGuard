import unittest

from analyzer.patterns import find_matches


class PatternTests(unittest.TestCase):
    def test_keyword_ignores_case_html_and_spacing(self):
        rules = [("k", "click here", False)]
        self.assertEqual(find_matches(rules, "", "<p>CLICK <b>here</b></p>"), ["k"])

    def test_regex_checks_subject_and_links(self):
        rules = [("ip", r"https?://\d{1,3}(\.\d{1,3}){3}", True), ("u", "urgent", True)]
        body = '<a href="http://10.0.0.1/x">link</a>'
        self.assertEqual(find_matches(rules, "URGENT", body), ["ip", "u"])

    def test_clean_email(self):
        self.assertEqual(find_matches([("k", "password", False)], "Hello", "See you"), [])
