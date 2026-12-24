"""Deterministic runner for `round18_wave2_audit`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_wave2_audit"
OWNER = "round18-wave2-audit"
ROUND = 18
PREFIX = "R18W2AUD-"
COMMAND = "python3 -m experiments.round18_wave2_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_wave2_audit.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py", "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": "int, fractions.Fraction over Q, GF(2) bit masks, exact integer Gram charpolys, exact rational cube-root interval brackets; no floats, RNG, clock, third-party library or sibling/target imports",
    "field": "Q for finite tensor/algebra certificates; C for cited spectral/asymptotic statements; GF(2) for CA/rule computations",
    "no_floating_point": True,
    "no_randomness": True,
    "no_clock": True,
    "no_sibling_imports": True,
    "read_targets_as_text_only": True,
    "caps": {
        "target_n_table": 8,
        "mm_matching_r": [2, 3, 4, 8, 16, 32],
        "n1_box_enumeration": 65536,
        "coherent_basis_boxes": 4,
        "geometry_word_span_m": 3,
        "geometry_commutant_algebras_max_dim": 16,
        "spectral_holder_pairs": "all 21 k=4 + 3 k=3 cut pairs x 2 splits = 48",
        "ca_complete_spectra_n3_rules": 256,
        "ca_n4_candidate_rules": 16,
        "ca_power_pair_k": 2,
        "ca_partitioned_group_bfs_n": [4, 6, 8, 10],
        "ca_dfa_window_states_max": 64,
        "ca_bitflip_masks_n3": 64,
        "note": "bounded exact computations certify finite facts only; all-n analytic proofs audited by reading plus finite certificates",
    },
}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def claim_count() -> int:
    p = LANE_DIR / "claims.tsv"
    if not p.exists():
        return 0
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def _json_safe(obj):
    """Recursively convert exact Fraction objects to canonical strings."""
    from fractions import Fraction
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, dict):
        return {k: _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    return obj


def build_results() -> dict:
    body = sections.build_all()
    return _json_safe({
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": PARAMETERS,
        **body,
    })


def write_results_and_manifest(results: dict):
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    (data_dir / "results.json").write_bytes(blob)
    results_sha = sha256_bytes(blob)
    source_sha = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round18_wave2_audit.py"
    if test_path.exists():
        source_sha["tests/test_round18_wave2_audit.py"] = sha256_file(test_path)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": len(blob),
        "source_sha256": source_sha,
        "check_count": results["summary"]["check_count"],
        "claim_count": claim_count(),
        "verdict_counts": results["verdict_counts"],
        "audited_base_commit": results["audited_base_commit"],
        "target_lanes": sections.TARGET_LANES + sections.REMEDIATION_LANES,
        "evidence_type": "independent exact recomputation over Q/GF(2) of target certificates, proof-step audit, finite DFA/BFS/charpoly/algebra recomputations, primary-source verification with URLs/response ids/theorem labels, verdict ledger and discrepancy register",
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": "Independent Wave-2 adversarial audit. Confirmed core Wave-2 claims; refuted geometry_monotones OA GF(4) labelling bug in historical snapshot (already corrected post-audit per parent), ca_nonlinear R18CAN-02/07 tau=0 identity edge cases, and recorded post-audit remediation stale results fields; discrepancy register W2A-D01..D12.",
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main():
    results = build_results()
    manifest = write_results_and_manifest(results)
    print(json.dumps({
        "lane": manifest["lane"],
        "results_bytes": manifest["results_bytes"],
        "results_sha256": manifest["results_sha256"],
        "source_files": len(manifest["source_sha256"]),
        "checks": results["summary"]["check_count"],
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
        "verdict_counts": manifest["verdict_counts"],
        "discrepancies": len(results["discrepancy_register"]),
    }, sort_keys=True))


if __name__ == "__main__":
    main()
