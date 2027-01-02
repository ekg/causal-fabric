"""Run the R10 independent Wave-4 oracle and write results.json.

Usage: python3 -m experiments.computation_as_spacetime.wave4.R10_independent.run_all
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

from . import core, crosscheck

LANE_DIR = Path(__file__).resolve().parent
RESULTS_PATH = LANE_DIR / "results.json"
COMMAND = "python3 -m experiments.computation_as_spacetime.wave4.R10_independent.run_all"


BENCHMARK_FAMILIES = {
    "empty_1": (1, [0]),
    "chain_3_downsets": (3, [0, 1, 3, 7]),
    "diamond_downsets_4": (4, [0, 1, 3, 5, 7, 15]),
    "two_plus_two_downsets_4": (4, [0, 1, 3, 4, 12]),
    "disjunctive_cause_3": (3, [0, 1, 2, 5, 6]),
    "unstable_disjunctive_3": (3, [0, 1, 2, 3, 5, 6, 7]),
    "ternary_conflict_3": (3, [0, 1, 2, 3, 4, 5, 6]),
    "rensinck_example19_3": (3, [0, 1, 2, 3, 5, 6]),
}


def build_configuration_section():
    rooted_totals = []
    hereditary_counts = []
    active_counts = []
    for n in range(0, 5):
        total = hered = active = 0
        for masks in core.enumerate_rooted_families(n):
            total += 1
            if core.is_hereditary_dp(masks, n):
                hered += 1
            if core.all_events_active(masks, n):
                active += 1
        rooted_totals.append(total)
        hereditary_counts.append(hered)
        active_counts.append(active)

    # Exhaustive n=3 forcing, quotient and local-order checks.
    n = 3
    forcing_agree = preorders = partial_quotients = lower_sets = 0
    local_direct_past_agree = local_is_poset = 0
    global_implies_local = global_eq_intersection = 0
    families_local_differs = 0
    quotient_sizes = Counter()
    family_count = 0
    for masks in core.enumerate_rooted_families(n):
        family_count += 1
        rel = core.forcing_counterexample_scan(masks, n)
        rel2 = core.forcing_implication_bits(masks, n)
        if rel == rel2:
            forcing_agree += 1
        if core.is_preorder(rel, n):
            preorders += 1
        classes, qrel = core.forcing_quotient(rel, n)
        quotient_sizes[len(classes)] += 1
        if core.is_partial_order(qrel, len(classes)):
            partial_quotients += 1
        if core.configurations_are_lower_sets(masks, n, rel):
            lower_sets += 1
        past = core.complete_past_dp(masks, n)
        direct_by_config = {x: core.local_order_direct(masks, n, x) for x in masks}
        local_ok = all(core.local_order_via_past(masks, n, x, past) == direct_by_config[x]
                       for x in masks)
        if local_ok:
            local_direct_past_agree += 1
        # restricted local order is a preorder on x; its quotient on
        # co-occurring events is a partial order (identifying coincident events).
        poset_ok = True
        for x in masks:
            lrel = direct_by_config[x]
            elems = core.bits_of(x)
            # reflexive + transitive on x
            if any(not lrel[e][e] for e in elems):
                poset_ok = False
            for a in elems:
                for b in elems:
                    if not lrel[a][b]:
                        continue
                    for c in elems:
                        if lrel[b][c] and not lrel[a][c]:
                            poset_ok = False
            # quotient restricted to the co-occurring events in x
            used_local = set()
            local_classes = []
            for e in elems:
                if e in used_local:
                    continue
                cl = [d for d in elems if lrel[e][d] and lrel[d][e]]
                used_local |= set(cl)
                local_classes.append(cl)
            qrel = [[lrel[ca[0]][cb[0]] for cb in local_classes]
                    for ca in local_classes]
            if not core.is_partial_order(qrel, len(local_classes)):
                poset_ok = False
        if poset_ok:
            local_is_poset += 1
        g_imp_l = g_eq_int = True
        differs = False
        for e in range(n):
            for d in range(n):
                if d == e:
                    continue
                all_local = all(direct_by_config[x][d][e]
                                for x in masks if (x >> e) & 1)
                if rel[d][e] and not all_local:
                    g_imp_l = False
                if all_local != rel[d][e]:
                    g_eq_int = False
                if any(direct_by_config[x][d][e] and not rel[d][e]
                       for x in masks if (x >> e) & 1):
                    differs = True
        if g_imp_l:
            global_implies_local += 1
        if g_eq_int:
            global_eq_intersection += 1
        if differs:
            families_local_differs += 1

    n4_agree = n4_pre = 0
    n4_quotients = Counter()
    for masks in core.enumerate_rooted_families(4):
        rel = core.forcing_counterexample_scan(masks, 4)
        if rel == core.forcing_implication_bits(masks, 4):
            n4_agree += 1
        if core.is_preorder(rel, 4):
            n4_pre += 1
        classes, _q = core.forcing_quotient(rel, 4)
        n4_quotients[len(classes)] += 1

    return {
        "rooted_family_totals_n0_to_n4": rooted_totals,
        "rooted_hereditary_counts_n0_to_n4": hereditary_counts,
        "rooted_active_all_counts_n0_to_n4": active_counts,
        "forcing_n3": {
            "family_count": family_count,
            "forcing_algorithms_agree": forcing_agree,
            "preorders": preorders,
            "partial_order_quotients": partial_quotients,
            "all_configurations_lower_sets": lower_sets,
            "quotient_size_distribution": {str(k): v for k, v in sorted(quotient_sizes.items())},
            "local_order_algorithms_agree": local_direct_past_agree,
            "local_order_restricted_quotient_is_poset": local_is_poset,
            "global_forcing_implies_local": global_implies_local,
            "global_equals_intersection_local": global_eq_intersection,
            "families_with_some_local_non_global_order": families_local_differs,
        },
        "forcing_n4": {
            "family_count": 32768,
            "forcing_algorithms_agree": n4_agree,
            "preorders": n4_pre,
            "quotient_size_distribution": {str(k): v for k, v in sorted(n4_quotients.items())},
        },
    }


def build_benchmark_section():
    out = {}
    for name, (n, masks) in BENCHMARK_FAMILIES.items():
        rel = core.forcing_counterexample_scan(masks, n)
        past = core.complete_past_dp(masks, n)
        local = {}
        for x in masks:
            lp = core.local_order_via_past(masks, n, x, past)
            local[str(x)] = [[d, e] for e in range(n) for d in range(n)
                             if d != e and (x >> e) & 1 and lp[d][e]]
        classes, qrel = core.forcing_quotient(rel, n)
        profile = core.closure_profile(masks, n)
        mf = core.minimal_forbidden_dp(masks, n)
        hclosure = core.hereditary_closure(masks, n)
        mf_h = core.minimal_forbidden_dp(hclosure, n)
        beta, primes = core.prime_multiplicity(masks, n)
        out[name] = {
            "n": n,
            "masks": masks,
            "hereditary": core.is_hereditary_dp(masks, n),
            "forcing": [[e, f] for e in range(n) for f in range(n)
                        if e != f and rel[e][f]],
            "forcing_quotient_classes": [sorted(c) for c in classes],
            "local_order_nonreflexive_pairs_by_config": local,
            "closure": profile,
            "minimal_forbidden_masks": mf,
            "minimal_forbidden_sizes": [core.bitcount(f) for f in mf],
            "hereditary_closure_masks": hclosure,
            "minimal_forbidden_masks_hereditary_closure": mf_h,
            "conflict_order_rho_hereditary_closure": max(
                (core.bitcount(f) for f in mf_h), default=0),
            "prime_multiplicity_beta": {str(k): v for k, v in sorted(beta.items())},
            "least_primes": {str(k): primes[k] for k in sorted(primes)},
        }
    return out


def build_conflict_model_search():
    target = frozenset([0, 1, 2, 3, 4, 5, 6])
    posets = core.strict_posets_on_three()
    pairs = [(0, 1), (0, 2), (1, 2)]
    conflict_relations = []
    for bits in range(1 << 3):
        conf = [pairs[i] for i in range(3) if (bits >> i) & 1]
        conflict_relations.append(conf)
    models = 0
    tested = 0
    for poset in posets:
        for conf in conflict_relations:
            tested += 1
            fam = core.conflict_family_from_poset_conflict(poset, conf, n=3)
            if fam == target:
                models += 1
    return {
        "labelled_posets_on_3_events": len(posets),
        "binary_conflict_relations_on_3_events": len(conflict_relations),
        "model_pairs_tested": tested,
        "models_of_ternary_conflict_family": models,
    }


def build_uniform_rule_section():
    rule_props = Counter()
    for rule in range(256):
        rule_props["total"] += 1
        if core.reflection_symmetric(rule):
            rule_props["reflection_symmetric"] += 1
        if core.complement_equivariant(rule):
            rule_props["complement_equivariant"] += 1
        if core.is_additive_rule(rule):
            rule_props["additive"] += 1
        if core.is_affine_rule(rule):
            rule_props["affine"] += 1
    ring_stats = []
    for n in (3, 4, 5, 6):
        descriptors = set()
        bijective = 0
        max_cycles = 0
        for rule in range(256):
            tm = core.ring_transition(rule, n)
            if len(set(tm)) == len(tm):
                bijective += 1
            descriptors.add(core.orbit_descriptor(tm))
            max_cycles = max(max_cycles, core.functional_graph_decomposition(tm)["cycle_count"])
        ring_stats.append({
            "n": n,
            "elementary_rules": 256,
            "bijective_rules": bijective,
            "distinct_orbit_descriptors": len(descriptors),
            "max_cycle_count": max_cycles,
            "distinct_descriptor_bound_lt_rules": len(descriptors) < 256,
        })
    specs = [
        ("rule90_n5_seed1", 90, 5, 1),
        ("rule90_n6_seed1", 90, 6, 1),
        ("rule90_n7_seed1", 90, 7, 1),
        ("rule110_n5_seed1", 110, 5, 1),
        ("rule110_n6_seed1", 110, 6, 1),
        ("rule110_n5_allones", 110, 5, 31),
    ]
    starts = {}
    for name, rule, n, start in specs:
        tm = core.ring_transition(rule, n)
        mu, lam = core.start_preperiod_period(lambda s, tm=tm: tm[s], start)
        dec = core.functional_graph_decomposition(tm)
        starts[name] = {
            "start_state": start,
            "preperiod": mu,
            "period": lam,
            "distance_agrees_with_decomposition": dec["dist"][start] == mu,
            "cycle_length_agrees_with_decomposition": dec["cycle_len"][start] == lam,
        }
    rot_tm = [((s << 1) & 31) | (s >> 4) for s in range(32)]
    shift_tm = [s >> 1 for s in range(32)]
    for name, tm, start in (("rotation_left_5", rot_tm, 1),
                            ("zero_fill_shift_5", shift_tm, 31)):
        mu, lam = core.start_preperiod_period(lambda s, tm=tm: tm[s], start)
        dec = core.functional_graph_decomposition(tm)
        starts[name] = {
            "start_state": start,
            "preperiod": mu,
            "period": lam,
            "distance_agrees_with_decomposition": dec["dist"][start] == mu,
            "cycle_length_agrees_with_decomposition": dec["cycle_len"][start] == lam,
        }
    bounds = [core.bounded_interface_type_bounds(q, m)
              for q, m in ((2, 1), (2, 2), (3, 1))]
    horizon = core.finite_causal_horizon(2, 4)
    return {
        "elementary_rule_properties": {k: rule_props[k] for k in
                                       ("total", "reflection_symmetric",
                                        "complement_equivariant", "additive", "affine")},
        "ring_statistics": ring_stats,
        "start_cycles": starts,
        "bounded_interface_type_bounds": bounds,
        "finite_causal_horizon_bounds_k2": horizon,
    }


def build_contextual_section():
    models = {
        "parity_triangle": core.parity_triangle_model(),
        "pr_box": core.pr_box_model(),
        "control_independent_bits": core.independent_bits_model(),
        "process_cycle": core.process_cycle_model(),
    }
    out = {}
    for name, model in models.items():
        join_count = core.join_sections(model)
        enum_count, _sections = core.join_sections_enumerate(model)
        overlap_ok, overlap_detail = core.overlap_marginals(model)
        entry = {
            "variable_count": len(model["variables"]),
            "context_count": len(model["contexts"]),
            "local_supports_nonempty": core.local_supports_nonempty(model),
            "overlap_marginals_equal": overlap_ok,
            "overlap_detail": overlap_detail,
            "global_section_count_join_dp": join_count,
            "global_section_count_enumeration": enum_count,
            "algorithms_agree": join_count == enum_count,
            "linear_gf2_diagnostic": core.parity_linear_diagnostic(model),
        }
        if name in ("parity_triangle", "process_cycle"):
            names = list(model["contexts"])
            drop_counts = {}
            for drop in range(len(names)):
                sub = {
                    "variables": model["variables"],
                    "contexts": {c: model["contexts"][c] for i, c in enumerate(names)
                                 if i != drop},
                }
                drop_counts[str(drop)] = core.join_sections(sub)
            entry["minimal_unsat_core_size"] = len(names)
            entry["section_counts_with_one_context_removed"] = drop_counts
            entry["proper_context_subsets_satisfiable"] = all(
                v > 0 for v in drop_counts.values())
        out[name] = entry
    return out


def build_repair_section():
    return {
        "record_table_r1_to_r6": core.repair_record_table(6),
        "min_record_bits_for_stages_1_to_12": {
            str(stages): core.min_record_bits(stages) for stages in range(1, 13)
        },
        "repetition_code_{0^n,1^n}_erasure_tests": [
            core.repetition_projection_injectivity(n, k)
            for n in range(1, 7) for k in range(0, n + 1)
        ],
        "repetition_bound": "exact_restorable iff n-k >= 1 (for k<=n); k=n fails",
    }


def build_covering_section():
    graphs = {
        "C3": core.cycle_graph(3),
        "C4": core.cycle_graph(4),
        "C6": core.cycle_graph(6),
        "C8": core.cycle_graph(8),
        "K4": core.complete_graph(4),
        "K33": core.complete_bipartite(3, 3),
        "P4": core.path_graph(4),
        "P6": core.path_graph(6),
    }
    max_depth = 6
    classes_by_depth = {}
    sigs_by_depth = {}
    for depth in range(max_depth + 1):
        sigs = {}
        for name, adj in graphs.items():
            sigs[name] = sorted({core.rooted_view_tuple(adj, v, depth) for v in adj})
        sigs_by_depth[str(depth)] = sigs
        groups = {}
        for name, s in sigs.items():
            key = json.dumps(s, sort_keys=True)
            groups.setdefault(key, []).append(name)
        classes_by_depth[str(depth)] = sorted(sorted(v) for v in groups.values())
    depth6_hashes = {
        name: hashlib.sha256(json.dumps(s, sort_keys=True).encode("utf-8")).hexdigest()
        for name, s in sorted(sigs_by_depth["6"].items())
    }
    # iterative integer-colour refinement compared with recursive tuples
    def root_colour(adj, v, depth):
        if depth == 0:
            return len(adj[v])
        colors = core.directed_arc_colors(adj, depth - 1)
        return (len(adj[v]),) + tuple(sorted(colors[(v, u)] for u in adj[v]))

    arc_agree = True
    for name, adj in graphs.items():
        for a in adj:
            for b in adj:
                if (core.rooted_view_tuple(adj, a, 6)
                        == core.rooted_view_tuple(adj, b, 6)) != (
                        root_colour(adj, a, 6) == root_colour(adj, b, 6)):
                    arc_agree = False
    cover_c6_c3 = core.covering_map_check(
        graphs["C6"], graphs["C3"], {i: i % 3 for i in range(6)})
    cover_c8_c4 = core.covering_map_check(
        graphs["C8"], graphs["C4"], {i: i % 4 for i in range(8)})
    crown = core.crown_cover_pair()
    crown_check = core.causal_fibration_check(
        crown["P_elements"], crown["P_order"],
        crown["B_elements"], crown["B_order"], crown["map"])
    return {
        "graph_names": sorted(graphs),
        "classes_by_depth": classes_by_depth,
        "recursive_equals_arc_refinement_depths_0_to_6": arc_agree,
        "depth6_signature_sha256": depth6_hashes,
        "covering_C6_to_C3": cover_c6_c3,
        "covering_C8_to_C4": cover_c8_c4,
        "crown_4_covered_by_8": crown_check,
        "crown_map": crown["map"],
    }


def build_factorization_section():
    interface_table = {}
    for n in (3, 4, 5, 6):
        rel = core.parity_relation(n)
        for A in (1, 2, 3):
            if A > n:
                continue
            inv = core.interface_class_invariants(rel, n, A, n)
            exp_m = (n + A - 1) // A
            interface_table[f"E{n}_A{A}"] = {
                "n": n,
                "arity_bound": A,
                "block_bound": n,
                "ord": inv["ord"],
                "beta": inv["beta"],
                "expected_ord": exp_m,
                "expected_beta": 2 ** (exp_m - 1),
                "matches_theorem_A": (inv["ord"] == exp_m
                                      and inv["beta"] == 2 ** (exp_m - 1)),
                "partition_witness_count": inv["witness_count"],
                "all_certificates_sound": inv["all_certificates_sound"],
            }
    single_corner = {}
    E5 = core.single_corner_relation()
    for A in (1, 2):
        inv = core.interface_class_invariants(E5, 2, A, 2)
        single_corner[f"E5_corner_A{A}"] = {
            "ord": inv["ord"], "beta": inv["beta"],
            "partition_witness_count": inv["witness_count"],
            "all_certificates_sound": inv["all_certificates_sound"],
        }
    J1_E5 = {(1, 1), (1, 2), (2, 1), (2, 2)}
    corner_join_loss = len(J1_E5 - E5)
    return {
        "parity_interface_table": interface_table,
        "corner_E5_join_loss": corner_join_loss,
        "single_corner_relation": single_corner,
        "join_loss_witness": core.join_loss_witness(),
        "literal_configuration_dictionary": core.parity_literal_configuration_dictionary(),
    }


def build_results():
    config = build_configuration_section()
    benchmarks = build_benchmark_section()
    conflict_search = build_conflict_model_search()
    uniform = build_uniform_rule_section()
    contextual = build_contextual_section()
    repair = build_repair_section()
    covering = build_covering_section()
    factorization = build_factorization_section()

    facts = {
        "rooted_totals": config["rooted_family_totals_n0_to_n4"],
        "rooted_hereditary": config["rooted_hereditary_counts_n0_to_n4"],
        "rooted_active_all": config["rooted_active_all_counts_n0_to_n4"],
        "forcing_n3": config["forcing_n3"],
        "forcing_n4": config["forcing_n4"],
        "benchmarks": benchmarks,
        "conflict_search": conflict_search,
        "uniform": uniform,
        "contextual": contextual,
        "repair": repair,
        "covering": covering,
        "factorization": factorization,
    }
    cross = crosscheck.crosscheck_all(LANE_DIR, facts)

    checks = []

    def add(cid, statement, ok, detail):
        checks.append({"id": cid, "statement": statement,
                       "status": "passed" if ok else "failed", "detail": detail})

    f3 = config["forcing_n3"]
    f4 = config["forcing_n4"]
    add("R10-C1",
        "rooted family enumeration n=0..4 matches 1,2,8,128,32768; hereditary counts 1,2,5,19,167; active-all 1,1,5,109,32297",
        config["rooted_family_totals_n0_to_n4"] == [1, 2, 8, 128, 32768]
        and config["rooted_hereditary_counts_n0_to_n4"] == [1, 2, 5, 19, 167]
        and config["rooted_active_all_counts_n0_to_n4"] == [1, 1, 5, 109, 32297],
        {"hereditary": config["rooted_hereditary_counts_n0_to_n4"]})
    add("R10-C2",
        "forcing scan vs implication-bits agree on all 128 families (n=3) and 32768 (n=4); forcing quotients are partial orders; configurations are lower sets",
        f3["forcing_algorithms_agree"] == 128 and f3["preorders"] == 128
        and f3["partial_order_quotients"] == 128 and f3["all_configurations_lower_sets"] == 128
        and f4["forcing_algorithms_agree"] == 32768 and f4["preorders"] == 32768,
        {"n3_quotients": f3["quotient_size_distribution"],
         "n4_quotients": f4["quotient_size_distribution"]})
    add("R10-C3",
        "configuration-local order computed via complete pasts equals direct local-order scan on every n=3 family; 38/128 families have a local order not globally forced",
        f3["local_order_algorithms_agree"] == 128
        and f3["local_order_restricted_quotient_is_poset"] == 128
        and f3["global_forcing_implies_local"] == 128
        and f3["global_equals_intersection_local"] == 128
        and f3["families_with_some_local_non_global_order"] == 38,
        {"families_with_some_local_non_global_order":
         f3["families_with_some_local_non_global_order"]})
    t = benchmarks["ternary_conflict_3"]
    r = benchmarks["rensinck_example19_3"]
    u = benchmarks["unstable_disjunctive_3"]
    add("R10-C4",
        "closure profiles and complete-prime DP reproduce ternary conflict (S2 and coherence fail), Rensink (S2 fails; literal minimal forbidden {c}, hereditary {a,b,c}), and unstable disjunctive (T_bullet fails; beta(c)=3)",
        (not t["closure"]["s2_closed"]) and (not t["closure"]["coherent"])
        and t["closure"]["t_bullet_closed"]
        and (not r["closure"]["s2_closed"]) and r["closure"]["coherent"]
        and r["closure"]["t_bullet_closed"]
        and r["minimal_forbidden_masks"] == [4]
        and r["minimal_forbidden_masks_hereditary_closure"] == [7]
        and r["prime_multiplicity_beta"] == {"0": 1, "1": 1, "2": 2}
        and (not u["closure"]["t_bullet_closed"])
        and u["prime_multiplicity_beta"] == {"0": 1, "1": 1, "2": 3},
        {"ternary": t["closure"], "rensinck_beta": r["prime_multiplicity_beta"],
         "unstable_beta": u["prime_multiplicity_beta"]})
    add("R10-C5",
        "exhaustive strict-poset + binary-conflict search (19 posets x 8 conflict relations) has 0 models of the ternary-conflict family",
        conflict_search["labelled_posets_on_3_events"] == 19
        and conflict_search["binary_conflict_relations_on_3_events"] == 8
        and conflict_search["models_of_ternary_conflict_family"] == 0,
        conflict_search)
    add("R10-C6",
        "uniform-rule enumeration: exactly 256 elementary rules; 64 reflection-symmetric, 16 complement-equivariant, 8 additive, 16 affine; orbit-descriptor classification via functional-graph decomposition",
        uniform["elementary_rule_properties"] == {
            "total": 256, "reflection_symmetric": 64,
            "complement_equivariant": 16, "additive": 8, "affine": 16}
        and all(row["distinct_orbit_descriptors"] < 256
                for row in uniform["ring_statistics"]),
        {"rule_properties": uniform["elementary_rule_properties"],
         "ring_stats": uniform["ring_statistics"]})
    expected_starts = {
        "rule90_n5_seed1": (1, 3), "rule90_n6_seed1": (1, 2),
        "rule90_n7_seed1": (1, 7), "rule110_n5_seed1": (5, 1),
        "rule110_n6_seed1": (2, 9), "rule110_n5_allones": (1, 1),
        "rotation_left_5": (0, 5), "zero_fill_shift_5": (5, 1),
    }
    starts_ok = all(
        (v["preperiod"], v["period"]) == expected_starts[k]
        and v["distance_agrees_with_decomposition"]
        and v["cycle_length_agrees_with_decomposition"]
        for k, v in uniform["start_cycles"].items())
    add("R10-C7",
        "functional-graph decomposition reproduces all eight known start cycles (Rule 90/110, rotation, zero-fill shift)",
        starts_ok, {k: [v["preperiod"], v["period"]]
                    for k, v in uniform["start_cycles"].items()})
    add("R10-C8",
        "finite-interface type bounds ((q,m)=(2,1)->512, (2,2)->2^49, (3,1)->65536) and finite causal-horizon counts 1,3,7,15,31",
        [(b["N_m"], b["type_count_bound"]) for b in uniform["bounded_interface_type_bounds"]]
        == [(3, 512), (7, 2 ** 49), (4, 65536)]
        and [h["max_supported_events"] for h in uniform["finite_causal_horizon_bounds_k2"]]
        == [1, 3, 7, 15, 31]
        and [h["max_support_subsets"] for h in uniform["finite_causal_horizon_bounds_k2"]]
        == [2, 8, 128, 32768, 2147483648],
        {"bounds": [(b["N_m"], b["type_count_bound"])
                    for b in uniform["bounded_interface_type_bounds"]]})
    p = contextual["parity_triangle"]
    pr = contextual["pr_box"]
    cyc = contextual["process_cycle"]
    ctrl = contextual["control_independent_bits"]
    add("R10-C9",
        "relational-join and explicit-enumeration agree: parity triangle and PR box have 0 global sections, control has 4; all local supports nonempty and overlap marginals equal; parity triangle and process cycle are minimal 3-context unsat cores",
        p["global_section_count_join_dp"] == 0
        and pr["global_section_count_join_dp"] == 0
        and ctrl["global_section_count_join_dp"] == 4
        and cyc["global_section_count_join_dp"] == 0
        and all(m["algorithms_agree"] for m in contextual.values())
        and all(m["local_supports_nonempty"] and m["overlap_marginals_equal"]
                for m in contextual.values())
        and p["minimal_unsat_core_size"] == 3
        and p["proper_context_subsets_satisfiable"]
        and cyc["minimal_unsat_core_size"] == 3
        and cyc["proper_context_subsets_satisfiable"]
        and p["linear_gf2_diagnostic"]["coefficient_rank"] == 2
        and p["linear_gf2_diagnostic"]["augmented_rank"] == 3
        and pr["linear_gf2_diagnostic"]["coefficient_rank"] == 3
        and pr["linear_gf2_diagnostic"]["augmented_rank"] == 4,
        {"parity": p["global_section_count_join_dp"],
         "pr": pr["global_section_count_join_dp"],
         "control": ctrl["global_section_count_join_dp"],
         "process_cycle": cyc["global_section_count_join_dp"]})
    rows = repair["record_table_r1_to_r6"]
    add("R10-C10",
        "exact-restoration record bound: r bits support at most 2^r-1 chain stages; injective record maps vanish one beyond; repetition code {0^n,1^n} restorable under any k erasures iff n-k>=1",
        all(row["max_n_with_n_le_2_pow_r_minus_1"] == 2 ** row["r"] - 1
            and row["injective_record_maps_at_max_n"] > 0
            and row["injective_record_maps_one_beyond"] == 0
            for row in rows)
        and all(row["exact_restorable"] == (row["k"] < row["n"] and row["k"] <= row["n"])
                for row in repair["repetition_code_{0^n,1^n}_erasure_tests"]),
        {"max_n_r1_to_r6": [row["max_n_with_n_le_2_pow_r_minus_1"] for row in rows]})
    graphs_equal_depths = all(
        ["C3", "C4", "C6", "C8"] in covering["classes_by_depth"][str(d)]
        and ["K33", "K4"] in covering["classes_by_depth"][str(d)]
        for d in range(7))
    add("R10-C11",
        "recursive rooted-view tuples and iterative integer arc refinement agree through depth 6; C3,C4,C6,C8 and K4,K33 share view classes; C6->C3 and C8->C4 are 2-fold coverings; 4-crown is covered by the 8-element causal-fibration cover with matching rooted pasts",
        covering["recursive_equals_arc_refinement_depths_0_to_6"]
        and graphs_equal_depths
        and covering["covering_C6_to_C3"]["is_covering"]
        and covering["covering_C8_to_C4"]["is_covering"]
        and covering["covering_C6_to_C3"]["fiber_sizes"] == [2, 2, 2]
        and covering["covering_C8_to_C4"]["fiber_sizes"] == [2, 2, 2, 2]
        and covering["crown_4_covered_by_8"]["is_causal_fibration"]
        and covering["crown_4_covered_by_8"]["rooted_past_views_match"]
        and covering["crown_4_covered_by_8"]["fiber_sizes"] == [2, 2, 2, 2],
        {"classes_by_depth": covering["classes_by_depth"]})
    fac_ok = all(row["matches_theorem_A"] and row["all_certificates_sound"]
                 for row in factorization["parity_interface_table"].values())
    single = factorization["single_corner_relation"]
    add("R10-C12",
        "parity interface invariants ord=ceil(n/A), beta=2^(ceil(n/A)-1) verified for n=3..6, A=1..3 by partition enumeration plus disjoint-box/exact-cover certificates; single-corner E5 changes (ord,beta) from (2,2) at A=1 to (1,1) at A=2",
        fac_ok
        and single["E5_corner_A1"]["ord"] == 2 and single["E5_corner_A1"]["beta"] == 2
        and single["E5_corner_A2"]["ord"] == 1 and single["E5_corner_A2"]["beta"] == 1
        and single["E5_corner_A1"]["all_certificates_sound"]
        and single["E5_corner_A2"]["all_certificates_sound"],
        {"rows": len(factorization["parity_interface_table"]),
         "single_corner": single})
    jl = factorization["join_loss_witness"]
    ld = factorization["literal_configuration_dictionary"]
    add("R10-C13",
        "join-loss support-multiplicity identity holds on the (3,3) incidence (L1=1, violation only at (2,2)); dictionary separates join loss L1=4, conflict order rho=3, and prime multiplicity 1 on parity E3",
        jl["L1_identity_holds"] and jl["L1_equals_one"]
        and jl["L1_and_L2_violated_at_2_2"]
        and ld["join_loss_L1"] == 4
        and ld["conflict_order_rho"] == 3
        and ld["prime_multiplicity_all_one"]
        and ld["minimal_forbidden_size_distribution"] == [[2, 3], [3, 4]],
        {"join_loss": jl["direct_sum_L1"], "dictionary": ld})
    add("R10-C14",
        "targeted cross-checks against available sibling JSONs (Wave-3 R8 baseline and any discovered Wave-4 results.json) all pass",
        cross["all_targeted_checks_ok"],
        {"wave3_r8_checks": cross["wave3_r8"]["checks_passed"],
         "wave3_r8_checks_total": cross["wave3_r8"]["checks_total"],
         "wave4_siblings_discovered": cross["wave4_siblings_discovered"],
         "wave4_sibling_checks": cross["wave4_sibling_checks"]})

    result = {
        "lane": "wave4/R10_independent",
        "program": "computation_as_spacetime",
        "wave": 4,
        "command": COMMAND,
        "schema_version": "r10-wave4-1",
        "stdlib_only": True,
        "configuration_families": config,
        "benchmarks": benchmarks,
        "conflict_model_search": conflict_search,
        "uniform_rule_generativity": uniform,
        "contextual_sections": contextual,
        "repair_bounds": repair,
        "covering_views": covering,
        "factorization_invariants": factorization,
        "crosscheck": cross,
        "theorem_checks": checks,
        "summary": {
            "all_checks_passed": all(c["status"] == "passed" for c in checks),
            "check_count": len(checks),
            "checks_passed": sum(1 for c in checks if c["status"] == "passed"),
            "benchmark_family_count": len(benchmarks),
            "contextual_model_count": len(contextual),
            "covering_graph_count": len(covering["graph_names"]),
            "uniform_rule_count": uniform["elementary_rule_properties"]["total"],
            "wave4_siblings_checked": cross["wave4_siblings_discovered"],
        },
    }
    return result


def main():
    result = build_results()
    text = json.dumps(result, sort_keys=True, indent=2) + "\n"
    RESULTS_PATH.write_text(text, encoding="utf-8")
    print(f"wrote {RESULTS_PATH}")
    print(json.dumps(result["summary"], sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
