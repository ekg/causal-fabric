"""Deterministic runner for the Round-17 Wave-9 lane `round17_balcon`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_balcon"
OWNER = "round17-balcon"
ROUND = 17
PREFIX = "R17BALCON-"
COMMAND = "python3 -m experiments.round17_balcon.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_balcon.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": "int, fractions.Fraction, Q(i) pairs of Fraction, GF(4) F_2^2 arithmetic; no floats, no RNG, no clock, no sibling imports",
    "field": "Q/Q(i)/GF(4) exact support, linear-algebra, box and structural certificates; spectral statements over C via cited theorems",
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "master_table_tensors": 22,
        "pair_ledger_rows": 8,
        "group_box_search_node_cap": 1000000,
        "n1_monomial_box_catalogue": 10,
        "d4_q8_support_entries": 512,
        "t1_t2_profiles_m": [1, 2],
        "binomial_upper_check_n_max": 30,
        "note": "bounded exact searches/certificates certify finite identities and bounds only",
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


def build_results() -> dict:
    body = sections.build_all()
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": PARAMETERS,
        **body,
    }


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
    test_path = ROOT / "tests" / "test_round17_balcon.py"
    if test_path.exists():
        source_sha["tests/test_round17_balcon.py"] = sha256_file(test_path)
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
        "evidence_type": (
            "exact int/Fraction/Q(i)/GF(4) master-table profiles, monomial box "
            "certificates and bounded exhaustive group-box searches, the exact "
            "tri-colored sum-free equivalence, tropical/radical integer brackets, "
            "structural Hadamard/Fourier/rectangular-factorisation/Strassen-7 "
            "certificates, and cited primary theorems with exact versions/URLs/"
            "theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Exact compressed master table of declared balanced matched-B pairs/tensors; "
            "exact combinatorial equivalence Q_M(T^{x n})=tcsf(F_2^{2n}) for T_trivial, "
            "T_pauli, T_alternating; conditional-on-Kleinberg (arXiv:1605.08416v1) "
            "Q~_M(T)=2^{2H_2(1/3)}=(729/16)^(1/3)=9/2^(4/3) and Q~ in [(729/16)^(1/3),4] "
            "for both (previous [sqrt(6),4]); exact power identity Q~(S^{x2})=Q~(S)^2 and "
            "Q~(T(G_1))=Q~(P4) in [3/2^(2/3),2]; exact refutations of Q~ and Q_M/Q~_M as "
            "universal spectral points (rectangular factorisation, <4>_3 vs A_trivial, K_4 "
            "square); no new disjoint endpoint interval, no GP1-GP7 criterion advance, no "
            "new separator; premiss audit delegated to sibling lane round17_tcsf."
        ),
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
    }, sort_keys=True))


if __name__ == "__main__":
    main()
