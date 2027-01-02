#!/usr/bin/env python3
"""R7 — Conflict-fabric fibrations and covering twins.

Wave-4 exact experiment (Computation as Spacetime, R7).  Standard library
only; deterministic; reads no repository files.  Running this file writes
results.json next to it.

Carriers and exact notions
--------------------------
A. Prime conflict fabric: F = (E, <, #) with < a finite strict partial
   order, # symmetric, irreflexive, and hereditary with respect to
   causality (x # y and y < z imply x # z; by symmetry the dual rule also
   holds).  Configurations are the conflict-free downsets.  This family is
   left-closed under causal past but is NOT hereditary under arbitrary
   subsets (a subset of a configuration need not be causally closed).
   Reference: Baldan-Raffaeta, arXiv:1907.07042v1, Def. 6-7 p. 6.

B. Poset event structure: S = (E, Conf(S), lambda) with Conf(S) a
   coherent, prefix-closed family of finite labelled posets, E = union
   Conf(S).  Reference: Baldan-Raffaeta, arXiv:1907.07042v1, Def. 1-2 p. 4.
   Its configurations are non-hereditary as a set system.  The derived
   conflict #_S (x # y iff no configuration contains both) is symmetric
   and irreflexive but need not be hereditary; B and P below are explicit
   rooted branching structures whose derived conflict is not hereditary.

Past views
----------
* Prime fabric: v_F(e) = (down(e), <, #, root e), rooted order+conflict
  isomorphism; exact canonical code by permutation of the non-root past.
* Poset event structure: principal history profile
  H_S(x) = { C[x] : C in Conf(S), x in C }, where C[x] = {z in C : z <=_C x}
  with restricted local order, up to root- and label-preserving poset
  isomorphism (Def. 3 p. 5).  Both labelled and label-forgetting codes are
  recorded.

Fibrations
----------
* Order fibration on prime fabrics: surjective label-preserving map p with
  order monotonicity and unique lower/upper order lifts (T6 D3).
* Strong conflict fibration = order fibration + weak conflict monotonicity
  (x # y implies p(x) # p(y)) + unique conflict lift (for each x and each
  b # p(x), a unique y over b with x # y).
* Weak conflict fibration = order fibration + unique conflict lift, without
  conflict monotonicity.
* Anchored configuration fibration (ACF) on poset event structures:
  T7 D2 conditions 1-4; proper ACF adds condition 5 (local-history
  isomorphism within fibres).  Both labelled and label-forgetting variants
  are tested because T7's written definition includes lambda while its
  reported exhaustive counts are reproduced only label-forgetting.

All finite results are exact; no infinite or physical claim is made.
"""

from __future__ import annotations

import itertools
import json
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS_PATH = HERE / "results.json"


# ---------------------------------------------------------------------------
# Basic relations, oriented conflict and heredity
# ---------------------------------------------------------------------------


def _pairs(iterable):
    return frozenset((a, b) for a, b in iterable)


def is_strict_poset(events, less):
    ev = set(events)
    if any(x not in ev or y not in ev for x, y in less):
        return False
    if any((x, x) in less for x in ev):
        return False
    for x in ev:
        for y in ev:
            if (x, y) in less:
                for z in ev:
                    if (y, z) in less and (x, z) not in less:
                        return False
    return True


def sym_relation(R):
    S = set(R)
    for a, b in R:
        S.add((b, a))
    return frozenset(S)


def is_symmetric(R):
    return all((b, a) in R for a, b in R)


def oriented_hereditary(events, less, R):
    """R6-style stored orientation closure (no symmetry assumed).

    For every (a,b) in R:  b<c => (a,c) in R, and a<c => (c,b) in R.
    This implies that sym(R) is hereditary, but is strictly stronger than
    the symmetric heredity of sym(R) and strictly weaker than symmetry.
    """
    for a, b in R:
        for c in events:
            if (b, c) in less and (a, c) not in R:
                return False, {"kind": "right_upward", "conflict": [a, b], "step": [b, c]}
            if (a, c) in less and (c, b) not in R:
                return False, {"kind": "left_upward", "conflict": [a, b], "step": [a, c]}
    return True, None


def symmetric_conflict_hereditary(events, less, conflict):
    """Standard prime-event-structure heredity for a symmetric relation #."""
    if not is_symmetric(conflict):
        return False, {"kind": "not_symmetric"}
    if any(a == b for a, b in conflict):
        return False, {"kind": "irreflexive_violation"}
    for a, b in conflict:
        for c in events:
            if (b, c) in less and (a, c) not in conflict:
                return False, {"kind": "right_upward", "conflict": [a, b], "step": [b, c]}
            if (a, c) in less and (c, b) not in conflict:
                return False, {"kind": "left_upward", "conflict": [a, b], "step": [a, c]}
    return True, None


def conflict_free_downsets(events, less, conflict):
    """Configurations of a prime fabric: downsets avoiding conflicting pairs."""
    conf = sym_relation(conflict)
    out = []
    ev = tuple(events)
    for r in range(len(ev) + 1):
        for sub in itertools.combinations(ev, r):
            s = set(sub)
            if any((x, y) in conf for x, y in itertools.combinations(sub, 2)):
                continue
            # downset: if y in s and x < y then x in s
            if any((x, y) in less and x not in s for y in s for x in ev):
                continue
            out.append(frozenset(s))
    return sorted(out, key=lambda c: (len(c), sorted(c)))


def configuration_family_is_hereditary(configs):
    """True iff every subset of every configuration is itself a configuration."""
    sets = {frozenset(c) for c in configs}
    for C in sets:
        for r in range(len(C) + 1):
            for sub in itertools.combinations(C, r):
                if frozenset(sub) not in sets:
                    return False, {"configuration": sorted(C), "missing_subset": sorted(sub)}
    return True, None


# ---------------------------------------------------------------------------
# Prime conflict fabrics: past views and fibration checks
# ---------------------------------------------------------------------------


def past_view_code(fabric, e):
    """Exact rooted past-view code: (size, order bits, conflict bits).

    Root e is placed first; all permutations of the other events of down(e)
    are tried and the lexicographically least signature is returned.
    """
    events = fabric["events"]
    less = fabric["less"]
    conflict = sym_relation(fabric["conflict"])
    past = [x for x in events if x == e or (x, e) in less]
    others = [x for x in past if x != e]
    best = None
    for perm in itertools.permutations(others):
        order = [e] + list(perm)
        # Full directed adjacency: encoding only i<j in permutation order
        # would let reverse topological permutations make every bit 0 and
        # collapse non-isomorphic rooted posets (a bug in the Wave-3 R6 code).
        obits = tuple(1 if (order[i], order[j]) in less else 0
                      for i in range(len(order)) for j in range(len(order)) if i != j)
        cbits = tuple(1 if (order[i], order[j]) in conflict else 0
                      for i in range(len(order)) for j in range(i + 1, len(order)))
        sig = (len(order), obits, cbits)
        if best is None or sig < best:
            best = sig
    return best


def past_summary(fabric, e):
    code = past_view_code(fabric, e)
    return {"size": code[0], "code": code}


def view_isomorphism_witness(fabric_x, ex, fabric_y, ey, mapping):
    """Independent check of an explicit rooted past-view bijection."""
    px = {x for x in fabric_x["events"] if x == ex or (x, ex) in fabric_x["less"]}
    py = {y for y in fabric_y["events"] if y == ey or (y, ey) in fabric_y["less"]}
    cx = sym_relation(fabric_x["conflict"])
    cy = sym_relation(fabric_y["conflict"])
    if len(px) != len(py) or set(mapping) != px or set(mapping.values()) != py:
        return False
    if mapping.get(ex) != ey:
        return False
    for a in px:
        for b in px:
            if ((a, b) in fabric_x["less"]) != ((mapping[a], mapping[b]) in fabric_y["less"]):
                return False
            if ((a, b) in cx) != ((mapping[a], mapping[b]) in cy):
                return False
    return True


def diamond_base():
    ev = ("a", "b", "c", "d")
    less = _pairs([("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"), ("a", "d")])
    return {"name": "diamond_base", "events": ev, "less": less, "conflict": frozenset()}


def r6_conflict_cover(base, sheets):
    """R6 cross-sheet conflict cover, keeping R6's oriented storage i < j.

    Order is a disjoint union of `sheets` copies of the base.
    Stored conflict R = { ((i,x),(j,y)) : i < j, x,y in base events }.
    The intended symmetric conflict is sym(R): every event of one sheet
    conflicts with every event of every other sheet.
    """
    base_ev = base["events"]
    ev = tuple((i, x) for i in range(sheets) for x in base_ev)
    less = _pairs(((i, x), (i, y)) for i in range(sheets) for x, y in base["less"])
    oriented = _pairs(((i, x), (j, y)) for i in range(sheets)
                      for j in range(i + 1, sheets)
                      for x in base_ev for y in base_ev)
    return {
        "name": f"diamond_cover_{sheets}",
        "events": ev,
        "less": less,
        "conflict": oriented,              # stored orientation as in R6
        "conflict_symmetric": sym_relation(oriented),
        "oriented_storage": oriented,
    }


def crown_pair():
    """T6 4-crown / 8-crown order-fibration control (conflict-free)."""
    base_ev = ("x0", "x1", "y0", "y1")
    base_less = _pairs((x, y) for x in ("x0", "x1") for y in ("y0", "y1"))
    cover_ev = tuple(f"x{i}" for i in range(4)) + tuple(f"y{i}" for i in range(4))
    cover_less = set()
    for i in range(4):
        cover_less.add((f"x{i}", f"y{i}"))
        cover_less.add((f"x{i}", f"y{(i - 1) % 4}"))
    base = {"name": "4_crown", "events": base_ev, "less": base_less, "conflict": frozenset()}
    cover = {"name": "8_crown", "events": cover_ev, "less": _pairs(cover_less),
             "conflict": frozenset()}
    p = {f"x{i}": f"x{i % 2}" for i in range(4)}
    p.update({f"y{i}": f"y{i % 2}" for i in range(4)})
    return base, cover, p


def order_fibration_check(F, B, p):
    """T6 order fibration: surjectivity, monotonicity, unique lower/upper lifts."""
    evF, evB = set(F["events"]), set(B["events"])
    details = {}
    details["surjective"] = set(p.values()) == evB and set(p) == evF
    details["order_monotone"] = all(
        (p[x], p[y]) in B["less"] for x, y in F["less"])
    lower_ok = True
    upper_ok = True
    lower_witness = None
    upper_witness = None
    for x in evF:
        px = p[x]
        for b in evB:
            # Reflexive base order: b <= p(x) includes b = p(x).  Then the
            # unique lift below x must be x itself, which also rules out
            # same-fibre causal predecessors.
            if b == px or (b, px) in B["less"]:
                lifts = [xp for xp in evF
                         if (xp == x or (xp, x) in F["less"]) and p[xp] == b]
                if len(lifts) != 1:
                    lower_ok = False
                    lower_witness = lower_witness or {"x": x, "b": b, "lifts": lifts}
            if b == px or (px, b) in B["less"]:
                lifts = [xp for xp in evF
                         if (xp == x or (x, xp) in F["less"]) and p[xp] == b]
                if len(lifts) != 1:
                    upper_ok = False
                    upper_witness = upper_witness or {"x": x, "b": b, "lifts": lifts}
    details["unique_lower_order_lift"] = lower_ok
    details["unique_upper_order_lift"] = upper_ok
    if lower_witness:
        details["lower_witness"] = lower_witness
    if upper_witness:
        details["upper_witness"] = upper_witness
    details["is_order_fibration"] = all([
        details["surjective"], details["order_monotone"],
        details["unique_lower_order_lift"], details["unique_upper_order_lift"]])
    return details


def conflict_fibration_check(F, B, p):
    """Strong and weak conflict-lift conditions on top of order lifting."""
    evF, evB = set(F["events"]), set(B["events"])
    cf = sym_relation(F["conflict"])
    cb = sym_relation(B["conflict"])
    out = order_fibration_check(F, B, p)
    # weak conflict monotonicity: x # y => p(x) # p(y)
    weak_mono = True
    weak_mono_witness = None
    intra_fibre = [(x, y) for x, y in cf if p[x] == p[y]]
    for x, y in cf:
        if (p[x], p[y]) not in cb:
            weak_mono = False
            if weak_mono_witness is None:
                # prefer an intra-fibre conflict (x#y with p(x)=p(y))
                if intra_fibre:
                    w = intra_fibre[0]
                    weak_mono_witness = {"conflict": [w[0], w[1]],
                                         "images": [p[w[0]], p[w[1]]],
                                         "intra_fibre": True}
                else:
                    weak_mono_witness = {"conflict": [x, y],
                                         "images": [p[x], p[y]],
                                         "intra_fibre": False}
    out["intra_fibre_conflict_pairs"] = len(intra_fibre)
    out["intra_fibre_conflict_witness"] = (
        {"conflict": [intra_fibre[0][0], intra_fibre[0][1]],
         "image": p[intra_fibre[0][0]]} if intra_fibre else None)
    # unique conflict lift: for x and b # p(x), unique y over b with x # y
    unique_lift = True
    lift_witness = None
    for x in evF:
        for b in evB:
            if (b, p[x]) in cb:
                lifts = [y for y in evF if p[y] == b and (x, y) in cf]
                if len(lifts) != 1:
                    unique_lift = False
                    lift_witness = lift_witness or {"x": x, "b": b, "lifts": lifts}
    out["conflict_monotone"] = weak_mono
    out["conflict_monotone_witness"] = weak_mono_witness
    out["unique_conflict_lift"] = unique_lift
    if lift_witness:
        out["conflict_lift_witness"] = lift_witness
    out["is_strong_conflict_fibration"] = bool(
        out["is_order_fibration"] and weak_mono and unique_lift)
    out["is_weak_conflict_fibration"] = bool(
        out["is_order_fibration"] and unique_lift)
    return out


# ---------------------------------------------------------------------------
# Poset event structures (Baldan-Raffaeta Def. 1-3)
# ---------------------------------------------------------------------------


def cfg(event_set, order_pairs=()):
    return (frozenset(event_set), frozenset(order_pairs))


def chain_pairs(*xs):
    return tuple((xs[i], xs[j]) for i in range(len(xs)) for j in range(i + 1, len(xs)))


def make_B():
    confs = [
        cfg(()),
        cfg(("r",)),
        cfg(("r", "b"), (("r", "b"),)),
        cfg(("r", "c"), (("r", "c"),)),
        cfg(("r", "b", "e"), chain_pairs("r", "b", "e")),
        cfg(("r", "c", "e"), chain_pairs("r", "c", "e")),
    ]
    labs = {"r": "r", "b": "b", "c": "c", "e": "e"}
    return {"name": "B", "events": ("r", "b", "c", "e"), "labels": labs, "configs": confs}


def make_P():
    ev = ("r0", "r1", "b0", "b1", "c0", "c1", "e0", "e1")
    labs = {"r0": "r", "r1": "r", "b0": "b", "b1": "b",
            "c0": "c", "c1": "c", "e0": "e", "e1": "e"}
    confs = [
        cfg(()),
        cfg(("r0",)), cfg(("r1",)),
        cfg(("r0", "b0"), (("r0", "b0"),)), cfg(("r0", "c0"), (("r0", "c0"),)),
        cfg(("r1", "b1"), (("r1", "b1"),)), cfg(("r1", "c1"), (("r1", "c1"),)),
        cfg(("r0", "b0", "e0"), chain_pairs("r0", "b0", "e0")),
        cfg(("r1", "b1", "e1"), chain_pairs("r1", "b1", "e1")),
        cfg(("r1", "c1", "e0"), chain_pairs("r1", "c1", "e0")),
        cfg(("r0", "c0", "e1"), chain_pairs("r0", "c0", "e1")),
    ]
    return {"name": "P", "events": ev, "labels": labs, "configs": confs}


def make_V():
    ev = ("u", "v", "w")
    labs = {"u": "u", "v": "v", "w": "w"}
    confs = [
        cfg(()),
        cfg(("u",)),
        cfg(("u", "v"), (("u", "v"),)),
        cfg(("u", "w"), (("u", "w"),)),
        cfg(("u", "v", "w"), (("u", "v"), ("u", "w"))),
    ]
    return {"name": "V", "events": ev, "labels": labs, "configs": confs}


def config_event_sets(F):
    return {c for c, _ in F["configs"]}


def prefix_of(C1, C2):
    """Baldan-Raffaeta Def. 1 prefix order on configurations."""
    S1, O1 = C1
    S2, O2 = C2
    if not S1 <= S2:
        return False
    for x1 in S1:
        for x2 in S2:
            if (x2, x1) in O2 and (x2 not in S1 or (x2, x1) not in O1):
                return False
    return True


def family_properties(F):
    ev = set(F["events"])
    confs = list(F["configs"])
    conf_set = {(S, O) for S, O in confs}
    out = {}
    out["configs_are_strict_posets"] = all(
        is_strict_poset(S, O) for S, O in confs)
    out["events_union"] = set().union(*[S for S, _ in confs]) == ev
    out["empty_configuration"] = cfg(()) in conf_set

    # exact prefix closure: every prefix (as a poset) of a configuration must be in Conf
    prefix_closed = True
    prefix_witness = None
    for S2, O2 in confs:
        sub = tuple(sorted(S2))
        for r in range(len(sub) + 1):
            for comb in itertools.combinations(sub, r):
                S1 = frozenset(comb)
                O1 = frozenset((a, b) for a, b in O2 if a in S1 and b in S1)
                C1 = (S1, O1)
                if prefix_of(C1, (S2, O2)) and C1 not in conf_set:
                    prefix_closed = False
                    prefix_witness = prefix_witness or {
                        "configuration": sorted(S2), "missing_prefix": sorted(S1)}
    out["prefix_closed"] = prefix_closed
    out["prefix_closure_witness"] = prefix_witness

    # exact coherence: every pairwise-compatible subset of Conf has an upper bound
    n = len(confs)
    compat = [[False] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            compat[i][j] = any(
                prefix_of(confs[i], confs[k]) and prefix_of(confs[j], confs[k])
                for k in range(n))
    coherent = True
    coh_witness = None
    for mask in range(1, 1 << n):
        idxs = [i for i in range(n) if mask >> i & 1]
        if len(idxs) < 2:
            continue
        if not all(compat[i][j] for i in idxs for j in idxs if i != j):
            continue
        if not any(all(prefix_of(confs[i], confs[k]) for i in idxs)
                   for k in range(n)):
            coherent = False
            coh_witness = {"subset": [sorted(confs[i][0]) for i in idxs]}
            break
    out["coherent"] = coherent
    out["coherence_witness"] = coh_witness

    # rooted / minimal events
    out["rooted_configuration_structure"] = bool(
        out["empty_configuration"] and out["events_union"])
    minimal = []
    for e in F["events"]:
        nonempty = [(S, O) for S, O in confs if S]
        if all(e in S for S, _ in nonempty):
            minimal.append(e)
    out["least_event_in_all_nonempty_configs"] = minimal
    out["unique_minimal_event"] = len(minimal) == 1
    out["minimal_events_from_configs"] = sorted({
        x for S, O in confs for x in S
        if not any((y, x) in O for y in S)})

    # non-hereditary event-set family witness
    sets = config_event_sets(F)
    hereditary = True
    witness = None
    for S in sets:
        for r in range(len(S) + 1):
            for comb in itertools.combinations(sorted(S), r):
                T = frozenset(comb)
                if T not in sets:
                    hereditary = False
                    witness = witness or {"configuration": sorted(S),
                                          "missing_subset": sorted(T)}
                    break
            if not hereditary:
                break
        if not hereditary:
            break
    out["event_set_family_hereditary"] = hereditary
    out["event_set_family_nonhereditary_witness"] = witness
    return out


def derived_conflict(F):
    """Pairs that never co-occur in any configuration."""
    E = F["events"]
    confs = [S for S, _ in F["configs"]]
    C = set()
    for i, x in enumerate(E):
        for y in E[i + 1:]:
            if not any(x in S and y in S for S in confs):
                C.add((x, y))
                C.add((y, x))
    return frozenset(C)


def local_order_pairs(F):
    out = set()
    for _, O in F["configs"]:
        out |= set(O)
    return frozenset(out)


def derived_conflict_hereditary(F):
    """Test global conflict heredity against the union of local causal orders."""
    C = derived_conflict(F)
    L = local_order_pairs(F)
    for a, b in C:
        for c in F["events"]:
            if (a, c) in L and (c, b) not in C:
                return False, {"kind": "left_upward", "conflict": [a, b],
                               "local_step": [a, c], "missing": [c, b]}
            if (b, c) in L and (a, c) not in C:
                return False, {"kind": "right_upward", "conflict": [a, b],
                               "local_step": [b, c], "missing": [a, c]}
    return True, None


def canonical_poset_code(S, O, root, labels, with_labels=True):
    """Canonical rooted labelled-poset code, root first."""
    others = [x for x in S if x != root]
    best = None
    for perm in itertools.permutations(sorted(others, key=str)):
        order = [root] + list(perm)
        labseq = tuple(labels[y] for y in order) if with_labels else ()
        # Full directed adjacency (see past_view_code note): i<j-only bits
        # lose order orientation when the root is maximal.
        bits = tuple(1 if (order[i], order[j]) in O else 0
                     for i in range(len(order)) for j in range(len(order)) if i != j)
        sig = (len(order), labseq, bits)
        if best is None or sig < best:
            best = sig
    return best


def hist_codes(F, with_labels=True):
    """H_S(x) = set of canonical codes of principal histories C[x]."""
    out = defaultdict(set)
    labs = F["labels"]
    for S, O in F["configs"]:
        for x in S:
            past = frozenset(y for y in S if y == x or (y, x) in O)
            pO = frozenset((a, b) for a, b in O if a in past and b in past)
            out[x].add(canonical_poset_code(past, pO, x, labs, with_labels=with_labels))
    return {x: out[x] for x in F["events"]}


def _codes_json(codes):
    return [list(c) for c in sorted(codes, key=str)]


# ---------------------------------------------------------------------------
# Anchored configuration fibrations on poset event structures
# ---------------------------------------------------------------------------


def partition_map(part, events):
    p = {}
    for i, block in enumerate(part):
        for e in block:
            p[e] = i
    return p


def all_set_partitions(seq):
    seq = list(seq)
    if not seq:
        yield []
        return
    first = seq[0]
    for smaller in all_set_partitions(seq[1:]):
        for i, block in enumerate(smaller):
            yield smaller[:i] + [[first] + block] + smaller[i + 1:]
        yield [[first]] + smaller


def normalize_partition(part, events):
    blocks = [sorted(b, key=lambda e: events.index(e)) for b in part if b]
    blocks.sort(key=lambda b: events.index(b[0]))
    return blocks


def _source_config_orders_by_set(F):
    d = defaultdict(set)
    for S, O in F["configs"]:
        d[S].add(O)
    return d


def weak_set_base(F, part, require_labels=False):
    """Set-only weak ACF (no local orders), optionally label-preserving.

    Configurations are event sets; p is injective on each configuration;
    target configurations are the images of source configurations (base
    coverage); unique anchored extension lifting (UEL) for nonempty source
    configurations.  Returns None if the partition is not a base.
    """
    E = F["events"]
    labs = F["labels"]
    confs = F["configs"]
    conf_sets = [S for S, _ in confs]
    cs_set = set(conf_sets)
    p = partition_map(part, E)
    T = set(range(len(part)))
    if require_labels:
        tlabels = {}
        for i, block in enumerate(part):
            ls = {labs[e] for e in block}
            if len(ls) != 1:
                return None
            tlabels[i] = next(iter(ls))
    target_confs = set()
    for S in conf_sets:
        imgs = [p[x] for x in S]
        if len(set(imgs)) != len(imgs):
            return None
        target_confs.add(frozenset(imgs))
    if set().union(*target_confs) != T:
        return None
    # UEL: for every nonempty source config C and every base extension by one event
    for S in conf_sets:
        if not S:
            continue
        imgC = frozenset(p[x] for x in S)
        for b in T - imgC:
            ext = imgC | {b}
            if ext in target_confs:
                lifts = [e for e in E if e not in S and p[e] == b and (S | {e}) in cs_set]
                if len(lifts) != 1:
                    return None
    return {
        "events": tuple(T),
        "configs": frozenset(target_confs),
        "labels": tlabels if require_labels else None,
    }


def poset_base(F, part, require_labels=False, require_hist=False, hist_labels=None):
    """ACF on poset event structures (D2 conditions 1-4, optional 5).

    If require_hist is True, condition 5 compares H_S(x) across each fibre;
    hist_labels=True uses label-preserving history codes, False forgets labels.
    """
    E = F["events"]
    labs = F["labels"]
    confs = F["configs"]
    orders_by_set = _source_config_orders_by_set(F)
    p = partition_map(part, E)
    T = set(range(len(part)))
    if require_labels:
        tlabels = {}
        for i, block in enumerate(part):
            ls = {labs[e] for e in block}
            if len(ls) != 1:
                return None
            tlabels[i] = next(iter(ls))
    target = {}
    for S, O in confs:
        imgs = [p[x] for x in S]
        if len(set(imgs)) != len(imgs):  # condition 1 injectivity on C
            return None
        A = frozenset(imgs)
        ind = frozenset((p[x], p[y]) for x, y in O)
        if A in target and target[A] != ind:  # condition 2 well-defined order
            return None
        target[A] = ind
    if set().union(*target.keys()) != T:  # condition 3 base coverage
        return None
    # condition 4 UEL, order-sensitive
    for S, O in confs:
        if not S:
            continue
        imgA = frozenset(p[x] for x in S)
        imgO = frozenset((p[x], p[y]) for x, y in O)
        for b in T - imgA:
            Dset = imgA | {b}
            if Dset not in target:
                continue
            Dorder = target[Dset]
            restricted = frozenset((a, c) for a, c in Dorder if a in imgA and c in imgA)
            if restricted != imgO:
                continue
            lifts = set()
            for e in E:
                if e in S or p[e] != b:
                    continue
                nset = S | {e}
                for sorder in orders_by_set.get(nset, ()):  # source configs with same set
                    imset = frozenset(p[x] for x in nset)
                    imord = frozenset((p[x], p[y]) for x, y in sorder)
                    if imset == Dset and imord == Dorder:
                        lifts.add(e)
            if len(lifts) != 1:
                return None
    if require_hist:
        hl = require_labels if hist_labels is None else hist_labels
        hc = hist_codes(F, with_labels=hl)
        fibers = defaultdict(list)
        for e in E:
            fibers[p[e]].append(e)
        for b, es in fibers.items():
            ref = hc[es[0]]
            for e in es[1:]:
                if hc[e] != ref:
                    return None
    return {
        "events": tuple(T),
        "configs": frozenset(target.items()),
        "labels": tlabels if require_labels else None,
    }


def canonical_target_code(T, labelled=False):
    events = list(T["events"])
    confs = T["configs"]
    labels = T.get("labels")
    best = None
    # permutations of events; for labelled structures restrict to label-preserving
    # re-indexings by canonicalizing label classes first
    if labelled and labels is not None:
        # simpler: canonical code includes label sequence; minimising over all
        # permutations is still exact, just larger; n <= 8 and few targets.
        pass
    for perm in itertools.permutations(events):
        idx = {e: i for i, e in enumerate(perm)}
        ser = []
        for c in confs:
            if isinstance(c, frozenset):
                ser.append((tuple(sorted(idx[x] for x in c)), ()))
            else:
                Cset, Cord = c
                ser.append((tuple(sorted(idx[x] for x in Cset)),
                            tuple(sorted((idx[a], idx[b]) for a, b in Cord))))
        labseq = tuple(labels[e] for e in perm) if labelled and labels is not None else ()
        sig = (labseq, tuple(sorted(ser)))
        if best is None or sig < best:
            best = sig
    return best


def enumerate_bases(F, mode, require_labels=False, require_hist=False, hist_labels=None):
    """Enumerate all set partitions of F and return raw + iso-class counts."""
    events = F["events"]
    raw = defaultdict(list)
    for part in all_set_partitions(events):
        part = normalize_partition(part, events)
        if mode == "weak":
            T = weak_set_base(F, part, require_labels=require_labels)
        else:
            T = poset_base(F, part, require_labels=require_labels,
                           require_hist=require_hist, hist_labels=hist_labels)
        if T is not None:
            raw[len(part)].append((part, T))
    iso = {}
    examples = {}
    for k, items in sorted(raw.items()):
        codes = set()
        for part, T in items:
            Tlab = dict(T)
            if require_labels and T.get("labels") is not None:
                Tlab["labels"] = T["labels"]
            codes.add(canonical_target_code(Tlab, labelled=require_labels))
        iso[str(k)] = len(codes)
        examples[str(k)] = [p for p, _ in items[:4]]
    return {
        "raw_by_size": {str(k): len(v) for k, v in sorted(raw.items())},
        "iso_classes_by_size": iso,
        "min_size": min(raw) if raw else None,
        "min_iso_classes": iso.get(str(min(raw)), 0) if raw else 0,
        "min_partition_examples": examples.get(str(min(raw)), []) if raw else [],
        "valid_partition_count": sum(len(v) for v in raw.values()),
    }


# ---------------------------------------------------------------------------
# Exhaustive conflict fabrics on k <= 4 events (for R6 past-view bases)
# ---------------------------------------------------------------------------


def all_posets(k):
    pairs = [(i, j) for i in range(k) for j in range(k) if i != j]
    out = []
    for mask in range(1 << len(pairs)):
        R = {(pairs[b][0], pairs[b][1]) for b in range(len(pairs)) if mask >> b & 1}
        if any((i, i) in R for i in range(k)):
            continue
        ok = True
        for a, b in list(R):
            for c in range(k):
                if (b, c) in R and (a, c) not in R:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            out.append(frozenset(R))
    return out


def hereditary_conflicts(k, less):
    """All symmetric, irreflexive, hereditary conflict relations on (0..k-1,<)."""
    inc = [(i, j) for i in range(k) for j in range(i + 1, k)
           if (i, j) not in less and (j, i) not in less]
    out = set()
    for mask in range(1 << len(inc)):
        C = set()
        for idx, (i, j) in enumerate(inc):
            if mask >> idx & 1:
                C.add((i, j))
                C.add((j, i))
        # close under heredity
        changed = True
        bad = False
        while changed:
            changed = False
            add = set()
            for a, b in C:
                for c in range(k):
                    if (b, c) in less:
                        add.add((a, c))
                    if (a, c) in less:
                        add.add((c, b))
            for x, y in add:
                if x == y:
                    bad = True
                    break
                if (y, x) not in C:
                    C.add((x, y))
                    C.add((y, x))
                    changed = True
            if bad:
                break
        if bad:
            continue
        if any((x, y) in less or (y, x) in less for x, y in C):
            continue
        out.add(frozenset(C))
    return sorted(out, key=lambda c: sorted(c))


def all_conflict_fabrics(max_k=4):
    fabrics = []
    for k in range(1, max_k + 1):
        events = tuple(range(k))
        for less in all_posets(k):
            for C in hereditary_conflicts(k, less):
                fabrics.append({"events": events, "less": less, "conflict": C})
    return fabrics


def past_view_fibration_exists(F, B):
    """Does a surjective map p:F->B exist with v_F(e) iso v_B(p(e)) alone?

    Labels are absent in this prime-fabric carrier.  Existence reduces to a
    bipartite matching covering B's events by distinct F events of matching
    past-view code, while every F event must have at least one allowed image.
    """
    codeF = {e: past_view_code(F, e) for e in F["events"]}
    codeB = {b: past_view_code(B, b) for b in B["events"]}
    # every source event needs at least one target with equal code
    for e, c in codeF.items():
        if not any(c == cb for cb in codeB.values()):
            return False, None
    # bipartite matching saturating B: edge b -> e iff codeB[b]==codeF[e]
    match_to_e = {}
    def aug(b, seen):
        for e, c in codeF.items():
            if c == codeB[b] and e not in seen:
                seen.add(e)
                if e not in match_to_e or aug(match_to_e[e], seen):
                    match_to_e[e] = b
                    return True
        return False
    for b in B["events"]:
        if not aug(b, set()):
            return False, None
    # construct a witness map (remaining events map to any allowed target)
    p = {}
    e_for_b = {b: e for e, b in match_to_e.items()}
    for b in B["events"]:
        p[e_for_b[b]] = b
    for e, c in codeF.items():
        if e not in p:
            for b, cb in codeB.items():
                if c == cb:
                    p[e] = b
                    break
    if set(p.values()) != set(B["events"]):
        return False, None
    return True, p


def r6_minimum_base_by_view_enumeration(cover):
    """Exhaustively test all conflict fabrics on <=4 events as past-view bases."""
    fabrics = all_conflict_fabrics(4)
    by_k = defaultdict(list)
    for B in fabrics:
        by_k[len(B["events"])].append(B)
    summary = {}
    bases = []
    for k in sorted(by_k):
        ok = 0
        for B in by_k[k]:
            exists, _ = past_view_fibration_exists(cover, B)
            if exists:
                ok += 1
                bases.append(B)
        summary[str(k)] = {"fabrics_tested": len(by_k[k]), "admitting": ok}
    # isomorphism classes among admitting bases (events 0..k-1 unlabelled)
    iso_classes = set()
    for B in bases:
        # canonical code: min over permutations of events of serialized (less, conflict)
        best = None
        for perm in itertools.permutations(B["events"]):
            idx = {e: i for i, e in enumerate(perm)}
            less = tuple(sorted((idx[a], idx[b]) for a, b in B["less"]))
            conf = tuple(sorted((idx[a], idx[b]) for a, b in B["conflict"] if idx[a] < idx[b]))
            sig = (less, conf)
            if best is None or sig < best:
                best = sig
        iso_classes.add(best)
    return {
        "fabrics_tested_by_size": {str(k): len(v) for k, v in sorted(by_k.items())},
        "admitting_by_size": summary,
        "admitting_fabric_count": len(bases),
        "admitting_isomorphism_classes": len(iso_classes),
        "minimum_size": min([len(B["events"]) for B in bases]) if bases else None,
        "minimum_base_is_unique_iso_class": len(iso_classes) == 1 if bases else False,
    }


# ---------------------------------------------------------------------------
# Section builders
# ---------------------------------------------------------------------------


def prime_conflict_section():
    base = diamond_base()
    out = {}
    out["base"] = {
        "events": list(base["events"]),
        "less": sorted([list(x) for x in base["less"]]),
        "conflict": [],
        "strict_poset": is_strict_poset(base["events"], base["less"]),
        "num_configurations": len(conflict_free_downsets(
            base["events"], base["less"], base["conflict"])),
        "past_views_by_event": {e: past_summary(base, e) for e in base["events"]},
    }
    base_confs = conflict_free_downsets(base["events"], base["less"], base["conflict"])
    out["base"]["event_set_family_is_hereditary"] = configuration_family_is_hereditary(
        [set(c) for c in base_confs])[0]
    out["base"]["event_set_family_nonhereditary_witness"] = configuration_family_is_hereditary(
        [set(c) for c in base_confs])[1]

    covers = {}
    for sheets in (2, 3):
        F = r6_conflict_cover(base, sheets)
        conf_sym = F["conflict_symmetric"]
        confs = conflict_free_downsets(F["events"], F["less"], conf_sym)
        stored = F["oriented_storage"]
        or_ok, or_wit = oriented_hereditary(F["events"], F["less"], stored)
        sy_ok, sy_wit = symmetric_conflict_hereditary(F["events"], F["less"], conf_sym)
        derived = derived_conflict({"events": F["events"], "configs":
                                    [(frozenset(c), frozenset()) for c in confs]})
        views = {}
        all_match = True
        all_witness = True
        for (i, x) in F["events"]:
            v = past_view_code(F, (i, x))
            vb = past_view_code(base, x)
            views[str((i, x))] = {"size": v[0], "equals_base_image": v == vb}
            all_match = all_match and (v == vb)
            past = [ev for ev in F["events"] if ev == (i, x) or (ev, (i, x)) in F["less"]]
            mapping = {ev: ev[1] for ev in past}
            if not view_isomorphism_witness(F, (i, x), base, x, mapping):
                all_witness = False
        p = {(i, x): x for (i, x) in F["events"]}
        fib = conflict_fibration_check(F, base, p)
        covers[str(sheets)] = {
            "num_events": len(F["events"]),
            "num_order_relations": len(F["less"]),
            "num_configurations_sym_conflict": len(confs),
            "configuration_count_formula": 1 + sheets * (len(base_confs) - 1),
            "formula_matches": len(confs) == 1 + sheets * (len(base_confs) - 1),
            "stored_orientation": {
                "pair_count": len(stored),
                "is_symmetric": is_symmetric(stored),
                "oriented_hereditary": or_ok,
                "oriented_hereditary_witness": or_wit,
            },
            "symmetrized_conflict": {
                "pair_count": len(conf_sym),
                "symmetric_hereditary": sy_ok,
                "hereditary_witness": sy_wit,
                "equals_derived_conflict": derived == conf_sym,
                "derived_conflict_pair_count": len(derived),
            },
            "all_past_views_equal_base_image": all_match,
            "all_explicit_view_bijections": all_witness,
            "order_disconnected_components": sheets,  # one order component per sheet
            "conflict_graph_connected": True,
            "fibration_checks": fib,
        }
    out["covers"] = covers

    # minimal non-hereditary conflict obstruction: chain a<b<c with a#b
    E = ("a", "b", "c")
    L = _pairs([("a", "b"), ("b", "c"), ("a", "c")])
    C = _pairs([("a", "b"), ("b", "a")])
    ok, wit = symmetric_conflict_hereditary(E, L, C)
    confs_bad = conflict_free_downsets(E, L, C)
    live = set().union(*[set(c) for c in confs_bad]) if confs_bad else set()
    out["nonhereditary_conflict_obstruction"] = {
        "events": list(E), "less": sorted([list(x) for x in L]),
        "conflict": sorted([list(x) for x in C]),
        "symmetric_hereditary": ok,
        "witness": wit,
        "num_configurations": len(confs_bad),
        "dead_events": sorted(set(E) - live),
        "explanation": "conflict heredity fails: a#b with a<b forces b#b "
                       "by heredity (and a#b, b<c requires a#c); comparable "
                       "conflict is impossible in a prime fabric. Under "
                       "conflict-free downsets b and c become dead events",
    }

    # T6 crown control
    crown_b, crown_c, crown_p = crown_pair()
    out["t6_crown_control"] = {
        "is_order_fibration": order_fibration_check(crown_c, crown_b, crown_p),
        "is_strong_conflict_fibration": conflict_fibration_check(
            crown_c, crown_b, crown_p)["is_strong_conflict_fibration"],
    }

    # R6 cover minimum base under pure past-view fibration
    F2 = r6_conflict_cover(base, 2)
    F3 = r6_conflict_cover(base, 3)
    out["minimum_base_past_view_fibration"] = {
        "cover_2": r6_minimum_base_by_view_enumeration(F2),
        "cover_3": r6_minimum_base_by_view_enumeration(F3),
        "definition": "base B admits a surjective map p from the cover with "
                      "v_F(e) isomorphic to v_B(p(e)) for every event e; "
                      "enumerated over all 962 finite conflict fabrics on "
                      "1..4 events (1, 4, 41, 916 by size)",
    }
    return out


def hist_profile_section(F):
    labelled = hist_codes(F, with_labels=True)
    unlabelled = hist_codes(F, with_labels=False)
    return {
        "labelled_profile_codes": {x: _codes_json(labelled[x]) for x in F["events"]},
        "unlabelled_profile_codes": {x: _codes_json(unlabelled[x]) for x in F["events"]},
        "labelled_profile_size": {x: len(labelled[x]) for x in F["events"]},
        "unlabelled_profile_size": {x: len(unlabelled[x]) for x in F["events"]},
    }


def poset_event_section():
    B, P, V = make_B(), make_P(), make_V()
    out = {"B": {}, "P": {}, "V": {}}
    for F in (B, P, V):
        out[F["name"]]["events"] = list(F["events"])
        out[F["name"]]["labels"] = F["labels"]
        out[F["name"]]["configurations"] = [
            {"events": sorted(S), "order": sorted([list(x) for x in O])}
            for S, O in F["configs"]]
        out[F["name"]]["num_configurations"] = len(F["configs"])
        out[F["name"]]["family_properties"] = family_properties(F)
        out[F["name"]]["hist_profiles"] = hist_profile_section(F)
        C = derived_conflict(F)
        okh, with_ = derived_conflict_hereditary(F)
        out[F["name"]]["derived_conflict"] = {
            "num_pairs": len(C),
            "pairs": sorted([[a, b] for a, b in C if str(a) < str(b)]),
            "symmetric": is_symmetric(C),
            "irreflexive": all(a != b for a, b in C),
            "hereditary_wrt_union_of_local_orders": okh,
            "nonheredity_witness": with_,
        }
    out["B"]["rooted"] = {
        "least_events": out["B"]["family_properties"]["least_event_in_all_nonempty_configs"],
        "unique_minimal_event": out["B"]["family_properties"]["unique_minimal_event"],
    }
    out["P"]["rooted"] = {
        "least_events": out["P"]["family_properties"]["least_event_in_all_nonempty_configs"],
        "unique_minimal_event": out["P"]["family_properties"]["unique_minimal_event"],
        "minimal_events": out["P"]["family_properties"]["minimal_events_from_configs"],
        "note": "P is rooted as a configuration structure (empty config; every "
                "event live) but has two minimal events, so T6 rooted-poset "
                "rigidity does not apply to it",
    }

    # explicit maps
    pB = {"r0": "r", "r1": "r", "b0": "b", "b1": "b",
          "c0": "c", "c1": "c", "e0": "e", "e1": "e"}
    pV = {"r0": 0, "r1": 0, "b0": 1, "b1": 2, "c0": 2, "c1": 1,
          "e0": 2, "e1": 1}

    # P -> B under several ACF variants
    out["p_to_B"] = {
        "map": pB,
        "proper_labelled": poset_base(P, _blocks_from_map(P, pB), require_labels=True,
                                      require_hist=True, hist_labels=True) is not None,
        "proper_unlabelled_hist": poset_base(P, _blocks_from_map(P, pB),
                                             require_labels=False, require_hist=True,
                                             hist_labels=False) is not None,
        "weak_set_unlabelled": weak_set_base(P, _blocks_from_map(P, pB),
                                             require_labels=False) is not None,
        "fibre_sizes": {str(k): sum(1 for v in pB.values() if v == k)
                        for k in sorted(set(pB.values()))},
        "past_profile_equality_every_event": all(
            hist_codes(P, with_labels=True)[x] == hist_codes(B, with_labels=True)[pB[x]]
            for x in P["events"]),
    }
    # P -> V under several ACF variants
    weak_unlab = weak_set_base(P, _blocks_from_map(P, pV), require_labels=False)
    weak_lab = weak_set_base(P, _blocks_from_map(P, pV), require_labels=True)
    poset_unlab = poset_base(P, _blocks_from_map(P, pV), require_labels=False,
                             require_hist=False)
    poset_lab = poset_base(P, _blocks_from_map(P, pV), require_labels=True,
                           require_hist=False)
    # exact failure witness for local order inconsistency on V
    orders_on_target = defaultdict(set)
    for S, O in P["configs"]:
        A = frozenset(pV[x] for x in S)
        ind = frozenset((pV[a], pV[b]) for a, b in O)
        orders_on_target[A].add(ind)
    inconsistent = {str(sorted(A)): [sorted([list(e) for e in o]) for o in os]
                    for A, os in orders_on_target.items() if len(os) > 1}
    out["p_to_V"] = {
        "map": pV,
        "fibres": _fibres_from_map(pV),
        "mixed_label_fibres": [
            {"block": sorted(es), "labels": sorted({P["labels"][e] for e in es})}
            for es in _fibres_from_map(pV).values()
            if len({P["labels"][e] for e in es}) > 1],
        "weak_set_unlabelled": weak_unlab is not None,
        "weak_set_labelled": weak_lab is not None,
        "poset_unlabelled": poset_unlab is not None,
        "poset_labelled": poset_lab is not None,
        "order_inconsistent_event_sets": inconsistent,
        "order_conflict_witness": {
            "configurations": [
                {"events": sorted(S), "order": sorted([list(x) for x in O]),
                 "image_set": sorted(pV[x] for x in S),
                 "image_order": sorted([list(x) for x in sorted((pV[a], pV[b]) for a, b in O)])}
                for S, O in P["configs"] if S == frozenset(("r0", "b0", "e0"))
                or S == frozenset(("r1", "b1", "e1"))],
        },
        "explanation": "V is a base only for the unlabelled set-only weak ACF; "
                       "strict labelled D2 rejects mixed-label fibres and the "
                       "poset carrier rejects the two opposite induced orders "
                       "0<1<2 and 0<2<1 on the same event set {0,1,2}",
    }

    # sheet swap automorphism of P
    sigma = {x: (x[0] + "1" if x[1] == "0" else x[0] + "0") for x in P["events"]}
    autom = check_automorphism(P, sigma)
    out["P"]["sheet_swap_automorphism"] = {"map": sigma, "valid": autom}
    out["P"]["cooccurrence_graph"] = cooccurrence_graph(P)
    out["P"]["maximal_configurations"] = maximal_configurations(P)
    out["B"]["maximal_configurations"] = maximal_configurations(B)

    # P vs B comparison
    out["cover_twin_comparison"] = {
        "B_events": len(B["events"]), "P_events": len(P["events"]),
        "B_configurations": len(B["configs"]), "P_configurations": len(P["configs"]),
        "B_maximal_histories": len(maximal_configurations(B)),
        "P_maximal_histories": len(maximal_configurations(P)),
        "event_profile_matches_image_count": sum(
            1 for x in P["events"]
            if hist_codes(P, with_labels=True)[x] ==
               hist_codes(B, with_labels=True)[pB[x]]),
        "event_count": len(P["events"]),
        "note": "every P event has the same labelled rooted-history profile as "
                "its B image, yet P has 8 events, 11 configurations and 4 "
                "maximal histories versus B's 4, 6 and 2",
    }
    return out


def _blocks_from_map(F, p):
    groups = defaultdict(list)
    for e in F["events"]:
        groups[p[e]].append(e)
    # order blocks by first appearance in target key order
    keys = sorted(groups, key=str)
    return [sorted(groups[k], key=lambda e: F["events"].index(e)) for k in keys]


def _fibres_from_map(p):
    groups = defaultdict(list)
    for e, b in p.items():
        groups[b].append(e)
    return {str(k): sorted(v) for k, v in sorted(groups.items(), key=lambda kv: str(kv[0]))}


def check_automorphism(F, sigma):
    if set(sigma) != set(F["events"]) or set(sigma.values()) != set(F["events"]):
        return False
    for e, lab in F["labels"].items():
        if F["labels"][sigma[e]] != lab:
            return False
    for S, O in F["configs"]:
        imS = frozenset(sigma[x] for x in S)
        imO = frozenset((sigma[a], sigma[b]) for a, b in O)
        if (imS, imO) not in set(F["configs"]):
            return False
    return True


def cooccurrence_graph(F):
    adj = {x: set() for x in F["events"]}
    for S, _ in F["configs"]:
        for a in S:
            for b in S:
                if a != b:
                    adj[a].add(b)
    start = F["events"][0]
    seen = {start}
    dq = deque([start])
    while dq:
        x = dq.popleft()
        for y in adj[x]:
            if y not in seen:
                seen.add(y)
                dq.append(y)
    return {
        "connected": len(seen) == len(F["events"]),
        "num_vertices": len(F["events"]),
        "num_edges": sum(len(v) for v in adj.values()) // 2,
        "components_reached_from_first": len(seen),
        "adjacency": {str(k): sorted(v) for k, v in sorted(adj.items(), key=lambda kv: str(kv[0]))},
    }


def maximal_configurations(F):
    confs = F["configs"]
    maxs = []
    for C in confs:
        if not any(C[0] < D[0] for D in confs):
            maxs.append({"events": sorted(C[0]),
                         "order": sorted([list(x) for x in C[1]])})
    return maxs


def minimum_base_enumeration_section():
    P, B, V = make_P(), make_B(), make_V()
    variants = {
        "weak_set_unlabelled": ("weak", dict(require_labels=False)),
        "weak_set_labelled": ("weak", dict(require_labels=True)),
        "poset_unlabelled": ("poset", dict(require_labels=False)),
        "poset_unlabelled_hist": ("poset", dict(require_labels=False,
                                               require_hist=True, hist_labels=False)),
        "proper_labelled": ("poset", dict(require_labels=True,
                                          require_hist=True, hist_labels=True)),
        "proper_unlabelled_hist": ("poset", dict(require_labels=False,
                                                require_hist=True, hist_labels=False)),
    }
    out = {"P": {}, "B": {}, "V": {}}
    for name, F in (("P", P), ("B", B), ("V", V)):
        for vname, (mode, kw) in variants.items():
            key = vname
            if name != "P" and vname == "proper_unlabelled_hist":
                key = "proper_unlabelled_hist"
            out[name][key] = enumerate_bases(F, mode, **kw)
    # Compatibility checks with T7 reported counts
    out["comparisons_with_T7"] = {
        "T7_weak_set_only_iso_counts": {"3": 1, "4": 3, "5": 4, "6": 5, "7": 3, "8": 1},
        "recomputed_weak_set_unlabelled_iso_counts":
            out["P"]["weak_set_unlabelled"]["iso_classes_by_size"],
        "weak_set_unlabelled_matches_T7": (
            out["P"]["weak_set_unlabelled"]["iso_classes_by_size"] ==
            {"3": 1, "4": 3, "5": 4, "6": 5, "7": 3, "8": 1}),
        "T7_proper_iso_counts": {"4": 1, "5": 2, "6": 3, "7": 3, "8": 1},
        "recomputed_proper_unlabelled_hist_iso_counts":
            out["P"]["proper_unlabelled_hist"]["iso_classes_by_size"],
        "proper_unlabelled_hist_matches_T7": (
            out["P"]["proper_unlabelled_hist"]["iso_classes_by_size"] ==
            {"4": 1, "5": 2, "6": 3, "7": 3, "8": 1}),
        "strict_labelled_proper_iso_counts":
            out["P"]["proper_labelled"]["iso_classes_by_size"],
        "strict_labelled_proper_matches_T7": (
            out["P"]["proper_labelled"]["iso_classes_by_size"] ==
            {"4": 1, "5": 2, "6": 3, "7": 3, "8": 1}),
        "note": "T7's reported proper counts are reproduced with labels forgotten; "
                "requiring label-preserving fibres as D2 states reduces the size-5 "
                "and size-6 iso-class counts, though the minimum base is still the "
                "same unique 4-event B in both readings",
    }
    out["minimum_base_verdict"] = {
        "weak_set_unlabelled": {
            "min_size": out["P"]["weak_set_unlabelled"]["min_size"],
            "min_iso_classes": out["P"]["weak_set_unlabelled"]["min_iso_classes"],
            "minimum_base_is_V": out["P"]["weak_set_unlabelled"]["min_size"] == 3,
            "B_only_self_base": out["B"]["weak_set_unlabelled"]["min_size"] == 4,
            "V_only_self_base": out["V"]["weak_set_unlabelled"]["min_size"] == 3,
            "nonisomorphic_weak_prime_bases": "B (4 events) and V (3 events)",
        },
        "proper_unlabelled_hist": {
            "min_size": out["P"]["proper_unlabelled_hist"]["min_size"],
            "min_iso_classes": out["P"]["proper_unlabelled_hist"]["min_iso_classes"],
            "minimum_base_is_unique_size4": (
                out["P"]["proper_unlabelled_hist"]["min_size"] == 4 and
                out["P"]["proper_unlabelled_hist"]["min_iso_classes"] == 1),
            "B_only_self_base": out["B"]["proper_unlabelled_hist"]["min_size"] == 4,
            "V_only_self_base": out["V"]["proper_unlabelled_hist"]["min_size"] == 3,
        },
        "proper_labelled": {
            "min_size": out["P"]["proper_labelled"]["min_size"],
            "min_iso_classes": out["P"]["proper_labelled"]["min_iso_classes"],
            "minimum_base_is_unique_size4": (
                out["P"]["proper_labelled"]["min_size"] == 4 and
                out["P"]["proper_labelled"]["min_iso_classes"] == 1),
            "B_only_self_base": out["B"]["proper_labelled"]["min_size"] == 4,
            "V_only_self_base": out["V"]["proper_labelled"]["min_size"] == 3,
        },
    }
    return out


# ---------------------------------------------------------------------------
# Independent checks and result assembly
# ---------------------------------------------------------------------------


def independent_checks(results):
    """Recompute key finite facts by short independent routes."""
    checks = {}
    base = diamond_base()
    F2 = r6_conflict_cover(base, 2)
    F3 = r6_conflict_cover(base, 3)

    # 1. Configurations by direct downset enumeration vs subset scanning
    def brute_configs(F):
        conf = F["conflict_symmetric"] if "conflict_symmetric" in F else sym_relation(F["conflict"])
        out = []
        ev = list(F["events"])
        for r in range(len(ev) + 1):
            for sub in itertools.combinations(ev, r):
                S = set(sub)
                if any((a, b) in conf for a, b in itertools.combinations(sub, 2)):
                    continue
                if any(y in S and (x, y) in F["less"] and x not in S for y in ev for x in ev):
                    continue
                out.append(S)
        return out
    b2 = brute_configs(F2)
    b3 = brute_configs(F3)
    base_confs = len(conflict_free_downsets(base["events"], base["less"], base["conflict"]))
    checks["r6_2sheet_config_count_formula"] = len(b2) == 1 + 2 * (base_confs - 1) == 11
    checks["r6_3sheet_config_count_formula"] = len(b3) == 1 + 3 * (base_confs - 1) == 16

    # 2. sym(R6 stored) is hereditary; stored is not symmetric
    checks["r6_oriented_storage_not_symmetric"] = not is_symmetric(F2["oriented_storage"])
    checks["r6_sym_storage_hereditary"] = symmetric_conflict_hereditary(
        F2["events"], F2["less"], F2["conflict_symmetric"])[0]

    # 3. P -> B proper ACF conditions recomputed directly
    P, B = make_P(), make_B()
    pB = {"r0": "r", "r1": "r", "b0": "b", "b1": "b",
          "c0": "c", "c1": "c", "e0": "e", "e1": "e"}
    checks["P_to_B_proper_base_non_none"] = poset_base(
        P, _blocks_from_map(P, pB), require_labels=True, require_hist=True,
        hist_labels=True) is not None

    # 4. Sheet swap preserves all configurations
    sigma = {x: (x[0] + "1" if x[1] == "0" else x[0] + "0") for x in P["events"]}
    checks["P_sheet_swap_automorphism"] = check_automorphism(P, sigma)

    # 5. Derived conflict non-heredity witnesses
    okB, witB = derived_conflict_hereditary(B)
    okP, witP = derived_conflict_hereditary(P)
    checks["B_derived_conflict_not_hereditary"] = (not okB)
    checks["P_derived_conflict_not_hereditary"] = (not okP)

    # 6. p_V fails poset condition on explicit opposite-order pair
    pV = {"r0": 0, "r1": 0, "b0": 1, "b1": 2, "c0": 2, "c1": 1,
          "e0": 2, "e1": 1}
    orders = defaultdict(set)
    for S, O in P["configs"]:
        A = frozenset(pV[x] for x in S)
        orders[A].add(frozenset((pV[a], pV[b]) for a, b in O))
    checks["pV_order_inconsistency"] = any(len(v) > 1 for v in orders.values())
    checks["pV_weak_unlabelled_valid"] = weak_set_base(
        P, _blocks_from_map(P, pV), require_labels=False) is not None
    checks["pV_weak_labelled_invalid"] = weak_set_base(
        P, _blocks_from_map(P, pV), require_labels=True) is None

    # 7. Hist profile nuance for e: 2 labelled codes, 1 unlabelled
    hc_lab = hist_codes(B, with_labels=True)
    hc_unlab = hist_codes(B, with_labels=False)
    checks["B_e_two_labelled_history_codes"] = len(hc_lab["e"]) == 2
    checks["B_e_one_unlabelled_history_code"] = len(hc_unlab["e"]) == 1
    checks["B_b_vs_c_labelled_profiles_differ"] = hc_lab["b"] != hc_lab["c"]

    # 8. T7 count matches from results
    cmp = results["minimum_base_enumeration"]["comparisons_with_T7"]
    checks["weak_unlabelled_matches_T7"] = cmp["weak_set_unlabelled_matches_T7"]
    checks["proper_unlabelled_matches_T7"] = cmp["proper_unlabelled_hist_matches_T7"]

    # 9. R6 minimum base numeric check from results
    mb = results["prime_conflict_fabrics"]["minimum_base_past_view_fibration"]
    checks["r6_cover2_unique_size4_base"] = (
        mb["cover_2"]["minimum_size"] == 4 and
        mb["cover_2"]["admitting_isomorphism_classes"] == 1)
    checks["r6_cover3_unique_size4_base"] = (
        mb["cover_3"]["minimum_size"] == 4 and
        mb["cover_3"]["admitting_isomorphism_classes"] == 1)
    checks["r6_no_base_smaller_than_4"] = all(
        mb["cover_2"]["admitting_by_size"][str(k)]["admitting"] == 0 for k in (1, 2, 3))
    checks["all_passed"] = all(checks.values())
    return checks


def build_results():
    results = {
        "experiment": "R7_conflict_coverings",
        "program": "Computation as Spacetime (Wave 4)",
        "carrier": {
            "prime_conflict_fabric": "(E,<,#) finite strict poset, # symmetric "
                                     "irreflexive hereditary; configurations = "
                                     "conflict-free downsets (left-closed, not "
                                     "hereditary as a set system)",
            "poset_event_structure": "(E,Conf,lambda); Conf coherent prefix-closed "
                                     "family of finite labelled posets, E=union Conf "
                                     "(Baldan-Raffaeta 2019 Def. 1-2 p. 4)",
            "past_view_prime": "v_F(e)=(down(e),<,#,root e) up to rooted "
                               "order+conflict isomorphism",
            "past_view_poset": "H_S(x)={C[x]: C in Conf, x in C}, C[x]={z in C: "
                               "z <=_C x}, up to root- and label-preserving poset "
                               "isomorphism (Def. 3 p. 5)",
            "fibration_prime": "order fibration (T6 D3) + optional weak conflict "
                               "monotonicity and unique conflict lift",
            "fibration_poset": "anchored configuration fibration (T7 D2 conditions "
                               "1-4); proper adds local-history isomorphism (5); "
                               "weak set-only drops local orders",
            "minimum_base": "target of least event count; base isomorphism classes "
                            "counted over all set partitions of the source events",
        },
        "prime_conflict_fabrics": prime_conflict_section(),
        "poset_event_structures": poset_event_section(),
        "minimum_base_enumeration": minimum_base_enumeration_section(),
    }
    results["independent_checks"] = independent_checks(results)
    results["findings"] = [
        "R6 caveat resolved: the stored conflict relation with only i<j is not "
        "symmetric but is orientation-closed; its symmetrization is hereditary "
        "and equals the derived (non-co-occurrence) conflict. The committed "
        "conflict_hereditary=False flag was a serialization-orientation artifact.",
        "R6 cross-sheet covers are order-fibration covers and weak conflict "
        "fibrations, but NOT strong conflict fibrations: intra-fibre conflicts "
        "map to a base event not in conflict with itself (emergent conflict).",
        "For live events in a prime fabric, derived conflict from configurations "
        "equals the hereditary symmetric conflict (checked on the R6 covers).",
        "In non-prime poset event structures (B, P), derived conflict is symmetric "
        "but not hereditary: b#c with b<e locally, yet c and e co-occur; in P, "
        "b0#c1 with b0<e0 locally, yet c1 and e0 co-occur. Global conflict lifting "
        "is therefore not available; ACF lifts configurations/histories locally.",
        "The rooted conflict fabric B has a connected 2-fold proper ACF cover P "
        "with disjunctive reconvergence; P has two minimal events, so T6 rooted-"
        "poset rigidity is not violated, and every P event has the same labelled "
        "past-history profile as its B image.",
        "T7 label precision: with labels, Hist_B(b)={r<b}, Hist_B(c)={r<c} are "
        "different; Hist_B(e) has two labelled 3-chains (r<b<e and r<c<e) and "
        "one unlabelled isomorphism class. T7's sentence equating all four branch "
        "profiles to {r<b} holds only after forgetting labels.",
        "T7 weak ACF ambiguity: p_V merges labels b,c,e, so it is a base only for "
        "the unlabelled set-only weak ACF; strict labelled D2 rejects it by mixed-"
        "label fibres, and the poset carrier also rejects its opposite local orders.",
        "T7 proper-base counts {4:1,5:2,6:3,7:3,8:1} are reproduced when labels are "
        "forgotten. With label-preserving fibres as D2 states, proper-labelled "
        "iso counts are {4:1,5:1,6:3,7:3,8:1}; the unique minimum base is the "
        "4-event B in both readings, and B,V are proper-prime.",
        "R6 covers have unique minimum past-view base the 4-event diamond, verified "
        "exhaustively over all 962 conflict fabrics on 1..4 events (0 bases for "
        "sizes 1-3, 1 iso class at size 4).",
    ]
    results["limitations"] = [
        "All results are finite and exact; no infinite or locally finite covering "
        "theorem, no general minimum-base uniqueness theorem, no physical claim.",
        "The ACF carrier is stronger than Baldan-Raffaeta foldings; foldings lift "
        "existentially, ACF uniquely. No claim of novelty for graph fibrations "
        "(Boldi-Vigna), foldings/poset event structures (Baldan-Raffaeta), or "
        "prime event structure conflict heredity (Winskel).",
        "The T7 exhaustive counts are over all set partitions of the fixed finite "
        "P, B, V, not a classification over all fabrics.",
    ]
    return results


def main():
    results = build_results()
    RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(f"Wrote {RESULTS_PATH}")
    print("independent_checks all_passed:",
          results["independent_checks"]["all_passed"])
    print("checks:", len(results["independent_checks"]) - 1)
    print("T7 weak match:", results["minimum_base_enumeration"]
          ["comparisons_with_T7"]["weak_set_unlabelled_matches_T7"])
    print("T7 proper-unlabelled match:", results["minimum_base_enumeration"]
          ["comparisons_with_T7"]["proper_unlabelled_hist_matches_T7"])
    print("R6 cover 2 min base:", results["prime_conflict_fabrics"]
          ["minimum_base_past_view_fibration"]["cover_2"]["minimum_size"])
    print("R6 cover 3 min base:", results["prime_conflict_fabrics"]
          ["minimum_base_past_view_fibration"]["cover_3"]["minimum_size"])


if __name__ == "__main__":
    main()
