#!/usr/bin/env python3
"""L2 — Exact finite foliations/linearizations of small asynchronous event fabrics.

Self-contained Wave-2 experiment (Computation as Spacetime, lane L2).
Reads no repository files except the output path; standard library only.

Objects
-------
A conflict-free finite event fabric is a labelled poset P=(E,<), where < is
the transitive closure of the causal dependency relation.  A general prime
event structure (E,<,#) is used only for the conflict boundary example.

Enumerated presentation notions
-------------------------------
* linear extension: total order on E extending <.
* strict layering (antichain slice foliation): surjective map tau:E->{0..k-1}
  with x<y => tau(x)<tau(y).  Fibres are nonempty antichains; the ordered
  partition is the foliation.
* cover-preserving layering: a strict layering with tau(y)=tau(x)+1 whenever
  x is covered by y (x<y with no z between).

Outputs results.json next to this file when run as a script.
"""

from __future__ import annotations

import itertools
import json
from fractions import Fraction
from pathlib import Path

# ---------------------------------------------------------------------------
# Poset primitives
# ---------------------------------------------------------------------------


def transitive_closure(elements, relations):
    elems = list(elements)
    if len(set(elems)) != len(elems):
        raise ValueError("duplicate element")
    reach = {e: set() for e in elems}
    for u, v in relations:
        if u not in reach or v not in reach:
            raise ValueError(f"unknown endpoint in {(u, v)}")
        if u == v:
            raise ValueError(f"self relation {u}")
        reach[u].add(v)
    for k in elems:
        for i in elems:
            if k in reach[i]:
                reach[i] |= reach[k]
    for e in elems:
        if e in reach[e]:
            raise ValueError("cyclic relation")
    return frozenset((u, v) for u in elems for v in reach[u])


def make_poset(name, elements, relations):
    elements = tuple(elements)
    le = transitive_closure(elements, relations)
    return {"name": name, "elements": elements, "le": le}


def covers(poset):
    le = poset["le"]
    elems = poset["elements"]
    out = []
    for u in elems:
        for v in elems:
            if (u, v) in le and not any((u, w) in le and (w, v) in le for w in elems):
                out.append((u, v))
    return tuple(sorted(out))


def comparable_pairs(poset):
    return sorted(tuple(sorted((u, v))) for (u, v) in poset["le"])


def incomparable_pairs(poset):
    elems = list(poset["elements"])
    le = poset["le"]
    out = []
    for u, v in itertools.combinations(elems, 2):
        if (u, v) not in le and (v, u) not in le:
            out.append(tuple(sorted((u, v))))
    return sorted(out)


def linear_extensions(poset):
    """All topological sorts, as tuples (deterministic lexicographic order)."""
    elems = list(poset["elements"])
    le = poset["le"]
    out = []

    def rec(prefix, remaining):
        if not remaining:
            out.append(tuple(prefix))
            return
        for e in elems:
            if e not in remaining:
                continue
            # e is minimal among remaining iff no predecessor of e remains
            if all((p, e) not in le for p in remaining):
                rec(prefix + [e], remaining - {e})

    rec([], set(elems))
    return out


def order_ideals(poset):
    """All down-sets (consistent cuts) of the poset."""
    elems = list(poset["elements"])
    le = poset["le"]
    ideals = []
    for r in range(len(elems) + 1):
        for sub in itertools.combinations(elems, r):
            s = set(sub)
            if all(p in s for e in s for (p, q) in le if q == e):
                ideals.append(frozenset(s))
    return ideals


def maximal_antichains(poset):
    elems = list(poset["elements"])
    le = poset["le"]
    out = []
    for r in range(1, len(elems) + 1):
        for sub in itertools.combinations(elems, r):
            s = set(sub)
            if any((u, v) in le or (v, u) in le for u, v in itertools.combinations(s, 2)):
                continue
            # maximal by inclusion: every outside element comparable to some member
            if all(any((x, a) in le or (a, x) in le for a in s) for x in set(elems) - s):
                out.append(frozenset(s))
    return sorted(out, key=lambda a: (len(a), tuple(sorted(a))))


def maximal_chains(poset):
    """Inclusion-maximal chains, listed in causal order."""
    elems = list(poset["elements"])
    le = poset["le"]
    out = []
    for r in range(1, len(elems) + 1):
        for sub in itertools.combinations(elems, r):
            s = set(sub)
            if not all(
                (u, v) in le or (v, u) in le
                for u, v in itertools.combinations(s, 2)
            ):
                continue
            # maximal iff no outside element is comparable with every member
            if all(
                not all((x, y) in le or (y, x) in le for y in s)
                for x in set(elems) - s
            ):
                ordered = tuple(
                    sorted(s, key=lambda e: sum(1 for f in s if (f, e) in le))
                )
                out.append(ordered)
    return sorted(out)


def cutset_maximal_antichains(poset):
    """Maximal antichains meeting every maximal chain."""
    mcs = maximal_chains(poset)
    out = []
    for a in maximal_antichains(poset):
        if all(set(a) & set(c) for c in mcs):
            out.append(a)
    return out


# ---------------------------------------------------------------------------
# Layerings / foliations
# ---------------------------------------------------------------------------


def canonical_layering(elements, levels):
    """Canonical ordered partition from any strict order-preserving integer clock."""
    used = sorted(set(levels))
    rank = {v: i for i, v in enumerate(used)}
    canon = tuple(rank[levels[i]] for i in range(len(elements)))
    k = max(canon) + 1
    return tuple(
        frozenset(elements[i] for i in range(len(elements)) if canon[i] == lv)
        for lv in range(k)
    )


def layering_key(layering):
    return tuple(tuple(sorted(layer)) for layer in layering)


def strict_layerings(poset):
    """All strict order-preserving surjections onto a finite total order.

    Enumerated by assigning levels in range(n) and canonicalising.  A finite
    poset admits a strict layering iff it is acyclic (always here).
    """
    elems = list(poset["elements"])
    n = len(elems)
    idx = {e: i for i, e in enumerate(elems)}
    le_idx = [(idx[u], idx[v]) for (u, v) in poset["le"]]
    found = set()
    for levels in itertools.product(range(n), repeat=n):
        ok = True
        for i, j in le_idx:
            if not levels[i] < levels[j]:
                ok = False
                break
        if ok:
            found.add(canonical_layering(elems, levels))
    return sorted(found, key=layering_key)


def is_cover_preserving(poset, layering):
    level = {}
    for i, layer in enumerate(layering):
        for e in layer:
            level[e] = i
    if any(not layer for layer in layering):
        return False
    # strictness check
    for (u, v) in poset["le"]:
        if not level[u] < level[v]:
            return False
    # cover step check
    for (u, v) in covers(poset):
        if level[v] != level[u] + 1:
            return False
    return True


def cover_preserving_layerings(poset):
    return [lay for lay in strict_layerings(poset) if is_cover_preserving(poset, lay)]


def layering_to_pairs(layering):
    """Unordered pairs of events placed at the same level."""
    pairs = []
    for layer in layering:
        for u, v in itertools.combinations(sorted(layer), 2):
            pairs.append((u, v))
    return sorted(pairs)


def layering_to_linear_extensions(layering):
    """All linear extensions refining a layering (arbitrary order inside layers)."""
    out = []
    layer_lists = [sorted(layer) for layer in layering]
    for choices in itertools.product(*[list(itertools.permutations(l)) for l in layer_lists]):
        out.append(tuple(e for block in choices for e in block))
    return out


def foliation_stats(poset, layerings=None):
    if layerings is None:
        layerings = strict_layerings(poset)
    per = []
    union_pairs = set()
    inter_pairs = None
    for lay in layerings:
        pairs = set(layering_to_pairs(lay))
        union_pairs |= pairs
        inter_pairs = pairs if inter_pairs is None else (inter_pairs & pairs)
        per.append(
            {
                "layers": [sorted(layer) for layer in lay],
                "num_slices": len(lay),
                "level_sizes": [len(layer) for layer in lay],
                "simultaneous_pairs": [list(p) for p in sorted(pairs)],
                "num_simultaneous_pairs": len(pairs),
            }
        )
    if inter_pairs is None:
        inter_pairs = set()
    comp_ever = [list(p) for p in sorted(union_pairs) if (p[0], p[1]) in poset["le"] or (p[1], p[0]) in poset["le"]]
    return {
        "num_foliations": len(layerings),
        "slices_per_foliation": sorted({len(l) for l in layerings}),
        "simultaneous_pair_counts": sorted({len(layering_to_pairs(l)) for l in layerings}),
        "simultaneous_pairs_ever": [list(p) for p in sorted(union_pairs)],
        "simultaneous_pairs_always": [list(p) for p in sorted(inter_pairs)],
        "comparable_pairs_ever_simultaneous": comp_ever,
        "foliations": per,
    }


# ---------------------------------------------------------------------------
# Order-complex homology over Q
# ---------------------------------------------------------------------------


def _matrix_rank(matrix):
    """Rank over Q via exact Fraction Gaussian elimination."""
    if not matrix:
        return 0
    rows = len(matrix)
    cols = len(matrix[0])
    m = [row[:] for row in matrix]
    r = 0
    for c in range(cols):
        pivot = None
        for i in range(r, rows):
            if m[i][c] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        m[r], m[pivot] = m[pivot], m[r]
        pv = m[r][c]
        m[r] = [x / pv for x in m[r]]
        for i in range(rows):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                m[i] = [m[i][k] - f * m[r][k] for k in range(cols)]
        r += 1
        if r == rows:
            break
    return r


def order_complex_betti(poset):
    """Betti numbers (standard, β0 = number of connected components) over Q.

    Simplices are nonempty chains of the poset.  This is a computable cross-check,
    not by itself a proof of homotopy equivalence.
    """
    elems = list(poset["elements"])
    le = poset["le"]
    chains_by_dim = {}
    for r in range(1, len(elems) + 1):
        lst = []
        for sub in itertools.combinations(elems, r):
            if all((u, v) in le or (v, u) in le for u, v in itertools.combinations(sub, 2)):
                lst.append(frozenset(sub))
        if lst:
            chains_by_dim[r - 1] = lst
    max_dim = max(chains_by_dim)
    boundary_ranks = {}
    for d in range(1, max_dim + 1):
        cols = chains_by_dim.get(d, [])
        rows = chains_by_dim.get(d - 1, [])
        m = [[Fraction(0) for _ in cols] for _ in rows]
        row_index = {s: i for i, s in enumerate(rows)}
        for j, s in enumerate(cols):
            ordered = sorted(s)
            for i, x in enumerate(ordered):
                face = s - {x}
                m[row_index[face]][j] += Fraction((-1) ** i)
        boundary_ranks[d] = _matrix_rank(m)
    betti = {}
    for d in range(max_dim + 1):
        nd = len(chains_by_dim.get(d, []))
        rank_d = boundary_ranks.get(d, 0)
        rank_next = boundary_ranks.get(d + 1, 0)
        betti[f"beta_{d}"] = nd - rank_d - rank_next
    betti["euler_characteristic"] = sum(
        (-1) ** int(k.split("_")[1]) * v for k, v in betti.items() if k.startswith("beta_")
    )
    return betti


# ---------------------------------------------------------------------------
# Subdivision (van Glabbeek–Goltz style action refinement)
# ---------------------------------------------------------------------------


def subdivide(poset, multiplicities, chain=True):
    """Replace each event e by multiplicities[e] copies.

    chain=True: copies form a chain (bounded chain subdivision, unique top).
    chain=False: copies form an antichain (unbounded/unbounded-in-poset refinement).
    Macro relation x<y makes every copy of x precede every copy of y.
    """
    new_elems = []
    for e in poset["elements"]:
        k = multiplicities.get(e, 1)
        new_elems.extend((e, i) for i in range(k))
    relations = set()
    if chain:
        for e in poset["elements"]:
            k = multiplicities.get(e, 1)
            for i in range(k - 1):
                relations.add(((e, i), (e, i + 1)))
    for (u, v) in poset["le"]:
        ku = multiplicities.get(u, 1)
        kv = multiplicities.get(v, 1)
        for i in range(ku):
            for j in range(kv):
                relations.add(((u, i), (v, j)))
    elems_tuple = tuple(new_elems)
    le = transitive_closure(elems_tuple, relations)
    macro = {x: x[0] for x in elems_tuple}
    return {
        "elements": elems_tuple,
        "le": le,
        "macro_projection": macro,
        "base": poset["name"],
        "chain_subdivision": chain,
        "multiplicities": dict(multiplicities),
    }


def width(poset):
    elems = list(poset["elements"])
    le = poset["le"]
    best = 0
    for r in range(1, len(elems) + 1):
        for sub in itertools.combinations(elems, r):
            if not any((u, v) in le or (v, u) in le for u, v in itertools.combinations(sub, 2)):
                best = max(best, r)
    return best


def height(poset):
    elems = list(poset["elements"])
    le = poset["le"]

    def longest_from(e):
        ups = [v for v in elems if (e, v) in le]
        return 1 + (max(longest_from(v) for v in ups) if ups else 0)

    return max(longest_from(e) for e in elems)


# ---------------------------------------------------------------------------
# Summaries
# ---------------------------------------------------------------------------


def poset_invariants(poset):
    le = poset["le"]
    lin = linear_extensions(poset)
    inter = None
    for ext in lin:
        rel = {(ext[i], ext[j]) for i in range(len(ext)) for j in range(i + 1, len(ext))}
        inter = rel if inter is None else (inter & rel)
    strict = strict_layerings(poset)
    cp = cover_preserving_layerings(poset)
    return {
        "num_events": len(poset["elements"]),
        "num_comparable_pairs": len(le),
        "num_incomparable_pairs": len(incomparable_pairs(poset)),
        "covers": [list(c) for c in covers(poset)],
        "height": height(poset),
        "width": width(poset),
        "num_order_ideals": len(order_ideals(poset)),
        "num_linear_extensions": len(lin),
        "linear_extensions": [list(x) for x in lin],
        "intersection_of_linear_extensions": sorted(
            [list(p) for p in inter] if inter is not None else []
        ),
        "linear_extension_intersection_equals_causal_order": (
            inter is not None and frozenset(inter) == le
        ),
        "num_maximal_antichains": len(maximal_antichains(poset)),
        "maximal_antichains": [sorted(a) for a in maximal_antichains(poset)],
        "maximal_chains": [list(c) for c in maximal_chains(poset)],
        "maximal_antichains_not_meeting_every_maximal_chain": [
            sorted(a)
            for a in maximal_antichains(poset)
            if a not in set(cutset_maximal_antichains(poset))
        ],
        "order_complex_betti_Q": order_complex_betti(poset),
    }


def _covers_skipping_slice(poset, slice_set):
    """For the strict layering containing `slice_set`, list covers with level gap > 1."""
    out = []
    for lay in strict_layerings(poset):
        if slice_set not in lay:
            continue
        level = {e: i for i, layer in enumerate(lay) for e in layer}
        for u, v in covers(poset):
            if level[v] - level[u] > 1:
                out.append(
                    {
                        "cover": [u, v],
                        "layering": [sorted(l) for l in lay],
                        "level_gap": level[v] - level[u],
                    }
                )
    return out


# ---------------------------------------------------------------------------
# Main experiment
# ---------------------------------------------------------------------------


def build_results():
    # --- Named finite conflict-free fabrics --------------------------------
    diamond = make_poset("diamond", ["a", "b", "c", "d"], [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")])
    # The N poset: x<a, b<y, x<y; all other pairs incomparable.
    n_poset = make_poset("n_poset", ["x", "a", "b", "y"], [("x", "a"), ("b", "y"), ("x", "y")])
    two_chains = make_poset("two_chains", ["a0", "a1", "b0", "b1"], [("a0", "a1"), ("b0", "b1")])
    v_poset = make_poset("v_poset", ["a", "b", "c"], [("a", "b"), ("a", "c")])
    antichain2 = make_poset("antichain2", ["e", "x"], [])
    single_event = make_poset("single_event", ["e"], [])

    posets = {
        "diamond": diamond,
        "n_poset": n_poset,
        "two_chains": two_chains,
        "v_poset": v_poset,
        "antichain2": antichain2,
        "single_event": single_event,
    }

    examples = {}
    for name, p in posets.items():
        inv = poset_invariants(p)
        strict = strict_layerings(p)
        cp = cover_preserving_layerings(p)
        examples[name] = {
            "elements": list(p["elements"]),
            "relations": [list(r) for r in sorted(p["le"])],
            "covers": [list(c) for c in covers(p)],
            "invariants": inv,
            "strict_layering_stats": foliation_stats(p, strict),
            "cover_preserving_layering_stats": foliation_stats(p, cp),
        }

    # --- Retiming: same causal order, presentation-dependent simultaneity --
    retiming = {}
    # diamond clocks
    diamond_clock_sync = {"a": 0, "b": 1, "c": 1, "d": 2}
    diamond_clock_seq = {"a": 0, "b": 1, "c": 2, "d": 3}
    diamond_clock_sync_reparam = {e: 2 * t + 5 for e, t in diamond_clock_sync.items()}

    def clock_layering(p, clock):
        elems = list(p["elements"])
        levels = tuple(clock[e] for e in elems)
        # canonicalise only to compare partitions
        return canonical_layering(elems, levels)

    d_sync = clock_layering(diamond, diamond_clock_sync)
    d_seq = clock_layering(diamond, diamond_clock_seq)
    d_sync_rep = clock_layering(diamond, diamond_clock_sync_reparam)
    retiming["diamond"] = {
        "clock_sync": diamond_clock_sync,
        "clock_seq": diamond_clock_seq,
        "clock_sync_reparameterised": diamond_clock_sync_reparam,
        "foliation_sync": [sorted(l) for l in d_sync],
        "foliation_seq": [sorted(l) for l in d_seq],
        "same_causal_order": (
            all(
                (diamond_clock_sync[u] < diamond_clock_sync[v])
                == (diamond_clock_seq[u] < diamond_clock_seq[v])
                for u, v in diamond["le"]
            )
            and diamond_clock_sync["a"] < diamond_clock_sync["b"] < diamond_clock_sync["d"]
        ),
        "sync_and_seq_induce_same_foliation": d_sync == d_seq,
        "sync_and_reparameterised_induce_same_foliation": d_sync == d_sync_rep,
        "simultaneous_pairs_sync": len(layering_to_pairs(d_sync)),
        "simultaneous_pairs_seq": len(layering_to_pairs(d_seq)),
        "num_slices_sync": len(d_sync),
        "num_slices_seq": len(d_seq),
        "linear_extensions_count_unchanged": len(linear_extensions(diamond)),
    }
    # two independent chains retimed
    tc_clocks = {
        "synchronous": {"a0": 0, "b0": 0, "a1": 1, "b1": 1},
        "staggered_a1_with_b0": {"a0": 0, "b0": 1, "a1": 1, "b1": 2},
        "sequential_a_then_b": {"a0": 0, "a1": 1, "b0": 2, "b1": 3},
    }
    tc_ret = {}
    for label, clock in tc_clocks.items():
        lay = clock_layering(two_chains, clock)
        tc_ret[label] = {
            "clock": clock,
            "foliation": [sorted(l) for l in lay],
            "num_slices": len(lay),
            "simultaneous_pairs": [list(p) for p in layering_to_pairs(lay)],
            "num_simultaneous_pairs": len(layering_to_pairs(lay)),
        }
    retiming["two_chains"] = tc_ret

    # --- Spurious state/object and hidden extended object -------------------
    # 1. N-poset: maximal antichain {a,b} not a cutset; slice hides cover x<y.
    n_slice = frozenset({"a", "b"})
    n_hidden = {
        "slice": sorted(n_slice),
        "is_maximal_antichain": n_slice in set(maximal_antichains(n_poset)),
        "is_cutset_meets_every_maximal_chain": n_slice in set(cutset_maximal_antichains(n_poset)),
        "all_maximal_chains": [list(c) for c in maximal_chains(n_poset)],
        "bypassing_maximal_chain": [list(c) for c in maximal_chains(n_poset) if not (set(c) & n_slice)],
        "covers_skipping_the_slice": [
            {
                "cover": list(c),
                "level_gap": None,
            }
            for c in []
        ],
        "appears_as_layer_in_strict_layering": any(
            n_slice in lay for lay in strict_layerings(n_poset)
        ),
        "covers_skipping_the_slice": _covers_skipping_slice(n_poset, n_slice),
        "strict_layering_containing_slice": [
            [sorted(l) for l in lay]
            for lay in strict_layerings(n_poset)
            if n_slice in lay
        ],
        "appears_as_layer_in_cover_preserving_layering": any(
            n_slice in lay for lay in cover_preserving_layerings(n_poset)
        ),
        "cover_preserving_foliations": [
            [sorted(l) for l in lay] for lay in cover_preserving_layerings(n_poset)
        ],
        "reading": (
            "The maximal antichain {a,b} is a strict-layering slice but not a cutset: "
            "the maximal chain x<y and its cover x⋖y bypass it.  Reading {a,b} as a "
            "complete present hides the genuine extended link x→y; the layering is "
            "not cover-preserving because x⋖y jumps from level 0 to level 2."
        ),
    }

    # 2. Two disjoint chains: synchronous paired object is a slicing artifact.
    tc_strict = strict_layerings(two_chains)
    tc_cp = cover_preserving_layerings(two_chains)
    sync_lay = tuple([frozenset({"a0", "b0"}), frozenset({"a1", "b1"})])
    seq_lay = tuple([frozenset({"a0"}), frozenset({"a1"}), frozenset({"b0"}), frozenset({"b1"})])
    spurious_pair = {
        "fabric": "two_chains: a0<a1, b0<b1, no cross causal relations",
        "synchronous_foliation": [sorted(l) for l in sync_lay],
        "synchronous_foliation_is_cover_preserving": any(lay == sync_lay for lay in tc_cp),
        "sequential_foliation": [sorted(l) for l in seq_lay],
        "sequential_foliation_is_cover_preserving": any(lay == seq_lay for lay in tc_cp),
        "cross_causal_relations": [
            [u, v] for (u, v) in two_chains["le"] if {u[0], v[0]} == {"a", "b"}
        ],
        "paired_object_present_in_synchronous": True,
        "paired_object_present_in_sequential": False,
        "simultaneity_profile_strict": {
            "num_foliations": len(tc_strict),
            "simultaneous_pair_counts": sorted({len(layering_to_pairs(l)) for l in tc_strict}),
        },
        "simultaneity_profile_cover_preserving": {
            "num_foliations": len(tc_cp),
            "simultaneous_pair_counts": sorted({len(layering_to_pairs(l)) for l in tc_cp}),
        },
        "reading": (
            "Synchronised blocks {a0,b0},{a1,b1} present a persistent paired object, "
            "but the chains share no causal relation and no invariant object links them. "
            "Cover-preserving foliations also include staggered and sequential ones, so "
            "even unit-step slicing does not force the pairing."
        ),
    }

    # 3. Conflict boundary: prime event structure r<a, r<b, a#b.
    conflict_events = ["r", "a", "b"]
    conflict_causal = [("r", "a"), ("r", "b")]
    conflict_conflict = [("a", "b")]
    # configurations: conflict-free downsets
    def conflict_free(s):
        return not any({u, v} <= s for u, v in conflict_conflict)

    def downclosed(s):
        return all(p in s for (p, q) in conflict_causal if q in s)

    configs = []
    for r in range(len(conflict_events) + 1):
        for sub in itertools.combinations(conflict_events, r):
            s = set(sub)
            if downclosed(s) and conflict_free(s):
                configs.append(sorted(s))
    # naive underlying DAG poset ignoring conflict
    naive_dag = make_poset(
        "conflict_underlying_dag", conflict_events, conflict_causal
    )
    naive_slices = []
    for lay in strict_layerings(naive_dag):
        for layer in lay:
            if set(layer) == {"a", "b"}:
                naive_slices.append([sorted(l) for l in lay])
    conflict_boundary = {
        "events": conflict_events,
        "causal_order": [list(x) for x in conflict_causal],
        "conflict": [list(x) for x in conflict_conflict],
        "configurations": configs,
        "configuration_antichain_slice_pair_a_b_present": any(
            {"a", "b"} <= set(c) for c in configs
        ),
        "naive_underlying_dag_linear_extensions": [
            list(x) for x in linear_extensions(naive_dag)
        ],
        "naive_underlying_dag_num_strict_layerings": len(strict_layerings(naive_dag)),
        "naive_layerings_containing_conflicting_slice": naive_slices,
        "conflict_aware_runs": [
            {"maximal_configuration": c, "linear_extensions": [list(x) for x in linear_extensions(make_poset("run", c, [(u, v) for (u, v) in conflict_causal if u in c and v in c]))]}
            for c in [sorted(c) for c in configs if len(c) == 2 and not any(set(c) < set(d) for d in configs)]
        ],
        "reading": (
            "Ignoring conflict yields 2 linear extensions and 3 strict layerings on "
            "r<a, r<b, one of which has slice {a,b}; but no configuration contains both "
            "a and b.  A causally admissible antichain is not automatically a consistent "
            "state once conflict is present."
        ),
    }

    # --- Subdivision: counts change, specified invariants preserved ---------
    sub_antichain = subdivide(antichain2, {"e": 2}, chain=True)
    sub_single_chain = subdivide(single_event, {"e": 2}, chain=True)
    sub_single_antichain = subdivide(single_event, {"e": 2}, chain=False)
    sub_v = subdivide(v_poset, {"b": 2}, chain=True)

    def _jsonable(x):
        if isinstance(x, tuple):
            return [_jsonable(y) for y in x]
        if isinstance(x, list):
            return [_jsonable(y) for y in x]
        if isinstance(x, dict):
            return {k: _jsonable(v) for k, v in x.items()}
        return x

    def summary_of(ps):
        inv = poset_invariants(ps)
        return _jsonable({
            "elements": [list(x) if isinstance(x, tuple) else x for x in ps["elements"]],
            "relations": [list(r) for r in sorted(ps["le"])],
            "num_events": inv["num_events"],
            "height": inv["height"],
            "width": inv["width"],
            "num_order_ideals": inv["num_order_ideals"],
            "num_linear_extensions": inv["num_linear_extensions"],
            "linear_extensions": inv["linear_extensions"],
            "num_strict_layerings": len(strict_layerings(ps)),
            "num_cover_preserving_layerings": len(cover_preserving_layerings(ps)),
            "order_complex_betti_Q": inv["order_complex_betti_Q"],
        })

    subdivision = {
        "antichain2_to_subdivided_e": {
            "base": summary_of(antichain2),
            "subdivided": summary_of(sub_antichain),
            "preserved": ["width", "order_complex_betti_Q", "macro_causal_order"],
            "changed": ["num_events", "height", "num_order_ideals", "num_linear_extensions", "num_strict_layerings", "num_cover_preserving_layerings"],
        },
        "single_event_bounded_chain_subdivision": {
            "base": summary_of(single_event),
            "subdivided": summary_of(sub_single_chain),
            "preserved": ["width", "order_complex_betti_Q"],
            "changed": ["num_events", "height", "num_order_ideals", "num_strict_layerings"],
        },
        "single_event_unbounded_antichain_refinement": {
            "base": summary_of(single_event),
            "subdivided": summary_of(sub_single_antichain),
            "preserved": [],
            "changed": ["num_events", "width", "num_order_ideals", "num_linear_extensions", "order_complex_betti_Q"],
            "order_complex_betti_Q_base": order_complex_betti(single_event),
            "order_complex_betti_Q_subdivided": order_complex_betti(sub_single_antichain),
            "homotopy_preserved": False,
            "reading": (
                "Replacing an event by two concurrent copies is an admissible finite "
                "conflict-free refinement but disconnects the order complex (β0 1→2); "
                "boundedness of the refinement controls homotopy preservation."
            ),
        },
        "v_poset_bounded_chain_subdivision": {
            "base": summary_of(v_poset),
            "subdivided": summary_of(sub_v),
            "macro_matches_base_order": (
                {(sub_v["macro_projection"][u], sub_v["macro_projection"][v]) for (u, v) in sub_v["le"] if sub_v["macro_projection"][u] != sub_v["macro_projection"][v]}
                == set(v_poset["le"])
            ),
            "preserved": ["width", "order_complex_betti_Q", "macro causal order"],
            "changed": ["num_events", "height", "num_order_ideals", "num_linear_extensions", "num_strict_layerings", "num_cover_preserving_layerings"],
        },
    }

    # Cross-checks / exact identities
    checks = {
        "all_linear_extension_intersections_recover_causal_order": all(
            examples[name]["invariants"]["linear_extension_intersection_equals_causal_order"]
            for name in examples
        ),
        "no_comparable_pair_simultaneous_in_any_strict_layering": all(
            examples[name]["strict_layering_stats"]["comparable_pairs_ever_simultaneous"] == []
            for name in examples
        ),
        "every_strict_layering_refines_to_only_linear_extensions": all(
            all(
                tuple(ext) in set(linear_extensions(p))
                for lay in strict_layerings(p)
                for ext in layering_to_linear_extensions(lay)
            )
            for p in posets.values()
        ),
        "cover_preserving_layerings_are_a_subset_of_strict_layerings": all(
            set(cover_preserving_layerings(p)) <= set(strict_layerings(p)) for p in posets.values()
        ),
    }

    # Explicit covers bypass verification for N poset
    n_cover_bypass = []
    for (u, v) in covers(n_poset):
        for lay in strict_layerings(n_poset):
            level = {}
            for i, layer in enumerate(lay):
                for e in layer:
                    level[e] = i
            if level[v] - level[u] > 1:
                n_cover_bypass.append({"cover": [u, v], "layering": [sorted(l) for l in lay], "level_gap": level[v] - level[u]})
    checks["n_poset_strict_layerings_with_cover_gap"] = n_cover_bypass

    return {
        "lane": "L2_foliations",
        "program": "Computation as Spacetime — Wave 2",
        "scope": "exact finite asynchronous event fabrics/posets; conflict-free main enumeration plus one conflict boundary example",
        "definitions": {
            "linear_extension": "total order extending the causal partial order",
            "strict_layering": "surjective tau:E->{0..k-1} with x<y => tau(x)<tau(y); fibres nonempty antichains",
            "cover_preserving_layering": "strict layering with tau(y)=tau(x)+1 for every cover x<y",
            "maximal_antichain": "antichain maximal under inclusion",
            "cutset": "maximal antichain meeting every maximal chain",
        },
        "examples": examples,
        "retiming": retiming,
        "spurious_and_hidden": {
            "n_poset_hidden_extended_link": n_hidden,
            "two_chains_spurious_synchronous_object": spurious_pair,
            "conflict_boundary_spurious_state": conflict_boundary,
        },
        "subdivision": subdivision,
        "checks": checks,
    }


def main():
    results = build_results()
    out = Path(__file__).resolve().parent / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
