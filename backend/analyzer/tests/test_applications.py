import tempfile
from pathlib import Path

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework.test import APITestCase

from analyzer.models import JobApplication


@override_settings(CV_DIR=Path(tempfile.mkdtemp()))
class ApplicationTests(APITestCase):
    def setUp(self):
        self.client.force_authenticate(User.objects.create_user("a", password="x", is_staff=True))

    def submit(self, name, content):
        return self.client.post("/api/applications/", {
            "full_name": "Test", "email": "t@example.com", "phone": "+213 555 000 000",
            "position": "Developer", "cv": SimpleUploadedFile(name, content)}, format="multipart")

    def test_safe_then_blocked(self):
        r = self.submit("cv.pdf", b"%PDF-1.7 hello")
        self.assertEqual((r.status_code, r.data["verdict"]), (201, "safe"))
        url = f"/api/applications/{r.data['id']}/"
        self.assertEqual(self.client.get(url + "download/").status_code, 200)
        self.client.post(url + "block/")
        self.assertEqual(self.client.get(url + "download/").status_code, 403)
        self.assertEqual(self.submit("cv.pdf", b"%PDF-1.7 hello").data["verdict"], "alert")

    def test_mz_header(self):
        self.assertEqual(self.submit("cv.pdf", b"MZ fake").data["verdict"], "alert")

    def test_list_requires_login(self):
        self.client.force_authenticate(None)
        self.assertIn(self.client.get("/api/applications/").status_code, (401, 403))

    def test_public_apply_hides_verdict(self):
        self.client.force_authenticate(None)
        r = self.client.post("/api/apply/", {
            "full_name": "Test", "email": "t@example.com", "phone": "+213 555 000 000",
            "position": "Developer", "cv": SimpleUploadedFile("cv.pdf", b"MZ fake")},
            format="multipart")
        self.assertEqual(r.status_code, 201)
        self.assertNotIn("verdict", r.data)
        self.assertEqual(JobApplication.objects.get().verdict, "alert")
