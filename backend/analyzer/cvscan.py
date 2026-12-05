"""Static checks on an uploaded CV. The file is never opened or executed."""
import hashlib
import io
import zipfile

MAX_SIZE = 5 * 1024 * 1024
# Allowed extension -> expected first bytes
ALLOWED = {"pdf": b"%PDF", "docx": b"PK\x03\x04", "doc": bytes.fromhex("D0CF11E0A1B11AE1")}
PDF_ACTIVE = (b"/JavaScript", b"/JS", b"/Launch", b"/EmbeddedFile")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def header_bytes(value, is_hex):
    """'MZ' as text, or '4D 5A' as hex. Raises ValueError if invalid."""
    result = bytes.fromhex(value) if is_hex else value.encode()
    if not result:
        raise ValueError("Header cannot be empty.")
    return result


def scan(filename, data, hash_rules=(), header_rules=()):
    """hash_rules: (name, sha256). header_rules: (name, bytes). Returns reasons."""
    reasons = []
    digest = sha256(data)
    reasons += [f"Known bad hash: {name}" for name, h in hash_rules if h.lower() == digest]
    reasons += [f"File header: {name}" for name, head in header_rules if data.startswith(head)]

    parts = filename.lower().rstrip(". ").split(".")
    ext = parts[-1] if len(parts) > 1 else ""
    if ext not in ALLOWED:
        reasons.append(f"File type not allowed: .{ext or '(none)'}")
    elif not data.startswith(ALLOWED[ext]):
        reasons.append(f"Content does not match the .{ext} extension")
    if len(parts) > 2 and parts[-2] in ("exe", "scr", "bat", "cmd", "js", "vbs", "pdf", "doc", "docx"):
        reasons.append("Double file extension")

    if data.startswith(b"%PDF"):
        found = [m.decode() for m in PDF_ACTIVE if m in data]
        if found:
            reasons.append("PDF contains active content: " + ", ".join(found))
    elif data.startswith(b"PK"):
        try:
            names = zipfile.ZipFile(io.BytesIO(data)).namelist()
        except (zipfile.BadZipFile, ValueError, NotImplementedError):
            reasons.append("Corrupted or unreadable archive")
        else:
            if any(n.lower().endswith("vbaproject.bin") for n in names):
                reasons.append("Document contains macros")
            if ext == "docx" and "word/document.xml" not in names:
                reasons.append("Archive is not a Word document")
    return reasons
