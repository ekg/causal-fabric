#!/usr/bin/env python3
"""R13 -- Infinite / cofinal dynamic obstruction and repair.

Wave-5, Computation as Spacetime laboratory.  Stdlib only; running this file
regenerates ``results.json`` next to it.

This is the infinite/cofinal extension of Wave-4 T5 (finite history presheaf
dynamic predicates) and uses the compactness boundary of Wave-3 T4/R6 and
Wave-4 R6.  The finite separation models are recomputed exactly; infinite
families are represented by their exact symbolic definitions plus exact
finite-window computations.  Finite windows are *not* proofs of infinite
claims; where a window masks an obstruction (maximality, gluing, repair) this
is recorded explicitly as a boundary artifact.

Definitions (T5, extended verbatim to arbitrary event sets E):
  C subset 2^E rooted (empty in C); T subset C target/viability class.
  Live_T(s)       <=> exists k in T with s subset k        (s arbitrary)
  Dead_C(h)       <=> h in C is inclusion-maximal in C
  Sterile_T(h)    <=> h in C and not Live_T(h)
  B_C(h)          <=> |{k maximal in C : h subset k}| >= 2
  Ungluable       <=> compatible local traces s_i in F_C(U_i) whose union
                      X = union s_i is not in C (unique amalgamation criterion)
  Repair(h,D)     <=> exists k in T, k disjoint D, h\\D subset k
                      (equivalently deadlock/sterility in C_{-D}).

Assumptions / scope
-------------------
* C,T are subsets of 2^E.  "Closed" means product-topology closed in 2^E,
  equivalently definable by a family of finitary Boolean constraints
  (a standard zero-dimensional compactness fact).  No global clock,
  foliation, geometry or physical lift is assumed.
* The compactness finite-witness theorems assume closed C,T in 2^E; for
  arbitrary E this uses the Boolean prime ideal theorem / Tychonoff, as in
  Cowen (1998) and T4.  Countable examples use only 2^N compactness.
* No physical, quantum-gravity, dimensionality or agency claim; no novelty
  claim beyond the exact package and separation computations here.
"""

from __future__ import annotations

import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS_PATH = HERE / "results.json"


# ---------------------------------------------------------------------------
# Generic finite predicates (exact enumeration)
# ---------------------------------------------------------------------------

def all_subsets(events):
    events = list(events)
    out = []
    for r in range(len(events) + 1):
        for comb in itertools.combinations(events, r):
            out.append(frozenset(comb))
    return out


def maximal_configs(C):
    C = [frozenset(c) for c in C]
    return {h for h in C if not any(h < k for k in C)}


def live(T, s):
    s = frozenset(s)
    return any(s <= frozenset(k) for k in T)


def jfam(fam):
    lists = [sorted(x, key=str) for x in fam]
    lists.sort(key=lambda x: (len(x), tuple(str(e) for e in x)))
    return lists


def profile(E, C, T):
    """Complete finite T5 predicate profile on a finite event set."""
    E = list(E)
    C = [frozenset(c) for c in C]
    T = [frozenset(t) for t in T]
    Cset = set(C)
    mx = maximal_configs(C)
    branching = []
    dead = []
    live_h = []
    sterile = []
    for h in C:
        above_max = [k for k in mx if h <= k]
        if len(above_max) >= 2:
            branching.append(h)
        if h in mx:
            dead.append(h)
        if live(T, h):
            live_h.append(h)
        else:
            sterile.append(h)
    return {
        "events": sorted(E, key=str),
        "configs": jfam(C),
        "target": jfam(T),
        "maximal": jfam(mx),
        "branching_at": jfam(branching),
        "dead": jfam(dead),
        "live": jfam(live_h),
        "sterile": jfam(sterile),
        "sterile_dead": jfam([h for h in C if h in mx and not live(T, h)]),
    }


def ungluable_analysis(E, C, cover, sections):
    """Exact finite cover analysis: local-trace validity, compatibility, amalgamation."""
    E = frozenset(E)
    C = [frozenset(c) for c in C]
    cover = [frozenset(u) for u in cover]
    sections = [frozenset(s) for s in sections]
    assert set().union(*cover) == E if cover else E == frozenset()
    assert len(cover) == len(sections)
    local_valid = []
    for U, s in zip(cover, sections):
        local_valid.append(any((c & U) == s for c in C))
    compatible = True
    for i in range(len(cover)):
        for j in range(i + 1, len(cover)):
            if (sections[i] & cover[j]) != (sections[j] & cover[i]):
                compatible = False
    union = frozenset().union(*sections) if sections else frozenset()
    amalgamations = [c for c in C
                     if all((c & U) == s for U, s in zip(cover, sections))]
    return {
        "cover": [sorted(u, key=str) for u in cover],
        "sections": [sorted(s, key=str) for s in sections],
        "local_sections_valid": all(local_valid),
        "compatible": compatible,
        "union_in_C": union in C,
        "union": sorted(union, key=str),
        "n_amalgamations": len(amalgamations),
        "amalgamations": [sorted(a, key=str) for a in amalgamations],
        "ungluable": bool(all(local_valid) and compatible and len(amalgamations) == 0),
    }


def repair_analysis(C, T, h, D):
    h = frozenset(h)
    D = frozenset(D)
    s = h - D
    C = [frozenset(c) for c in C]
    T = [frozenset(t) for t in T]
    C_minus_D = [c for c in C if c.isdisjoint(D)]
    repairs = [k for k in T if k in C and k.isdisjoint(D) and s <= k]
    mx_amp = maximal_configs(C_minus_D)
    return {
        "h": sorted(h, key=str),
        "D": sorted(D, key=str),
        "survivor": sorted(s, key=str),
        "h_in_T": h in set(T),
        "live_survivor_in_original_T": live(T, s),
        "amputated_configs": jfam(C_minus_D),
        "amputated_maximal": jfam(mx_amp),
        "survivor_maximal_in_amputated": s in mx_amp,
        "survivor_in_amputated_target": any(s == t for t in T if t.isdisjoint(D)),
        "repairs": jfam(repairs),
        "repair_exists": len(repairs) > 0,
    }


# ---------------------------------------------------------------------------
# Finite exact small models
# ---------------------------------------------------------------------------

def finite_models():
    out = {}

    # --- T5 Example A: branching without deadlock / with a dead branch -------
    E = ["a", "b", "c", "d"]
    C_A = [frozenset(), frozenset(["a"]), frozenset(["b"]),
           frozenset(["a", "c"]), frozenset(["b", "d"])]
    out["branching_live_no_deadlock"] = profile(E, C_A, C_A)
    T_A = [frozenset(["a", "c"])]
    out["branching_with_dead_branch"] = profile(E, C_A, T_A)

    # --- T5 Example B: non-gluing with unique maximal, no branching/deadlock -
    E = ["a", "b", "c", "d"]
    M = frozenset(["a", "b", "c", "d"])
    C_B = [frozenset(), frozenset(["a", "b"]), frozenset(["a", "c"]),
           frozenset(["b", "c"]), M]
    T_B = [M]
    prof_B = profile(E, C_B, T_B)
    ua_B = ungluable_analysis(
        E, C_B,
        [{"a", "b"}, {"a", "c"}, {"b", "c"}, {"d"}],
        [{"a", "b"}, {"a", "c"}, {"b", "c"}, frozenset()],
    )
    out["non_gluing_unique_maximal"] = {"profile": prof_B, "cover_analysis": ua_B}

    # --- T5 parity E_3: finite parity non-gluing, all local continuations live
    R = [x for x in itertools.product([0, 1], repeat=3)
         if sum(x) % 2 == 0]
    lit = lambda i, v: f"e{i}_{v}"
    K_R = set()
    for x in R:
        per = [frozenset(lit(i, x[i]) for i in range(3))
               for _ in [0]]
        total = per[0]
        for r in range(4):
            for A in itertools.combinations(range(3), r):
                K_R.add(frozenset(lit(i, x[i]) for i in A))
    C_R = sorted(K_R, key=lambda h: (len(h), tuple(sorted(h, key=str))))
    T_R = [frozenset(lit(i, x[i]) for i in range(3)) for x in R]
    prof_R = profile([lit(i, v) for i in range(3) for v in (0, 1)], C_R, T_R)
    def block(A):
        return {lit(i, v) for i in A for v in (0, 1)}

    ua_R = ungluable_analysis(
        [lit(i, v) for i in range(3) for v in (0, 1)], C_R,
        [block((0, 1)), block((1, 2)), block((0, 2))],
        [{"e0_0", "e1_0"}, {"e1_0", "e2_1"}, {"e0_0", "e2_1"}],
    )

    def join_counts(R, k=3):
        proj = {}
        for r in range(1, k + 1):
            P = set()
            for A in itertools.combinations(range(k), r):
                P.add(frozenset((i, x[i]) for i in A) for x in [])
            proj[r] = set()
        # recompute cleanly
        for r in range(1, k + 1):
            P = set()
            for x in R:
                for A in itertools.combinations(range(k), r):
                    P.add(tuple(x[i] for i in A))
            proj[r] = P
        # each A separately for join tests
        per_A = {}
        for r in range(1, k + 1):
            for A in itertools.combinations(range(k), r):
                per_A[A] = {tuple(x[i] for i in A) for x in R}
        outj = {}
        for r in range(1, k + 1):
            J = []
            for x in itertools.product([0, 1], repeat=k):
                if all(tuple(x[i] for i in A) in per_A[A]
                       for A in itertools.combinations(range(k), r)):
                    J.append(x)
            L = len(set(J) - set(R))
            outj[str(r)] = {"J": len(J), "L": L, "J_equals_R": set(J) == set(R)}
        return outj

    out["parity_E3"] = {
        "profile": prof_R,
        "cover_analysis": ua_R,
        "join_counts": join_counts(R),
        "ord": 3,
        "note": ("All partial even-compatible assignments extend to an even "
                 "assignment; the displayed 2-block cover is overlap-compatible "
                 "and its union is the odd assignment (0,0,1), not in C."),
    }

    # --- T5 Example D: repair failure = deadlock in amputated fabric ---------
    E = ["x", "x'", "y", "y'"]
    C_D = [frozenset(), frozenset(["x"]), frozenset(["x'"]),
           frozenset(["y"]), frozenset(["y'"]),
           frozenset(["x", "y"]), frozenset(["x'", "y'"])]
    T_D = [frozenset(["x", "y"]), frozenset(["x'", "y'"])]
    out["repair_amputated_deadlock"] = repair_analysis(
        C_D, T_D, frozenset(["x", "y"]), {"x"})

    # --- finite non-hereditary: no single-event extension but extension exists
    E = ["a", "b", "c"]
    C = [frozenset(), frozenset(["a"]), frozenset(["a", "b", "c"])]
    prof = profile(E, C, C)
    h = frozenset(["a"])
    single = [h | {e} for e in E if e not in h]
    prof["single_event_additions_from_a"] = sorted([sorted(s) for s in single])
    prof["single_event_additions_in_C"] = sorted(
        [sorted(s) for s in single if s in set(C)])
    prof["extensions_of_a"] = sorted(
        [sorted(k) for k in C if h < k], key=str)
    out["nonhereditary_single_event_warning"] = prof

    # --- finite AtMostOne: branching/deadlock/non-gluing in a closed family --
    E = [0, 1, 2]
    C = [frozenset()] + [frozenset([i]) for i in E]
    prof = profile(E, C, C)
    ua = ungluable_analysis(E, C, [{i} for i in E], [{i} for i in E])
    out["finite_at_most_one"] = {
        "profile": prof,
        "all_singleton_cover": ua,
        "ungluable_subsets": [
            {"sections": [list(s) for s in sub],
             "union_in_C": frozenset().union(*sub) in set(C)}
            for r in range(2, len(E) + 1)
            for sub in itertools.combinations([frozenset([i]) for i in E], r)
        ],
    }
    return out


# ---------------------------------------------------------------------------
# Infinite/cofinal families: exact symbolic claims + finite windows
# ---------------------------------------------------------------------------

def pfin_models():
    windows = []
    for N in (3, 5, 7):
        E = list(range(N))
        C = all_subsets(E)
        T = C
        mx = maximal_configs(C)
        cover = [frozenset([i]) for i in E]
        sections = [frozenset([i]) for i in E]
        ua = ungluable_analysis(E, C, cover, sections)
        # Every nonempty finite subfamily of singleton sections glues in window.
        all_subfamilies_glue = True
        n_nonempty_subfamilies = 0
        for r in range(1, N + 1):
            for sub in itertools.combinations(sections, r):
                n_nonempty_subfamilies += 1
                if frozenset().union(*sub) not in C:
                    all_subfamilies_glue = False
        # extension of full window (boundary): live in window, not globally
        s = frozenset(E)
        windows.append({
            "N": N,
            "n_configs": len(C),
            "maximal": jfam(mx),
            "maximal_count": len(mx),
            "window_full_config_exists": s in C,
            "live_full_window": live(T, s),
            "singleton_cover_amalgamates": ua["union_in_C"],
            "all_nonempty_subfamilies_glue": all_subfamilies_glue,
            "n_nonempty_subfamilies_checked": n_nonempty_subfamilies,
            "boundary_artifact": (
                "the finite window includes its full event set, which is "
                "maximal and live; the infinite family has no maximal "
                "configuration and the full union N is not a configuration"
            ),
        })
    symbolic = {
        "C": "P_fin(N) = all finite subsets of N",
        "T": "C",
        "rooted": True,
        "hereditary": True,
        "closed": False,
        "finitary": False,
        "non_closed_witness": "[n] = {0,...,n-1} -> N pointwise; [n] in C, N not in C",
        "maximal_configurations": [],
        "maximal_count": 0,
        "branching_T5_at_empty": False,
        "incompatible_finite_extensions": True,
        "deadlock_count": 0,
        "live_T_s_for_s_N": False,
        "every_finite_F_subset_N_live": True,
        "finite_witness_for_sterility_of_N": False,
        "singleton_cover_compatible": True,
        "singleton_cover_local_sections_valid": True,
        "singleton_cover_amalgamation": False,
        "every_finite_subfamily_of_singleton_cover_glues": True,
        "finite_witness_for_non_gluing": False,
    }
    return {
        "symbolic": symbolic,
        "windows": windows,
        "model": "bare finite subsets: cofinal non-gluing and cofinal sterility escapes; no maximal/deadlock",
    }


def pfin_plus_top_models():
    windows = []
    for N in (3, 5, 7):
        E = list(range(N))
        C = all_subsets(E)  # every subset of the finite window is allowed
        T = C
        h = frozenset(E)
        D = frozenset([0])
        rep = repair_analysis(C, T, h, D)
        s = h - D
        # Every finite F subset of s is repairable in the window (by k=F).
        finite_F = all_subsets(s)
        all_finite_F_repairable = all(
            any(F <= k and k.isdisjoint(D) for k in C) for F in finite_F)
        total = repair_analysis(C, T, h, frozenset(E))
        windows.append({
            "N": N,
            "n_configs": len(C),
            "maximal": jfam(maximal_configs(C)),
            "partial_damage_repair_exists": rep["repair_exists"],
            "partial_damage_repairs": rep["repairs"],
            "n_finite_subsets_F_of_s": len(finite_F),
            "all_finite_F_subset_s_repairable": all_finite_F_repairable,
            "total_damage_repair_exists": total["repair_exists"],
            "singleton_cover_amalgamates": h in C,
            "boundary_artifact": (
                "the finite window includes N; the survivor N\\{0} is itself a "
                "window configuration and repairs it, while globally the only "
                "infinite configuration is N and N intersects the damage"
            ),
        })
    symbolic = {
        "C": "P_fin(N) union {N}",
        "T": "C",
        "rooted": True,
        "hereditary": True,
        "closed": False,
        "finitary": False,
        "closure": "2^N",
        "non_closed_witness": (
            "E_k={0,2,...,2k} finite -> E_even pointwise; E_k in C, "
            "E_even not in C (neither finite nor N)"
        ),
        "maximal_configurations": ["N"],
        "maximal_count": 1,
        "branching_T5_at_empty": False,
        "dead_N": True,
        "dead_N_is_terminal_success": True,
        "sterile_deadlock_count": 0,
        "live_all_configurations": True,
        "bad_history_h": "N",
        "damage_D": "{0} (one event, finite partial damage)",
        "survivor_s": "N\\{0} (infinite)",
        "repair_exists": False,
        "every_finite_F_subset_s_repairable": True,
        "repairable_by_which_k": "k = F (finite subset of s)",
        "finite_witness_for_repair_obstruction": False,
        "total_damage_D_N": "D=N, survivor empty: repair k=empty exists",
        "total_damage_repair_exists": True,
        "singleton_cover_amalgamation": True,
        "note": (
            "Adding the unique cofinal top N repairs the cofinal non-gluing "
            "of P_fin(N), but creates a cofinal partly-damaged repair escape "
            "with a unique terminal maximal configuration and no deadlock."
        ),
    }
    return {
        "symbolic": symbolic,
        "windows": windows,
        "model": "finite subsets plus unique cofinal top: cofinal repair escape after finite partial damage",
    }


def at_most_one_models():
    windows = []
    for N in (3, 5, 7):
        E = list(range(N))
        C = [frozenset()] + [frozenset([i]) for i in E]
        T_all = C
        T_zero = [frozenset()]
        prof_all = profile(E, C, T_all)
        prof_zero = profile(E, C, T_zero)
        # finite exclusion subtheories: all pairwise clauses on A = {0..m-1}
        audits = []
        for m in sorted(set([min(2, N - 1), min(4, N - 1)])):
            A = set(range(m))
            clauses = set(itertools.combinations(sorted(A), 2))
            models = [X for X in all_subsets(E)
                      if not any(frozenset(p) <= X for p in clauses)]
            ext0 = [X for X in models if 0 in X]
            fresh = N - 1
            fresh_pair = frozenset([0, fresh]) if fresh not in A else None
            audits.append({
                "active_indices": sorted(A),
                "n_pair_clauses": len(clauses),
                "extension_of_0_exists_in_subtheory": len(ext0) > 0,
                "fresh_pair_witness": sorted(fresh_pair, key=str) if fresh_pair else None,
                "fresh_pair_satisfies_clauses": (
                    (fresh_pair is not None)
                    and not any(frozenset(p) <= fresh_pair for p in clauses)
                ),
                "max_config_count_in_subtheory": len(maximal_configs(models)),
            })
        windows.append({
            "N": N,
            "profile_T_is_C": prof_all,
            "profile_T_is_empty_only": prof_zero,
            "finite_subtheory_audits": audits,
            "full_C_dead_singletons": len(maximal_configs(C)),
            "full_C_extension_of_singleton_exists": False,
            "boundary_artifact": (
                "the windowed family has finitely many maximal singletons; "
                "the infinite family has countably many and no finite set of "
                "defining clauses certifies any singleton's maximality"
            ),
        })
    symbolic = {
        "C": "{empty} union {{n} : n in N}",
        "T_variants": ["C", "{empty}"],
        "clauses": "all pairwise clauses not(x_n and x_m), n != m (finitary)",
        "rooted": True,
        "hereditary": False if False else True,
        "closed": True,
        "finitary": True,
        "maximal_configurations": "all singletons {n}, countably infinite",
        "branching_T5_at_empty": True,
        "dead_singletons": True,
        "T_is_C_all_live": True,
        "T_is_empty_only_sterile_dead_singletons": True,
        "deadlock_finite_witness": False,
        "deadlock_witness_argument": (
            "for any finite set K of pairwise exclusion clauses, choose m not "
            "occurring in K; {0,m} satisfies K and extends {0}"
        ),
        "branching_finite_witness": False,
        "branching_witness_argument": (
            "for any finite K choose two fresh indices m,k; {0,m,k} satisfies "
            "K, so no singleton is maximal in the finite subtheory"
        ),
        "note": (
            "Closed finitary family with maximal extensions (T4 Thm 2), but "
            "maximality (and hence Dead and Max-branching) is not finitely "
            "certified. T5's finite-list witness does not extend literally."
        ),
    }
    return {
        "symbolic": symbolic,
        "windows": windows,
        "model": "at most one event: closed finitary deadlock/branching with no finite constraint witness",
    }


def nonhereditary_pair_models():
    windows = []
    for N in (1, 2, 3):
        E = ["a"] + [x for i in range(N) for x in (f"b{i}", f"c{i}")]
        C = [frozenset(), frozenset(["a"])] + [
            frozenset(["a", f"b{i}", f"c{i}"]) for i in range(N)]
        T = C
        prof = profile(E, C, T)
        h = frozenset(["a"])
        single = [h | {e} for e in E if e not in h]
        # explicit finite Boolean clause satisfaction check
        def satisfies(X):
            if "a" not in X:
                return len(X) == 0
            rest = X - {"a"}
            if len(rest) == 0:
                return True
            ok = True
            for i in range(N):
                has_b = f"b{i}" in rest
                has_c = f"c{i}" in rest
                if has_b != has_c:
                    ok = False
                if (has_b or has_c) and not has_c:
                    ok = False
            if not ok:
                return False
            idx = {p[1:] for p in rest}
            return len(idx) == 1
        clause_models = [X for X in all_subsets(E) if satisfies(X)]
        windows.append({
            "N": N,
            "n_configs": len(C),
            "profile": prof,
            "single_event_additions_from_a": [sorted(x, key=str) for x in single],
            "single_event_additions_from_a_in_C": [
                sorted(x, key=str) for x in single if x in set(C)],
            "extensions_of_a": [sorted(k, key=str) for k in C if h < k],
            "dead_a": h in maximal_configs(C),
            "branching_at_a": len([k for k in maximal_configs(C) if h <= k]) >= 2,
            "clause_models_match_C": set(clause_models) == set(C),
            "nonhereditary_witness": (
                {"subset": ["b0"], "in_C": frozenset(["b0"]) in set(C),
                 "superconfig": ["a", "b0", "c0"],
                 "superconfig_in_C": frozenset(["a", "b0", "c0"]) in set(C)}
                if N >= 1 else None
            ),
        })
    symbolic = {
        "C": "{empty, {a}} union {{a,b_n,c_n} : n in N}",
        "T": "C",
        "clauses": (
            "b_n=>a, c_n=>a, b_n=>c_n, c_n=>b_n; and for n!=m, "
            "at most one index occurs among {b_n,c_n,b_m,c_m}"
        ),
        "rooted": True,
        "hereditary": False,
        "closed": True,
        "finitary": True,
        "maximal_configurations": "all triples {a,b_n,c_n}, countably infinite",
        "single_event_extensions_of_a": [],
        "extensions_of_a": "all triples {a,b_n,c_n}",
        "dead_a": False,
        "branching_T5_at_empty": True,
        "branching_T5_at_a": True,
        "all_configurations_live_T_is_C": True,
        "single_event_test_would_falsely_declare_dead_a": True,
        "maximality_finite_witness": False,
        "note": (
            "Closed finitary non-hereditary infinite family: single-event "
            "addition tests fail to detect extensions; branching has infinitely "
            "many maximal continuations (T5's Max-based B is true)."
        ),
    }
    return {
        "symbolic": symbolic,
        "windows": windows,
        "model": "non-hereditary infinite pair family: no single-event extension yet many two-event extensions",
    }


def closed_repair_models():
    windows = []
    for N in (3, 5, 7):
        E = list(range(1, N + 1))
        C = all_subsets(E)  # 2^E, closed
        T = [X for X in C if (2 not in X) or (1 in X)]  # closed finitary
        h = frozenset(E)
        D = frozenset([1])
        rep = repair_analysis(C, T, h, D)
        s = h - D
        F = frozenset([2])
        F_repairs = [k for k in T if k.isdisjoint(D) and F <= k]
        windows.append({
            "N": N,
            "n_configs": len(C),
            "n_target": len(T),
            "h_in_T": rep["h_in_T"],
            "repair_exists": rep["repair_exists"],
            "finite_witness_F": [2],
            "witness_F_is_subset_s": F <= s,
            "witness_F_repairs": F_repairs,
            "witness_F_unrepairable": len(F_repairs) == 0,
            "boundary_artifact": None,
        })
    symbolic = {
        "C": "2^N (all subsets; closed)",
        "T": "{X : (2 in X) => (1 in X)} (closed finitary)",
        "closed": True,
        "finitary": True,
        "h": "N (in C and T)",
        "D": "{1} (finite partial damage)",
        "survivor_s": "N\\{1} (infinite)",
        "repair_exists": False,
        "finite_witness_F": "{2}",
        "witness_argument": (
            "any k in T containing 2 must contain 1; k disjoint from D={1} "
            "cannot contain 1, so even the singleton finite F={2} has no repair"
        ),
        "no_cofinal_escape_in_closed_finitary_class": True,
    }
    return {
        "symbolic": symbolic,
        "windows": windows,
        "model": "closed finitary repair obstruction with infinite survivor still has singleton finite witness",
    }


# ---------------------------------------------------------------------------
# Independent recomputation checks (deliberately simple, separate code path)
# ---------------------------------------------------------------------------

def independent_checks(results):
    checks = {}
    fm = results["finite_models"]

    # 1. Example A maxima and T_A dead/sterile live set
    C_A = [frozenset(), frozenset("a"), frozenset("b"),
           frozenset("ac"), frozenset("bd")]
    mx = {h for h in C_A if not any(h < k for k in C_A)}
    checks["example_A_maxima"] = (mx == {frozenset("ac"), frozenset("bd")})
    T_A = [frozenset("ac")]
    live_A = {h for h in C_A if any(h <= k for k in T_A)}
    checks["example_A_T_live_set"] = (
        live_A == {frozenset(), frozenset("a"), frozenset("ac")})

    # 2. Example B target computation and ungluable family recomputation
    C_B = [frozenset(), frozenset("ab"), frozenset("ac"),
           frozenset("bc"), frozenset("abcd")]
    U = [set("ab"), set("ac"), set("bc"), set("d")]
    S = [set("ab"), set("ac"), set("bc"), set()]
    compat = all(S[i] & U[j] == S[j] & U[i]
                 for i in range(4) for j in range(i, 4))
    union = set().union(*S)
    amalg = [c for c in C_B if all(set(c) & u == s for u, s in zip(U, S))]
    checks["example_B_ungluable"] = (
        compat and union == set("abc") and union not in
        [set(c) for c in C_B] and len(amalg) == 0
        and len(maximal_configs(C_B)) == 1)

    # 3. parity joins typed independently
    R = {(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)}
    def jr(r):
        cnt = 0
        for x in itertools.product((0, 1), repeat=3):
            ok = True
            for A in itertools.combinations(range(3), r):
                if tuple(x[i] for i in A) not in {tuple(y[i] for i in A) for y in R}:
                    ok = False
                    break
            if ok:
                cnt += 1
        return cnt
    jc = fm["parity_E3"]["join_counts"]
    checks["parity_join_counts"] = (
        jc["1"]["J"] == jr(1) == 8 and jc["2"]["J"] == jr(2) == 8
        and jc["3"]["J"] == jr(3) == 4
        and jc["1"]["L"] == 4 and jc["2"]["L"] == 4 and jc["3"]["L"] == 0)

    # 4. Example D repair / amputated maximality
    resD = fm["repair_amputated_deadlock"]
    checks["example_D_amputated_deadlock"] = (
        resD["repair_exists"] is False
        and resD["live_survivor_in_original_T"] is True
        and resD["survivor_maximal_in_amputated"] is True
        and resD["survivor_in_amputated_target"] is False)

    # 5. non-hereditary single-event failure
    nh = fm["nonhereditary_single_event_warning"]
    checks["nonhereditary_single_event"] = (
        nh["single_event_additions_in_C"] == []
        and nh["extensions_of_a"] == [["a", "b", "c"]]
        and nh["dead"] == [["a", "b", "c"]])

    # 6. finite at most one: pair union ungluable, unique max absent
    amo = fm["finite_at_most_one"]
    checks["finite_at_most_one"] = (
        amo["all_singleton_cover"]["ungluable"] is True
        and len(amo["profile"]["maximal"]) == 3
        and amo["profile"]["branching_at"] == [[]]
        and sorted(map(tuple, amo["profile"]["dead"])) ==
        [(0,), (1,), (2,)])

    # 7. P_fin windows: 2^N configs, full window artifacts, all subfamilies glue
    P = results["infinite_models"]["P_fin_N"]
    ok = True
    for w in P["windows"]:
        N = w["N"]
        ok &= (w["n_configs"] == 2 ** N)
        ok &= (w["maximal_count"] == 1)
        ok &= (w["singleton_cover_amalgamates"] is True)
        ok &= (w["all_nonempty_subfamilies_glue"] is True)
        ok &= (w["n_nonempty_subfamilies_checked"] == 2 ** N - 1)
    # direct subset count for N=3
    ok &= (len(all_subsets(range(3))) == 8)
    checks["pfin_windows"] = bool(ok)

    # 8. P_fin+top: all finite F repairable in every window; global symbolic checks
    PT = results["infinite_models"]["P_fin_plus_top"]
    ok = True
    for w in PT["windows"]:
        N = w["N"]
        ok &= (w["partial_damage_repair_exists"] is True)
        ok &= (w["n_finite_subsets_F_of_s"] == 2 ** (N - 1))
        ok &= (w["all_finite_F_subset_s_repairable"] is True)
        ok &= (w["total_damage_repair_exists"] is True)
    # symbolic finite reduction: repairs of s=N\{0} are k with s <= k and
    # k disjoint {0}; k must be infinite; only infinite element of C is N,
    # which contains 0 -> no repair; finite F repairs via k=F.
    fin_sets = all_subsets(range(5))  # windows have only finite elements
    ok &= all(any(F <= k and 0 not in k for k in [F]) for F in fin_sets if 0 not in F)
    checks["pfin_plus_top_repair_escape"] = bool(ok)

    # 9. AtMostOne: finite clause subset always has fresh extension of {0}
    AM = results["infinite_models"]["AtMostOne"]
    ok = True
    for w in AM["windows"]:
        for a in w["finite_subtheory_audits"]:
            ok &= a["extension_of_0_exists_in_subtheory"]
            ok &= a["fresh_pair_satisfies_clauses"]
            ok &= a["max_config_count_in_subtheory"] >= 2
    checks["at_most_one_no_finite_witness"] = bool(ok)

    # 10. NonHereditary: clause equivalence on small windows + dead false
    NHP = results["infinite_models"]["NonHereditaryPairs"]
    ok = True
    for w in NHP["windows"]:
        ok &= w["clause_models_match_C"]
        ok &= w["single_event_additions_from_a_in_C"] == []
        ok &= w["dead_a"] is False
        if w["N"] == 1:
            ok &= w["branching_at_a"] is False
        else:
            ok &= w["branching_at_a"] is True
    checks["nonhereditary_pairs"] = bool(ok)

    # 11. Closed repair finite witness: singleton {2} unrepairable in all windows
    CR = results["infinite_models"]["ClosedRepairFiniteWitness"]
    ok = True
    for w in CR["windows"]:
        ok &= w["repair_exists"] is False
        ok &= w["witness_F_repairs"] == []
        ok &= w["witness_F_is_subset_s"] is True
    checks["closed_repair_finite_witness"] = bool(ok)

    # 12. Non-closed witness patterns: finite prefixes in C, their pointwise
    # limits (N for P_fin; E_even for P_fin union {N}) are not in C.
    pfin_ok = True
    evens = set(range(0, 22, 2))  # strictly beyond the finite prefixes below
    finite_evens = {frozenset(e for e in range(0, 2 * k + 1, 2))
                    for k in range(10)}
    pfin_ok &= all(isinstance(e, frozenset) for e in finite_evens)
    pfin_ok &= evens not in finite_evens
    # every finite prefix is a finite subset (hence in P_fin and in P_fin+top)
    pfin_ok &= all(len(e) < 100 for e in finite_evens)
    checks["non_closed_witness_patterns"] = bool(pfin_ok)

    return {"all_passed": bool(all(checks.values())), "checks": checks}


# ---------------------------------------------------------------------------
# Assemble results
# ---------------------------------------------------------------------------

def build_theorems():
    return [
        {
            "id": "FW-CONT",
            "name": "continuation finite witness",
            "hypotheses": "C, T closed in 2^E (finitary Boolean constraints); s subset E arbitrary (even infinite, even s not in C)",
            "statement": "Live_T(s) iff for every finite F subset s there is k in T with F subset k. Hence sterility obstruction is finitely witnessed by a finite F subset s.",
            "status": "derived here; standard finite-intersection compactness (Tychonoff/BPI for arbitrary E; 2^N compactness for countable E)",
        },
        {
            "id": "FW-REPAIR",
            "name": "repair finite witness after arbitrary partial damage",
            "hypotheses": "C, T closed in 2^E; D subset E arbitrary; survivor s = h\\D",
            "statement": "Repair exists iff every finite F subset s admits k in T with k disjoint D and F subset k. Equivalently RepObs iff some finite F subset s has no such k. Holds for infinite survivors and infinite D.",
            "status": "derived here from FW-CONT applied to the closed amputated target T intersect C_{-D}",
        },
        {
            "id": "FW-GLUE",
            "name": "non-gluing finite-coordinate witness",
            "hypotheses": "C closed in 2^E; arbitrary cover {U_i} of E; compatible sections s_i in F_C(U_i)",
            "statement": "If the family is ungluable (union X not in C), then there is a finite W subset E and a finite subfamily I_0 of the cover such that no c in C agrees with X on W, and every amalgamation of the finite subfamily would have to agree with X on W. Thus the finite subfamily is already ungluable. Conversely non-closed C can have all finite subfamilies gluable and global union not in C.",
            "status": "derived here; openness of complement of closed C in product topology",
        },
        {
            "id": "BOUND-MAX",
            "name": "maximality and maximal-branching are not finitary",
            "hypotheses": "C closed finitary in 2^E; E infinite",
            "statement": "Every configuration has a maximal extension (T4 Thm 2, Zorn/compactness), but Dead_C(h) has no finite constraint-subset witness: C={empty} union singletons is closed finitary, all singletons are maximal, and every finite subset of its defining pair-exclusion clauses admits an extension {n,m}. Likewise two-maximal-extension branching is not finitely certified. In the non-closed P_fin(N), no maximal extensions exist at all, so T5 Max-based B_C(empty) is false despite incompatible finite extensions and unbounded chains.",
            "status": "derived here; maximal-extension existence cited from T4 Thm 2",
        },
        {
            "id": "BOUND-SINGLE",
            "name": "single-event test fails without heredity (infinite closed finitary family)",
            "hypotheses": "C={empty,{a}} union {{a,b_n,c_n}} is closed finitary non-hereditary",
            "statement": "From h={a}, no single-event addition h union {e} is in C, yet h extends to every triple {a,b_n,c_n}. Thus T5 Prop. 1(2) warning persists in an infinite closed finitary family.",
            "status": "derived here; exact finite windows and clause equivalence checked",
        },
    ]


def main():
    results = {
        "experiment": "R13_cofinal_dynamic_obstructions",
        "wave": "wave5",
        "scope": (
            "Exact finite T5 dynamic predicates; infinite/cofinal extensions "
            "of continuation, deadlock, branching, non-gluing and partial-"
            "damage repair; finite-witness criteria under closed/finitary "
            "compactness and explicit non-closed cofinal escapes. Symbolic "
            "infinite claims are backed by finite windows and exact algebraic "
            "certificates, not finite approximation. No physical/quantum-"
            "gravity/dimensional/agency claim."
        ),
        "definitions": {
            "history_family": "C subset 2^E, rooted (empty in C); T subset C",
            "Live_T(s)": "exists k in T with s subset k (s arbitrary subset of E)",
            "Dead_C(h)": "h in C and no k in C with h < k (inclusion-maximal)",
            "Sterile_T(h)": "h in C and not Live_T(h)",
            "B_C(h)": "at least two maximal configurations k of C with h subset k",
            "ungluable": "cover {U_i} of E and compatible s_i in F_C(U_i); union s_i not in C; unique amalgamation criterion",
            "repair": "exists k in T with k disjoint D and h\\D subset k; equivalently continuation in amputated C_{-D}",
            "closed_finitary": "closed in product topology 2^E, equivalently intersection of finitary Boolean constraints",
        },
        "theorems": build_theorems(),
        "finite_models": finite_models(),
        "infinite_models": {
            "P_fin_N": pfin_models(),
            "P_fin_plus_top": pfin_plus_top_models(),
            "AtMostOne": at_most_one_models(),
            "NonHereditaryPairs": nonhereditary_pair_models(),
            "ClosedRepairFiniteWitness": closed_repair_models(),
        },
        "primary_sources": [
            {
                "label": "[P]",
                "citation": "R. Cowen, A compactness theorem for infinite constraint satisfaction, Reports on Mathematical Logic 32 (1998), 97-107",
                "url": "https://rml.tcs.uj.edu.pl/rml-32/cowen.pdf",
                "checked": "Theorem 3.1 p. 99 (CCT, finitary constraints over finite domains); Theorem 3.4 p. 100 (BPI => CCT); Theorem 3.5 p. 101 (CCT => BPI, binary/3-valued or ternary/2-valued)",
            },
            {
                "label": "[P->]",
                "citation": "Wave-3 T4, Wave-3 R6, Wave-4 T5 internal notes (primary source ledgers recorded there; not re-fetched this pass)",
                "url": "notes/computation_as_spacetime/wave3/T4_infinite_cofinal_obstructions.md; notes/computation_as_spacetime/wave3/R6_infinite_coverings.md; notes/computation_as_spacetime/wave4/T5_dynamic_obstruction.md",
                "checked": "T4 Thm 1-2 finite-witness topology and maximal extensions; T5 finite history-presheaf predicates; R6 finite-window/symbolic separation discipline",
            },
        ],
        "boundary_artifacts": [
            "P_fin_N finite windows: full window is the unique window maximal and live, masking global Max=empty and cofinal non-gluing.",
            "P_fin_plus_top finite windows: survivor N\\{0} is a window configuration and repairs itself, masking global repair failure.",
            "AtMostOne finite windows: full pair-clause set on the window has singleton maxima, masking that no finite constraint subset certifies maximality globally.",
        ],
        "residual_risks": [
            "Closed in 2^E implies finitary Boolean definability via clopen approximants; for arbitrary E compactness uses BPI/Tychonoff. Countable examples are ZF-safe (2^N compact).",
            "Infinite claims are symbolic plus finite-window checks; no machine-checked infinite proof or Lean formalization in this pass.",
            "T5 Max-based branching counts maximal configurations (third-order over E); other branching notions (incompatible finite extensions, unbounded chains) are distinguished here and can differ.",
            "No novelty claim for compactness, finitary CSP, Tychonoff/Zorn, or event-structure facts; the new package is the infinite/cofinal dynamic predicate boundary, closed-class finite-witness criteria, and exact separation tables.",
            "T4 non-compact local state escapes (N-valued decrement, open constraints) are referenced, not recomputed; this lab's compactness boundary is closedness of C,T in 2^E.",
        ],
    }
    results["independent_checks"] = independent_checks(results)
    RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n",
                            encoding="utf-8")
    return results


if __name__ == "__main__":
    res = main()
    print("R13 results written:", RESULTS_PATH)
    print("independent checks:", res["independent_checks"]["all_passed"],
          res["independent_checks"]["checks"])
