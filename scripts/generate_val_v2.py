"""Generate the validation set `data/val_v2/` (125 synthetic claims) used to re-measure the system.

Labels come from the parameters of each scenario below, decided from the contract clauses C-01 to C-05. No rule of
the pipeline is imported or run here. See data/val_v2/README.md for how independent this set is, and is not.

    python scripts/generate_val_v2.py              # write data/val_v2/ and its MANIFEST.sha256
    python scripts/generate_val_v2.py --out DIR    # write somewhere else (tests)

Deterministic: same seed, same bytes.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import random
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "data" / "val_v2"
SEED = 20261216  # the older generator uses 42
MANIFEST = "MANIFEST.sha256"

SCENARIOS = {  # name -> number of claims
    "clean": 34, "no_declared_amount": 6, "no_incident_type": 6,
    "mechanical": 12, "no_collision_cover": 8, "outside_period": 8,
    "unknown_policy": 6, "no_estimate": 8, "no_attachment": 5, "no_description": 5,
    "estimate_before_incident": 9, "inflated_amount": 9, "other_area_in_estimate": 9,
}
FRAUD = ("estimate_before_incident", "inflated_amount", "other_area_in_estimate")
MISSING = ("unknown_policy", "no_estimate", "no_attachment", "no_description")
EXCLUDED = ("mechanical", "no_collision_cover", "outside_period")

POLICIES = [
    {"policy_id": f"POL-V2-{n}", "product": product, "effective_from": start, "effective_to": end,
     "coverage": coverage, "deductible_eur": deductible}
    for n, product, start, end, coverage, deductible in [
        (101, "auto-premium", "2026-01-01", "2026-12-31", ["collision_damage", "theft", "glass"], 250),
        (102, "auto-standard", "2026-02-15", "2027-02-14", ["collision_damage"], 600),
        (103, "auto-standard", "2026-04-01", "2027-03-31", ["collision_damage", "glass"], 450),
        (201, "auto-basic", "2026-01-01", "2026-12-31", ["third_party_liability"], 0),
    ]
]
COLLISION_POLICIES = POLICIES[:3]

# area key -> (view, French, English, opposite key, red box x0 y0 x1 y1)
AREAS = {
    "front_door_left": ("side", "portiere avant gauche", "front left door", "front_door_right", (465, 280, 620, 395)),
    "front_door_right": ("side", "portiere avant droite", "front right door", "front_door_left", (465, 280, 620, 395)),
    "rear_door_left": ("side", "portiere arriere gauche", "rear left door", "rear_door_right", (645, 280, 800, 395)),
    "rear_door_right": ("side", "portiere arriere droite", "rear right door", "rear_door_left", (645, 280, 800, 395)),
    "wing_left": ("side", "aile avant gauche", "front left wing", "wing_right", (215, 345, 430, 420)),
    "wing_right": ("side", "aile avant droite", "front right wing", "wing_left", (215, 345, 430, 420)),
    "bumper_front": ("front", "pare-chocs avant", "front bumper", "bumper_rear", (480, 440, 720, 530)),
    "bumper_rear": ("rear", "pare-chocs arriere", "rear bumper", "bumper_front", (460, 355, 740, 455)),
}
DESCRIPTIONS = {
    "fr": ["Quelqu'un m'a accroche au rond-point, degats sur {fr}.",
           "En sortant du garage j'ai touche un poteau : {fr} enfoncee.",
           "Accrochage sur le boulevard ce matin, {fr} abimee.",
           "Un camion de livraison a recule dans ma voiture ({fr}).",
           "Retrouve la voiture cabossee au marche, c'est la {fr}."],
    "en": ["Another driver clipped my car at a roundabout, damage to the {en}.",
           "I misjudged the gate and hit it with the {en}.",
           "Delivery van backed into me, the {en} is dented.",
           "Found the car scratched in the office parking, {en}.",
           "Low speed bump in traffic; {en} cracked."],
    "mix": ["Accrochage at the parking, {fr} is damaged, the other driver left.",
            "Un scooter m'a percute, big dent on the {en}.",
            "Hit a pillar en faisant un creneau, {en} / {fr}.",
            "Petit crash hier soir, the {en} needs repair svp."],
}
MECHANICAL = [("Le moteur a lache sur l'autoroute, aucun choc.", "moteur"),
              ("Gearbox stopped working in traffic, nothing hit the car.", "boite de vitesses"),
              ("Embrayage casse dans une cote, no collision at all.", "embrayage"),
              ("Battery and alternator died overnight, pas d'accident.", "alternateur")]

# Estimate layouts, none taken from the older generator. "usual" keeps the field names of the starter estimate
# ("Zone", "Montant total TTC", "Date du devis"); "new" words them differently.
USUAL_LAYOUTS = [
    "CARROSSERIE FICTIVE DU PORT\nDossier {ref}\n\nZone: {zone}\nMain d'oeuvre et pieces\nMontant total TTC: {amount} EUR\nDate du devis: {iso}\nValable 30 jours",
    "** Devis (donnees inventees) **\nDate du devis: {iso}\nMontant total TTC: {amount} EUR\nZone: {zone}\nNotre ref {ref}",
    "Atelier Exemple - devis n. {ref}\nZone: {zone}\nTVA incluse\nMontant total TTC: {amount} EUR\nDate du devis: {iso}\nMerci de votre confiance",
]
NEW_LAYOUTS = [
    "REPAIR QUOTE {ref} (synthetic)\nIssued on {dmy}\nArea to repair - {zone}\nGrand total incl. tax: EUR {amount}",
    "Garage Fictif Atlas\nLe {dmy}\nTravaux sur : {zone}\nNET A PAYER TTC ...... {spaced} €\n({ref})",
    "devis rapide {ref}\npartie: {zone}\nprix final {amount} euros ttc\nfait le {dmy}",
]


def typos(text: str, rng: random.Random, count: int) -> str:
    """Swap or drop `count` letters inside words, never digits."""
    chars = list(text)
    for _ in range(count):
        spots = [i for i in range(1, len(chars) - 1) if chars[i].isalpha() and chars[i + 1].isalpha()]
        if not spots:
            break
        i = rng.choice(spots)
        if rng.random() < 0.5:
            chars[i], chars[i + 1] = chars[i + 1], chars[i]
        else:
            del chars[i]
    return "".join(chars)


def svg(area: str) -> str:
    """A synthetic damage drawing: the car of the starter sample, one red box, new wording."""
    view, fr, _, _, (x0, y0, x1, y1) = AREAS[area]
    body = ('<path d="M170 460 L260 300 Q290 250 370 245 L790 245 Q875 250 935 325 L1030 460 Z" fill="#f7f8f9" stroke="#243746" stroke-width="12"/>\n'
            '  <circle cx="340" cy="470" r="72" fill="#243746"/><circle cx="865" cy="470" r="72" fill="#243746"/>'
            if view == "side" else
            '<path d="M250 470 L305 260 Q330 205 390 180 L810 180 Q870 205 895 260 L950 470 Z" fill="#f9fbfa" stroke="#243746" stroke-width="12"/>')
    seen = {"side": "de cote", "front": "de face", "rear": "de l'arriere"}[view]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="700" viewBox="0 0 1200 700" role="img" aria-labelledby="title desc">
  <title id="title">Schema fictif des degats ({view})</title>
  <desc id="desc">Voiture vue {seen} ; la partie touchee est {fr}.</desc>
  <rect width="1200" height="700" fill="#eef2f5"/>
  {body}
  <path d="M{x0} {y0} L{x1} {y0} L{x1} {y1} L{x0} {y1} Z" fill="#dc4b4b" fill-opacity=".72" stroke="#a82222" stroke-width="10"/>
  <text x="55" y="80" font-family="sans-serif" font-size="30" fill="#243746">IMAGE INVENTEE - {fr}</text>
</svg>
"""


def write_pdf(path: Path, text: str) -> None:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    page = canvas.Canvas(str(path), pagesize=A4, invariant=1)
    page.setFont("Helvetica", 12)
    for i, line in enumerate(text.split("\n")):
        page.drawString(60, 780 - 20 * i, line)
    page.save()


def make_claim(claim_id: str, scenario: str, rng: random.Random, folder: Path) -> tuple[dict, dict]:
    """One claim, its files under `folder`, and the label that follows from the scenario."""
    policy = rng.choice(COLLISION_POLICIES)
    if scenario == "no_collision_cover":
        policy = POLICIES[3]
    start = dt.date.fromisoformat(policy["effective_from"])
    day = start + dt.timedelta(days=rng.randint(12, (dt.date(2026, 11, 20) - start).days))
    if scenario == "outside_period":
        day = start - dt.timedelta(days=rng.randint(6, 80))
    area = rng.choice(list(AREAS))
    language = rng.choice(["fr", "en", "mix"])
    style = rng.choice(["usual", "new"])
    amount = rng.randrange(700, 6500, 10)
    estimate_area, kind = area, "collision"
    estimate_day = day + dt.timedelta(days=rng.randint(0, 18))
    declared = round(amount * rng.uniform(0.96, 1.04))
    description = rng.choice(DESCRIPTIONS[language]).format(fr=AREAS[area][1], en=AREAS[area][2])
    zone = AREAS[area][1]
    if scenario == "mechanical":
        kind, language = "mechanical_failure", "mix"
        description, zone = rng.choice(MECHANICAL)
    elif scenario == "estimate_before_incident":
        estimate_day = day - dt.timedelta(days=rng.randint(6, 60))
    elif scenario == "inflated_amount":
        declared = round(amount * rng.uniform(1.8, 3.5))
    elif scenario == "other_area_in_estimate":
        estimate_area = AREAS[area][3]
        zone = AREAS[estimate_area][1]
    with_typos = rng.random() < 0.4
    if with_typos:
        description = typos(description, rng, rng.randint(1, 3))

    folder.mkdir(parents=True)
    attachments = []
    if scenario not in ("mechanical", "no_attachment"):
        (folder / "photo.svg").write_text(svg(area), encoding="utf-8", newline="\n")
        attachments.append("photo.svg")
    if scenario not in ("no_estimate", "no_attachment"):
        layout = rng.choice(USUAL_LAYOUTS if style == "usual" else NEW_LAYOUTS)
        text = layout.format(ref=f"Q-{rng.randint(1000, 9999)}", zone=zone, amount=amount, iso=estimate_day.isoformat(),
                             dmy=estimate_day.strftime("%d/%m/%Y"), spaced=f"{amount:,}".replace(",", " ") + ",00")
        if rng.random() < 0.25:
            write_pdf(folder / "devis.pdf", text)
            attachments.append("devis.pdf")
        else:
            (folder / "devis.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
            attachments.append("devis.txt")
    else:
        style = None

    claim = {"claim_id": claim_id,
             "policy_id": f"POL-V2-{rng.randint(900, 999)}" if scenario == "unknown_policy" else policy["policy_id"],
             "incident": {"date": day.isoformat(), "type": kind,
                          "description": "" if scenario == "no_description" else description},
             "estimated_amount_eur": declared,
             "attachments": [f"claims/{claim_id}/{a}" for a in attachments],
             "reported_by": "policyholder"}
    if scenario == "no_incident_type":
        del claim["incident"]["type"]
    if scenario == "no_declared_amount":
        del claim["estimated_amount_eur"]

    if scenario in FRAUD:
        decision, route, fraud, eligible = "undetermined", "fraud_review", "high", None
    elif scenario in MISSING:
        decision, route, fraud, eligible = "undetermined", "human_review", "unknown", None
    elif scenario in EXCLUDED:
        decision, route, fraud, eligible = "not_covered", "automatic", "low", None
    else:
        decision, route, fraud = "covered", "automatic", "low"
        eligible = max(0, amount - policy["deductible_eur"])
    label = {"claim_id": claim_id, "scenario": scenario, "coverage_decision": decision, "route": route,
             "fraud_risk": fraud, "eligible_amount_eur": eligible, "estimate_style": style,
             "language": language, "typos": with_typos}
    return claim, label


def manifest_lines(out: Path) -> list[str]:
    """`<sha256>  <relative path>` for every file of the set except the manifest itself."""
    files = sorted(p for p in out.rglob("*") if p.is_file() and p.name != MANIFEST)
    return [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(out).as_posix()}" for p in files]


def generate(out: Path = DEFAULT_OUT, seed: int = SEED) -> int:
    """Write the set into `out` (README.md, if present, is kept and hashed); return the number of claims."""
    rng = random.Random(seed)
    order = [name for name, n in SCENARIOS.items() for _ in range(n)]
    rng.shuffle(order)  # the claim number says nothing about the scenario
    out.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(out / "claims", ignore_errors=True)
    claims, labels = [], []
    for i, scenario in enumerate(order, 1):
        claim_id = f"CLM-V2-{i:03d}"
        claim, label = make_claim(claim_id, scenario, rng, out / "claims" / claim_id)
        claims.append(claim)
        labels.append(label)
    for name, value in (("claims.json", claims), ("labels.json", labels), ("policies.json", POLICIES)):
        (out / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")
    (out / MANIFEST).write_text("\n".join(manifest_lines(out)) + "\n", encoding="utf-8", newline="\n")
    return len(claims)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    print(f"{generate(args.out)} claims written to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
