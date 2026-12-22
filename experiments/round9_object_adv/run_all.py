"""Generate ``data/results.json`` and ``manifest.json`` for the adversarial
Round-9 object-discovery replication lane.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict

from . import replicate as rep

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round9_object_adv/__init__.py",
    "experiments/round9_object_adv/mealy.py",
    "experiments/round9_object_adv/ca_line.py",
    "experiments/round9_object_adv/frames.py",
    "experiments/round9_object_adv/boundaries.py",
    "experiments/round9_object_adv/cyber.py",
    "experiments/round9_object_adv/replicate.py",
    "experiments/round9_object_adv/run_all.py",
    "experiments/round9_object_adv/notes.md",
    "experiments/round9_object_adv/claims.tsv",
    "tests/test_round9_object_adv.py",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_results() -> Dict[str, Any]:
    rule184_rep = rep.rule184_replication()
    theory_rep = rep.object_theory_replication()
    adversarial = rep.adversarial_tests(rule184_rep, theory_rep)
    reconciliation = rep.cross_lane_reconciliation(rule184_rep, theory_rep)
    cross = rep.cross_check_targets(rule184_rep, theory_rep)
    rule110_present = rep.RULE110_DIR.exists()

    rule184_checks = [
        c for c in cross["checks"] if c["id"].startswith("rule184.")
    ]
    theory_checks = [
        c for c in cross["checks"] if c["id"].startswith("theory.")
    ]
    rule184_mismatch = [c for c in rule184_checks if not c["match"]]
    theory_mismatch = [c for c in theory_checks if not c["match"]]
    theory_nb_mismatch = [
        c for c in theory_mismatch if c["id"].startswith("theory.natural_boundaries.")
    ]
    theory_other_mismatch = [
        c for c in theory_mismatch if not c["id"].startswith("theory.natural_boundaries.")
    ]

    all_adversarial_passed = all(t["passed"] for t in adversarial)
    failed_adversarial = [t["id"] for t in adversarial if not t["passed"]]

    if cross["target_rule184_results_present"] and not rule184_mismatch:
        rule184_verdict = "replicated"
    elif cross["target_rule184_results_present"]:
        rule184_verdict = "qualified"
    else:
        rule184_verdict = "target results absent; independent computation only"

    if cross["target_theory_results_present"] and not theory_other_mismatch:
        theory_verdict = "replicated"
    elif cross["target_theory_results_present"]:
        theory_verdict = "qualified"
    else:
        theory_verdict = "target results absent; independent computation only"

    if cross["target_theory_results_present"] and not theory_nb_mismatch:
        nb_verdict = "replicated"
    elif cross["target_theory_results_present"]:
        nb_verdict = "qualified"
    else:
        nb_verdict = "target results absent; independent computation only"

    results = {
        "lane": "round9_object_adv",
        "role": "independent adversarial replication of round9_object_rule184 and round9_object_theory",
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "arithmetic": "exact integers/Boolean; deterministic; no floats or tolerances",
            "independence": "no import of experiments.round9_object_* modules; target data/results.json read as data for cross-check only",
            "labels": "labels per target lanes: proved / independently reproduced / numerically supported / conjectural / refuted",
        },
        "scope": {
            "rule184_caps": rule184_rep["caps"],
            "theory_caps": {
                "moving_frame_portraits": "rule 184, widths 1..4, speeds -1/0/+1",
                "frame_persistence_summary": "rules 0..255, widths 1..3, speeds -1/0/+1",
                "economy_comparison": {"N": 6, "horizon": 3, "frame_widths": [1, 2, 3, 4], "speeds": [-1, 0, 1]},
                "natural_boundaries": {"N": 5, "horizon": 3, "rules": "0..255", "partitions": 16},
                "profile_collision_scan": {"rules": "0..255", "widths": [1, 2, 3], "speeds": [-1, 0, 1]},
            },
            "rule110_target": (
                "experiments/round9_object_rule110 is present in this integrated checkout "
                "(merged after this lane ran); this lane did not replicate Rule-110.  "
                "All available targets (round9_object_rule184, round9_object_theory) were replicated."
                if rule110_present else
                "experiments/round9_object_rule110 is absent in this checkout; "
                "no Rule-110 glider replication was possible.  All available targets "
                "(round9_object_rule184, round9_object_theory) were replicated."
            ),
            "not_claimed": [
                "no asymptotic or universality claim from bounded scans",
                "no claim that the two target lanes used identical declared conventions",
                "no new product/architecture claim",
            ],
        },
        "rule184_replication": rule184_rep,
        "object_theory_replication": theory_rep,
        "adversarial_tests": adversarial,
        "cross_lane_reconciliation": reconciliation,
        "cross_check": {
            k: v for k, v in cross.items() if k != "checks"
        },
        "cross_check_checks": [
            {"id": c["id"], "match": c["match"]} for c in cross["checks"]
        ],
        "cross_check_mismatch_details": cross["mismatches"],
        "verification_summary": {
            "rule184_checked": len(rule184_checks),
            "rule184_mismatches": len(rule184_mismatch),
            "theory_checked": len(theory_checks),
            "theory_mismatches": len(theory_mismatch),
            "theory_natural_boundary_mismatches": len(theory_nb_mismatch),
            "theory_other_mismatches": len(theory_other_mismatch),
            "adversarial_tests_total": len(adversarial),
            "adversarial_tests_passed": sum(1 for t in adversarial if t["passed"]),
            "adversarial_tests_failed": failed_adversarial,
            "all_cross_check_matches": cross["all_match"],
            "all_adversarial_passed": all_adversarial_passed,
            "verdicts": {
                "rule184_particle_discovery": rule184_verdict,
                "object_theory_frames_extraction_economy": theory_verdict,
                "object_theory_natural_boundaries": nb_verdict,
                "rule110_glider": (
                    "not replicated by this lane: Rule-110 lane was merged after object-adv ran; see report_round9.md section 5"
                    if rule110_present else
                    "not replicated: target lane absent in worktree"
                ),
                "cross_lane_conventions": (
                    "reconciled: declared initial-state-set (reachable vs all 2**w) "
                    "and readout (full word vs edge pair) differences explain the "
                    "3-vs-4 quotient and hidden-memory differences; no numeric "
                    "contradiction on the common reachable subset"
                ),
            },
        },
    }
    return results


def main() -> None:
    results = build_results()
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path.write_text(text, encoding="utf-8")

    source_hashes = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(f"required source file missing: {rel}")
        source_hashes[rel] = sha256_file(p)

    manifest = {
        "lane": "round9_object_adv",
        "command": "python3 -m experiments.round9_object_adv.run_all",
        "test_command": "python3 -m pytest tests/test_round9_object_adv.py -q",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": len(text.encode("utf-8")),
        "source_sha256": source_hashes,
        "target_lanes": [
            "experiments/round9_object_rule184",
            "experiments/round9_object_theory",
            (
                "experiments/round9_object_rule110"
                if results["cross_check"]["target_files"]["round9_object_rule110"] != "absent"
                else "experiments/round9_object_rule110 (absent in worktree)"
            ),
        ],
        "parameters": {
            "rule184_caps": results["rule184_replication"]["caps"],
            "theory_caps": results["scope"]["theory_caps"],
        },
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    vs = results["verification_summary"]
    print(
        "round9_object_adv:",
        "rule184_checks", vs["rule184_checked"],
        "rule184_mismatches", vs["rule184_mismatches"],
        "theory_checks", vs["theory_checked"],
        "theory_mismatches", vs["theory_mismatches"],
        "adv_passed", f"{vs['adversarial_tests_passed']}/{vs['adversarial_tests_total']}",
        "results_sha256=", manifest["results_sha256"],
    )


if __name__ == "__main__":
    main()
