"""Streamlit screens of the review portal: the review queue and the claim file with the evidence graph.

The screens only show what the pipeline already produced (decision, EvidenceStore, counterfactual) and save
the reviewer's choice in the local SQLite store (D28). They never change a decision. Text that comes from a
claim is shown with `st.text` / `st.code`, never as HTML.
"""
from __future__ import annotations

import time

import os
from pathlib import Path
from typing import Any, get_args

import pandas as pd
import streamlit as st

from vericlaim.cases import known_limits, load_portal_cases, needs_review, photo_files, source_roots, voice_statement
from vericlaim.evidence_graph import build_graph, to_dot
from vericlaim.letter import draft_letter, draft_letter_fr
from vericlaim.models import Decision, DecisionLabel, EvidenceStore, Route
from vericlaim.network import ring_dot
from vericlaim.pipeline import DISCLAIMER
from vericlaim.review_store import DB_ENV, DEFAULT_DB, latest_reviews, reviews_for, save_review
from vericlaim.second_opinion import summary as opinion_summary

SELECTED = "selected_claim"


def review_db_path() -> Path:
    """Where reviews are saved: `$VERICLAIM_REVIEW_DB` or `local/reviews.sqlite` (git-ignored)."""
    return Path(os.environ.get(DB_ENV, DEFAULT_DB))


@st.cache_data(show_spinner=False)
def get_cases() -> dict[str, dict[str, Any]]:
    """The cases of the portal, computed once per session."""
    return load_portal_cases()


def show_disclaimer() -> None:
    """The D21 disclaimer, shown on every screen."""
    st.warning(f"{DISCLAIMER} All data is synthetic; a decision here is never final until a human reviews it.")


def show_known_limits() -> None:
    """What the prototype does not do or gets wrong, read from docs/decisions.md (the demo must show it)."""
    with st.expander("Known limits of this prototype"):
        limits = known_limits()
        if not limits:
            st.caption("The list of limits is in docs/decisions.md.")
        for item in limits:
            st.markdown(f"- {item}")


def _remember_selection() -> None:
    st.session_state[SELECTED] = st.session_state["claim_picker"]


def _claim_picker(cases: dict[str, dict[str, Any]], label: str = "Claim") -> str:
    """A claim selector whose choice is kept when the user moves from one page to the other."""
    ids = list(cases)
    current = st.session_state.get(SELECTED)
    index = ids.index(current) if current in ids else 0
    claim_id = st.selectbox(label, ids, index=index, key="claim_picker", on_change=_remember_selection)
    st.session_state[SELECTED] = claim_id
    return claim_id


# ------------------------------------------------------------------ review queue


def render_queue() -> None:
    """Review portal home: the claims waiting for a human, and the automatic decisions."""
    st.title("Review portal")
    show_disclaimer()
    cases = get_cases()
    reviews = latest_reviews(review_db_path())
    waiting = {cid: c for cid, c in cases.items() if needs_review(c)}
    st.metric("Claims waiting for a human", sum(1 for cid in waiting if cid not in reviews))

    def row(cid: str, case: dict[str, Any]) -> dict[str, Any]:
        d, review = case["decision"], reviews.get(cid)
        return {"claim": cid, "decision": d["decision"], "route": d["route"], "fraud score": d["fraud_score"],
                "rule": case["rule"]["id"], "confidence": d["confidence"],
                "review": f"{review.action}: {review.final_decision} / {review.final_route}" if review else "waiting"}

    st.subheader("Review queue (human_review and fraud_review)")
    st.dataframe(pd.DataFrame([row(c, v) for c, v in waiting.items()]), hide_index=True, width="stretch")
    with st.expander("Automatic decisions"):
        auto = {cid: c for cid, c in cases.items() if not needs_review(c)}
        st.dataframe(pd.DataFrame([row(c, v) for c, v in auto.items()]), hide_index=True, width="stretch")

    show_known_limits()
    st.subheader("Open a claim file")
    _claim_picker(cases, "Claim to open")
    try:
        st.page_link("pages/claim_file.py", label="Open the claim file", icon=":material/folder_open:")
    except Exception:  # the page link needs the multipage layout; the selection is kept anyway
        st.caption("Choose 'claim file' in the sidebar to open the selected claim.")


# ------------------------------------------------------------------ claim file


def _evidence_table(case: dict[str, Any]) -> pd.DataFrame:
    return pd.DataFrame([
        {"evidence": e["evidence_id"], "type": e["source_type"], "confidence": e["confidence"], "text": e["claim"],
         "source": e.get("source_ref") or ""} for e in case["evidence_store"]["evidences"]])


def _render_chain(chain: dict[str, Any]) -> None:
    """One citation as decision -> rule -> evidence -> source line."""
    ev, src = chain["evidence"], chain["source"]
    cols = st.columns(4)
    with cols[0]:
        st.caption("1. Decision")
        st.text(chain["decision"])
    with cols[1]:
        st.caption("2. Rule")
        st.text(chain["rule"])
    with cols[2]:
        st.caption(f"3. Evidence ({ev['source_type']}, confidence {ev['confidence']:.2f})")
        st.text(f"{chain['citation']}\n{ev['claim']}")
    with cols[3]:
        st.caption("4. Source line")
        if src["found"]:
            st.text(f"{src['file']}, line {src['line_no']}")
            st.code(src["text"], language=None)
        else:
            st.text(src.get("ref") or "no source reference")
            st.caption("raw line not available")


def _review_panel(case: dict[str, Any]) -> None:
    claim_id = case["claim_id"]
    decision = Decision.model_validate(case["decision"])
    st.subheader("Reviewer")
    opened = st.session_state.setdefault(f"opened-{claim_id}", time.time())  # review time starts when the claim is first shown
    with st.form(f"review-{claim_id}"):
        reviewer = st.text_input("Reviewer id (no personal data)", value="reviewer")
        action = st.radio("Action", ["approve", "override"], horizontal=True)
        decisions, routes = list(get_args(DecisionLabel)), list(get_args(Route))
        final_decision = st.selectbox("Final decision (override only)", decisions, index=decisions.index(decision.decision))
        final_route = st.selectbox("Final route (override only)", routes, index=routes.index(decision.route))
        reason = st.text_area("Reason (mandatory for an override)")
        submitted = st.form_submit_button("Save review")
    if submitted:
        try:
            review = save_review(review_db_path(), decision, action, reviewer, final_decision, final_route, reason,
                                 review_seconds=time.time() - opened)
            st.session_state[f"opened-{claim_id}"] = time.time()
            st.success(f"Review saved: {review.action}, final {review.final_decision} / {review.final_route}.")
        except ValueError as exc:
            st.error(f"Not saved: {exc}")
    history = reviews_for(review_db_path(), claim_id)
    if history:
        st.caption("Review history (newest first)")
        st.dataframe(pd.DataFrame([vars(r) for r in history]).drop(columns=["claim_id"]), hide_index=True,
                     width="stretch")


def render_claim_file() -> None:
    """Claim page: decision, evidences, evidence graph, counterfactual and the reviewer panel."""
    st.title("Claim file")
    show_disclaimer()
    cases = get_cases()
    claim_id = _claim_picker(cases)
    case = cases[claim_id]
    d = case["decision"]

    cols = st.columns(5)
    cols[0].metric("Decision", d["decision"])
    cols[1].metric("Route", d["route"])
    cols[2].metric("Confidence", f"{d['confidence']:.2f}")
    cols[3].metric("Fraud score (indicator)", f"{d['fraud_score']:.2f} ({d['fraud_label']})")
    cols[4].metric("Eligible amount", f"{d['eligible_amount_eur']:g} EUR" if d["eligible_amount_eur"] is not None else "-")
    st.text(d["explanation"])
    for err in d["errors"]:
        st.warning(f"{err['state']} ({err['step']}): {err['detail']}")
    if d["fraud_signals"]:
        st.caption("Fraud indicators (not proof of fraud)")
        for signal in d["fraud_signals"]:
            st.text(f"- {signal}")
    if case.get("second_opinion"):
        st.caption(f"Second opinion, not used in the decision: {opinion_summary(case['second_opinion'])}")

    ring = next((e for e in case["evidence_store"]["evidences"] if e["evidence_id"] == "ev-network-ring"), None)
    if ring:
        st.subheader("Linked past claims (ring indicator, not proof)")
        st.caption("Claims of the insurer's history linked pairwise by at least 2 shared identifier types. "
                   "Identifiers are pseudonymised: only their types are shown. The claim being decided is in red.")
        st.graphviz_chart(ring_dot(ring["attributes"]), width="stretch")

    household = next((e for e in case["evidence_store"]["evidences"] if e["evidence_id"] == "ev-network-household"), None)
    if household:
        st.info(f"Household context, no fraud score. {household['claim']}")

    photos = photo_files(case, source_roots())
    if photos:
        st.subheader("Photos (what the vision step measured)")
        for column, (evidence_id, path, caption) in zip(st.columns(len(photos)), photos):
            with column:
                st.image(path.read_text(encoding="utf-8", errors="replace"), caption=caption)

    voice = voice_statement(case, source_roots())
    if voice:
        st.subheader("Voice statement")
        st.caption(f"Transcript by engine '{voice['engine']}' (the transcript is evidence, never a decision)")
        st.text(voice["transcript"])
        if voice["path"] is not None and voice["path"].suffix.lower() == ".wav":
            st.audio(voice["path"].read_bytes(), format="audio/wav")

    st.subheader("What would change this decision")
    st.info(case["counterfactual"]["sentence"])

    st.subheader("Evidence graph: decision, rule, evidence, source line")
    graph = build_graph(case, source_roots())
    st.graphviz_chart(to_dot(graph), width="stretch")
    citations = [c["citation"] for c in graph["chains"]]
    if citations:
        chosen = st.radio("Click a citation to follow it back to the raw line", citations, horizontal=True,
                          key=f"trace-{claim_id}")
        _render_chain(next(c for c in graph["chains"] if c["citation"] == chosen))

    with st.expander("All evidences of the EvidenceStore"):
        st.dataframe(_evidence_table(case), hide_index=True, width="stretch")
    with st.expander("Trace: what each step did and how long it took"):
        st.dataframe(pd.DataFrame(case["trace"]).assign(output_ids=lambda t: t["output_ids"].map(", ".join)),
                     hide_index=True, width="stretch")

    with st.expander("Settlement letter draft"):
        french = st.radio("Letter language", ["English", "Français"], horizontal=True, key=f"letter-lang-{d['claim_id']}") == "Français"
        write = draft_letter_fr if french else draft_letter
        st.code(write(Decision.model_validate(d), EvidenceStore.model_validate(case["evidence_store"])), language=None)

    _review_panel(case)
    show_known_limits()
    show_disclaimer()
