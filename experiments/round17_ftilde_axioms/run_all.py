"""Deterministic runner for Round-17 Wave-7 lane `ftilde_axioms`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_ftilde_axioms"
OWNER = "round17-ftilde-axioms"
ROUND = 17
PREFIX = "R17FTILDE-"
COMMAND = "python3 -m experiments.round17_ftilde_axioms.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_ftilde_axioms.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def claim_count() -> int:
    p = LANE_DIR / "claims.tsv"
    if not p.exists():
        return 0
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines()
             if ln.strip()]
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
        "status_labels": {
            "proved": "symbolic proof in notes.md plus exact integer/rational "
                      "certificates",
            "independently reproduced": "external theorem cited with exact "
                                        "version/theorem number and exact "
                                        "finite certificate",
            "conjectural": "canonical label for the open-ledger claim (the "
                           "ledger's items are all open)",
            "open": "explicitly unresolved; recorded in the open ledger",
            "refuted": "candidate strategy refuted by an exact finite "
                       "certificate",
        },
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
    test_path = ROOT / "tests" / "test_round17_ftilde_axioms.py"
    if test_path.exists():
        source_sha["tests/test_round17_ftilde_axioms.py"] = sha256_file(test_path)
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
        "evidence_type": "exact integer/rational certificates + symbolic "
                         "proofs + abstract semiring certificate + cited "
                         "theorem statements",
        "notes_file": "notes.md",
        "parameters": results["parameters"],
        "notes": (
            "Multiplicativity/additivity status of the regularised lower "
            "quantum functional F~_theta = 2^{R_theta} for laminar "
            "non-singleton theta (k >= 4): sharp reduction (deficit "
            "formalism + test-class density (star) / T_theta-decomposability), "
            "abstract toy-semiring no-go showing the axiom package cannot "
            "decide the question, exact certificates on the theta-robust "
            "subsemiring, exact bracket 0 <= epsilon(Q_{12/13}) <= 50/13 - "
            "log_2 13 < 1/5, exact Pinsker-type certificate that determinant "
            "bounds only give 2n - o(n), support-functional relation "
            "(SDW Thm 1.1, ALP Prop 8.15), blindness on all six declared "
            "balanced matched-B pairs, honest open ledger.  Startup "
            "web_search response id my0h7lpuwqz06f recorded."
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
        "failures": results["summary"]["check_failures"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
