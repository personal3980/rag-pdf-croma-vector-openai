import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from ingestion.qa import generate_pairs


class GenerationTests(unittest.TestCase):
    def generate(self, pairs, reason="stop"):
        response = SimpleNamespace(choices=[SimpleNamespace(
            finish_reason=reason,
            message=SimpleNamespace(content=json.dumps({"pairs": pairs})))])
        with patch("ingestion.qa.api_key", return_value="fake"), patch("ingestion.qa.OpenAI") as client:
            client.return_value.chat.completions.create.return_value = response
            return generate_pairs("Employees receive 18 days of annual leave.")

    def test_supported_pair_and_deduplication(self):
        pair = {"question": "How much annual leave?", "answer": "18 days.",
                "evidence": "Employees receive 18 days of annual leave."}
        self.assertEqual(self.generate([pair, pair]), [pair])

    def test_unmatched_evidence_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "evidence"):
            self.generate([{"question": "Leave?", "answer": "99 days.", "evidence": "99 days"}])

    def test_empty_and_truncated_generation_are_rejected(self):
        with self.assertRaises(ValueError):
            self.generate([])
        with self.assertRaisesRegex(ValueError, "incomplete"):
            self.generate([], "length")

    def test_invalid_output_is_corrected_on_retry(self):
        pair = {"question": "Annual leave?", "answer": "18 days.", "evidence": "18 days"}
        def response(content):
            return SimpleNamespace(choices=[SimpleNamespace(
                finish_reason="stop", message=SimpleNamespace(content=content))])
        with patch("ingestion.qa.api_key", return_value="fake"), patch("ingestion.qa.OpenAI") as client:
            create = client.return_value.chat.completions.create
            create.side_effect = [response("{}"), response(json.dumps({"pairs": [pair]}))]
            self.assertEqual(generate_pairs("Employees receive 18 days of annual leave."), [pair])
            self.assertEqual(create.call_count, 2)
