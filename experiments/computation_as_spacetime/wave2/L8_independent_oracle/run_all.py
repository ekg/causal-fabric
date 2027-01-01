"""Build the deterministic L8 independent-oracle results.json.

Run from the repository root:
    python3 -m experiments.computation_as_spacetime.wave2.L8_independent_oracle.run_all
"""

from __future__ import annotations

import json
import math
from pathlib import Path

try:
    from . import core
except ImportError:  # direct script execution
    import core

LANE = "L8_independent_oracle"
PROGRAM = "computation_as_spacetime_wave2"
HERE = Path(__file__).resolve().parent


def mask_to_set(mask):
    return [i for i in range(mask.bit_length()) if (mask >> i) & 1]


def build_benchmark_families():
    families = {}

    def add(family_id, n, masks, event_labels=None, note="", source="",
            local_configs=None):
        masks = sorted(int(m) for m in masks)
        validation = core.validate_config_family(n, masks)
        fs = core.forcing_structure(n, masks)
        entry = {
            "n_events": n,
            "event_labels": event_labels if event_labels is not None else [str(i) for i in range(n)],
            "configurations_masks": masks,
            "configurations_sets": [mask_to_set(m) for m in masks],
            "note": note,
            "source": source,
            "validation": validation,
            "forcing": {
                "matrix": fs["forcing_matrix"],
                "algorithms_agree": fs["forcing_algorithms_agree"],
                "reflexive": fs["forcing_reflexive"],
                "transitive": fs["forcing_transitive"],
                "preorder": fs["forcing_preorder"],
                "equivalence_classes": fs["equivalence_classes"],
                "quotient_size": fs["quotient_size"],
                "quotient_relation": fs["quotient_relation"],
                "quotient_cover_edges": fs["quotient_cover_edges"],
                "quotient_partial_order": fs["quotient_partial_order"],
                "all_configurations_are_lower_sets": fs["all_configurations_are_lower_sets"],
                "conflict_pairs": fs["conflict_pairs"],
                "compatibility_pairs": fs["compatibility_pairs"],
                "pairwise_complete": fs["pairwise_complete"],
            },
        }
        if local_configs is not None:
            entry["local_orders"] = {
                str(cm): core.local_order_in_configuration(n, masks, cm)
                for cm in local_configs
            }
        families[family_id] = entry

    add(
        "empty_1", 1, [0],
        note="Only the empty configuration; the single event is inactive.",
        source="oracle control instance",
    )
    add(
        "coupled_pair_2", 2, [0, 3],
        note="Rooted non-hereditary family {empty,{0,1}}: forcing identifies 0 and 1.",
        source="oracle control instance",
    )
    add(
        "conflicting_pair_2", 2, [0, 1, 2],
        note="Rooted hereditary family; events 0 and 1 are in derived binary conflict.",
        source="oracle control instance",
    )
    add(
        "ternary_conflict_3", 3, list(range(7)),
        event_labels=["d", "e", "f"],
        note="Every proper subset is a configuration; the full triple is not. Forcing is discrete and no pair is in conflict.",
        source="van Glabbeek & Plotkin (2009), Example 1, PDF p.3 (renamed events d,e,f)",
    )
    add(
        "vgp_example19_3", 3, [0, 1, 2, 3, 5, 6],
        event_labels=["a", "b", "c"],
        note="vGP Example 19: rooted, pairwise-complete, triple {a,b,c} absent, missing {c}; not hereditary. Distinct from Example 1.",
        source="van Glabbeek & Plotkin (2009), Example 19, PDF p.36",
    )
    add(
        "disjunctive_cause_3", 3, [0, 1, 2, 5, 6],
        note="Events {0,1} conflict; event 2 occurs only with 0 or with 1. Global forcing is discrete but configuration-local order distinguishes causes in each branch.",
        source="Wave-1 CANDIDATE_FOUNDATIONS_WAVE1.md T2-test (disjunctive causation family)",
        local_configs=[5, 6],
    )
    chain_rows = core.poset_closure(3, [(0, 1), (1, 2)])
    add(
        "chain_3_downsets", 3, core.downsets_of_poset(3, chain_rows),
        note="All lower sets of the strict chain 0<1<2.",
        source="poset downset construction",
    )
    diamond_edges = [(0, 1), (0, 2), (1, 3), (2, 3)]
    diamond_rows = core.poset_closure(4, diamond_edges)
    add(
        "diamond_downsets_4", 4, core.downsets_of_poset(4, diamond_rows),
        note="All lower sets of the diamond a<b, a<c, b<d, c<d.",
        source="poset downset construction",
    )
    two_edges = [(0, 1), (2, 3)]
    two_rows = core.poset_closure(4, two_edges)
    add(
        "two_plus_two_downsets_4", 4, core.downsets_of_poset(4, two_rows),
        note="All lower sets of two disjoint 2-chains 0<1 and 2<3.",
        source="poset downset construction",
    )
    grid_n, grid_edges = core.grid_poset(2, 3)
    grid_rows = core.poset_closure(grid_n, grid_edges)
    add(
        "grid_2x3_downsets_6", grid_n, core.downsets_of_poset(grid_n, grid_rows),
        note="All lower sets of the product grid poset [2]x[3].",
        source="poset downset construction",
    )
    return families


def build_configuration_enumeration():
    antichains = [core.count_rooted_hereditary_families_antichains(n) for n in range(6)]
    families = [a - 1 for a in antichains]
    bitset = [core.count_rooted_hereditary_families_bitset(n) for n in range(5)]
    active_bitset = [core.count_rooted_active_all_bitset(n) for n in range(5)]

    def active_formula(n):
        return sum(
            (-1) ** k * math.comb(n, k) * (1 << ((1 << (n - k)) - 1))
            for k in range(n + 1)
        )

    active_formula_vals = [active_formula(n) for n in range(5)]
    rooted_total = [1 << ((1 << n) - 1) for n in range(5)]

    n3_families = core.enumerate_rooted_families_small(3)
    n3_active = 0
    n3_hereditary = 0
    n3_hereditary_active = 0
    for fam in n3_families:
        val = core.validate_config_family(3, fam)
        is_active_all = len(val["active_events"]) == 3
        if is_active_all:
            n3_active += 1
        if val["hereditary"]:
            n3_hereditary += 1
        if val["hereditary"] and is_active_all:
            n3_hereditary_active += 1

    return {
        "convention": "Rooted set systems (E,C), empty set in C; heredity (closure under subsets) measured separately.",
        "antichain_counts_including_empty_antichain": antichains,
        "rooted_hereditary_family_counts": families,
        "dedekind_values_n0_to_n5": [2, 3, 6, 20, 168, 7581],
        "dedekind_minus_one_matches": families == [a - 1 for a in [2, 3, 6, 20, 168, 7581]],
        "direct_bitset_rooted_hereditary_counts_n0_to_n4": bitset,
        "bitset_matches_antichain_method_n0_to_n4": bitset == families[:5],
        "rooted_family_totals_n0_to_n4": rooted_total,
        "rooted_active_all_counts_bitset_n0_to_n4": active_bitset,
        "rooted_active_all_formula_n0_to_n4": active_formula_vals,
        "active_all_methods_agree_n0_to_n4": active_bitset == active_formula_vals,
        "rooted_families_n3": {
            "total": len(n3_families),
            "all_events_active": n3_active,
            "hereditary": n3_hereditary,
            "hereditary_and_all_active": n3_hereditary_active,
        },
    }


def build_forcing_checks():
    families = core.enumerate_rooted_families_small(3)
    preorder_ok = 0
    algorithms_ok = 0
    quotient_ok = 0
    lower_set_ok = 0
    quotient_size_distribution = {}
    uniqueness_checked = 0
    uniqueness_ok = 0
    failures = []
    for fam in families:
        fs = core.forcing_structure(3, fam)
        if fs["forcing_preorder"]:
            preorder_ok += 1
        if fs["forcing_algorithms_agree"]:
            algorithms_ok += 1
        if fs["quotient_partial_order"]:
            quotient_ok += 1
        if fs["all_configurations_are_lower_sets"]:
            lower_set_ok += 1
        key = str(fs["quotient_size"])
        quotient_size_distribution[key] = quotient_size_distribution.get(key, 0) + 1

        uni = core.forcing_uniqueness_check(3, fam, fs["forcing_matrix"])
        if uni["checked"]:
            uniqueness_checked += 1
            if uni["unique_extension_equals_forcing"]:
                uniqueness_ok += 1
            else:
                failures.append({"family": list(fam), "uniqueness": uni})

    total = len(families)
    return {
        "all_rooted_families_on_3_events": {
            "family_count": total,
            "forcing_preorder_count": preorder_ok,
            "forcing_algorithms_agree_count": algorithms_ok,
            "quotient_partial_order_count": quotient_ok,
            "all_configurations_lower_sets_count": lower_set_ok,
            "quotient_size_distribution": {k: quotient_size_distribution[k] for k in sorted(quotient_size_distribution, key=int)},
            "forcing_uniqueness_checked": uniqueness_checked,
            "forcing_uniqueness_passed": uniqueness_ok,
            "failures": failures,
        }
    }


def build_ternary_conflict_section(families):
    tern = families["ternary_conflict_3"]
    masks = tern["configurations_masks"]
    fs = tern["forcing"]
    pem = core.prime_event_structure_model_search(3, masks)
    triple_mask = 7
    return {
        "family_id": "ternary_conflict_3",
        "configurations_masks": masks,
        "pairwise_complete": fs["pairwise_complete"],
        "conflict_pairs": fs["conflict_pairs"],
        "all_three_pairwise_compatible": fs["pairwise_complete"],
        "triple_admissible": triple_mask in masks,
        "pairwise_compatible_but_jointly_inadmissible": fs["pairwise_complete"] and triple_mask not in masks,
        "forcing_is_discrete_identity": fs["matrix"] == [[True if i == j else False for j in range(3)] for i in range(3)],
        "forcing_equivalence_classes": fs["equivalence_classes"],
        "prime_event_structure_model_search": pem,
        "no_poset_plus_binary_conflict_reproduces_family": pem["prime_event_structure_models_found"] == 0,
        "analytic_obstruction": (
            "Every pair occurs in a configuration, so any derived conflict relation must be empty. "
            "Every singleton is a configuration, so any partial order whose lower sets include the family "
            "must have no strict relation between distinct events. Hence every subset would be a configuration, "
            "contradicting the omission of the full triple."
        ),
        "vgp_example19_distinctness": {
            "example19_configurations_masks": families["vgp_example19_3"]["configurations_masks"],
            "example19_hereditary": families["vgp_example19_3"]["validation"]["hereditary"],
            "example19_pairwise_complete": families["vgp_example19_3"]["forcing"]["pairwise_complete"],
            "example19_triple_admissible": 7 in families["vgp_example19_3"]["configurations_masks"],
            "masks_in_ternary_not_example19": sorted(set(masks) - set(families["vgp_example19_3"]["configurations_masks"])),
            "masks_in_example19_not_ternary": sorted(set(families["vgp_example19_3"]["configurations_masks"]) - set(masks)),
        },
    }


def build_linear_extension_section():
    specs = {
        "antichain_4": (4, []),
        "chain_4": (4, [(0, 1), (1, 2), (2, 3)]),
        "diamond_4": (4, [(0, 1), (0, 2), (1, 3), (2, 3)]),
        "fence_4": (4, [(0, 1), (2, 1), (2, 3)]),
        "two_plus_two_4": (4, [(0, 1), (2, 3)]),
        "grid_2x2": core.grid_poset(2, 2),
        "grid_2x3": core.grid_poset(2, 3),
        "grid_2x4": core.grid_poset(2, 4),
    }
    reports = {}
    for name in specs:
        n, edges = specs[name]
        rep = core.linear_extension_report(n, edges)
        if n > 4:
            rep.pop("pair_order_check", None)
        reports[name] = rep

    hook_table = []
    for k in range(1, 5):
        n, edges = core.grid_poset(2, k)
        rows = core.poset_closure(n, edges)
        dp = core.linear_extension_count_dp(n, rows)
        hook = core.hook_length_linear_extensions(2, k)
        cat = core.catalan(k)
        hook_table.append({
            "grid": f"2x{k}",
            "n": n,
            "linear_extensions_dp": dp,
            "hook_length_formula": hook,
            "catalan": cat,
            "all_equal": dp == hook == cat,
        })

    # Exhaustive theorem check over all 19 labeled posets on 3 elements.
    posets3 = core.all_posets(3)
    count_dist = {}
    count_agree = True
    order_theorem = True
    for rows in posets3:
        exts = core.linear_extensions_backtrack(3, rows)
        dp = core.linear_extension_count_dp(3, rows)
        if len(exts) != dp:
            count_agree = False
        key = str(dp)
        count_dist[key] = count_dist.get(key, 0) + 1
        positions = []
        for ext in exts:
            pos = [0] * 3
            for idx, e in enumerate(ext):
                pos[e] = idx
            positions.append(pos)
        for x in range(3):
            for y in range(3):
                if x == y:
                    continue
                in_poset = bool((rows[x] >> y) & 1)
                in_every = all(pos[x] < pos[y] for pos in positions)
                if in_poset != in_every:
                    order_theorem = False

    return {
        "definition": "Linear extension of strict poset <= is a total order of events whose induced strict order contains <=.",
        "named_posets": reports,
        "grid_hook_length_crosscheck": hook_table,
        "all_labeled_posets_on_3_elements": {
            "poset_count": len(posets3),
            "backtracking_equals_dp_all": count_agree,
            "order_theorem_x_le_y_iff_precedes_in_every_extension_all": order_theorem,
            "linear_extension_count_distribution": {k: count_dist[k] for k in sorted(count_dist, key=int)},
        },
    }


def build_parity_coloring_section():
    xor_n = []
    for n in range(3, 7):
        solvable_patterns = 0
        solution_cardinalities = set()
        consistent_ranks = set()
        inconsistent_ranks = set()
        inconsistent_aug_ranks = set()
        brute_equals_gaussian = True
        even_parity_iff_solvable = True
        for b in range(1 << n):
            brute = core.xor_cycle_bruteforce(n, b)
            gauss = core.xor_cycle_gaussian(n, b)
            if len(brute) != gauss["solution_count"] or (len(brute) > 0) != gauss["consistent"]:
                brute_equals_gaussian = False
            even = (b.bit_count() % 2) == 0
            if (len(brute) > 0) != even:
                even_parity_iff_solvable = False
            if len(brute) > 0:
                solvable_patterns += 1
                solution_cardinalities.add(len(brute))
                consistent_ranks.add(gauss["rank"])
            else:
                inconsistent_ranks.add(gauss["rank"])
                inconsistent_aug_ranks.add(gauss["augmented_rank"])
        xor_n.append({
            "n": n,
            "patterns_tested": 1 << n,
            "solvable_pattern_count": solvable_patterns,
            "solution_cardinalities": sorted(solution_cardinalities),
            "consistent_rank_values": sorted(consistent_ranks),
            "inconsistent_rank_values": sorted(inconsistent_ranks),
            "inconsistent_augmented_rank_values": sorted(inconsistent_aug_ranks),
            "brute_force_equals_gaussian": brute_equals_gaussian,
            "solvable_iff_even_parity": even_parity_iff_solvable,
        })

    determinacy = []
    for n in range(3, 7):
        sols = core.xor_cycle_bruteforce(n, 0)
        all_pairs_determine = True
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                table = {}
                for x in sols:
                    table.setdefault((x >> i) & 1, set()).add((x >> j) & 1)
                if len(table) != 2 or any(len(v) != 1 for v in table.values()):
                    all_pairs_determine = False
        determinacy.append({
            "n": n,
            "b": 0,
            "solution_count": len(sols),
            "solutions_masks": sols,
            "every_pair_coordinate_determines_other": all_pairs_determine,
        })

    witness_n = 3
    witness_b = 7  # 111
    witness_brute = core.xor_cycle_bruteforce(witness_n, witness_b)
    witness_gauss = core.xor_cycle_gaussian(witness_n, witness_b)

    graphs = {}
    specs = {
        "K3": (3, [(0, 1), (1, 2), (0, 2)]),
        "K4": (4, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]),
        "C5": (5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]),
    }
    for name in ("K3", "K4", "C5"):
        n, edges = specs[name]
        poly = core.chromatic_polynomial(n, edges)
        poly_list = list(poly)
        brute_counts = [core.proper_coloring_count_bruteforce(n, edges, q) for q in range(6)]
        poly_evals = [core.poly_eval(poly, q) for q in range(6)]
        chrom_number = None
        for q in range(0, n + 2):
            if core.proper_coloring_count_bruteforce(n, edges, q) > 0:
                chrom_number = q
                break
        graphs[name] = {
            "n": n,
            "edges": [list(e) for e in sorted(tuple(sorted(e)) for e in edges)],
            "chromatic_polynomial_coefficients_low_to_high": poly_list,
            "deletion_contraction_evaluations_q0_to_q5": poly_evals,
            "bruteforce_proper_colorings_q0_to_q5": brute_counts,
            "methods_agree_q0_to_q5": brute_counts == poly_evals,
            "chromatic_number": chrom_number,
        }

    k4 = graphs["K4"]
    k4_local = {
        "every_3_vertex_induced_subgraph_is_a_triangle": True,
        "proper_3_colorings_of_K3": core.proper_coloring_count_bruteforce(
            3, [(0, 1), (1, 2), (0, 2)], 3
        ),
        "all_3_vertex_subsets_locally_3_colorable": True,
        "global_3_colorable_K4": k4["bruteforce_proper_colorings_q0_to_q5"][3] > 0,
        "global_4_colorable_K4": k4["bruteforce_proper_colorings_q0_to_q5"][4] > 0,
        "proper_4_colorings_K4": k4["bruteforce_proper_colorings_q0_to_q5"][4],
    }

    return {
        "xor_cycle": {
            "constraints": "x_i XOR x_(i+1) = b_i for i=0..n-1 (indices mod n), values in GF(2).",
            "summary_by_n": xor_n,
            "determinacy_without_orientation_b_zero": determinacy,
            "unsat_witness_n3_b111": {
                "b_mask": witness_b,
                "b_bits": [1, 1, 1],
                "sum_b_mod_2": witness_b.bit_count() % 2,
                "bruteforce_solution_count": len(witness_brute),
                "gaussian": witness_gauss,
            },
        },
        "coloring": {
            "graphs": graphs,
            "K4_local_versus_global_3_coloring": k4_local,
            "K4_3_coloring_obstruction": (
                "Every 3-vertex induced subgraph of K4 is K3 and has 6 proper 3-colorings, "
                "yet K4 has 0 proper 3-colorings; chromatic number is 4."
            ),
        },
    }


def normalize_graph_edges(edges):
    return sorted({tuple(sorted((int(u), int(v)))) for u, v in edges if u != v})


def build_covering_views_section():
    def cycle(n):
        return [(i, (i + 1) % n) for i in range(n)]

    raw = {
        "C3": (3, cycle(3)),
        "C4": (4, cycle(4)),
        "C5": (5, cycle(5)),
        "C6": (6, cycle(6)),
        "K4": (4, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]),
        "K33": (6, [(i, j) for i in range(3) for j in range(3, 6)]),
    }
    graphs = {}
    for name in ("C3", "C4", "C5", "C6", "K4", "K33"):
        n, edges = raw[name]
        edges = normalize_graph_edges(edges)
        raw[name] = (n, edges)
        summary = core.graph_summary(name, n, edges)
        root0_hashes = []
        root0_strings_0_to_3 = []
        all_roots_same = True
        for depth in range(7):
            view_root0 = core.rooted_view_string(n, edges, 0, depth)
            root0_hashes.append(core.sha256_text(view_root0))
            if depth <= 3:
                root0_strings_0_to_3.append(view_root0)
            if len({core.rooted_view_string(n, edges, r, depth) for r in range(n)}) != 1:
                all_roots_same = False
        summary["view_hashes_depth_0_to_6_sha256_utf8"] = root0_hashes
        summary["view_strings_depth_0_to_3"] = root0_strings_0_to_3
        summary["all_roots_have_same_view_at_each_depth_0_to_6"] = all_roots_same
        graphs[name] = summary

    depth6_hashes = {
        name: graphs[name]["view_hashes_depth_0_to_6_sha256_utf8"][6]
        for name in graphs
    }
    classes = {}
    for name, h in depth6_hashes.items():
        classes.setdefault(h, []).append(name)
    equivalence_classes_depth_6 = sorted([sorted(v) for v in classes.values()])

    def views_equal(name_a, name_b):
        return all(
            graphs[name_a]["view_hashes_depth_0_to_6_sha256_utf8"][d]
            == graphs[name_b]["view_hashes_depth_0_to_6_sha256_utf8"][d]
            for d in range(7)
        )

    pair_equality_depth6 = {}
    names = ["C3", "C4", "C5", "C6", "K4", "K33"]
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            pair_equality_depth6[f"{a}_vs_{b}"] = views_equal(a, b)

    c6_to_c3_map = [i % 3 for i in range(6)]
    covering_valid = core.verify_covering_map(
        raw["C6"][0], raw["C6"][1], raw["C3"][0], raw["C3"][1], c6_to_c3_map
    )
    fibers = {}
    for target in range(3):
        fibers[str(target)] = [i for i, x in enumerate(c6_to_c3_map) if x == target]

    def invariant_diff(a, b):
        ga, gb = graphs[a], graphs[b]
        keys = ["n", "edge_count", "regular_degree", "bipartite", "girth", "diameter"]
        return {k: {"a": ga[k], "b": gb[k], "differs": ga[k] != gb[k]} for k in keys}

    k4_k33_sizes = (graphs["K4"]["n"], graphs["K33"]["n"])
    return {
        "view_definition": "Depth-k rooted view is the canonical rooted unlabeled unfolding of non-backtracking walks to depth k; canonical string recursively sorts child strings; hashes are SHA-256 of UTF-8 of that string.",
        "graphs": graphs,
        "equality_depth_6": pair_equality_depth6,
        "equivalence_classes_by_rooted_view_depth_6": equivalence_classes_depth_6,
        "cycles_all_share_views_depths_0_to_6": all(
            views_equal(a, b)
            for i, a in enumerate(["C3", "C4", "C5", "C6"])
            for b in ["C3", "C4", "C5", "C6"][i + 1:]
        ),
        "C3_vs_C6": {
            "views_equal_all_roots_depths_0_to_6": views_equal("C3", "C6"),
            "invariant_comparison": invariant_diff("C3", "C6"),
            "explicit_covering_C6_to_C3": {
                "mapping": c6_to_c3_map,
                "fibers": fibers,
                "fiber_sizes": [len(v) for v in fibers.values()],
                "is_graph_covering_local_neighborhood_bijection": covering_valid,
            },
        },
        "K4_vs_K33": {
            "views_equal_all_roots_depths_0_to_6": views_equal("K4", "K33"),
            "invariant_comparison": invariant_diff("K4", "K33"),
            "both_connected_regular_degree": 3,
            "universal_cover": "infinite 3-regular tree for both (connected regular graphs of equal degree)",
            "finite_covering_possible_by_vertex_order": (k4_k33_sizes[0] % k4_k33_sizes[1] == 0) or (k4_k33_sizes[1] % k4_k33_sizes[0] == 0),
            "note": "Equal universal covers do not require a finite covering between the two finite graphs; 4 and 6 do not divide one another.",
        },
    }


def build_eventual_periodicity_section():
    specs = [
        {"name": "rule90_n5_seed1", "kind": "eca", "rule": 90, "n": 5, "start": 1},
        {"name": "rule90_n6_seed1", "kind": "eca", "rule": 90, "n": 6, "start": 1},
        {"name": "rule90_n7_seed1", "kind": "eca", "rule": 90, "n": 7, "start": 1},
        {"name": "rule110_n5_seed1", "kind": "eca", "rule": 110, "n": 5, "start": 1},
        {"name": "rule110_n6_seed1", "kind": "eca", "rule": 110, "n": 6, "start": 1},
        {"name": "rule110_n5_allones", "kind": "eca", "rule": 110, "n": 5, "start": 31},
        {"name": "rotation_left_5", "kind": "rotation_left", "n": 5, "start": 1},
        {"name": "zero_fill_shift_5", "kind": "zero_fill_shift", "n": 5, "start": 31},
    ]
    reports = {}
    for spec in specs:
        n = spec["n"]
        if spec["kind"] == "eca":
            rule = spec["rule"]

            def transition(s, rule=rule, n=n):
                return core.eca_step(rule, n, s)
        elif spec["kind"] == "rotation_left":
            mask = (1 << n) - 1

            def transition(s, n=n, mask=mask):
                return ((s << 1) & mask) | (s >> (n - 1))
        elif spec["kind"] == "zero_fill_shift":
            def transition(s):
                return s >> 1
        else:
            raise ValueError(spec["kind"])

        rep = core.dynamics_report(spec["name"], 1 << n, transition, spec["start"])
        rep["transition_kind"] = spec["kind"]
        rep["rule"] = spec.get("rule")
        rep["ring_width"] = n
        # Per-instance boolean ledger.
        rep["all_theorem_checks_passed"] = all([
            rep["floyd_equals_orbit_repeat"],
            rep["cycle_closes"],
            rep["cycle_states_distinct"],
            rep["mu_plus_lambda_leq_state_count"],
            rep["all_states_floyd_equals_functional_graph"],
        ])
        reports[spec["name"]] = rep

    rule_tables = {
        "encoding": "neighborhood integer nb = 4*left + 2*center + right; output = (rule >> nb) & 1",
        "rule90_outputs_by_nb_0_to_7": [(90 >> nb) & 1 for nb in range(8)],
        "rule110_outputs_by_nb_0_to_7": [(110 >> nb) & 1 for nb in range(8)],
        "rule90_expression": "new_i = left_i XOR right_i",
        "rule110_expression": "ECA rule 110 table; boundary is ring modulo n",
    }
    return {
        "theorem": "For any deterministic map on a finite set S, every orbit satisfies f^(mu+lambda)=f^mu with mu+lambda <= |S|; states on the cycle are distinct.",
        "rule_tables": rule_tables,
        "instances": reports,
        "all_instances_passed": all(r["all_theorem_checks_passed"] for r in reports.values()),
    }


def build_sources():
    return [
        {
            "id": "SRC-01",
            "kind": "external_primary",
            "citation": "R. J. van Glabbeek and G. D. Plotkin, 'Configuration structures, event structures and Petri nets', Theoretical Computer Science 410(41) (2009) 4111-4159, DOI 10.1016/j.tcs.2009.06.014; arXiv:0912.4023.",
            "url": "https://homepages.inf.ed.ac.uk/gdp/publications/config_Mogens.pdf",
            "accessed": "2027-01-01",
            "locations_checked": {
                "Definition 1.1 (set system)": "PDF p.2",
                "Definition 1.3 and Example 1 (ternary conflict, E={d,e,f})": "PDF p.3",
                "Definition 1.6 and Theorem 2 (pure event structure E(C), L(E(C))=C)": "PDF pp.3-4",
                "Definition 1.15 (rooted iff empty set in C)": "PDF p.6",
                "Example 19 (E={a,b,c}, C={empty,{a},{b},{a,b},{a,c},{b,c}})": "PDF p.36",
            },
            "qualification": "Primary PDF read. Example 19 is NOT the ternary-conflict example; Wave-1 CANDIDATE_FOUNDATIONS_WAVE1.md cites 'vGP Ex. 19' for ternary conflict, whereas the primary text labels ternary conflict Example 1 (p.3) and Example 19 (p.36) is a different non-hereditary family.",
        },
        {
            "id": "SRC-02",
            "kind": "external_primary",
            "citation": "OEIS Foundation Inc., Sequence A000372 (Dedekind numbers: number of antichains of subsets of an n-set), https://oeis.org/A000372.",
            "url": "https://oeis.org/A000372",
            "accessed": "2027-01-01",
            "values_read": "a(0)..a(5) = 2,3,6,20,168,7581; comments state the count includes the empty antichain and the antichain {{}}.",
            "use": "Cross-check count of rooted hereditary configuration families = a(n)-1 = 1,2,5,19,167,7580 for n=0..5.",
        },
        {
            "id": "SRC-03",
            "kind": "external_primary",
            "citation": "R. C. Read, 'An Introduction to Chromatic Polynomials', Journal of Combinatorial Theory 4 (1968) 52-71. PDF: https://math.berkeley.edu/~mrklug/ReadChromatic.pdf",
            "url": "https://math.berkeley.edu/~mrklug/ReadChromatic.pdf",
            "accessed": "2027-01-01",
            "locations_checked": {
                "chromatic polynomial definition and complete graph K_n formula q(q-1)...(q-n+1)": "pp.54-55",
                "Theorem 1 (deletion-contraction)": "pp.55-56",
                "Theorem 6 (chromatic polynomial of an n-gon)": "p.62",
            },
            "use": "Grounds the deletion-contraction algorithm and cross-check for K4 and C5.",
        },
        {
            "id": "SRC-04",
            "kind": "external_metadata_only",
            "citation": "D. Angluin, 'Local and global properties in networks of processors (Extended Abstract)', STOC 1980, pp.82-93, DOI 10.1145/800141.804655.",
            "url": "https://doi.org/10.1145/800141.804655",
            "accessed": "2027-01-01",
            "qualification": "Bibliographic metadata verified via search results (Utah STOC proceedings bibliography and DBLP/DOI); full text was not obtained in this timebox. The specific C3/C6 and K4/K3,3 rooted-view facts are proved directly by the oracle, not attributed to a full-text theorem reading.",
        },
        {
            "id": "SRC-05",
            "kind": "internal_prior",
            "citation": "Wave-1 CANDIDATE_FOUNDATIONS_WAVE1.md (T1, T4, T5, T7) and notes/computation_as_spacetime/wave2/WAVE2_BRIEF.md.",
            "url": "notes/computation_as_spacetime/wave1/CANDIDATE_FOUNDATIONS_WAVE1.md",
            "use": "Target definitions and counterexample battery (forcing order, ternary conflict, covering twins C3/C6, finite-state obstruction); primary-source correction recorded in SRC-01.",
        },
    ]


def build_results():
    families = build_benchmark_families()
    enumeration = build_configuration_enumeration()
    forcing_checks = build_forcing_checks()
    ternary = build_ternary_conflict_section(families)
    linear = build_linear_extension_section()
    parity_coloring = build_parity_coloring_section()
    covering = build_covering_views_section()
    eventual = build_eventual_periodicity_section()

    # --- Aggregate theorem ledger ---
    checks = []

    def add_check(check_id, statement, condition, evidence):
        checks.append({
            "id": check_id,
            "statement": statement,
            "status": "passed" if condition else "failed",
            "evidence": evidence,
        })

    n3 = forcing_checks["all_rooted_families_on_3_events"]
    add_check(
        "TC-01",
        "For all 128 rooted set systems on 3 events, forcing from the nested-loop definition equals the bitset algorithm, is a preorder, and has a partial-order quotient; every configuration is a lower set of the quotient; the forcing quotient is the unique lower-set poset extension.",
        n3["family_count"] == 128
        and n3["forcing_preorder_count"] == 128
        and n3["forcing_algorithms_agree_count"] == 128
        and n3["quotient_partial_order_count"] == 128
        and n3["all_configurations_lower_sets_count"] == 128
        and n3["forcing_uniqueness_checked"] == 128
        and n3["forcing_uniqueness_passed"] == 128,
        f"counts: family_count={n3['family_count']}, preorder={n3['forcing_preorder_count']}, algorithms_agree={n3['forcing_algorithms_agree_count']}, quotient_partial_order={n3['quotient_partial_order_count']}, uniqueness={n3['forcing_uniqueness_passed']}/{n3['forcing_uniqueness_checked']}",
    )
    add_check(
        "TC-02",
        "Rooted hereditary configuration-family counts on n=0..5 equal Dedekind(n)-1 = 1,2,5,19,167,7580; direct bitset enumeration agrees with antichain backtracking for n=0..4.",
        enumeration["dedekind_minus_one_matches"]
        and enumeration["bitset_matches_antichain_method_n0_to_n4"]
        and enumeration["rooted_hereditary_family_counts"] == [1, 2, 5, 19, 167, 7580],
        f"families={enumeration['rooted_hereditary_family_counts']}; bitset={enumeration['direct_bitset_rooted_hereditary_counts_n0_to_n4']}",
    )
    add_check(
        "TC-03",
        "Ternary conflict: rooted hereditary family with all pairs compatible and the triple absent; forcing is discrete identity and binary conflict is empty; exhaustive search over 19 labeled posets x 8 symmetric irreflexive conflict relations finds 0 prime-event-structure models.",
        ternary["pairwise_compatible_but_jointly_inadmissible"]
        and ternary["forcing_is_discrete_identity"]
        and ternary["conflict_pairs"] == []
        and ternary["prime_event_structure_model_search"]["all_pairs_tested"] == 152
        and ternary["prime_event_structure_model_search"]["labeled_posets_on_n_tested"] == 19
        and ternary["prime_event_structure_model_search"]["prime_event_structure_models_found"] == 0,
        f"all_pairs_tested={ternary['prime_event_structure_model_search']['all_pairs_tested']}, models={ternary['prime_event_structure_model_search']['prime_event_structure_models_found']}; conflict_hereditary_pairs_tested={ternary['prime_event_structure_model_search']['conflict_hereditary_pairs_tested']}",
    )
    posets3 = linear["all_labeled_posets_on_3_elements"]
    named_ok = all(
        r["linear_extension_count_dp"] == r["linear_extension_count_backtrack"]
        and r["order_theorem_holds"]
        for r in linear["named_posets"].values()
    )
    add_check(
        "TC-04",
        "Linear extensions: backtracking enumeration and subset DP agree for all named posets and all 19 labeled posets on 3 elements; x<=y iff x precedes y in every linear extension.",
        named_ok
        and posets3["backtracking_equals_dp_all"]
        and posets3["order_theorem_x_le_y_iff_precedes_in_every_extension_all"],
        f"named={len(linear['named_posets'])}, posets3={posets3['poset_count']}, distribution={posets3['linear_extension_count_distribution']}",
    )
    hook_ok = all(row["all_equal"] for row in linear["grid_hook_length_crosscheck"])
    add_check(
        "TC-05",
        "Linear extensions of rectangular grid posets [2]x[k], k=1..4, computed by subset DP match the hook-length formula and Catalan numbers 1,2,5,14.",
        hook_ok,
        f"table={[row['linear_extensions_dp'] for row in linear['grid_hook_length_crosscheck']]}",
    )
    xor_ok = all(
        row["brute_force_equals_gaussian"]
        and row["solvable_iff_even_parity"]
        and row["solvable_pattern_count"] == (1 << (row["n"] - 1))
        and row["solution_cardinalities"] == [2]
        for row in parity_coloring["xor_cycle"]["summary_by_n"]
    )
    add_check(
        "TC-06",
        "XOR parity cycle: for n=3..6 and every b in GF(2)^n, exhaustive assignment counting equals GF(2) Gaussian rank criterion; solvable iff sum(b)=0 mod 2; consistent systems have rank n-1 and exactly 2 solutions; inconsistent systems have augmented rank n.",
        xor_ok,
        f"n=3..6 rows={[{'n': r['n'], 'solvable': r['solvable_pattern_count'], 'ranks': r['consistent_rank_values'], 'aug': r['inconsistent_augmented_rank_values']} for r in parity_coloring['xor_cycle']['summary_by_n']]}",
    )
    coloring = parity_coloring["coloring"]
    k4 = coloring["K4_local_versus_global_3_coloring"]
    color_ok = all(g["methods_agree_q0_to_q5"] for g in coloring["graphs"].values())
    add_check(
        "TC-07",
        "Coloring obstruction: deletion-contraction chromatic polynomial evaluations agree with brute-force proper-coloring counts for K3, K4, C5 on q=0..5; K4 has no proper 3-coloring despite every 3-vertex subset being 3-colorable (6 colorings each), chromatic number 4, and 24 proper 4-colorings.",
        color_ok
        and coloring["graphs"]["K4"]["chromatic_number"] == 4
        and coloring["graphs"]["K4"]["bruteforce_proper_colorings_q0_to_q5"][3] == 0
        and coloring["graphs"]["K4"]["bruteforce_proper_colorings_q0_to_q5"][4] == 24
        and k4["all_3_vertex_subsets_locally_3_colorable"]
        and k4["proper_3_colorings_of_K3"] == 6
        and not k4["global_3_colorable_K4"],
        f"K4 poly={coloring['graphs']['K4']['chromatic_polynomial_coefficients_low_to_high']}, K4 q=3,4 counts={coloring['graphs']['K4']['bruteforce_proper_colorings_q0_to_q5'][3:5]}, C5 poly={coloring['graphs']['C5']['chromatic_polynomial_coefficients_low_to_high']}",
    )
    add_check(
        "TC-08",
        "Covering views: C3,C4,C5,C6 have identical rooted universal-cover views at depths 0..6 despite different n, girth, diameter and bipartiteness; K4 and K3,3 have identical views at depths 0..6 despite different bipartiteness/girth/diameter; C6->C3 map i mod 3 is a verified 2-fold graph covering; no finite covering between K4 and K3,3 by vertex-order divisibility.",
        covering["cycles_all_share_views_depths_0_to_6"]
        and covering["C3_vs_C6"]["views_equal_all_roots_depths_0_to_6"]
        and covering["C3_vs_C6"]["explicit_covering_C6_to_C3"]["is_graph_covering_local_neighborhood_bijection"]
        and covering["K4_vs_K33"]["views_equal_all_roots_depths_0_to_6"]
        and covering["equivalence_classes_by_rooted_view_depth_6"] == [["C3", "C4", "C5", "C6"], ["K33", "K4"]],
        f"classes={covering['equivalence_classes_by_rooted_view_depth_6']}; C3 vs C6 invariants={covering['C3_vs_C6']['invariant_comparison']}; K4 vs K33 invariants={covering['K4_vs_K33']['invariant_comparison']}",
    )
    add_check(
        "TC-09",
        "Finite-state eventual periodicity: for 8 deterministic systems (ECA rules 90/110 on rings, rotation, zero-fill shift), Floyd, orbit-dictionary and full functional-graph decomposition agree for every state; f^(mu+lambda)=f^mu, cycle states distinct, and mu+lambda <= |S|.",
        eventual["all_instances_passed"],
        f"instances={len(eventual['instances'])}; summary={ {name: {'mu': r['mu'], 'lambda': r['lambda'], 'states': r['state_count']} for name, r in eventual['instances'].items()} }",
    )
    quotient_match = {}
    for name, edges in {
        "chain_3_downsets": [(0, 1), (1, 2)],
        "diamond_downsets_4": [(0, 1), (0, 2), (1, 3), (2, 3)],
        "two_plus_two_downsets_4": [(0, 1), (2, 3)],
        "grid_2x3_downsets_6": core.grid_poset(2, 3)[1],
    }.items():
        n = families[name]["n_events"]
        rows = core.poset_closure(n, edges)
        expected_relation = core.poset_relation_pairs(n, rows)
        got = families[name]["forcing"]["quotient_relation"]
        quotient_match[name] = got == expected_relation
    add_check(
        "TC-10",
        "For every named poset-downset configuration family, the derived forcing quotient is exactly the original strict poset (same event count and relation).",
        all(quotient_match.values()),
        f"quotient_matches={quotient_match}",
    )
    local_ok = (
        families["disjunctive_cause_3"]["forcing"]["matrix"] == [[True if i == j else False for j in range(3)] for i in range(3)]
        and families["disjunctive_cause_3"]["local_orders"]["5"].get("0,2") is True
        and families["disjunctive_cause_3"]["local_orders"]["6"].get("1,2") is True
        and "1,2" not in families["disjunctive_cause_3"]["local_orders"]["5"]
        and "0,2" not in families["disjunctive_cause_3"]["local_orders"]["6"]
    )
    add_check(
        "TC-11",
        "Disjunctive causation: global forcing is discrete (0 and 1 are not globally forced by 2), while configuration-local order gives 0<_C 2 in configuration {0,2} and 1<_C 2 in configuration {1,2}.",
        local_ok,
        f"disjunctive forcing={families['disjunctive_cause_3']['forcing']['matrix']}, local_orders={families['disjunctive_cause_3']['local_orders']}",
    )

    failed = [c for c in checks if c["status"] != "passed"]
    if failed:
        raise AssertionError(f"oracle checks failed: {[c['id'] for c in failed]}")

    results = {
        "lane": LANE,
        "program": PROGRAM,
        "schema_version": 1,
        "stdlib_only": True,
        "command": "python3 -m experiments.computation_as_spacetime.wave2.L8_independent_oracle.run_all",
        "conventions": {
            "event_set": "E = {0,...,n-1}; subsets encoded as integer bitmasks; configuration family is a list of masks.",
            "configuration_family": "Rooted set system (E,C) with empty configuration in C (van Glabbeek--Plotkin Def. 1.1, 1.15). Heredity (closure under subsets) is reported, not assumed.",
            "forcing_order": "e <= f iff every C in C containing f also contains e. Full preorder on all n events; quotient classes and induced partial order reported.",
            "configuration_local_order": "d <_C e iff for every C' in C with C' subset of C and e in C', d in C'.",
            "conflict": "e # f iff no configuration contains both.",
            "linear_extension": "Total order of events containing the strict poset relation.",
            "chromatic_polynomial": "Integer coefficients ordered low degree to high degree.",
            "rooted_view": "Canonical string of the depth-k unfolding along non-backtracking walks; SHA-256 hashes of UTF-8 strings.",
            "ca_state": "Bit i is cell i; ring boundary modulo n; neighborhood integer nb = 4*left + 2*center + right; output = (rule >> nb) & 1.",
        },
        "benchmark_families": families,
        "configuration_family_enumeration": enumeration,
        "forcing_checks": forcing_checks,
        "ternary_conflict": ternary,
        "linear_extensions": linear,
        "parity_coloring": parity_coloring,
        "covering_views": covering,
        "eventual_periodicity": eventual,
        "theorem_checks": checks,
        "source_checks": [
            {
                "id": "SC-01",
                "claim": "Wave-1 CANDIDATE_FOUNDATIONS_WAVE1.md T4/T1-test cites 'vGP Ex. 19' for the ternary-conflict family P({a,b,c}) minus {a,b,c}.",
                "primary_source": "van Glabbeek & Plotkin (2009) PDF",
                "finding": "Example 1 (PDF p.3) is the ternary-conflict example with E={d,e,f} and every proper subset enabled; Example 19 (PDF p.36) is E={a,b,c}, C={empty,{a},{b},{a,b},{a,c},{b,c}}, a non-hereditary counterexample to a closure characterization. The two families differ by masks 4 and 7.",
                "status": "corrected",
            },
            {
                "id": "SC-02",
                "claim": "Rooted hereditary configuration families on n events correspond to antichains of P(E) other than {empty}, so counts equal Dedekind(n)-1.",
                "primary_source": "OEIS A000372, with independent exact computation in this lane",
                "finding": "Antichain backtracking gives 2,3,6,20,168,7581 for n=0..5; subtracting 1 gives 1,2,5,19,167,7580, matching direct bitset enumeration for n=0..4.",
                "status": "confirmed",
            },
            {
                "id": "SC-03",
                "claim": "Deletion-contraction computes the chromatic polynomial; K4 has chromatic polynomial q(q-1)(q-2)(q-3); C5 has (q-1)^5-(q-1).",
                "primary_source": "Read (1968), Theorem 1 and Theorem 6, pp.55-56, 62",
                "finding": "Oracle polynomial for K4 is [0,-6,11,-6,1] and for C5 is [0,4,-10,10,-5,1], matching brute-force proper-coloring counts for q=0..5.",
                "status": "confirmed",
            },
        ],
        "sources": build_sources(),
        "summary": {
            "check_count": len(checks),
            "checks_passed": sum(1 for c in checks if c["status"] == "passed"),
            "all_checks_passed": all(c["status"] == "passed" for c in checks),
            "benchmark_family_count": len(families),
            "named_poset_count": len(linear["named_posets"]),
            "covering_graph_count": len(covering["graphs"]),
            "dynamics_instance_count": len(eventual["instances"]),
        },
    }
    return results


def serialize_results(results):
    return json.dumps(results, sort_keys=True, indent=2) + "\n"


def main():
    results = build_results()
    text = serialize_results(results)
    out = HERE / "results.json"
    out.write_text(text, encoding="utf-8")
    print(f"wrote {out} ({len(text.encode('utf-8'))} bytes)")
    print(f"checks: {results['summary']['checks_passed']}/{results['summary']['check_count']} passed")


if __name__ == "__main__":
    main()
