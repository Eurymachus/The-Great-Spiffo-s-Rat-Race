from django.core.exceptions import ValidationError
from django.test import SimpleTestCase
from django.template.loader import get_template

from .forms import EvidenceDurationField, RunEvidenceUpdateForm


class EvidenceDurationTests(SimpleTestCase):
    def test_conversion_and_long_recordings(self):
        field = EvidenceDurationField(required=False, min_value=0)
        for value, seconds in (("00:00:00", 0), ("01:23:45", 5025), ("27:00:01", 97201)):
            with self.subTest(value=value):
                self.assertEqual(field.clean(value), seconds)
                self.assertEqual(field.prepare_value(seconds), value)
        self.assertIsNone(field.clean(""))
        self.assertEqual(field.clean("60"), 60)  # Existing seconds-based callers.

    def test_invalid_durations(self):
        field = EvidenceDurationField(required=False, min_value=0)
        for value in ("00:60:00", "00:00:60", "-01:00:00", "1:23", "abc", "-1", "9999999:00:00"):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                field.clean(value)

    def test_optional_end_and_order(self):
        data = {"manual_evidence_url": "https://www.youtube.com/watch?v=abcdefghijk", "evidence_start_seconds": "27:00:00"}
        form = RunEvidenceUpdateForm(data)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["evidence_start_seconds"], 97200)
        self.assertIsNone(form.cleaned_data["evidence_end_seconds"])
        for end in ("26:59:59", "27:00:00", "00:00:00"):
            form = RunEvidenceUpdateForm({**data, "evidence_end_seconds": end})
            self.assertFalse(form.is_valid())
            self.assertIn("evidence_end_seconds", form.errors)

    def test_existing_values_and_template(self):
        form = RunEvidenceUpdateForm(initial={"evidence_start_seconds": 5025})
        self.assertIn('value="01:23:45"', str(form["evidence_start_seconds"]))
        self.assertIn('placeholder="00:00:00"', str(form["evidence_start_seconds"]))
        get_template("registry/submit_run.html")

    def test_oversized_input_returns_field_error_and_redisplays(self):
        for value in ("9" * 5000, "9" * 5000 + ":00:00"):
            form = RunEvidenceUpdateForm({
                "manual_evidence_url": "https://www.youtube.com/watch?v=abcdefghijk",
                "evidence_start_seconds": value,
            })
            self.assertFalse(form.is_valid())
            self.assertIn("evidence_start_seconds", form.errors)
            self.assertIn('type="text"', str(form["evidence_start_seconds"]))
