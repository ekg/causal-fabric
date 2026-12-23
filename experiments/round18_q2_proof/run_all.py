"""Deterministic runner for Round-18 lane `round18_q2_proof`.

Usage:
    python3 -m experiments.round18_q2_proof.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE = Path(__file__).resolve().parent
RESULTS_PATH = LANE / "data" / "results.json"
MANIFEST_PATH = LANE / "manifest.json"

SOURCE_FILES = [
    "experiments/round18_q2_proof/__init__.py",
    "experiments/round18_q2_proof/claims.tsv",
    "experiments/round18_q2_proof/core.py",
    "experiments/round18_q2_proof/notes.md",
    "experiments/round18_q2_proof/run_all.py",
    "experiments/round18_q2_proof/sections.py",
    "tests/test_round18_q2_proof.py",
]


def build_results():
    return sections.build_results()


def source_hashes():
    out = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(rel)
        out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def build_manifest(results_bytes, results, sources):
    return {
        "lane": results["lane"],
        "owner": results["owner"],
        "round": results["round"],
        "prefix": results["prefix"],
        "command": results["command"],
        "test_command": results["test_command"],
        "notes_file": "notes.md",
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(results_bytes).hexdigest(),
        "results_bytes": len(results_bytes),
        "source_sha256": sources,
        "check_count": results["summary"]["check_count"],
        "claim_count": results["summary"]["claim_count"],
        "evidence_type": (
            "exact integer/Fraction linear algebra, explicit invertible "
            "integer slice-space normal form matrices, Wedderburn Q-algebra "
            "product table, rank/dimension certificates, certified coordinate "
            "box, cited CVZ v3 definitions with response ids/URLs/hashes"
        ),
        "parameters": results["parameters"],
        "notes": (
            "Slice-space compression proof of Q(T_pauli)=2. The 4-dimensional "
            "Pauli slice space is left-right equivalent to M_2 tensor I_2 "
            "(explicit Q0,Q1s). Assuming <3>_4 <= T_pauli, the tensor equation "
            "forces the four remaining-leg product vectors to span dimension "
            "3 or 4. Dimension 3 is eliminated by a singleton diagonal label "
            "and the rank>=2 bound for compression of an invertible slice. "
            "Dimension 4 forces all compressed slices into the diagonal space "
            "and yields rank-3 U,V with U(X tensor I_2)V diagonal for all X, "
            "which is impossible by a 2x2 rank/orthogonality lemma. Together "
            "with the certified box <2>_4 <= T_pauli this proves Q(T_pauli)=2, "
            "improving the committed interval [2,3]. The proposed Case-B "
            "normalization/rank-one spanning sketch is audited and repaired; "
            "exact Q~ remains open."
        ),
    }


def write_outputs():
    results = build_results()
    results_text = json.dumps(results, sort_keys=True, indent=2) + "\n"
    results_bytes = results_text.encode("utf-8")
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_bytes(results_bytes)
    manifest = build_manifest(results_bytes, results, source_hashes())
    manifest_text = json.dumps(manifest, sort_keys=True, indent=2) + "\n"
    MANIFEST_PATH.write_text(manifest_text, encoding="utf-8")
    return results, manifest


def main():
    results, manifest = write_outputs()
    failed = results["summary"]["failed_checks"]
    print("lane:", results["lane"])
    print("checks:", results["summary"]["check_count"], "passed:", results["summary"]["all_checks_passed"])
    if failed:
        print("failed:", failed)
    print("results_bytes:", manifest["results_bytes"])
    print("results_sha256:", manifest["results_sha256"])
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
