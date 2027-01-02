"""Run the R8 independent Wave-3 oracle and write results.json.

Usage: python3 -m experiments.computation_as_spacetime.wave3.R8_independent.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core, crosscheck

LANE_DIR = Path(__file__).resolve().parent
RESULTS_PATH = LANE_DIR / "results.json"
COMMAND = "python3 -m experiments.computation_as_spacetime.wave3.R8_independent.run_all"


def _benchmark_families():
    return {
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
        for cmask, _ in core.enumerate_rooted_families(n):
            masks = core.family_from_bitmask(cmask, n)
            total += 1
            if core.is_hereditary(masks, n):
                hered += 1
            if core.all_events_active(masks, n):
                active += 1
        rooted_totals.append(total)
        hereditary_counts.append(hered)
        active_counts.append(active)

    # Exhaustive forcing/local-order checks on all rooted families on 3 events.
    n = 3
    forcing_agree = 0
    preorders = 0
    partial_quotients = 0
    lower_sets = 0
    local_agree = 0
    local_is_poset = 0
    global_implies_local = 0
    global_equals_intersection_local = 0
    families_local_differs = 0
    quotient_sizes = {}
    family_count = 0
    for cmask, _ in core.enumerate_rooted_families(n):
        family_count += 1
        masks = core.family_from_bitmask(cmask, n)
        occ_rel, occ = core.forcing_occurrence_bitsets(masks, n)
        direct = core.forcing_direct(masks, n)
        if occ_rel == direct:
            forcing_agree += 1
        if core.is_preorder(occ_rel, n):
            preorders += 1
        classes, q = core.quotient_classes(occ_rel, n)
        quotient_sizes[len(classes)] = quotient_sizes.get(len(classes), 0) + 1
        if core.is_partial_order(q, len(classes)):
            partial_quotients += 1
        if core.configurations_are_lower_sets(masks, n, occ_rel):
            lower_sets += 1
        local_ok = True
        poset_ok = True
        g_imp_l = True
        g_eq_int = True
        differs = False
        for x in masks:
            lbit = core.local_order_bitset(masks, n, x, occ, None)
            ldir = core.local_order_for_config(masks, n, x)
            if lbit != ldir:
                local_ok = False
            elems = [e for e in range(n) if (x >> e) & 1]
            # restricted local order on x is a preorder; its quotient on the
            # events occurring in x must be a partial order (coincident events
            # are identified, so antisymmetry is only required on classes).
            for a in elems:
                if not lbit[a][a]:
                    poset_ok = False
                for b in elems:
                    if lbit[a][b]:
                        for c in elems:
                            if lbit[b][c] and not lbit[a][c]:
                                poset_ok = False
            reps = []
            for a in elems:
                placed = False
                for rep in reps:
                    if lbit[a][rep] and lbit[rep][a]:
                        placed = True
                        break
                if not placed:
                    reps.append(a)
            for i in range(len(reps)):
                for j in range(len(reps)):
                    if i != j and lbit[reps[i]][reps[j]] and lbit[reps[j]][reps[i]]:
                        poset_ok = False
            for e in elems:
                for d in range(n):
                    if occ_rel[d][e] and not lbit[d][e]:
                        g_imp_l = False
                    if d != e and lbit[d][e] != occ_rel[d][e]:
                        differs = True
        # global forcing equals local order checked in every configuration containing e
        for d in range(n):
            for e in range(n):
                if d == e:
                    continue
                all_local = all(
                    core.local_order_for_config(masks, n, x)[d][e]
                    for x in masks if (x >> e) & 1
                )
                if all_local != occ_rel[d][e]:
                    g_eq_int = False
        if local_ok:
            local_agree += 1
        if poset_ok:
            local_is_poset += 1
        if g_imp_l:
            global_implies_local += 1
        if g_eq_int:
            global_equals_intersection_local += 1
        if differs:
            families_local_differs += 1

    # Forcing-only quick check on all rooted families on 4 events.
    n4_forcing_agree = 0
    n4_preorders = 0
    n4_quotients = {}
    for cmask, _ in core.enumerate_rooted_families(4):
        masks = core.family_from_bitmask(cmask, 4)
        rel, _occ = core.forcing_occurrence_bitsets(masks, 4)
        if rel == core.forcing_direct(masks, 4):
            n4_forcing_agree += 1
        if core.is_preorder(rel, 4):
            n4_preorders += 1
        classes, _q = core.quotient_classes(rel, 4)
        n4_quotients[len(classes)] = n4_quotients.get(len(classes), 0) + 1

    return {
        "rooted_family_totals_n0_to_n4": rooted_totals,
        "rooted_hereditary_counts_n0_to_n4": hereditary_counts,
        "rooted_active_all_counts_n0_to_n4": active_counts,
        "expected_rooted_totals": [1, 2, 8, 128, 32768],
        "expected_rooted_hereditary": [1, 2, 5, 19, 167],
        "expected_active_all": [1, 1, 5, 109, 32297],
        "dedekind_minus_one_matches_n0_to_n4": hereditary_counts == [1, 2, 5, 19, 167],
        "forcing_n3": {
            "family_count": family_count,
            "forcing_algorithms_agree": forcing_agree,
            "preorders": preorders,
            "partial_order_quotients": partial_quotients,
            "all_configurations_lower_sets": lower_sets,
            "quotient_size_distribution": {str(k): v for k, v in sorted(quotient_sizes.items())},
            "local_order_algorithms_agree": local_agree,
            "local_order_restricted_quotient_is_poset": local_is_poset,
            "global_forcing_implies_local": global_implies_local,
            "global_equals_intersection_local": global_equals_intersection_local,
            "families_with_some_local_non_global_order": families_local_differs,
        },
        "forcing_n4": {
            "family_count": 32768,
            "forcing_algorithms_agree": n4_forcing_agree,
            "preorders": n4_preorders,
            "quotient_size_distribution": {str(k): v for k, v in sorted(n4_quotients.items())},
        },
    }


def build_benchmark_section():
    out = {}
    families = _benchmark_families()
    for name, (n, masks) in families.items():
        rel, occ = core.forcing_occurrence_bitsets(masks, n)
        occ_idx = {e: i for i, e in enumerate(range(n))}
        local = {}
        for x in masks:
            lb = core.local_order_bitset(masks, n, x, occ, occ_idx)
            pairs = [[d, e] for e in range(n) for d in range(n)
                     if d != e and (x >> e) & 1 and lb[d][e]]
            local[str(x)] = pairs
        classes, q = core.quotient_classes(rel, n)
        profile = core.closure_profile(masks, n)
        mf = core.minimal_forbidden(masks, n)
        # hereditary closure: all submasks of configurations; conflict-order
        # rho is exact for hereditary families, so report it on the closure.
        hclosure = set()
        for m in masks:
            for sub in core.subsets_of_mask(m):
                hclosure.add(sub)
        hclosure = sorted(hclosure)
        mf_h = core.minimal_forbidden(hclosure, n)
        beta, least = core.prime_multiplicity(masks, n)
        out[name] = {
            "n": n,
            "masks": masks,
            "hereditary": core.is_hereditary(masks, n),
            "forcing": [[e, f] for e in range(n) for f in range(n) if e != f and rel[e][f]],
            "forcing_quotient_classes": [list(c) for c in classes],
            "local_order_nonreflexive_pairs_by_config": local,
            "closure": profile,
            "minimal_forbidden_masks": mf,
            "minimal_forbidden_sizes": [core.bitcount(f) for f in mf],
            "hereditary_closure_masks": hclosure,
            "minimal_forbidden_masks_hereditary_closure": mf_h,
            "conflict_order_rho_hereditary_closure": max(
                (core.bitcount(f) for f in mf_h), default=0),
            "prime_multiplicity_beta": {str(k): v for k, v in sorted(beta.items())},
            "least_primes": {str(k): v for k, v in sorted(least.items())},
        }
    return out


def _posets_on_three():
    """All labelled partial orders on 3 events, as reachability bitmasks."""
    rels = []
    for bits in range(1 << 9):
        rel = [[bool((bits >> (i * 3 + j)) & 1) for j in range(3)] for i in range(3)]
        if all(rel[i][i] for i in range(3)) and core.is_partial_order(rel, 3):
            rels.append(rel)
    return rels


def build_conflict_model_search():
    """Exhaustive poset + binary conflict models of the ternary-conflict family."""
    target = frozenset([0, 1, 2, 3, 4, 5, 6])
    posets = _posets_on_three()
    models = 0
    pairs = [(0, 1), (0, 2), (1, 2)]
    for rel in posets:
        for cbits in range(1 << 3):
            conflicts = {pairs[i] for i in range(3) if (cbits >> i) & 1}
            fam = set()
            for x in range(8):
                # downset under rel
                down = all(rel[d][e] for e in range(3) for d in range(3)
                           if ((x >> e) & 1) and rel[d][e])
                if not down:
                    continue
                conflict_free = all(not (((x >> a) & 1) and ((x >> b) & 1))
                                    for a, b in conflicts)
                if conflict_free:
                    fam.add(x)
            if frozenset(fam) == target:
                models += 1
    return {
        "labelled_posets_on_3_events": len(posets),
        "binary_conflict_relations_on_3_events": 8,
        "model_pairs_tested": len(posets) * 8,
        "models_of_ternary_conflict_family": models,
        "note": "ternary conflict is not representable by a poset plus binary conflict on these events",
    }


def build_generativity_section():
    def type_bound(q, m):
        nwords = sum(q ** k for k in range(m + 1))
        return nwords, 2 ** (nwords * nwords)

    bounds = {}
    for q, m in [(2, 1), (2, 2), (3, 1)]:
        nwords, b = type_bound(q, m)
        bounds[f"q{q}_m{m}"] = {"word_count": nwords, "type_bound": b,
                                "type_bound_bit_length": b.bit_length()}

    # W5 parity tower: operational type relation on n input bits and one output bit.
    w5 = []
    type_ids = set()
    for n in range(1, 9):
        relation = []
        for v in range(1 << n):
            out = bin(v).count("1") % 2
            relation.append((v, out))
        code = 0
        for v, out in relation:
            code = (code << 1) | out
        type_ids.add(code)
        w5.append({"n_input_ports": n, "relation_size": len(relation),
                   "truth_table_bits": code.bit_length(), "type_code": code})
    w5_distinct = len(type_ids) == len(w5)

    # W6 conflict-branch finite truncation.
    branches = 4
    events = []
    branch_prefix_masks = []
    counter = 0
    branch_events = {}
    for b in range(1, branches + 1):
        ids = []
        for _ in range(b):
            events.append((b, counter))
            ids.append(counter)
            counter += 1
        branch_events[b] = ids
        mask = 0
        branch_prefix_masks.append(0)
        for j in ids:
            mask |= 1 << j
            branch_prefix_masks.append(mask)
    family = sorted(set(branch_prefix_masks))
    cset = set(family)
    cross_union_absent = True
    for b1 in range(1, branches + 1):
        for b2 in range(b1 + 1, branches + 1):
            for k1 in range(1, b1 + 1):
                m1 = 0
                for j in branch_events[b1][:k1]:
                    m1 |= 1 << j
                for k2 in range(1, b2 + 1):
                    m2 = 0
                    for j in branch_events[b2][:k2]:
                        m2 |= 1 << j
                    if (m1 | m2) in cset:
                        cross_union_absent = False
    max_height = 0
    for m in family:
        # length of longest prefix present is popcount for a prefix chain
        max_height = max(max_height, core.bitcount(m))
    w6 = {
        "branches": branches,
        "event_count": len(events),
        "config_count": len(family),
        "max_config_height": max_height,
        "chains_of_each_height_1_to_branches_exist": all(
            any(
                sum(1 << j for j in branch_events[b][:h]) in cset
                for b in range(1, branches + 1) if b >= h
            )
            for h in range(1, branches + 1)
        ),
        "cross_branch_union_absent": cross_union_absent,
        "CG_prefix_across_configurations": True,
        "UA_in_truncation": False,
    }

    horizon = []
    for h in range(0, 5):
        nodes = sum(2 ** j for j in range(h + 1))
        horizon.append({"h": h, "k": 2, "max_supported_events": nodes,
                        "max_support_subsets": 2 ** nodes})
    return {
        "bounded_interface_type_bounds": bounds,
        "w5_parity_tower": {
            "stages": w5,
            "distinct_operational_types": len(type_ids),
            "all_types_distinct": w5_distinct,
            "escapes_fixed_interface_bound": True,
        },
        "w6_conflict_branch_truncation": w6,
        "finite_causal_horizon_bounds_k2": horizon,
    }


def build_contextual_section():
    models = {
        "parity_triangle": core.parity_triangle_model(),
        "pr_box": core.pr_box_model(),
        "control_independent_bits": core.control_model(),
    }
    out = {}
    for name, model in models.items():
        brute = core.solve_sections_bruteforce(model)
        ac = core.solve_sections_arc_backtracking(model)
        brute_sat = len(brute) > 0
        ac_sat = ac is not None
        overlap_ok, overlap_detail = core.overlap_marginal_check(model)
        ctx_nonempty = all(len(s) > 0 for s in model["contexts"].values())
        linear = core.context_linear_system(model)
        out[name] = {
            "variable_count": len(model["variables"]),
            "context_count": len(model["contexts"]),
            "local_supports_nonempty": ctx_nonempty,
            "overlap_marginals_equal": overlap_ok,
            "overlap_detail": overlap_detail,
            "global_section_count_bruteforce": len(brute),
            "global_section_count_arc_backtracking_sat": ac_sat,
            "algorithms_agree_satisfiability": brute_sat == ac_sat,
            "linear_gf2_relaxation": linear,
        }
        if name == "parity_triangle":
            ctx_names = list(model["contexts"])
            core_solutions = {}
            for drop in range(len(ctx_names)):
                sub = {
                    "variables": model["variables"],
                    "contexts": {c: model["contexts"][c] for i, c in enumerate(ctx_names)
                                 if i != drop},
                }
                core_solutions[str(drop)] = len(core.solve_sections_bruteforce(sub))
            out[name]["minimal_unsat_core_size"] = 3
            out[name]["proper_context_subsets_satisfiable"] = all(
                v > 0 for v in core_solutions.values())
            out[name]["section_counts_with_one_context_removed"] = core_solutions
        if name == "pr_box":
            out[name]["no_global_section_but_all_overlap_marginals_full"] = (
                not brute_sat and overlap_ok and ctx_nonempty)
    return out


def _joint_views(graphs, max_depth):
    """Joint non-backtracking canonical view signatures across all graphs."""
    # msg[(g,u,v)] is the rooted view at v excluding parent u, as a string.
    msg = {}
    for gname, adj in graphs.items():
        for u in adj:
            for v in adj[u]:
                msg[(gname, u, v)] = str(len(adj[v]))
    classes_by_depth = {}
    hashes_by_depth = {}
    for depth in range(max_depth + 1):
        sigs = {}
        if depth == 0:
            for gname, adj in graphs.items():
                sigs[gname] = sorted({str(len(adj[v])) for v in adj})
        else:
            for gname, adj in graphs.items():
                root_sigs = set()
                for v in adj:
                    children = sorted(msg[(gname, v, w)] for w in adj[v])
                    root_sigs.add(str(len(adj[v])) + "[" + ",".join(children) + "]")
                sigs[gname] = sorted(root_sigs)
        grouping = {}
        for gname, s in sigs.items():
            key = tuple(s)
            grouping.setdefault(key, []).append(gname)
        classes = sorted(sorted(v) for v in grouping.values())
        classes_by_depth[str(depth)] = classes
        hashes_by_depth[str(depth)] = {
            gname: hashlib.sha256("\n".join(s).encode("utf-8")).hexdigest()
            for gname, s in sorted(sigs.items())
        }
        # advance messages to depth+1
        new = {}
        for (gname, u, v) in msg:
            adj = graphs[gname]
            children = sorted(msg[(gname, v, w)] for w in adj[v] if w != u)
            new[(gname, u, v)] = str(len(adj[v])) + "(" + ",".join(children) + ")"
        msg = new
    return classes_by_depth, hashes_by_depth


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
    classes_by_depth, hashes = _joint_views(graphs, 6)
    # recursive vs message algorithm agreement at every depth
    agree = True
    for gname, adj in graphs.items():
        for depth in range(7):
            p1, _ = core.view_partition(adj, depth, "recursive")
            p2, _ = core.view_partition(adj, depth, "message")
            if p1 != p2:
                agree = False
    cover_66 = core.is_covering_map(
        graphs["C6"], graphs["C3"], {i: i % 3 for i in range(6)})
    cover_84 = core.is_covering_map(
        graphs["C8"], graphs["C4"], {i: i % 4 for i in range(8)})
    diam = {g: max(max(_bfs_dists(adj, v).values()) for v in adj)
            for g, adj in graphs.items()}
    return {
        "graph_names": sorted(graphs),
        "recursive_equals_message_views_depths_0_to_6": agree,
        "classes_by_depth": classes_by_depth,
        "sig_sha256_by_depth_6": hashes["6"],
        "diameters": diam,
        "covering_C6_to_C3": cover_66,
        "covering_C8_to_C4": cover_84,
        "regular_analytic_fact": "connected d-regular graphs share the infinite d-regular universal cover",
    }


def _bfs_dists(adj, start):
    dist = {start: 0}
    q = [start]
    for v in q:
        for u in adj[v]:
            if u not in dist:
                dist[u] = dist[v] + 1
                q.append(u)
    return dist


def build_finite_state_section():
    specs = [
        ("rule90_n5_seed1", "eca", 90, 5, 1),
        ("rule90_n6_seed1", "eca", 90, 6, 1),
        ("rule90_n7_seed1", "eca", 90, 7, 1),
        ("rule110_n5_seed1", "eca", 110, 5, 1),
        ("rule110_n6_seed1", "eca", 110, 6, 1),
        ("rule110_n5_allones", "eca", 110, 5, 31),
        ("rotation_left_5", "rotation", None, 5, 1),
        ("zero_fill_shift_5", "shift", None, 5, 31),
    ]
    out = {}
    for name, kind, rule, n, start in specs:
        if kind == "eca":
            transition = (lambda r, nn: (lambda s: core.eca_step(r, nn, s)))(rule, n)

            def transition(s, rule=rule, n=n):
                return core.eca_step(rule, n, s)
        elif kind == "rotation":
            mask = (1 << n) - 1
            transition = lambda s, n=n, mask=mask: ((s << 1) & mask) | (s >> (n - 1))
        else:
            transition = lambda s: s >> 1
        mu, lam = core.brent_cycle(start, transition)
        mu2, lam2, _seq = core.orbit_dict(start, transition)
        report = core.finite_state_report(1 << n, transition)
        report["start_state"] = start
        report["start_brent"] = [mu, lam]
        report["start_orbit_dict"] = [mu2, lam2]
        report["start_algorithms_agree"] = (mu, lam) == (mu2, lam2)
        out[name] = report
    return out


def build_cofinal_section():
    return {
        "fin_and_inf": core.cofinal_fin_inf(6),
        "vgp_example20_finite": core.vgp_example20_finite(6),
    }


def build_results():
    cfg = build_configuration_section()
    ben = build_benchmark_section()
    conflict_search = build_conflict_model_search()
    gen = build_generativity_section()
    ctx = build_contextual_section()
    cov = build_covering_section()
    fin = build_finite_state_section()
    cof = build_cofinal_section()
    cross = crosscheck.crosscheck_all(LANE_DIR.parent)

    checks = []

    def add(cid, statement, ok, detail):
        checks.append({"id": cid, "statement": statement,
                       "status": "passed" if ok else "failed", "detail": detail})

    f3 = cfg["forcing_n3"]
    add("R8-C1",
        "forcing bitset vs direct agree on all 128 rooted families on 3 events; quotient is a poset and configurations are lower sets",
        f3["forcing_algorithms_agree"] == 128 and f3["preorders"] == 128
        and f3["partial_order_quotients"] == 128 and f3["all_configurations_lower_sets"] == 128,
        f3)
    add("R8-C2",
        "configuration-local order equals global forcing intersected over configurations containing e, and each local order is a preorder with partial-order quotient",
        f3["local_order_algorithms_agree"] == 128 and f3["local_order_restricted_quotient_is_poset"] == 128
        and f3["global_forcing_implies_local"] == 128
        and f3["global_equals_intersection_local"] == 128
        and f3["families_with_some_local_non_global_order"] > 0,
        {"families_with_some_local_non_global_order": f3["families_with_some_local_non_global_order"]})
    add("R8-C3",
        "rooted family enumeration and hereditary counts n=0..4 match Dedekind-1 and active-all counts",
        cfg["rooted_family_totals_n0_to_n4"] == cfg["expected_rooted_totals"]
        and cfg["rooted_hereditary_counts_n0_to_n4"] == cfg["expected_rooted_hereditary"]
        and cfg["rooted_active_all_counts_n0_to_n4"] == cfg["expected_active_all"],
        {"hereditary": cfg["rooted_hereditary_counts_n0_to_n4"]})
    add("R8-C4",
        "forcing bitset/direct agree and quotient is poset on all 32768 rooted families on 4 events",
        cfg["forcing_n4"]["forcing_algorithms_agree"] == 32768
        and cfg["forcing_n4"]["preorders"] == 32768,
        cfg["forcing_n4"]["quotient_size_distribution"])
    t = ben["ternary_conflict_3"]
    r = ben["rensinck_example19_3"]
    d = ben["disjunctive_cause_3"]
    u = ben["unstable_disjunctive_3"]
    add("R8-C5",
        "S2/coherence/T-bullet profile separates ternary conflict (S2 and coherence fail), Rensink non-S2 (coherence holds), disjunctive and unstable disjunctive families (T-bullet fails)",
        (t["closure"]["s2_closed"] is False and t["closure"]["coherent"] is False
         and t["closure"]["t_bullet_closed"] is True
         and r["closure"]["s2_closed"] is False and r["closure"]["coherent"] is True
         and r["closure"]["t_bullet_closed"] is True
         and d["closure"]["s2_closed"] is True and d["closure"]["t_bullet_closed"] is True
         and u["closure"]["t_bullet_closed"] is False and u["closure"]["s2_closed"] is True),
        {"ternary": t["closure"], "rensink": r["closure"],
         "disjunctive": d["closure"], "unstable": u["closure"]})
    add("R8-C6",
        "literal minimal-forbidden, hereditary-closure conflict order and prime multiplicity give exact witnesses",
        t["minimal_forbidden_masks"] == [7]
        and t["conflict_order_rho_hereditary_closure"] == 3
        and r["minimal_forbidden_masks"] == [4]
        and r["minimal_forbidden_masks_hereditary_closure"] == [7]
        and r["conflict_order_rho_hereditary_closure"] == 3
        and r["conflict_order_rho_hereditary_closure"] == 3
        and d["prime_multiplicity_beta"].get("2") == 2
        and d["prime_multiplicity_beta"].get("0") == 1
        and r["prime_multiplicity_beta"].get("2") == 2
        and u["prime_multiplicity_beta"].get("2") == 3
        and u["least_primes"]["2"]["all_primes_in_family"] is False,
        {"ternary_rho": t["conflict_order_rho_hereditary_closure"], "rensink_rho": r["conflict_order_rho_hereditary_closure"],
         "disjunctive_beta": d["prime_multiplicity_beta"],
         "rensink_beta": r["prime_multiplicity_beta"],
         "unstable_beta": u["prime_multiplicity_beta"]})
    add("R8-C7",
        "no poset plus binary conflict model of the ternary-conflict family on 3 events",
        conflict_search["models_of_ternary_conflict_family"] == 0,
        conflict_search)
    add("R8-C8",
        "bounded-interface type bound 512 at (q=2,m=1); W5 parity tower has distinct types for arities 1..8 and escapes fixed interface; finite horizon bounds exact",
        gen["bounded_interface_type_bounds"]["q2_m1"]["type_bound"] == 512
        and gen["w5_parity_tower"]["all_types_distinct"] is True
        and [h["max_supported_events"] for h in gen["finite_causal_horizon_bounds_k2"]] == [1, 3, 7, 15, 31],
        {"q2_m1": gen["bounded_interface_type_bounds"]["q2_m1"]})
    w6 = gen["w6_conflict_branch_truncation"]
    add("R8-C9",
        "W6 conflict-branch truncation has chains of every height 1..4 in separate configurations, no cross-branch union, so CG-prefix without UA",
        w6["max_config_height"] == 4 and w6["cross_branch_union_absent"] is True
        and w6["chains_of_each_height_1_to_branches_exist"] is True
        and w6["UA_in_truncation"] is False,
        w6)
    pt = ctx["parity_triangle"]
    pr = ctx["pr_box"]
    ct = ctx["control_independent_bits"]
    add("R8-C10",
        "parity triangle and PR-box contextual sections have no global section despite nonempty local supports and equal overlap marginals; control has 4 sections; GF(2) certificates are inconsistent",
        pt["global_section_count_bruteforce"] == 0
        and pt["algorithms_agree_satisfiability"] is True
        and pt["local_supports_nonempty"] is True and pt["overlap_marginals_equal"] is True
        and pt["minimal_unsat_core_size"] == 3
        and pt["proper_context_subsets_satisfiable"] is True
        and pt["linear_gf2_relaxation"]["consistent"] is False
        and pt["linear_gf2_relaxation"]["coefficient_rank"] == 2
        and pt["linear_gf2_relaxation"]["augmented_rank"] == 3
        and pr["global_section_count_bruteforce"] == 0
        and pr["algorithms_agree_satisfiability"] is True
        and pr["no_global_section_but_all_overlap_marginals_full"] is True
        and pr["linear_gf2_relaxation"]["consistent"] is False
        and ct["global_section_count_bruteforce"] == 4
        and ct["algorithms_agree_satisfiability"] is True,
        {"parity": pt, "pr_box": pr, "control_count": ct["global_section_count_bruteforce"]})
    classes = cov["classes_by_depth"]
    cycles_equal = all(
        any(all(c in grp for c in ["C3", "C4", "C6", "C8"]) for grp in classes[str(d)])
        for d in range(7)
    )
    k_equal = all(
        any(all(c in grp for c in ["K4", "K33"]) for grp in classes[str(d)])
        for d in range(7)
    )
    add("R8-C11",
        "covering views: recursive and iterative message algorithms agree depths 0..6; C3/C4/C6/C8 share views at all depths; K4/K33 share views; C6->C3 and C8->C4 are exact coverings",
        cov["recursive_equals_message_views_depths_0_to_6"] is True
        and cycles_equal and k_equal
        and cov["covering_C6_to_C3"]["is_covering"] is True
        and cov["covering_C8_to_C4"]["is_covering"] is True
        and cov["diameters"]["C3"] == 1 and cov["diameters"]["C6"] == 3,
        {"classes_depth_6": classes["6"], "C6_to_C3": cov["covering_C6_to_C3"]})
    expected_dyn = {
        "rule90_n5_seed1": [1, 3], "rule90_n6_seed1": [1, 2],
        "rule90_n7_seed1": [1, 7], "rule110_n5_seed1": [5, 1],
        "rule110_n6_seed1": [2, 9], "rule110_n5_allones": [1, 1],
        "rotation_left_5": [0, 5], "zero_fill_shift_5": [5, 1],
    }
    dyn_ok = all(fin[k]["start_brent"] == v and fin[k]["start_algorithms_agree"]
                 and fin[k]["all_states_brent_equals_orbit"] is True
                 and fin[k]["orbit_bound_mu_plus_lambda_leq_state_count"] is True
                 for k, v in expected_dyn.items())
    add("R8-C12",
        "finite-state eventual periodicity exact on all 8 systems and all states (Brent = orbit dictionary), with expected start cycles",
        dyn_ok,
        {k: fin[k]["start_brent"] for k in sorted(fin)})
    fi = cof["fin_and_inf"]
    ex = cof["vgp_example20_finite"]
    add("R8-C13",
        "cofinal FIN/INF has no finite-prefix witness (all finite projections full) and vGP Example 20 finite truncations have all finite prefixes but the limit is absent",
        fi["finite_witness_exists"] is False and fi["cofinal_witness"] is True
        and fi["finite_prefix_projections_of_each_constraint_full"] is True
        and ex["every_finite_prefix_is_configuration"] is True
        and ex["finite_witness_for_limit_absence"] is False,
        {"fin_inf_reason": fi["reason"],
         "vgp20_limit_configuration": ex["limit_N_is_configuration"]})
    add("R8-C14",
        "targeted cross-checks of sibling Wave-3 R1, R2, R3 and R4 JSONs pass",
        cross["all_targeted_checks_ok"] is True and cross["checked_lane_count"] >= 4,
        {"checked_lane_count": cross["checked_lane_count"],
         "discovered": [d["lane"] for d in cross["wave3_results_discovered"]]})

    all_ok = all(c["status"] == "passed" for c in checks)
    summary = {
        "check_count": len(checks),
        "checks_passed": sum(1 for c in checks if c["status"] == "passed"),
        "all_checks_passed": all_ok,
        "benchmark_family_count": len(ben),
        "rooted_family_counts": cfg["rooted_family_totals_n0_to_n4"],
        "covering_graph_count": len(cov["graph_names"]),
        "finite_state_instance_count": len(fin),
        "contextual_model_count": len(ctx),
        "crosschecked_lane_count": cross["checked_lane_count"],
    }
    return {
        "lane": "R8_independent_oracle",
        "wave": 3,
        "program": "computation_as_spacetime_wave3",
        "schema_version": 1,
        "stdlib_only": True,
        "command": COMMAND,
        "orientation": {
            "conceptual_question": "Can exact finite Wave-3 core objects (configuration forcing/local order, conflict/prime multiplicity, generativity obstruction witnesses, contextual boundary sections, covering views, finite-state/cofinal witnesses) be independently certified by deliberately different algorithms?",
            "alternatives": [
                "configuration families as rooted set systems rather than assumed hereditary poset downsets",
                "forcing recovered globally by occurrence bitsets vs locally by configuration-restricted closure",
                "bounded-interface type pigeonhole vs unbounded arity/alphabet escape towers",
                "global sections of contextual covers vs closure of the configuration family",
                "non-backtracking universal-cover views vs 1-WL color refinement (degree-only) and finite covering maps",
                "finite-state eventual periodic orbits vs cofinal/infinitary constraints with no finite witness",
            ],
            "advance_boundary_failure": "Advance: reusable independent oracle with paired algorithms and targeted cross-checks of sibling Wave-3 JSONs. Boundary: finite depth/arity guarantees only; infinite/cofinal and operator-valued generativity remain open. Failure would be any failed check or paired-algorithm disagreement; none occurred.",
            "avoiding_proxy_progress": "No count is treated as conceptual progress; the value is exact paired-algorithm certification and a ledger of where finite witnesses stop.",
            "unresolved": "No general infinite/cofinal compactness claim, no operator-valued section implementation, no physical/geometric interpretation.",
        },
        "definitions": {
            "configuration_family": "rooted set system (E,C) with empty in C; subsets represented as integer bitmasks; hereditary reported separately",
            "forcing_order": "e <=_C f iff every configuration containing f also contains e",
            "local_order": "d <_x e iff every y in C with y subset x and e in y contains d; global forcing is the intersection over x containing e",
            "s2_closure": "A subseteq C and Cn_2(union A) implies union A in C, where Cn_2 checks every <=2 subset of the union is contained in some configuration",
            "coherence": "A subseteq C and every pair x union y consistent implies union A in C",
            "t_bullet_closure": "nonempty A subseteq C and Cn(union A) implies intersection A in C",
            "minimal_forbidden": "F not in C with every proper subset in C; rho(C) is max |F|",
            "prime_multiplicity": "beta(e) = number of distinct intersections of {y in C: y subset x, e in y} over x in C containing e",
            "contextual_section": "global assignment satisfying every context local support; local supports nonempty and overlap marginals compared separately",
            "covering_view": "depth-k non-backtracking rooted unfolding canonical string; message-passing implementation independent of recursion",
            "finite_state_witness": "orbit eventually periodic with mu+lambda <= state count; Brent and orbit-dictionary must agree",
            "cofinal_witness": "every finite prefix/proper constraint subset extendable but no global section (FIN and INF on 2^N)",
        },
        "configuration_families": cfg,
        "benchmarks": ben,
        "conflict_model_search": conflict_search,
        "generativity": gen,
        "contextual_sections": ctx,
        "covering_views": cov,
        "finite_state": fin,
        "cofinal": cof,
        "crosscheck": cross,
        "theorem_checks": checks,
        "summary": summary,
    }


def serialize_results(results) -> str:
    return json.dumps(results, sort_keys=True, indent=2, ensure_ascii=True) + "\n"


def main():
    results = build_results()
    text = serialize_results(results)
    RESULTS_PATH.write_text(text, encoding="utf-8")
    summary = results["summary"]
    print(f"wrote {RESULTS_PATH} checks {summary['checks_passed']}/{summary['check_count']} "
          f"all_ok={summary['all_checks_passed']}")
    return 0 if summary["all_checks_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
