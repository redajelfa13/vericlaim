"""The LLM baseline (scripts/llm_baseline.py): robust parsing, and no label in the prompt. No model is called."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _module():
    spec = importlib.util.spec_from_file_location("llm_baseline", ROOT / "scripts" / "llm_baseline.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("text", [
    '{"decision": "covered", "route": "automatic", "fraud_score": 0.1}',
    'Sure:\n```json\n{"decision": "Covered", "route": "Automatic", "fraud_score": "0.1"}\n```',
])
def test_parse_answer_finds_the_object(text):
    assert _module().parse_answer(text) == {"decision": "covered", "route": "automatic", "fraud_score": 0.1}


def test_parse_answer_rejects_bad_values_and_counts_unparseable():
    module = _module()
    assert module.parse_answer("I cannot decide {.") is None
    assert module.parse_answer('{"decision": "maybe", "route": "automatic", "fraud_score": 7}') == {
        "decision": None, "route": "automatic", "fraud_score": None}


def test_the_prompt_holds_the_file_but_not_the_label():
    module = _module()
    item = next(i for i in module.eval_v2.load() if i["label"]["scenario"] == "estimate_before_incident")
    prompt = module.build_prompt(item)
    assert "C-04" in prompt and item["raw"]["policy_id"] in prompt and "devis" in prompt
    assert "estimate_before_incident" not in prompt and "scenario" not in prompt
