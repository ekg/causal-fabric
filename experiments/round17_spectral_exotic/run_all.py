"""Deterministic runner for Round-17 Wave-4 lane `spectral_exotic`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_spectral_exotic"
OWNER = "round17-spectral-exotic"
ROUND = 17
PREFIX = "R17SPEC3-"
COMMAND = "python3 -m experiments.round17_spectral_exotic.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_spectral_exotic.py"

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
        "status_labels": {
            "proved": "symbolic proof in notes.md plus exact integer/rational certificates",
            "independently reproduced": "external theorem cited with exact version/theorem number and exact finite certificate",
            "numerically supported": "not used",
            "conjectural": "open problems and conditional links only",
            "refuted": "candidate functional refuted by an exact finite counterexample",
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
    test_path = ROOT / "tests" / "test_round17_spectral_exotic.py"
    if test_path.exists():
        source_sha["tests/test_round17_spectral_exotic.py"] = sha256_file(test_path)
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
        "evidence_type": "exact integer/rational certificates + exact Q(sqrt(2),i) unitary + symbolic proofs + cited theorem statements",
        "notes_file": "notes.md",
        "parameters": results["parameters"],
        "notes": (
            "Exotic spectral-point constructions and refutations: rank-only classification "
            "(only cut-rank/gauge points, k=3,4 exact certificates); pointwise-operation "
            "refutations; algebra functionals t and Alder-Strassen; real/complex and "
            "tensor-power collapse criteria; exact W interval; smaller ALP (36,25) T_{p,q} "
            "witness; evaluation on Delta_4/M_2, OA/AME(4,4), D4/Q8, T1_m/T2_m and the "
            "twisted Z2xZ2 pair; honest no-separation ledger."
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
