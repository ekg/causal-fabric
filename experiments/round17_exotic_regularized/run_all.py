"""Deterministic runner for Round-17 Wave-5 lane `exotic_regularized`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_exotic_regularized"
OWNER = "round17-exotic-regularized"
ROUND = 17
PREFIX = "R17EXOT-"
COMMAND = "python3 -m experiments.round17_exotic_regularized.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_exotic_regularized.py"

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
    test_path = ROOT / "tests" / "test_round17_exotic_regularized.py"
    if test_path.exists():
        source_sha["tests/test_round17_exotic_regularized.py"] = sha256_file(test_path)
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
        "evidence_type": "exact integer/rational certificates + exact entropy comparisons + symbolic proofs + cited theorem statements",
        "notes_file": "notes.md",
        "parameters": results["parameters"],
        "notes": (
            "Regularisation/limit/optimisation candidates for universal spectral points: "
            "regularised lower and upper quantum functionals (exact flat evaluation "
            "E_theta=R_theta=M^theta on all-cuts-flat tensors, sandwich F_theta<=F~_theta<=F^theta, "
            "VZ26 weight-regularisation class rigidity), strict gap E_theta(S)<E^theta(S) at the "
            "BCFLN S_p tensor with p=1/5, exact no-go for slice/partition/asymptotic-slice/asymptotic "
            "rank/subrank and max-rank regularisations, pointwise-combination rigidity and convex/geometric "
            "interpolation no-go, support-size monotonicity failure, entropy-filtration flat saturation, "
            "and exact evaluations on the six declared balanced matched-B pairs (all blind)."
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
