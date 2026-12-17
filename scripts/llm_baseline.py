"""Zero-shot baseline on data/val_v2/: a small local model answers decision, route and fraud score.

Runs on Ollama (local, free, no data leaves the machine). The model gets the contract clauses, the policy, the claim
and the text of each attachment (for a drawing: its title, description and captions, not the pixels). No examples,
no labels. The prompt is scripts/prompts/llm_baseline.txt. Results go to `reports/eval_v2_llm.json` under the system name `llm:<model>`.

    ollama serve &
    ollama pull qwen2.5:7b-instruct
    python scripts/llm_baseline.py --model qwen2.5:7b-instruct
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import eval_v2  # noqa: E402
import evaluate  # noqa: E402

HOST = "http://127.0.0.1:11434"
CLAUSES = ROOT / "data" / "synthetic-dataset" / "contracts" / "auto-policy-synthetic.md"
OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 4096, "num_predict": 300}
PROMPT = ROOT / "scripts" / "prompts" / "llm_baseline.txt"  # filled with str.format
LLM_REPORT = ROOT / "reports" / "eval_v2_llm.json"


def attachment_text(path: Path) -> str:
    """The readable text of one attachment."""
    if path.suffix == ".svg":
        root = ElementTree.parse(path).getroot()
        return " / ".join(e.text.strip() for e in root.iter()
                          if e.tag.split("}")[-1] in ("title", "desc", "text") and e.text)
    if path.suffix == ".pdf":
        from pypdf import PdfReader

        return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    return path.read_text(encoding="utf-8")


def build_prompt(item: dict[str, Any]) -> str:
    claim = dict(item["raw"])
    files = claim.pop("attachments", [])
    policy = next((p.model_dump(mode="json") for p in item["policies"] if p.policy_id == claim["policy_id"]), None)
    attachments = "\n\n".join(f"[{Path(f).name}]\n{attachment_text(item['base_dir'] / f)}" for f in files)
    return PROMPT.read_text(encoding="utf-8").format(clauses=CLAUSES.read_text(encoding="utf-8"),
                         policy=json.dumps(policy) if policy else "No policy with this number was found.",
                         claim=json.dumps(claim, ensure_ascii=False), attachments=attachments or "None.")


def parse_answer(text: str) -> dict[str, Any] | None:
    """The first JSON object in `text` that has at least one of the three fields; None if there is none.

    A field with a value outside the allowed ones is None, so it counts as wrong."""
    decoder = json.JSONDecoder()
    for match in re.finditer(r"\{", text):
        try:
            value, _ = decoder.raw_decode(text[match.start():])
        except json.JSONDecodeError:
            continue
        if not isinstance(value, dict) or not {"decision", "route", "fraud_score"} & set(value):
            continue

        def choice(key: str, allowed: list[str], value: dict[str, Any] = value) -> str | None:
            word = str(value.get(key, "")).strip().lower().replace(" ", "_").replace("-", "_")
            return word if word in allowed else None

        try:
            score = float(value.get("fraud_score"))
        except (TypeError, ValueError):
            score = None
        return {"decision": choice("decision", evaluate.DECISIONS), "route": choice("route", evaluate.ROUTES),
                "fraud_score": score if score is not None and 0 <= score <= 1 else None}
    return None


def call(path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    data = None if payload is None else json.dumps(payload).encode()
    request = urllib.request.Request(HOST + path, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=600) as response:
        return json.load(response)


def ask(model: str, prompt: str) -> str:
    return call("/api/generate", {"model": model, "prompt": prompt, "stream": False, "options": OPTIONS})["response"]


def gpu_used(model: str) -> str:
    """How much of the loaded model Ollama holds in GPU memory, and on which card."""
    loaded = next((m for m in call("/api/ps")["models"] if m["name"] == model), {})
    share = loaded.get("size_vram", 0) / loaded.get("size", 1)
    if not share:
        return "none used"
    try:
        card = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"], capture_output=True,
                              text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        card = ""
    return f"{card or 'GPU'} ({share:.0%} of the model in GPU memory)"


def run(model: str, items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ask(model, build_prompt(items[0]))  # warm-up: loading the model is not counted in the latency
    rows = []
    for item in items:
        prompt = build_prompt(item)
        start = time.perf_counter()
        answer = ask(model, prompt)
        latency = (time.perf_counter() - start) * 1000
        parsed = parse_answer(answer)
        fields = parsed or {"decision": None, "route": None, "fraud_score": None}
        label = item["label"]
        rows.append({"claim_id": label["claim_id"], "scenario": label["scenario"],
                     "estimate_style": label["estimate_style"], "expected": label, "fraud_risk": label["fraud_risk"],
                     "decision": fields["decision"], "route": fields["route"],
                     "fraud_score": fields["fraud_score"] or 0.0,  # no score = not flagged
                     "unparseable": parsed is None, "invalid_field": bool(parsed) and None in parsed.values(),
                     "latency_ms": round(latency, 1), **({"raw_answer": answer[:500]} if parsed is None else {})})
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--model", default="qwen2.5:7b-instruct")
    args = parser.parse_args(argv)
    digest = eval_v2.check_frozen()
    info = next(m for m in call("/api/tags")["models"] if m["name"] == args.model)
    rows = run(args.model, eval_v2.load())
    result = eval_v2.score(rows)
    result.update({"model": args.model, "model_digest": info["digest"], "options": OPTIONS,
                   "unparseable": sum(r["unparseable"] for r in rows),
                   "invalid_field": sum(r["invalid_field"] for r in rows), "hardware": {**evaluate.hardware(), "gpu": gpu_used(args.model)},
                   "claims": [{k: v for k, v in r.items() if k not in ("expected", "fraud_risk")} for r in rows]})
    eval_v2.save(f"llm:{args.model}", result, digest, LLM_REPORT)
    print(json.dumps({k: result[k] for k in ("decision", "route", "fraud", "latency_ms", "unparseable",
                                             "invalid_field")}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
