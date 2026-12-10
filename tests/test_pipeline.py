import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from src import agent, baseline
from src.llm_client import ask_json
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
        answer = {"verdict": "warranted", "confidence": 0.9, "predicted_eids": ["b003"], "issue_tags": [], "rationale_short": "Table 1 reports 82%."}
        outputs = [
            (answer, {}),
            (dict(answer, changed=False, check_note="ID and number checked"), {}),
        ]
        with patch("src.agent.ask_json", side_effect=outputs) as fake:
            result, log = agent.predict(self.instance, self.paper)
        self.assertEqual(fake.call_count, 2)
        self.assertEqual(result["predicted_eids"], ["b003"])
        self.assertIn("self_check", log)
        check_prediction(result, self.paper)

    def test_baseline_has_one_model_call(self):
        answer = {"verdict": "warranted", "confidence": 0.9, "predicted_eids": ["b003"], "issue_tags": [], "rationale_short": "Table 1 reports 82%."}
        with patch("src.baseline.ask_json", return_value=(answer, {})) as fake:
            result, log = baseline.predict(self.instance, self.paper)
        self.assertEqual(fake.call_count, 1)
        self.assertEqual(log["context_blocks"], len(self.paper["blocks"]))
        check_prediction(result, self.paper)

    def test_local_lm_studio_response_is_parsed(self):
        response = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='{"ok": true}'))], id="test-response", usage=None)
        with patch.dict("os.environ", {"LMSTUDIO_MODEL": "sciaudit-qwen"}), patch("src.llm_client.OpenAI") as make_client:
            make_client.return_value.chat.completions.create.return_value = response
            value, metadata = ask_json("Return JSON", "test")
        self.assertEqual(value, {"ok": True})
        self.assertEqual(metadata["model"], "sciaudit-qwen")
        self.assertEqual(metadata["backend"], "lm_studio")
        self.assertEqual(make_client.call_args.kwargs["base_url"], "http://127.0.0.1:1234/v1")
        self.assertEqual(make_client.return_value.chat.completions.create.call_args.kwargs["response_format"], {"type": "text"})


if __name__ == "__main__":
    unittest.main()
