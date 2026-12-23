"""HTTP API over the pipeline: `GET /health` and `POST /audit`.

    pip install -r requirements-api.txt
    uvicorn vericlaim.api:app --app-dir src --port 8000

`POST /audit` takes either a JSON claim (the format of `data/synthetic-dataset/claims.json`), or a multipart form
with a `claim` field (JSON) and the attachment files under `files`. In the multipart form, the claim's
`attachments` name the uploaded files. The claim goes through `pipeline.process_claim`, the same call as the CLI,
so the decision is the CLI's. The response holds the decision, its fraud flags, the second opinion and the
ring-check result.

Uploads go to a temporary folder that is deleted after the call. The pipeline only reads attachments inside that
folder (`validation._inside`). Policies come from `VERICLAIM_POLICIES` (default: the synthetic dataset's). Model
weights are never part of the app: the optional photo and speech models are read from the paths in their own
environment variables (`VERICLAIM_YOLO_WEIGHTS`, `VERICLAIM_DARIJA_MODEL`), for example a mounted volume.
"""
from __future__ import annotations

import json
import os
import re
import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile

from vericlaim.cli import DEFAULT_DATA
from vericlaim.models import Policy
from vericlaim.pipeline import DISCLAIMER, process_claim

POLICIES_ENV = "VERICLAIM_POLICIES"
MAX_FILES = 20
MAX_FILE_BYTES = 20 * 1024 * 1024
_SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9 ._-]{0,120}")

app = FastAPI(title="VeriClaim", description="Claim audit prototype on synthetic data. " + DISCLAIMER)


@lru_cache(maxsize=1)
def _policies() -> tuple[Policy, ...]:
    """The policies claims are checked against, read once (`VERICLAIM_POLICIES`, a policies.json file)."""
    path = Path(os.environ.get(POLICIES_ENV) or DEFAULT_DATA / "policies.json")
    try:
        return tuple(Policy.model_validate(p) for p in json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        raise RuntimeError(f"cannot read the policies at {path}: {exc}") from exc


@app.get("/health")
def health() -> dict[str, Any]:
    """Liveness, and how many policies the app can check claims against."""
    return {"status": "ok", "policies": len(_policies())}


async def _read_request(request: Request) -> tuple[Any, list[UploadFile]]:
    """The claim and the uploaded files, or an HTTP error for a request the API cannot take."""
    if request.headers.get("content-type", "").startswith("multipart/form-data"):
        form = await request.form(max_files=MAX_FILES, max_fields=10)
        raw = form.get("claim")
        if raw is None:
            raise HTTPException(422, "multipart request without a 'claim' field")
        text = (await raw.read()).decode("utf-8-sig") if isinstance(raw, UploadFile) else raw
        files = [f for f in form.getlist("files") if isinstance(f, UploadFile)]
    else:
        text, files = (await request.body()).decode("utf-8-sig", errors="replace"), []
    try:
        return json.loads(text), files
    except json.JSONDecodeError as exc:
        raise HTTPException(422, f"the claim is not valid JSON: {exc}") from exc


@app.post("/audit")
async def audit(request: Request) -> dict[str, Any]:
    """Run one claim through the pipeline: decision, fraud flags, second opinion, ring check."""
    claim, files = await _read_request(request)
    with tempfile.TemporaryDirectory(prefix="vericlaim-") as tmp:
        base = Path(tmp) / "claim"
        base.mkdir()
        for upload in files:
            name = upload.filename or ""
            if not _SAFE_NAME.fullmatch(name) or ".." in name:
                raise HTTPException(400, f"unsafe file name: {name!r}")
            data = await upload.read(MAX_FILE_BYTES + 1)
            if len(data) > MAX_FILE_BYTES:
                raise HTTPException(413, f"{name} is larger than {MAX_FILE_BYTES} bytes")
            (base / name).write_bytes(data)
        result = await run_in_threadpool(process_claim, claim, list(_policies()), base)
    ring = next((e.attributes for e in result.store.evidences if e.evidence_id == "ev-network-ring"), None)
    return {
        "claim_id": result.claim_id,
        "disclaimer": DISCLAIMER,
        "decision": result.decision.model_dump(mode="json"),
        "flags": result.decision.fraud_signals,
        "second_opinion": result.second_opinion,
        "ring": {"rules": {"size": ring["size"], "claim_ids": ring["claim_ids"]} if ring else None,
                 "graph": result.second_opinion.get("ring_graph")},
    }
