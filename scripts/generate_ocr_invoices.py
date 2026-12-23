"""Render synthetic garage invoices and damage them like scans -> the OCR test set `data/ocr_v1` (docs/plans/ocr.md).

    python scripts/generate_ocr_invoices.py            # 60 invoices, seed 20261223

Writes `data/ocr_v1/labels.json` (ground truth: total in EUR, date, plate, shop, the rendered lines, the split, the
scan damage) and `data/ocr_v1/IMAGES.sha256`. The images go to `$VERICLAIM_OCR_SET` (default
~/vericlaim-data/ocr_v1): `<id>.jpg` and `<id>.pdf`, an image-only PDF, the form the pipeline reads. They are not
committed. Every shop, plate and address is invented and marked "exemple". There is no bank data.

Templates: French, French with Arabic (bilingual labels, Arabic shop names), and English. One font
(DejaVu Sans) for both scripts; Arabic needs Pillow with libraqm. The amount and date labels
vary on purpose: some are read by the current parser, others are not ("Net à payer", "Total TTC" with no colon,
"المبلغ الإجمالي", "Issued on"). Scan damage at three levels: rotation, skew, blur, noise, a shadow gradient, low
contrast and JPEG artefacts. Half the invoices are `dev`, half `heldout` (never used for tuning). Same seed, same files.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import os
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = ROOT / "data" / "ocr_v1"
IMAGES = Path(os.environ.get("VERICLAIM_OCR_SET", Path.home() / "vericlaim-data" / "ocr_v1"))
SEED, COUNT, WIDTH, HEIGHT = 20261223, 60, 1000, 1300
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"  # Latin and Arabic glyphs; Arabic is shaped by libraqm

SHOPS_FR = ["Garage Zelora (exemple)", "Carrosserie Miravel (exemple)", "Atelier Tarsin (exemple)",
            "Garage Bellane (exemple)", "Carrosserie Lumora (exemple)", "Atelier Corvenne (exemple)"]
SHOPS_AR = ["مرآب زيلورا", "ورشة ميرافيل", "كراج طرسين", "مرآب بيلان"]
PARTS = [("Pare-chocs avant", "صدام أمامي"), ("Portière arrière gauche", "باب خلفي أيسر"), ("Rétroviseur droit", "مرآة يمنى"),
         ("Phare avant droit", "مصباح أمامي أيمن"), ("Aile avant gauche", "جناح أمامي أيسر"), ("Peinture", "صباغة"),
         ("Main d'oeuvre (h)", "اليد العاملة")]
MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
          "décembre"]
LEVELS = {"light": dict(rot=1.0, shear=0.0, blur=0.4, noise=4, shadow=0.0, contrast=0.95, jpeg=75),
          "medium": dict(rot=2.5, shear=0.03, blur=0.9, noise=10, shadow=0.25, contrast=0.75, jpeg=45),
          "heavy": dict(rot=4.0, shear=0.06, blur=1.4, noise=18, shadow=0.45, contrast=0.55, jpeg=25)}


def _money(x: float) -> str:
    return f"{x:,.2f}".replace(",", " ").replace(".", ",")   # 1 850,00


def invoice(i: int, rng: random.Random) -> dict:
    """The facts and the rendered lines of one invoice."""
    template = ["fr", "fr_noncolon", "ar_fr", "en"][i % 4]
    day = dt.date(2026, 1, 1) + dt.timedelta(days=rng.randrange(330))
    plate = (f"{rng.randrange(10000, 99999)}-{rng.choice('ابدهو')}-{rng.randrange(1, 90)}" if template == "ar_fr" else
             f"{rng.choice('ABCDEFGH')}{rng.choice('JKLMNPRS')}-{rng.randrange(100, 999)}-{rng.choice('TUVWXYZ')}{rng.choice('ABCDE')}")
    shop_ar = rng.choice(SHOPS_AR) if template == "ar_fr" else None
    shop = shop_ar or rng.choice(SHOPS_FR)
    items = [(p, round(rng.uniform(80, 900), 2)) for p in rng.sample(PARTS, rng.randint(2, 4))]
    ht = round(sum(v for _, v in items), 2)
    total = round(ht * 1.2, 2)
    n = rng.randrange(1000, 9999)
    lines: list[tuple[str, bool]] = []
    if template == "ar_fr":
        lines += [(shop, True), ("Garage - Carrosserie (exemple)", False), ("12 rue de l'Exemple (fictif)", False),
                  (f"فاتورة / Devis n° D-{n}", True)]
        lines += [(f"التاريخ / Date : {day:%d/%m/%Y}", True), (f"Immatriculation / الترقيم : {plate}", True)]
        lines += [(f"{fr} / {ar} {_money(v)} EUR", True) for (fr, ar), v in items]
        lines += [(f"Total HT : {_money(ht)} EUR", False), ("TVA 20 %", False),
                  (rng.choice([f"المبلغ الإجمالي / Total TTC : {_money(total)} EUR", f"المجموع {_money(total)} EUR"]), True)]
    elif template == "en":
        lines += [(shop, False), (f"REPAIR QUOTE Q-{n} (synthetic)", False), (f"Issued on {day:%d/%m/%Y}", False),
                  (f"Registration: {plate}", False)]
        lines += [(f"{fr}   {_money(v)}", False) for (fr, _), v in items]
        lines += [(f"Grand total incl. tax: EUR {total:.2f}", False)]
    else:
        date_line = rng.choice([f"Date du devis : {day.isoformat()}", f"Date : {day:%d/%m/%Y}",
                                f"Le {day.day} {MONTHS[day.month - 1]} {day.year}"])
        lines += [(shop, False), ("15 avenue de l'Exemple, 00000 Villefictive", False), (f"DEVIS N° D-{n}", False),
                  (date_line, False), (f"Véhicule immatriculé {plate}", False)]
        lines += [(f"{fr}  .......  {_money(v)} €", False) for (fr, _), v in items]
        lines += [(f"Total HT {_money(ht)} €", False), (f"TVA 20 % {_money(total - ht)} €", False)]
        lines += [(rng.choice([f"Montant total TTC : {_money(total)} EUR", f"Montant : {_money(total)} EUR"])
                   if template == "fr" else rng.choice([f"Net à payer {_money(total)} €", f"Total TTC {_money(total)} €"]), False)]
    lines.append(("Document synthétique - aucune valeur", False))
    return {"template": template, "total_eur": total, "date": day.isoformat(), "plate": plate, "shop": shop,
            "lines": [t for t, _ in lines]}


def render(lines: list[str]):
    from PIL import Image, ImageDraw, ImageFont
    page = Image.new("L", (WIDTH, HEIGHT), 255)
    draw = ImageDraw.Draw(page)
    body, title = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT, 34)
    y = 70
    for k, text in enumerate(lines):
        draw.text((70, y), text, fill=0, font=title if k == 0 else body)
        y += 90 if k == 0 else 62
    return page


def damage(page, level: str, rng: random.Random):
    import numpy as np
    from PIL import Image, ImageEnhance, ImageFilter
    p = LEVELS[level]
    page = page.transform(page.size, Image.Transform.AFFINE, (1, rng.uniform(-p["shear"], p["shear"]), 0, 0, 1, 0),
                          fillcolor=255)
    page = page.rotate(rng.uniform(-p["rot"], p["rot"]), resample=Image.Resampling.BICUBIC, fillcolor=255, expand=False)
    page = page.filter(ImageFilter.GaussianBlur(p["blur"]))
    a = np.asarray(page, dtype=np.float32)
    if p["shadow"]:
        ramp = np.linspace(1 - p["shadow"], 1, a.shape[1])[None, :] if rng.random() < 0.5 else \
            np.linspace(1, 1 - p["shadow"], a.shape[0])[:, None]
        a = a * ramp
    a = a + np.random.default_rng(rng.randrange(2**32)).normal(0, p["noise"], a.shape)
    page = ImageEnhance.Contrast(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))).enhance(p["contrast"])
    buf = io.BytesIO()
    page.save(buf, "JPEG", quality=p["jpeg"])
    return buf.getvalue()


def main() -> int:
    from PIL import Image
    rng = random.Random(SEED)
    IMAGES.mkdir(parents=True, exist_ok=True)
    LABELS.mkdir(parents=True, exist_ok=True)
    order = list(range(COUNT))
    rng.shuffle(order)
    heldout = set(order[: COUNT // 2])
    cases, hashes = [], []
    for i in range(COUNT):
        case_id = f"OCR-{i + 1:03d}"
        facts = invoice(i, rng)
        level = ["light", "medium", "heavy"][(i // 4) % 3]
        jpeg = damage(render(facts["lines"]), level, rng)
        (IMAGES / f"{case_id}.jpg").write_bytes(jpeg)
        Image.open(io.BytesIO(jpeg)).save(IMAGES / f"{case_id}.pdf", "PDF", resolution=150)
        hashes.append(f"{hashlib.sha256(jpeg).hexdigest()}  {case_id}.jpg")
        cases.append({"id": case_id, "split": "heldout" if i in heldout else "dev", "damage": level, **facts})
    (LABELS / "labels.json").write_text(json.dumps(cases, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (LABELS / "IMAGES.sha256").write_text("\n".join(hashes) + "\n", encoding="utf-8")
    print(f"{COUNT} invoices: labels in {LABELS}, images in {IMAGES}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
