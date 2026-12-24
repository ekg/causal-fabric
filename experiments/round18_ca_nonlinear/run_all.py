"""Deterministic runner for the Round-18 lane `round18_ca_nonlinear`.

Usage (from repo root):
    python3 -m experiments.round18_ca_nonlinear.run_all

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
LANE = "round18_ca_nonlinear"
OWNER = "round18-ca-nonlinear"
ROUND = 18
PREFIX = "R18CAN-"
COMMAND = "python3 -m experiments.round18_ca_nonlinear.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_ca_nonlinear.py"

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
    test_path = ROOT / "tests" / "test_round18_ca_nonlinear.py"
    if test_path.exists():
        source_sha["tests/test_round18_ca_nonlinear.py"] = sha256_file(test_path)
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
            "exact GF(2) cyclic bit-mask algebra, exact integer Gram matrices "
            "and characteristic polynomials (Faddeev-LeVerrier), exhaustive "
            "finite-map meet-in-the-middle, exact functional-graph group BFS, "
            "exact Myhill-Nerode window classes, analytic all-n proofs and "
            "primary-source provenance"
        ),
        "notes_file": "notes.md",
        "parameters": {
            "exact_arithmetic": (
                "Python int, GF(2) bit masks, exact integer characteristic "
                "polynomials, finite maps and exact finite-group BFS; no floats, "
                "no RNG, no clock, no sibling-lane imports"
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
                "all-n theorems R18CAN-02/03/04/06/07 are proved analytically; "
                "no geometric-price separation, quantum, SR or physics claim is "
                "made"
            ),
        },
        "notes": (
            "Extends CA spacetime beyond additive/reversible cases: all-n "
            "nonlinear dependency-cone bridge and exact intrinsic costs; "
            "local-unitary gauge invariance no-go; exact linear streaming-"
            "transducer state complexity q_min=2^{max(0,b)-a} giving an "
            "exponential memory separation 4 vs 2^{2*floor((n-1)/2)} on the "
            "matched Rule-150 pair; nonlinear 3-state counterexample; "
            "partitioned CA two-block affine collapse and causal bridge; "
            "bounded nonlinear radius-one depth pins (n=7:6, n=10:5); "
            "complete boundary spectra of radius-one ECA at n=3,4 with genuine "
            "nonlinear n=4 matched pairs, including a power pair with delay-2 "
            "state counts 10 vs 8."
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
