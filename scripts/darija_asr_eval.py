"""Word and character error rate of Whisper models on Moroccan Darija speech -> `reports/darija_asr.json`.

    python scripts/darija_asr_eval.py run --model small --label stock-small --split probe
    python scripts/darija_asr_eval.py run --model ~/vericlaim-models/ct2/ychafiqui-small --label ychafiqui-small --split prism
    python scripts/darija_asr_eval.py report

`--model` is a faster-whisper size (tiny, base, small, medium) or a CTranslate2 folder. Decoding is the pipeline's:
language "ar", greedy, temperature 0, no conditioning on previous text. Splits:
- `prism` (test) and `probe` (development, used to choose): DarijaCS-asr-eval, CC BY 4.0, real speech, read from
  `$VERICLAIM_DARIJACS` (default ~/vericlaim-data/darijacs), never committed, never trained on;
- `synthetic`: data/darija_v1, statements written for this project, spoken by a text-to-speech model
  (audio outside the repository, see scripts/generate_darija_statements.py).
Each clip's result is appended to `$VERICLAIM_ASR_RUNS/<label>__<split>.jsonl`, so a stopped run resumes where it
stopped. The run stops (exit 3) when the GPU is above 85 C. The report keeps totals only, no transcripts.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Iterator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vericlaim.wer import darija_error_counts  # noqa: E402

DARIJACS = Path(os.environ.get("VERICLAIM_DARIJACS", Path.home() / "vericlaim-data" / "darijacs"))
RUNS = Path(os.environ.get("VERICLAIM_ASR_RUNS", Path.home() / "vericlaim-data" / "asr_runs"))
SYNTHETIC = ROOT / "data" / "darija_v1"
SYNTHETIC_AUDIO = Path(os.environ.get("VERICLAIM_DARIJA_AUDIO", Path.home() / "vericlaim-data" / "darija_v1_audio"))
REPORT = ROOT / "reports" / "darija_asr.json"
MAX_TEMP_C = 85
SEED = 20261223
PARTS = {"prism": ("DarijaCS-Prism", "Filename"), "probe": ("DarijaCS-Probe", "id")}


def gpu_state() -> tuple[int, int]:
    """(temperature in C, memory used in MiB) of the first GPU; (0, 0) without nvidia-smi."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu,memory.used", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, check=True).stdout.splitlines()[0]
    except (OSError, subprocess.CalledProcessError, IndexError):
        return 0, 0
    temp, mem = (int(x) for x in out.split(","))
    return temp, mem


def clips(split: str) -> Iterator[tuple[str, Any, str]]:
    """(clip id, audio as a path or a file object, reference transcript)."""
    if split == "synthetic":
        for case in json.loads((SYNTHETIC / "statements.json").read_text(encoding="utf-8")):
            yield case["id"], str(SYNTHETIC_AUDIO / case["audio"]), case["text"]
        return
    import pyarrow.parquet as pq
    part, key = PARTS[split]
    for row in pq.read_table(DARIJACS / "data" / part / "train-00000-of-00001.parquet").to_pylist():
        yield str(row[key]), io.BytesIO(row["audio"]["bytes"]), row["Text"]


def run(model: str, label: str, split: str, device: str, compute: str) -> int:
    from faster_whisper import WhisperModel
    from faster_whisper.audio import decode_audio

    RUNS.mkdir(parents=True, exist_ok=True)
    out = RUNS / f"{label}__{split}.jsonl"
    done = {json.loads(line)["id"] for line in out.read_text(encoding="utf-8").splitlines()} if out.exists() else set()
    asr = WhisperModel(str(Path(model).expanduser()) if "/" in model else model, device=device, compute_type=compute)
    peak_mem = 0
    with out.open("a", encoding="utf-8") as f:
        for n, (clip_id, audio, reference) in enumerate(clips(split)):
            if clip_id in done:
                continue
            if n % 20 == 0:
                temp, mem = gpu_state()
                peak_mem = max(peak_mem, mem)
                if temp > MAX_TEMP_C:
                    print(f"GPU at {temp} C: stopping; rerun the same command to resume", file=sys.stderr)
                    return 3
            samples = decode_audio(audio, sampling_rate=16000)
            started = time.perf_counter()
            segments, _ = asr.transcribe(samples, language="ar", beam_size=1, temperature=0.0,
                                         condition_on_previous_text=False)
            text = " ".join(s.text.strip() for s in segments).strip()
            seconds = time.perf_counter() - started
            f.write(json.dumps({"id": clip_id, "hypothesis": text, "audio_s": round(len(samples) / 16000, 3),
                                "decode_s": round(seconds, 3), "device": device, "compute": compute,
                                "gpu_mem_mib": peak_mem, **darija_error_counts(reference, text)},
                               ensure_ascii=False) + "\n")
            f.flush()
    print(f"{label} {split}: {summary(out)}")
    return 0


def summary(path: Path) -> dict[str, Any]:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    total = lambda k: sum(r[k] for r in rows)  # noqa: E731
    rng = random.Random(SEED)  # 95 % interval of the corpus WER, resampling clips (1000 draws)
    draws = sorted(sum(r["word_edits"] for r in pick) / max(sum(r["words"] for r in pick), 1)
                   for pick in ([rng.choice(rows) for _ in rows] for _ in range(1000)))
    return {"clips": len(rows), "wer": round(total("word_edits") / max(total("words"), 1), 4),
            "wer_95ci": [round(draws[25], 4), round(draws[974], 4)],
            "cer": round(total("char_edits") / max(total("chars"), 1), 4),
            "real_time_factor": round(total("decode_s") / max(total("audio_s"), 1e-9), 4),
            "audio_minutes": round(total("audio_s") / 60, 1), "device": rows[0]["device"], "compute": rows[0]["compute"],
            "peak_gpu_mem_mib": max(r["gpu_mem_mib"] for r in rows)}


def report() -> int:
    results: dict[str, dict[str, Any]] = {}
    for path in sorted(RUNS.glob("*__*.jsonl")):
        label, split = path.stem.split("__")
        results.setdefault(label, {})[split] = summary(path)
    REPORT.write_text(json.dumps({
        "metric": "corpus WER and CER after vericlaim.wer.darija_words normalisation; decoding: language ar, greedy",
        "splits": {"prism": "DarijaCS-Prism, test (357 clips, real speech, CC BY 4.0)",
                   "probe": "DarijaCS-Probe, development: used to choose the model (109 clips)",
                   "synthetic": "data/darija_v1, written for this project, text-to-speech audio"},
        "results": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for label, splits in results.items():
        print(label, {s: (v["wer"], v["cer"], v["real_time_factor"]) for s, v in splits.items()})
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--label", required=True)
    r.add_argument("--split", choices=["prism", "probe", "synthetic"], required=True)
    r.add_argument("--device", default="cuda")
    r.add_argument("--compute", default="float16")
    sub.add_parser("report")
    args = parser.parse_args()
    if args.command == "run":
        return run(args.model, args.label, args.split, args.device, args.compute)
    return report()


if __name__ == "__main__":
    sys.exit(main())
