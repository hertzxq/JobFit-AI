import json
import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage, HumanMessage

with patch.dict(os.environ, LLM_BASE_URL="http://localhost:11434"), patch("app.db.connect"):
    from app import agent, main, rag, store


class AssistantTests(unittest.TestCase):
    def test_cards(self):
        vacancies = json.loads((store.DATA / "vacancies.json").read_text())
        with patch.object(main, "conn") as db:
            db.execute.return_value.fetchall.return_value = vacancies
            response = TestClient(main.app).get("/api/vacancies")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(response.json()), len(vacancies))
            self.assertNotIn("embedding", response.json()[0])

    def test_unknown_vacancy(self):
        with patch.object(main, "conn") as db:
            db.execute.return_value.fetchone.return_value = None
            self.assertEqual(TestClient(main.app).get("/api/vacancies/999").status_code, 404)

    def test_confirmation(self):
        call = AIMessage(content="", tool_calls=[dict(name="add_application", args={}, id="1")])
        for answer, expected in [("добавь", "ask_confirm"), ("Нет", "ask_confirm"), ("Да!", "tools")]:
            with self.subTest(answer=answer):
                self.assertEqual(agent.route({"messages": [HumanMessage(answer), call]}), expected)

    def test_note_paragraphs(self):
        self.assertEqual(rag.split_text("one\n\ntwo\n\nthree", 8), ["one\n\ntwo", "three"])

    def test_hybrid_ranking(self):
        with patch.object(rag, "embed", return_value=[[0.1]]), patch.object(rag, "conn") as db:
            db.execute.return_value.fetchall.side_effect = [
                [{"id": 1}, {"id": 2}], [{"id": 3}, {"id": 2}],
                [{"id": 2, "source": "a.md", "content": "RAG"}],
            ]
            self.assertEqual(rag.search_notes("RAG", 1)[0]["source"], "a.md")
            self.assertEqual(db.execute.call_args.args[1], ([2],))

    def test_stream(self):
        with patch.object(main, "check_limits"), patch.object(main, "run_agent") as run:
            run.return_value = [{"type": "text", "text": "Привет"}]
            response = TestClient(main.app).post("/api/chat", json={"messages": []})
            self.assertIn('data: {"type": "text", "text": "Привет"}\n\n', response.text)
