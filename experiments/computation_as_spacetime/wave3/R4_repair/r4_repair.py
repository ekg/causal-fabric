#!/usr/bin/env python3
"""R4 -- Damage, repair, replacement lineages and extended-object identity.

Wave 3, Computation as Spacetime laboratory.  Pure standard library; running
this file regenerates ``results.json`` next to it.

Carrier: finite complete causal fabrics (labelled posets).  No global time,
foliation, coordinates or update schedule is used by any definition below.
A realization of a schema is an induced labelled order embedding; a
replacement step is T8 D4 (shared interface, disjoint interiors, successor
in the causal future); a thread is a connected component of the replacement
graph.  Instantaneous-state proxies (identical support, overlapping support,
identical labelled pattern) are computed on the same realizations and their
disagreements with threads are reported.

Exact repair is tested at two levels:
  * state-space codes: damage deletes coordinates, record is the surviving
    tuple; exact repair exists iff the damage-record map is injective (T8
    Prop. 3.3).  The printed T8 witness {00,11}/{01,10} is checked explicitly.
  * fabric realizations: damage excludes interior events from reuse, the
    observer record is the labelled causal past of the surviving support,
    and repair candidates are future realizations sharing the surviving
    boundary with interiors disjoint from the surviving support.
"""

from __future__ import annotations

import itertools
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS_PATH = HERE / "results.json"


# ---------------------------------------------------------------------------
# Finite labelled posets (complete causal fabrics)
# ---------------------------------------------------------------------------


class Fabric:
    def __init__(self, name, events, covers, labels):
        self.name = name
        self.events = tuple(events)
        self.covers = tuple(tuple(c) for c in covers)
        self.labels = dict(labels)
        assert set(self.labels) == set(self.events)
        # reflexive-transitive closure
        reach = {e: {e} for e in self.events}
        for a, b in self.covers:
            reach[a].add(b)
        changed = True
        while changed:
            changed = False
            for x in self.events:
                new = set(reach[x])
                for y in list(reach[x]):
                    new |= reach[y]
                if len(new) > len(reach[x]):
                    reach[x] = new
                    changed = True
        self.reach = reach
        self.le = frozenset((x, y) for x in self.events for y in reach[x])

    def lt(self, x, y):
        return x != y and (x, y) in self.le

    def future(self, subset):
        return frozenset(y for y in self.events if any((x, y) in self.le for x in subset))

    def past(self, subset):
        return frozenset(y for y in self.events if any((y, x) in self.le for x in subset))

    def to_json(self):
        return {
            "name": self.name,
            "events": list(self.events),
            "covers": [list(c) for c in self.covers],
            "labels": {e: self.labels[e] for e in self.events},
            "order_pairs_reflexive": len(self.le),
        }


@dataclass(frozen=True)
class Schema:
    name: str
    events: tuple
    covers: tuple
    boundary: tuple = ()
    label_groups: tuple = ()   # groups of roles that must carry equal fabric labels
    typed_labels: tuple = ()   # ((role, label), ...); empty => data labels free
    partial_labels: tuple = () # ((role, label), ...) constraints on selected roles only

    @property
    def le(self):
        reach = {e: {e} for e in self.events}
        for a, b in self.covers:
            reach[a].add(b)
        changed = True
        while changed:
            changed = False
            for x in self.events:
                new = set(reach[x])
                for y in list(reach[x]):
                    new |= reach[y]
                if len(new) > len(reach[x]):
                    reach[x] = new
                    changed = True
        return frozenset((x, y) for x in self.events for y in reach[x])

    def to_json(self):
        return {
            "name": self.name,
            "events": list(self.events),
            "covers": [list(c) for c in self.covers],
            "boundary": list(self.boundary),
            "label_groups": [list(g) for g in self.label_groups],
            "typed_labels": dict(self.typed_labels) if self.typed_labels else {},
            "partial_labels": dict(self.partial_labels) if self.partial_labels else {},
        }


@dataclass(frozen=True)
class Realization:
    mapping: tuple  # ordered by schema.events
    support: frozenset
    interior: frozenset
    label_sequence: tuple
    type_key: tuple


def enumerate_realizations(fabric: Fabric, schema: Schema):
    roles = schema.events
    sle = schema.le
    boundary = set(schema.boundary)
    typed = dict(schema.typed_labels)
    partial = dict(schema.partial_labels)
    out = []
    seen = set()
    for perm in itertools.permutations(fabric.events, len(roles)):
        m = dict(zip(roles, perm))
        ok = True
        for a in roles:
            for b in roles:
                if ((a, b) in sle) != ((m[a], m[b]) in fabric.le):
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        if typed and any(fabric.labels[m[a]] != typed[a] for a in roles):
            continue
        if partial and any(fabric.labels[m[a]] != partial[a] for a in partial):
            continue
        for group in schema.label_groups:
            labs = {fabric.labels[m[a]] for a in group}
            if len(labs) > 1:
                ok = False
                break
        if not ok:
            continue
        mapping = tuple(m[r] for r in roles)
        support = frozenset(mapping)
        # collapse embeddings related by a schema automorphism fixing the boundary
        dedup_key = (support, tuple(m[b] for b in schema.boundary))
        if dedup_key in seen:
            continue
        seen.add(dedup_key)
        bnd_im = frozenset(m[b] for b in boundary)
        interior = support - bnd_im
        labseq = tuple(fabric.labels[e] for e in mapping)
        out.append(Realization(mapping, support, interior, labseq, None))
    out.sort(key=lambda r: r.mapping)
    # canonical structural type: labelled induced subposet with boundary marks
    typed_out = []
    for r in out:
        bnd_im = frozenset(r.mapping[i] for i, role in enumerate(roles) if role in boundary)
        tk = canonical_labelled(fabric, r.support, bnd_im)
        typed_out.append(Realization(r.mapping, r.support, r.interior, r.label_sequence, tk))
    return typed_out


def canonical_labelled(fabric: Fabric, subset, marked=frozenset()):
    """Canonical key of the labelled induced subposet; marked events carry a bit."""
    events = sorted(subset)
    best = None
    for perm in itertools.permutations(events):
        labels = tuple(fabric.labels[e] for e in perm)
        rel = tuple(
            (i, j)
            for i in range(len(perm))
            for j in range(len(perm))
            if i != j and (perm[i], perm[j]) in fabric.le
        )
        marks = tuple(e in marked for e in perm)
        key = (labels, rel, marks)
        if best is None or key < best:
            best = key
    return best


# ---------------------------------------------------------------------------
# Replacement, threads, proxies, automorphisms
# ---------------------------------------------------------------------------


def replacement_edges(realizations, schema: Schema, fabric: Fabric, mode="strict_interior"):
    """T8 D4 replacement relation A => B through the declared interface.

    mode="literal": exactly T8 D4 conditions (i)-(iii).
    mode="strict_interior": additionally B.interior is in the causal future of
    A.interior whenever A has an interior.  The literal condition is already
    satisfied through the shared boundary when the boundary is a common lower
    bound; the strict variant prevents boundary-only handover from making all
    disjoint realizations mutually replaceable.
    """
    roles = schema.events
    bpos = [i for i, r in enumerate(roles) if r in set(schema.boundary)]
    edges = []
    for i, A in enumerate(realizations):
        for j, B in enumerate(realizations):
            if i == j:
                continue
            # (i) boundary handed over identically
            if any(A.mapping[p] != B.mapping[p] for p in bpos):
                continue
            # (ii) interiors disjoint
            if A.interior & B.interior:
                continue
            # (iii) successor support in causal future of predecessor support
            if not B.support <= fabric.future(A.support):
                continue
            if mode == "strict_interior" and A.interior:
                if not B.interior <= fabric.future(A.interior):
                    continue
            edges.append((i, j))
    return edges


def components(n, edges):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
    groups = defaultdict(list)
    for i in range(n):
        groups[find(i)].append(i)
    return sorted(tuple(sorted(g)) for g in groups.values())


def same_pair_set(part):
    out = set()
    for block in part:
        for a, b in itertools.combinations(block, 2):
            out.add((a, b))
    return out


def partition_report(realizations, schema, fabric, edges):
    n = len(realizations)
    threads = components(n, edges)
    # proxy 1: identical support (event identity / same snapshot)
    eq_edges = [(i, j) for i in range(n) for j in range(i + 1, n)
                if realizations[i].support == realizations[j].support]
    # proxy 2: overlapping support (instantaneous state overlap)
    ov_edges = [(i, j) for i in range(n) for j in range(i + 1, n)
                if realizations[i].support & realizations[j].support]
    # proxy 3: identical labelled pattern (state-type equality)
    by_type = defaultdict(list)
    for i, r in enumerate(realizations):
        by_type[r.type_key].append(i)
    type_part = sorted(tuple(sorted(g)) for g in by_type.values())

    tset = same_pair_set(threads)
    ovset = same_pair_set(components(n, ov_edges))
    typeset = same_pair_set(type_part)
    all_pairs = set(itertools.combinations(range(n), 2))

    out_deg = Counter(a for a, _ in edges)
    in_deg = Counter(b for _, b in edges)
    return {
        "n_realizations": n,
        "threads": [list(t) for t in threads],
        "thread_sizes": sorted((len(t) for t in threads), reverse=True),
        "support_identity_partition": [list(b) for b in components(n, eq_edges)],
        "overlap_partition": [list(b) for b in components(n, ov_edges)],
        "pattern_partition": [list(b) for b in type_part],
        "replacement_edges": [list(e) for e in edges],
        "out_degree": {str(i): out_deg[i] for i in range(n) if out_deg[i]},
        "in_degree": {str(i): in_deg[i] for i in range(n) if in_deg[i]},
        "out_degree_max": max(out_deg.values(), default=0),
        "in_degree_max": max(in_deg.values(), default=0),
        "functional_successor": all(v <= 1 for v in out_deg.values()),
        "injective_replacement": all(v <= 1 for v in in_deg.values()),
        "disagreements": {
            "same_thread_distinct_support": sum(
                1 for a, b in itertools.combinations(range(n), 2)
                if realizations[a].support != realizations[b].support
                and any(a in t and b in t for t in threads)),
            "same_thread_disjoint_interiors": sum(
                1 for a, b in itertools.combinations(range(n), 2)
                if not (realizations[a].interior & realizations[b].interior)
                and any(a in t and b in t for t in threads)),
            "same_thread_but_disjoint_support": len(tset - ovset),
            "overlap_but_different_thread": len(ovset - tset),
            "same_pattern_but_different_thread": len(typeset - tset),
            "same_thread_but_different_pattern": len(tset - typeset),
            "same_support_but_different_thread": len(same_pair_set(components(n, eq_edges)) - tset),
            "total_pairs": len(all_pairs),
        },
        "threads_equal_overlap_partition": threads == components(n, ov_edges),
        "threads_equal_pattern_partition": threads == type_part,
    }


def automorphisms(fabric: Fabric):
    events = fabric.events
    sig = {e: (fabric.labels[e], len(fabric.past({e})), len(fabric.future({e}))) for e in events}
    groups = defaultdict(list)
    for e in events:
        groups[sig[e]].append(e)
    ordered = [groups[k] for k in sorted(groups)]
    auts = []
    for choices in itertools.product(*[list(itertools.permutations(g)) for g in ordered]):
        p = {}
        for g, ch in zip(ordered, choices):
            for a, b in zip(g, ch):
                p[a] = b
        if all(((x, y) in fabric.le) == ((p[x], p[y]) in fabric.le) for x in events for y in events):
            auts.append(p)
    return auts


def automorphism_report(fabric, realizations, schema):
    auts = automorphisms(fabric)
    bpos = [i for i, role in enumerate(schema.events) if role in set(schema.boundary)]
    key_to_idx = {
        (r.support, tuple(r.mapping[p] for p in bpos)): i
        for i, r in enumerate(realizations)
    }
    parent = list(range(len(realizations)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for p in auts:
        for i, r in enumerate(realizations):
            img_support = frozenset(p[e] for e in r.support)
            img = (img_support, tuple(p[r.mapping[b]] for b in bpos))
            j = key_to_idx[img]
            ra, rb = find(i), find(j)
            if ra != rb:
                parent[rb] = ra
    groups = defaultdict(list)
    for i in range(len(realizations)):
        groups[find(i)].append(i)
    orbits = sorted(tuple(sorted(g)) for g in groups.values())
    return {
        "automorphism_group_order": len(auts),
        "automorphisms": [
            {e: p[e] for e in fabric.events} for p in auts
        ] if len(auts) <= 8 else None,
        "realization_orbits": [list(o) for o in orbits],
        "n_realization_orbits": len(orbits),
    }


# ---------------------------------------------------------------------------
# State-space repair injectivity / closure
# ---------------------------------------------------------------------------


def code_repair(S, masks):
    """Exact repair for a design set S under coordinate-deletion masks."""
    S = [tuple(s) for s in S]
    per_mask = {}
    for mask in masks:
        surv = tuple(i for i in range(len(S[0])) if i not in mask)
        records = defaultdict(list)
        for x in S:
            rec = tuple(x[i] for i in surv)
            records[rec].append(x)
        collisions = [
            {"record": list(rec), "states": [list(s) for s in xs]}
            for rec, xs in sorted(records.items()) if len(xs) > 1
        ]
        injective = not collisions
        decoder = {rec: list(xs[0]) for rec, xs in records.items()} if injective else None
        per_mask[",".join(map(str, mask))] = {
            "surviving_positions": list(surv),
            "n_records": len(records),
            "injective": injective,
            "collisions": collisions,
            "exact_decoder_size": len(decoder) if decoder is not None else None,
        }
    k_ok = None
    for k in range(len(S[0]) + 1):
        k_masks = [m for m in masks if len(m) == k]
        if k_masks and all(per_mask[",".join(map(str, m))]["injective"] for m in k_masks):
            k_ok = k
    return {
        "design_set": [list(s) for s in S],
        "per_mask": per_mask,
        "exact_repair_possible_all_masks": all(v["injective"] for v in per_mask.values()),
        "max_uniform_damage_size_exactly_repairable": k_ok,
        "functional_repair_possible": True,
        "note": "functional repair: a record-independent canonical decoder into S always exists; it need not preserve the microstate",
    }


def repair_closure_statespace(S, masks):
    """Iterated damage + repair closure.

    If every damage mask is exactly repairable (injective record map), the
    repair decoder returns the original state and the closure is all of S.
    Otherwise a canonical functional decoder (lexicographically first design
    state, ignoring the record) is used and the closure collapses to it.
    """
    S = [tuple(s) for s in S]
    exact = code_repair(S, masks)["exact_repair_possible_all_masks"]
    canonical = min(S)
    if exact:
        current = set(S)
        trace = [sorted([list(x) for x in current])]
        return {"canonical_target": None, "exact": True,
                "closure": sorted([list(x) for x in current]),
                "trace": trace, "collapsed_to_single_state": False}
    current = {canonical}
    trace = [[list(canonical)], [list(canonical)]]
    return {"canonical_target": list(canonical), "exact": False,
            "closure": sorted([list(x) for x in current]),
            "trace": trace, "collapsed_to_single_state": len(current) == 1}


def all_masks_of_size(n, ks):
    out = []
    for k in ks:
        for comb in itertools.combinations(range(n), k):
            out.append(frozenset(comb))
    return out


# ---------------------------------------------------------------------------
# Fabric-level damage and repair
# ---------------------------------------------------------------------------


def _damage_sets(interior_events, damage_mode):
    interior_events = sorted(interior_events)
    if damage_mode == "one_event":
        return [frozenset([e]) for e in interior_events]
    if damage_mode == "all_nonempty":
        return [frozenset(c) for k in range(1, len(interior_events) + 1)
                for c in itertools.combinations(interior_events, k)]
    raise ValueError(damage_mode)


def _repair_candidates(A, D, realizations, schema, fabric, mode="strict_interior"):
    """Repair candidates after damage D of realization A.

    mode="strict_interior": if any interior event of A survives (S_int != empty),
    candidate interior must lie in the causal future of S_int; otherwise the
    candidate support must lie in the causal future of the surviving boundary.
    mode="literal": candidate support in the causal future of all of S.
    In both cases damaged events are unavailable for reuse.
    """
    bpos = [i for i, r in enumerate(schema.events) if r in set(schema.boundary)]
    S = A.support - D
    if any(A.mapping[p] in D for p in bpos):
        return None, S  # boundary lost
    S_int = S - frozenset(A.mapping[p] for p in bpos)
    out = []
    for B in realizations:
        if any(A.mapping[p] != B.mapping[p] for p in bpos):
            continue
        if B.interior & S:
            continue
        if B.interior & D:
            continue
        if mode == "strict_interior" and S_int:
            if not B.interior <= fabric.future(S_int):
                continue
        else:
            if not B.support <= fabric.future(S):
                continue
        out.append(B)
    return out, S


def fabric_repair_analysis(fabric, schema, realizations, damage_mode="all_nonempty",
                           mode="strict_interior"):
    roles = schema.events
    bpos = [i for i, r in enumerate(roles) if r in set(schema.boundary)]
    per_realization = []
    record_to_originals = defaultdict(list)

    for ridx, A in enumerate(realizations):
        cases = []
        for D in _damage_sets(A.interior, damage_mode):
            S = A.support - D
            boundary_lost = any(A.mapping[p] in D for p in bpos)
            if boundary_lost:
                cases.append({
                    "damage": sorted(D), "boundary_lost": True,
                    "repair_candidates": [], "repair_candidate_count": 0,
                    "repair_possible": False,
                    "exact_labelled_restoration_exists": False,
                    "exact_candidate_count": 0,
                })
                continue
            record_set = fabric.past(S) | S
            record_key = canonical_labelled(fabric, record_set)
            record_to_originals[record_key].append(
                {"realization": ridx, "damage": sorted(D)})
            cands, _ = _repair_candidates(A, D, realizations, schema, fabric, mode)
            exact = [B for B in cands if B.type_key == A.type_key]
            cases.append({
                "damage": sorted(D),
                "boundary_lost": False,
                "record_size": len(record_set),
                "record_key": repr(record_key),
                "repair_candidates": [
                    {r: B.mapping[i] for i, r in enumerate(roles)} for B in cands
                ],
                "repair_candidate_count": len(cands),
                "repair_possible": len(cands) > 0,
                "exact_labelled_restoration_exists": len(exact) > 0,
                "exact_candidate_count": len(exact),
            })
        per_realization.append({
            "realization_index": ridx,
            "mapping": {r: A.mapping[i] for i, r in enumerate(roles)},
            "support": sorted(A.support),
            "interior": sorted(A.interior),
            "label_sequence": list(A.label_sequence),
            "cases": cases,
        })

    record_collisions = [
        {"record_key": rk, "occurrences": occ}
        for rk, occ in record_to_originals.items() if len(occ) > 1
    ]
    ambiguous_records = []
    for rk, occ in record_to_originals.items():
        types = sorted({repr(realizations[o["realization"]].type_key) for o in occ})
        if len(types) > 1:
            ambiguous_records.append({"record_key": rk, "origin_types": types,
                                      "occurrences": occ})
    return {
        "fabric": fabric.name,
        "schema": schema.name,
        "damage_mode": damage_mode,
        "repair_mode": mode,
        "per_realization": per_realization,
        "record_collisions": record_collisions,
        "ambiguous_records": ambiguous_records,
        "exact_repair_identifiable_all_states": len(record_collisions) == 0,
        "exact_type_repair_identifiable": len(ambiguous_records) == 0,
    }


def repair_reachability(fabric, schema, realizations, damage_mode="all_nonempty",
                        mode="strict_interior"):
    edges = []
    for i, A in enumerate(realizations):
        for D in _damage_sets(A.interior, damage_mode):
            bpos = [p for p, r in enumerate(schema.events) if r in set(schema.boundary)]
            if any(A.mapping[p] in D for p in bpos):
                continue
            cands, _ = _repair_candidates(A, D, realizations, schema, fabric, mode)
            for B in cands:
                j = realizations.index(B)
                if i != j:
                    edges.append((i, j))
    edges = sorted(set(edges))
    comps = components(len(realizations), edges)
    return {
        "damage_mode": damage_mode,
        "repair_mode": mode,
        "edges": [list(e) for e in edges],
        "components": [list(c) for c in comps],
    }


# ---------------------------------------------------------------------------
# Fabric and schema definitions
# ---------------------------------------------------------------------------


def build_fabrics():
    return {
        "relay_chain": Fabric(
            "relay_chain",
            ["e0", "e1", "e2", "e3", "e4", "e5"],
            [("e0", "e1"), ("e1", "e2"), ("e2", "e3"), ("e3", "e4"), ("e4", "e5")],
            {f"e{i}": f"L{i}" for i in range(6)},
        ),
        "fork_no_successor": Fabric(
            "fork_no_successor",
            ["a", "b", "c"],
            [("a", "b"), ("a", "c")],
            {"a": "X", "b": "Lb", "c": "Lc"},
        ),
        "branch_merge": Fabric(
            "branch_merge",
            ["a", "b", "c", "d", "e", "f"],
            [("a", "b"), ("a", "c"), ("b", "d"), ("c", "e"), ("d", "f"), ("e", "f")],
            {e: "X" for e in ["a", "b", "c", "d", "e", "f"]},
        ),
        "y_ambiguous": Fabric(
            "y_ambiguous",
            ["p", "q", "r"],
            [("p", "q"), ("p", "r")],
            {"p": "X", "q": "X", "r": "X"},
        ),
        "two_sources_one_sink": Fabric(
            "two_sources_one_sink",
            ["q", "r", "s"],
            [("q", "s"), ("r", "s")],
            {"q": "X", "r": "X", "s": "X"},
        ),
        "two_copies": Fabric(
            "two_copies",
            ["a", "b", "c", "d"],
            [("a", "b"), ("c", "d")],
            {"a": "X", "b": "X", "c": "X", "d": "X"},
        ),
        "terminal_chain": Fabric(
            "terminal_chain",
            ["a", "b"],
            [("a", "b")],
            {"a": "La", "b": "Lb"},
        ),
        "redundant_repair": Fabric(
            "redundant_repair",
            ["s", "a0", "b0", "a1", "b1", "a0p", "b0p", "a1p", "b1p"],
            [
                ("s", "a0"), ("s", "b0"), ("s", "a1"), ("s", "b1"),
                ("a0", "a0p"), ("a0", "b0p"), ("b0", "a0p"), ("b0", "b0p"),
                ("a1", "a1p"), ("a1", "b1p"), ("b1", "a1p"), ("b1", "b1p"),
            ],
            {
                "s": "S",
                "a0": "L0", "b0": "L0", "a0p": "L0", "b0p": "L0",
                "a1": "L1", "b1": "L1", "a1p": "L1", "b1p": "L1",
            },
        ),
    }


def build_schemas():
    point = Schema("point_free", ("x",), (), boundary=())
    chain2_free = Schema("chain2_free", ("s", "t"), (("s", "t"),), boundary=())
    chain2_rooted = Schema("chain2_rooted", ("s", "t"), (("s", "t"),), boundary=("s",))
    chain2_typed_01 = Schema("chain2_typed_L0_L1", ("s", "t"), (("s", "t"),),
                             boundary=("s",), typed_labels=(("s", "L0"), ("t", "L1")))
    chain3_rooted = Schema("chain3_rooted", ("s", "t", "u"),
                           (("s", "t"), ("t", "u")), boundary=("s",))
    v_rooted_same = Schema("V_rooted_same_label", ("s", "t", "u"),
                           (("s", "t"), ("s", "u")), boundary=("s",),
                           label_groups=(("t", "u"),), partial_labels=(("s", "S"),))
    return {
        "point_free": point,
        "chain2_free": chain2_free,
        "chain2_rooted": chain2_rooted,
        "chain2_typed_L0_L1": chain2_typed_01,
        "chain3_rooted": chain3_rooted,
        "V_rooted_same_label": v_rooted_same,
    }


# ---------------------------------------------------------------------------
# Main assembly
# ---------------------------------------------------------------------------


def main():
    fabrics = build_fabrics()
    schemas = build_schemas()
    results = {
        "experiment": "R4_repair_lineages",
        "wave": 3,
        "carrier": "finite complete labelled causal fabrics (posets); no slices or clocks used",
        "fabrics": {k: f.to_json() for k, f in fabrics.items()},
        "schemas": {k: s.to_json() for k, s in schemas.items()},
        "lineage_analyses": {},
        "alternative_decompositions": {},
        "automata": {},
        "state_space_repair": {},
        "fabric_repair": {},
        "repair_reachability": {},
    }

    # --- lineage/thread analyses on all fabrics with chain2_rooted ---
    lineage_specs = [
        ("relay_chain", "chain2_rooted"),
        ("fork_no_successor", "chain2_rooted"),
        ("fork_no_successor", "chain2_free"),
        ("branch_merge", "chain2_rooted"),
        ("two_copies", "chain2_rooted"),
        ("terminal_chain", "chain2_rooted"),
        ("y_ambiguous", "point_free"),
        ("two_sources_one_sink", "point_free"),
        ("two_copies", "point_free"),
        ("redundant_repair", "V_rooted_same_label"),
    ]
    for fname, sname in lineage_specs:
        fab = fabrics[fname]
        sch = schemas[sname]
        reals = enumerate_realizations(fab, sch)
        edges = replacement_edges(reals, sch, fab, mode="strict_interior")
        rep = partition_report(reals, sch, fab, edges)
        literal_rep = partition_report(
            reals, sch, fab, replacement_edges(reals, sch, fab, mode="literal"))
        aut = automorphism_report(fab, reals, sch)
        key = f"{fname}::{sname}"
        results["lineage_analyses"][key] = {
            "fabric": fname,
            "schema": sname,
            "realizations": [
                {
                    "index": i,
                    "mapping": {r: reals[i].mapping[j] for j, r in enumerate(sch.events)},
                    "support": sorted(reals[i].support),
                    "interior": sorted(reals[i].interior),
                    "labels": list(reals[i].label_sequence),
                    "type_key": repr(reals[i].type_key),
                }
                for i in range(len(reals))
            ],
            "replacement": rep,
            "replacement_literal": {
                "n_replacement_edges": len(literal_rep["replacement_edges"]),
                "n_threads": len(literal_rep["threads"]),
                "thread_sizes": literal_rep["thread_sizes"],
                "out_degree_max": literal_rep["out_degree_max"],
                "in_degree_max": literal_rep["in_degree_max"],
            },
            "automorphisms": aut,
        }

    # --- alternative decompositions of the same fabrics across schemas ---
    alt_specs = {
        "relay_chain": ["point_free", "chain2_free", "chain2_rooted",
                        "chain2_typed_L0_L1", "chain3_rooted"],
        "branch_merge": ["point_free", "chain2_free", "chain2_rooted", "chain3_rooted"],
        "two_copies": ["point_free", "chain2_free", "chain2_rooted"],
        "two_sources_one_sink": ["point_free", "chain2_free"],
    }
    for fname, snames in alt_specs.items():
        fab = fabrics[fname]
        rows = {}
        for sname in snames:
            sch = schemas[sname]
            reals = enumerate_realizations(fab, sch)
            edges = replacement_edges(reals, sch, fab, mode="strict_interior")
            rep = partition_report(reals, sch, fab, edges)
            literal_rep = partition_report(
                reals, sch, fab, replacement_edges(reals, sch, fab, mode="literal"))
            rows[sname] = {
                "n_realizations": rep["n_realizations"],
                "n_threads": len(rep["threads"]),
                "thread_sizes": rep["thread_sizes"],
                "threads": rep["threads"],
                "out_degree_max": rep["out_degree_max"],
                "in_degree_max": rep["in_degree_max"],
                "functional_successor": rep["functional_successor"],
                "injective_replacement": rep["injective_replacement"],
                "n_replacement_edges": len(rep["replacement_edges"]),
                "n_replacement_edges_literal_D4": len(literal_rep["replacement_edges"]),
                "n_threads_literal_D4": len(literal_rep["threads"]),
            }
        results["alternative_decompositions"][fname] = rows

    # --- exact state-space repair cases ---
    results["state_space_repair"] = {
        "t8_printed_witness_{00,11}_delete_bit0": code_repair(
            ["00", "11"], [frozenset([0])]),
        "t8_printed_witness_{01,10}_delete_bit0": code_repair(
            ["01", "10"], [frozenset([0])]),
        "corrected_erasure_{00,10}_delete_bit0": code_repair(
            ["00", "10"], [frozenset([0])]),
        "repetition_3_{000,111}": code_repair(
            ["000", "111"], all_masks_of_size(3, [0, 1, 2, 3])),
        "repetition_5_{00000,11111}": code_repair(
            ["00000", "11111"], all_masks_of_size(5, [0, 1, 2, 3, 4, 5])),
        "even_parity_3bit": code_repair(
            ["000", "011", "101", "110"], all_masks_of_size(3, [0, 1, 2])),
    }
    results["state_space_repair"]["closure_erasure_corrected"] = repair_closure_statespace(
        ["00", "10"], [frozenset([0])])
    results["state_space_repair"]["closure_repetition_3"] = repair_closure_statespace(
        ["000", "111"], all_masks_of_size(3, [0, 1, 2]))

    # explicit erratum check of T8 Prop 3.3 witness text
    results["state_space_repair"]["t8_witness_audit"] = {
        "claimed": "valid states {00,11} (or {01,10}), delete first bit -> both records ?0",
        "computed": {
            "00_delete_bit0_record": "0",
            "11_delete_bit0_record": "1",
            "01_delete_bit0_record": "1",
            "10_delete_bit0_record": "0",
        },
        "verdict": "the printed witness does not collapse under single-bit deletion; corrected witness is {00,10} (or {01,11})",
    }

    # --- fabric-level repair: relay chain, redundant repair, fork, terminal ---
    specs = [
        ("relay_chain", "chain2_rooted", "all_nonempty"),
        ("fork_no_successor", "chain2_rooted", "all_nonempty"),
        ("terminal_chain", "chain2_rooted", "all_nonempty"),
        ("redundant_repair", "V_rooted_same_label", "one_event"),
        ("redundant_repair", "V_rooted_same_label", "all_nonempty"),
    ]
    for fname, sname, dmode in specs:
        fab = fabrics[fname]
        sch = schemas[sname]
        reals = enumerate_realizations(fab, sch)
        key = f"{fname}::{sname}::{dmode}"
        results["fabric_repair"][key] = fabric_repair_analysis(
            fab, sch, reals, dmode, mode="strict_interior")
        results["repair_reachability"][key] = {
            "source_analysis": key,
            "reachability": repair_reachability(
                fab, sch, reals, dmode, mode="strict_interior"),
            "threads": [list(t) for t in components(
                len(reals), replacement_edges(reals, sch, fab, mode="strict_interior"))],
            "reachability_literal_D4": repair_reachability(
                fab, sch, reals, dmode, mode="literal")["components"],
        }

    # summary table of key exact facts
    def get_lineage(k):
        return results["lineage_analyses"][k]["replacement"]

    summary = {}
    lr = get_lineage("relay_chain::chain2_rooted")
    summary["relay_chain"] = {
        "n_realizations": lr["n_realizations"],
        "n_threads": len(lr["threads"]),
        "thread_sizes": lr["thread_sizes"],
        "same_thread_distinct_support_pairs": lr["disagreements"]["same_thread_distinct_support"],
        "same_thread_disjoint_interior_pairs": lr["disagreements"]["same_thread_disjoint_interiors"],
        "same_thread_but_disjoint_support_pairs": lr["disagreements"]["same_thread_but_disjoint_support"],
        "threads_equal_overlap_partition": lr["threads_equal_overlap_partition"],
    }
    bm = get_lineage("branch_merge::chain2_rooted")
    summary["branch_merge"] = {
        "n_realizations": bm["n_realizations"],
        "n_threads": len(bm["threads"]),
        "thread_sizes": bm["thread_sizes"],
        "out_degree_max": bm["out_degree_max"],
        "in_degree_max": bm["in_degree_max"],
        "functional_successor": bm["functional_successor"],
        "injective_replacement": bm["injective_replacement"],
    }
    fn = get_lineage("fork_no_successor::chain2_free")
    summary["fork_no_successor"] = {
        "n_realizations": fn["n_realizations"],
        "n_threads": len(fn["threads"]),
        "overlap_but_different_thread_pairs": fn["disagreements"]["overlap_but_different_thread"],
        "same_thread_but_disjoint_support_pairs": fn["disagreements"]["same_thread_but_disjoint_support"],
    }
    y = get_lineage("y_ambiguous::point_free")
    summary["y_ambiguous"] = {
        "n_realizations": y["n_realizations"],
        "out_degree_max": y["out_degree_max"],
        "autom_group_order": results["lineage_analyses"]["y_ambiguous::point_free"]["automorphisms"]["automorphism_group_order"],
        "orbit_sizes": [len(o) for o in results["lineage_analyses"]["y_ambiguous::point_free"]["automorphisms"]["realization_orbits"]],
    }
    ts = get_lineage("two_sources_one_sink::point_free")
    summary["two_sources_one_sink"] = {
        "n_realizations": ts["n_realizations"],
        "n_threads": len(ts["threads"]),
        "threads": ts["threads"],
        "in_degree_max": ts["in_degree_max"],
        "injective_replacement": ts["injective_replacement"],
        "out_degree_max": ts["out_degree_max"],
    }
    tc = get_lineage("two_copies::chain2_rooted")
    summary["two_copies"] = {
        "n_realizations": tc["n_realizations"],
        "n_threads": len(tc["threads"]),
        "same_pattern_but_different_thread_pairs": tc["disagreements"]["same_pattern_but_different_thread"],
        "autom_group_order": results["lineage_analyses"]["two_copies::chain2_rooted"]["automorphisms"]["automorphism_group_order"],
        "orbits": results["lineage_analyses"]["two_copies::chain2_rooted"]["automorphisms"]["realization_orbits"],
    }
    rr = get_lineage("redundant_repair::V_rooted_same_label")
    summary["redundant_repair"] = {
        "n_realizations": rr["n_realizations"],
        "n_threads": len(rr["threads"]),
        "threads": rr["threads"],
        "replacement_edges": rr["replacement_edges"],
    }
    summary["repair_identifiability"] = {
        k: {
            "record_collisions": len(v["record_collisions"]),
            "ambiguous_records_across_types": len(v["ambiguous_records"]),
            "exact_type_repair_identifiable": v["exact_type_repair_identifiable"],
            "repair_possible_cases": sum(
                1 for r in v["per_realization"] for c in r["cases"] if c.get("repair_possible")),
            "exact_labelled_restoration_cases": sum(
                1 for r in v["per_realization"] for c in r["cases"]
                if c.get("exact_labelled_restoration_exists")),
            "total_cases": sum(len(r["cases"]) for r in v["per_realization"]),
        }
        for k, v in results["fabric_repair"].items()
    }
    summary["repair_reachability_vs_threads"] = {
        k: {
            "n_reach_components": len(v["reachability"]["components"]),
            "n_threads": len(v["threads"]),
            "equal": sorted(tuple(c) for c in v["reachability"]["components"])
                     == sorted(tuple(t) for t in v["threads"]),
            "reach_components": v["reachability"]["components"],
            "threads": v["threads"],
        }
        for k, v in results["repair_reachability"].items()
    }
    results["summary"] = summary

    RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    return results


if __name__ == "__main__":
    main()
