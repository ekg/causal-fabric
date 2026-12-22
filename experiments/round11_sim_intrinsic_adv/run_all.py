"""Deterministic driver for Round-11 lane ``sim-intrinsic-adv`` (C2).

Runs fresh-code adversarial replications of the merged Round-11 lanes:

* ``round11_simulator`` (event-driven simulator, certificates, witnesses),
* ``round11_conserved`` (microscopic invariants, linear algebra, replays),
* ``round11_intrinsic_boundaries`` (C1/C2/C3 criteria, gauge, W1..W8),
* ``round11_bench`` (declared benchmark subset and hash-bound checks),

writes ``data/results.json`` and ``manifest.json`` in this lane directory.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List

from . import bench_adv
from . import conserved_adv
from . import core
from . import intrinsic_adv
from . import sim_adv

LANE = "round11_sim_intrinsic_adv"
COMMAND = "python3 -m experiments.round11_sim_intrinsic_adv.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round11_sim_intrinsic_adv.py"
BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    f"experiments/{LANE}/__init__.py",
    f"experiments/{LANE}/core.py",
    f"experiments/{LANE}/sim_adv.py",
    f"experiments/{LANE}/conserved_adv.py",
    f"experiments/{LANE}/intrinsic_adv.py",
    f"experiments/{LANE}/bench_adv.py",
    f"experiments/{LANE}/run_all.py",
    f"experiments/{LANE}/notes.md",
    f"experiments/{LANE}/claims.tsv",
    f"tests/test_{LANE}.py",
]

TARGET_RESULTS = {
    "simulator": "experiments/round11_simulator/data/results.json",
    "conserved": "experiments/round11_conserved/data/results.json",
    "intrinsic_boundaries": "experiments/round11_intrinsic_boundaries/data/results.json",
    "bench": "experiments/round11_bench/data/results.json",
    "collisions": "experiments/round11_collisions/data/results.json",
    "object_discovery": "experiments/round11_object_discovery/data/results.json",
    "vacuum_discovery": "experiments/round11_vacuum_discovery/data/results.json",
    "rule110_catalog": "experiments/round11_rule110_catalog/data/results.json",
}


def _sha256_path(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def build_results() -> Dict[str, object]:
    provenance = {
        "target_results": {
            name: {"path": rel, "sha256": _sha256_path(rel)}
            for name, rel in TARGET_RESULTS.items()
        },
        "documents": {
            "ROUND11_BRIEF.md": _sha256_path("ROUND11_BRIEF.md"),
            "LANE_BOARD_ROUND11.md": _sha256_path("LANE_BOARD_ROUND11.md"),
        },
        "import_rule": (
            "this lane imports only experiments.round11_sim_intrinsic_adv modules; "
            "all merged target results are read as JSON data only"
        ),
    }
    simulator = sim_adv.run_replication()
    conserved = conserved_adv.run_replication()
    intrinsic = intrinsic_adv.run_replication()
    benchmark = bench_adv.run_replication()

    verdicts: List[Dict[str, object]] = []
    for section, body in (
        ("simulator", simulator),
        ("conserved", conserved),
        ("intrinsic_boundaries", intrinsic),
        ("bench", benchmark),
    ):
        for v in body["verdicts"]:
            verdicts.append({"section": section, **v})
    verdict_counts: Dict[str, int] = {}
    for v in verdicts:
        verdict_counts[v["verdict"]] = verdict_counts.get(v["verdict"], 0) + 1

    discrepancies: List[str] = []
    discrepancies.extend(conserved.get("discrepancy_notes", []))
    discrepancies.extend(intrinsic.get("discrepancy_notes", []))
    discrepancies.append(
        "simulator reproduction theorem H3 remains conditional on the compiled finite tables, "
        "rings and caps; all numeric hypotheses (onsets, pre-onset XOR, resolved outcomes, "
        "free-flow, 10 declared configs, 173 extra valid-alignment combinations) were replicated "
        "with no counterexample found."
    )

    summary = {
        "verdict_counts": verdict_counts,
        "all_sections_run": True,
        "simulator_declared_configs_all_replicated": simulator["summary"]["declared_configs_all_replicated"],
        "simulator_reaction_validation": {
            "entries": simulator["summary"]["reaction_validation_entries_checked"],
            "onsets": simulator["summary"]["reaction_validation_onset_matches"],
            "pre_onset_checks": simulator["summary"]["reaction_validation_pre_onset_checks"],
            "resolved_verified": simulator["summary"]["reaction_validation_resolved_verified"],
        },
        "simulator_failure_witnesses_all_replicated": simulator["summary"]["failure_witnesses_all_replicated"],
        "simulator_adversarial_alignment_combos": simulator["summary"]["adversarial_alignment_combos"],
        "simulator_adversarial_no_onset_count": simulator["summary"]["adversarial_no_onset_solution_count"],
        "conserved_microscopic_all_match": (
            simulator["summary"]["stage_a_hashes_all_match"]
            and conserved["summary"]["gf2_nullity_match_all"]
            and conserved["summary"]["local_additive_dims_match_all"]
            and conserved["microscopic_comparison"]["local_ring_crosscheck_match"]
        ),
        "conserved_linear_systems_all_match": conserved["summary"]["linear_systems_all_match"],
        "conserved_candidates_all_match": conserved["summary"]["candidates_all_match"],
        "conserved_micro_replay_hash_failures": conserved["summary"]["micro_replay_hash_failures"],
        "intrinsic_background_family_all_match": intrinsic["summary"]["background_family_all_match"],
        "intrinsic_c1_c2_c3_all_match": (
            intrinsic["summary"]["c1_components_all_match"]
            and intrinsic["summary"]["c2_all_match"]
            and intrinsic["summary"]["c3_presentations_all_match"]
            and intrinsic["summary"]["static_partitions_all_match"]
        ),
        "intrinsic_gauge_identifiability_all_match": (
            intrinsic["summary"]["gauge_all_match"]
            and intrinsic["summary"]["identifiability_all_match"]
        ),
        "intrinsic_checks_match_reported": intrinsic["summary"]["checks_match_reported"],
        "bench_census_all_match": benchmark["summary"]["census_rules_all_match"]
        and benchmark["summary"]["block_shift_all_match"],
        "bench_heldout_species_all_match": benchmark["summary"]["heldout_species_all_match"],
        "bench_external_vectors_all_match": benchmark["summary"]["external_vectors_all_match"],
        "bench_failure_controls_all_match": (
            benchmark["summary"]["light_cone_control_match"]
            and benchmark["summary"]["ring_vs_padded_line_match"]
            and benchmark["summary"]["minimal_period_aliasing_match"]
            and benchmark["summary"]["random_row_control_match"]
            and benchmark["summary"]["padding_threshold_subset_all_match"]
        ),
        "hash_bound_all_results_match": benchmark["summary"]["hash_bound_all_results_match"],
        "hash_bound_all_sources_match": benchmark["summary"]["hash_bound_all_sources_match"],
    }
    results = {
        "lane": LANE,
        "round": 11,
        "owner": "round11-sim-intrinsic-adv",
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "evidence_type": (
            "exact integer / Boolean / rational (Fraction) / finite-field arithmetic and "
            "SHA-256 over deterministic serializations; no floating point"
        ),
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i of integer; cell 0 leftmost; x'[i]=f(x[i-1],x[i],x[i+1]) mod N",
            "shift": "shift_s(w)[i] = w[(i-s) mod p] (pattern moves right for s>0)",
            "open_block": "cells 0..N-1 with zero padding outside",
            "independence": "fresh implementations; target JSON read as data only",
        },
        "provenance": provenance,
        "simulator": simulator,
        "conserved": conserved,
        "intrinsic_boundaries": intrinsic,
        "bench": benchmark,
        "verdicts": verdicts,
        "verdict_counts": verdict_counts,
        "discrepancies": discrepancies,
        "summary": summary,
        "limitations": [
            "bounded exact replications inside the target lanes' declared caps and tables; "
            "no asymptotic claims",
            "simulator reproduction theorem remains conditional on hypotheses H1-H6 and the "
            "compiled finite reaction tables",
            "benchmark subset only: defect scans, species certificates, transducers and collision "
            "probes were not re-derived in this lane",
            "intrinsic synthesis (open problem: background-free/readout-free/weight-free boundary "
            "criterion) is not settled by a replication",
        ],
    }
    return results


def main() -> Dict[str, object]:
    results = build_results()
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    results_path.write_text(
        json.dumps(results, sort_keys=True, indent=1) + "\n", encoding="utf-8"
    )
    results_sha = hashlib.sha256(results_path.read_bytes()).hexdigest()
    source_sha = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        source_sha[rel] = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
    manifest = {
        "lane": LANE,
        "round": 11,
        "owner": "round11-sim-intrinsic-adv",
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "source_sha256": source_sha,
        "summary": results["summary"],
        "parameters": {
            "target_caps": {
                "simulator_declared_configs": 10,
                "simulator_reaction_entries": 556,
                "conserved_support_max": 6,
                "conserved_gf2_n_max": 12,
                "intrinsic_background_p_max": 14,
                "intrinsic_background_l_max": 14,
                "bench_p_max": 14,
                "bench_block_p_max": 4,
            },
            "declared_benchmark_subset": "see bench_adv.run_replication()['declared_subset'] in data/results.json",
        },
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(results["verdict_counts"], sort_keys=True, indent=2))
    print(json.dumps(results["summary"], sort_keys=True, indent=2))
    print(f"results_sha256={results_sha}")
    return results


if __name__ == "__main__":
    main()
