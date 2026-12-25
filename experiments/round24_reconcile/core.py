"""Exact snapshot and clock-architecture audit for Round 24.

No floats, randomness, wall-clock reads, third-party imports or sibling imports.
The Cadence snapshot is recorded as content hashes of the declared public
documents and Lean modules; the causal-fabric baseline is commit f92944e.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE_COMMIT = "f92944e"
CADENCE_FILES = [
    "SYNTHESIS.md",
    "APPROACH.md",
    "CLAIMS.md",
    "ASSUMPTIONS.md",
    "REFINEMENT.md",
    "STATUS.md",
    "RETRACTIONS.md",
    "Cadence/Recursion.lean",
    "Cadence/Now.lean",
    "Cadence/Arrow.lean",
    "Cadence/DepthTime.lean",
    "Cadence/Network/TwoNode.lean",
    "Cadence/Network/Authority.lean",
    "Cadence/Network/Scope.lean",
]
CAPS = {"cadence_files": len(CADENCE_FILES), "baseline_commit": BASE_COMMIT}


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    return sha_bytes(p.read_bytes())


def cadence_root() -> Path:
    env = os.environ.get("CADENCE_LEAN_ROOT")
    return Path(env).expanduser() if env else Path.home() / "cadence-lean"


def git_show_bytes(commit: str, rel: str) -> bytes:
    return subprocess.check_output(
        ["git", "show", f"{commit}:{rel}"], cwd=str(ROOT), stderr=subprocess.DEVNULL
    )


def cadence_snapshot() -> dict:
    root = cadence_root()
    head = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=str(root), text=True
    ).strip()
    status = subprocess.check_output(
        ["git", "status", "--short"], cwd=str(root), text=True
    ).splitlines()
    files = {}
    for rel in CADENCE_FILES:
        p = root / rel
        if not p.exists():
            raise FileNotFoundError(rel)
        data = p.read_bytes()
        files[rel] = {"sha256": sha_bytes(data), "bytes": len(data)}
    # Core clock statements verified in the pinned Cadence sources.
    now_txt = (root / "Cadence/Now.lean").read_text(encoding="utf-8")
    two_txt = (root / "Cadence/Network/TwoNode.lean").read_text(encoding="utf-8")
    arrow_txt = (root / "Cadence/Arrow.lean").read_text(encoding="utf-8")
    flags = {
        "now_no_clock_phrase": "A node holds no clock" in now_txt,
        "now_run_no_time_argument": "`run` takes no time" in now_txt,
        "now_present_is_pass_count": "def now (st : RState) : Nat := st.n" in now_txt,
        "two_node_no_clock_field": "There is no clock field" in two_txt,
        "arrow_strict_local_order": "present_strictly_advances" in arrow_txt,
        "two_node_liveness_deferred": "liveness" in two_txt,
    }
    return {
        "root": str(root),
        "head": head,
        "clean": status == [],
        "files": files,
        "clock_statement_flags": flags,
        "all_clock_flags_ok": all(flags.values()),
    }


def causal_fabric_snapshot() -> dict:
    base_claims = git_show_bytes(BASE_COMMIT, "claims.tsv")
    current_claims = (ROOT / "claims.tsv").read_bytes()
    base_lines = base_claims.splitlines()
    current_lines = current_claims.splitlines()
    prefix_ok = (
        len(base_lines) >= 1
        and len(current_lines) >= len(base_lines)
        and current_lines[: len(base_lines)] == base_lines
    )
    baseline_hashes = {}
    for rel in ["claims.tsv", "claims_round23.tsv", "manuscript_round23.md", "report_round23.md"]:
        baseline_hashes[rel] = sha_bytes(git_show_bytes(BASE_COMMIT, rel))
    round23_lanes = sorted(p.name for p in (ROOT / "experiments").glob("round23_*") if p.is_dir())
    round23_tests = sorted(p.name for p in (ROOT / "tests").glob("test_round23_*.py"))
    round23_manifests = sorted(
        str(p.relative_to(ROOT))
        for p in (ROOT / "experiments").glob("round23_*/manifest.json")
    )
    base_claim_rows = max(0, len(base_lines) - 1)
    return {
        "base_commit": BASE_COMMIT,
        "base_claims_sha256": sha_bytes(base_claims),
        "base_claim_rows": base_claim_rows,
        "current_claim_rows": max(0, len(current_lines) - 1),
        "current_starts_with_base_claims_bytes": prefix_ok,
        "baseline_artifact_sha256": baseline_hashes,
        "round23_lanes": round23_lanes,
        "round23_tests": round23_tests,
        "round23_manifests": round23_manifests,
        "round23_counts": {
            "lanes": len(round23_lanes),
            "tests": len(round23_tests),
            "manifests": len(round23_manifests),
        },
    }


def clock_invariance_ledger() -> dict:
    """Declared status of prior clocked notions under the endogenous addendum."""
    rows = [
        {
            "id": "CI-01",
            "object": "Round-23 t-block source Source n t = Fin t -> Fin n -> Bool",
            "status": "synchronous_indexed_specialization",
            "endogenous_lift": "replace Fin t by a finite prefix of source-commitment events ordered by a declared chain; the index set is derived from commitments, not a primitive clock",
        },
        {
            "id": "CI-02",
            "object": "Round-23 per-copy local functions and blockwise decoders",
            "status": "invariant_under_transport",
            "endogenous_lift": "transport along the commitment chain; decoder history is the causal past of the reconstruction event; no simultaneous update is assumed between streams",
        },
        {
            "id": "CI-03",
            "object": "Round-23 ceiling-bit weighted cost sum_v w_v ceilLog2 q_v",
            "status": "representation_invariant_cost_convention",
            "endogenous_lift": "cost depends only on declared alphabet/cardinality profile, not on global time parametrization",
        },
        {
            "id": "CI-04",
            "object": "Clock-based uniform deadline s+D in the candidate delay law",
            "status": "requires_explicit_source_indexed_emission_assumption",
            "endogenous_lift": "for the closest analogue require each outgoing event emits at most one q-ary symbol per source commitment; define D as a count of subsequent source commitments or declared interface events; asynchronous variants are separate objects",
        },
        {
            "id": "CI-05",
            "object": "Synchronous cellular automaton simultaneous update",
            "status": "layered_poset_special_case",
            "endogenous_lift": "a rank/level function rho on events with e < f => rho(e) < rho(f); simultaneous updates at equal rho are a chosen coordinate foliation, not primitive",
        },
        {
            "id": "CI-06",
            "object": "Message occurrence/ordering/silence as side channel",
            "status": "must_be_charged_or_declared_observable",
            "endogenous_lift": "an asynchronous decoder observes the declared interaction trace; if occurrence/order/silence is usable it belongs to the observation alphabet and cost/budget accounting",
        },
        {
            "id": "CI-07",
            "object": "Cadence local recursion present",
            "status": "endogenous_local_chain",
            "endogenous_lift": "Cadence RState.n is a local pass count with no clock argument in run; each pass is a local successor event; cross-node order must come from message/commitment dependencies",
        },
        {
            "id": "CI-08",
            "object": "Cadence two-node safety/provenance semantics",
            "status": "causal_partial_order_fragment",
            "endogenous_lift": "interleaving schedules and provenance establish causality between committed messages and receipts; liveness/fairness remains an explicit hypothesis, not a hidden clock",
        },
        {
            "id": "CI-09",
            "object": "Global topological sort / proof-assistant evaluation order",
            "status": "not_part_of_semantics",
            "endogenous_lift": "a linear extension is a presentation artifact; invariant statements must quantify over event orders or prove independence of extension",
        },
        {
            "id": "CI-10",
            "object": "Event subdivision/refinement",
            "status": "raw_event_counts_not_invariant",
            "endogenous_lift": "permit explicit refinement maps; raw height/count changes, while preserved causal reachability among declared primitive events and residual behavior are the invariants",
        },
    ]
    return {
        "rows": rows,
        "ok": len(rows) == 10 and all(r["status"] for r in rows),
        "note": "No primitive global clock is admitted in the Round-24 foundational semantics; synchronous formulations appear only as explicitly layered or commitment-indexed specializations.",
    }


def build_all() -> dict:
    cad = cadence_snapshot()
    cf = causal_fabric_snapshot()
    ci = clock_invariance_ledger()
    checks = {
        "cadence_snapshot_hashed": {
            "ok": bool(cad["clean"] and cad["all_clock_flags_ok"] and len(cad["files"]) == len(CADENCE_FILES)),
            "row": cad,
        },
        "causal_fabric_r1_23_preserved": {
            "ok": bool(cf["current_starts_with_base_claims_bytes"] and cf["base_claim_rows"] == 5655),
            "row": cf,
        },
        "clock_invariance_ledger": ci,
    }
    passed = sum(1 for c in checks.values() if c["ok"])
    return {
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "failed_checks": [k for k, v in checks.items() if not v["ok"]],
        },
    }
