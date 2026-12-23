# Plan: OCR and invoice reading

Branch `improve/ocr`. Written before any measurement. Time box about 3 hours. The limits are 7 GB VRAM, 6 GB RAM and
85 °C, and the laptop has about 4 GB of RAM free and 7 GB of disk.

## What exists today

- `extractors/estimate.py` reads a `.txt` file or a text PDF. It accepts labelled lines only, written
  `label: value`, with these labels:
  - amount: `Montant total (TTC)`, `Total amount`, `Total TTC`;
  - date: `Date du devis`, `Estimate date`;
  - zone: `Zone`, `Damaged area`.
- A line with no colon, `Net à payer`, `Grand total incl. tax`, `Issued on 19/07/2026` or an Arabic label gives
  nothing. On the validation set the new-style estimates fail on these labels (`docs/plans/parsing.md`).
- `extractors/ocr.py` reads a scanned PDF (image only) with RapidOCR (`rapidocr-onnxruntime` 1.2.3, Apache-2.0,
  Chinese and English models, CPU) only when `VERICLAIM_OCR=1`. The same strict parser then runs, with spaces made
  optional in the labels and a confidence capped at 0.85. Without the flag a scan is `low_quality`, and a person
  checks it.
- Measured so far: 3 synthetic estimates in `data/dev-ocr` (`reports/ocr_metrics.json`).

## Test set `data/ocr_v1` (synthetic, at least 50 invoices)

- `scripts/generate_ocr_invoices.py` renders invoices from a few templates with a fixed seed. Some are in French,
  some mix Arabic and French (bilingual labels, Arabic shop names and words, written with Noto Naskh Arabic).
- Ground truth per invoice: total (EUR), date, plate, shop. Every shop name, plate and address is invented and
  marked "(exemple)". There is no bank data.
- The labels vary on purpose: `Montant total TTC :`, `Net à payer`, `Total TTC` with no colon, `Montant`,
  `المبلغ الإجمالي`, `Grand total incl. tax`. The dates vary too: ISO, `18/11/2026`, `18 novembre 2026`,
  `التاريخ`.
- Scan damage with a fixed seed: rotation, skew, blur, noise, a shadow gradient, low contrast and JPEG artefacts,
  at three levels of severity.
- Each invoice is saved as a JPEG plus an image-only PDF, the form the pipeline reads. The images go to
  `~/vericlaim-data/ocr_v1/`, not git. Only the generator, `labels.json` and a hash manifest are committed.
- **Splits: `dev` (half, used for every choice) and `heldout` (half).** The held-out half is scored once, at the
  end, and never used for tuning.
- Public datasets: I check the licence and size first. Any kept is stored outside the repository and only measured.

## Measurement (`scripts/ocr_eval.py` -> `reports/ocr_v1.json`)

- **Total and date:** the pipeline's own estimate reader runs on each engine's text (the OCR path of
  `extract_estimate`). A field counts as right only if its value is exactly right.
- **Plate and shop:** the pipeline does not extract them. I measure whether the value appears in the OCR text after
  normalisation.
- **Character error rate:** whole page against the rendered text, lines in reading order, spacing normalised.
- **Time:** seconds per page, on the CPU or the GPU, said for each figure.
- **Baselines:**
  1. the pipeline as it is (OCR off: every scan is `low_quality`);
  2. the pipeline with `--ocr` (RapidOCR 1.2.3).

## Candidates

- Engines I can install without root and load: RapidOCR (current), EasyOCR, docTR, and a RapidOCR model with
  Arabic if one loads. The licence of each is checked.
- Tesseract needs a system package, and there is no root here, so it is not run.
- Preprocessing, each step measured on its own on the dev split: deskew, denoise, contrast, binarisation.

## Labels

- New label patterns for amount and date:
  - French: `Net à payer`, `Total à payer`, `Montant`;
  - English: `Grand total incl. tax`, `Issued on`;
  - Arabic: `المبلغ`, `المجموع`, `التاريخ`;
  - separators: a colon, a dash, an equals sign or none.
- Dates are read with `textparse.parse_day`.
- They are turned on by a flag. With the default unchanged, the held-out figures already reported stay valid,
  because they cannot be measured again without `--held-out`.
- Before and after on the dev split. The held-out split of `data/ocr_v1` is scored once with the final settings.

## Backend

- The best engine becomes an optional backend, chosen with `VERICLAIM_OCR_ENGINE`. RapidOCR stays the default, and
  OCR itself stays off by default.
- If the chosen engine is missing, it falls back to RapidOCR, then to `low_quality`.
- A test runs the dev claims with the default settings and checks that decisions, scores and routes are identical.

## Results (2026-12-23)

Measured on `data/ocr_v1`: 60 synthetic invoices that I rendered and then damaged. They are not real scans. 30 are
`dev`, used for every choice, and 30 are `heldout`, scored once at the end. Each split has 30 invoices, so one
invoice is 3.3 points. Full figures are in `reports/ocr_v1.json`, and `scripts/ocr_eval.py` reproduces them.

Fields right, as the pipeline's estimate reader gets them. Each cell gives the default (strict) labels, then
`VERICLAIM_ESTIMATE_LABELS=extended`:

| Engine | Split | Total | Date | Plate in text | Shop in text | CER | s/page |
|---|---|---|---|---|---|---|---|
| Pipeline today (OCR off) | dev | 0 % / 0 % | 0 % / 0 % | 0 % | 0 % | 100 % | n/a |
| RapidOCR 1.2.3 (`--ocr`) | dev | 3 % / 73 % | 10 % / 93 % | 63 % | 67 % | 25.5 % | 2.3 (CPU) |
| docTR 1.2.0 | dev | 7 % / 80 % | 10 % / 100 % | 60 % | 67 % | 19.1 % | 0.12 (GPU) |
| Pipeline today (OCR off) | heldout | 0 % / 0 % | 0 % / 0 % | 0 % | 0 % | 100 % | n/a |
| RapidOCR 1.2.3 (`--ocr`) | heldout | 17 % / 77 % | 20 % / 73 % | 80 % | 83 % | 18.4 % | 1.8 (CPU) |
| docTR 1.2.0 | heldout | 17 % / **90 %** | 23 % / **100 %** | 83 % | 83 % | 14.7 % | 0.11 (GPU) |

- Most of the gain comes from the labels. With the default labels, no engine reads more than one total in six. That
  is because the invoices use `Net à payer`, `Total TTC` with no colon, `Grand total incl. tax`, `Issued on`,
  `Le 18 novembre 2026` and Arabic labels.
- docTR beats RapidOCR on total, date and CER on both splits. On the CPU, in the pipeline itself (10 dev scans,
  model load included), docTR took 1.85 s per page and RapidOCR 1.83 s. docTR read 9 of the 10 totals and
  RapidOCR 7.
- EasyOCR (French and Arabic models) did worse on totals and dates (dev, extended labels: 60 % and 50 % of totals).
  Its Arabic model is the only engine that reads Arabic shop names and plate letters: 90 % and 87 %. The Latin
  engines miss every Arabic shop name and plate letter, and every total labelled only `المجموع`.
- Preprocessing (dev, docTR, extended labels): none gave 80 % of totals, deskew 87 %, denoise 83 %, binarise 83 %,
  contrast (CLAHE) 70 % and all four steps 80 %. These differences are one or two invoices, so I kept no
  preprocessing. With RapidOCR, denoise helps (73 % to 83 %), while contrast and binarisation hurt (53 % and 50 %).
- Joining OCR boxes row by row (`ocr.rows_to_text`) helps EasyOCR, which cuts lines into pieces, and changes nothing
  for docTR or RapidOCR. `ocr_pdf` keeps its old line order.
- Tesseract was not run, because there is no root to install it.

### What changed in the code

- `VERICLAIM_ESTIMATE_LABELS=extended` (off by default) reads the labels listed above, with a colon, a dash, an
  equals sign or nothing as separator. It also reads `Area to repair - ...` as the zone; a bare `Zone` still needs
  its colon. It still refuses dirhams, negative amounts and two different totals.
- `VERICLAIM_OCR_ENGINE=doctr` (off by default) reads scans with docTR. If docTR is not installed or does not load,
  it falls back to RapidOCR with a warning, and then to `low_quality` as before.
- With both flags unset, the 136 dev claims (synthetic-dataset, dev-audio, demo-ring, val_v2) give byte-identical
  decisions to `main`. I checked this once with decision digests, and
  `tests/test_estimate_labels.py::test_dev_claims_get_the_same_decisions_scores_and_routes_by_default` keeps
  checking it.

### Effect of the extended labels on `data/val_v2` (text estimates, no OCR)

| | Default | Extended |
|---|---|---|
| Decision accuracy | 64.0 % | 76.8 % |
| Route accuracy | 50.4 % | 74.4 % |
| Fraud precision / recall at 0.3 | 100 % / 37.0 % | 100 % / 85.2 % |
| Route accuracy, new-style estimates | 9.8 % | 59.0 % |

- val_v2 is not independent for these labels. I knew its new-style labels when I wrote the plan, and I added
  `Area to repair` after its first run with the flag. That run sent "other area in the estimate" claims to
  automatic approval, because the amount was read but the zone was not.
- Two scenarios get worse with the flag. In "no description", 3 decisions were right and 1 now is. In "other area
  in the estimate", 9 were right and 8 now are.
- The committed `reports/eval_v2.json` stays the default run. The held-out set of `scripts/evaluate.py` was not run.

### Limits

- The scans are synthetic: one font, a clean layout, damage added by a program. Real scans and phone photos have
  stamps, handwriting, folds, colour and other layouts, and none of these figures carries over to them.
- 30 invoices per split means a 95 % interval of about ±15 points on a 75 % score.
- Plate and shop are scored as substrings of the OCR text. The pipeline does not extract them.
- The pipeline still compares euros only. A total in dirhams is flagged, not converted.
