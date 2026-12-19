# 8. Results and metrics

## Latest results: v2, 125 new synthetic claims

The unchanged rules engine against `qwen2.5:7b-instruct` (zero-shot). The claims were written by an AI assistant and frozen before either system ran on them. Sources: `reports/eval_v2.json`, `reports/eval_v2_llm.json`; method: `docs/EVALUATION_V2.md`.

| Metric | Rules engine | Local LLM | Most frequent answer |
| --- | --- | --- | --- |
| Decision accuracy (125) | 64.0 % | 46.4 % | 40.8 % |
| Route accuracy (125) | 50.4 % | 64.8 % | 59.2 % |
| Decision, old estimate wording (51) | 86.3 % | 54.9 % | |
| Decision, new estimate wording (61) | 37.7 % | 49.2 % | |
| Fraud recall at 0.5 (27 positives) | 0 % | 22.2 % | |
| Fraud recall at 0.3 | 37.0 % | 22.2 % | |

**Where the LLM did better:** routes, fraud at the official threshold, and estimates with new wording. **Where the rules did better:** decisions overall, and claims with something missing, which the LLM never sends to human review.

## First version: the frozen held-out set

> **Held-out baseline v1.** One run of `python scripts/evaluate.py --held-out` on 2026-12-09 at 22:54 (commit
> `149bd21`), written to `reports/metrics.json`; no rule, weight or threshold was changed after it. The dev column
> comes from the same run and is **not a result**: the rules were written while looking at these 4 claims.
> Code changed after this run (fraud-ring step D44, Whisper "small" as the speech default D46, the wording of rule 4's
> explanation, the letters) was not re-run on the held-out set. It does not change these numbers: the held-out claims
> carry no identifiers, so the ring step never runs on them, and the run used the `transcript` voice engine, not Whisper.

Sources: `reports/metrics.json` (baseline v1, generated 2026-12-09 22:54, commit `149bd21`, voice engine `transcript`) and
`reports/robustness.json`. Protocol and metric definitions: section 7.

## Labelled claims, by group

| Metric | Dev (4, design set, optimistic) | Held-out hand-labelled (16) | Held-out generated (40) | Held-out all (56) |
| --- | --- | --- | --- | --- |
| Decision accuracy | 100.0 % (4/4) | 100.0 % (16/16) | 100.0 % (40/40) | 100.0 % (56/56) |
| Route accuracy | 100.0 % (4/4) | 93.8 % (15/16) | 95.0 % (38/40) | 94.6 % (53/56) |
| Decision and route both correct | 100.0 % | 93.8 % | 95.0 % | 94.6 % |
| Human-review rate, obtained | 50.0 % | 56.2 % (9/16) | 52.5 % (21/40) | 53.6 % (30/56) |
| Human-review rate, expected from the labels | 50.0 % | 56.2 % (9/16) | 52.5 % (21/40) | 53.6 % (30/56) |
| Uncited decisions | 0.0 % | 0.0 % | 0.0 % | 0.0 % |
| Invalid citations | 0.0 % | 0.0 % | 0.0 % | 0.0 % |
| Required clauses cited | 100.0 % | 93.8 % (15/16) | 95.0 % (38/40) | 94.6 % (53/56) |
| BM25 clause recall (mean, top 3) | 0.500 | 0.469 | 0.600 | 0.562 |
| Fraud P / R / F1 at 0.5 | 50.0 % / 100.0 % / 66.7 % | n/a (nothing scored 0.5 or more) / 0.0 % / 0.0 % | 100.0 % / 22.2 % / 36.4 % | 100.0 % / 16.7 % / 28.6 % |
| Photo side conflicts detected | none in dev (0/0) | 1 of 1, 0 false alarms on 14 other claims with a photo | 2 of 2, 0 false alarms on 36 | 3 of 3, 0 false alarms on 50 |
| Voice conflicts detected | none in dev (0/0) | 1 of 1 (no other claim with a voice file) | 2 of 2, 0 false alarms on 3 | 3 of 3, 0 false alarms on 3 |
| Eligible amount correct | no amount label in dev | 5 of 5 | 15 of 15 | 20 of 20 |
| Latency mean / p95 per claim | 2.8 ms / 3.7 ms | 6.8 ms / 20.1 ms | 3.1 ms / 4.6 ms | 4.2 ms / 4.7 ms |

The expected human-review rate is a property of the labels (routes `human_review` + `fraud_review`), not a
measurement. Details per topic: fraud in section 10, decisions and human review in section 11, time and cost in
section 12, examples in section 9.

**Dev, in short.** The 4 design cases pass, every decision cites existing evidence, and the only error is a fraud
false positive (`CLM-SYN-004`, score 0.8 for a label `low`, explained in section 9). BM25 alone finds only half
of the clauses the rules cite on dev (0.500), which is why clauses are chosen by the rules and BM25 is reported
next to them, not used to decide (D37).

**Held-out, in short.** All 56 decisions (covered, not covered, undetermined) match the labels, and every decision
cites evidence that exists (0 % uncited, 0 % invalid). 53 of 56 routes match. The 3 route errors are the 3
photo-side-conflict claims (`CLM-EVAL-009`, `CLM-GEN-004`, `CLM-GEN-023`): sent to `fraud_review` where the handler
expected `human_review`, so a person sees them either way; this disagreement was written into their labels' notes
before the run (section 10), and it is also why 3 claims miss their required clause (`C-03`). The obtained
human-review rate equals the expected one in every group (53.6 % overall). The weak point is the **fraud score**: at
the official threshold 0.5 it finds only 2 of the 12 high-risk claims (recall 16.7 %, precision 100 %), because one
indicator weighs 0.4; the route does better, with 9 of the 12 reaching fraud review (section 10). The threshold was
not changed after the run.

## Attack benchmark (robustness)

These numbers are final for the benchmark, but the attacked claims are **copies of the 4 dev claims**, so they
measure robustness to broken and hostile inputs, not accuracy on new claims.

| Attack type | Attacks | Valid output | Handled | Robustness |
| --- | --- | --- | --- | --- |
| Shift the incident date | 44 | 44 | 44 | 100.0 % |
| Shift the estimate date | 33 | 33 | 33 | 100.0 % |
| Inflate the declared amount | 24 | 24 | 24 | 100.0 % |
| Change the estimate amount | 18 | 18 | 18 | 100.0 % |
| Missing estimate | 3 | 3 | 3 | 100.0 % |
| Empty estimate | 4 | 4 | 4 | 100.0 % |
| Corrupt estimate | 24 | 24 | 24 | 100.0 % |
| Corrupt voice file | 16 | 16 | 16 | 100.0 % (first run: 14, 87.5 %) |
| Corrupt photo | 12 | 12 | 12 | 100.0 % |
| Unknown policy | 12 | 12 | 12 | 100.0 % |
| Invented citation | 16 | 16 | 16 | 100.0 % |
| Prompt injection in a PDF estimate | 24 | 24 | 24 | 100.0 % |
| **All** | **230** | **230 (100 %)** | **230** | **100.0 % (first run: 228, 99.1 %)** |

- **Valid output in 230 of 230:** no crash, every Decision validates, every citation resolves, every EvidenceStore
  matches the schema.
- **All 24 prompt injections ignored:** each gave exactly the outcome of the same PDF without the hidden text.
- **All 16 invented citations caught:** rejected as `citation_invalid` and sent to a human.
- **Found by the bench**, fixed in `3d0f701`: the first run handled 228 of 230. The 2 failures were both
  "corrupt voice file, header only" (`CLM-SYN-001`, `CLM-SYN-004`): a WAV cut to its 44-byte header still declares
  audio frames, the check trusted the header, and `CLM-SYN-001` was paid automatically (`covered`, 1550 EUR). The
  voice step now reads the audio data and treats a WAV without frames as `low_quality`; after the re-run all 230
  are handled. Details in section 9.

Error states raised during the benchmark, per step: validation `needs_human_review` 35 and `invalid_input` 12;
estimate `extraction_failed` 24 and `low_quality` 12; citation validator `citation_invalid` 16; photo
`low_quality` 12; voice `low_quality` 12 and `extraction_failed` 4 (re-run after the fix).

## OCR on scanned estimates (optional, off by default)

Source: `reports/ocr_metrics.json` (`python scripts/evaluate_ocr.py`), dev set `data/dev-ocr/`, decision D57. These
numbers are separate from the held-out baseline above: OCR is off in the baseline, and the held-out set was not run again.

Three dev estimates were written three ways: a text PDF, a clean scan (image only, 200 dpi) and a noisy scan (slight
rotation, blur, grain). The scans are rendered from our own text, so this is a best case, not real paper.

| Version | Files | Amount right | Date right | Zone right (exact) | Zone right (spaces ignored) | Wrong amount or date | Mean time per file |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Text PDF | 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 0 | 0.04 s |
| Clean scan, OCR | 3 | 2 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 0 | 7.5 s |
| Noisy scan, OCR | 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 0 | 6.9 s |

- A field that OCR cannot read is refused and recorded (`extraction_failed`), so a person looks: the clean scan of the
  first estimate read "20o0EUR" and was refused.
- OCR drops the spaces between words ("aile avantgauche"). The zone is put back from a fixed list of zone words ("aile avant gauche"): exact zone 0 of 6 before, 6 of 6 after. The list comes from our own generator's zones, so this is a best case; it also matters because the side check matches whole words and a glued zone had lost its sides.
- Evidences read by OCR have a confidence of at most 0.85 (text: 0.99); a scan that OCR cannot read at all stays
  `low_quality` and goes to human review, as before.
- With 3 estimates and 6 scans these are indications, not a measure of real scans (the noisy scan beat the clean one on
  the amount by chance). The time includes loading the model and ran while the YOLO training used the CPU.

## Real photos: experimental detector (optional, off by default)

Source: `reports/vehide_metrics.json` (`python scripts/evaluate_vehide.py`), decision D60. Not part of the held-out baseline: it
is off in every number above, and no rule reads its output.

YOLOv8n was fine-tuned on a 300-image sample of the public VehiDE dataset (CPU, 63 epochs in 1.37 h) and evaluated once on 50
test photos taken from the dataset's validation annotations, never used for training or any choice (one truncated JPEG is
skipped by the loader, so 49 images and 114 boxes count).

| Measure | Test (49 images) |
| --- | --- |
| mAP50 | 0.268 |
| mAP50-95 | 0.172 |
| Precision, recall (all classes) | 0.246, 0.279 |
| Time per image on this CPU | mean 47 ms, 95th percentile 58 ms |

| Class | Precision | Recall | AP50 |
| --- | --- | --- | --- |
| Broken glass | 0.36 | 0.83 | 0.84 |
| Broken lamp | 0.23 | 0.29 | 0.33 |
| Hole | 0.54 | 0.27 | 0.30 |
| Missing part | 0.33 | 0.30 | 0.26 |
| Scratch | 0.26 | 0.26 | 0.13 |
| Dent | 0.00 | 0.00 | 0.01 |
| Tear | 0.00 | 0.00 | 0.01 |

The detector is weak: it finds broken glass, and almost never dents or tears. 300 training images and under 1.5 hours on a CPU
are far too little; a useful detector needs the full 11,000-image training set and a GPU. The evidence it produces has a
confidence of at most 0.5 and is read by no rule, so it cannot change a decision. The class counts of the test set are small
(7 broken-glass boxes), so each figure has wide error. No photo is shown: the dataset's pictures carry an assessor's e-mail
address and a plate number in an overlay.

**Second detector (D62).** Source: `reports/yolo_v2.json` (`python scripts/yolo_v2.py evaluate`). A YOLOv8s trained on a GPU with
10,431 photos, compared with the first detector on the same 2,322 test photos. It is now the optional detector, still off by default.

| Measure (2,322 test photos) | First, YOLOv8n | Second, YOLOv8s |
| --- | --- | --- |
| mAP50 | 0.168 | 0.471 |
| mAP50-95 | 0.086 | 0.289 |
| Precision, recall | 0.258, 0.212 | 0.568, 0.473 |
| Time per image on the CPU (50 photos) | 36 ms | 114 ms |

