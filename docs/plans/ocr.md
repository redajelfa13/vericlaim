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
