# OCR test set v1 (60 synthetic invoices)

These are synthetic garage invoices made on 2026-12-23 for `improve/ocr` by `scripts/generate_ocr_invoices.py`
(seed 20261223). There are four templates: French, French with no colon after the labels, French mixed with Arabic,
and English. Each invoice is damaged like a scan at one of three levels (light, medium, heavy): rotation, skew, blur,
noise, a shadow, low contrast and JPEG artefacts.

- `labels.json` is the ground truth for each invoice: the total in EUR, the date, the plate, the shop, the rendered
  lines, the split and the damage level.
- `IMAGES.sha256` lists the hashes of the images. They are not in git: they are written to
  `~/vericlaim-data/ocr_v1/` (`<id>.jpg` and an image-only `<id>.pdf`), and the same seed gives the same files.
- The split is `dev` (30 invoices, used for every choice) and `heldout` (30 invoices, scored once at the end and
  never used for tuning).

Every shop, plate and address is invented, and there is no bank data. These are rendered pages with made-up damage,
not real scans: real scans have other faults (handwriting, stamps, folds, colour, phone photos), and a score here
does not carry over to them.
