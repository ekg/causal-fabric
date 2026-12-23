"""Deterministic runner for Round-17 Wave-3 audit lane `round17_wave3_audit`.

Usage (from repo root):
    python3 -m experiments.round17_wave3_audit.run_all

Writes `results.json` (canonical JSON: sorted keys, 2-space indent, trailing
newline) and `manifest.json` with SHA-256 hashes of the results, the lane
sources, this test file and the four audited lane artifacts.  Sibling lanes are
read as committed data only; nothing outside this lane's owned paths is
written.  No floating point, randomness or wall clock is used.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import cores

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]
RESULTS_FILE = LANE_DIR / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"

OWNED_SOURCES = [
    "experiments/round17_wave3_audit/__init__.py",
    "experiments/round17_wave3_audit/cores.py",
    "experiments/round17_wave3_audit/run_all.py",
    "experiments/round17_wave3_audit/claims.tsv",
    "experiments/round17_wave3_audit/notes.md",
    "tests/test_round17_wave3_audit.py",
]


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def sha256_path(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def build_results() -> dict:
    return cores.build_all()


def write_results_and_manifest(results: dict) -> dict:
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    RESULTS_FILE.write_bytes(blob)
    results_sha = sha256_bytes(blob)
    source_sha = {}
    for rel in OWNED_SOURCES:
        p = ROOT / rel
        if p.exists():
            source_sha[rel] = sha256_path(p)
    audited = {}
    for lane in cores.TARGET_LANES:
        base = ROOT / "experiments" / lane
        manifest = json.loads((base / "manifest.json").read_text())
        rp = base / manifest.get("results_file", "data/results.json")
        audited[lane] = {
            "results_sha256": sha256_path(rp),
            "manifest_results_sha256": manifest.get("results_sha256"),
            "claims_sha256": sha256_path(base / "claims.tsv"),
        }
    manifest = {
        "lane": cores.LANE,
        "owner": cores.OWNER,
        "round": cores.ROUND,
        "prefix": cores.PREFIX,
        "command": cores.COMMAND,
        "test_command": cores.TEST_COMMAND,
        "results_file": "results.json",
        "results_sha256": results_sha,
        "results_bytes": len(blob),
        "check_count": results["summary"]["check_count"],
        "check_failures": results["summary"]["check_failures"],
        "audited_lanes": list(cores.TARGET_LANES),
        "audited_head": results["audited_targets"]["head"],
        "audited_artifact_sha256": audited,
        "claim_counts_audited": {k: v["row_count"] for k, v in results["claim_schema"].items()},
        "sources_verified": len(cores.SOURCES),
        "owned_source_sha256": source_sha,
        "source_sha256": source_sha,
        "claims_file": "claims.tsv",
        "claims_sha256": sha256_path(LANE_DIR / "claims.tsv"),
        "notes_file": "notes.md",
        "notes_sha256": sha256_path(LANE_DIR / "notes.md"),
        "test_file": "tests/test_round17_wave3_audit.py",
        "test_sha256": sha256_path(ROOT / "tests" / "test_round17_wave3_audit.py"),
        "test_command_sha256_note": "hash of the lane pytest file",
        "parameters": {
            "exact_arithmetic": "int, fractions.Fraction, GF(2) bit-masks, exact integer/rational characteristic polynomials, Q(sqrt2,i), Q(sqrt2,sqrt3)",
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_imports": True,
            "sibling_data_read_only": True,
            "caps": {
                "catalog_tensors": 11,
                "projector_n": 4,
                "projector_D": 4,
                "diagonal_family_entry_range": [-2, 2],
                "family_m_max": 3,
                "ca_circulant_N_max": 7,
                "ca_rule150_N": [5, 7, 8, 10, 11, 13],
                "ca_nonlinear_N": [3, 4],
                "theta_denominators": [3, 4, 5, 7, 15],
            },
        },
        "notes": (
            "Fresh independent proof/source/novelty audit of Round-17 Wave-3 lanes "
            "round17_balanced_adv, round17_spectral_adv2, round17_minfty_adv and "
            "round17_ca_level5 at HEAD d2e2299. Sibling lanes are read as committed "
            "JSON/TSV data only (no imports). One refutation (R17BALADV-01 upper "
            "crossing-theta equality, refuted by the independently recomputed U_2^4 "
            "certificate of R17SPEC2-03), 16 claimed-with-qualification verdicts and "
            "28 replicated verdicts over 45 claims; discrepancy, qualification and "
            "open-risk registers included."
        ),
    }
    MANIFEST_FILE.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    results = build_results()
    manifest = write_results_and_manifest(results)
    print(json.dumps({
        "lane": manifest["lane"],
        "results_bytes": manifest["results_bytes"],
        "results_sha256": manifest["results_sha256"],
        "check_count": manifest["check_count"],
        "check_failures": manifest["check_failures"],
        "claim_counts_audited": manifest["claim_counts_audited"],
        "verdicts": cores._count_by(results["verdict_ledger"], "verdict"),
    }, sort_keys=True))


if __name__ == "__main__":
    main()
