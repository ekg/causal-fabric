"""Deterministic driver for Round-13 lane A4 (closure-theory).

Writes ``data/results.json`` and ``manifest.json`` in this lane directory.
All arithmetic is exact integer/rational-free Boolean/set computation; the only
external inputs are the committed Round-11 JSON tables, read as data with
recorded SHA-256.

Usage from the repository root::

    python3 -m experiments.round13_closure_theory.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import (
    core,
    decomposability,
    grammar,
    hierarchy,
    reproduction,
    rule11_bridge,
)

LANE = "round13_closure_theory"
OWNER = "round13-closure-theory"
ROUND = 13
COMMAND = "python3 -m experiments.round13_closure_theory.run_all"
LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]

SOURCE_FILES = [
    "experiments/round13_closure_theory/__init__.py",
    "experiments/round13_closure_theory/ca.py",
    "experiments/round13_closure_theory/core.py",
    "experiments/round13_closure_theory/hierarchy.py",
    "experiments/round13_closure_theory/grammar.py",
    "experiments/round13_closure_theory/decomposability.py",
    "experiments/round13_closure_theory/reproduction.py",
    "experiments/round13_closure_theory/rule11_bridge.py",
    "experiments/round13_closure_theory/run_all.py",
    "experiments/round13_closure_theory/notes.md",
    "experiments/round13_closure_theory/claims.tsv",
    "tests/test_round13_closure_theory.py",
]

CAPS: Dict[str, Any] = {
    "exhaustive_set_maps_n": [2, 3],
    "single_valued_grammars_n_exhaustive": 3,
    "single_valued_grammars_n_sampled": 4,
    "single_valued_grammar_samples": 2000,
    "single_valued_grammar_seed": 1304,
    "rank_chain_max_rank": 4,
    "doubling_schema_max_rounds": 6,
    "quotient_addition_moduli": [2, 3, 4, 5, 7, 14],
    "quotient_chain_witness_classes": [2, 4, 8, 14],
    "concat_generator_max_word_width": 2,
    "concat_closure_width_cap": 10,
    "cnf_nonterminals": 2,
    "cnf_terminals": 2,
    "cnf_word_caps": [6, 8, 12, 14],
    "eca_duplication_rules_scanned": 256,
    "eca_duplication_window_width": 9,
    "eca_duplication_padding": 4,
    "decomposability_rules": [54, 90, 102, 110, 170, 184],
    "decomposability_max_word_width": 4,
    "decomposability_horizon": 2,
    "decomposability_padding": 4,
    "linearity_ring_size": 5,
    "linearity_rules": [54, 90, 102, 110, 170, 184],
    "chemistry_max_reactants": 2,
    "chemistry_max_products": 2,
    "chemistry_max_steps": 4,
    "chemistry_bounded_mass": 4,
    "single_X_subset_networks_bitmask": True,
    "multiplicity_networks_max_rules": 2,
}

CONVENTIONS = {
    "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
    "line": "cell i is bit i of an integer; open zero-padded outside declared window 0..width-1; synchronous radius-one update",
    "ring": "cell i is bit i of an integer; neighbours (i-1) mod N and (i+1) mod N",
    "species": "declared vocabulary names; optional endpoint signature sig(a)=(left,right); optional complexity mu(a) in Z>=0",
    "products": "binary reaction grammar G: declared ordered pairs (a,b) -> finite tuple of outcome multisets; empty multiset = annihilation; absent pair = undeclared",
    "closure_operator": "Phi_G(P) = P union union_{a,b in P} supp(products(a,b)); extensive, monotone, finitary (<=2 reactants)",
    "composition_endpoint": "morphism species (u->v) and (v->w) compose to (u->w)",
    "decomposability": "species x composite relative to mu if a declared rule emits x from reactants a,b with a,b != x and mu(a),mu(b) < mu(x); dynamical decomposition uses zero-padded line evolution with declared padding",
    "reproduction": "ECA: zero-background object word; two copies separated by more than radius 1. Reaction chemistry: multiset rewrites with declared additive mass invariant",
    "arithmetic": "exact integer/Boolean/set arithmetic and exact SHA-256 only; no floating point, no sampling outside the declared seeded grammar sample",
    "round11_inputs": "committed JSON read as data only; no cross-lane code imports; hashes recorded and re-verified",
}


def _sha256_file(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def _count_checks(node: Any) -> int:
    """Count explicit boolean verdict fields named ``*passed``/``holds``/``match*``."""
    count = 0
    if isinstance(node, dict):
        for key, value in node.items():
            if isinstance(value, bool) and (
                key.endswith("passed")
                or key.endswith("holds")
                or key.endswith("match")
                or key.endswith("matches_scan")
                or key.startswith("within_")
                or key.startswith("terminal_")
                or key.startswith("all_")
                or key.startswith("witness_tight")
                or key in ("closed", "infinite", "linear", "tight", "composite", "irreducible")
            ):
                count += 1
            count += _count_checks(value)
    elif isinstance(node, list):
        for item in node:
            count += _count_checks(item)
    return count


def build_results() -> Dict[str, Any]:
    inputs = rule11_bridge.load_round11_inputs(ROOT)
    collisions = inputs[rule11_bridge.COLLISIONS_PATH]["data"]
    conserved = inputs[rule11_bridge.CONSERVED_PATH]["data"]

    # --- Finite closure criterion -----------------------------------------
    finite_closure = {
        "maps_n2_exhaustive": core.check_stabilization_theorem_maps(2),
        "maps_n3_extensive_enumerated": core.check_stabilization_theorem_maps(3),
        "single_valued_grammars_n3_exhaustive": core.check_single_valued_grammars_exhaustive(3),
        "single_valued_grammars_n4_sampled": core.check_single_valued_grammars_sampled(
            4, CAPS["single_valued_grammar_samples"], CAPS["single_valued_grammar_seed"]
        ),
        "tightness_chain_n4": core.tightness_witness(4),
        "tightness_chain_n8": core.tightness_witness(8),
        "non_extensive_cycle_witness": core.non_extensive_cycle_witness(),
        "finite_phase_closure_example": core.finite_phase_closure_example(),
        "missing_composite_witness": core.missing_composite_witness(),
        "signature_closure_3_phases": core.signature_closure_check(
            ["0", "1", "2"], [("0", "1"), ("1", "2")]
        ),
        "least_fixed_point_toy": core.least_fixed_point_equals_orbit(
            {"a"},
            core.BinaryGrammar(
                rules={
                    ("a", "a"): (("b",),),
                    ("b", "b"): (("c",),),
                    ("a", "b"): (("c",),),
                }
            ),
            {"a", "b", "c"},
        ),
    }

    # --- Hierarchy/growth obstruction --------------------------------------
    rank_bound = {
        f"max_rank_{b}": hierarchy.strict_rank_chain_bound(b)
        for b in range(1, CAPS["rank_chain_max_rank"] + 1)
    }
    hierarchy_sec = {
        "rank_chain_bound": rank_bound,
        "doubling_schema": hierarchy.concat_word_schema_rounds(
            CAPS["doubling_schema_max_rounds"]
        ),
        "truncated_doubling_fixed_point": hierarchy.truncated_doubling_fixed_point(),
        "word_cap_universe_sizes": {
            f"alphabet_2_width_{w}": hierarchy.word_cap_universe_size(2, w)
            for w in (1, 2, 4, 8, 16)
        },
        "quotient_addition_closure": {
            f"mod_{m}": hierarchy.quotient_addition_closure(m)
            for m in CAPS["quotient_addition_moduli"]
        },
        "quotient_chain_witness": {
            f"classes_{m}": hierarchy.quotient_chain_witness(m)
            for m in CAPS["quotient_chain_witness_classes"]
        },
        "reversal_congruence_failure": hierarchy.reversal_congruence_failure(),
        "non_finitary_iteration_counterexample": hierarchy.non_finitary_iteration_counterexample(
            4
        ),
        "finitary_union_fixed_point_check": hierarchy.finitary_union_is_fixed_point_check(4),
    }

    # --- Bounded grammar vs unbounded species ------------------------------
    grammar_sec = {
        "ground_table_finiteness_example": grammar.ground_table_finiteness_example(),
        "right_projection_schema_example": grammar.right_projection_schema_example(),
        "schema_size_vs_species": grammar.schema_size_vs_species_counts(
            CAPS["doubling_schema_max_rounds"]
        ),
        "concat_criterion_exhaustive_check": grammar.concat_criterion_exhaustive_check(),
        "cnf_exhaustive_decision_check": grammar.cnf_exhaustive_decision_check(),
        "cnf_named_examples": grammar.cnf_named_examples(),
        "fixed_point_detection_example": grammar.fixed_point_detection_example(),
    }

    # --- Decomposability / made of smaller things --------------------------
    decomposition_records = rule11_bridge.round11_decomposable_records(collisions)
    record_audit = {
        rule_key: decomposability.round11_decomposition_record_check(
            recs["records"]
        )
        for rule_key, recs in decomposition_records.items()
    }
    linearity = {
        f"rule_{rule}": decomposability.check_linearity_ring(
            rule, CAPS["linearity_ring_size"]
        )
        for rule in CAPS["linearity_rules"]
    }
    dynamics = {
        f"rule_{rule}": decomposability.line_union_decomposition_witnesses(
            rule,
            CAPS["decomposability_max_word_width"],
            CAPS["decomposability_horizon"],
            CAPS["decomposability_padding"],
        )
        for rule in CAPS["decomposability_rules"]
    }
    decomposability_sec = {
        "nonunique_factorization_example": decomposability.nonunique_factorization_example(),
        "cost_nonadditivity_examples": decomposability.cost_nonadditivity_examples(),
        "round11_decomposition_record_audit": {
            "record_counts": {k: v["count"] for k, v in decomposition_records.items()},
            "audits": record_audit,
        },
        "linearity_ring": linearity,
        "line_union_dynamics": dynamics,
        "linear_superposition_witness": decomposability.linear_superposition_witnesses(),
    }

    # --- Breakdown and self-constructing/reproducing objects ---------------
    reproduction_sec = {
        "eca_single_cell_duplication_scan": reproduction.eca_single_cell_duplication_scan(),
        "eca_reproduction_witness": reproduction.eca_reproduction_witness(),
        "mass_obstruction_exhaustive_check": reproduction.mass_obstruction_exhaustive_check(),
        "multiplicity_nonincreasing_obstruction_check": reproduction.multiplicity_nonincreasing_obstruction_check(),
        "bounded_mass_state_space_finiteness": reproduction.bounded_mass_state_space_finiteness(),
        "self_constructing_nested_example": reproduction.self_constructing_nested_example(),
    }

    # --- Round-11 bridge ----------------------------------------------------
    rule11_sec = {
        "rule110_closure_certificate": rule11_bridge.rule110_closure_certificate(
            collisions, conserved
        ),
        "rule54_closure_certificate": rule11_bridge.rule54_closure_certificate(
            collisions
        ),
        "rule184_closure_certificate": rule11_bridge.rule184_closure_certificate(
            collisions
        ),
        "rule110_charge_system_summary": rule11_bridge.rule110_charge_system_summary(
            conserved
        ),
    }

    theorems: List[Dict[str, Any]] = [
        {
            "id": "T1.1",
            "name": "finite closure criterion (product/totality/signature)",
            "status": "proved",
            "statement": "For finite P and declared grammar G, P is product-closed iff every declared rule with reactants in P has all outcome species in P; endpoint-total closed iff additionally every composable pair from P has a declared rule and every product has a declared signature. Decided exactly by check_closed.",
            "evidence_keys": ["finite_closure.missing_composite_witness", "finite_closure.finite_phase_closure_example"],
        },
        {
            "id": "T1.2",
            "name": "finite-universe stabilization and least fixed point",
            "status": "proved",
            "statement": "On a finite universe of size n, if Phi is monotone and extensive then P_{k+1}=Phi(P_k) stabilizes at the least fixed point above P_0 in at most n-|P_0| strict rounds; the bound is attained by the chain grammar. Without extensiveness a monotone map can 2-cycle.",
            "evidence_keys": [
                "finite_closure.maps_n2_exhaustive",
                "finite_closure.maps_n3_extensive_enumerated",
                "finite_closure.single_valued_grammars_n3_exhaustive",
                "finite_closure.tightness_chain_n4",
                "finite_closure.non_extensive_cycle_witness",
            ],
        },
        {
            "id": "T2.1",
            "name": "bounded-complexity hierarchy obstruction",
            "status": "proved",
            "statement": "If all reachable species lie in a finite complexity cap U_B={mu<=B} then no strict complexity-increasing hierarchy exceeds B strict steps; in a finite universe of size n it cannot exceed n-|P_0| rounds. Attained by the rank chain grammar.",
            "evidence_keys": ["hierarchy.rank_chain_bound"],
        },
        {
            "id": "T2.2",
            "name": "finite schema, unbounded species hierarchy",
            "status": "proved",
            "statement": "The 2-item concatenation schema on the single-letter alphabet has P_n = {1^k : 1<=k<=2^n}; species count 2^n and max width 2^n grow without bound, so every finite cap is non-closed (no bounded scan can certify global closure).",
            "evidence_keys": ["hierarchy.doubling_schema", "hierarchy.truncated_doubling_fixed_point"],
        },
        {
            "id": "T2.3",
            "name": "finite-congruence quotient collapse",
            "status": "proved",
            "statement": "If an equivalence on species is a congruence for the declared product grammar with m classes, the induced class-level closure stabilizes in at most m-1 rounds; unbounded hierarchy is impossible after quotienting (m-1 is attained by the class chain grammar). Non-congruence equivalence (reversal) breaks the quotient argument.",
            "evidence_keys": [
                "hierarchy.quotient_addition_closure",
                "hierarchy.quotient_chain_witness",
                "hierarchy.reversal_congruence_failure",
            ],
        },
        {
            "id": "T2.4",
            "name": "finitary compactness vs non-finitary iteration",
            "status": "proved",
            "statement": "For a finitary closure operator (pairwise grammars are finitary), cl(P_0) = union_n P_n is always a fixed point. For non-finitary operators the omega-step union need not be a fixed point (explicit counterexample adds omega at limit).",
            "evidence_keys": [
                "hierarchy.finitary_union_fixed_point_check",
                "hierarchy.non_finitary_iteration_counterexample",
            ],
        },
        {
            "id": "T3.1",
            "name": "finite ground reaction table has finite closure",
            "status": "proved",
            "statement": "A finite ground table whose occurring species set U_G is finite has closure cl(P_0) subset U_G union P_0, hence finite and stabilized in <= |U_G union P_0| - |P_0| rounds.",
            "evidence_keys": [
                "grammar.ground_table_finiteness_example",
                "rule11_bridge.rule110_closure_certificate",
            ],
        },
        {
            "id": "T3.2",
            "name": "concatenation generator criterion",
            "status": "proved",
            "statement": "For finite E, closure under concatenation is finite iff E subset {epsilon}; any nonempty generator u gives infinitely many distinct words u^k. Verified exhaustively over all 64 generator sets of nonempty words width <= 2.",
            "evidence_keys": ["grammar.concat_criterion_exhaustive_check"],
        },
        {
            "id": "T3.3",
            "name": "CNF pumping criterion and fixed-point detection",
            "status": "proved",
            "statement": "For CNF grammars (no epsilon/unit rules) the language is infinite iff a productive reachable nonterminal lies on a cycle of the productive-sibling growth graph (exact decision). Separately, P_n == P_{n+1} decides global closure of a deterministic orbit, but a truncated width cap can be fixed while the global grammar is not closed.",
            "evidence_keys": [
                "grammar.cnf_exhaustive_decision_check",
                "grammar.cnf_named_examples",
                "grammar.fixed_point_detection_example",
                "hierarchy.truncated_doubling_fixed_point",
            ],
        },
        {
            "id": "T4.1",
            "name": "decomposability/irreducibility criterion and naive-test counterexamples",
            "status": "proved",
            "statement": "Compositeness relative to declared grammar and measure mu is decidable by rule inspection; factorizations need not be unique, mu need not be additive/subadditive/superadditive, and committed Round-11 decomposition records include non-strict cases where a component width equals the composite width.",
            "evidence_keys": [
                "decomposability.nonunique_factorization_example",
                "decomposability.cost_nonadditivity_examples",
                "decomposability.round11_decomposition_record_audit",
            ],
        },
        {
            "id": "T4.2",
            "name": "dynamical decomposition and bound/interaction witnesses",
            "status": "proved",
            "statement": "For ECA rules 90,102,170 the ring update is GF(2)-linear (exhaustive on N=5) so evolved configurations superpose; rules 54,110,184 are non-linear and exhibit interacting support splits. Union decomposition to horizon 2 is exact for small words and rule-dependent.",
            "evidence_keys": [
                "decomposability.linearity_ring",
                "decomposability.line_union_dynamics",
                "decomposability.linear_superposition_witness",
            ],
        },
        {
            "id": "T5.1",
            "name": "closure obstruction from an observed interaction table",
            "status": "proved",
            "statement": "Given a finite species set P and declared observations on a finite set of pairs: if a declared pair emits a species outside P then P is not closed; if a pair has no outcome then totality fails; a finite partial ground table can reach a partial fixed point that is not total. Applied exactly to committed Round-11 tables.",
            "evidence_keys": ["rule11_bridge.rule110_closure_certificate", "rule11_bridge.rule54_closure_certificate"],
        },
        {
            "id": "T5.2",
            "name": "mass/multiplicity obstructions and exact reproduction constructions",
            "status": "proved",
            "statement": "In a multiset rewrite chemistry with additive mass invariant m and all rules mass-balanced, a single copy X (m(X)>=1) cannot reach two copies of X; with a resource species E and rule (X,E)->(X,X) mass-balanced, two copies are reached in one step. A multiplicity-nonincreasing chemistry cannot increase total count.",
            "evidence_keys": [
                "reproduction.mass_obstruction_exhaustive_check",
                "reproduction.multiplicity_nonincreasing_obstruction_check",
                "reproduction.bounded_mass_state_space_finiteness",
                "reproduction.self_constructing_nested_example",
            ],
        },
        {
            "id": "T5.3",
            "name": "exact ECA one-step duplication classification",
            "status": "proved",
            "statement": "Exactly 16 of the 256 ECA rules map a single isolated 1 on the zero-padded line to two separated 1s at cells 3 and 5 in one step, characterised exactly by f(0,0,0)=0, f(0,0,1)=1, f(1,0,0)=1, f(0,1,0)=0. Rule 90 is in this set and reproduces the single-cell object in one step.",
            "evidence_keys": [
                "reproduction.eca_single_cell_duplication_scan",
                "reproduction.eca_reproduction_witness",
            ],
        },
    ]

    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "evidence_type": "exact integer/Boolean/set arithmetic and SHA-256; no floating point",
        "conventions": CONVENTIONS,
        "caps": CAPS,
        "input_provenance": {
            "results_files": [
                {
                    "path": rec["path"],
                    "sha256": rec["sha256"],
                    "bytes": rec["bytes"],
                }
                for rec in inputs.values()
            ],
            "note": "committed Round-11 JSON parsed as data only; no cross-lane code imports",
        },
        "theorems": theorems,
        "finite_closure": finite_closure,
        "hierarchy": hierarchy_sec,
        "grammar": grammar_sec,
        "decomposability": decomposability_sec,
        "reproduction": reproduction_sec,
        "rule11_bridge": rule11_sec,
        "status_labels": {
            "proved": "complete argument in notes.md and/or exhaustive exact finite checker inside declared caps",
            "refuted": "explicit exact counterexample computed in this lane",
            "conjectural": "not claimed here beyond declared finite instances",
        },
        "limits": [
            "all finite checks hold only inside the declared caps; no asymptotic extrapolation is claimed from bounded scans",
            "the Round-11 closure obstruction certificate is exact for the committed collision tables; unresolved residuals are not assigned outcomes",
            "reaction-chemistry reachability is exact only within the declared bounded step/multiset caps, or under a positive mass invariant that bounds the state space",
            "ECA reproduction classification is for the single-cell object on the zero-padded line at one step; it is not a general reproduction theory",
        ],
        "next_step": "Use the finite-closure criterion and Round-11 table certificate to parameterise the Stage-B closure-chemistry and domain-simulator lanes: separate partial fixed points, totality gaps and unregistered emergent products.",
    }

    # Internal consistency checks recorded in the results file.
    checks = {
        "sat_n2": finite_closure["maps_n2_exhaustive"]["all_checks_passed"],
        "sat_n3": finite_closure["maps_n3_extensive_enumerated"]["all_checks_passed"],
        "sat_g3": finite_closure["single_valued_grammars_n3_exhaustive"]["all_checks_passed"],
        "sat_g4_sample": finite_closure["single_valued_grammars_n4_sampled"]["all_checks_passed"],
        "tight_n4": finite_closure["tightness_chain_n4"]["tight"],
        "chain_bound_all": all(v["witness_tight"] for v in rank_bound.values()),
        "doubling_growth": hierarchy_sec["doubling_schema"]["strict_growth_every_round"],
        "doubling_counts": all(
            r["widths_match_1_to_2_pow_n"]
            for r in hierarchy_sec["doubling_schema"]["per_round"]
        ),
        "truncated_not_global": not hierarchy_sec["truncated_doubling_fixed_point"][
            "globally_closed"
        ],
        "quotient_within_bounds": all(
            v["within_bound"] for v in hierarchy_sec["quotient_addition_closure"].values()
        ),
        "quotient_chain_tight": all(
            v["tight"] for v in hierarchy_sec["quotient_chain_witness"].values()
        ),
        "noncongruence": hierarchy_sec["reversal_congruence_failure"]["congruence_fails"],
        "nonfinitary_fails": not hierarchy_sec[
            "non_finitary_iteration_counterexample"
        ]["union_is_fixed_point"],
        "finitary_fixed": hierarchy_sec["finitary_union_fixed_point_check"][
            "closed_under_concat_schema"
        ],
        "ground_finite": grammar_sec["ground_table_finiteness_example"]["within_bound"],
        "concat_exhaustive": grammar_sec["concat_criterion_exhaustive_check"][
            "all_checks_passed"
        ],
        "cnf_exhaustive": grammar_sec["cnf_exhaustive_decision_check"][
            "all_checks_passed"
        ],
        "linear_90": linearity["rule_90"]["linear"],
        "linear_102": linearity["rule_102"]["linear"],
        "linear_170": linearity["rule_170"]["linear"],
        "nonlinear_54": not linearity["rule_54"]["linear"],
        "nonlinear_110": not linearity["rule_110"]["linear"],
        "nonlinear_184": not linearity["rule_184"]["linear"],
        "repro_scan_char": reproduction_sec["eca_single_cell_duplication_scan"][
            "bit_characterisation_matches_scan"
        ],
        "repro_rule90": reproduction_sec["eca_reproduction_witness"][
            "reproduces_in_one_step"
        ],
        "mass_obstruction": reproduction_sec["mass_obstruction_exhaustive_check"][
            "obstruction_holds"
        ],
        "multiplicity_obstruction": reproduction_sec[
            "multiplicity_nonincreasing_obstruction_check"
        ]["obstruction_holds"],
        "mass_state_finite": reproduction_sec["bounded_mass_state_space_finiteness"][
            "formula_matches_enumeration"
        ],
        "nested_self_construction": reproduction_sec["self_constructing_nested_example"][
            "emits_copy_plus_composite"
        ],
        "rule110_summary_match": rule11_sec["rule110_closure_certificate"][
            "outcome_counts_summary_match"
        ],
        "rule110_closure_not_P0": not rule11_sec["rule110_closure_certificate"][
            "partial_closure"
        ]["P0_closed_under_resolved_rules"],
        "rule110_partial_fixed": rule11_sec["rule110_closure_certificate"][
            "partial_closure"
        ]["P1_is_partial_fixed_point"],
        "rule110_totality_fails": not rule11_sec["rule110_closure_certificate"][
            "partial_closure"
        ]["P1_total_over_all_ordered_pairs"],
        "rule54_closure_adds": rule11_sec["rule54_closure_certificate"][
            "partial_closure"
        ]["added_species"]
        == ["R54-N01"],
        "rule184_alt_closed": rule11_sec["rule184_closure_certificate"][
            "alternating_partial_closure"
        ]["closed_under_resolved_rules"],
        "charge_summary_210": rule11_sec["rule110_charge_system_summary"][
            "excluded_unresolved_entries"
        ]
        == 210,
        "decomp_audit_offsets": all(
            a["all_offsets_fit"]
            for a in decomposability_sec["round11_decomposition_record_audit"][
                "audits"
            ].values()
        ),
        "denonunique": decomposability_sec["nonunique_factorization_example"][
            "two_distinct_decompositions"
        ],
    }
    failed = sorted(k for k, v in checks.items() if not v)
    results["checks"] = {
        "total": len(checks),
        "failed": len(failed),
        "failed_keys": failed,
        "boolean_verdict_fields": _count_checks(results),
    }
    results["summary"] = {
        "theorems": len(theorems),
        "checks_total": len(checks),
        "checks_failed": len(failed),
        "rule110_partial_closure_size": len(
            rule11_sec["rule110_closure_certificate"]["partial_closure"]["P1"]
        ),
        "rule110_undeclared_pairs": rule11_sec["rule110_closure_certificate"][
            "undeclared_pair_count"
        ],
        "rule110_unresolved_entries": rule11_sec["rule110_closure_certificate"][
            "unresolved_entries"
        ],
        "eca_duplicating_rules": reproduction_sec[
            "eca_single_cell_duplication_scan"
        ]["duplicating_rule_count"],
        "cnf_grammars_checked": grammar_sec["cnf_exhaustive_decision_check"][
            "grammars_checked"
        ],
        "grammars_n3_checked": finite_closure["single_valued_grammars_n3_exhaustive"][
            "grammars_enumerated"
        ],
    }
    if failed:
        raise RuntimeError(f"internal checks failed: {failed}")
    return results


def write_outputs() -> Dict[str, Any]:
    results = build_results()
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    raw = (json.dumps(results, indent=1, sort_keys=True) + "\n").encode("utf-8")
    results_path.write_bytes(raw)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(raw).hexdigest(),
        "results_bytes": len(raw),
        "parameters": CAPS,
        "source_sha256": {rel: _sha256_file(rel) for rel in SOURCE_FILES},
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )
    return {"results_sha256": manifest["results_sha256"], "results_bytes": len(raw)}


if __name__ == "__main__":
    info = write_outputs()
    print(json.dumps(info, sort_keys=True))
