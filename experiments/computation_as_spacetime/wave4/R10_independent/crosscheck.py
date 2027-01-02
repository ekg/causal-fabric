"""Targeted cross-checks for the Wave-4 R10 independent oracle.

Reads sibling results.json files; never writes to them.  Two layers:
  1. Wave-3 R8 baseline (available in-tree): exact recomputation of the
     overlapping finite core values (configuration families, conflict/prime
     benchmark profiles, contextual section counts, covering view classes,
     finite-state start cycles, interface/horizon bounds).
  2. Any Wave-4 sibling lane under ../*/results.json that advertises known
     scalar facts from a fixed whitelist.  If no Wave-4 sibling exists yet,
     the lane records an explicit empty discovery list (no cross-check claim).

All comparisons are exact; no floats, no network.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

WAVE4_KNOWN_VALUES = {
    "rooted_family_totals_n0_to_n4": [1, 2, 8, 128, 32768],
    "rooted_hereditary_counts_n0_to_n4": [1, 2, 5, 19, 167],
    "rooted_active_all_counts_n0_to_n4": [1, 1, 5, 109, 32297],
    "models_of_ternary_conflict_family": 0,
    "labelled_posets_on_3_events": 19,
    "binary_conflict_relations_on_3_events": 8,
    "elementary_rule_count": 256,
    "reflection_symmetric_rule_count": 64,
    "complement_equivariant_rule_count": 16,
    "additive_rule_count": 8,
    "affine_rule_count": 16,
    "C6_to_C3_is_covering": True,
    "C8_to_C4_is_covering": True,
    "crown_4_covered_by_8_is_causal_fibration": True,
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _compare(checks, name, actual, expected):
    checks.append({
        "check": name,
        "actual": actual,
        "expected": expected,
        "passed": actual == expected,
    })


def _wave3_r8_crosscheck(facts, checks):
    r8_path = Path(__file__).resolve().parent.parent.parent / "wave3" / "R8_independent" / "results.json"
    if not r8_path.exists():
        return {"available": False, "path": str(r8_path), "checks_total": 0, "checks_passed": 0}
    r8 = _load(r8_path)
    cfg = r8["configuration_families"]
    _compare(checks, "r8.rooted_family_totals", facts["rooted_totals"],
             cfg["rooted_family_totals_n0_to_n4"])
    _compare(checks, "r8.rooted_hereditary_counts", facts["rooted_hereditary"],
             cfg["rooted_hereditary_counts_n0_to_n4"])
    _compare(checks, "r8.rooted_active_all_counts", facts["rooted_active_all"],
             cfg["rooted_active_all_counts_n0_to_n4"])
    for key in ("forcing_algorithms_agree", "preorders", "partial_order_quotients",
                "all_configurations_lower_sets", "quotient_size_distribution",
                "local_order_algorithms_agree", "local_order_restricted_quotient_is_poset",
                "global_forcing_implies_local", "global_equals_intersection_local",
                "families_with_some_local_non_global_order"):
        _compare(checks, f"r8.forcing_n3.{key}", facts["forcing_n3"][key],
                 cfg["forcing_n3"][key])
    for key in ("forcing_algorithms_agree", "preorders", "quotient_size_distribution"):
        _compare(checks, f"r8.forcing_n4.{key}", facts["forcing_n4"][key],
                 cfg["forcing_n4"][key])
    # benchmark closure/prime/forcing profiles
    for name in ("disjunctive_cause_3", "ternary_conflict_3",
                 "rensinck_example19_3", "unstable_disjunctive_3"):
        ours = facts["benchmarks"][name]
        theirs = r8["benchmarks"][name]
        for key in ("closure", "minimal_forbidden_masks", "hereditary_closure_masks",
                    "minimal_forbidden_masks_hereditary_closure",
                    "conflict_order_rho_hereditary_closure",
                    "prime_multiplicity_beta", "forcing",
                    "forcing_quotient_classes",
                    "local_order_nonreflexive_pairs_by_config"):
            if key == "closure":
                for ck in ("s2_closed", "coherent", "t_bullet_closed"):
                    _compare(checks, f"r8.bench.{name}.closure.{ck}",
                             ours["closure"][ck], theirs["closure"][ck])
            else:
                _compare(checks, f"r8.bench.{name}.{key}", ours[key], theirs[key])
        for e in ("0", "1", "2"):
            _compare(checks, f"r8.bench.{name}.least_primes.{e}",
                     ours["least_primes"][e],
                     theirs["least_primes"][e]["primes"])
    cs = r8["conflict_model_search"]
    _compare(checks, "r8.conflict_search.posets",
             facts["conflict_search"]["labelled_posets_on_3_events"],
             cs["labelled_posets_on_3_events"])
    _compare(checks, "r8.conflict_search.conflicts",
             facts["conflict_search"]["binary_conflict_relations_on_3_events"],
             cs["binary_conflict_relations_on_3_events"])
    _compare(checks, "r8.conflict_search.models",
             facts["conflict_search"]["models_of_ternary_conflict_family"],
             cs["models_of_ternary_conflict_family"])
    # contextual sections
    ctx = facts["contextual"]
    r8ctx = r8["contextual_sections"]
    _compare(checks, "r8.ctx.parity.sections",
             ctx["parity_triangle"]["global_section_count_join_dp"],
             r8ctx["parity_triangle"]["global_section_count_bruteforce"])
    _compare(checks, "r8.ctx.parity.core",
             ctx["parity_triangle"]["minimal_unsat_core_size"],
             r8ctx["parity_triangle"]["minimal_unsat_core_size"])
    _compare(checks, "r8.ctx.parity.proper_subsets",
             ctx["parity_triangle"]["proper_context_subsets_satisfiable"],
             r8ctx["parity_triangle"]["proper_context_subsets_satisfiable"])
    _compare(checks, "r8.ctx.parity.gf2_rank",
             [ctx["parity_triangle"]["linear_gf2_diagnostic"]["coefficient_rank"],
              ctx["parity_triangle"]["linear_gf2_diagnostic"]["augmented_rank"]],
             [r8ctx["parity_triangle"]["linear_gf2_relaxation"]["coefficient_rank"],
              r8ctx["parity_triangle"]["linear_gf2_relaxation"]["augmented_rank"]])
    _compare(checks, "r8.ctx.pr.sections",
             ctx["pr_box"]["global_section_count_join_dp"],
             r8ctx["pr_box"]["global_section_count_bruteforce"])
    _compare(checks, "r8.ctx.pr.gf2_rank",
             [ctx["pr_box"]["linear_gf2_diagnostic"]["coefficient_rank"],
              ctx["pr_box"]["linear_gf2_diagnostic"]["augmented_rank"]],
             [r8ctx["pr_box"]["linear_gf2_relaxation"]["coefficient_rank"],
              r8ctx["pr_box"]["linear_gf2_relaxation"]["augmented_rank"]])
    _compare(checks, "r8.ctx.control.sections",
             ctx["control_independent_bits"]["global_section_count_join_dp"],
             r8ctx["control_independent_bits"]["global_section_count_bruteforce"])
    # covering views and maps
    cov = facts["covering"]
    r8cov = r8["covering_views"]
    for depth in range(7):
        _compare(checks, f"r8.covering.classes_by_depth.{depth}",
                 cov["classes_by_depth"][str(depth)],
                 r8cov["classes_by_depth"][str(depth)])
    _compare(checks, "r8.covering.C6_to_C3",
             [cov["covering_C6_to_C3"]["is_covering"],
              cov["covering_C6_to_C3"]["fiber_sizes"]],
             [r8cov["covering_C6_to_C3"]["is_covering"],
              r8cov["covering_C6_to_C3"]["fiber_sizes"]])
    _compare(checks, "r8.covering.C8_to_C4",
             [cov["covering_C8_to_C4"]["is_covering"],
              cov["covering_C8_to_C4"]["fiber_sizes"]],
             [r8cov["covering_C8_to_C4"]["is_covering"],
              r8cov["covering_C8_to_C4"]["fiber_sizes"]])
    # finite-state start cycles
    finite = r8["finite_state"]
    for name, row in facts["uniform"]["start_cycles"].items():
        _compare(checks, f"r8.finite_state.{name}",
                 [row["preperiod"], row["period"]],
                 finite[name]["start_brent"])
    # interface/horizon bounds
    gen = r8["generativity"]
    b = {f"q{x['q']}_m{x['m']}": x["type_count_bound"]
         for x in facts["uniform"]["bounded_interface_type_bounds"]}
    _compare(checks, "r8.generativity.q2_m1", b["q2_m1"],
             gen["bounded_interface_type_bounds"]["q2_m1"]["type_bound"])
    _compare(checks, "r8.generativity.q2_m2", b["q2_m2"],
             gen["bounded_interface_type_bounds"]["q2_m2"]["type_bound"])
    _compare(checks, "r8.generativity.q3_m1", b["q3_m1"],
             gen["bounded_interface_type_bounds"]["q3_m1"]["type_bound"])
    _compare(checks, "r8.generativity.horizon.events",
             [h["max_supported_events"] for h in facts["uniform"]["finite_causal_horizon_bounds_k2"]],
             [h["max_supported_events"] for h in gen["finite_causal_horizon_bounds_k2"]])
    _compare(checks, "r8.generativity.horizon.subsets",
             [h["max_support_subsets"] for h in facts["uniform"]["finite_causal_horizon_bounds_k2"]],
             [h["max_support_subsets"] for h in gen["finite_causal_horizon_bounds_k2"]])
    passed = sum(1 for c in checks if c["passed"])
    return {
        "available": True,
        "path": str(r8_path),
        "sha256": sha256_file(r8_path),
        "checks_total": len(checks),
        "checks_passed": passed,
        "all_ok": passed == len(checks),
    }


def _walk_known(obj, path, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{path}.{k}" if path else k
            if k in WAVE4_KNOWN_VALUES and not isinstance(v, (dict, list)):
                out.append((p, v, WAVE4_KNOWN_VALUES[k], v == WAVE4_KNOWN_VALUES[k]))
            elif k in WAVE4_KNOWN_VALUES and isinstance(v, list):
                out.append((p, v, WAVE4_KNOWN_VALUES[k], v == WAVE4_KNOWN_VALUES[k]))
            _walk_known(v, p, out)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _walk_known(v, f"{path}[{i}]", out)


def _specific_wave4_checks(lane_name, res: Path, facts, out_checks):
    """Targeted recomputation against known Wave-4 sibling finite facts."""
    try:
        data = _load(res)
    except Exception:
        return 0
    before = len(out_checks)
    ctx = facts["contextual"]
    if lane_name == "R1_contextual_boundary":
        summary = data.get("summary", {})
        _compare(out_checks, "wave4.R1.parity_global_sections",
                 ctx["parity_triangle"]["global_section_count_join_dp"],
                 summary.get("classical_global_section_counts", {}).get("parity_triangle"))
        _compare(out_checks, "wave4.R1.parity_minimal_arity",
                 ctx["parity_triangle"]["minimal_unsat_core_size"],
                 summary.get("minimal_obstruction_arities", {}).get("parity_triangle"))
    elif lane_name == "R2_replication":
        r8 = data.get("R8", {})
        fn3 = r8.get("forcing_n3", {})
        _compare(out_checks, "wave4.R2.forcing_n3.quotient_distribution",
                 facts["forcing_n3"]["quotient_size_distribution"],
                 fn3.get("quotient_size_distribution"))
        _compare(out_checks, "wave4.R2.forcing_n3.lower_sets",
                 facts["forcing_n3"]["all_configurations_lower_sets"],
                 fn3.get("configurations_lower_sets_count"))
        _compare(out_checks, "wave4.R2.forcing_n3.local_non_global",
                 facts["forcing_n3"]["families_with_some_local_non_global_order"],
                 fn3.get("families_with_local_non_global_order"))
    elif lane_name == "R8_factorization":
        rows = { (row["n"], row["arity_bound_A"]): row
                 for row in data.get("factorization_invariants", {}).get("rows", []) }
        for key, ours in facts["factorization"]["parity_interface_table"].items():
            row = rows.get((ours["n"], ours["arity_bound"]))
            if row is None:
                continue
            _compare(out_checks, f"wave4.R8.{key}.ord", ours["ord"], row["ord_min"])
            _compare(out_checks, f"wave4.R8.{key}.beta", ours["beta"], row["beta_min"])
        sc = data.get("factorization_invariants", {}).get("single_corner_E5", {})
        a1 = sc.get("A1_two_component", {})
        a2 = sc.get("A2_one_block", {})
        ours_sc = facts["factorization"]["single_corner_relation"]
        _compare(out_checks, "wave4.R8.E5_corner.A1.ord",
                 ours_sc["E5_corner_A1"]["ord"], a1.get("ord"))
        _compare(out_checks, "wave4.R8.E5_corner.A1.join_loss",
                 facts["factorization"]["corner_E5_join_loss"], a1.get("join_loss"))
        _compare(out_checks, "wave4.R8.E5_corner.A2.ord",
                 ours_sc["E5_corner_A2"]["ord"], a2.get("ord"))
        _compare(out_checks, "wave4.R8.E5_corner.A2.join_loss", 0, a2.get("join_loss"))
        cd = data.get("conflict_order_prime_multiplicity", {}).get("parity_E3", {})
        ld = facts["factorization"]["literal_configuration_dictionary"]
        _compare(out_checks, "wave4.R8.parity_E3.rho",
                 ld["conflict_order_rho"], cd.get("conflict_order_rho"))
        _compare(out_checks, "wave4.R8.parity_E3.all_prime_one",
                 ld["prime_multiplicity_all_one"], cd.get("all_prime_multiplicity_1"))
        _compare(out_checks, "wave4.R8.parity_E3.n_events",
                 ld["literal_count"], cd.get("n_events"))
        _compare(out_checks, "wave4.R8.parity_E3.n_faces",
                 ld["configuration_count"], cd.get("n_faces"))
    return len(out_checks) - before


def _wave4_sibling_crosscheck(lane_dir: Path, facts):
    parent = lane_dir.parent
    discovered = []
    all_checks = []
    for sub in sorted(parent.iterdir()):
        if not sub.is_dir() or sub.name == lane_dir.name:
            continue
        res = sub / "results.json"
        if not res.exists():
            continue
        entry = {
            "lane": sub.name,
            "path": str(res),
            "sha256": sha256_file(res),
            "size_bytes": res.stat().st_size,
        }
        try:
            data = _load(res)
        except Exception as exc:  # malformed sibling is recorded, not edited
            entry["parse_error"] = str(exc)
            discovered.append(entry)
            continue
        found = []
        _walk_known(data, "", found)
        found_dicts = [
            {"check": p, "actual": v, "expected": e, "passed": ok}
            for (p, v, e, ok) in found
        ]
        entry["matched_known_keys"] = found_dicts
        entry["matched_count"] = len(found_dicts)
        entry["agreed_count"] = sum(1 for x in found_dicts if x["passed"])
        all_checks.extend(found_dicts)
        specific_before = len(all_checks)
        entry["specific_targeted_checks"] = _specific_wave4_checks(
            sub.name, res, facts, all_checks)
        entry["specific_checks_agreed"] = sum(
            1 for c in all_checks[specific_before:] if c["passed"])
        discovered.append(entry)
    mismatches = [{"check": c["check"], "actual": c["actual"],
                   "expected": c["expected"]}
                  for c in all_checks if not c["passed"]]
    return {
        "wave4_results_discovered": discovered,
        "wave4_sibling_checks": len(all_checks),
        "wave4_sibling_checks_agreed": len(all_checks) - len(mismatches),
        "wave4_sibling_mismatches": mismatches,
        "all_ok": not mismatches,
    }


def crosscheck_all(lane_dir: Path, facts):
    wave3_checks = []
    wave3 = _wave3_r8_crosscheck(facts, wave3_checks)
    wave4 = _wave4_sibling_crosscheck(lane_dir, facts)
    all_ok = bool(wave3.get("available") and wave3.get("all_ok")
                  and wave4["all_ok"])
    return {
        "all_targeted_checks_ok": all_ok,
        "wave3_r8": wave3,
        "wave3_r8_check_details": wave3_checks,
        "wave4_siblings_discovered": wave4["wave4_results_discovered"],
        "wave4_sibling_checks": wave4["wave4_sibling_checks"],
        "wave4_sibling_checks_agreed": wave4["wave4_sibling_checks_agreed"],
        "wave4_sibling_mismatches": wave4["wave4_sibling_mismatches"],
        "note": "cross-checks inspect only declared JSON fields of sibling lanes; "
                "they do not audit prose, code, or preregistration of those lanes",
    }
