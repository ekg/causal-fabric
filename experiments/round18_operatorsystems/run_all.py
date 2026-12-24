"""Deterministic runner for Round-18 lane ``round18_operatorsystems``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_operatorsystems"
OWNER = "round18-operator-systems"
ROUND = 18
PREFIX = "R18OS-"
COMMAND = "python3 -m experiments.round18_operatorsystems.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_operatorsystems.py"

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
    test_path = ROOT / "tests" / "test_round18_operatorsystems.py"
    if test_path.exists():
        source_sha["tests/test_round18_operatorsystems.py"] = sha256_file(test_path)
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
        "evidence_type": ("symbolic proofs + exact integer/rational certificates + "
                          "exact matrix-space stabiliser dimensions + exact determinant/"
                          "Amitsur-Levitzki computations + labelled GF(3) finite rank counts + "
                          "cited theorem statements"),
        "notes_file": "notes.md",
        "parameters": results["parameters"],
        "notes": (
            "Round-18 lane round18_operatorsystems (R18OS-): operator-system and "
            "matrix-space invariants on matched-profile tensors: left-right stabiliser "
            "Lie algebra dim stab_dim (new GL-invariant separations T_sk/S_prime 10 vs 4, "
            "m0/m1 6 vs 5, T_trivial/T_pauli 8 vs 11), dual slice-space axiom failures, "
            "ncrank/maxrank/shrinkable/blow-up certificates, slice determinant factor "
            "patterns for T_trivial/T_pauli/Delta4, Amitsur-Levitzki s_4 certificates, "
            "coordinate-matroid and rank-locus no-gos. Startup web_search response ids "
            "my11uksy4t5sr0, my11udmjskxe1i, my11uf718uqx48, my11ufr58096ju, "
            "my11v84hp5zsbh, my11v81sxpk9tg; fetch ids my11uy458pjzi5, "
            "my11uvqvlo2n0z, my11vb2dj2g0tr."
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
        "failed_checks": results["summary"]["failed_checks"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
