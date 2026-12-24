"""Round-20 lane `round20_composition` — exact certificates and ledgers.

Produces the content of ``data/results.json``.  All statements are finite
exact certificates at declared caps plus explicit symbolic theorem statements;
no finite check is promoted to an all-n theorem.  Arithmetic is exact
``int``/``Fraction`` only.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product

from . import core

LANE = "round20_composition"
OWNER = "round20-composition"
PREFIX = "R20COMP-"
ROUND = 20
COMMAND = "python3 -m experiments.round20_composition.run_all"
TEST_COMMAND = "python3 -m pytest tests/test_round20_composition.py -q"

CAPS = {
    "partial_maps_domain_max": 2,
    "partial_maps_value_max": 2,
    "minimal_nontransitivity_domain": 1,
    "minimal_nontransitivity_values": 2,
    "composition_quadruple_carrier": 2,
    "residual_admissible_total_maps": 4,
    "galois_histories_max": 9,
    "coloring_vars_max": 4,
    "coloring_colors_max": 3,
    "hypergraph_vars_max": 4,
    "hypergraph_edges_max": 3,
    "csp_vars_max": 4,
    "csp_domain_max": 2,
    "csp_pair_hypergraph_edges_max": 3,
    "csp_binary_relations": 16,
    "csp_triangle_relation_systems": 4096,
    "type_set_max": 4,
    "logical_carrier_max": 3,
    "minplus_states_max": 256,
    "pareto_dim": 2,
    "pareto_profile_coord_max": 4,
    "pareto_front_max_points": 3,
    "pareto_weight_max": 5,
    "notes": (
        "bounded exact enumerations certify finite statements only; all-n "
        "statements are the symbolic theorems with explicitly declared "
        "hypotheses or explicit open problems"
    ),
}


def fs(x):
    """Serialise an exact Fraction (or None) as a string / None."""
    if x is None:
        return None
    return str(x)


def pts_str(points):
    """Serialise a list of integer coordinate tuples."""
    return [list(p) for p in points]


# ---------------------------------------------------------------------------
# Definitions
# ---------------------------------------------------------------------------


def build_definitions():
    return {
        "partial_maps": {
            "history": (
                "a partial map h: D_h -> V with finite domain D_h subset of a "
                "finite carrier X; undefined points are admissible continuations "
                "that do not constrain the point"
            ),
            "domain_value_equality": (
                "h ==_d h' iff dom(h)=dom(h') and h(x)=h'(x) for all x in dom(h)"
            ),
            "agreement_where_both_defined": (
                "h ~ h' iff for all x in dom(h) intersect dom(h'), h(x)=h'(x); "
                "equivalently h and h' have a common extension"
            ),
            "conflict_set": (
                "conflict(h, h') = {x in dom(h) intersect dom(h') : h(x) != h'(x)}"
            ),
            "extension_order": (
                "lo <=_ext hi iff dom(lo) subset dom(hi) and hi agrees with lo on dom(lo)"
            ),
            "admissible_continuation": (
                "a partial map c in a declared finite admissible set Adm; a "
                "history h is admissible (extendable) iff Res(h) != empty"
            ),
            "residual": "Res(h) = {c in Adm : c ~ h}",
        },
        "constraint_hypergraph": {
            "hypergraph": "finite (V, E) with hyperedges S in E nonempty subsets of V",
            "join_tree": (
                "a tree T on the hyperedge index set such that for every variable "
                "v the set {S in E : v in S} induces a connected subtree of T "
                "(running intersection property, RIP)"
            ),
            "alpha_acyclic": "the hypergraph admits at least one join tree",
            "berge_acyclic": (
                "the variable/hyperedge incidence bipartite graph is a forest"
            ),
            "chordal_primal": "the primal graph (variables adjacent iff co-occurring) is chordal",
            "separator": "for a tree edge (S, S'), the separator is S intersect S'",
            "local_family": "a choice sigma_S in R_S for every hyperedge S",
            "separator_consistency": (
                "sigma_S and sigma_{S'} agree on S intersect S' for every tree "
                "edge of the declared tree T"
            ),
            "global_solution": "an assignment sigma: union E -> D with sigma|_S in R_S for all S",
            "consistency_conditions": {
                "Global": "exists global solution",
                "SepLocal(T)": "exists separator-consistent local family on T",
                "RelEq(T)": "for every tree edge, proj_{S intersect S'}(R_S) = proj_{S intersect S'}(R_{S'}) and all R_S nonempty",
                "SepNonempty(T)": "for every tree edge, the two separator projections have nonempty intersection",
                "AC": "all R_S nonempty and every shared variable has equal single-variable projections in all constraints containing it",
            },
        },
        "contextual_composition": {
            "interface_type": "a representation tag tau of a fixed finite logical carrier D",
            "conversion": (
                "a representation adapter tau -> sigma which is the logical "
                "identity and has a declared exact cost w(tau, sigma)"
            ),
            "atomic_module": (
                "(in_type, out_type, logical partial map f: D -> D, exact cost c); "
                "its physical action is pi_out o f o pi_in^{-1}"
            ),
            "serial_program": (
                "a chain of atomic modules with declared conversions between "
                "consecutive interface types, with boundary types a and b"
            ),
            "K_F": (
                "K_F(a, b) = minimum exact total conversion+module cost of a "
                "serial program realizing logical behavior F with boundary types a, b"
            ),
            "M_F1_F2": (
                "M_{F1,F2}(a, b) = min over intermediate types tau of "
                "K_{F1}(a, tau) + K_{F2}(tau, b) (modular min-plus composition bound)"
            ),
            "context": (
                "C = (ext_in, ext_out, post): convert ext_in -> in(M), apply the "
                "hole module M, convert out(M) -> ext_out, apply declared backend "
                "post; closed behavior = post o behavior(M); closed cost = sum"
            ),
            "contextual_equivalence": (
                "M =_ctx M' iff for every declared context C the closed behaviors "
                "and closed costs agree (behavioral variant: behaviors only)"
            ),
        },
        "pareto": {
            "profile": "a pair (depth, space) of nonnegative integers",
            "dominance": "p <= q componentwise (Pareto order)",
            "front": "the minimal antichain of a finite profile set",
            "rules": {
                "serial_reuse": "(d1+d2, max(s1, s2)): depth adds, state space reused",
                "parallel": "(max(d1, d2), s1+s2): depth is max, space adds",
                "additive": "(d1+d2, s1+s2): both coordinates add",
            },
        },
    }


# ---------------------------------------------------------------------------
# (a) Partial maps: relations, congruence, canonicity, residuals, colouring
# ---------------------------------------------------------------------------


def check_partial_map_relations():
    pms2 = core.all_partial_maps(2)
    pms1 = core.all_partial_maps(1, 2)
    v_strong = core.relation_violations(pms2, core.pm_strong_eq)
    v_comp = core.relation_violations(pms2, core.pm_compatible)
    v_comp_1 = core.relation_violations(pms1, core.pm_compatible)

    reach = core.relation_transitive_closure(pms2, core.pm_compatible)
    closure_universal = all(all(row) for row in reach)
    closure_classes = 1 if closure_universal else None

    # minimal non-transitivity witness at X={0}, V={0,1}
    empty, p0, p1 = (-1,), (0,), (1,)
    minimal = {
        "X_size": 1,
        "V_size": 2,
        "maps": {"empty": list(empty), "p": list(p0), "q": list(p1)},
        "p_compatible_empty": core.pm_compatible(p0, empty),
        "empty_compatible_q": core.pm_compatible(empty, p1),
        "p_compatible_q": core.pm_compatible(p0, p1),
        "ordered_transitivity_violations": len(v_comp_1["transitivity"]),
        "minimality_reason": (
            "|V|=1 gives only one value so every pair agrees and ~ is transitive; "
            "|X| must be nonempty, so |X|=1, |V|=2, 3 partial maps is minimal"
        ),
    }
    no_violation_v1 = all(
        not core.relation_violations(core.all_partial_maps(n, 1), core.pm_compatible)[
            "transitivity"
        ]
        for n in (1, 2)
    )

    # join / least upper bound characterisation of compatibility
    join_checks = 0
    join_compatible_checks = 0
    join_failures = 0
    ub_failures = 0
    for p in pms2:
        for q in pms2:
            has_ub = any(
                core.pm_extends(r, p) and core.pm_extends(r, q) for r in pms2
            )
            if has_ub != core.pm_compatible(p, q):
                ub_failures += 1
            union = core.pm_union(p, q)
            for r in pms2:
                join_checks += 1
                if core.pm_compatible(p, q):
                    join_compatible_checks += 1
                    lhs = core.pm_extends(r, union)
                    rhs = core.pm_extends(r, p) and core.pm_extends(r, q)
                    if lhs != rhs:
                        join_failures += 1

    # congruence checks for composition
    quad_checked = 0
    strong_cong_failures = 0
    compat_comp_failures = 0
    for f in pms2:
        for f2 in pms2:
            for g in pms2:
                for g2 in pms2:
                    quad_checked += 1
                    if core.pm_strong_eq(f, f2) and core.pm_strong_eq(g, g2):
                        if not core.pm_strong_eq(
                            core.pm_compose(g, f), core.pm_compose(g2, f2)
                        ):
                            strong_cong_failures += 1
                    if core.pm_compatible(f, f2) and core.pm_compatible(g, g2):
                        if not core.pm_compatible(
                            core.pm_compose(g, f), core.pm_compose(g2, f2)
                        ):
                            compat_comp_failures += 1

    # compatibility is not preserved by extension
    ext_witness = {
        "empty": [-1, -1],
        "g": [0, -1],
        "extended": [1, -1],
        "empty_compatible_g": core.pm_compatible((-1, -1), (0, -1)),
        "extended_extends_empty": core.pm_extends((1, -1), (-1, -1)),
        "extended_compatible_g": core.pm_compatible((1, -1), (0, -1)),
    }

    # canonicity failure: ~* is universal so the value at a point is ill-defined
    canonicity = {
        "transitive_closure_universal": closure_universal,
        "transitive_closure_classes": closure_classes,
        "value_witness_p": [0, -1],
        "value_witness_q": [1, -1],
        "p_and_q_tilde_star_equivalent": all(reach[0]),
        "value_at_0_p": 0,
        "value_at_0_q": 1,
        "value_function_well_defined_on_quotient": False,
        "distinct_total_behaviors_collapsed": len(core.all_total_maps(2)),
    }

    # restriction monotonicity of compatibility
    restrict_checked = 0
    restrict_failures = 0
    for p in pms2:
        for q in pms2:
            for r in (1, 2):
                for subset in combinations(range(2), r):
                    restrict_checked += 1
                    if core.pm_compatible(p, q) and not core.pm_compatible(
                        core.pm_restrict(p, subset), core.pm_restrict(q, subset)
                    ):
                        restrict_failures += 1

    return {
        "carrier": {
            "X_size": 2,
            "V_size": 2,
            "partial_map_count": len(pms2),
            "total_map_count": len(core.all_total_maps(2)),
        },
        "equivalence_checks": {
            "strong_eq": {
                "reflexivity_violations": len(v_strong["reflexivity"]),
                "symmetry_violations": len(v_strong["symmetry"]),
                "transitivity_violations": len(v_strong["transitivity"]),
                "is_equivalence": not any(v_strong.values()),
            },
            "compatibility": {
                "reflexivity_violations": len(v_comp["reflexivity"]),
                "symmetry_violations": len(v_comp["symmetry"]),
                "transitivity_violations": len(v_comp["transitivity"]),
                "is_equivalence": not any(v_comp.values()),
                "transitive_closure_universal": closure_universal,
                "transitive_closure_classes": closure_classes,
            },
        },
        "minimal_nontransitivity_witness": minimal,
        "no_nontransitivity_at_one_value": no_violation_v1,
        "join_lub_characterisation": {
            "statement": (
                "p ~ q iff {p, q} has an upper bound in the extension order; "
                "then p union q is the unique least upper bound"
            ),
            "upper_bound_checks": len(pms2) * len(pms2),
            "upper_bound_failures": ub_failures,
            "least_upper_bound_checks": join_checks,
            "least_upper_bound_compatible_checks": join_compatible_checks,
            "least_upper_bound_failures": join_failures,
        },
        "congruence_checks": {
            "quadruples_checked": quad_checked,
            "strong_eq_composition_congruence_failures": strong_cong_failures,
            "compatibility_composition_congruence_failures": compat_comp_failures,
            "compatibility_restriction_checked": restrict_checked,
            "compatibility_restriction_failures": restrict_failures,
            "compatibility_is_equivalence": False,
            "compatibility_is_congruence": False,
            "extension_non_monotone_witness": ext_witness,
            "canonicity_failure": canonicity,
        },
    }


def check_residuals_and_coloring():
    adm = core.all_total_maps(2)
    hist = core.all_partial_maps(2)

    pairs = 0
    union_identity_failures = 0
    conflict_formula_failures = 0
    for h in hist:
        for h2 in hist:
            pairs += 1
            inter = set(core.residual_intersection(adm, h, h2))
            if core.pm_compatible(h, h2):
                union = core.pm_union(h, h2)
                if inter != set(core.residual(adm, union)):
                    union_identity_failures += 1
            else:
                conflict = set(core.pm_conflict_points(h, h2))
                predicted = set(
                    c
                    for c in adm
                    if core.pm_compatible(c, h)
                    and core.pm_compatible(c, h2)
                    and not (set(core.pm_domain(c)) & conflict)
                )
                if inter != predicted:
                    conflict_formula_failures += 1

    # Galois connection and closure operator
    h_sets = []
    for r in range(len(hist) + 1):
        for c in combinations(hist, r):
            h_sets.append(tuple(c))
    x_sets = []
    for r in range(len(adm) + 1):
        for c in combinations(adm, r):
            x_sets.append(tuple(c))
    galois_checks = 0
    galois_failures = 0
    phi_cache = {H: set(core.phi(H, adm)) for H in h_sets}
    psi_cache = {X: set(core.psi(hist, adm, X)) for X in x_sets}
    for H in h_sets:
        phiH = phi_cache[H]
        for X in x_sets:
            galois_checks += 1
            if (set(H) <= psi_cache[X]) != (set(X) <= phiH):
                galois_failures += 1

    def cl(X):
        return set(core.phi(core.psi(hist, adm, X), adm))

    closure_extensive = 0
    closure_idempotent = 0
    closure_monotone = 0
    closure_checked = 0
    for X in x_sets:
        closure_checked += 1
        cX = cl(X)
        if not (set(X) <= cX):
            closure_extensive += 1
        if cl(tuple(cX)) != cX:
            closure_idempotent += 1
        for Y in x_sets:
            if set(X) <= set(Y) and not (cX <= cl(Y)):
                closure_monotone += 1

    # colouring instance: residuals are extensions of proper partial colourings
    graph_rows = []
    graph_specs = [
        ("K2", 2, [(0, 1)]),
        ("P3", 3, [(0, 1), (1, 2)]),
        ("K3", 3, [(0, 1), (1, 2), (0, 2)]),
        ("P4", 4, [(0, 1), (1, 2), (2, 3)]),
        ("C4", 4, [(0, 1), (1, 2), (2, 3), (3, 0)]),
    ]
    residual_eq_extension_checked = 0
    residual_eq_extension_failures = 0
    for name, n, edges in graph_specs:
        counts = {}
        for n_colors in (1, 2, 3):
            total = core.proper_colorings(n, n_colors, edges)
            partial = core.proper_partial_colorings(n, n_colors, edges)
            counts[str(n_colors)] = {
                "proper_total_colorings": len(total),
                "proper_partial_colorings": len(partial),
            }
            for p in partial:
                residual_eq_extension_checked += 1
                ext = frozenset(c for c in total if core.pm_extends(c, p))
                res = frozenset(core.residual(total, p))
                if ext != res:
                    residual_eq_extension_failures += 1
        graph_rows.append(
            {"name": name, "n_vars": n, "edges": [list(e) for e in edges], "colorings": counts}
        )

    # witness: path P3 with two colours, compatible partial colourings whose
    # residuals are both nonempty but disjoint
    p3_total = core.proper_colorings(3, 2, [(0, 1), (1, 2)])
    pp = (0, -1, -1)
    qq = (-1, -1, 1)
    path_witness = {
        "graph": "P3 edges [[0,1],[1,2]]",
        "colors": 2,
        "proper_total_colorings": [list(c) for c in p3_total],
        "p": list(pp),
        "q": list(qq),
        "p_compatible_q": core.pm_compatible(pp, qq),
        "residual_p": [list(c) for c in core.residual(p3_total, pp)],
        "residual_q": [list(c) for c in core.residual(p3_total, qq)],
        "residual_intersection": [
            list(c) for c in core.residual_intersection(p3_total, pp, qq)
        ],
    }
    # witness: triangle K3 with two colours, compatible partial colourings, no
    # proper total colouring at all
    k3_total = core.proper_colorings(3, 2, [(0, 1), (1, 2), (0, 2)])
    kp = (0, -1, -1)
    kq = (-1, 0, -1)
    triangle_witness = {
        "graph": "K3 edges [[0,1],[1,2],[0,2]]",
        "colors": 2,
        "proper_total_colorings": [list(c) for c in k3_total],
        "p": list(kp),
        "q": list(kq),
        "p_compatible_q": core.pm_compatible(kp, kq),
        "residual_p": [list(c) for c in core.residual(k3_total, kp)],
    }

    return {
        "residual_identities": {
            "admissible_total_maps": len(adm),
            "history_count": len(hist),
            "pairs_checked": pairs,
            "compatible_union_identity_failures": union_identity_failures,
            "incompatible_conflict_formula_failures": conflict_formula_failures,
            "statement": (
                "h ~ h' implies Res(h) intersect Res(h') = Res(h union h'); "
                "for h not ~ h' every common admissible continuation is "
                "undefined on conflict(h, h')"
            ),
        },
        "galois_connection": {
            "history_subsets": len(h_sets),
            "admissible_subsets": len(x_sets),
            "checks": galois_checks,
            "failures": galois_failures,
            "statement": (
                "Phi(H) = {c in Adm : c ~ h for all h in H}, "
                "Psi(X) = {h : c ~ h for all c in X}; H subset Psi(X) iff X subset Phi(H)"
            ),
            "closure_operator": {
                "subsets_checked": closure_checked,
                "extensive_failures": closure_extensive,
                "idempotent_failures": closure_idempotent,
                "monotone_failures": closure_monotone,
                "statement": "cl(X) = Phi(Psi(X)) is extensive, monotone and idempotent",
            },
        },
        "coloring": {
            "graphs": graph_rows,
            "residual_equals_extension_checked": residual_eq_extension_checked,
            "residual_equals_extension_failures": residual_eq_extension_failures,
            "compatible_but_residuals_disjoint": path_witness,
            "globally_infeasible_residuals_empty": triangle_witness,
        },
    }


# ---------------------------------------------------------------------------
# (b) Constraint hypergraphs: join-tree theorem, hierarchy, acyclicity
# ---------------------------------------------------------------------------


def _boolean_systems(edges, relations_by_edge, nonempty_only=False):
    lists = [list(enumerate(relations_by_edge[e])) for e in edges]
    for combo in product(*lists):
        rels = {edges[i]: combo[i][1] for i in range(len(edges))}
        if nonempty_only and any(not rels[e] for e in edges):
            continue
        yield rels, tuple(combo[i][0] for i in range(len(edges)))


def _pair_hypergraphs():
    pairs = [(0, 1), (0, 2), (1, 2)]
    subsets = []
    for r in range(1, 4):
        for c in combinations(pairs, r):
            subsets.append(tuple(sorted(c)))
    return pairs, subsets


def check_join_tree_and_hierarchy():
    pairs, pair_hypergraphs = _pair_hypergraphs()
    rels_all = {p: core.all_boolean_binary_relations(p) for p in pairs}

    # --- acyclic equivalence: Global <=> SepLocal on every acyclic instance ---
    acyclic_hypergraphs = 0
    acyclic_systems = 0
    acyclic_systems_nonempty = 0
    acyclic_failures = 0
    counts_nonempty = {"Global": 0, "SepLocal": 0, "SepNonempty": 0, "RelEq": 0, "AC": 0}
    strict_rows = {
        "Global_not_RelEq": 0,
        "Global_not_AC": 0,
        "RelEq_not_Global": 0,
        "SepNonempty_not_Global": 0,
    }
    glue_checked = 0
    glue_failures = 0
    glue_example = None
    for edges in pair_hypergraphs:
        jt = core.find_join_tree(edges)
        if jt is None:
            continue
        acyclic_hypergraphs += 1
        for rels, masks in _boolean_systems(edges, rels_all):
            acyclic_systems += 1
            g = bool(core.global_solutions(edges, rels, 3))
            sl = core.local_family_exists(edges, rels, jt)
            if g != sl:
                acyclic_failures += 1
            for fam in core.all_separator_consistent_families(edges, rels, jt):
                glue_checked += 1
                sigma = core.glue_and_check(edges, rels, jt, fam, 3)
                if sigma is None:
                    glue_failures += 1
                elif glue_example is None:
                    glue_example = {
                        "hyperedges": [list(e) for e in edges],
                        "tree": [list(t) for t in jt],
                        "family": {str(list(e)): list(fam[e]) for e in edges},
                        "recovered_assignment": list(sigma),
                    }
            if all(rels[e] for e in edges):
                acyclic_systems_nonempty += 1
                sn = core.separator_relation_nonempty(edges, rels, jt)
                re = core.separator_relation_equal(edges, rels, jt)
                ac = core.arc_consistent(edges, rels)
                counts_nonempty["Global"] += g
                counts_nonempty["SepLocal"] += sl
                counts_nonempty["SepNonempty"] += sn
                counts_nonempty["RelEq"] += re
                counts_nonempty["AC"] += ac
                if g and not re:
                    strict_rows["Global_not_RelEq"] += 1
                if g and not ac:
                    strict_rows["Global_not_AC"] += 1
                if re and not g:
                    strict_rows["RelEq_not_Global"] += 1
                if sn and not g:
                    strict_rows["SepNonempty_not_Global"] += 1

    # --- RIP failure: triangle hypergraph ---
    triangle = ((0, 1), (0, 2), (1, 2))
    triangle_trees = core.all_trees(3)
    tri_systems = 0
    tri_global = 0
    per_tree = []
    witness_masks = None
    for tree in triangle_trees:
        row = {
            "tree": [list(t) for t in tree],
            "rip_holds": core.is_running_intersection(triangle, tree),
            "sep_local": 0,
            "sep_local_not_global": 0,
            "sep_nonempty": 0,
            "sep_nonempty_not_global": 0,
            "rel_eq": 0,
        }
        per_tree.append(row)
    for rels, masks in _boolean_systems(triangle, rels_all):
        tri_systems += 1
        g = bool(core.global_solutions(triangle, rels, 3))
        tri_global += g
        for idx, tree in enumerate(triangle_trees):
            row = per_tree[idx]
            sl = core.local_family_exists(triangle, rels, tree)
            sn = core.separator_relation_nonempty(triangle, rels, tree)
            re = core.separator_relation_equal(triangle, rels, tree)
            row["sep_local"] += sl
            row["sep_nonempty"] += sn
            row["rel_eq"] += re
            if sl and not g:
                row["sep_local_not_global"] += 1
                if witness_masks is None:
                    witness_masks = masks
            if sn and not g:
                row["sep_nonempty_not_global"] += 1
    # decode the first witness masks
    decoded = None
    if witness_masks is not None:
        decoded = {
            "masks": list(witness_masks),
            "edges": [list(e) for e in triangle],
            "relations": {
                str(list(triangle[i])): [
                    list(t) for t in sorted(rels_all[triangle[i]][witness_masks[i]])
                ]
                for i in range(3)
            },
            "global_solutions": 0,
            "sep_local_witnesses": {},
        }
        rels_w = {
            triangle[i]: rels_all[triangle[i]][witness_masks[i]] for i in range(3)
        }
        for tree in triangle_trees:
            fams = core.all_separator_consistent_families(triangle, rels_w, tree)
            if fams:
                fam = fams[0]
                decoded["sep_local_witnesses"][str([list(t) for t in tree])] = {
                    str(list(e)): list(fam[e]) for e in triangle
                }
    triangle_join_tree = core.find_join_tree(triangle)
    triangle_report = {
        "hypergraph": [list(e) for e in triangle],
        "join_tree_exists": triangle_join_tree is not None,
        "rip_holds_for_any_tree": any(
            core.is_running_intersection(triangle, t) for t in triangle_trees
        ),
        "trees_checked": len(triangle_trees),
        "relation_systems": tri_systems,
        "global_solutions_total": tri_global,
        "per_tree": per_tree,
        "witness": decoded,
    }

    # --- structural acyclicity hierarchy (Berge <= alpha <= chordal <= all) ---
    def structural_row(n_vars, max_edges):
        hs = core.all_hypergraphs(n_vars, max_edges)
        row = {
            "n_vars": n_vars,
            "hypergraphs": len(hs),
            "berge_acyclic": 0,
            "alpha_acyclic": 0,
            "chordal_primal": 0,
            "alpha_not_berge": 0,
            "chordal_not_alpha": 0,
            "alpha_not_chordal": 0,
            "berge_not_alpha": 0,
            "witness_alpha_not_berge": None,
            "witness_chordal_not_alpha": None,
        }
        for h in hs:
            b = core.is_berge_acyclic(h)
            a = core.is_alpha_acyclic(h)
            c = core.is_chordal_primal(h)
            row["berge_acyclic"] += b
            row["alpha_acyclic"] += a
            row["chordal_primal"] += c
            if a and not b:
                row["alpha_not_berge"] += 1
                if row["witness_alpha_not_berge"] is None:
                    row["witness_alpha_not_berge"] = [list(e) for e in h]
            if c and not a:
                row["chordal_not_alpha"] += 1
                if row["witness_chordal_not_alpha"] is None:
                    row["witness_chordal_not_alpha"] = [list(e) for e in h]
            if a and not c:
                row["alpha_not_chordal"] += 1
            if b and not a:
                row["berge_not_alpha"] += 1
        return row

    structural = {
        "inclusion": "Berge-acyclic subset alpha-acyclic subset chordal-primal subset all",
        "witnesses": {
            "alpha_not_berge": [[0, 1], [0, 1, 2]],
            "chordal_not_alpha": [[0, 1], [0, 2], [1, 2]],
        },
        "universe_n3_max3_edges": structural_row(3, 3),
        "universe_n4_max3_edges": structural_row(4, 3),
    }

    # --- declared 4-variable consistency-hierarchy witnesses ---
    # W1: AC holds, SepLocal/SepNonempty/RelEq/Global fail (separator of size 2)
    w1_edges = ((0, 1, 2), (1, 2, 3))
    w1_tree = ((0, 1),)
    w1_r1 = frozenset(
        (a, b, c) for a, b, c in product((0, 1), repeat=3) if b == c
    )
    w1_r2 = frozenset(
        (b, c, d) for b, c, d in product((0, 1), repeat=3) if b != c
    )
    w1_rels = {w1_edges[0]: w1_r1, w1_edges[1]: w1_r2}
    w1_report = {
        "hyperedges": [list(e) for e in w1_edges],
        "tree": [list(t) for t in w1_tree],
        "relations": {
            "R012": [[a, b, c] for a, b, c in sorted(w1_r1)],
            "R123": [[b, c, d] for b, c, d in sorted(w1_r2)],
        },
        "rip_holds": core.is_running_intersection(w1_edges, w1_tree),
        "global": bool(core.global_solutions(w1_edges, w1_rels, 4)),
        "sep_local": core.local_family_exists(w1_edges, w1_rels, w1_tree),
        "rel_eq": core.separator_relation_equal(w1_edges, w1_rels, w1_tree),
        "sep_nonempty": core.separator_relation_nonempty(w1_edges, w1_rels, w1_tree),
        "arc_consistent": core.arc_consistent(w1_edges, w1_rels),
        "statement": "AC holds but RelEq, SepLocal, SepNonempty and Global fail",
    }

    # W2: SepNonempty holds under RIP but Global fails (separator variables clash)
    w2_edges = ((0, 1), (1, 2), (2, 3))
    w2_tree = ((0, 1), (1, 2))
    w2_r1 = frozenset((a, 0) for a in (0, 1))  # x1 = 0
    w2_r2 = frozenset((b, c) for b, c in ((0, 0), (1, 1)))  # x1 = x2
    w2_r3 = frozenset((c, d) for d in (0, 1) for c in (1,))  # x2 = 1
    w2_rels = {w2_edges[0]: w2_r1, w2_edges[1]: w2_r2, w2_edges[2]: w2_r3}
    w2_report = {
        "hyperedges": [list(e) for e in w2_edges],
        "tree": [list(t) for t in w2_tree],
        "rip_holds": core.is_running_intersection(w2_edges, w2_tree),
        "global": bool(core.global_solutions(w2_edges, w2_rels, 4)),
        "sep_local": core.local_family_exists(w2_edges, w2_rels, w2_tree),
        "sep_nonempty": core.separator_relation_nonempty(w2_edges, w2_rels, w2_tree),
        "rel_eq": core.separator_relation_equal(w2_edges, w2_rels, w2_tree),
        "arc_consistent": core.arc_consistent(w2_edges, w2_rels),
        "statement": "under RIP SepNonempty holds but SepLocal and Global fail",
    }

    # W3: AC fails while SepNonempty holds (boolean projections intersect only)
    w3_edges = ((0, 1), (1, 2))
    w3_tree = ((0, 1),)
    w3_r1 = frozenset([(0, 0)])
    w3_r2 = frozenset([(0, 1), (1, 1)])
    w3_rels = {w3_edges[0]: w3_r1, w3_edges[1]: w3_r2}
    w3_report = {
        "hyperedges": [list(e) for e in w3_edges],
        "tree": [list(t) for t in w3_tree],
        "global": bool(core.global_solutions(w3_edges, w3_rels, 4)),
        "sep_local": core.local_family_exists(w3_edges, w3_rels, w3_tree),
        "sep_nonempty": core.separator_relation_nonempty(w3_edges, w3_rels, w3_tree),
        "arc_consistent": core.arc_consistent(w3_edges, w3_rels),
        "statement": "SepNonempty holds while AC fails",
    }

    # --- execution DAG acyclicity vs constraint hypergraph acyclicity ---
    def dag_acyclic(n_nodes, dag_edges):
        indeg = [0] * n_nodes
        adj = {i: [] for i in range(n_nodes)}
        for a, b in dag_edges:
            adj[a].append(b)
            indeg[b] += 1
        stack = [i for i in range(n_nodes) if indeg[i] == 0]
        seen = 0
        while stack:
            u = stack.pop()
            seen += 1
            for v in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    stack.append(v)
        return seen == n_nodes

    # D1: execution DAG acyclic (topological order a<b<c with transitive edge)
    #     but constraint hypergraph is the triangle (no join tree)
    d1_dag_edges = [(0, 1), (1, 2), (0, 2)]
    d1_hyper = ((0, 1), (1, 2), (0, 2))
    d1 = {
        "execution_dag_nodes": 3,
        "execution_dag_edges": [[0, 1], [1, 2], [0, 2]],
        "execution_dag_acyclic": dag_acyclic(3, d1_dag_edges),
        "constraint_hyperedges": [list(e) for e in d1_hyper],
        "constraint_hypergraph_alpha_acyclic": core.is_alpha_acyclic(d1_hyper),
        "constraint_primal_chordal": core.is_chordal_primal(d1_hyper),
    }
    # relative-event DAG acyclic, scopes {a,b},{b,c},{c,a} cyclic
    d1b = {
        "execution_dag_nodes": 3,
        "execution_dag_edges": [],
        "execution_dag_acyclic": dag_acyclic(3, []),
        "vertex_input_scopes": [[0, 1], [1, 2], [2, 0]],
        "constraint_hypergraph_alpha_acyclic": core.is_alpha_acyclic(
            ((0, 1), (1, 2), (0, 2))
        ),
    }
    # D2: execution graph has a cycle (self-loop and 2-cycle) while the
    #     constraint hypergraph is a single hyperedge (trivially acyclic)
    d2_selfloop = {
        "execution_nodes": 1,
        "execution_edges": [[0, 0]],
        "execution_graph_acyclic": dag_acyclic(1, [(0, 0)]),
        "constraint_hyperedges": [[0]],
        "constraint_hypergraph_alpha_acyclic": core.is_alpha_acyclic(((0,),)),
    }
    d2_2cycle = {
        "execution_nodes": 2,
        "execution_edges": [[0, 1], [1, 0]],
        "execution_graph_acyclic": dag_acyclic(2, [(0, 1), (1, 0)]),
        "constraint_hyperedges": [[0, 1]],
        "constraint_hypergraph_alpha_acyclic": core.is_alpha_acyclic(((0, 1),)),
    }

    # exhaustive inclusion checks over all pair-hypergraph systems and trees
    inclusion_counts = {
        "systems_scanned": 0,
        "Global_not_SepLocal": 0,
        "Global_not_SepNonempty": 0,
        "SepLocal_not_SepNonempty": 0,
        "RelEq_not_SepLocal": 0,
        "under_RIP_RelEq_not_AC": 0,
    }
    for edges in pair_hypergraphs:
        cand_trees = core.all_trees(len(edges))
        for rels, _masks in _boolean_systems(edges, rels_all):
            inclusion_counts["systems_scanned"] += 1
            g = bool(core.global_solutions(edges, rels, 3))
            for tree in cand_trees:
                sl = core.local_family_exists(edges, rels, tree)
                sn = core.separator_relation_nonempty(edges, rels, tree)
                re = core.separator_relation_equal(edges, rels, tree)
                if g and not sl:
                    inclusion_counts["Global_not_SepLocal"] += 1
                if g and not sn:
                    inclusion_counts["Global_not_SepNonempty"] += 1
                if sl and not sn:
                    inclusion_counts["SepLocal_not_SepNonempty"] += 1
                if re and not sl:
                    inclusion_counts["RelEq_not_SepLocal"] += 1
                if core.is_running_intersection(edges, tree) and re:
                    if not core.arc_consistent(edges, rels):
                        inclusion_counts["under_RIP_RelEq_not_AC"] += 1

    return {
        "acyclic_equivalence": {
            "statement": (
                "for a hypergraph with a join tree T: Global <=> SepLocal(T); "
                "the gluing construction recovers a global solution"
            ),
            "acyclic_hypergraphs": acyclic_hypergraphs,
            "relation_systems_enumerated": acyclic_systems,
            "global_sep_local_failures": acyclic_failures,
            "glue_witnesses_checked": glue_checked,
            "glue_failures": glue_failures,
            "glue_example": glue_example,
            "nonempty_relation_systems": acyclic_systems_nonempty,
            "nonempty_condition_counts": counts_nonempty,
            "nonempty_strictness": strict_rows,
        },
        "rip_failure_triangle": triangle_report,
        "hierarchy": {
            "structural": structural,
            "consistency": {
                "inclusion_summary": {
                    "unconditional": [
                        "Global => SepLocal(T)",
                        "SepLocal(T) => SepNonempty(T)",
                        "RelEq(T) => SepLocal(T)",
                    ],
                    "under_running_intersection": [
                        "Global <=> SepLocal(T)",
                        "RelEq(T) => AC",
                    ],
                    "incomparable_declared_witnesses": [
                        "AC and SepLocal(T) are incomparable (W1: AC holds, SepLocal fails)",
                        "AC and SepNonempty(T) are incomparable (W1 vs W3)",
                        "Global and AC are incomparable (bounded family: Global not AC; W1: AC not Global)",
                    ],
                },
                "inclusion_checks": inclusion_counts,
                "witness_ac_not_sep_local": w1_report,
                "witness_sep_nonempty_not_global_under_rip": w2_report,
                "witness_sep_nonempty_not_ac": w3_report,
                "bounded_pair_family_counts": {
                    "note": "n=3, all three pair hyperedges, nonempty boolean relations, acyclic subfamilies",
                    "systems": acyclic_systems_nonempty,
                    "counts": counts_nonempty,
                    "strictness": strict_rows,
                },
            },
            "execution_dag_vs_constraint_hypergraph": {
                "statement": (
                    "execution DAG acyclicity and constraint-hypergraph "
                    "alpha-acyclicity are logically incomparable"
                ),
                "acyclic_dag_cyclic_hypergraph": d1,
                "acyclic_dag_cyclic_scopes": d1b,
                "cyclic_execution_acyclic_hypergraph_selfloop": d2_selfloop,
                "cyclic_execution_acyclic_hypergraph_2cycle": d2_2cycle,
            },
        },
    }


# ---------------------------------------------------------------------------
# (c) Contextual equivalence and serial modular composition with conversions
# ---------------------------------------------------------------------------

TYPES = ("raw", "dual", "encoded", "packed")

CONVERSION_COSTS = {
    ("raw", "dual"): Fraction(1, 2),
    ("dual", "raw"): Fraction(3, 2),
    ("raw", "encoded"): Fraction(2),
    ("encoded", "raw"): Fraction(2),
    ("raw", "packed"): Fraction(6),
    ("packed", "raw"): Fraction(6),
    ("dual", "encoded"): Fraction(1),
    ("encoded", "dual"): Fraction(1),
    ("dual", "packed"): Fraction(4),
    ("packed", "dual"): Fraction(4),
    ("encoded", "packed"): Fraction(1),
    ("packed", "encoded"): Fraction(3),
}


def _build_libraries():
    f1 = (0, 0, 1)
    f2 = (1, 2, 0)
    f = core.pm_compose(f1, f2)  # f2 o f1
    bypass = (1, 2, 2)
    sealed = [
        core.make_module("M1", "raw", "raw", f1, 2),
        core.make_module("M2", "raw", "raw", f2, 3),
    ]
    fusion = sealed + [core.make_module("Mfused", "raw", "raw", f, 2)]
    bypass_lib = sealed + [core.make_module("Mbypass", "raw", "raw", bypass, 1)]
    return f1, f2, f, bypass, sealed, fusion, bypass_lib


def check_contextual_minplus():
    wc = core.minplus_closure(TYPES, CONVERSION_COSTS)
    carrier = 3
    f1, f2, f, bypass, sealed, fusion_lib, bypass_lib = _build_libraries()

    k_sealed, states, _idx, _edges = core.compute_K_table(
        carrier, TYPES, wc, sealed
    )
    k_fusion, _, _, _ = core.compute_K_table(carrier, TYPES, wc, fusion_lib)
    k_bypass, _, _, _ = core.compute_K_table(carrier, TYPES, wc, bypass_lib)

    # K_id equals the conversion closure on declared libraries
    id_map = core.pm_identity(carrier)
    kid_failures = 0
    for a in TYPES:
        for b in TYPES:
            if k_sealed[(id_map, a, b)] != wc[(a, b)]:
                kid_failures += 1

    # Theorem C1: for every intermediate type tau,
    # K_{G2 o G1}(a, b) <= K_{G1}(a, tau) + K_{G2}(tau, b)
    pms = core.all_partial_maps(carrier)
    c1_checks = 0
    c1_total_terms = 0
    c1_failures = 0
    for g1 in pms:
        for g2 in pms:
            h = core.pm_compose(g1, g2)
            for a in TYPES:
                for b in TYPES:
                    for tau in TYPES:
                        c1_total_terms += 1
                        x = k_sealed[(g1, a, tau)]
                        y = k_sealed[(g2, tau, b)]
                        if x is None or y is None:
                            continue
                        c1_checks += 1
                        kh = k_sealed[(h, a, b)]
                        if kh is None or kh > x + y:
                            c1_failures += 1

    # modular min-plus bound M for the declared factorization f = f2 o f1
    m_terms = {}
    for tau in TYPES:
        x = k_sealed[(f1, "raw", tau)]
        y = k_sealed[(f2, tau, "raw")]
        if x is not None and y is not None:
            m_terms[tau] = x + y
    m_bound = min(m_terms.values())

    # optimal path in the sealed library passes through behavior f1
    cost_opt, path = core.optimal_behavior_paths(
        carrier, TYPES, wc, sealed, f, "raw", "raw"
    )
    behaviors_on_path = [list(beh) for _lbl, beh, _t, _w in path]

    # shared-state macro: two module instances share one state cell
    logic_cost = Fraction(1) + Fraction(2)
    private_state_cost = Fraction(1) + Fraction(1)
    shared_state_cost = logic_cost + Fraction(1)
    sealed_serial_cost = k_sealed[(f, "raw", "raw")]
    shared_state = {
        "description": (
            "two module instances M1 and M2 share one declared state cell "
            "instead of owning two private cells; not expressible as a serial chain"
        ),
        "logic_cost": fs(logic_cost),
        "private_state_costs_in_serial": fs(private_state_cost),
        "shared_state_macro_cost": fs(shared_state_cost),
        "serial_min_cost_in_sealed_library": fs(sealed_serial_cost),
        "macro_strictly_below_serial": shared_state_cost < sealed_serial_cost,
    }

    # ---- contextual equivalence ----
    # behaviour separation at equal scalar cost (carrier 3)
    r_beh = core.pm_identity(3)
    s_beh = (1, 0, 2)
    backend = (0, 1, 1)
    behav_sep = {
        "module_R": {"behavior": list(r_beh), "in_type": "raw", "out_type": "raw", "cost": "1"},
        "module_S": {"behavior": list(s_beh), "in_type": "raw", "out_type": "raw", "cost": "1"},
        "backend": list(backend),
        "closed_R": list(core.pm_compose(r_beh, backend)),
        "closed_S": list(core.pm_compose(s_beh, backend)),
        "equal_scalar_cost": True,
        "separated_by_context": core.pm_compose(r_beh, backend)
        != core.pm_compose(s_beh, backend),
    }

    # cost separation at equal scalar cost and equal behaviour (carrier 2)
    id2 = core.pm_identity(2)
    p_cost = wc[("raw", "raw")] + Fraction(1) + wc[("raw", "raw")]
    q_cost = wc[("raw", "dual")] + Fraction(1) + wc[("dual", "raw")]
    cost_sep = {
        "context": {"ext_in": "raw", "ext_out": "raw", "post": "identity"},
        "module_P": {"behavior": list(id2), "in_type": "raw", "out_type": "raw", "cost": "1"},
        "module_Q": {"behavior": list(id2), "in_type": "dual", "out_type": "dual", "cost": "1"},
        "equal_scalar_cost": True,
        "equal_logical_behaviour": True,
        "context_cost_P": fs(p_cost),
        "context_cost_Q": fs(q_cost),
        "separated_by_context": p_cost != q_cost,
    }

    # behavioural equivalence is a congruence for serial composition and backend
    pms2 = core.all_partial_maps(2)
    cong_checks = 0
    cong_failures = 0
    for fmap in pms2:
        for gmap in pms2:
            for hmap in pms2:
                cong_checks += 2
                if core.pm_strong_eq(fmap, gmap):
                    if not core.pm_strong_eq(
                        core.pm_compose(fmap, hmap), core.pm_compose(gmap, hmap)
                    ):
                        cong_failures += 1
                    if not core.pm_strong_eq(
                        core.pm_compose(hmap, fmap), core.pm_compose(hmap, gmap)
                    ):
                        cong_failures += 1

    # declared context family: contextual equivalence is an equivalence relation
    modules = [
        {"name": "P", "in_type": "raw", "out_type": "raw", "behavior": id2, "cost": Fraction(1)},
        {"name": "Q", "in_type": "dual", "out_type": "dual", "behavior": id2, "cost": Fraction(1)},
        {"name": "R", "in_type": "raw", "out_type": "raw", "behavior": (0, 0), "cost": Fraction(1)},
        {"name": "S", "in_type": "raw", "out_type": "raw", "behavior": (1, 0), "cost": Fraction(1)},
    ]
    contexts = [
        {"name": "C_id", "ext_in": "raw", "ext_out": "raw", "post": id2},
        {"name": "C_dual", "ext_in": "raw", "ext_out": "raw", "post": (0, 1)},
    ]

    def apply_context(ctx, m):
        cost = (
            wc[(ctx["ext_in"], m["in_type"])]
            + m["cost"]
            + wc[(m["out_type"], ctx["ext_out"])]
        )
        beh = core.pm_compose(m["behavior"], ctx["post"])
        return beh, cost

    def ctx_equiv(m1, m2):
        for ctx in contexts:
            b1, c1 = apply_context(ctx, m1)
            b2, c2 = apply_context(ctx, m2)
            if b1 != b2 or c1 != c2:
                return False
        return True

    equivalence_violations = 0
    for m1 in modules:
        if not ctx_equiv(m1, m1):
            equivalence_violations += 1
        for m2 in modules:
            if ctx_equiv(m1, m2) != ctx_equiv(m2, m1):
                equivalence_violations += 1
            for m3 in modules:
                if ctx_equiv(m1, m2) and ctx_equiv(m2, m3) and not ctx_equiv(m1, m3):
                    equivalence_violations += 1
    behavioural_implies_ctx = all(
        (
            not (
                core.pm_strong_eq(m1["behavior"], m2["behavior"])
                and m1["in_type"] == m2["in_type"]
                and m1["out_type"] == m2["out_type"]
                and m1["cost"] == m2["cost"]
            )
        )
        or ctx_equiv(m1, m2)
        for m1 in modules
        for m2 in modules
    )
    equal_behaviour_not_ctx = [
        [m1["name"], m2["name"]]
        for m1 in modules
        for m2 in modules
        if core.pm_strong_eq(m1["behavior"], m2["behavior"])
        and not ctx_equiv(m1, m2)
    ]
    equal_scalar_not_ctx = [
        [m1["name"], m2["name"]]
        for m1 in modules
        for m2 in modules
        if m1["cost"] == m2["cost"] and not ctx_equiv(m1, m2)
    ]

    return {
        "types": list(TYPES),
        "conversion_costs": {
            f"{a}->{b}": fs(CONVERSION_COSTS[(a, b)])
            for (a, b) in CONVERSION_COSTS
        },
        "conversion_closure": {
            f"{a}->{b}": fs(wc[(a, b)]) for a in TYPES for b in TYPES
        },
        "logical_carrier_size": carrier,
        "states": len(states),
        "sealed_library": {
            "modules": [
                {
                    "name": m["name"],
                    "in_type": m["in_type"],
                    "out_type": m["out_type"],
                    "behavior": list(m["behavior"]),
                    "cost": fs(m["cost"]),
                }
                for m in sealed
            ],
            "F1": list(f1),
            "F2": list(f2),
            "F": list(f),
            "K_F1_raw_raw": fs(k_sealed[(f1, "raw", "raw")]),
            "K_F2_raw_raw": fs(k_sealed[(f2, "raw", "raw")]),
            "K_F_raw_raw": fs(k_sealed[(f, "raw", "raw")]),
            "M_minplus_bound_raw_raw": fs(m_bound),
            "M_terms": {t: fs(v) for t, v in m_terms.items()},
            "sealed_equality_K_equals_M": k_sealed[(f, "raw", "raw")] == m_bound,
            "optimal_path_cost": fs(cost_opt),
            "optimal_path_behaviors": behaviors_on_path,
            "optimal_path_passes_through_F1": [list(f1) in behaviors_on_path][0],
        },
        "minplus_theorem_checks": {
            "K_id_equals_conversion_closure_failures": kid_failures,
            "C1_intermediate_type_checks": c1_checks,
            "C1_total_terms": c1_total_terms,
            "C1_failures": c1_failures,
        },
        "strict_gaps": {
            "modular_minplus_bound_M": fs(m_bound),
            "fusion": {
                "module": "Mfused",
                "behavior": list(f),
                "cost": "2",
                "K_F_raw_raw": fs(k_fusion[(f, "raw", "raw")]),
                "strictly_below_M": k_fusion[(f, "raw", "raw")] < m_bound,
            },
            "bypass": {
                "module": "Mbypass",
                "behavior": list(bypass),
                "cost": "1",
                "bypass_composes_with_F1_to_F": list(core.pm_compose(f1, bypass))
                == list(f),
                "K_F_raw_raw": fs(k_bypass[(f, "raw", "raw")]),
                "strictly_below_M": k_bypass[(f, "raw", "raw")] < m_bound,
            },
            "shared_state": shared_state,
        },
        "contextual_equivalence": {
            "behaviour_separation_equal_scalar_cost": behav_sep,
            "cost_separation_equal_scalar_cost_equal_behaviour": cost_sep,
            "behavioural_congruence_checks": cong_checks,
            "behavioural_congruence_failures": cong_failures,
            "declared_module_family": [
                {
                    "name": m["name"],
                    "behavior": list(m["behavior"]),
                    "in_type": m["in_type"],
                    "out_type": m["out_type"],
                    "cost": fs(m["cost"]),
                }
                for m in modules
            ],
            "contextual_equivalence_relation_violations": equivalence_violations,
            "behavioural_same_type_cost_implies_contextual": behavioural_implies_ctx,
            "equal_behaviour_not_contextually_equivalent": equal_behaviour_not_ctx,
            "equal_scalar_cost_not_contextually_equivalent": equal_scalar_not_ctx,
        },
    }


# ---------------------------------------------------------------------------
# (d) Pareto resource composition
# ---------------------------------------------------------------------------


def _small_fronts(max_points, coord_max):
    profiles = [(d, s) for d in range(coord_max + 1) for s in range(coord_max + 1)]
    out = []
    for k in range(1, max_points + 1):
        for comb in combinations(profiles, k):
            if tuple(sorted(comb)) == core.pareto_front(comb):
                out.append(tuple(sorted(comb)))
    return out


def check_pareto():
    rules = {
        "serial_reuse": core.rule_serial_reuse,
        "parallel": core.rule_parallel,
        "additive": core.rule_additive,
    }
    profiles = [(d, s) for d in range(CAPS["pareto_profile_coord_max"] + 1) for s in range(CAPS["pareto_profile_coord_max"] + 1)]
    fronts = _small_fronts(CAPS["pareto_front_max_points"], CAPS["pareto_profile_coord_max"])

    algebra = {}
    for name, rule in rules.items():
        assoc_fail = 0
        comm_fail = 0
        for a in profiles:
            for b in profiles:
                if rule(a, b) != rule(b, a):
                    comm_fail += 1
                for c in profiles:
                    if rule(rule(a, b), c) != rule(a, rule(b, c)):
                        assoc_fail += 1
        algebra[name] = {
            "associativity_failures": assoc_fail,
            "commutativity_failures": comm_fail,
            "identity": [0, 0],
        }

    # front-suffices lemma on a tiny universe
    tiny = [(0, 1), (1, 0), (1, 1), (2, 0)]
    tiny_subsets = [
        tuple(sorted(c))
        for r in range(1, len(tiny) + 1)
        for c in combinations(tiny, r)
    ]
    front_suffices = {}
    for name, rule in rules.items():
        checks = 0
        failures = 0
        for A in tiny_subsets:
            for B in tiny_subsets:
                checks += 1
                direct = core.pareto_front(rule(p, q) for p in A for q in B)
                via = core.compose_fronts(
                    core.pareto_front(A), core.pareto_front(B), rule
                )
                if direct != via:
                    failures += 1
        front_suffices[name] = {"checks": checks, "failures": failures}

    # masking: strict dominance not preserved strictly by the parallel rule
    p = (2, 2)
    pp = (3, 2)
    q = (5, 0)
    masking = {
        "p": list(p),
        "p_upper": list(pp),
        "q": list(q),
        "p_dominated_by_p_upper": core.pareto_dominates(pp, p),
        "rule_parallel_p_q": list(core.rule_parallel(p, q)),
        "rule_parallel_p_upper_q": list(core.rule_parallel(pp, q)),
        "equal_after_composition": core.rule_parallel(p, q)
        == core.rule_parallel(pp, q),
    }

    # unsupported Pareto point
    unsupported_pts = [(0, 5), (3, 3), (5, 0)]
    weights_where_point_wins = []
    for lam in range(0, 11):
        for mu in range(0, 11):
            if lam == 0 and mu == 0:
                continue
            best = None
            winners = []
            for pt in unsupported_pts:
                val = lam * pt[0] + mu * pt[1]
                if best is None or val < best:
                    best = val
                    winners = [pt]
                elif val == best:
                    winners.append(pt)
            if (3, 3) in winners:
                weights_where_point_wins.append([lam, mu])
    unsupported = {
        "points": [list(pt) for pt in unsupported_pts],
        "pareto_front": [list(pt) for pt in core.pareto_front(unsupported_pts)],
        "point": [3, 3],
        "weights_range": [0, 10],
        "weights_making_point_optimal": weights_where_point_wins,
        "point_is_pareto_optimal": (3, 3) in core.pareto_front(unsupported_pts),
        "point_is_supported": bool(weights_where_point_wins),
        "convex_hull_segment_at_depth_3_height": "2 (point (3,3) is strictly above)",
        "statement": (
            "Pareto point (3,3) of {(0,5),(3,3),(5,0)} is never a weighted-sum "
            "minimiser for any nonnegative integer weights, hence unsupported"
        ),
    }

    # per-module scalarisation failure for the parallel rule
    a_front = ((1, 0),)
    b_front = ((0, 1), (1, 0))
    wts = (2, 1)
    true_best = core.scalarised_min(
        core.compose_fronts(a_front, b_front, core.rule_parallel), wts
    )
    local_min_a = core.scalarised_min(a_front, wts)
    local_min_b = core.scalarised_min(b_front, wts)
    chosen_b = min(
        b_front, key=lambda pt: (2 * pt[0] + pt[1], pt)
    )
    local_composite = core.rule_parallel(a_front[0], chosen_b)
    local_composite_cost = 2 * local_composite[0] + local_composite[1]
    scalarisation_failure = {
        "A": [list(pt) for pt in a_front],
        "B": [list(pt) for pt in b_front],
        "weights": list(wts),
        "per_module_min_A": fs(local_min_a),
        "per_module_min_B": fs(local_min_b),
        "per_module_chosen_B": list(chosen_b),
        "composed_from_local_choices": list(local_composite),
        "local_scalarised_composite_cost": local_composite_cost,
        "true_composite_front": [
            list(pt) for pt in core.compose_fronts(a_front, b_front, core.rule_parallel)
        ],
        "true_composite_scalarised_min": fs(true_best),
        "sum_of_per_module_minima": fs(local_min_a + local_min_b),
        "failure": Fraction(local_composite_cost) > true_best,
        "statement": (
            "minimising each factor's scalar cost independently (2+1=3) misses "
            "the composite optimum (2), so additive scalarisation is not exact"
        ),
    }

    # scalarised lower bounds for the parallel rule (max depth, sum space)
    def int_scalar_min(points, wd, ws):
        return min(wd * d + ws * s for d, s in points)

    def half_scalar_min(points, wd, ws):
        # min over p of (wd/2)*d + ws*s, returned doubled as an integer
        return min(wd * d + 2 * ws * s for d, s in points)

    lb_checks = 0
    lb_violations = 0
    lb_strict = None
    for A in fronts:
        for B in fronts:
            comp_front = core.compose_fronts(A, B, core.rule_parallel)
            for wd in range(1, 4):
                for ws in range(1, 4):
                    lb_checks += 1
                    true = int_scalar_min(comp_front, wd, ws)
                    b1 = int_scalar_min(A, wd, ws) + int_scalar_min(B, 0, ws)
                    b2 = int_scalar_min(A, 0, ws) + int_scalar_min(B, wd, ws)
                    b3_sum = half_scalar_min(A, wd, ws) + half_scalar_min(B, wd, ws)
                    b3 = Fraction(b3_sum, 2)
                    lb = max(Fraction(b1), Fraction(b2), b3)
                    if lb > true:
                        lb_violations += 1
                    if lb < true and lb_strict is None:
                        lb_strict = {
                            "A": [list(pt) for pt in A],
                            "B": [list(pt) for pt in B],
                            "weights": [wd, ws],
                            "lower_bound": fs(lb),
                            "true_minimum": fs(Fraction(true)),
                        }
    lower_bounds = {
        "statement": (
            "for p in A, q in B, wd*max(d_p,d_q)+ws*(s_p+s_q) >= "
            "wd*d_p+ws*s_p+ws*s_q, so LB = max(min_A(wd*d+ws*s)+min_B(ws*s), "
            "min_A(ws*s)+min_B(wd*d+ws*s), min_A(wd*d/2+ws*s)+min_B(wd*d/2+ws*s)) "
            "is a valid lower bound"
        ),
        "checks": lb_checks,
        "violations": lb_violations,
        "strictness_witness": lb_strict,
        "non_tight": lb_strict is not None,
    }

    # equal scalar sum but Pareto incomparable
    equal_sum = {
        "p": [1, 4],
        "q": [3, 2],
        "scalar_sums": [5, 5],
        "p_dominates_q": core.pareto_dominates((1, 4), (3, 2)),
        "q_dominates_p": core.pareto_dominates((3, 2), (1, 4)),
    }

    # frontier size behaviour
    two_front = ((0, 1), (1, 0))
    additive_front = core.compose_fronts(two_front, two_front, core.rule_additive)
    collapse_front = core.compose_fronts(((1, 0),), two_front, core.rule_parallel)
    frontier_sizes = {
        "factors": [list(pt) for pt in two_front],
        "factor_size": 2,
        "additive_composition_front": [list(pt) for pt in additive_front],
        "additive_front_size": len(additive_front),
        "additive_front_larger_than_factor": len(additive_front) > 2,
        "parallel_collapse_front": [list(pt) for pt in collapse_front],
        "parallel_collapse_size": len(collapse_front),
        "parallel_collapse_smaller_than_product": len(collapse_front) < 4,
    }

    return {
        "rules": {
            "serial_reuse": "(d1+d2, max(s1,s2))",
            "parallel": "(max(d1,d2), s1+s2)",
            "additive": "(d1+d2, s1+s2)",
        },
        "algebra": algebra,
        "pareto_fronts_considered": len(fronts),
        "front_suffices_lemma": front_suffices,
        "masking_strict_dominance": masking,
        "unsupported_pareto_point": unsupported,
        "per_module_scalarisation_failure": scalarisation_failure,
        "scalarised_lower_bounds": lower_bounds,
        "equal_scalar_sum_incomparable": equal_sum,
        "frontier_sizes": frontier_sizes,
    }


# ---------------------------------------------------------------------------
# Theorems, naive claims, open problems, checks
# ---------------------------------------------------------------------------


def build_theorems():
    return [
        {
            "id": "T1",
            "name": "Partial-map relations: domain/value equality and compatibility",
            "status": "proved",
            "statement": (
                "On finite partial maps over a carrier X: ==_d (domain plus value "
                "equality) is an equivalence relation; ~ (agreement where both "
                "defined) is reflexive and symmetric but not transitive whenever "
                "|X|>=1 and |V|>=2, with minimal witness X={0}, V={0,1}, "
                "empty ~ {0->0}, empty ~ {0->1}, {0->0} not~ {0->1}. In the "
                "extension order <=_ext, p ~ q iff {p,q} has an upper bound, and "
                "then p union q is the unique least upper bound."
            ),
            "hypotheses": "finite nonempty carrier X, finite value set V",
            "certificate": "certificates.partial_maps",
        },
        {
            "id": "T2",
            "name": "Congruence and canonicity failure",
            "status": "proved",
            "statement": (
                "==_d is a congruence for partial composition; ~ is preserved by "
                "partial composition on overlaps and by restriction to subdomains; "
                "~ is not an equivalence (hence not a congruence), its transitive "
                "closure is universal on finite partial maps (via the empty map), "
                "so no quotient value function is well-defined (canonicity fails); "
                "extension does not preserve compatibility."
            ),
            "hypotheses": "finite carrier; composition of partial maps; empty map allowed",
            "certificate": "certificates.partial_maps.congruence_checks",
        },
        {
            "id": "T3",
            "name": "Residuals as compatibility neighbourhoods and colouring",
            "status": "proved",
            "statement": (
                "For a declared admissible set Adm, Res(h) = {c in Adm : c ~ h}. "
                "If h ~ h' then Res(h union h') = Res(h) intersect Res(h'); if "
                "h not~ h' every common continuation is undefined on conflict(h,h'). "
                "The pair (Phi, Psi) is a Galois connection and cl(X) = Phi(Psi(X)) "
                "is an extensive, monotone, idempotent closure operator. With Adm "
                "the proper total colourings of a finite graph, Res(p) is exactly "
                "the set of proper total colourings extending the proper partial "
                "colouring p; compatible partial colourings need not have a common "
                "extension (P3 with two colours)."
            ),
            "hypotheses": "finite carrier, finite Adm; graphs with finite colour set",
            "certificate": "certificates.residuals_coloring",
        },
        {
            "id": "T4",
            "name": "Join-tree gluing theorem (constructive witness recovery)",
            "status": "proved",
            "statement": (
                "Let H be a finite constraint hypergraph with a join tree T "
                "(running intersection property). Then H has a global solution iff "
                "there exists a separator-consistent local family on T; the "
                "gluing construction sigma(v) = sigma_S(v) for any hyperedge S "
                "containing v is well-defined and recovers a global solution, and "
                "every global solution arises this way."
            ),
            "hypotheses": "finite hypergraph with running intersection tree T; finite relations",
            "certificate": "certificates.join_tree.acyclic_equivalence",
        },
        {
            "id": "T5",
            "name": "RIP failure and acyclicity distinctions",
            "status": "proved",
            "statement": (
                "Without running intersection, separator-consistent local families "
                "need not glue: the triangle hypergraph {{0,1},{0,2},{1,2}} admits "
                "no join tree and for each candidate tree there are relation systems "
                "with a separator-consistent local family but no global solution. "
                "Execution-DAG acyclicity and constraint-hypergraph alpha-acyclicity "
                "are logically incomparable (both implications have exact witnesses)."
            ),
            "hypotheses": "declared finite hypergraphs and DAGs at declared caps",
            "certificate": "certificates.join_tree.rip_failure_triangle",
        },
        {
            "id": "T6",
            "name": "Acyclicity and consistency hierarchy inclusions",
            "status": "proved",
            "statement": (
                "Structural classes: Berge-acyclic subset alpha-acyclic (join tree) "
                "subset chordal-primal subset all finite hypergraphs, all strict. "
                "Consistency notions: unconditionally Global => SepLocal(T) => "
                "SepNonempty(T) and RelEq(T) => SepLocal(T); under running "
                "intersection Global <=> SepLocal(T) and RelEq(T) => AC. AC is "
                "incomparable with SepLocal(T), SepNonempty(T) and Global, each "
                "with a declared exact witness."
            ),
            "hypotheses": "declared finite universe; declared 4-variable witnesses",
            "certificate": "certificates.join_tree.hierarchy",
        },
        {
            "id": "T7",
            "name": "Contextual equivalence and scalar-cost incompleteness",
            "status": "proved",
            "statement": (
                "Behavioural equivalence at a type is an equivalence relation and a "
                "congruence for serial composition and declaration of backend "
                "contexts. Contextual equivalence over a declared context family is "
                "an equivalence relation; behavioural equality together with equal "
                "type and equal scalar cost implies it, but equal scalar cost does "
                "not: two modules with equal scalar cost 1 and equal logical "
                "behaviour are separated by an external-boundary context whose "
                "conversion costs are 1 and 3."
            ),
            "hypotheses": "declared finite conversion costs, module family and contexts",
            "certificate": "certificates.contextual_minplus.contextual_equivalence",
        },
        {
            "id": "T8",
            "name": "K_F(a,b) and the exact min-plus composition theorem",
            "status": "proved",
            "statement": (
                "K_F(a,b) is the exact minimum cost of a serial chain of modules "
                "and conversions realizing logical behaviour F from boundary type a "
                "to b. For every intermediate type tau, K_{G2 o G1}(a,b) <= "
                "K_{G1}(a,tau) + K_{G2}(tau,b) (36864 finite right-hand side terms "
                "checked out of 262144 type-checked terms at carrier 3, 0 failures); "
                "when the min-plus bound M over tau is finite, K_{G2 o G1}(a,b) <= M. "
                "Equality K = M holds for the declared factor-separated library (the "
                "optimal path passes through the intermediate behaviour F1); in "
                "general equality fails when a fused/bypass/shared-state realization "
                "beats the modular bound. K_id(a,b) = w*(a,b) on the declared "
                "libraries."
            ),
            "hypotheses": (
                "declared finite type set, exact conversion costs w with min-plus "
                "closure w*, finite module library; equality requires the "
                "factor-separated hypothesis"
            ),
            "certificate": "certificates.contextual_minplus",
        },
        {
            "id": "T9",
            "name": "Strict gaps: fusion, bypass and shared state beat modular cost",
            "status": "proved",
            "statement": (
                "For the declared factorization F = F2 o F1, modular min-plus cost "
                "M = 5 at boundary (raw, raw). A fused module realizes F at cost 2, "
                "a bypass module composing with F1 to F realizes F at cost 3, and a "
                "non-serial shared-state program realizes F at cost 4; all strictly "
                "beat M, and the shared-state program is certified non-serial since "
                "its cost is below the exact serial minimum 5."
            ),
            "hypotheses": "declared library and exact rational conversion costs",
            "certificate": "certificates.contextual_minplus.strict_gaps",
        },
        {
            "id": "T10",
            "name": "Pareto composition rules and scalarised bounds",
            "status": "proved",
            "statement": (
                "The serial-reuse (d1+d2, max(s1,s2)), parallel (max(d1,d2), s1+s2) "
                "and additive (d1+d2, s1+s2) rules are associative and commutative "
                "with identity (0,0); Pareto fronts suffice for composition "
                "(front(A o B) = front(front(A) o front(B))); the scalarised "
                "optimum of the parallel composition is bounded below by "
                "LB = max(min_A(wd d + ws s)+min_B(ws s), min_A(ws s)+min_B(wd d + ws s), "
                "min_A(wd d/2 + ws s)+min_B(wd d/2 + ws s)); the bound is valid and "
                "not tight."
            ),
            "hypotheses": "finite integer profile sets at declared coordinate cap",
            "certificate": "certificates.pareto",
        },
        {
            "id": "T11",
            "name": "Pareto counterexample ledger",
            "status": "proved",
            "statement": (
                "Counterexamples: (i) strict dominance can be masked by a max rule "
                "so composition is not strictly monotone; (ii) (3,3) in "
                "{(0,5),(3,3),(5,0)} is Pareto-optimal but never a nonnegative "
                "weighted-sum minimiser; (iii) per-module scalar minimisation "
                "(weights (2,1)) gives composite cost 3 while the composite optimum "
                "is 2; (iv) equal scalar sum (5) does not imply Pareto dominance; "
                "(v) frontier size is neither multiplicative nor monotone in the "
                "factor sizes."
            ),
            "hypotheses": "declared finite profiles and integer weights",
            "certificate": "certificates.pareto",
        },
    ]


def build_naive_claims():
    return [
        {
            "id": "N1",
            "claim": "agreement where both defined (~) is transitive / an equivalence relation",
            "status": "refuted",
            "witness": "X={0}, V={0,1}: empty ~ {0->0}, empty ~ {0->1}, {0->0} not~ {0->1}",
        },
        {
            "id": "N2",
            "claim": "compatibility (~) is a congruence",
            "status": "refuted",
            "witness": "not an equivalence (same witness); composition preserves it on overlaps only",
        },
        {
            "id": "N3",
            "claim": "extension preserves compatibility",
            "status": "refuted",
            "witness": "empty ~ {0->0}, empty extended to {0->1}: {0->1} not~ {0->0}",
        },
        {
            "id": "N4",
            "claim": "compatible partial histories always have a common admissible extension",
            "status": "refuted",
            "witness": "P3 with 2 colours: p={0->0}, q={2->1} compatible, residuals disjoint",
        },
        {
            "id": "N5",
            "claim": "the transitive closure of compatibility yields a canonical non-trivial quotient",
            "status": "refuted",
            "witness": "~* is universal on finite partial maps; value at 0 not well defined on the single class",
        },
        {
            "id": "N6",
            "claim": "execution-DAG acyclicity implies (or is implied by) constraint-hypergraph acyclicity",
            "status": "refuted",
            "witness": "DAG a<b<c with transitive edge has triangle scopes (no join tree); self-loop/2-cycle execution has a single acyclic hyperedge",
        },
        {
            "id": "N7",
            "claim": "local + separator consistency is sufficient without running intersection",
            "status": "refuted",
            "witness": "triangle {{0,1},{0,2},{1,2}} masks (1,1,2): 402 strict systems per tree",
        },
        {
            "id": "N8",
            "claim": "K_{G2 o G1} equals the modular min-plus bound M for every library",
            "status": "refuted",
            "witness": "fusion cost 2, bypass cost 3, shared state cost 4 all strictly below M = 5",
        },
        {
            "id": "N9",
            "claim": "equal scalar module cost determines contextual equivalence",
            "status": "refuted",
            "witness": "P (raw->raw) and Q (dual->dual) both cost 1, external raw->raw context costs 1 vs 3",
        },
        {
            "id": "N10",
            "claim": "optimising each factor's scalar Pareto cost yields the composite scalar optimum",
            "status": "refuted",
            "witness": "A={(1,0)}, B={(0,1),(1,0)}, weights (2,1): local choices cost 3, composite optimum 2",
        },
        {
            "id": "N11",
            "claim": "linear scalarisation recovers the whole Pareto front",
            "status": "refuted",
            "witness": "(3,3) in {(0,5),(3,3),(5,0)} is never optimal for nonnegative integer weights",
        },
        {
            "id": "N12",
            "claim": "strict Pareto dominance is preserved strictly by composition rules",
            "status": "refuted",
            "witness": "(2,2) strictly dominated by (3,2); composed with (5,0) under parallel rule both give (5,2)",
        },
    ]


def build_open_problems():
    return [
        {
            "id": "Q1",
            "text": (
                "characterise exactly which module libraries satisfy the min-plus "
                "equality K_{G2 o G1}(a,b) = min_tau K_{G1}(a,tau)+K_{G2}(tau,b); "
                "only a sufficient factor-separated hypothesis and strict-gap "
                "counterexamples are proved here"
            ),
        },
        {
            "id": "Q2",
            "text": (
                "all-n characterisation of when AC, SepNonempty, SepLocal and RelEq "
                "coincide; here only bounded pair-hypergraph counts and declared "
                "witnesses are exact"
            ),
        },
        {
            "id": "Q3",
            "text": (
                "canonicity of compatibility quotients for restricted admissible "
                "sets Adm: the transitive closure is universal for unrestricted "
                "partial maps, but restricted Adm can leave a non-trivial closure"
            ),
        },
        {
            "id": "Q4",
            "text": (
                "worst-case size of Pareto fronts under repeated composition rules; "
                "bounded examples show non-multiplicativity but no general bound"
            ),
        },
        {
            "id": "Q5",
            "text": (
                "exact computation of K_F^general over an unrestricted circuit class "
                "(not just serial chains plus declared fusion/bypass/shared-state "
                "macros)"
            ),
        },
        {
            "id": "Q6",
            "text": (
                "bridge from the partial-domain compatibility/residual theory to the "
                "finite-network realization problem of ROUND19_BRIEF.md (quotient "
                "kernels and organization gap); not proved here"
            ),
        },
    ]


def build_checks(
    pm,
    resid,
    join,
    ctx,
    pareto,
    naive,
):
    checks = []

    def add(cid, name, passed):
        checks.append({"id": cid, "name": name, "passed": bool(passed)})

    add(
        "C01",
        "partial-map relations: ==_d equivalence, ~ reflexive/symmetric/non-transitive",
        pm["equivalence_checks"]["strong_eq"]["is_equivalence"]
        and pm["equivalence_checks"]["compatibility"]["reflexivity_violations"] == 0
        and pm["equivalence_checks"]["compatibility"]["symmetry_violations"] == 0
        and pm["equivalence_checks"]["compatibility"]["transitivity_violations"] > 0,
    )
    add(
        "C02",
        "minimal non-transitivity witness at X={0}, V={0,1} (2 ordered violations)",
        pm["minimal_nontransitivity_witness"]["p_compatible_empty"]
        and pm["minimal_nontransitivity_witness"]["empty_compatible_q"]
        and not pm["minimal_nontransitivity_witness"]["p_compatible_q"]
        and pm["minimal_nontransitivity_witness"]["ordered_transitivity_violations"] == 2
        and pm["no_nontransitivity_at_one_value"],
    )
    add(
        "C03",
        "join/LUB characterisation of compatibility exhaustive",
        pm["join_lub_characterisation"]["upper_bound_failures"] == 0
        and pm["join_lub_characterisation"]["least_upper_bound_failures"] == 0,
    )
    add(
        "C04",
        "congruence checks: ==_d congruence, ~ composition/restriction preserved, extension non-monotone",
        pm["congruence_checks"]["strong_eq_composition_congruence_failures"] == 0
        and pm["congruence_checks"]["compatibility_composition_congruence_failures"] == 0
        and pm["congruence_checks"]["compatibility_restriction_failures"] == 0
        and pm["congruence_checks"]["extension_non_monotone_witness"][
            "extended_compatible_g"
        ]
        is False,
    )
    add(
        "C05",
        "canonicity failure: transitive closure universal and value not well-defined",
        pm["congruence_checks"]["canonicity_failure"][
            "transitive_closure_universal"
        ]
        and not pm["congruence_checks"]["canonicity_failure"][
            "value_function_well_defined_on_quotient"
        ],
    )
    add(
        "C06",
        "residual identities: union identity for compatible, conflict formula otherwise",
        resid["residual_identities"]["compatible_union_identity_failures"] == 0
        and resid["residual_identities"]["incompatible_conflict_formula_failures"] == 0,
    )
    add(
        "C07",
        "residual Galois connection and idempotent closure operator",
        resid["galois_connection"]["failures"] == 0
        and resid["galois_connection"]["closure_operator"]["extensive_failures"] == 0
        and resid["galois_connection"]["closure_operator"]["idempotent_failures"] == 0
        and resid["galois_connection"]["closure_operator"]["monotone_failures"] == 0,
    )
    add(
        "C08",
        "colouring residuals equal extensions; compatible-without-joint-extension witnesses",
        resid["coloring"]["residual_equals_extension_failures"] == 0
        and resid["coloring"]["compatible_but_residuals_disjoint"]["p_compatible_q"]
        and resid["coloring"]["compatible_but_residuals_disjoint"][
            "residual_intersection"
        ]
        == []
        and resid["coloring"]["globally_infeasible_residuals_empty"][
            "proper_total_colorings"
        ]
        == [],
    )
    add(
        "C09",
        "join-tree gluing theorem exhaustive on all acyclic pair hypergraphs with 0 failures",
        join["acyclic_equivalence"]["global_sep_local_failures"] == 0
        and join["acyclic_equivalence"]["glue_failures"] == 0
        and join["acyclic_equivalence"]["relation_systems_enumerated"] == 816
        and join["acyclic_equivalence"]["glue_witnesses_checked"] == 1632,
    )
    add(
        "C10",
        "RIP-failure triangle: no join tree, strict sep-local vs global per tree",
        join["rip_failure_triangle"]["join_tree_exists"] is False
        and all(
            row["sep_local_not_global"] > 0 for row in join["rip_failure_triangle"]["per_tree"]
        )
        and join["rip_failure_triangle"]["relation_systems"] == 4096,
    )
    add(
        "C11",
        "structural hierarchy Berge subset alpha subset chordal subset all with strict witnesses",
        join["hierarchy"]["structural"]["universe_n3_max3_edges"]["berge_acyclic"] == 47
        and join["hierarchy"]["structural"]["universe_n3_max3_edges"]["alpha_acyclic"] == 62
        and join["hierarchy"]["structural"]["universe_n3_max3_edges"]["chordal_primal"] == 63
        and join["hierarchy"]["structural"]["universe_n3_max3_edges"]["alpha_not_berge"] > 0
        and join["hierarchy"]["structural"]["universe_n3_max3_edges"]["chordal_not_alpha"] > 0
        and join["hierarchy"]["structural"]["universe_n4_max3_edges"]["alpha_not_chordal"] == 0
        and join["hierarchy"]["structural"]["universe_n4_max3_edges"]["berge_not_alpha"] == 0,
    )
    add(
        "C12",
        "consistency hierarchy inclusions and 4-variable witnesses (AC, SepNonempty, Global)",
        join["hierarchy"]["consistency"]["inclusion_checks"]["systems_scanned"]
        == 4912
        and all(
            join["hierarchy"]["consistency"]["inclusion_checks"][k] == 0
            for k in (
                "Global_not_SepLocal",
                "Global_not_SepNonempty",
                "SepLocal_not_SepNonempty",
                "RelEq_not_SepLocal",
                "under_RIP_RelEq_not_AC",
            )
        )
        and join["hierarchy"]["consistency"]["witness_ac_not_sep_local"][
            "arc_consistent"
        ]
        and not join["hierarchy"]["consistency"]["witness_ac_not_sep_local"]["sep_local"]
        and join["hierarchy"]["consistency"][
            "witness_sep_nonempty_not_global_under_rip"
        ]["rip_holds"]
        and join["hierarchy"]["consistency"][
            "witness_sep_nonempty_not_global_under_rip"
        ]["sep_nonempty"]
        and not join["hierarchy"]["consistency"][
            "witness_sep_nonempty_not_global_under_rip"
        ]["global"]
        and join["hierarchy"]["consistency"]["witness_sep_nonempty_not_ac"][
            "sep_nonempty"
        ]
        and not join["hierarchy"]["consistency"]["witness_sep_nonempty_not_ac"][
            "arc_consistent"
        ],
    )
    add(
        "C13",
        "execution-DAG acyclicity and constraint-hypergraph acyclicity are incomparable",
        join["hierarchy"]["execution_dag_vs_constraint_hypergraph"][
            "acyclic_dag_cyclic_hypergraph"
        ]["execution_dag_acyclic"]
        and not join["hierarchy"]["execution_dag_vs_constraint_hypergraph"][
            "acyclic_dag_cyclic_hypergraph"
        ]["constraint_hypergraph_alpha_acyclic"]
        and join["hierarchy"]["execution_dag_vs_constraint_hypergraph"][
            "cyclic_execution_acyclic_hypergraph_selfloop"
        ]["constraint_hypergraph_alpha_acyclic"]
        and not join["hierarchy"]["execution_dag_vs_constraint_hypergraph"][
            "cyclic_execution_acyclic_hypergraph_selfloop"
        ]["execution_graph_acyclic"]
        and not join["hierarchy"]["execution_dag_vs_constraint_hypergraph"][
            "cyclic_execution_acyclic_hypergraph_2cycle"
        ]["execution_graph_acyclic"],
    )
    add(
        "C14",
        "contextual equivalence: behavioural congruence, equal scalar cost separated by context",
        ctx["contextual_equivalence"]["behavioural_congruence_failures"] == 0
        and ctx["contextual_equivalence"][
            "contextual_equivalence_relation_violations"
        ]
        == 0
        and ctx["contextual_equivalence"][
            "behavioural_same_type_cost_implies_contextual"
        ]
        and ctx["contextual_equivalence"][
            "behaviour_separation_equal_scalar_cost"
        ]["separated_by_context"]
        and ctx["contextual_equivalence"][
            "cost_separation_equal_scalar_cost_equal_behaviour"
        ]["separated_by_context"],
    )
    add(
        "C15",
        "K min-plus inequality C1 exhaustive, K_id=w*, sealed equality K=M=5",
        ctx["minplus_theorem_checks"]["K_id_equals_conversion_closure_failures"] == 0
        and ctx["minplus_theorem_checks"]["C1_failures"] == 0
        and ctx["minplus_theorem_checks"]["C1_intermediate_type_checks"] == 36864
        and ctx["minplus_theorem_checks"]["C1_total_terms"] == 262144
        and ctx["sealed_library"]["sealed_equality_K_equals_M"]
        and ctx["sealed_library"]["K_F_raw_raw"] == "5"
        and ctx["sealed_library"]["M_minplus_bound_raw_raw"] == "5"
        and ctx["sealed_library"]["optimal_path_passes_through_F1"],
    )
    add(
        "C16",
        "strict gaps: fusion 2, bypass 3, shared state 4 all below modular M=5",
        ctx["strict_gaps"]["fusion"]["strictly_below_M"]
        and ctx["strict_gaps"]["fusion"]["K_F_raw_raw"] == "2"
        and ctx["strict_gaps"]["bypass"]["strictly_below_M"]
        and ctx["strict_gaps"]["bypass"]["bypass_composes_with_F1_to_F"]
        and ctx["strict_gaps"]["bypass"]["K_F_raw_raw"] == "3"
        and ctx["strict_gaps"]["shared_state"]["macro_strictly_below_serial"]
        and ctx["strict_gaps"]["shared_state"]["shared_state_macro_cost"] == "4",
    )
    add(
        "C17",
        "Pareto algebra and front-suffices lemma hold for all three rules",
        all(v["associativity_failures"] == 0 for v in pareto["algebra"].values())
        and all(v["commutativity_failures"] == 0 for v in pareto["algebra"].values())
        and all(v["failures"] == 0 for v in pareto["front_suffices_lemma"].values()),
    )
    add(
        "C18",
        "Pareto scalarised bounds valid; masking/unsupported/scalarisation/front-size witnesses",
        pareto["scalarised_lower_bounds"]["violations"] == 0
        and pareto["scalarised_lower_bounds"]["non_tight"]
        and pareto["masking_strict_dominance"]["equal_after_composition"]
        and pareto["unsupported_pareto_point"]["point_is_pareto_optimal"]
        and not pareto["unsupported_pareto_point"]["point_is_supported"]
        and pareto["per_module_scalarisation_failure"]["failure"]
        and pareto["per_module_scalarisation_failure"][
            "true_composite_scalarised_min"
        ]
        == "2"
        and pareto["per_module_scalarisation_failure"][
            "sum_of_per_module_minima"
        ]
        == "3"
        and pareto["frontier_sizes"]["additive_front_larger_than_factor"]
        and pareto["frontier_sizes"]["parallel_collapse_smaller_than_product"],
    )
    add(
        "C19",
        "naive claim ledger complete: 12 refuted claims",
        len(naive) == 12 and all(r["status"] == "refuted" for r in naive),
    )
    add(
        "C20",
        "open problems recorded and caps declared",
        len(build_open_problems()) == 6
        and CAPS["csp_triangle_relation_systems"] == 4096
        and CAPS["type_set_max"] == 4,
    )
    return checks


def build_results():
    pm = check_partial_map_relations()
    resid = check_residuals_and_coloring()
    join = check_join_tree_and_hierarchy()
    ctx = check_contextual_minplus()
    pareto = check_pareto()
    theorems = build_theorems()
    naive = build_naive_claims()
    checks = build_checks(pm, resid, join, ctx, pareto, naive)
    open_problems = build_open_problems()
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "caps": CAPS,
        "definitions": build_definitions(),
        "theorems": theorems,
        "certificates": {
            "partial_maps": pm,
            "residuals_coloring": resid,
            "join_tree": join,
            "contextual_minplus": ctx,
            "pareto": pareto,
        },
        "naive_claims": naive,
        "open_problems": open_problems,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": sum(1 for c in checks if c["passed"]),
            "checks_failed": sum(1 for c in checks if not c["passed"]),
            "theorem_count": len(theorems),
            "naive_claim_count": len(naive),
            "refuted_naive_count": sum(1 for r in naive if r["status"] == "refuted"),
            "open_problem_count": len(open_problems),
        },
    }
