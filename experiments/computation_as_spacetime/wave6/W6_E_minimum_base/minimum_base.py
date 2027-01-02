#!/usr/bin/env python3
"""W6-E — General minimum-base / conflict-fibration laboratory.

Wave-6 exact experiment (Computation as Spacetime, lane W6-E).  Standard
library only; deterministic; reads no repository files.  Running this file
writes results.json next to it.

Carrier
-------
Finite *poset event structures* (PES), after Baldan-Raffaeta,
arXiv:1907.07042v1 Def. 1-2 p. 4:

    S = (E, Conf(S), lambda)

where Conf(S) is a coherent, prefix-closed family of finite labelled posets
on subsets of E, and E = union Conf(S).  Configurations may share an event
set with different local orders; event-set families need not be hereditary;
conflict is derived (#_S: no configuration contains both events) and need
not be hereditary.  Prime conflict fabrics, asymmetric/flow structures and
the rooted branching fabrics B, P, V of Wave-4 T7/R7 all embed here.

Fibration notions (W6-E D2)
---------------------------
For p : P -> B (surjective on events):

  A1 strong configuration morphism: labels match; p injective on each
     C in Conf(P); p(C) with induced local order lies in Conf(B);
  A2 order well-definedness: if p(C) = p(C') as event sets, the induced
     local orders on that set agree;
  A3 base coverage: every D in Conf(B) is p(C) for some C;
  A4 anchored unique extension lifting (UEL): for every nonempty C in
     Conf(P) and every one-event base extension D = p(C) u {b} in Conf(B)
     whose local order restricts to that of p(C), there is a unique
     e in E_P \\ C with p(e)=b and C u {e} in Conf(P) mapping to D;
  A5 proper (weak / history-profile): for x,y in the same fibre, the sets
     of isomorphism classes of principal histories Hist_P(x), Hist_P(y)
     agree (labelled or unlabelled, as declared).

Conditions A1-A4 define an *anchored configuration fibration* (ACF); the
set-only version (drop local orders and A2) is the weak ACF.  A5 is the
Wave-4 T7/R7 "proper" condition.  We separately test *history-surjectivity*:
every labelled base principal history at p(x) is isomorphic to p(H) for
some H in Hist_P(x); ACF does not imply it (witness P_split below).

No physical, quantum-gravity, dimensional or novelty claim is made.  Finite
search results are bounded and are reported as such.
"""

from __future__ import annotations

import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS_PATH = HERE / "results.json"


# ---------------------------------------------------------------------------
# PES carrier and validation
# ---------------------------------------------------------------------------


def cfg(events, order=()):
    """A configuration: (frozenset of events, frozenset of strict order pairs)."""
    return (frozenset(events), frozenset(order))


def chain_order(*xs):
    return tuple((xs[i], xs[j]) for i in range(len(xs)) for j in range(i + 1, len(xs)))


def strict_poset(events, order):
    ev = set(events)
    if any(x not in ev or y not in ev for x, y in order):
        return False
    if any(x == y for x, y in order):
        return False
    for a, b in order:
        for c in ev:
            if (b, c) in order and (a, c) not in order:
                return False
    return True


def prefix_of(C1, C2):
    """Baldan-Raffaeta Def. 1 prefix order on configurations (posets)."""
    S1, O1 = C1
    S2, O2 = C2
    if not S1 <= S2:
        return False
    for x1 in S1:
        for x2 in S2:
            if (x2, x1) in O2 and (x2 not in S1 or (x2, x1) not in O1):
                return False
    return True


def make_pes(events, configs):
    """Normalise a list of configurations to the PES dictionary form."""
    return {
        "events": tuple(events),
        "configs": frozenset((frozenset(S), frozenset(O)) for S, O in configs),
    }


def pes_validation(F):
    events = set(F["events"])
    confs = list(F["configs"])
    out = {}
    out["configs_are_strict_posets"] = all(strict_poset(S, O) for S, O in confs)
    out["empty_configuration"] = cfg(()) in confs
    out["events_union"] = set().union(*[S for S, _ in confs]) == events
    # prefix closure: every prefix of every configuration occurs
    confset = set(confs)
    prefix_closed = True
    witness = None
    for S2, O2 in confs:
        sub = sorted(S2, key=str)
        for r in range(len(sub) + 1):
            for comb in itertools.combinations(sub, r):
                S1 = frozenset(comb)
                O1 = frozenset((a, b) for a, b in O2 if a in S1 and b in S1)
                C1 = (S1, O1)
                if strict_poset(S1, O1) and prefix_of(C1, (S2, O2)) and C1 not in confset:
                    prefix_closed = False
                    witness = witness or {"configuration": sorted(S2, key=str),
                                          "missing_prefix": sorted(S1, key=str)}
                    break
            if not prefix_closed:
                break
        if not prefix_closed:
            break
    out["prefix_closed"] = prefix_closed
    out["prefix_closure_witness"] = witness
    # coherence: every pairwise-compatible subset of Conf has an upper bound
    n = len(confs)
    def compat(i, j):
        return any(prefix_of(confs[i], confs[k]) and prefix_of(confs[j], confs[k])
                   for k in range(n))
    coherent = True
    coh_witness = None
    for mask in range(1, 1 << n):
        idxs = [i for i in range(n) if mask >> i & 1]
        if len(idxs) < 2:
            continue
        if not all(compat(i, j) for i in idxs for j in idxs if i != j):
            continue
        if not any(all(prefix_of(confs[i], confs[k]) for i in idxs) for k in range(n)):
            coherent = False
            coh_witness = {"subset": [sorted(confs[i][0], key=str) for i in idxs]}
            break
    out["coherent"] = coherent
    out["coherence_witness"] = coh_witness
    # derived conflict (not needed for ACF; reported for carrier context)
    out["derived_conflict_hereditary"] = derived_conflict_hereditary(F)
    return out


def derived_conflict(F):
    E = list(F["events"])
    confs = [S for S, _ in F["configs"]]
    C = set()
    for i, x in enumerate(E):
        for y in E[i + 1:]:
            if not any(x in S and y in S for S in confs):
                C.add((x, y))
                C.add((y, x))
    return frozenset(C)


def derived_conflict_hereditary(F):
    C = derived_conflict(F)
    L = set()
    for _, O in F["configs"]:
        L |= set(O)
    # Deterministic traversal: frozenset iteration order depends on hash
    # randomization and previously made the witness example field vary
    # between byte-identical producer runs.
    for a, b in sorted(C, key=lambda pr: (str(pr[0]), str(pr[1]))):
        for c in sorted(F["events"], key=str):
            if (a, c) in L and (c, b) not in C:
                return {"hereditary": False, "witness": [a, b, c, "left_upward"]}
            if (b, c) in L and (a, c) not in C:
                return {"hereditary": False, "witness": [a, b, c, "right_upward"]}
    return {"hereditary": True, "witness": None}


# ---------------------------------------------------------------------------
# Histories and canonical histories
# ---------------------------------------------------------------------------


def canonical_poset_code(S, O, root, labels=None, with_labels=False):
    others = [x for x in S if x != root]
    best = None
    for perm in itertools.permutations(sorted(others, key=str)):
        order = [root] + list(perm)
        labseq = tuple(labels[y] for y in order) if with_labels and labels else ()
        bits = tuple(1 if (order[i], order[j]) in O else 0
                     for i in range(len(order)) for j in range(len(order)) if i != j)
        sig = (len(order), labseq, bits)
        if best is None or sig < best:
            best = sig
    return best


def hist_codes(F, labels=None, with_labels=False):
    """H_S(x) as sets of canonical codes of principal histories C[x]."""
    out = defaultdict(set)
    for S, O in F["configs"]:
        for x in S:
            past = frozenset(y for y in S if y == x or (y, x) in O)
            pO = frozenset((a, b) for a, b in O if a in past and b in past)
            out[x].add(canonical_poset_code(past, pO, x, labels=labels,
                                            with_labels=with_labels))
    return {x: out[x] for x in F["events"]}


# ---------------------------------------------------------------------------
# Anchored configuration fibrations (ACF) and base enumeration
# ---------------------------------------------------------------------------


def partition_map(part):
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


def acf_check(F, part, mode="poset", proper="none", labels=None,
              hist_labels=False, require_labels=False):
    """Test ACF conditions A1-A4 and optionally A5 properness.

    mode: 'poset' (A1-A4 including local orders) or 'weak' (set-only ACF).
    proper: 'none' or 'weak' (equal sets of history iso-classes in fibres).
    hist_labels: compare history codes with labels (else forget labels).
    require_labels: require each fibre to be label-uniform (A1 label clause).
    Returns a target PES dict or None.
    """
    E = list(F["events"])
    confs = list(F["configs"])
    p = partition_map(part)
    T = set(range(len(part)))
    if require_labels:
        if labels is None:
            return None
        for block in part:
            if len({labels[e] for e in block}) != 1:
                return None
    target = {}
    for S, O in confs:
        imgs = [p[x] for x in S]
        if len(set(imgs)) != len(imgs):          # injectivity on each configuration
            return None
        A = frozenset(imgs)
        if mode == "weak":
            target[A] = frozenset()
        else:
            ind = frozenset((p[x], p[y]) for x, y in O)
            if A in target and target[A] != ind:  # A2 order well-definedness
                return None
            target[A] = ind
    if set().union(*target.keys()) != T:          # A3 coverage (events)
        return None
    # A4 anchored unique extension lifting (UEL)
    for S, O in confs:
        if not S:
            continue
        imgA = frozenset(p[x] for x in S)
        imgO = frozenset((p[x], p[y]) for x, y in O)
        for b in T - imgA:
            Dset = imgA | {b}
            if Dset not in target:
                continue
            if mode == "poset":
                Dorder = target[Dset]
                restr = frozenset((a, c) for a, c in Dorder if a in imgA and c in imgA)
                if restr != imgO:
                    continue
            lifts = set()
            for e in E:
                if e in S or p[e] != b:
                    continue
                nset = S | {e}
                for S2, O2 in confs:
                    if S2 != nset:
                        continue
                    if mode == "weak":
                        lifts.add(e)
                    else:
                        imset = frozenset(p[x] for x in nset)
                        imord = frozenset((p[x], p[y]) for x, y in O2)
                        if imset == Dset and imord == target[Dset]:
                            lifts.add(e)
                    if e in lifts:
                        break
            if len(lifts) != 1:                    # not exactly one anchored lift
                return None
    # A5 properness (weak form: equal sets of history iso-classes in each fibre)
    if proper != "none":
        hc = hist_codes(F, labels=labels, with_labels=hist_labels)
        fibres = defaultdict(list)
        for e in E:
            fibres[p[e]].append(e)
        for b, es in fibres.items():
            ref = hc[es[0]]
            for e in es[1:]:
                if hc[e] != ref:
                    return None
    if mode == "weak":
        tconfs = frozenset(target.keys())
    else:
        tconfs = frozenset(target.items())
    return {"events": tuple(sorted(T)), "configs": tconfs}


def canonical_target_code(T, mode, labels=None, with_labels=False):
    events = list(T["events"])
    confs = T["configs"]
    best = None
    for perm in itertools.permutations(events):
        idx = {e: i for i, e in enumerate(perm)}
        ser = []
        for c in confs:
            if mode == "weak":
                ser.append(tuple(sorted(idx[x] for x in c)))
            else:
                S, O = c
                ser.append((tuple(sorted(idx[x] for x in S)),
                            tuple(sorted((idx[a], idx[b]) for a, b in O))))
        labseq = tuple(labels[e] for e in perm) if with_labels and labels else ()
        sig = (labseq, tuple(sorted(ser)))
        if best is None or sig < best:
            best = sig
    return best


def enumerate_bases(F, mode="poset", proper="none", labels=None,
                    require_labels=False, hist_labels=False):
    """Enumerate all bases of F (all set partitions). Returns raw counts and
    isomorphism-class counts by target size, plus canonical codes."""
    E = list(F["events"])
    raw = defaultdict(list)
    codes_by_size = defaultdict(set)
    for part in all_set_partitions(E):
        part = normalize_partition(part, E)
        T = acf_check(F, part, mode=mode, proper=proper, labels=labels,
                      hist_labels=hist_labels, require_labels=require_labels)
        if T is not None:
            raw[len(part)].append(part)
            tlabels = None
            if require_labels and labels is not None:
                tlabels = {i: labels[block[0]] for i, block in enumerate(part)}
            codes_by_size[len(part)].add(
                canonical_target_code(T, mode, labels=tlabels,
                                      with_labels=require_labels))
    return {
        "raw_by_size": {str(k): len(v) for k, v in sorted(raw.items())},
        "iso_classes_by_size": {str(k): len(v) for k, v in sorted(codes_by_size.items())},
        "minimum_size": min(raw) if raw else None,
        "minimum_iso_classes": len(codes_by_size[min(raw)]) if raw else 0,
        "valid_partition_count": sum(len(v) for v in raw.values()),
        "codes_by_size": {str(k): sorted(v) for k, v in sorted(codes_by_size.items())},
    }


# ---------------------------------------------------------------------------
# Configuration-fibre invariance and history/observer checks
# ---------------------------------------------------------------------------


def source_configs_by_image(F, part, mode="poset"):
    p = partition_map(part)
    fib = defaultdict(list)
    for S, O in F["configs"]:
        A = frozenset(p[x] for x in S)
        if mode == "weak":
            key = A
        else:
            key = (A, frozenset((p[x], p[y]) for x, y in O))
        fib[key].append((S, O))
    return fib


def config_fibre_invariance_check(F, T, part, mode="poset"):
    """Verify the paper theorem: for ACFs and nonempty D <= E in Conf(B),
    restriction gives a bijection Fib(D) -> Fib(E), hence equal counts."""
    fib = source_configs_by_image(F, part, mode=mode)
    p = partition_map(part)
    # prefix order (poset local orders; for weak mode use event sets)
    confs = list(T["configs"])
    def pref(C1, C2):
        if mode == "weak":
            return C1 <= C2
        return prefix_of(C1, C2)
    counts = Counter()
    for C in confs:
        if mode == "poset":
            S = C[0]
        else:
            S = C
        if S:
            counts[C] = len(fib[C])
    equal_on_pairs = True
    bijection_ok = True
    witness = None
    for D in confs:
        for E in confs:
            if D == E or not pref(D, E):
                continue
            SD = D[0] if mode == "poset" else D
            SE = E[0] if mode == "poset" else E
            if not SD:
                continue
            if counts[D] != counts[E]:
                equal_on_pairs = False
                witness = witness or {"D": sorted(SD, key=str),
                                      "E": sorted(SE, key=str),
                                      "counts": [counts[D], counts[E]]}
                continue
            # restriction map: preimage of D-events inside each source C over E
            imgs = []
            for S, O in fib[E]:
                pre = frozenset(x for x in S if p[x] in SD)
                preO = frozenset((a, b) for a, b in O if a in pre and b in pre)
                imgs.append((pre, preO))
            if sorted((tuple(sorted(S, key=str)), tuple(sorted(O, key=str)))
                      for S, O in imgs) != \
               sorted((tuple(sorted(S, key=str)), tuple(sorted(O, key=str)))
                      for S, O in fib[D]):
                bijection_ok = False
                witness = witness or {"D": sorted(SD, key=str),
                                      "E": sorted(SE, key=str),
                                      "kind": "restriction_bijection_fail"}
    return {
        "nonempty_config_fibre_counts": [
            {"config": [sorted(C[0], key=str), sorted(C[1], key=str)] if mode == "poset"
             else sorted(C, key=str),
             "count": counts[C]} for C in confs
            if (C[0] if mode == "poset" else C)],
        "equal_counts_on_all_nonempty_ordered_pairs": equal_on_pairs,
        "restriction_bijections_verified": bijection_ok,
        "witness": witness,
    }


def history_surjective_check(F, T, part, labels_source=None, labels_target=None,
                             with_labels=True):
    """Check whether every base principal history at p(x) lifts at x.

    Returns per-fibre details.  ACF does not imply this in the labelled
    setting (witness P_split)."""
    p = partition_map(part)
    # target histories at each base event
    target_hist = defaultdict(set)
    for S, O in T["configs"]:
        for b in S:
            past = frozenset(y for y in S if y == b or (y, b) in O)
            pO = frozenset((a, c) for a, c in O if a in past and c in past)
            target_hist[b].add(canonical_poset_code(
                past, pO, b, labels=labels_target, with_labels=with_labels))
    # push forward source histories
    source_codes = defaultdict(set)
    for S, O in F["configs"]:
        for x in S:
            past = frozenset(y for y in S if y == x or (y, x) in O)
            pO = frozenset((a, c) for a, c in O if a in past and c in past)
            imgS = frozenset(p[y] for y in past)
            imgO = frozenset((p[a], p[c]) for a, c in pO)
            source_codes[x].add(canonical_poset_code(
                imgS, imgO, p[x], labels=labels_target, with_labels=with_labels))
    out = {}
    for x in F["events"]:
        b = p[x]
        out[str(x)] = {
            "target_history_codes": sorted(target_hist[b], key=str),
            "image_history_codes": sorted(source_codes[x], key=str),
            "surjective": target_hist[b] <= source_codes[x],
            "equal": target_hist[b] == source_codes[x],
        }
    return out


def event_fibre_sizes(F, part):
    p = partition_map(part)
    c = Counter(p[e] for e in F["events"])
    return {str(b): c[b] for b in sorted(c)}


def cooccurrence_connected(F):
    E = list(F["events"])
    adj = {e: set() for e in E}
    for S, _ in F["configs"]:
        for a, b in itertools.combinations(S, 2):
            adj[a].add(b)
            adj[b].add(a)
    start = E[0]
    seen = {start}
    stack = [start]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return seen == set(E)


# ---------------------------------------------------------------------------
# Witnesses
# ---------------------------------------------------------------------------


def witness_chain2():
    B = make_pes(["a", "b"], [cfg(()), cfg(["a"]), cfg(["a", "b"], [("a", "b")])])
    P = make_pes(
        ["x1", "x2", "y"],
        [cfg(()), cfg(["x1"]), cfg(["x2"]),
         cfg(["x1", "y"], [("x1", "y")]),
         cfg(["x2", "y"], [("x2", "y")])],
    )
    return B, P, [["x1", "x2"], ["y"]]


def witness_hub():
    """Wave-4 T7 B (4 events) and P (8 events): rooted conflict/disjunctive
    branching with a connected 2-sheeted proper ACF cover."""
    def ch(*xs):
        return chain_order(*xs)
    B = make_pes(
        ["r", "b", "c", "e"],
        [cfg(()), cfg(["r"]), cfg(["r", "b"], [("r", "b")]),
         cfg(["r", "c"], [("r", "c")]),
         cfg(["r", "b", "e"], ch("r", "b", "e")),
         cfg(["r", "c", "e"], ch("r", "c", "e"))],
    )
    P = make_pes(
        ["r0", "r1", "b0", "b1", "c0", "c1", "e0", "e1"],
        [cfg(()), cfg(["r0"]), cfg(["r1"]),
         cfg(["r0", "b0"], [("r0", "b0")]), cfg(["r0", "c0"], [("r0", "c0")]),
         cfg(["r1", "b1"], [("r1", "b1")]), cfg(["r1", "c1"], [("r1", "c1")]),
         cfg(["r0", "b0", "e0"], ch("r0", "b0", "e0")),
         cfg(["r1", "b1", "e1"], ch("r1", "b1", "e1")),
         cfg(["r1", "c1", "e0"], ch("r1", "c1", "e0")),
         cfg(["r0", "c0", "e1"], ch("r0", "c0", "e1"))],
    )
    V = make_pes(
        ["u", "v", "w"],
        [cfg(()), cfg(["u"]), cfg(["u", "v"], [("u", "v")]),
         cfg(["u", "w"], [("u", "w")]),
         cfg(["u", "v", "w"], [("u", "v"), ("u", "w")])],
    )
    part = [["r0", "r1"], ["b0", "b1"], ["c0", "c1"], ["e0", "e1"]]
    return B, P, V, part


def witness_split():
    """5-event split ACF cover of the 4-event T7 B.

    Events r0,b0,c0,e0,e1; r0 is a common root; b0,c0 are conflicting
    alternatives; e0 is the unique consequence of the b0 branch and e1 of
    the c0 branch.  p maps e0,e1 to the single base event e.  This is an
    ACF and is proper in the unlabelled history-iso-class sense, but NOT
    history-surjective in the labelled setting."""
    def ch(*xs):
        return chain_order(*xs)
    B = make_pes(
        ["r", "b", "c", "e"],
        [cfg(()), cfg(["r"]), cfg(["r", "b"], [("r", "b")]),
         cfg(["r", "c"], [("r", "c")]),
         cfg(["r", "b", "e"], ch("r", "b", "e")),
         cfg(["r", "c", "e"], ch("r", "c", "e"))],
    )
    P = make_pes(
        ["r0", "b0", "c0", "e0", "e1"],
        [cfg(()), cfg(["r0"]),
         cfg(["r0", "b0"], [("r0", "b0")]),
         cfg(["r0", "c0"], [("r0", "c0")]),
         cfg(["r0", "b0", "e0"], ch("r0", "b0", "e0")),
         cfg(["r0", "c0", "e1"], ch("r0", "c0", "e1"))],
    )
    part = [["r0"], ["b0"], ["c0"], ["e0", "e1"]]
    labels_P = {"r0": "r", "b0": "b", "c0": "c", "e0": "e", "e1": "e"}
    labels_B = {"r": "r", "b": "b", "c": "c", "e": "e"}
    return B, P, part, labels_P, labels_B


# ---------------------------------------------------------------------------
# Bounded exhaustive generation of small PES (configurations of size <= 2)
# ---------------------------------------------------------------------------


def gen_size2_pes_families(n):
    """All unlabelled PES on events 0..n-1 whose configurations have size <= 2.

    Each config is a strict poset on a subset of size <= 2.  A family is
    generated from a set of singleton configurations plus, for each pair,
    any subset of the three possible local orders (incomparable / a<b / b<a).
    Prefix closure is imposed on configurations; coherence and E = union Conf
    are tested explicitly.
    """
    events = list(range(n))
    empty = (frozenset(), frozenset())
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
    pair_options = []
    for (a, b) in pairs:
        # Valid posets on {a,b}: inc (empty), a<b, b<a.  Any subset.
        opts = []
        for mask in range(8):
            chosen = []
            if mask & 1:
                chosen.append((frozenset([a, b]), frozenset()))                # inc
            if mask & 2:
                chosen.append((frozenset([a, b]), frozenset([(a, b)])))        # a<b
            if mask & 4:
                chosen.append((frozenset([a, b]), frozenset([(b, a)])))        # b<a
            opts.append(tuple(chosen))
        pair_options.append(opts)
    for smask in range(1 << n):
        singles = {events[i] for i in range(n) if smask >> i & 1}
        for choice in itertools.product(*pair_options):
            F = {empty}
            for e in singles:
                F.add((frozenset([e]), frozenset()))
            ok = True
            for (a, b), chosen in zip(pairs, choice):
                for S, O in chosen:
                    if O == frozenset():          # incomparable pair needs both singletons
                        if a not in singles or b not in singles:
                            ok = False
                            break
                    else:                          # chain needs the source singleton
                        src = next(x for x, y in O)
                        if src not in singles:
                            ok = False
                            break
                    F.add((S, O))
                if not ok:
                    break
            if not ok:
                continue
            if set().union(*[S for S, _ in F]) != set(events):
                continue
            if not coherent(F):
                continue
            yield frozenset(F)


def coherent(F):
    F = list(F)
    n = len(F)
    compat = [[False] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            compat[i][j] = any(prefix_of(F[i], F[k]) and prefix_of(F[j], F[k])
                               for k in range(n))
    for mask in range(1, 1 << n):
        idxs = [i for i in range(n) if mask >> i & 1]
        if len(idxs) < 2:
            continue
        if not all(compat[i][j] for i in idxs for j in idxs if i != j):
            continue
        if not any(all(prefix_of(F[i], F[k]) for i in idxs) for k in range(n)):
            return False
    return True


def bounded_nonuniqueness_search():
    """Bounded exhaustive check: all unlabelled PES on n=2,3 events with all
    configurations of size <= 2; ask whether the least-cardinality proper
    poset-ACF base is non-unique up to target isomorphism."""
    out = {}
    for n in (2, 3):
        families = list(gen_size2_pes_families(n))
        fail = []
        for F in families:
            Fpes = {"events": tuple(range(n)), "configs": F}
            res = enumerate_bases(Fpes, mode="poset", proper="weak")
            if res["minimum_size"] is not None and res["minimum_iso_classes"] > 1:
                fail.append({
                    "configs": sorted(
                        [sorted(S), sorted(O)] for S, O in F),
                    "iso_classes_by_size": res["iso_classes_by_size"],
                })
        out[str(n)] = {
            "families_checked": len(families),
            "nonunique_minimum_proper_base": len(fail),
            "failures": fail[:3],
        }
    out["search_scope"] = (
        f"all unlabelled PES on n=2 ({out['2']['families_checked']} families) "
        f"and n=3 ({out['3']['families_checked']} families) events with every "
        "configuration of size <= 2; full n=3 (size 3 configs) and n=4 "
        "size<=2 searches were resource-bounded and terminated; no claim "
        "beyond the searched class.")
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    results = {}

    # W1: configuration-fibre invariance and event-fibre failure (3 -> 2)
    B_chain, P_chain, part_chain = witness_chain2()
    val_B_chain = pes_validation(B_chain)
    val_P_chain = pes_validation(P_chain)
    T_chain = acf_check(P_chain, part_chain, mode="poset", proper="weak")
    E_chain = list(P_chain["events"])
    p_chain = partition_map(part_chain)
    results["witness_chain2"] = {
        "P_valid": val_P_chain,
        "B_valid": val_B_chain,
        "acf_proper_weak": T_chain is not None,
        "target_configs": None if T_chain is None else sorted(
            [[sorted(S), sorted(O)] for S, O in T_chain["configs"]]),
        "event_fibre_sizes": event_fibre_sizes(P_chain, part_chain),
        "config_fibre_invariance": config_fibre_invariance_check(
            P_chain, T_chain, part_chain, mode="poset") if T_chain else None,
        "bases_proper_weak": enumerate_bases(P_chain, mode="poset", proper="weak"),
        "minimum_base_unique_size_2": None,
    }
    # store canonically without huge code lists
    res = results["witness_chain2"]["bases_proper_weak"]
    results["witness_chain2"]["bases_proper_weak"] = {
        "raw_by_size": res["raw_by_size"],
        "iso_classes_by_size": res["iso_classes_by_size"],
        "minimum_size": res["minimum_size"],
        "minimum_iso_classes": res["minimum_iso_classes"],
    }
    results["witness_chain2"]["minimum_base_unique_size_2"] = (
        res["minimum_size"] == 2 and res["minimum_iso_classes"] == 1)

    # W2: hub B/P/V (T7/R7) — proper ACF, counts, weak non-uniqueness of prime bases
    B_hub, P_hub, V_hub, part_hub = witness_hub()
    val_B_hub = pes_validation(B_hub)
    val_P_hub = pes_validation(P_hub)
    val_V_hub = pes_validation(V_hub)
    T_hub = acf_check(P_hub, part_hub, mode="poset", proper="weak")
    weak_P = enumerate_bases(P_hub, mode="weak")
    proper_P = enumerate_bases(P_hub, mode="poset", proper="weak")
    weak_B = enumerate_bases(B_hub, mode="weak")
    weak_V = enumerate_bases(V_hub, mode="weak")
    proper_B = enumerate_bases(B_hub, mode="poset", proper="weak")
    proper_V = enumerate_bases(V_hub, mode="poset", proper="weak")
    labels_hub = {"r0": "r", "r1": "r", "b0": "b", "b1": "b",
                  "c0": "c", "c1": "c", "e0": "e", "e1": "e"}
    tlabels_hub = {i: labels_hub[block[0]] for i, block in enumerate(part_hub)}
    hs_hub_lab = history_surjective_check(
        P_hub, T_hub, part_hub, labels_source=labels_hub,
        labels_target=tlabels_hub, with_labels=True) if T_hub else None
    hs_hub_unlab = history_surjective_check(
        P_hub, T_hub, part_hub, labels_source=labels_hub,
        labels_target=tlabels_hub, with_labels=False) if T_hub else None
    # target iso class at min sizes vs B/V codes
    def target_codes(res, mode, size):
        return res["codes_by_size"].get(str(size), [])
    B_weak_code = canonical_target_code(
        {"events": tuple(B_hub["events"]),
         "configs": frozenset(S for S, _ in B_hub["configs"])}, "weak")
    V_weak_code = canonical_target_code(
        {"events": tuple(V_hub["events"]),
         "configs": frozenset(S for S, _ in V_hub["configs"])}, "weak")
    results["witness_hub"] = {
        "B_valid": val_B_hub,
        "P_valid": val_P_hub,
        "V_valid": val_V_hub,
        "acf_proper_weak_unlabelled": T_hub is not None,
        "event_fibre_sizes": event_fibre_sizes(P_hub, part_hub),
        "cooccurrence_connected": cooccurrence_connected(P_hub),
        "history_surjective_labelled_all": all(
            v["equal"] for v in hs_hub_lab.values()) if hs_hub_lab else None,
        "history_surjective_unlabelled_all": all(
            v["equal"] for v in hs_hub_unlab.values()) if hs_hub_unlab else None,
        "config_fibre_invariance": config_fibre_invariance_check(
            P_hub, T_hub, part_hub, mode="poset") if T_hub else None,
        "P_weak_unlabelled": summary_bases(weak_P),
        "P_proper_weak_unlabelled": summary_bases(proper_P),
        "B_weak_self_bases": summary_bases(weak_B),
        "V_weak_self_bases": summary_bases(weak_V),
        "B_proper_self_bases": summary_bases(proper_B),
        "V_proper_self_bases": summary_bases(proper_V),
        "weak_iso_classes_at_size_3_equal_V": len(target_codes(weak_P, "weak", 3)) == 1,
        "weak_iso_classes_at_size_4_contains_B": B_weak_code in target_codes(weak_P, "weak", 4),
        "weak_minimum_size": weak_P["minimum_size"],
        "weak_minimum_iso_classes": weak_P["minimum_iso_classes"],
        "proper_minimum_size": proper_P["minimum_size"],
        "proper_minimum_iso_classes": proper_P["minimum_iso_classes"],
    }

    # W3: split ACF 5 -> 4, history-surjectivity failure
    B_split, P_split, part_split, labels_P, labels_B = witness_split()
    val_P_split = pes_validation(P_split)
    val_B_split = pes_validation(B_split)
    T_split = acf_check(P_split, part_split, mode="poset", proper="weak",
                        labels=labels_P, hist_labels=False)
    proper_labelled = acf_check(P_split, part_split, mode="poset",
                                proper="weak", labels=labels_P,
                                hist_labels=True, require_labels=True)
    labels_target_blocks = {i: labels_P[block[0]]
                            for i, block in enumerate(part_split)}
    hs_labelled = history_surjective_check(
        P_split, T_split, part_split, labels_source=labels_P,
        labels_target=labels_target_blocks, with_labels=True) if T_split else None
    hs_unlabelled = history_surjective_check(
        P_split, T_split, part_split, labels_source=labels_P,
        labels_target=labels_target_blocks, with_labels=False) if T_split else None
    bases_split = enumerate_bases(P_split, mode="poset", proper="weak")
    results["witness_split"] = {
        "P_valid": val_P_split,
        "B_valid": val_B_split,
        "acf_weak_proper_unlabelled": T_split is not None,
        "acf_proper_labelled": proper_labelled is not None,
        "history_surjective_labelled": {
            k: v["surjective"] for k, v in hs_labelled.items()
        } if hs_labelled else None,
        "history_surjective_unlabelled": {
            k: v["surjective"] for k, v in hs_unlabelled.items()
        } if hs_unlabelled else None,
        "history_detail_labelled": hs_labelled,
        "event_fibre_sizes": event_fibre_sizes(P_split, part_split),
        "config_fibre_invariance": config_fibre_invariance_check(
            P_split, T_split, part_split, mode="poset") if T_split else None,
        "bases_proper_weak_unlabelled": summary_bases(bases_split),
    }

    # W4: bounded exhaustive search n=2,3 (size <= 2 configurations)
    results["bounded_search"] = bounded_nonuniqueness_search()

    results["meta"] = {
        "lane": "W6-E",
        "carrier": "finite poset event structures (coherent prefix-closed families of posets)",
        "commands": ["python3 minimum_base.py"],
        "resource_bounded_incomplete": [
            "full n=3 PES search including size-3 configurations (timed out)",
            "n=4 PES search with configurations of size <= 2 (terminated by supervisor; exponential)",
        ],
        "claims_scope": "finite exact witnesses and bounded n<=3 size<=2 enumeration only",
    }

    RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print("wrote", RESULTS_PATH)
    print("chain2 ACF:", results["witness_chain2"]["acf_proper_weak"],
          "event fibres", results["witness_chain2"]["event_fibre_sizes"])
    print("hub ACF:", results["witness_hub"]["acf_proper_weak_unlabelled"],
          "weak iso", results["witness_hub"]["P_weak_unlabelled"],
          "proper iso", results["witness_hub"]["P_proper_weak_unlabelled"])
    print("split ACF:", results["witness_split"]["acf_weak_proper_unlabelled"],
          "labelled proper", results["witness_split"]["acf_proper_labelled"],
          "bases", results["witness_split"]["bases_proper_weak_unlabelled"])
    print("bounded search:", {k: (v if isinstance(v, str) else v["families_checked"])
                              for k, v in results["bounded_search"].items()})
    return results


def target_key(F):
    return F["configs"]


def summary_bases(res):
    return {
        "raw_by_size": res["raw_by_size"],
        "iso_classes_by_size": res["iso_classes_by_size"],
        "minimum_size": res["minimum_size"],
        "minimum_iso_classes": res["minimum_iso_classes"],
        "valid_partition_count": res["valid_partition_count"],
    }


if __name__ == "__main__":
    main()
