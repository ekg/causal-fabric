"""Run every Round-7 lane-6 exact check and write data/results.json."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Dict, List

from . import checks as ch
from . import rules as R
from . import structure as S

ROOT = Path(__file__).resolve().parent


def per_rule_structural() -> Dict[str, Dict[str, object]]:
    relations = S.find_shift_relations(6)
    specs: Dict[int, str] = {}
    for r in range(256):
        kind = S.derive_window_spec(r, 6)
        if kind is not None:
            specs[r] = kind
    out: Dict[str, Dict[str, object]] = {}
    for r in range(256):
        rec = S.rule_structure_record(r, relations.get(r))
        affine_params = R.affine_params(r)
        rec.update(
            {
                "truth_table": list(R.truth_table(r)),
                "class": R.rule_class(r),
                "affine_params": None if affine_params is None else list(affine_params),
                "anf_degree": R.anf_degree(r),
                "anf_string": R.anf_string(r),
                "anf_monomials": ["*".join(m) if m else "1" for m in R.anf_monomials(r)],
                "monotone": R.is_monotone(r),
                "unate": R.is_unate(r),
                "permutive": R.permutive_flags(r),
                "local_conjugacy_orbit": list(R.local_conjugacy_orbit(r)),
                "local_conjugacy_to_affine": R.local_conjugacy_to_affine(r),
                "window_spec": specs.get(r),
                "window_formula": S.window_formula_text(specs[r]) if r in specs else None,
                "cheap_query_class": (
                    "affine"
                    if R.is_affine(r)
                    else (
                        "nonlinear_window"
                        if r in specs
                        else ("nonlinear_bounded_front" if r in relations else "unresolved_nonlinear")
                    )
                ),
            }
        )
        out[str(r)] = rec
    return out


def compact_ring_scan(n_values: List[int]) -> Dict[str, object]:
    scan = ch.check_ring_scan(tuple(n_values))
    fields = [
        "image_size",
        "is_bijection",
        "finite_order",
        "fixed_points",
        "num_cycles",
        "max_cycle_length",
        "cyclic_states",
        "max_preperiod",
        "eventually_invariant",
        "eventual_constant_bit",
        "parity_conserved",
        "weight_conserved",
        "is_identity",
        "is_shift_left",
        "is_shift_right",
    ]
    per_rule: Dict[str, Dict[str, List[object]]] = {}
    for r in range(256):
        per_rule[str(r)] = {}
        for field in fields:
            per_rule[str(r)][field] = [scan["per_rule_full"][str(r)][str(n)][field] for n in n_values]
    return {
        "n_values": n_values,
        "per_n_aggregate": scan["per_n"],
        "per_rule_compact": per_rule,
        "checks": scan["checks"],
        "failures": scan["failures"],
    }


def collect() -> Dict[str, object]:
    n_values = [3, 4, 5, 6, 7, 8, 9, 10]
    classification = ch.check_rule_classification()
    local_structure = ch.check_local_structure(6)
    ring_scan = compact_ring_scan(n_values)
    slp_engine = ch.check_slp_engine()
    compressed = ch.check_compressed_queries(
        n_values=(3, 4, 5, 6, 7, 8, 9, 12),
        t_values=(0, 1, 2, 3, 5, 8, 13),
    )
    relations = S.find_shift_relations(6)
    window_specs: Dict[int, str] = {}
    for r in range(256):
        kind = S.derive_window_spec(r, 6)
        if kind is not None:
            window_specs[r] = kind
    classes = S.classify_cheap_classes(relations, window_specs)
    # Relation-class summary grouped by minimal relation.
    relation_groups: Dict[str, List[int]] = {}
    for r, rel in relations.items():
        m = rel["minimal"]
        key = f"a={m['a']},p={m['p']},s={m['s']}"
        relation_groups.setdefault(key, []).append(r)
    relation_groups = {k: sorted(v) for k, v in sorted(relation_groups.items())}
    # Deterministic aggregate counts for notes/claims.
    agg = {
        "affine_rules": classes["affine_rules"],
        "affine_nonlinear_rules": classification["affine_nonlinear_rules"],
        "linear_rules": classification["linear_rules"],
        "left_permutive_rules": classification["left_permutive_rules"],
        "right_permutive_rules": classification["right_permutive_rules"],
        "bipermutive_rules": classification["bipermutive_rules"],
        "monotone_rules": classification["monotone_rules"],
        "unate_count": classification["unate_rules_count"],
        "local_conjugacy_orbit_count": classification["local_conjugacy_orbit_count"],
        "block2_nonlinear_hit_count": classification["block2_nonlinear_hit_count"],
        "relation_rules_count": len(relations),
        "relation_nonlinear_count": classes["relation_nonlinear_count"],
        "window_rules": sorted(window_specs),
        "window_rules_count": len(window_specs),
        "cheap_nonlinear_rules": classes["cheap_nonlinear_rules"],
        "cheap_nonlinear_count": classes["cheap_nonlinear_count"],
        "unresolved_nonlinear_rules": classes["unresolved_nonlinear_rules"],
        "unresolved_nonlinear_count": classes["unresolved_nonlinear_count"],
        "relation_groups": relation_groups,
        "relation_type_breakdown": local_structure["relation_type_breakdown"],
        "degree_distribution": classification["degree_distribution"],
    }
    return {
        "lane": "round7_nonlinear_screen",
        "status_labels": "proved, independently reproduced, numerically supported, conjectural, refuted",
        "model": (
            "radius-one binary elementary CA f_r(l,c,h)=(r>>(4*l+2*c+h))&1; "
            "infinite-line local maps for local identities; periodic rings of "
            "size N=3..10 for exact finite-ring functional-graph scan; periodic "
            "ring rows represented by binary-concatenation SLP of size g for "
            "compressed query validation"
        ),
        "resource_notes": (
            "all evidence is exact integer/Boolean/GF(2) arithmetic and exact "
            "SLP node/range visit counts; no floating point, sampling, timing, "
            "or vague complexity scalar is used in claims"
        ),
        "caps": {
            "local_map_depth": 6,
            "shift_relation_search_total_power": 6,
            "ring_scan_n_values": n_values,
            "slp_small_n_values": [3, 4, 5, 6, 7, 8, 9, 12],
            "slp_small_t_values": [0, 1, 2, 3, 5, 8, 13],
            "slp_huge_n": 262140,
            "block_conjugacy_size": 2,
        },
        "aggregates": agg,
        "rule_classification": classification,
        "local_structure_summary": {
            "relation_rules": local_structure["relation_rules"],
            "relation_minimal_by_rule": local_structure["relation_minimal_by_rule"],
            "relation_type_breakdown": local_structure["relation_type_breakdown"],
            "window_rules": local_structure["window_rules"],
            "window_formula_text": local_structure["window_formula_text"],
            "classes": local_structure["classes"],
            "first_local_affine_by_rule": local_structure["first_local_affine_by_rule"],
            "non_affine_rules_reaching_local_affine_after_t1": local_structure[
                "non_affine_rules_reaching_local_affine_after_t1"
            ],
            "degree_sequences_distinct": local_structure["degree_sequences_distinct"],
            "checks": local_structure["checks"],
            "failures": local_structure["failures"],
        },
        "per_rule_structural": per_rule_structural(),
        "ring_scan": ring_scan,
        "slp_engine": slp_engine,
        "compressed_queries": compressed,
        "total_checks": (
            classification["checks"]
            + local_structure["checks"]
            + ring_scan["checks"]
            + slp_engine["checks"]
            + compressed["total_checks"]
        ),
        "total_failures": (
            classification["failures"]
            + local_structure["failures"]
            + ring_scan["failures"]
            + slp_engine["failures"]
            + compressed["total_failures"]
        ),
    }


def main() -> None:
    results = collect()
    out = ROOT / "data" / "results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(f"wrote {out}")
    print(f"total checks: {results['total_checks']}, failures: {results['total_failures']}")
    print("classes:", results["aggregates"]["cheap_nonlinear_count"], "cheap nonlinear,",
          results["aggregates"]["unresolved_nonlinear_count"], "unresolved nonlinear")


if __name__ == "__main__":
    main()
