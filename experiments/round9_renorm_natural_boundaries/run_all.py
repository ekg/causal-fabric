"""Run the Round-9 natural-subsystem-boundaries lane and write data/manifest."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round9_renorm_natural_boundaries import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
SOURCE_FILES = (
    "experiments/round9_renorm_natural_boundaries/__init__.py",
    "experiments/round9_renorm_natural_boundaries/core.py",
    "experiments/round9_renorm_natural_boundaries/run_all.py",
    "experiments/round9_renorm_natural_boundaries/notes.md",
    "experiments/round9_renorm_natural_boundaries/claims.tsv",
    "tests/test_round9_renorm_natural_boundaries.py",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_results() -> dict:
    rules = list(core.SCAN_RULES)
    horizons = list(core.HORIZONS)
    q_tables = {
        str(rule): {
            str(t): [core.q_value(rule, w, t) for w in range(1, core.MAX_N + 1)]
            for t in horizons
        }
        for rule in rules
    }
    partition_counts = {str(n): len(core.all_partitions(n)) for n in range(1, core.MAX_N + 1)}
    total_partition_evaluations = (
        len(rules) * len(horizons) * sum(partition_counts.values())
    )
    component_choice = {}
    sample_rule, sample_t, sample_n = 90, 2, 6
    for component in ("state", "table", "program"):
        value, mins = core.minimizers_at_beta(
            sample_rule, sample_t, sample_n, component, 1
        )
        component_choice[component] = {
            "rule": sample_rule,
            "T": sample_t,
            "N": sample_n,
            "beta": 1,
            "minimizers": mins,
            "min_value": core._beta_str(value),
            "unique": len(mins) == 1,
        }
    return {
        "model": {
            "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "primary_model": "finite open chain of N cells, free exterior boundary streams u=(u_L,u_R), all initial rows, output current edge pair y(x), observations y_0..y_T",
            "region_transducer": "exact finite-horizon Mealy quotient by iterated partition refinement over all 2^w states and 4 input words; no floating point",
            "partition": "ordered contiguous composition P=(w_1,...,w_k), sum w_i=N; all 2^(N-1) partitions scanned",
            "cost_vector_fields": [
                "num_regions",
                "state_bits",
                "state_count_sum",
                "transition_entries",
                "output_entries",
                "program_bits",
                "interface_bits_per_step",
                "external_interface_bits_per_step",
                "clock_bits_shared",
                "clock_bits_per_region",
                "encoder_bits_canonical",
                "encoder_bits_noncanonical_map",
            ],
            "interface_counting": "2 directed nearest-neighbour bits per time step per internal cut; external global ends are 2 bits/step constant across partitions and excluded from objective",
            "objective": "J_c(P; beta) = component_c(P) + beta * interface_bits_per_step, component_c in {state_bits, transition_entries, program_bits}, internal weight fixed to 1, beta rational >= 0",
            "clock_encoder_policy": "one shared synchronous global clock (clock_bits_shared=0); per-region independent clock k reported separately; canonical binary state labels (encoder_bits_canonical=0); arbitrary lookup-label encoder cost reported separately",
            "ring_formalization": "cyclic partition into k>=2 arcs: same per-arc transducers, zero external interface, interface_bits_per_step=2k; used only for the translation-gauge witness",
        },
        "scan": {
            "additive_rules": list(core.ADDITIVE_RULES),
            "nonlinear_rules": list(core.NONLINEAR_RULES),
            "rules": rules,
            "horizons": horizons,
            "max_n": core.MAX_N,
            "beta_grid": list(core.BETA_GRID),
            "partition_counts_by_N": partition_counts,
            "configurations": len(rules) * len(horizons) * core.MAX_N,
            "total_partition_evaluations": total_partition_evaluations,
        },
        "quotient_tables": {
            "index": "list index i corresponds to width w=i+1 (q_T(w) exact minimal behavior classes)",
            "rules": q_tables,
        },
        "checks": {
            "affine_rank_crosscheck": core.affine_rank_crosscheck(),
            "state_objective_theorem": core.state_objective_theorem_checks(),
            "composition_minimize": core.composition_checks(),
        },
        "weight_identifiability": {
            "component_choice_at_beta1_unit_weight": component_choice,
            "grid_summary": core.weight_grid_summary(),
            "exact_envelopes": core.build_envelopes(),
        },
        "coarsening_scan": core.coarsening_scan(),
        "witnesses": core.build_witnesses(),
        "limits": [
            "All scans are exact finite checks for N<=8, T<=3 over the declared open-chain interface; they are not asymptotic theorems.",
            "Minimal region transducers are standalone w.r.t. free side-boundary streams and all initial rows before gluing; they are an exact declared cost model, not a claim that a subsystem embedded in a constrained global trajectory has that same minimal state count.",
            "Componentwise dominance makes the no-cut partition optimal for state_bits + beta*interface; nontrivial natural boundaries require table/program costs, differing interfaces, or constraints not in this lane.",
            "Ring scan is only a translation-gauge witness (k>=2); full ring partition optimization and moving-frame interfaces are outside this lane.",
        ],
    }


def main() -> None:
    results = build_results()
    data_dir = BASE / "data"
    data_dir.mkdir(exist_ok=True)
    results_path = data_dir / "results.json"
    results_path.write_text(
        json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    source_sha256 = {}
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if path.exists():
            source_sha256[rel] = sha256(path)
        else:
            raise SystemExit(f"missing required source file: {rel}")
    test_rel = "tests/test_round9_renorm_natural_boundaries.py"
    manifest = {
        "lane": "round9_renorm_natural_boundaries",
        "command": "python3 -m experiments.round9_renorm_natural_boundaries.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256(results_path),
        "source_sha256": source_sha256,
        "test_file": test_rel,
        "test_sha256": source_sha256[test_rel],
    }
    manifest_path = BASE / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    checks = results["checks"]
    print(
        "round9 natural boundaries:",
        f"configs={results['scan']['configurations']}",
        f"partition_evals={results['scan']['total_partition_evaluations']}",
        f"affine_checks={checks['affine_rank_crosscheck']['checks']}",
        f"affine_failures={len(checks['affine_rank_crosscheck']['failures'])}",
        f"composition_checks={checks['composition_minimize']['checks']}",
        f"composition_failures={len(checks['composition_minimize']['failures'])}",
        f"theorem_failures={len(checks['state_objective_theorem']['dominance_failures'])}",
        f"greedy_traps={results['coarsening_scan']['greedy_trap_count']}",
    )


if __name__ == "__main__":
    main()
