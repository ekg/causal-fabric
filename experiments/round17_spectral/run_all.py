"""Deterministic runner for Round-17 lane `spectral`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_spectral"
OWNER = "round17-spectral"
ROUND = 17
PREFIX = "R17SPECTRAL-"
COMMAND = "python3 -m experiments.round17_spectral.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_spectral.py"

SOURCE_NAMES = ["__init__.py", "core.py", "run_all.py", "notes.md", "claims.tsv"]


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
    body = core.build_all()
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "status_labels": {
            "proved": "symbolic proof in notes.md plus exact rational finite certificates",
            "independently reproduced": "external theorem statements parsed as cited data; no sibling-lane code imported",
            "numerically supported": "not used",
            "conjectural": "omega>2, R_tilde(U_3)>3, quantum-simplex conjecture, and balanced separators outside known families remain open; labelled conditional",
            "refuted": "no prior claim refuted here; Round-17 realize Y_3/U_3 wording refined (separator iff R_tilde(U_3)>3)",
        },
        "conventions": {
            "field": "Q for exact certificates; C for CVZ/SDW/ALP/Zuiddam theorem applications",
            "exact_arithmetic": "fractions.Fraction and Python integers; no floating point/RNG/wall clock/sibling imports",
            "balanced_definition": "rho_i(T) = I_{d_i}/d_i for all single parties i",
            "gamma_definition": "gamma(F) = (gamma1,gamma2,gamma3) with F(<n,m,p>) = n^{gamma1} m^{gamma2} p^{gamma3}",
            "scope": "tripartite balanced locus primarily; graph-tensor and non-crossing checks are supporting finite certificates",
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
    test_path = ROOT / "tests" / "test_round17_spectral.py"
    if test_path.exists():
        source_sha["tests/test_round17_spectral.py"] = sha256_file(test_path)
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
        "evidence_type": "exact rational certificates + symbolic proofs + cited theorem statements",
        "notes_file": "notes.md",
        "parameters": results["parameters"],
        "notes": "Balanced constancy of quantum/support/edge functionals; edge-rigidity obstruction (gamma_i=1 => edge => blind); sharp diagonal-pair separation criteria (Delta_4/M_2 iff omega>2; Delta_3/U_3 iff R_tilde(U_3)>3); interpolation stability; boundary-balance single LU orbit; graph-tensor reconstruction and laminar T_lq / non-crossing negatives.",
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main():
    results = build_results()
    manifest = write_results_and_manifest(results)
    print(
        json.dumps(
            {
                "lane": manifest["lane"],
                "results_bytes": manifest["results_bytes"],
                "results_sha256": manifest["results_sha256"],
                "source_files": len(manifest["source_sha256"]),
                "checks": results["summary"]["check_count"],
                "failures": results["summary"]["check_failures"],
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
