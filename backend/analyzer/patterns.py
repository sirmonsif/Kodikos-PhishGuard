"""Pattern rules applied to the subject and body. Pure Python."""
import html
import re


def prepare(subject, body):
    """Raw text (keeps links) plus a version with HTML tags removed."""
    raw = f"{subject}\n{body}"
    plain = html.unescape(re.sub(r"<[^>]*>", " ", raw))
    return raw, " ".join(plain.split())


def matches(pattern, is_regex, texts):
    if is_regex:
        rx = re.compile(pattern, re.IGNORECASE)
        return any(rx.search(t) for t in texts)
    needle = " ".join(pattern.split()).casefold()
    return bool(needle) and any(needle in " ".join(t.split()).casefold() for t in texts)


def find_matches(rules, subject, body):
    """rules: iterable of (name, pattern, is_regex). Returns matching names."""
    texts = prepare(subject, body)
    return [name for name, pattern, is_regex in rules if matches(pattern, is_regex, texts)]
