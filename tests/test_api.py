"""HTTP API (src/vericlaim/api.py): GET /health and POST /audit give the pipeline's own decision, never a new one."""
import json
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from vericlaim import api  # noqa: E402
from vericlaim.cli import load_dataset  # noqa: E402
from vericlaim.pipeline import process_claim  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RING = ROOT / "data" / "demo-ring"
client = TestClient(api.app)


def _upload(claim: dict, base: Path) -> tuple[dict, list]:
    """The claim with attachments renamed to their file names, and the files to send with it."""
    files = []
    for name in claim["attachments"]:
        path = (base / name).resolve()
        files.append(("files", (path.name, path.read_bytes())))
        sidecar = path.with_suffix(".txt")
        if path.suffix == ".wav" and sidecar.exists():   # the transcript the default speech step reads
            files.append(("files", (sidecar.name, sidecar.read_bytes())))
    return {**claim, "attachments": [Path(a).name for a in claim["attachments"]]}, files


def test_health_answers():
    response = client.get("/health")
    assert response.status_code == 200 and response.json()["status"] == "ok"


def test_audit_with_files_gives_the_same_decision_as_the_pipeline():
    claims, policies = load_dataset(RING)
    expected = process_claim(claims[0], policies, RING).decision
    claim, files = _upload(claims[0], RING)
    response = client.post("/audit", data={"claim": json.dumps(claim)}, files=files)
    assert response.status_code == 200, response.text
    body = response.json()
    got = body["decision"]
    assert (got["decision"], got["route"], got["fraud_score"], got["eligible_amount_eur"]) == \
        (expected.decision, expected.route, expected.fraud_score, expected.eligible_amount_eur)
    assert body["flags"] == expected.fraud_signals and body["flags"]
    assert body["ring"]["rules"]["size"] == 4 and body["ring"]["graph"]["in_ring"] is True
    assert "fraud_model" in body["second_opinion"]


def test_audit_accepts_a_plain_json_claim_and_reports_what_is_missing():
    claims, _ = load_dataset(RING)
    response = client.post("/audit", json=claims[0])
    assert response.status_code == 200
    body = response.json()
    assert body["decision"]["needs_human_review"] is True      # no files sent: a person checks it
    assert body["ring"]["rules"]["size"] == 4                     # the ring check needs no file


@pytest.mark.parametrize("name", ["../escape.txt", "sub/dir.txt", ".hidden", "a\\..\\b.txt"])
def test_unsafe_upload_names_are_refused(name):
    response = client.post("/audit", data={"claim": "{}"}, files=[("files", (name, b"x"))])
    assert response.status_code == 400


def test_bad_requests_are_refused_cleanly(monkeypatch):
    assert client.post("/audit", content=b"{not json", headers={"content-type": "application/json"}).status_code == 422
    assert client.post("/audit", data={"other": "x"}).status_code == 422          # multipart without a claim
    monkeypatch.setattr(api, "MAX_FILE_BYTES", 10)
    response = client.post("/audit", data={"claim": "{}"}, files=[("files", ("a.txt", b"x" * 11))])
    assert response.status_code == 413
