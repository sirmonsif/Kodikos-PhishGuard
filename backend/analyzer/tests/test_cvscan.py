import io
import unittest
import zipfile

from analyzer.cvscan import header_bytes, scan, sha256

MZ = [("MZ", header_bytes("4D5A", True))]


def docx(*extra):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name in ("word/document.xml", *extra):
            z.writestr(name, "x")
    return buf.getvalue()


class CvScanTests(unittest.TestCase):
    def test_clean_files(self):
        self.assertEqual(scan("cv.pdf", b"%PDF-1.7 hello", header_rules=MZ), [])
        self.assertEqual(scan("cv.docx", docx(), header_rules=MZ), [])

    def test_mz_disguised_as_pdf(self):
        reasons = scan("cv.pdf", b"MZ fake", header_rules=MZ)
        self.assertIn("File header: MZ", reasons)
        self.assertIn("Content does not match the .pdf extension", reasons)

    def test_hash(self):
        data = b"%PDF-1.7 bad"
        self.assertEqual(scan("cv.pdf", data, [("x", sha256(data).upper())]), ["Known bad hash: x"])

    def test_active_content(self):
        self.assertTrue(scan("cv.pdf", b"%PDF /JavaScript"))
        self.assertIn("Document contains macros", scan("cv.docx", docx("word/vbaProject.bin")))

    def test_bad_names(self):
        self.assertIn("Double file extension", scan("cv.pdf.exe", b"x"))
        self.assertTrue(scan("cv", b"x"))
        self.assertIn("Corrupted or unreadable archive", scan("cv.docx", b"PK\x03\x04junk"))
