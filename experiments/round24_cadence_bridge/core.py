"""Audit the Cadence↔causal-fabric Lean interface and source correspondence.

Reads pinned source files as data only (no sibling imports); records hashes and
verifies that the Lean theorem-map/claim/checker metadata contains the bridge
declarations and that forbidden proof tokens are absent.
"""
from __future__ import annotations
import hashlib, json, os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEAN = ROOT / "proofs/lean_mathlib/NecessaryOrganizationMathlib/CausalOrganization"
META = ROOT / "proofs/lean_mathlib/causal_organization_metadata"
CADENCE = Path(os.environ.get("CADENCE_LEAN_ROOT", str(Path.home() / "cadence-lean")))
SOURCE_FILES = [
    "CausalEvent.lean","CausalSpatial.lean","CausalCommitment.lean",
    "CausalCadenceBridge.lean","CausalMemory.lean","CausalRegularization.lean",
    "CausalDelay.lean","CausalGraph.lean","CausalBinaryCode.lean",
    "CausalPriority.lean","CausalProjective.lean","CausalGraphDefs.lean",
    "CausalHigherOrder.lean",
]
CADENCE_FILES = ["Cadence/Now.lean","Cadence/Recursion.lean","Cadence/Arrow.lean",
                 "Cadence/Network/TwoNode.lean","Cadence/Network/Authority.lean"]
CAPS = {"lean_modules": len(SOURCE_FILES), "cadence_files": len(CADENCE_FILES)}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check_lean_bridge() -> dict:
    files = {}
    for f in SOURCE_FILES:
        p = LEAN / f
        if not p.exists():
            return {"ok": False, "missing": f}
        txt = p.read_text(encoding="utf-8")
        bad = [tok for tok in ["sorry", "admit", "native_decide", "unsafe", "axiom"] if tok in txt]
        files[f] = {"sha256": sha(p), "bytes": len(txt.encode()), "forbidden_hits": bad,
                    "has_clock_word": "clock" in txt}
    bridge = (LEAN / "CausalCadenceBridge.lean").read_text(encoding="utf-8")
    commit = (LEAN / "CausalCommitment.lean").read_text(encoding="utf-8")
    target_tokens = {
        "CadenceNodeModel": "CadenceNodeModel" in bridge,
        "MessageFlow": "structure MessageFlow" in bridge,
        "AsyncCompatibility": "structure AsyncCompatibility" in bridge,
        "pathLayering": "def pathLayering" in bridge,
        "CommitmentContract": "structure CommitmentContract" in commit,
        "runN_passCount": "theorem runN_passCount" in commit,
        "commitment_pass_strict": "theorem commitment_pass_strict" in commit,
        "cadence_iterated_pass": "theorem cadence_iterated_pass" in bridge,
        "message_flow_not_reversed": "theorem message_flow_not_reversed" in bridge,
        "path_layering_strict_order": "theorem path_layering_strict_order" in bridge,
        "PriorityUniverse": "structure PriorityUniverse" in (LEAN/"CausalPriority.lean").read_text(),
        "tau_le_of_witness": "theorem tau_le_of_witness" in (LEAN/"CausalPriority.lean").read_text(),
        "projectiveD0_pair_recoverable": "theorem projectiveD0_pair_recoverable" in (LEAN/"CausalProjective.lean").read_text(),
        "orth2_pairwise_orthogonal": "theorem orth2_pairwise_orthogonal" in (LEAN/"CausalGraphDefs.lean").read_text(),
        "binary_k3_m4_recover": "theorem binary_k3_m4_recover" in (LEAN/"CausalHigherOrder.lean").read_text(),
    }
    # metadata correspondence
    tm = (META / "theorem_map.tsv").read_text()
    claims = (META / "claims.tsv").read_text()
    meta_tokens = all(t in tm for t in [
        "NecessaryOrganizationMathlib.CausalCommitment.runN_passCount",
        "NecessaryOrganizationMathlib.CausalCommitment.commitment_pass_strict",
        "NecessaryOrganizationMathlib.CausalCadenceBridge.cadence_iterated_pass",
        "NecessaryOrganizationMathlib.CausalCadenceBridge.message_flow_not_reversed",
        "NecessaryOrganizationMathlib.CausalCadenceBridge.path_layering_strict_order",
        "NecessaryOrganizationMathlib.CausalPriority.tau_le_of_witness",
        "NecessaryOrganizationMathlib.CausalProjective.projectiveD0_pair_recoverable",
        "NecessaryOrganizationMathlib.CausalGraphDefs.orth2_pairwise_orthogonal",
        "NecessaryOrganizationMathlib.CausalHigherOrder.binary_k3_m4_recover",
    ]) and all(cid in claims and cid in tm for cid in ["MM-15","MM-17","MM-18","MM-19","MM-20"])
    all_bad = [x for v in files.values() for x in v["forbidden_hits"]]
    return {"ok": (not all_bad and all(target_tokens.values()) and meta_tokens),
            "files": files, "target_tokens": target_tokens,
            "metadata_tokens_ok": meta_tokens, "forbidden_hits": all_bad,
            "toolchain_note": "cadence-lean uses leanprover/lean4:v4.35.0-rc21; causal-fabric lean_mathlib pins v4.37.1, so direct cross-toolchain import is not attempted; this is an audited Lean contract interface plus independently hashed Cadence source snapshot."}


def check_cadence_snapshot() -> dict:
    files = {}
    for rel in CADENCE_FILES:
        p = CADENCE / rel
        if not p.exists():
            return {"ok": False, "missing": rel}
        txt = p.read_text(encoding="utf-8")
        files[rel] = {"sha256": sha(p), "bytes": len(txt.encode())}
    flags = {
        "Now_no_clock": "A node holds no clock" in (CADENCE/"Cadence/Now.lean").read_text(),
        "Now_present_pass": "def now (st : RState) : Nat := st.n" in (CADENCE/"Cadence/Now.lean").read_text(),
        "Recursion_run_no_time": "def run (env : Env)" in (CADENCE/"Cadence/Recursion.lean").read_text(),
        "Arrow_advances": "present_strictly_advances" in (CADENCE/"Cadence/Arrow.lean").read_text(),
        "TwoNode_no_clock_field": "There is no clock field" in (CADENCE/"Cadence/Network/TwoNode.lean").read_text(),
    }
    return {"ok": all(flags.values()), "files": files, "flags": flags}


def build_all():
    lb = check_lean_bridge()
    cs = check_cadence_snapshot()
    checks = {"lean_bridge_metadata_and_hygiene": lb, "cadence_snapshot_contract": cs}
    passed = sum(1 for v in checks.values() if v["ok"])
    return {"checks": checks, "summary": {"check_count": 2, "checks_passed": passed,
            "failed_checks": [k for k,v in checks.items() if not v["ok"]]}}
