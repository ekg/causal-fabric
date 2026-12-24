"""Deterministic runner for the Round-18 lane `round18_ca_spacetime`.

Usage (from repo root):
    python3 -m experiments.round18_ca_spacetime.run_all

Writes ``data/results.json`` (canonical sorted JSON, 2-space indent, trailing
newline) and ``manifest.json`` with SHA-256 hashes of all owned sources, the
runner, notes, claim ledger and test file.  No floating point, randomness,
wall clock or sibling-lane import.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_ca_spacetime"
OWNER = "round18-ca-spacetime"
ROUND = 18
PREFIX = "R18CA-"
COMMAND = "python3 -m experiments.round18_ca_spacetime.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_ca_spacetime.py"

SOURCE_NAMES = [
    "__init__.py", "core.py", "sections.py", "run_all.py",
    "notes.md", "claims.tsv",
]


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
        "claim_prefix": PREFIX,
        **body,
    }


def write_results_and_manifest(results: dict) -> dict:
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
    test_path = ROOT / "tests" / "test_round18_ca_spacetime.py"
    if test_path.exists():
        source_sha["tests/test_round18_ca_spacetime.py"] = sha256_file(test_path)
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
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
        "claim_count": claim_count(),
        "evidence_type": (
            "exact GF(2) cyclic bit-mask algebra, exact integer Gram matrices, "
            "exact rational ranks, exact integer characteristic polynomials "
            "(Faddeev-LeVerrier), exact BFS in finite unit groups, analytic "
            "all-n proofs and primary-source provenance"
        ),
        "notes_file": "notes.md",
        "parameters": {
            "exact_arithmetic": (
                "Python int, fractions.Fraction, GF(2) bit masks, exact integer "
                "characteristic polynomials; no floats, no RNG, no clock, no "
                "sibling-lane imports"
            ),
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_lane_import": True,
            "caps": results["conventions"]["caps"],
            "theorems": {
                k: v["title"] for k, v in results["theorems"].items()
            },
            "web_search_startup_response_ids": results["conventions"][
                "web_search_startup_response_ids"
            ],
            "web_search_followup_response_ids": results["conventions"][
                "web_search_followup_response_ids"
            ],
            "source_fetch_response_ids": results["conventions"][
                "source_fetch_response_ids"
            ],
            "observation_limit": (
                "bounded exact certificates cover declared finite caps only; "
                "all-n separation/no-go theorems R18CA-02/03/04/05/06/10 are "
                "proved analytically; no geometric-price separation, quantum, "
                "SR or physics claim is made"
            ),
        },
        "notes": (
            "All-n matched complete-spectrum Rule-150 inverse pairs (P_n, P_n^{-1}) "
            "on periodic rings n>=4, 3 not dividing n, with distinct tensors and "
            "extensive causal costs for n>=5 (n=4 has P_4=Q_4 self-inverse); "
            "rho(P_n)=1 vs rho(P_n^{-1})=floor((n-1)/2) exactly; for non-identity P "
            "A_min=rho, one-layer radius=rho, Omega_min=n(2rho+1) (identity P=1 has "
            "Omega_min=0 via empty tau=0 presentation); range-capped depth lower "
            "bound ceil(rho/R0); scoped spectral-blindness no-go; honest ties for "
            "spacetime volume/memory without a range cap; exact bounded certificates."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    results = build_results()
    manifest = write_results_and_manifest(results)
    print(json.dumps({
        "lane": manifest["lane"],
        "results_bytes": manifest["results_bytes"],
        "results_sha256": manifest["results_sha256"],
        "source_files": len(manifest["source_sha256"]),
        "claims": manifest["claim_count"],
        "checks": results["summary"]["check_count"],
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
