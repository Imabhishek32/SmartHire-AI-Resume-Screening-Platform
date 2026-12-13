import io
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from docx import Document
from .models import Job

class FlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("a", password="Str0ng-pass!")
        self.job = Job.objects.create(owner=self.user, title="Dev", location="Pune", description="x", required_skills="Python, SQL")
        self.client.force_login(self.user)

    def test_upload_review_and_pages(self):
        buf = io.BytesIO()
        doc = Document()
        doc.add_paragraph("Asha Rao")
        doc.add_paragraph("asha@example.com Python and SQL")
        doc.save(buf)
        self.client.post(f"/jobs/{self.job.pk}/", {"resumes": SimpleUploadedFile("a.docx", buf.getvalue())})
        app = self.job.applications.get()
        self.assertEqual(app.breakdown["unverified"], [])
        for url in ("/", "/jobs/new/", f"/jobs/{self.job.pk}/", f"/jobs/{self.job.pk}/edit/", f"/candidates/{app.pk}/"):
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_other_user_gets_404(self):
        self.client.force_login(User.objects.create_user("b"))
        self.assertEqual(self.client.get(f"/jobs/{self.job.pk}/").status_code, 404)

    def test_bad_file_rejected(self):
        self.client.post(f"/jobs/{self.job.pk}/", {"resumes": SimpleUploadedFile("a.pdf", b"nope")})
        self.assertFalse(self.job.applications.exists())
