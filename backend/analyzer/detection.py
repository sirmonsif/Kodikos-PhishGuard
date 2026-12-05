"""Fake domain detection. Pure Python (no Django) so it is easy to test."""
from difflib import SequenceMatcher
from email.utils import parseaddr

THRESHOLD = 0.65
H = {"0": "o", "1": "l", "3": "e", "5": "s", "rn": "m", "vv": "w"}

# Common two-level suffixes. For full coverage, use the `tldextract` package.
TWO_LEVEL_SUFFIXES = {
    "co.uk", "org.uk", "ac.uk", "gov.uk",
    "com.dz", "org.dz", "net.dz", "gov.dz", "edu.dz",
    "com.au", "com.br", "com.tr", "com.cn", "com.sa", "com.eg",
    "co.jp", "co.in", "co.za", "co.ma", "com.tn",
}


def norm(d):
    d = d.lower().split(".")[0]
    for k, v in H.items():
        d = d.replace(k, v)
    return d


def sim(a, b):
    return SequenceMatcher(None, norm(a), norm(b)).ratio()


def registrable_domain(host):
    """mail.google.com -> google.com, news.bbc.co.uk -> bbc.co.uk"""
    labels = host.strip().lower().rstrip(".").split(".")
    if len(labels) < 2 or not all(labels):
        raise ValueError(f"Invalid domain: {host!r}")
    size = 3 if ".".join(labels[-2:]) in TWO_LEVEL_SUFFIXES else 2
    if len(labels) < size:
        raise ValueError(f"Invalid domain: {host!r}")
    return ".".join(labels[-size:])


def extract_domain(address):
    """Accepts 'user@host' or 'Name <user@host>'."""
    email = parseaddr(address or "")[1]
    local, at, host = email.rpartition("@")
    if not at or not local:
        raise ValueError("Invalid email address.")
    return registrable_domain(host)


def analyze_domain(domain, trusted, threshold=THRESHOLD):
    """Compare a registrable domain with all trusted domains."""
    trusted = [registrable_domain(t) for t in trusted]
    result = {"verdict": "safe", "domain": domain, "closest_domain": None,
              "score": 0.0, "threshold": threshold}
    if domain in trusted:
        result.update(closest_domain=domain, score=1.0)
        return result
    if not trusted:
        return result
    score, closest = max((sim(t, domain), t) for t in trusted)
    # Compare the raw score; round only for display.
    result.update(closest_domain=closest, score=round(score, 4),
                  verdict="alert" if score >= threshold else "safe")
    return result
