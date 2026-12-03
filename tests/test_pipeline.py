"""Offline integration checks: real PDFs and Chroma, fake paid API calls."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import chromadb
from streamlit.testing.v1 import AppTest

from backend import chat
from ingestion import ingest


def fake_embed(texts):
    return [[1.0, 0.0, 0.0] for _ in texts]


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = chromadb.PersistentClient(path=self.temp.name)
        self.addCleanup(self.temp.cleanup)
        for module in (ingest, chat):
            patcher = patch.object(module, "database", return_value=self.db)
            patcher.start()
            self.addCleanup(patcher.stop)
            patcher = patch.object(module, "embed", side_effect=fake_embed)
            patcher.start()
            self.addCleanup(patcher.stop)

        patcher = patch.object(ingest, "generate_pairs", side_effect=lambda text: [
            {"question": "What policy applies?", "answer": text, "evidence": text}
        ])
        self.generate_pairs = patcher.start()
        self.addCleanup(patcher.stop)

    def populate(self):
        return ingest.ingest()

    def mock_completion(self, output):
        response = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=output))])
        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **kw: response)))
        return patch.object(chat, "OpenAI", return_value=client)

    def test_real_pdfs_and_idempotent_ingestion(self):
        records = ingest.read_pdfs()
        self.assertEqual(len({r["metadata"]["source"] for r in records}), 2)
        self.assertTrue(any("18 working days" in r["text"] for r in records))
        total, added = self.populate()
        self.assertEqual(total, added)
        self.generate_pairs.reset_mock()
        self.assertEqual(ingest.ingest(), (total, 0))
        self.generate_pairs.assert_not_called()
        stored = self.db.get_collection(ingest.COLLECTION).get()
        self.assertTrue(all(t.startswith("Question:") and "Answer:" in t for t in stored["documents"]))
        self.assertTrue(all("original_text" in m for m in stored["metadatas"]))
        self.assertEqual(self.db.get_collection(ingest.COLLECTION).count(), total)

    def test_removed_content_is_deleted(self):
        self.populate()
        records = ingest.read_pdfs()[:1]
        with patch.object(ingest, "read_pdfs", return_value=records):
            self.assertEqual(ingest.ingest(), (1, 0))
        self.assertEqual(self.db.get_collection(ingest.COLLECTION).count(), 1)

    def test_multiple_pairs_are_embedded_with_original_source(self):
        record = ingest.read_pdfs()[0]
        pairs = [
            {"question": "Who is covered?", "answer": "Full-time employees.", "evidence": "full-time employees"},
            {"question": "Which country?", "answer": "India.", "evidence": "India"},
        ]
        with patch.object(ingest, "read_pdfs", return_value=[record]), patch.object(ingest, "generate_pairs", return_value=pairs):
            self.assertEqual(ingest.ingest(), (2, 2))
        stored = self.db.get_collection(ingest.COLLECTION).get()
        self.assertEqual(len(stored["documents"]), 2)
        self.assertTrue(all(m["original_text"] == record["text"] for m in stored["metadatas"]))
        self.assertTrue(any("Question: Which country?\nAnswer: India." == d for d in stored["documents"]))

    def test_generation_failure_preserves_existing_records(self):
        self.populate()
        before = self.db.get_collection(ingest.COLLECTION).get()["ids"]
        with patch.object(ingest, "CHAT_MODEL", "new-model"), patch.object(ingest, "generate_pairs", side_effect=ValueError("bad generation")):
            with self.assertRaisesRegex(ValueError, "bad generation"):
                ingest.ingest()
        self.assertEqual(self.db.get_collection(ingest.COLLECTION).get()["ids"], before)

    def test_empty_index_has_actionable_error(self):
        with self.assertRaisesRegex(ValueError, "ingestion.ingest"):
            chat.answer_question("Annual leave?")

    def test_cited_answer_and_invalid_citation(self):
        self.populate()
        with patch.object(chat, "api_key", return_value="fake"), self.mock_completion(
            '{"supported":true,"answer":"See the policy [1].","sources":[1]}'
        ):
            answer = chat.answer_question("Annual leave?")
            self.assertEqual(answer["sources"][0]["id"], 1)
            self.assertIn("page", answer["sources"][0])
        with patch.object(chat, "api_key", return_value="fake"), self.mock_completion(
            '{"supported":true,"answer":"Invented [999].","sources":[999]}'
        ):
            self.assertEqual(chat.answer_question("Anything?")["answer"], chat.REFUSAL)
        with patch.object(chat, "api_key", return_value="fake"), self.mock_completion(
            '{"supported":true,"answer":"Invented [999].","sources":[1]}'
        ):
            self.assertEqual(chat.answer_question("Anything?")["answer"], chat.REFUSAL)

    def test_valid_sources_without_inline_markers(self):
        self.populate()
        for question in ("annual leave", "what is the notice period"):
            with self.subTest(question=question), patch.object(chat, "api_key", return_value="fake"), self.mock_completion(
                '{"supported":true,"answer":"Policy answer.","sources":[1,2]}'
            ):
                result = chat.answer_question(question)
                self.assertEqual(result["answer"], "Policy answer.\n\nSources: [1] [2]")
                self.assertEqual([p["id"] for p in result["sources"]], [1, 2])

    def test_refusal_and_retrieval_cutoff(self):
        self.populate()
        with patch.object(chat, "api_key", return_value="fake"), self.mock_completion(
            '{"supported":false,"answer":"No evidence","sources":[]}'
        ):
            self.assertEqual(chat.answer_question("Personal salary?")["answer"], chat.REFUSAL)
        with patch.object(chat, "MAX_DISTANCE", -1), patch.object(chat, "OpenAI") as client:
            self.assertEqual(chat.answer_question("Unrelated?")["sources"], [])
            client.assert_not_called()

    def test_model_mismatch(self):
        self.populate()
        with patch.object(chat, "EMBEDDING_MODEL", "different-model"):
            with self.assertRaisesRegex(ValueError, "Embedding model"):
                chat.answer_question("Leave?")

    def test_streamlit_load_and_question(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "frontend" / "app.py"))
        app.run()
        self.assertEqual(len(app.exception), 0)
        with patch("backend.chat.answer_question", return_value={"answer": chat.REFUSAL, "sources": []}):
            app.chat_input[0].set_value("Who is the CEO?").run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.session_state.messages[-1]["content"], chat.REFUSAL)


if __name__ == "__main__":
    unittest.main()
