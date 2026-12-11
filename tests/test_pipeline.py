import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from src import agent, baseline
from src.llm_client import ask_text
from src.paper_loader import load_paper
from src.retrieval import rank
from src.validation import check_prediction

ROOT = Path(__file__).resolve().parents[1]


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.paper = json.loads((ROOT / "data/examples/SYNTH_P01.json").read_text())
        self.instance = json.loads((ROOT / "data/examples/inputs.jsonl").read_text().splitlines()[0])

    def test_retrieval_searches_all_blocks(self):
        found = rank("Method Z Dataset A accuracy 82.0%", self.paper["blocks"], 3)
        self.assertEqual(found[0]["bid"], "b003")

    def test_agent_has_separate_verdict_and_self_check_calls(self):
        outputs = [
            ("Verdict: warranted\nConfidence: 0.9\nEvidence IDs: b003\nIssue tags: none\nRationale: Table 1 reports 82%.", {}),
            ("Verdict: warranted\nConfidence: 0.9\nEvidence IDs: b003\nIssue tags: none\nRationale: Table 1 reports 82%.\nChanged: no\nAudit: ID and number checked.", {}),
        ]
        with patch("src.agent.ask_text", side_effect=outputs) as fake:
            result, log = agent.predict(self.instance, self.paper)
        self.assertEqual(fake.call_count, 2)
        self.assertEqual(result["predicted_eids"], ["b003"])
        self.assertIn("self_check", log)
        check_prediction(result, self.paper)

    def test_baseline_has_one_model_call(self):
        answer = "Verdict: warranted\nConfidence: 0.9\nEvidence IDs: b003\nIssue tags: none\nRationale: Table 1 reports 82%."
        with patch("src.baseline.ask_text", return_value=(answer, {})) as fake:
            result, log = baseline.predict(self.instance, self.paper)
        self.assertEqual(fake.call_count, 1)
        self.assertEqual(log["context_blocks"], min(12, len(self.paper["blocks"])))
        check_prediction(result, self.paper)

    def test_local_lm_studio_response_is_parsed(self):
        response = SimpleNamespace(
            raise_for_status=lambda: None,
            json=lambda: {"choices": [{"message": {"content": "Verdict: warranted"}}], "id": "test-response", "usage": {"total_tokens": 5}},
        )
        with patch.dict("os.environ", {"LMSTUDIO_MODEL": "qwen3.5-4b-mlx"}), patch("src.llm_client.httpx.Client") as make_client:
            make_client.return_value.__enter__.return_value.post.return_value = response
            value, metadata = ask_text("Use labeled lines", "test")
        self.assertEqual(value, "Verdict: warranted")
        self.assertEqual(metadata["model"], "qwen3.5-4b-mlx")
        self.assertEqual(metadata["backend"], "lm_studio")
        request = make_client.return_value.__enter__.return_value.post.call_args
        self.assertEqual(request.args[0], "http://127.0.0.1:1234/v1/chat/completions")
        self.assertEqual(request.kwargs["json"]["max_tokens"], 512)


if __name__ == "__main__":
    unittest.main()
