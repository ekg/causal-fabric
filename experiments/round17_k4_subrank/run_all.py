"""Deterministic runner for the Round-17 Wave-7 lane `round17_k4_subrank`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_k4_subrank"
OWNER = "round17-k4-subrank"
ROUND = 17
PREFIX = "R17K4-"
COMMAND = "python3 -m experiments.round17_k4_subrank.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_k4_subrank.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": "int, fractions.Fraction, Q(i) (pairs of Fractions); "
                        "no floats, no RNG, no clock, no sibling imports",
    "field": "Q exact certificates (character tables, tightness systems, "
             "stabiliser systems, box certificates); Q(i) for the Q8 irrep, "
             "the Q8 Wedderburn map and complex-flavoured slices",
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "catalog_tensors": 5,
        "group_tensors": 2,
        "box_restriction_certificates": 20,
        "k_general_instances": [2, 4, 5, 8, 12, 16],
        "power_instances": 2,
        "tightness_systems": 7,
        "stabiliser_systems": 5,
        "wedderburn_entries_checked": 4096,
        "note": "bounded exact maps certify finite identities/ranks only",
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
    test_path = ROOT / "tests" / "test_round17_k4_subrank.py"
    if test_path.exists():
        source_sha["tests/test_round17_k4_subrank.py"] = sha256_file(test_path)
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
            "exact Q(i)/Fraction tensor profiles and box restrictions, explicit "
            "slice delta certificates, exact tightness and stabiliser linear "
            "systems, explicit D4/Q8 Wedderburn maps over Q and Q(i), and cited "
            "primary theorems with exact versions/URLs/theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "K_4 = T_2(C_4); VC17 Theorem 1 (CVZ Thm 1.1.37) gives Q~(K_4) = 4 "
            "exactly and R~(K_4) = 16, hence Q~(D4) = Q~(Q8) = 8 and Delta(D4) = "
            "Delta(Q8) = [8,20] exactly; new single-copy theorem Q(K_4) = "
            "Q(T_trivial) = Q(T_pauli) = 2 (strict gap below Q~), Q(K^{(N)}) <= "
            "N^2 - N, explicit <5>_4 <= K_4^{otimes 2} and <6>_4 <= D4/Q8, "
            "tightness and polystability obstructions; no endpoint separator."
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
