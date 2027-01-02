#!/usr/bin/env python3
"""R6 -- Repair closure and generativity: exact separation, record bound,
boundary correction and schema/interface dependence.

Wave 4, Computation as Spacetime laboratory.  Pure standard library; running
this file regenerates ``results.json`` next to it.

Carrier: finite complete labelled causal fabrics (finite labelled posets).
No global time, foliation, coordinates, metric or update schedule is used.
A schema realization is an induced labelled order embedding.  Replacement is
T8 D4 in two declared variants: ``literal`` (conditions (i)-(iii)) and
``strict_interior`` (also B.interior <= future(A.interior)), correcting the
common-lower-bound collapse documented in Wave 3 R4.  A progressive chain is a
replacement path of pairwise distinct realization types; ``generative_step``
means at least one such step and ``CG2`` means a path of at least two steps.

Repair closure has two distinct meanings and both are computed:
  * existential: every damage case admits some future realization of the same
    exact labelled type (a repair construction may use more than the surviving
    record);
  * record-deterministic: the surviving record (labelled causal past of the
    surviving support) determines the restored exact type; this requires the
    record map to be injective across distinct types (T8 Prop. 3.3; T1 Thm 4).

Exact components:
  A. exhaustive enumeration of *all* posets on at most 4 events up to
     isomorphism, in three label regimes (uniform, binary, distinct labels),
     classifying (repair closure, generativity) in all quadrants;
  B. exhaustive record-bound audit: all state sets on N=2,3,4 bits under all
     single-coordinate deletions, confirming max |S| = 2^(N-1) and hence
     n <= 2^r - 1 for r=N-1 surviving record bits, with tight parity witnesses;
     plus the fixed-damage record-channel audit and the failure at 2^r+1
     stages;
  C. common-lower-bound witness correction: 3-leaf fork where literal T8 D4
     invents a 2-step progressive chain through the shared boundary while the
     strict_interior correction leaves none; plus the corrected T8 printed
     erasure witness {00,10};
  D. schema/interface dependence: the same 7-event layered-copies fabric under
     six schemas differing in boundary, interface roles and typing;
  E. named controls (static redundant design, fragile chain, unique pair,
     antichain) separating all four quadrants and vacuity.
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


class Poset:
    """Finite labelled poset; relations are given as covers or strict pairs."""

    def __init__(self, name, events, relations, labels):
        self.name = name
        self.events = tuple(events)
        assert set(labels) == set(self.events)
        self.labels = dict(labels)
        reach = {e: {e} for e in self.events}
        for a, b in relations:
            assert a in reach and b in reach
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
        # antisymmetry check for named fabrics
        for x in self.events:
            for y in self.events:
                if x != y and x in reach[y] and y in reach[x]:
                    raise ValueError(f"{name}: cycle involving {x},{y}")
        self.reach = reach
        self.le = frozenset((x, y) for x in self.events for y in reach[x])

    def lt(self, x, y):
        return x != y and (x, y) in self.le

    def future(self, subset):
        return frozenset(y for y in self.events
                         if any((x, y) in self.le for x in subset))

    def past(self, subset):
        return frozenset(y for y in self.events
                         if any((y, x) in self.le for x in subset))

    def strict_pairs(self):
        return sorted((x, y) for x, y in self.le if x != y)

    def to_json(self):
        return {
            "name": self.name,
            "events": list(self.events),
            "labels": {e: self.labels[e] for e in self.events},
            "strict_pairs": [list(p) for p in self.strict_pairs()],
        }


@dataclass(frozen=True)
class Schema:
    name: str
    events: tuple
    covers: tuple
    boundary: tuple = ()
    typed_labels: tuple = ()
    label_groups: tuple = ()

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


@dataclass(frozen=True)
class Realization:
    mapping: tuple          # ordered by schema.events
    support: frozenset
    interior: frozenset
    label_sequence: tuple
    type_key: tuple


def canonical_labelled(fabric, subset, marked=frozenset()):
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


def enumerate_realizations(fabric, schema):
    roles = schema.events
    sle = schema.le
    boundary = set(schema.boundary)
    typed = dict(schema.typed_labels)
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
        for group in schema.label_groups:
            if len({fabric.labels[m[a]] for a in group}) > 1:
                ok = False
                break
        if not ok:
            continue
        mapping = tuple(m[r] for r in roles)
        support = frozenset(mapping)
        bnd_im = frozenset(m[b] for b in boundary)
        dedup_key = (support, tuple(m[b] for b in schema.boundary))
        if dedup_key in seen:
            continue
        seen.add(dedup_key)
        interior = support - bnd_im
        out.append((Realization(mapping, support, interior,
                                tuple(fabric.labels[e] for e in mapping), None),
                    bnd_im))
    out.sort(key=lambda pair: pair[0].mapping)
    typed_out = []
    for r, bnd_im in out:
        tk = canonical_labelled(fabric, r.support, bnd_im)
        typed_out.append(Realization(r.mapping, r.support, r.interior,
                                     r.label_sequence, tk))
    return typed_out


# ---------------------------------------------------------------------------
# Replacement, progressive chains, repair
# ---------------------------------------------------------------------------


def replacement_edges(realizations, schema, fabric, mode="strict_interior"):
    roles = schema.events
    bpos = [i for i, r in enumerate(roles) if r in set(schema.boundary)]
    edges = []
    for i, A in enumerate(realizations):
        for j, B in enumerate(realizations):
            if i == j:
                continue
            if any(A.mapping[p] != B.mapping[p] for p in bpos):
                continue
            if A.interior & B.interior:
                continue
            if not B.support <= fabric.future(A.support):
                continue
            if mode == "strict_interior" and A.interior:
                if not B.interior <= fabric.future(A.interior):
                    continue
            edges.append((i, j))
    return edges


def max_progressive_chain_edges(realizations, edges):
    """Maximum number of replacement steps with pairwise distinct types."""
    adj = defaultdict(list)
    for i, j in edges:
        if realizations[i].type_key != realizations[j].type_key:
            adj[i].append(j)
    best = 0

    def dfs(u, seen_types, depth):
        nonlocal best
        if depth > best:
            best = depth
        for v in adj[u]:
            t = realizations[v].type_key
            if t not in seen_types:
                seen_types.add(t)
                dfs(v, seen_types, depth + 1)
                seen_types.remove(t)

    for i, r in enumerate(realizations):
        dfs(i, {r.type_key}, 0)
    return best


def _damage_sets(interior, damage_mode):
    interior = sorted(interior)
    if damage_mode == "one_event":
        return [frozenset([e]) for e in interior]
    if damage_mode == "all_nonempty":
        return [frozenset(c) for k in range(1, len(interior) + 1)
                for c in itertools.combinations(interior, k)]
    raise ValueError(damage_mode)


def _repair_candidates(A, D, realizations, schema, fabric, mode="strict_interior"):
    bpos = [i for i, r in enumerate(schema.events) if r in set(schema.boundary)]
    bnd_im = frozenset(A.mapping[p] for p in bpos)
    if any(A.mapping[p] in D for p in bpos):
        return None, A.support - D
    S = A.support - D
    S_int = S - bnd_im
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


def analyze_repair(fabric, schema, realizations, damage_mode="one_event",
                   mode="strict_interior"):
    roles = schema.events
    bpos = [i for i, r in enumerate(roles) if r in set(schema.boundary)]
    cases = []
    record_occurrences = defaultdict(list)
    for ridx, A in enumerate(realizations):
        for D in _damage_sets(A.interior, damage_mode):
            boundary_lost = any(A.mapping[p] in D for p in bpos)
            if boundary_lost:
                cases.append({
                    "realization": ridx,
                    "damage": sorted(D),
                    "boundary_lost": True,
                    "record_key": None,
                    "candidate_types": [],
                    "exact_restoration_exists": False,
                    "functional_repair_exists": False,
                })
                continue
            cands, S = _repair_candidates(A, D, realizations, schema, fabric, mode)
            record_set = fabric.past(S) | S
            record_key = canonical_labelled(fabric, record_set)
            exact = [B for B in cands if B.type_key == A.type_key]
            record_occurrences[record_key].append((ridx, A.type_key, sorted(D)))
            cases.append({
                "realization": ridx,
                "damage": sorted(D),
                "boundary_lost": False,
                "surviving_support": sorted(S),
                "record_size": len(record_set),
                "record_key": repr(record_key),
                "candidate_types": [repr(B.type_key) for B in cands],
                "exact_restoration_exists": len(exact) > 0,
                "functional_repair_exists": len(cands) > 0,
            })

    ambiguous_records = [
        {"record_key": repr(rk),
         "occurrences": [{"realization": ridx, "damage": D,
                          "type_key": repr(tk)} for ridx, tk, D in occ],
         "distinct_types": len({tk for _, tk, _ in occ})}
        for rk, occ in record_occurrences.items()
        if len({tk for _, tk, _ in occ}) > 1
    ]
    total = len(cases)
    exact_count = sum(1 for c in cases if c["exact_restoration_exists"])
    functional_count = sum(1 for c in cases if c["functional_repair_exists"])
    boundary_lost = sum(1 for c in cases if c["boundary_lost"])
    exact_closed = total > 0 and exact_count == total
    functional_closed = total > 0 and functional_count == total
    record_det_closed = exact_closed and len(ambiguous_records) == 0
    return {
        "damage_mode": damage_mode,
        "repair_mode": mode,
        "n_realizations": len(realizations),
        "total_cases": total,
        "boundary_lost_cases": boundary_lost,
        "exact_restoration_cases": exact_count,
        "functional_repair_cases": functional_count,
        "exact_repair_closed_existential": exact_closed,
        "functional_repair_closed_existential": functional_closed,
        "record_deterministic_exact_repair_closed": record_det_closed,
        "n_ambiguous_records": len(ambiguous_records),
        "ambiguous_records": ambiguous_records,
        "cases": cases,
    }


def evaluate_fabric(fabric, schema, damage_mode="one_event",
                    mode="strict_interior"):
    reals = enumerate_realizations(fabric, schema)
    edges_strict = replacement_edges(reals, schema, fabric, "strict_interior")
    edges_literal = replacement_edges(reals, schema, fabric, "literal")
    max_strict = max_progressive_chain_edges(reals, edges_strict)
    max_literal = max_progressive_chain_edges(reals, edges_literal)
    repair = analyze_repair(fabric, schema, reals, damage_mode, mode)
    return {
        "fabric": fabric.name,
        "schema": schema.name,
        "n_realizations": len(reals),
        "realizations": [
            {
                "mapping": {role: r.mapping[i] for i, role in enumerate(schema.events)},
                "support": sorted(r.support),
                "interior": sorted(r.interior),
                "labels": list(r.label_sequence),
                "type_key": repr(r.type_key),
            }
            for r in reals
        ],
        "n_replacement_edges_strict": len(edges_strict),
        "n_replacement_edges_literal": len(edges_literal),
        "replacement_edges_strict": [list(e) for e in edges_strict],
        "replacement_edges_literal": [list(e) for e in edges_literal],
        "max_progressive_chain_edges_strict": max_strict,
        "max_progressive_chain_edges_literal": max_literal,
        "generative_step_strict": max_strict >= 1,
        "generative_step_literal": max_literal >= 1,
        "CG2_strict": max_strict >= 2,
        "CG2_literal": max_literal >= 2,
        "repair": repair,
    }


# ---------------------------------------------------------------------------
# Exhaustive small fabrics (<= 4 events, up to isomorphism, three label regimes)
# ---------------------------------------------------------------------------


def canonical_poset_key(n, rel, labels):
    """Canonical key of a labelled poset over indices 0..n-1."""
    best = None
    for perm in itertools.permutations(range(n)):
        new_labels = tuple(labels[perm[i]] for i in range(n))
        bits = 0
        for i in range(n):
            for j in range(n):
                if i != j and (perm[i], perm[j]) in rel:
                    bits |= 1 << (i * n + j)
        key = (new_labels, bits)
        if best is None or key < best:
            best = key
    return best


def is_transitive(n, rel):
    for i in range(n):
        for j in range(n):
            if (i, j) in rel:
                for k in range(n):
                    if (j, k) in rel and (i, k) not in rel:
                        return False
    return True


def enumerate_unlabeled_posets(n):
    pairs = [(i, j) for i in range(n) for j in range(n) if i != j]
    keys = {}
    for mask in range(1 << len(pairs)):
        rel = {pairs[k] for k in range(len(pairs)) if (mask >> k) & 1}
        if not is_transitive(n, rel):
            continue
        key = canonical_poset_key(n, rel, tuple(["X"] * n))
        if key not in keys:
            keys[key] = rel
    return [(key, keys[key]) for key in sorted(keys)]


def poset_from_key(name, key):
    labels, bits = key
    n = len(labels)
    events = [f"e{i}" for i in range(n)]
    rel = set()
    for i in range(n):
        for j in range(n):
            if i != j and ((bits >> (i * n + j)) & 1):
                rel.add((events[i], events[j]))
    return Poset(name, events, sorted(rel), {events[i]: labels[i] for i in range(n)})


def key_to_compact(key):
    labels, bits = key
    n = len(labels)
    edges = [[i, j] for i in range(n) for j in range(n)
             if i != j and ((bits >> (i * n + j)) & 1)]
    return {"n": n, "labels": list(labels), "strict_edges": edges}


def exhaustive_small_fabrics():
    unlabeled = {n: enumerate_unlabeled_posets(n) for n in (1, 2, 3, 4)}
    counts = {str(n): len(unlabeled[n]) for n in (1, 2, 3, 4)}

    # Build the three label-regime class lists.
    regimes = {}
    uniform = {}
    binary = {}
    distinct = {}
    for n in (1, 2, 3, 4):
        for _, rel in unlabeled[n]:
            ukey = canonical_poset_key(n, rel, tuple(["X"] * n))
            uniform[ukey] = True
            # distinct labels L0..L{n-1}: each distinct-label assignment is
            # its own isomorphism class (n!/|Aut| per underlying poset), so
            # enumerate all n! label permutations of the representative.
            for perm in itertools.permutations(range(n)):
                dkey = canonical_poset_key(
                    n, rel, tuple(f"L{perm[i]}" for i in range(n)))
                distinct[dkey] = True
            for lab in itertools.product(("X", "Y"), repeat=n):
                bkey = canonical_poset_key(n, rel, lab)
                binary[bkey] = True
    regimes["uniform"] = sorted(uniform)
    regimes["binary"] = sorted(binary)
    regimes["distinct"] = sorted(distinct)

    schema = Schema("chain2_rooted_source", ("s", "t"), (("s", "t"),),
                    boundary=("s",))
    out = {
        "unlabeled_poset_counts_n1_to_n4": counts,
        "classes_by_regime": {k: len(v) for k, v in regimes.items()},
        "schema": schema.name,
        "damage_mode": "one_event",
        "repair_mode": "strict_interior",
        "regimes": {},
    }
    for regime, keys in regimes.items():
        records = []
        quad_exact = Counter()
        quad_functional = Counter()
        witnesses = {}
        for idx, key in enumerate(keys):
            fabric = poset_from_key(f"{regime}_{idx}", key)
            ev = evaluate_fabric(fabric, schema)
            rep = ev["repair"]
            g = ev["generative_step_strict"]
            ex = rep["exact_repair_closed_existential"]
            fn = rep["functional_repair_closed_existential"]
            rd = rep["record_deterministic_exact_repair_closed"]
            quad_exact[(ex, g)] += 1
            quad_functional[(fn, g)] += 1
            rec = {
                "id": f"{regime}_{idx}",
                "poset": key_to_compact(key),
                "n_realizations": ev["n_realizations"],
                "max_strict_chain_edges": ev["max_progressive_chain_edges_strict"],
                "max_literal_chain_edges": ev["max_progressive_chain_edges_literal"],
                "generative_step_strict": g,
                "CG2_strict": ev["CG2_strict"],
                "generative_step_literal": ev["generative_step_literal"],
                "exact_repair_closed_existential": ex,
                "functional_repair_closed_existential": fn,
                "record_deterministic_exact_repair_closed": rd,
                "n_cases": rep["total_cases"],
                "n_ambiguous_records": rep["n_ambiguous_records"],
            }
            records.append(rec)
            tag = (ex, g)
            if tag not in witnesses:
                witnesses[f"exact={'T' if ex else 'F'}_generative={'T' if g else 'F'}"] = rec
        out["regimes"][regime] = {
            "n_fabrics": len(keys),
            "quadrants_exact_x_generative": {
                f"exact={k[0]},generative={k[1]}": v
                for k, v in sorted(quad_exact.items())
            },
            "quadrants_functional_x_generative": {
                f"functional={k[0]},generative={k[1]}": v
                for k, v in sorted(quad_functional.items())
            },
            "record_deterministic_closed_and_generative": sum(
                1 for r in records
                if r["record_deterministic_exact_repair_closed"]
                and r["generative_step_strict"]),
            "first_witnesses": witnesses,
            "records": records,
        }
    return out


# ---------------------------------------------------------------------------
# Exact restoration record bound audit
# ---------------------------------------------------------------------------


def design_exact_under_masks(states, masks):
    """Exact restoration iff every coordinate-deletion record map is injective."""
    if not states:
        return True
    for mask in masks:
        surv = [i for i in range(len(states[0])) if i not in mask]
        records = [tuple(s[i] for i in surv) for s in states]
        if len(set(records)) != len(records):
            return False
    return True


def record_bound_audit():
    out = {}
    # 1. Exhaustive all design sets on N=2,3,4 bits under every single-coordinate deletion.
    adv = {}
    for N in (2, 3, 4):
        all_states = list(itertools.product("01", repeat=N))
        masks = [frozenset([i]) for i in range(N)]
        max_size = 0
        max_witness = None
        n_sets = 0
        for bits in range(1 << len(all_states)):
            S = [all_states[k] for k in range(len(all_states)) if (bits >> k) & 1]
            n_sets += 1
            if len(S) <= max_size:
                continue
            if design_exact_under_masks(S, masks):
                max_size = len(S)
                max_witness = S
        r = N - 1
        adv[str(N)] = {
            "total_design_sets_exhaustively_checked": n_sets,
            "n_bits_code": N,
            "surviving_record_bits_r": r,
            "max_exactly_repairable_design_set_size": max_size,
            "max_chain_stages": max_size,
            "max_chain_index_n": max_size - 1,
            "bound_2^r_minus_1": (1 << r) - 1,
            "tight": max_size - 1 == (1 << r) - 1,
            "witness_states": ["".join(s) for s in max_witness],
            "witness_parities": sorted({sum(int(c) for c in s) % 2
                                        for s in max_witness}),
            "witness_is_even_parity": all(sum(int(c) for c in s) % 2 == 0
                                          for s in max_witness),
        }
    out["adversarial_all_single_bit_deletions"] = adv

    # 2. Fixed damage channel: state = r record bits + one sacrificial bit.
    fixed = {}
    for r in (1, 2, 3):
        records = list(itertools.product("01", repeat=r))
        states = [rec + ("0",) for rec in records]
        max_size = 0
        for bits in range(1 << len(states)):
            S = [states[k] for k in range(len(states)) if (bits >> k) & 1]
            if design_exact_under_masks(S, [frozenset([r])]):
                max_size = max(max_size, len(S))
        fixed[str(r)] = {
            "record_capacity_bits": r,
            "n_possible_records": 1 << r,
            "max_design_set_size_exhaustive": max_size,
            "max_chain_stages": max_size,
            "max_chain_index_n": max_size - 1,
            "bound_2^r_minus_1": (1 << r) - 1,
            "tight": max_size - 1 == (1 << r) - 1,
            "stage_table": [
                {"record": "".join(rec), "state": "".join(s)} for rec, s in zip(records, states)
            ],
            "decoder": "delete sacrificial bit; output (record, 0)",
        }
    out["fixed_damage_channel"] = fixed

    # 3. Failure at 2^r + 1 stages: enumerate all maps from 3 stages to r=1 record.
    maps = list(itertools.product(range(2), repeat=3))
    injective_maps = [m for m in maps if len(set(m)) == 3]
    out["failure_beyond_bound"] = {
        "r": 1,
        "n_possible_records": 2,
        "stages": 3,
        "maps_enumerated": len(maps),
        "injective_maps": len(injective_maps),
        "deterministic_exact_restoration_possible": len(injective_maps) > 0,
        "why": "3 distinct stage types cannot be separated by 2 records; one record is shared by two distinct types",
    }
    return out


# ---------------------------------------------------------------------------
# State-space witness correction (T8 printed erratum)
# ---------------------------------------------------------------------------


def code_repair(S, mask):
    S = [tuple(s) for s in S]
    surv = [i for i in range(len(S[0])) if i not in mask]
    records = defaultdict(list)
    for x in S:
        records[tuple(x[i] for i in surv)].append(x)
    collisions = [
        {"record": list(rec), "states": [list(s) for s in xs]}
        for rec, xs in sorted(records.items()) if len(xs) > 1
    ]
    injective = len(collisions) == 0
    canonical = min(S)
    closure = sorted([list(x) for x in S]) if injective else [list(canonical)]
    return {
        "design_set": [list(s) for s in S],
        "deleted_positions": sorted(mask),
        "records": {str(list(rec)): [list(x) for x in xs]
                    for rec, xs in sorted(records.items())},
        "injective": injective,
        "exact_restoration_possible": injective,
        "collisions": collisions,
        "functional_repair_closure": closure,
    }


def t8_witness_correction():
    return {
        "printed_witness_00_11": code_repair(["00", "11"], frozenset([0])),
        "printed_witness_01_10": code_repair(["01", "10"], frozenset([0])),
        "corrected_witness_00_10": code_repair(["00", "10"], frozenset([0])),
        "corrected_witness_01_11": code_repair(["01", "11"], frozenset([0])),
        "verdict": (
            "The printed T8 Prop. 3.3 witness {00,11} (or {01,10}) leaves records "
            "0 and 1 under first-bit deletion and is injective, so exact repair "
            "succeeds. Corrected two-state erasure witness: {00,10} (or {01,11}); "
            "bit-0 deletion collapses both states to record 0, exact restoration "
            "is impossible, and the canonical functional closure collapses to {00}."
        ),
    }


# ---------------------------------------------------------------------------
# Named fabrics and schemas
# ---------------------------------------------------------------------------


def build_named_fabrics():
    return {
        "chain3_distinct": Poset(
            "chain3_distinct", ["a", "b", "c"],
            [("a", "b"), ("b", "c")], {"a": "A", "b": "B", "c": "C"}),
        "single_pair": Poset(
            "single_pair", ["a", "b"], [("a", "b")], {"a": "A", "b": "B"}),
        "antichain3": Poset(
            "antichain3", ["a", "b", "c"], [], {"a": "X", "b": "X", "c": "X"}),
        "V_uniform": Poset(
            "V_uniform", ["s", "v0", "v1"], [("s", "v0"), ("s", "v1")],
            {"s": "X", "v0": "X", "v1": "X"}),
        "fork3_distinct": Poset(
            "fork3_distinct", ["s", "p", "q", "r"],
            [("s", "p"), ("s", "q"), ("s", "r")],
            {"s": "S", "p": "P", "q": "Q", "r": "R"}),
        "layered_copies": Poset(
            "layered_copies",
            ["s", "x1", "x2", "y1", "y2", "z1", "z2"],
            [("s", "x1"), ("s", "x2"), ("s", "y1"), ("s", "y2"),
             ("s", "z1"), ("s", "z2"),
             ("x1", "y1"), ("x1", "y2"), ("x1", "z1"), ("x1", "z2"),
             ("x2", "y1"), ("x2", "y2"), ("x2", "z1"), ("x2", "z2"),
             ("y1", "z1"), ("y1", "z2"), ("y2", "z1"), ("y2", "z2")],
            {"s": "S", "x1": "X", "x2": "X", "y1": "Y", "y2": "Y",
             "z1": "Z", "z2": "Z"}),
    }


def build_named_schemas():
    return {
        "point_free": Schema("point_free", ("x",), (), boundary=()),
        "chain2_free": Schema("chain2_free", ("s", "t"), (("s", "t"),),
                              boundary=()),
        "chain2_rooted_source": Schema("chain2_rooted_source", ("s", "t"),
                                       (("s", "t"),), boundary=("s",)),
        "chain2_rooted_target": Schema("chain2_rooted_target", ("s", "t"),
                                       (("s", "t"),), boundary=("t",)),
        "chain2_rooted_typed_SX": Schema(
            "chain2_rooted_typed_SX", ("s", "t"), (("s", "t"),),
            boundary=("s",), typed_labels=(("s", "S"), ("t", "X"))),
        "chain3_rooted_source": Schema(
            "chain3_rooted_source", ("s", "t", "u"),
            (("s", "t"), ("t", "u")), boundary=("s",)),
    }


def named_controls():
    fabrics = build_named_fabrics()
    schemas = build_named_schemas()
    out = {}

    def pair(fname, sname, damage_mode="one_event"):
        return evaluate_fabric(fabrics[fname], schemas[sname], damage_mode)

    # controls for the four quadrants and vacuity
    out["V_uniform::chain2_rooted_source"] = pair(
        "V_uniform", "chain2_rooted_source")
    out["chain3_distinct::chain2_rooted_source"] = pair(
        "chain3_distinct", "chain2_rooted_source")
    out["single_pair::chain2_rooted_source"] = pair(
        "single_pair", "chain2_rooted_source")
    out["antichain3::chain2_rooted_source"] = pair(
        "antichain3", "chain2_rooted_source")
    out["layered_copies::chain2_rooted_source"] = pair(
        "layered_copies", "chain2_rooted_source")
    out["layered_copies::chain2_rooted_source::all_nonempty"] = pair(
        "layered_copies", "chain2_rooted_source", "all_nonempty")
    out["fork3_distinct::chain2_rooted_source"] = pair(
        "fork3_distinct", "chain2_rooted_source")

    summary = {
        k: {
            "n_realizations": v["n_realizations"],
            "max_chain_strict": v["max_progressive_chain_edges_strict"],
            "generative_step_strict": v["generative_step_strict"],
            "CG2_strict": v["CG2_strict"],
            "exact_closed": v["repair"]["exact_repair_closed_existential"],
            "functional_closed": v["repair"]["functional_repair_closed_existential"],
            "record_deterministic_closed": v["repair"]["record_deterministic_exact_repair_closed"],
            "n_cases": v["repair"]["total_cases"],
            "n_ambiguous_records": v["repair"]["n_ambiguous_records"],
        }
        for k, v in out.items()
    }
    return out, summary


# ---------------------------------------------------------------------------
# Boundary / common-lower-bound witness correction
# ---------------------------------------------------------------------------


def boundary_witness_analysis():
    fabrics = build_named_fabrics()
    schemas = build_named_schemas()
    fabric = fabrics["fork3_distinct"]
    schema = schemas["chain2_rooted_source"]
    ev = evaluate_fabric(fabric, schema)
    reals = enumerate_realizations(fabric, schema)
    # direct condition checks on ordered pairs
    strict_cond = []
    literal_pairs = []
    for i, A in enumerate(reals):
        for j, B in enumerate(reals):
            if i == j:
                continue
            boundary_same = (A.mapping[0] == B.mapping[0])
            interiors_disjoint = not (A.interior & B.interior)
            condition_iii_support = B.support <= fabric.future(A.support)
            condition_iii_interior = (B.interior <= fabric.future(A.interior)
                                      if A.interior else True)
            literal_pairs.append({
                "A": list(A.mapping), "B": list(B.mapping),
                "boundary_same": boundary_same,
                "interiors_disjoint": interiors_disjoint,
                "B_support_in_future_A_support": condition_iii_support,
                "B_interior_in_future_A_interior": condition_iii_interior,
            })
    return {
        "fabric": fabric.to_json(),
        "schema": schema.name,
        "boundary_is_common_lower_bound": all(
            fabric.lt(r.mapping[0], e) for r in reals for e in r.interior),
        "evaluation": ev,
        "pair_condition_table": literal_pairs,
        "verdict": (
            "On the 3-leaf fork the shared boundary s is a common lower bound: "
            "condition (iii) B.support <= future(A.support) holds for every pair "
            "through s, so literal T8 D4 gives all 6 directed replacement edges "
            "and a spurious 2-step progressive chain among three distinct types. "
            "The strict_interior correction requires B.interior <= future(A.interior); "
            "the leaves are pairwise incomparable, so every edge disappears."
        ),
    }


# ---------------------------------------------------------------------------
# Schema / interface dependence
# ---------------------------------------------------------------------------


def schema_dependence_analysis():
    fabrics = build_named_fabrics()
    schemas = build_named_schemas()
    fabric = fabrics["layered_copies"]
    rows = {}
    for sname in ("point_free", "chain2_free", "chain2_rooted_source",
                  "chain2_rooted_target", "chain2_rooted_typed_SX",
                  "chain3_rooted_source"):
        ev = evaluate_fabric(fabric, schemas[sname])
        rows[sname] = {
            "n_realizations": ev["n_realizations"],
            "realizations": ev["realizations"],
            "n_replacement_edges_strict": ev["n_replacement_edges_strict"],
            "n_replacement_edges_literal": ev["n_replacement_edges_literal"],
            "max_chain_strict": ev["max_progressive_chain_edges_strict"],
            "max_chain_literal": ev["max_progressive_chain_edges_literal"],
            "generative_step_strict": ev["generative_step_strict"],
            "CG2_strict": ev["CG2_strict"],
            "generative_step_literal": ev["generative_step_literal"],
            "CG2_literal": ev["CG2_literal"],
            "exact_closed": ev["repair"]["exact_repair_closed_existential"],
            "functional_closed": ev["repair"]["functional_repair_closed_existential"],
            "record_deterministic_closed": ev["repair"]["record_deterministic_exact_repair_closed"],
            "n_cases": ev["repair"]["total_cases"],
            "n_ambiguous_records": ev["repair"]["n_ambiguous_records"],
        }
    # also boundary position dependence on fork3
    fork = fabrics["fork3_distinct"]
    fork_rows = {}
    for sname in ("point_free", "chain2_free", "chain2_rooted_source",
                  "chain2_rooted_target"):
        ev = evaluate_fabric(fork, schemas[sname])
        fork_rows[sname] = {
            "n_realizations": ev["n_realizations"],
            "max_chain_strict": ev["max_progressive_chain_edges_strict"],
            "max_chain_literal": ev["max_progressive_chain_edges_literal"],
            "generative_step_strict": ev["generative_step_strict"],
            "generative_step_literal": ev["generative_step_literal"],
            "exact_closed": ev["repair"]["exact_repair_closed_existential"],
            "functional_closed": ev["repair"]["functional_repair_closed_existential"],
        }
    return {"fabric": fabric.to_json(), "schemas": rows,
            "fork3_boundary_variants": fork_rows}


# ---------------------------------------------------------------------------
# Main assembly
# ---------------------------------------------------------------------------


def main():
    results = {
        "experiment": "R6_repair_generativity",
        "wave": 4,
        "carrier": "finite complete labelled causal fabrics (posets); no slices or clocks used",
        "definitions": {
            "generative_step": "exists replacement A=>B (strict_interior unless named literal) with distinct realization types",
            "CG2": "exists a strict replacement path of >=2 steps with pairwise distinct realization types",
            "exact_repair_closed_existential": (
                "nonempty damage class; every damage case has some future realization "
                "of the same exact labelled type disjoint from surviving and damaged events"),
            "functional_repair_closed_existential": (
                "nonempty damage class; every damage case has some future realization "
                "sharing the surviving boundary/record with interior disjoint from surviving and damaged events"),
            "record_deterministic_exact_repair_closed": (
                "exact existential closure holds AND the surviving-record map has no "
                "collision between distinct realization types (so the record determines the exact type)"),
        },
        "record_bound_audit": record_bound_audit(),
        "t8_witness_correction": t8_witness_correction(),
        "boundary_common_lower_bound_witness": boundary_witness_analysis(),
        "schema_interface_dependence": schema_dependence_analysis(),
        "exhaustive_small_fabrics": exhaustive_small_fabrics(),
    }
    controls_full, controls_summary = named_controls()
    results["named_controls"] = controls_summary
    results["named_controls_full"] = controls_full
    RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    return results


if __name__ == "__main__":
    main()
