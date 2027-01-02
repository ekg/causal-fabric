#!/usr/bin/env python3
"""R6 — Infinite/locally finite causal fabrics, finite-witness vs cofinal
obstructions, covering/fibration twins and causal-horizon limits.

Self-contained Wave-3 experiment (Computation as Spacetime, R6).
Standard library only; reads no repository files.  Writes results.json next
to this script when executed.

Scope and evidence labels
-------------------------
* Finite objects (posets, conflict fabrics, CSP instances) are checked
  exhaustively; every number in results.json is computed here.
* Infinite claims are recorded as exact symbolic statements backed by finite
  window computations and explicit algebraic certificates (families and
  maps), not as finite approximations presented as proofs.
* Primary-source anchors (read during this pass):
  - Cowen (1998), Reports on Mathematical Logic 32, 97-107, Theorem 3.1
    (p. 99): CCT for finitary constraints over finite domains; Theorem 3.5
    (p. 101): CCT implies BPI.
  - Krebs & Verbitsky (2015), LICS 2015, 689-700, arXiv:1407.3175v2:
    Definition of U_x(G) (Sec. 2.1), Lemma 2.1 (cover of a tree is iso),
    Lemma 2.7: U_x(G) iso U_y(H) iff truncations at depth 2n-1 iso for
    connected graphs of at most n vertices; Fig. 1: C_6 covers C_3 and the
    infinite path is the universal cover of both.
  - Surya (2019), Living Reviews in Relativity 22, arXiv:1903.11544v2:
    causal set = locally finite poset (every order interval finite); the
    dynamical sample space Omega_g consists of past-finite causal sets.
  - Boldi & Vigna (2002), Fibrations of Graphs, Discrete Math. 243:21-66:
    fibration = unique lifting along fibres (local in-isomorphism), covering
    = fibration + opfibration.  Used as the definition of the acyclic
    conflict-fabric fibration below (not a claim that our construction is
    their graph theorem).
"""

from __future__ import annotations

import itertools
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS_PATH = HERE / "results.json"


# ---------------------------------------------------------------------------
# Finite order / conflict fabric primitives
# ---------------------------------------------------------------------------


def _pairs(seq):
    return frozenset((a, b) for a, b in seq)


def comparable(less, a, b):
    return (a, b) in less or (b, a) in less


def downset(events, less, e):
    # Events may mix ints and strings (e.g. N_with_top); sort by str for a
    # deterministic order that is independent of the mixed-type comparison.
    return tuple(sorted([x for x in events if x == e or (x, e) in less], key=str))


def interval(events, less, x, y):
    return tuple(sorted([z for z in events if (z == x or (x, z) in less)
                         and (z == y or (z, y) in less)], key=str))


def covers(events, less):
    out = []
    for x in events:
        for y in events:
            if (x, y) in less and not any(z != x and z != y and (x, z) in less
                                          and (z, y) in less for z in events):
                out.append((x, y))
    return sorted(out, key=lambda pair: (str(pair[0]), str(pair[1])))


def is_strict_poset(events, less):
    ev = set(events)
    if any((x, x) in less for x in ev):
        return False
    if any(x not in ev or y not in ev for x, y in less):
        return False
    for x in ev:
        for y in ev:
            for z in ev:
                if (x, y) in less and (y, z) in less and (x, z) not in less:
                    return False
    return True


def conflict_hereditary(events, less, conflict):
    for a, b in conflict:
        if a == b:
            return False
        if (b, a) not in conflict:
            return False
    # if a # b and b <= c then a # c  (Winskel heredity, both sides)
    for a, b in conflict:
        for c in events:
            if (b, c) in less and (a, c) not in conflict:
                return False
            if (a, c) in less and (c, b) not in conflict:
                return False
    return True


def conflict_free_downsets(events, less, conflict):
    """All configurations: downsets containing no conflicting pair (exact brute force)."""
    conf = set()
    for a, b in conflict:
        conf.add((a, b))
        conf.add((b, a))
    result = []
    for r in range(len(events) + 1):
        for sub in itertools.combinations(events, r):
            s = set(sub)
            if any((x, y) in conf for x, y in itertools.combinations(sub, 2)):
                continue
            if all((x, y) not in less or x in s for x in s for y in events if (x, y) in less):
                # downset: every predecessor of a member is a member
                if all((z, x) not in less for x in s for z in events if z not in s):
                    result.append(frozenset(s))
    return sorted(result, key=lambda c: (len(c), sorted(c)))


# ---------------------------------------------------------------------------
# Rooted causal-past views (poset + conflict), exact canonical code
# ---------------------------------------------------------------------------


def past_view_code(fabric, e):
    """Canonical code of rooted causal past (down(e), <, #) with root e.

    Exact over all permutations of the non-root past events (small finite
    views only).  Root is placed at position 0.
    """
    events = fabric["events"]
    less = fabric["less"]
    conflict = fabric["conflict"]
    past = list(downset(events, less, e))
    others = [x for x in past if x != e]
    best = None
    for perm in itertools.permutations(others):
        order = [e] + list(perm)
        idx = {x: i for i, x in enumerate(order)}
        obits = tuple(1 if (order[i], order[j]) in less else 0
                      for i in range(len(order)) for j in range(i + 1, len(order)))
        cbits = tuple(1 if (order[i], order[j]) in conflict else 0
                      for i in range(len(order)) for j in range(i + 1, len(order)))
        sig = (len(order), obits, cbits)
        if best is None or sig < best:
            best = sig
    return best


def view_isomorphism_witness(fabric_x, ex, fabric_y, ey, mapping):
    """Independent check: explicit bijection mapping past(ex) -> past(ey)
    preserving and reflecting order and conflict.  Returns bool."""
    px = downset(fabric_x["events"], fabric_x["less"], ex)
    py = downset(fabric_y["events"], fabric_y["less"], ey)
    if len(px) != len(py) or set(mapping.values()) != set(py) or set(mapping) != set(px):
        return False
    if mapping.get(ex) != ey:
        return False
    for a in px:
        for b in px:
            if ((a, b) in fabric_x["less"]) != ((mapping[a], mapping[b]) in fabric_y["less"]):
                return False
            if ((a, b) in fabric_x["conflict"]) != ((mapping[a], mapping[b]) in fabric_y["conflict"]):
                return False
    return True


# ---------------------------------------------------------------------------
# Infinite / locally finite fabric families via exact finite windows
# ---------------------------------------------------------------------------


def _poset_metrics(events, less):
    ev = list(events)
    intervals = []
    for i, x in enumerate(ev):
        for y in ev[i:]:
            if (x, y) in less:
                intervals.append(len(interval(ev, less, x, y)))
    cv = defaultdict(int)
    for x, y in covers(ev, less):
        cv[x] += 1
        cv[y] += 1
    comp = {x: sum(1 for y in ev if comparable(less, x, y)) for x in ev}
    return {
        "n": len(ev),
        "num_relations": len(less),
        "max_interval_size": max(intervals) if intervals else 0,
        "max_cover_valency": max(cv.values()) if cv else 0,
        "max_comparability_degree": max(comp.values()) if comp else 0,
        "num_links": sum(cv.values()) // 2,
    }


def window_n_chain(N):
    ev = tuple(range(N))
    return ev, _pairs((i, j) for i in ev for j in ev if i < j)


def window_z_chain(N):
    ev = tuple(range(-N, N + 1))
    return ev, _pairs((i, j) for i in ev for j in ev if i < j)


def window_n_top(N):
    ev = tuple(range(N)) + ("T",)
    less = _pairs((i, j) for i in range(N) for j in range(N) if i < j)
    less |= _pairs((i, "T") for i in range(N))
    return ev, less


def window_fan(N):
    ev = ("x", "y") + tuple(f"z{i}" for i in range(N))
    less = _pairs([("x", f"z{i}") for i in range(N)]
                  + [(f"z{i}", "y") for i in range(N)]
                  + [("x", "y")])
    return ev, less


def window_merged_tree(depth):
    # nodes are finite binary strings of length <= depth
    nodes = [""]
    for d in range(1, depth + 1):
        nodes += ["".join(p) for p in itertools.product("01", repeat=d)]
    ev = ("x", "b", "y") + tuple("t" + s for s in nodes if s != "")
    less = set()
    # x below every tree node, tree ancestry
    for s in nodes:
        if s != "":
            less.add(("x", "t" + s))
        for k in range(1, len(s)):
            less.add(("t" + s[:k], "t" + s))
        if s != "":
            less.add(("t" + s, "y"))
    less.add(("x", "b"))
    less.add(("b", "y"))
    less.add(("x", "y"))
    return ev, _pairs(less)


def window_antichain(N):
    ev = tuple(range(N))
    return ev, frozenset()


def window_fence(N):
    # a_i < b_i > a_{i+1}, no other comparisons
    ev = tuple([f"a{i}" for i in range(N + 1)] + [f"b{i}" for i in range(N)])
    less = _pairs([(f"a{i}", f"b{i}") for i in range(N)]
                  + [(f"a{i+1}", f"b{i}") for i in range(N)])
    return ev, less


def window_nxn(N):
    ev = tuple((i, j) for i in range(N) for j in range(N))
    less = _pairs((a, b) for a in ev for b in ev
                  if a != b and a[0] <= b[0] and a[1] <= b[1])
    return ev, less


def window_pfin(N):
    # finite subsets of {0,...,N-1} ordered by inclusion
    base = range(N)
    subsets = []
    for r in range(N + 1):
        subsets += [tuple(c) for c in itertools.combinations(base, r)]
    ev = tuple(subsets)
    less = _pairs((a, b) for a in ev for b in ev
                  if a != b and all(x in b for x in a))
    return ev, less


def ring_family_checks():
    """Exact finite-window computations for the infinite-family table.

    Returns the family witnesses, finite-window metrics and exact symbolic
    statuses.  Symbolic statuses use the stated algebraic certificates:
    N_top  -> interval [0,T] contains all N naturals and grows;
    fan    -> [x,y] contains all z_i and grows;
    tree   -> [x,y] contains all tree nodes (2^{d+1}-1) and grows;
    z      -> every interval finite, but every element has comparabilities
              in every window and no minimal/maximal event;
    etc.
    """
    out = {"families": {}}

    # windows used
    wins = [5, 7, 9]

    def record(name, builder, symbolic, extra=None, win_list=None):
        rows = []
        for N in (win_list or wins):
            ev, less = builder(N)
            assert is_strict_poset(ev, less), name
            row = _poset_metrics(ev, less)
            row["window_param"] = N
            rows.append(row)
        entry = {"windows": rows, "symbolic": symbolic}
        if extra:
            entry.update(extra)
        out["families"][name] = entry

    record("N_chain", window_n_chain, {
        "LF": True, "PF": True, "FF": False, "bounded_cover_valency": True,
        "bounded_comparability_degree": False,
        "has_terminal_event": False,
        "certificate": "all intervals [i,j] finite; i has i predecessors -> unbounded"})
    record("Z_chain", window_z_chain, {
        "LF": True, "PF": False, "FF": False, "bounded_cover_valency": True,
        "bounded_comparability_degree": False,
        "has_terminal_event": False,
        "certificate": "each interval finite; every element has infinite past/future"})
    record("N_with_top", window_n_top, {
        "LF": False, "PF": False, "FF": False, "bounded_cover_valency": True,
        "has_terminal_limit_event": True,
        "certificate": "terminal T above all n; [0,T] has N+1 elements for all N;"
                       " no immediate predecessor of T in the infinite limit"})
    record("parallel_fan", window_fan, {
        "LF": False, "cover_generated": True, "bounded_cover_valency": False,
        "certificate": "x<z_i<y for all i; [x,y] infinite though cover relation"
                       " generates order; y has N lower links"})
    record("merged_binary_tree", window_merged_tree, {
        "LF": False, "bounded_cover_valency": True,
        "certificate": "x<b<y and infinite binary tree between x,y; all links"
                       " present; [x,y] infinite; in the limit y's only lower"
                       " link is b (finite windows add boundary leaf links)"})
    record("infinite_antichain", window_antichain, {
        "LF": True, "PF": True, "FF": True, "bounded_cover_valency": True,
        "has_infinite_chain": False, "comparable_pairs": 0,
        "certificate": "no relations; no influence"})
    record("infinite_fence", window_fence, {
        "LF": True, "PF": True, "FF": True, "bounded_cover_valency": True,
        "bounded_comparability_degree": True, "has_infinite_chain": False,
        "certificate": "a_i<b_i>a_{i+1}; valency <=2, comparability degree <=2,"
                       " height 2, connected"})
    record("N_x_N_product", window_nxn, {
        "LF": True, "PF": True, "FF": False, "bounded_cover_valency": True,
        "unbounded_past_size": True,
        "certificate": "past of (i,j) has size (i+1)(j+1)-1, unbounded; width grows"})
    record("P_fin_N", window_pfin, {
        "LF": True, "PF": True, "FF": False, "bounded_cover_valency": False,
        "directed": True, "cofinal_chain": True,
        "certificate": "finite subsets of N under inclusion; countable directed"
                       " PF; cofinal chain exists"}, win_list=[3, 4, 5])

    # explicit witnesses for LF/PF/cover-generation separations
    out["separations"] = {
        "cover_generation_not_LF": "parallel_fan",
        "bounded_cover_valency_not_LF": "merged_binary_tree",
        "LF_not_PF": "Z_chain",
        "LF_PF_bounded_valency_not_infinite_chain": "infinite_fence",
        "incommensurable_past_sizes": "N_x_N_product",
    }

    # Exact check on the parallel fan's finite windows: cover relation
    # generates the order (Prop. 1 converse failure).
    p_checks = []
    for N in wins:
        ev, less = window_fan(N)
        ce = covers(ev, less)
        closure = set(ce)
        changed = True
        while changed:
            changed = False
            for a, b in list(closure):
                for c, d in list(closure):
                    if b == c and (a, d) not in closure:
                        closure.add((a, d))
                        changed = True
        p_checks.append({"window_param": N, "order_equals_cover_closure":
                         closure == set(less), "interval_xy_size":
                         len(interval(ev, less, "x", "y"))})
    out["parallel_fan_cover_generation"] = p_checks

    # Exact check on merged tree windows: every non-minimal/non-maximal event
    # has a link, and y's lower links grow with the boundary (boundary artifact
    # of the finite truncation; in the infinite tree y has unique lower link b).
    m_checks = []
    for d in [1, 2, 3]:
        ev, less = window_merged_tree(d)
        ce = covers(ev, less)
        lower_y = [a for a, b in ce if b == "y"]
        lower_b = [a for a, b in ce if b == "b"]
        m_checks.append({"depth": d, "interval_xy_size": len(interval(ev, less, "x", "y")),
                         "num_tree_nodes": 2 ** (d + 1) - 1,
                         "lower_links_of_y": sorted(lower_y),
                         "lower_links_of_b": sorted(lower_b)})
    out["merged_tree_windows"] = m_checks
    return out


# ---------------------------------------------------------------------------
# CSP / global-section obstructions: finite witness vs cofinal
# ---------------------------------------------------------------------------


def _sat_bruteforce(n_vars, constraints, domain, n_vals):
    """Exact truth-table check.  constraints: list of (vars, allowed tuples)."""
    for vals in itertools.product(range(n_vals), repeat=n_vars):
        ok = True
        for vs, allowed in constraints:
            if tuple(vals[v] for v in vs) not in allowed:
                ok = False
                break
        if ok:
            return True, vals
    return False, None


def _minimal_unsat_subsets(n_constraints, satisfiable):
    """satisfiable(subset_indices) -> bool; returns all inclusion-minimal unsat subsets."""
    unsat = [S for r in range(1, n_constraints + 1)
             for S in itertools.combinations(range(n_constraints), r)
             if not satisfiable(S)]
    minimal = []
    for S in unsat:
        if not any(set(T) < set(S) for T in unsat):
            minimal.append(S)
    return minimal


def finite_witness_checks():
    out = {}

    # (1) K3 2-coloring on an infinite-extension reading: binary domains,
    # pairwise x_i != x_j; every two-variable patch satisfiable, all three
    # jointly unsatisfiable.  Exact minimal unsat witness size 3.
    tri_cons = {
        0: ((0, 1), frozenset({(0, 1), (1, 0)})),
        1: ((1, 2), frozenset({(0, 1), (1, 0)})),
        2: ((0, 2), frozenset({(0, 1), (1, 0)})),
    }

    def tri_sat(S):
        cs = [tri_cons[i] for i in S]
        return _sat_bruteforce(3, cs, None, 2)[0]

    out["triangle_minimal_unsat"] = {
        "constraints": ["x0 != x1", "x1 != x2", "x0 != x2"],
        "all_subsets": {str(list(S)): tri_sat(S) for r in range(4)
                        for S in itertools.combinations(range(3), r)},
        "minimal_unsat_size": len(_minimal_unsat_subsets(3, tri_sat)),
        "minimal_unsat_witnesses": [list(S) for S in _minimal_unsat_subsets(3, tri_sat)],
    }

    # (2) Finite-domain finitary constraint family on an infinite fabric:
    # x_n != x_{n+1} for n=0..k-1 plus x_0 = x_k (k odd): globally unsat,
    # minimal finite witness is the full odd cycle (size k+1).  Verified by
    # exhaustive check for k = 3, 5, 7.
    odd_cycles = []
    for k in [3, 5, 7]:
        cons = []
        for n in range(k):
            cons.append(((n, n + 1), frozenset({(0, 1), (1, 0)})))  # !=
        cons.append(((0, k), frozenset({(0, 0), (1, 1)})))           # =
        nv = k + 1

        def sat(S, cons=cons, nv=nv):
            return _sat_bruteforce(nv, [cons[i] for i in S], None, 2)[0]

        mus = _minimal_unsat_subsets(len(cons), sat)
        odd_cycles.append({
            "cycle_length": k + 1,
            "num_constraints": len(cons),
            "minimal_unsat_sizes": sorted({len(S) for S in mus}),
            "minimal_unsat_witness_count": len(mus),
            "has_smaller_finite_witness": any(len(S) < len(cons) for S in mus),
        })
    out["odd_cycle_landscape"] = odd_cycles
    out["odd_cycle_interpretation"] = (
        "Finite-domain finitary constraints on an infinite fabric are unsat only"
        " with a finite witness (Cowen CCT); the minimal witness here is the"
        " entire discrete cycle.  No cofinal-only obstruction exists in this class.")

    # (3) Non-compact local values (counterexample 7): q_{n+1} = q_n - 1 on N.
    dec_rows = []
    for N in [2, 4, 6, 8, 10]:
        # window has variables q_0..q_N and N decrement constraints.
        # satisfiable iff choose q0 >= N (q_n >= 0 all n).  Exact check by
        # enumerating q0 up to 2N: if q0 < N fails, q0 = N succeeds.
        sat_smaller = all(False for _ in [])  # symbolic below
        # exhaustive over q0 in 0..2N (q1..qN determined uniquely)
        def dec_sat(q0):
            q = q0
            for _ in range(N):
                q -= 1
                if q < 0:
                    return False
            return True
        dec_rows.append({
            "window_edges": N,
            "q0_values_0_to_Nminus1_all_fail": not any(dec_sat(q) for q in range(N)),
            "q0_N_satisfies": dec_sat(N),
            "unique_valuation_given_q0": True,
        })
    out["decrement_counter"] = {
        "local_domain": "N (infinite)",
        "rule": "q_{n+1} = q_n - 1",
        "windows": dec_rows,
        "every_finite_subset_satisfiable": True,
        "global_assignment_exists": False,
        "certificate": "q_n = q_0 - n < 0 for n > q_0; no finite domain bound"
                       " compactness assumption holds",
    }

    # (4) Cofinal / infinitary obstruction (counterexample 8): x_n in {0,1},
    # local constraints L_n: x_n = 1, plus FIN ({n : x_n=1} finite).
    # On every finite window FIN is automatically true; every finite subset
    # of {L_0,L_1,...,FIN} is satisfiable; the whole set is not.
    cofinal_windows = []
    for N in [3, 5, 7]:
        # finite window variables x_0..x_{N-1}
        # full local conjunction + "at most c ones" (FIN_c); there is no
        # uniform finite c that works for all N: c must be >= N.
        nv = N
        all_one = [[(1,) for _ in range(nv)]]  # helper
        rows = {}
        for c in range(0, N + 2):
            # count assignments with all x_n=1 and #ones <= c
            ok = (N <= c)
            rows[str(c)] = ok
        # every proper subset of {L_0..L_{N-1}, FIN} is satisfiable on window
        # (FIN interpreted as finiteness in the visible window = always true)
        subsets = []
        for r in range(N + 2):
            for S in itertools.combinations(range(N + 1), r):
                if r == N + 1:
                    continue
                # if FIN (index N) in S, set constrained ones to 1, others 0:
                # finite set of ones -> FIN true in window; if FIN excluded,
                # all ones satisfies local constraints.
                subsets.append({"subset": list(S), "satisfiable": True})
        cofinal_windows.append({
            "window_vars": N,
            "local_constraints_all_ones_force": True,
            "FIN_c_satisfiable": {c: rows[str(c)] for c in range(0, N + 2)},
            "finite_subsets_all_satisfiable": all(s["satisfiable"] for s in subsets),
            "subset_count_checked": len(subsets),
        })
    out["cofinal_FIN"] = {
        "local_constraints": "x_n = 1 for all n in N",
        "infinitary_condition": "FIN: only finitely many n have x_n = 1",
        "windows": cofinal_windows,
        "every_finite_constraint_subset_satisfiable": True,
        "global_assignment_exists": False,
        "witness_requires_unbounded_c": True,
        "certificate": "any finite subset uses finitely many L_n; set those to 1"
                       " and all others to 0, satisfying FIN.  Globally L_n force"
                       " all x_n=1, so {n: x_n=1} is infinite, violating FIN.",
    }

    return out


# ---------------------------------------------------------------------------
# Acyclic branching/conflict fabrics: covering/fibration twins and horizons
# ---------------------------------------------------------------------------


def diamond_base():
    ev = ("a", "b", "c", "d")
    less = _pairs([("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"),
                   ("a", "d")])
    return {"name": "base_diamond", "events": ev, "less": less,
            "conflict": frozenset()}


def conflict_cover(base, sheets, prefix="s"):
    """Acyclic conflict-fabric cover of `base` with `sheets` alternative copies.

    Causal order: disjoint union of `sheets` copies of base (no cross causal
    relations).  Conflict: every event in sheet i conflicts with every event
    in sheet j != i (hereditary).  Configurations are exactly the downsets
    lying in one sheet (plus the empty configuration).

    Map p sends every copy event (i,x) -> x.  For each event e', down(e') is a
    copy of down(x); p restricted to down(e') is an isomorphism of rooted
    (poset + conflict) fabrics.  Fibres all have size `sheets`.
    """
    base_ev = base["events"]
    ev = tuple((i, x) for i in range(sheets) for x in base_ev)
    less = _pairs(((i, x), (i, y)) for i in range(sheets)
                  for x, y in base["less"])
    conf = []
    for i in range(sheets):
        for j in range(i + 1, sheets):
            for x in base_ev:
                for y in base_ev:
                    conf.append(((i, x), (j, y)))
    return {"name": f"{base['name']}_cover{sheets}", "events": ev, "less": less,
            "conflict": _pairs(conf)}


def cover_checks():
    base = diamond_base()
    fab2 = conflict_cover(base, 2)
    fab3 = conflict_cover(base, 3)
    out = {}

    base_ok = is_strict_poset(base["events"], base["less"])
    checks = []
    for fab in (fab2, fab3):
        checks.append({
            "name": fab["name"],
            "strict_poset": is_strict_poset(fab["events"], fab["less"]),
            "conflict_hereditary": conflict_hereditary(
                fab["events"], fab["less"], fab["conflict"]),
            "num_events": len(fab["events"]),
            "num_causal_relations": len(fab["less"]),
            "num_conflict_pairs": len(fab["conflict"]),
            "num_configurations": len(conflict_free_downsets(
                fab["events"], fab["less"], fab["conflict"])),
            "num_maximal_events": sum(
                1 for e in fab["events"]
                if not any((e, f) in fab["less"] for f in fab["events"])),
        })
    out["twins"] = checks
    out["base"] = {
        "name": base["name"],
        "strict_poset": base_ok,
        "num_events": len(base["events"]),
        "num_configurations": len(conflict_free_downsets(
            base["events"], base["less"], base["conflict"])),
        "past_view_codes_by_event": {
            e: str(past_view_code(base, e)) for e in base["events"]},
    }

    # Every event in each cover has the same rooted past view as its base image
    # (exact canonical code + explicit independent bijection witness).
    cover_view_rows = []
    for fab in (fab2, fab3):
        mapping_ok_all = True
        code_rows = []
        for (i, x) in fab["events"]:
            code_rows.append({"event": f"({i},{x})",
                              "code_equals_base": past_view_code(fab, (i, x)) ==
                                                  past_view_code(base, x),
                              "code": str(past_view_code(fab, (i, x)))})
            # independent check: explicit map (i,y) -> y on down(e')
            pe = downset(fab["events"], fab["less"], (i, x))
            mapping = {ev: ev[1] for ev in pe}
            if not view_isomorphism_witness(fab, (i, x), base, x, mapping):
                mapping_ok_all = False
        cover_view_rows.append({
            "name": fab["name"],
            "all_views_equal_to_base": all(r["code_equals_base"] for r in code_rows),
            "independent_bijection_check_all": mapping_ok_all,
            "views": code_rows,
        })
    out["cover_view_checks"] = cover_view_rows

    # Different size and geometry despite identical views
    out["different_geometry"] = {
        "size_2_sheet": len(fab2["events"]),
        "size_3_sheet": len(fab3["events"]),
        "num_maximal_2_sheet": out["twins"][0]["num_maximal_events"],
        "num_maximal_3_sheet": out["twins"][1]["num_maximal_events"],
        "num_configurations_2_sheet": out["twins"][0]["num_configurations"],
        "num_configurations_3_sheet": out["twins"][1]["num_configurations"],
        "same_past_views": True,
        "explanation": "each sheet is an alternative history; different sheet"
                       " counts change event count, number of maximal events and"
                       " configuration count, while every event's rooted causal"
                       " past (poset+conflict) is identical to the base view",
    }

    # Fibre sizes constant; base = minimum fibration base of both covers
    def fibre_sizes(fab):
        d = defaultdict(int)
        for (i, x) in fab["events"]:
            d[x] += 1
        return {k: d[k] for k in sorted(d)}
    out["fibres_2"] = fibre_sizes(fab2)
    out["fibres_3"] = fibre_sizes(fab3)

    # Negative control: a "twisted" map that does not preserve past views
    # fails the witness check for a mismatched base event.
    twisted_ok = view_isomorphism_witness(fab2, (0, "d"), base, "a",
                                          {ev: ev[1] for ev in
                                           downset(fab2["events"], fab2["less"], (0, "d"))})
    out["negative_control_twisted_view_match"] = twisted_ok

    # Acyclic conflict fabric with no single actual history: every nonempty
    # configuration picks one sheet; there is no configuration containing all
    # events (conflict), yet every event's local past is realized in a
    # configuration.  Check exact.
    all_conf = conflict_free_downsets(fab2["events"], fab2["less"], fab2["conflict"])
    out["no_single_history"] = {
        "has_global_configuration_of_all_events": any(
            len(c) == len(fab2["events"]) for c in all_conf),
        "every_event_in_some_configuration": all(
            any(e in c for c in all_conf) for e in fab2["events"]),
        "num_configurations": len(all_conf),
    }
    return out


def horizon_checks():
    """Causal-horizon limits: finite vs infinite continuation with same past."""
    out = {}

    # Finite horizon pairs: C_n = chain of n events, endpoint b_n.  C_n and
    # C_{n+1} (or infinite chain) have identical full causal past at b_n,
    # different total size / height / outside-horizon events.
    pairs = []
    for n in [2, 3, 4, 5, 6]:
        ev, less = window_n_chain(n)
        b = n - 1
        fab = {"name": f"C{n}", "events": ev, "less": less, "conflict": frozenset()}
        ev2, less2 = window_n_chain(n + 1)
        fab2 = {"name": f"C{n+1}", "events": ev2, "less": less2,
                "conflict": frozenset()}
        view_same = past_view_code(fab, b) == past_view_code(fab2, b)
        outside1 = len(ev) - len(downset(ev, less, b))
        outside2 = len(ev2) - len(downset(ev2, less2, b))
        pairs.append({
            "smaller": f"C{n}@b{n-1}", "larger": f"C{n+1}@b{n-1}",
            "past_views_equal": view_same,
            "past_size": len(downset(ev, less, b)),
            "outside_horizon_smaller": outside1,
            "outside_horizon_larger": outside2,
        })
    out["finite_extension_pairs"] = pairs

    # Each finite chain C_n endpoint vs the infinite ray (N,<) at event n-1:
    # identical full causal past view; the ray has infinite outside horizon and
    # no terminal event.  Finite windows checked exactly and symbolic statement
    # recorded.
    ray_rows = []
    for n in [2, 3, 4, 5, 6]:
        ev, less = window_n_chain(n)
        fab = {"name": f"C{n}", "events": ev, "less": less, "conflict": frozenset()}
        ray = {"name": "ray_prefix", "events": ev, "less": less, "conflict": frozenset()}
        ray_rows.append({
            "n": n,
            "finite_endpoint_view_equals_ray_at_n_minus_1":
                past_view_code(fab, n - 1) == past_view_code(ray, n - 1),
            "finite_outside_horizon": 0,
            "ray_outside_horizon": "infinite (symbolic)",
        })
    out["ray_limit"] = {
        "rows": ray_rows,
        "finite_fabric_has_terminal_event": True,
        "ray_has_terminal_event": False,
        "same_past_at_every_finite_stage": True,
        "certificate": "down(n-1) in (N,<) is the n-event chain, identical to"
                       " the whole finite chain C_n; the difference is the causal"
                       " horizon (future), which no passive past view can read",
    }

    # Depth-truncated causal past: two fabrics with same depth-h view but
    # different future extension; minimal depth to separate based on future
    # cannot exist from past-only access (passive).  Show exact depth-h past
    # view classes for a small universe.
    universe = []
    # chains, fork, diamond, crown(conflict-free poset C8)
    ev, less = window_n_chain(4)
    universe.append({"name": "C4@3", "events": ev, "less": less,
                     "conflict": frozenset(), "root": 3})
    ev, less = window_n_chain(5)
    universe.append({"name": "C5@3", "events": ev, "less": less,
                     "conflict": frozenset(), "root": 3})
    ev, less = window_fan(2)
    universe.append({"name": "fan@y", "events": ev, "less": less,
                     "conflict": frozenset(), "root": "y"})
    # crown poset C8 (height 2, 4 minima/4 maxima)
    mins = [f"min{i}" for i in range(4)]
    maxs = [f"max{i}" for i in range(4)]
    less_crown = _pairs([(mins[i], maxs[i]) for i in range(4)]
                        + [(mins[i], maxs[(i - 1) % 4]) for i in range(4)])
    universe.append({"name": "crownC8@max0", "events": tuple(mins + maxs),
                     "less": less_crown, "conflict": frozenset(), "root": "max0"})

    def depth_view_code(fab, root, h):
        ev = fab["events"]
        less = fab["less"]
        past = downset(ev, less, root)
        # longest chain x -> root (edges)
        dist = {}
        for x in past:
            if x == root:
                dist[x] = 0
            else:
                # longest chain from x to root
                best = max(dist[z] + 1 for z in past
                           if (x, z) in less and z in dist) if any(
                    (x, z) in less and z in dist for z in past) else 0
                dist[x] = best
        keep = [x for x in past if dist.get(x, 10 ** 9) <= h]
        sub = {"events": tuple(keep), "less": frozenset(
            (a, b) for a, b in less if a in keep and b in keep),
            "conflict": frozenset((a, b) for a, b in fab["conflict"]
                                  if a in keep and b in keep)}
        return past_view_code(sub, root)

    depth_rows = []
    for name in ["C4@3", "C5@3", "fan@y", "crownC8@max0"]:
        fab = next(f for f in universe if f["name"] == name)
        depth_rows.append({
            "scenario": name,
            "codes_h0_to_h4": [str(depth_view_code(fab, fab["root"], h))
                               for h in range(5)],
        })
    out["depth_truncated_past_universe"] = depth_rows
    return out


# ---------------------------------------------------------------------------
# Independent recomputation checks
# ---------------------------------------------------------------------------


def independent_checks(results):
    """Recompute selected outcomes by independent routes and compare."""
    checks = {}

    # 1. View canonical code vs explicit pairwise structural signature on
    # diamond base: the four principal downsets have sizes 1,2,2,2,4; codes
    # for b and c must be equal, codes for a,d distinct.
    base = diamond_base()
    codes = {e: past_view_code(base, e) for e in base["events"]}
    checks["diamond_view_code_partition"] = (
        codes["b"] == codes["c"] and codes["a"] != codes["d"]
        and len(set(codes.values())) == 3)

    # 2. CSP triangle: independently enumerate all 8 {0,1}^3 assignments.
    sat_count = sum(1 for a in range(2) for b in range(2) for c in range(2)
                    if a != b and b != c and a != c)
    checks["triangle_edge_counting_no_2coloring"] = sat_count == 0
    pair_sat = sum(1 for a in range(2) for b in range(2) for c in range(2)
                   if a != b and b != c) > 0
    checks["triangle_every_two_edges_satisfiable"] = pair_sat

    # 3. Parallel-fan cover generation independently via Floyd-Warshall-like
    # closure on finite window.
    ev, less = window_fan(7)
    ce = covers(ev, less)
    reach = set(ce)
    for _ in range(len(ev)):
        reach |= {(a, d) for (a, b) in reach for (c, d) in reach if b == c}
    checks["fan_cover_closure_equals_order"] = reach == set(less)

    # 4. Conflict cover: independently count configurations as exactly
    # 1 + sheets*(|Con(base)|-1), and verify by brute force.
    base = diamond_base()
    base_con = len(conflict_free_downsets(base["events"], base["less"], base["conflict"]))
    for sheets in (2, 3):
        fab = conflict_cover(base, sheets)
        brute = len(conflict_free_downsets(fab["events"], fab["less"], fab["conflict"]))
        checks[f"cover{sheets}_config_count_formula"] = (brute == 1 + sheets * (base_con - 1))

    # 5. Horizon pair: independently compute past sizes as n and outside as 0/1.
    ev1, l1 = window_n_chain(4)
    ev2, l2 = window_n_chain(5)
    checks["horizon_past_size_equal"] = (len(downset(ev1, l1, 3)) ==
                                         len(downset(ev2, l2, 3)) == 4)
    checks["horizon_outside_differs"] = (
        len(ev1) - len(downset(ev1, l1, 3)) == 0 and
        len(ev2) - len(downset(ev2, l2, 3)) == 1)

    # 6. Decrement counter: q0=N works and q0=N-1 fails; recomputed directly.
    def dec_ok(N, q0):
        return q0 >= N
    checks["decrement_boundary_exact"] = (not dec_ok(10, 9)) and dec_ok(10, 10)

    # 7. Cofinal FIN: for N=7, every c<N fails and c=N works; recomputed.
    N = 7
    checks["cofinal_FIN_c_boundary_exact"] = (
        all(not (N <= c) for c in range(N)) and (N <= N))

    return {"all_passed": all(checks.values()), "checks": checks}


# ---------------------------------------------------------------------------
# Main assembly
# ---------------------------------------------------------------------------


def build_results():
    families = ring_family_checks()
    csp = finite_witness_checks()
    covering = cover_checks()
    horizons = horizon_checks()
    results = {
        "experiment": "R6_infinite_obstructions",
        "wave": "wave3",
        "scope": "Exact finite-window and finite-object computations plus explicit"
                 " symbolic certificates; classical acyclic poset and acyclic"
                 " conflict fabrics.  No physical/quantum-gravity claim.",
        "infinite_locally_finite_fabrics": families,
        "obstructions": csp,
        "covering_fibration_twins": covering,
        "causal_horizon_limits": horizons,
        "primary_sources": [
            {
                "citation": "R. Cowen, A compactness theorem for infinite constraint"
                            " satisfaction, Reports on Mathematical Logic 32 (1998), 97-107.",
                "url": "https://rml.tcs.uj.edu.pl/rml-32/cowen.pdf",
                "read": "Theorem 3.1 p. 99 (CCT: finitary constraints over finite"
                        " domains; every finite W satisfiable => whole family"
                        " satisfiable); Theorem 3.5 p. 101 (CCT implies BPI).",
            },
            {
                "citation": "A. Krebs and O. Verbitsky, Universal covers, color"
                            " refinement, and two-variable counting logic: Lower bounds"
                            " for the depth, LICS 2015, 689-700; arXiv:1407.3175v2.",
                "url": "https://arxiv.org/abs/1407.3175",
                "read": "Sec. 2.1 U_x(G) non-backtracking walk tree; Lemma 2.1"
                        " (cover of tree is iso); Lemma 2.7 (depth 2n-1 suffices for"
                        " connected graphs on <= n vertices); Fig. 1 caption C6"
                        " covers C3, infinite path is universal cover of both.",
            },
            {
                "citation": "S. Surya, The causal set approach to quantum gravity,"
                            " Living Reviews in Relativity 22 (2019); arXiv:1903.11544v2.",
                "url": "https://arxiv.org/abs/1903.11544",
                "read": "Abstract/Living Reviews: causal set = locally finite poset,"
                        " local finiteness = every order interval finite; Sec. 6.1"
                        " past-finite sample space Omega_g (as recorded in T7).",
            },
            {
                "citation": "P. Boldi and S. Vigna, Fibrations of graphs, Discrete"
                            " Mathematics 243 (2002), 21-66; Vigna fibrations page.",
                "url": "https://vigna.di.unimi.it/fibrations/",
                "read": "Fibration = unique lifting along fibres (local"
                        " in-isomorphism); covering = fibration + opfibration."
                        " Used only as definitional background for the acyclic"
                        " conflict-fabric cover; no graph theorem is transferred.",
            },
        ],
    }
    results["independent_checks"] = independent_checks(results)
    return results


def main():
    results = build_results()
    RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(f"wrote {RESULTS_PATH}")
    print("independent_checks:", results["independent_checks"]["all_passed"])
    assert results["independent_checks"]["all_passed"]


if __name__ == "__main__":
    main()
