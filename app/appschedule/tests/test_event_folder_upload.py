"""Work Order Folder upload validation (images + PDF + CAD)."""

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase

from project.media_access import validate_event_folder_file


class ValidateEventFolderFileTests(SimpleTestCase):
    def test_accepts_pdf(self):
        # Minimal PDF header is enough for extension/content-type gate.
        uploaded = SimpleUploadedFile(
            'drawing.pdf',
            b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n',
            content_type='application/pdf',
        )
        validate_event_folder_file(uploaded)

    def test_accepts_cad_extension(self):
        uploaded = SimpleUploadedFile(
            'plan.dwg',
            b'AC10fake-cad-bytes',
            content_type='application/octet-stream',
        )
        validate_event_folder_file(uploaded)

    def test_rejects_html(self):
        uploaded = SimpleUploadedFile(
            'page.html',
            b'<html><body>x</body></html>',
            content_type='text/html',
        )
        with self.assertRaises(ValidationError):
            validate_event_folder_file(uploaded)

    def test_rejects_unknown_extension(self):
        uploaded = SimpleUploadedFile(
            'notes.exe',
            b'MZfake',
            content_type='application/octet-stream',
        )
        with self.assertRaises(ValidationError):
            validate_event_folder_file(uploaded)
