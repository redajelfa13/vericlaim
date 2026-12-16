# 12. Processing time, estimated cost and limitations

> **Held-out baseline v1**, one run on 2026-12-09 (commit `149bd21`, `reports/metrics.json`), on the machine
> described below. The dev timings come from the same run. Whisper is not included (default `transcript` engine).

## Hardware

The baseline run was made on one laptop: x86-64 CPU, 16 logical CPUs, 14.8 GB RAM, Linux (kernel 6.14), Python
3.13.3, **no GPU** (`reports/metrics.json`, field `hardware`). An earlier dev-only run on the other team laptop
(Windows 10, 12 logical CPUs, Python 3.11.9) measured 9.4 ms mean per dev claim; it was replaced by the baseline run,
which also regenerated the dev numbers. The Whisper timings come from separate dev-only runs (`reports/whisper_compare.json`).

## Processing time per claim

Wall-clock time of the full pipeline (validation to citation check), default voice engine `transcript`:

| Group | Mean | p95 | Max |
| --- | --- | --- | --- |
| Dev (4) | 2.8 ms | 3.7 ms | 3.8 ms |
| Held-out hand-labelled (16) | 6.8 ms | 20.1 ms | 66.6 ms |
| Held-out generated (40) | 3.1 ms | 4.6 ms | 5.2 ms |
| Held-out all (56) | 4.2 ms | 4.7 ms | 66.6 ms |

The slowest claim (66.6 ms) is `CLM-EVAL-006`, an unreadable PDF estimate (`low_quality`, sent to a human); it is why
the hand-labelled p95 is 20.1 ms. Without it, every held-out claim takes under 6 ms.

Mean time per step, in ms (dev / held-out all 56): estimate 0.38 / 2.09 (PDF parsing), vision (SVG) 0.37 / 0.73,
BM25 check after the decision (v1 and v2, measurement only) 0.73 / 0.55, validation 0.35 / 0.35, consistency
0.12 / 0.10, arbiter 0.11 / 0.09, form 0.10 / 0.09, BM25 retrieval 0.18 / 0.09, fraud 0.09 / 0.09, voice (held-out
only, transcript engine) 0.09, evidence store 0.06 / 0.06, citation check 0.04 / 0.05.

**With the real speech recogniser** (`--asr whisper`, faster-whisper, int8, CPU, 6 dev statements,
`reports/whisper_compare.json`, D46): "small", the model used by `--asr whisper`, takes 2.35 s per statement on
average (max 2.72 s) and 6.57 s to load once; "base" takes 0.79 s (load 3.14 s) but makes many more errors (see the
limits). So a claim with a voice file takes about 2 to 3 seconds with Whisper small. The default engine reads the
transcript text instead.

## Throughput on 1,000 claims

Source: `reports/scale.json` (`python scripts/scale_test.py --generate`, then `--run`). 1,000 synthetic
claims from the dev generator (the 40-claim scenario mix repeated 25 times, seed 2026, in `data/scale-test/`, not in
`data/eval/`), run one after the other in one process on the same laptop (16 logical CPUs, Linux), with the `transcript`
voice engine, OCR off and no vision model. The YOLO training had ended, so the CPU was free.

| Measure | Value |
| --- | --- |
| Claims run, crashes | 1,000, 0 |
| Total time | 3.5 s |
| Throughput | about 17,000 claims per minute |
| Latency per claim | mean 3.5 ms, median 3.1 ms, 95th percentile 5.3 ms, slowest 76.3 ms |
| Peak memory of the process | 71.6 MB |
| Outcomes | 475 automatic, 300 human review, 225 fraud review (525 undetermined, 375 covered, 100 not covered) |

These are speed numbers for small synthetic files, not a forecast for real ones: real PDFs, photos and audio are larger,
Whisper (not used here) takes about 2 seconds per statement, hundreds of times longer than a whole claim here, and OCR takes about 5 to 7 seconds per scanned page.
The outcome mix is the generator's scenario mix, so it says nothing about real portfolios.

## Estimated cost per claim

| Item | Value |
| --- | --- |
| API calls | 0 (no API key, no cloud, no paid service) |
| API cost | **0 EUR per claim** |
| CPU time per claim | process CPU time, mean: 0.0028 s on dev, 0.0042 s on the 56 held-out claims (0.0064 s hand-labelled, 0.0033 s generated) |
| GPU | none |
| Models to download | none for the default run; the optional Whisper small model once (internet needed once) |

The only cost is the laptop's electricity and the reviewer's time for the claims sent to a human (section 11).

## Limitations

**Of the evaluation**
- Only **4 dev claims** carry the organisers' labels. The 56 held-out claims are ours: synthetic, written by a team
  member, so they reflect our idea of the hard cases, not the real distribution of claims.
- The held-out labels were set by the team (Reda Jelfa, Marwa Hanini), not by a claims handler or insurance expert; there is no second annotator.
- The attack benchmark perturbs the 4 dev claims; it measures robustness, not accuracy on new claims.
- Latency is measured on one laptop with tiny files; real PDFs and photos would be slower.

**Of the system** (full list in `docs/decisions.md`, "Known limits")
- **Photos are SVG drawings**, not real photos. The damage side is read from the drawing's text, the damage size
  from its red shapes; thresholds are set on 3 sample drawings. Real photos (VehiDE)
  are used only by an optional, weak detector that no rule reads (D60, section 8).
- **Voice:** the default engine reads the transcript file and does not listen to the audio; it only checks that the
  WAV is readable and holds audio frames. A WAV with a valid header and no sound was the only weakness found by the
  attack benchmark (228 of 230 handled), fixed in commit `3d0f701` (230 of 230 after the re-run, section 8). A
  WAV with audio that is not speech, or speech that differs from the transcript file, is still not detected with
  this engine. With Whisper on the 6 dev statements (one synthetic voice), "base" has a word error rate of 0.123
  and hears the year right in 0 of 6 (2026 heard as 2020); "small" has 0.009 and 5 of 6, at about 3 times the time
  (D46). Because one year is still wrong, a voice conflict only sends a claim to a human and the year of a spoken
  date is not compared. In French (2 statements, D48) "small" reaches 0.293, "base" 0.551. The extractor reads French dates, amounts and sides too (D58, `reports/audio_fields_fr.json`): on the exact text 6 of 6 fields are right; on what "small" heard, date 1 right and 1 missing, amount 2 of 2, side 1 right and 1 missing; "base" heard 2400 for 4200 (a wrong amount, which the amount check sends to a person). A date said without a year is compared on day and month only.
- **Fraud score:** three date/amount signals and one photo signal with fixed weights; no learning, no history of
  the policyholder, no network of garages. It is an indicator for a human, never a proof.
- **Clause retrieval:** BM25 alone finds about half of the clauses the rules cite (mean recall 0.500 on dev, 0.562
  on the 56 held-out claims); the clauses come from the rules, BM25 is only measured next to them. A hybrid
  retriever (BM25 + embeddings) was tried and **not kept**: on 6 dev claims its recall was 0.583, below BM25 v2
  (0.750), at about 10 ms per query instead of 0.25 ms (`reports/rag_compare.json`, D47).
- **Fraud score calibration:** at the official threshold 0.5 the score finds 2 of 12 held-out high-risk claims
  (recall 16.7 %), because one indicator weighs 0.4 (section 10). The threshold was not changed after the run;
  calibrating weights needs a separate validation set.
- **Fraud rings:** the ring check needs every pair in a ring to be linked, so it misses a star-shaped ring and flags
  honest groups that share a car or a company phone (second ring set, not fully independent: precision 57.1 %, recall 66.7 %, section 10).
- **Estimates:** labelled lines only (`Montant total TTC:`, `Date du devis:`, English equivalents); PDFs need a
  text layer unless the optional OCR is switched on (D57, section 8); a UTF-16 text file is reported as `extraction_failed` instead of `low_quality`.
- **Starter data:** `CLM-SYN-004` shares its estimate with `CLM-SYN-001`, which makes it a fraud false positive
  (section 9).
- **Prototype only:** every decision is a recommendation; nothing is paid or refused without a person.
