"""Fresh exact primitives for Round-5 adversarial replication (lane 8).

Derived from the definitions in ``context.md`` and ``ROUND5_BRIEF.md``:
elementary radius-one CA blocks/rings, finite boundary processes, layered
machines with time-dependent observations, exact minimum arbitrary layered
replacements, exact partition quotients, and exact coupled ring evaluation.
No other Round-5 lane module is imported.  All arithmetic is exact integer /
GF(2); no floating point is used as a certificate.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations, product
from typing import (
    Any,
    Callable,
    Dict,
    FrozenSet,
    Iterable,
    List,
    Mapping,
    Optional,
    Sequence,
    Set,
    Tuple,
)


# ---------------------------------------------------------------------------
# Basic exact helpers
# ---------------------------------------------------------------------------


def ceil_log2(n: int) -> int:
    if n <= 0:
        raise ValueError("ceil_log2 expects a positive integer")
    return (n - 1).bit_length()


def sha256_json(obj: Any) -> str:
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def set_partitions(n: int) -> Tuple[Tuple[int, ...], ...]:
    """All set partitions of ``range(n)`` as canonical restricted-growth strings."""
    if n == 0:
        return ((),)
    out: List[Tuple[int, ...]] = []

    def rec(i: int, cur: List[int], mx: int) -> None:
        if i == n:
            out.append(tuple(cur))
            return
        for c in range(mx + 2):
            cur.append(c)
            rec(i + 1, cur, max(mx, c))
            cur.pop()

    rec(1, [0], 0)
    return tuple(out)


def canonical_partition(cls: Sequence[int]) -> Tuple[int, ...]:
    remap: Dict[int, int] = {}
    out: List[int] = []
    for c in cls:
        if c not in remap:
            remap[c] = len(remap)
        out.append(remap[c])
    return tuple(out)


def partitions_of_labels(labels: Sequence[int]) -> Tuple[Tuple[int, ...], ...]:
    """All set partitions of indices that refine the given label partition."""
    parts = set_partitions(len(labels))
    return tuple(
        p
        for p in parts
        if all(
            (labels[i] == labels[j]) or (p[i] != p[j])
            for i in range(len(labels))
            for j in range(i + 1, len(labels))
        )
    )


# exact graph chromatic number + one canonical coloring (small n <= 12)


def _greedy_coloring(incomp: Sequence[int]) -> Tuple[int, List[int]]:
    n = len(incomp)
    order = sorted(range(n), key=lambda i: (-incomp[i].bit_count(), i))
    col = [-1] * n
    for v in order:
        used = {col[u] for u in range(n) if col[u] >= 0 and ((incomp[v] >> u) & 1)}
        c = 0
        while c in used:
            c += 1
        col[v] = c
    return max(col, default=-1) + 1, col


def chromatic_number(incomp: Sequence[int], max_colors: Optional[int] = None) -> int:
    n = len(incomp)
    if n == 0:
        return 0
    ub, _ = _greedy_coloring(incomp)
    best = ub if max_colors is None else min(ub, max_colors)
    order = sorted(range(n), key=lambda i: (-incomp[i].bit_count(), i))
    col = [-1] * n

    def rec(pos: int, used: int) -> bool:
        nonlocal best
        if used >= best:
            return False
        if pos == n:
            best = used
            return True
        v = order[pos]
        blocked = {col[u] for u in range(n) if col[u] >= 0 and ((incomp[v] >> u) & 1)}
        for c in range(used + 1):
            if c in blocked:
                continue
            col[v] = c
            if rec(pos + 1, max(used, c + 1)):
                col[v] = -1
                return True
            col[v] = -1
        return False

    rec(0, 0)
    return best


def enumerate_colorings(
    incomp: Sequence[int],
    max_colors: int,
    limit: int = 100000,
) -> List[Tuple[int, ...]]:
    """All proper canonical colorings using at most ``max_colors`` colours."""
    n = len(incomp)
    if n == 0:
        return [()]
    order = sorted(range(n), key=lambda i: (-incomp[i].bit_count(), i))
    col = [-1] * n
    out: List[Tuple[int, ...]] = []

    def rec(pos: int, used: int) -> None:
        if len(out) >= limit:
            return
        if pos == n:
            out.append(canonical_partition(col))
            return
        v = order[pos]
        blocked = {col[u] for u in range(n) if col[u] >= 0 and ((incomp[v] >> u) & 1)}
        for c in range(min(used + 1, max_colors)):
            if c in blocked:
                continue
            col[v] = c
            rec(pos + 1, max(used, c + 1))
            col[v] = -1

    rec(0, 0)
    # canonical colorings are with respect to vertex index, not order; dedup
    seen = set()
    uniq: List[Tuple[int, ...]] = []
    for c in out:
        if c not in seen:
            seen.add(c)
            uniq.append(c)
    return uniq


# ---------------------------------------------------------------------------
# Elementary CA (definitions from context.md)
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, centre: int, right: int) -> int:
    return (rule >> (4 * left + 2 * centre + right)) & 1


def bit(x: int, i: int) -> int:
    return (x >> i) & 1


def block_step(rule: int, w: int, x: int, b: int) -> int:
    """One block update with boundary pair b=2*L+R; bit i is cell i."""
    L = (b >> 1) & 1
    R = b & 1
    y = 0
    for i in range(w):
        l = L if i == 0 else bit(x, i - 1)
        c = bit(x, i)
        r = R if i == w - 1 else bit(x, i + 1)
        y |= rule_bit(rule, l, c, r) << i
    return y


def ring_step(rule: int, N: int, g: int) -> int:
    y = 0
    for i in range(N):
        l = bit(g, (i - 1) % N)
        c = bit(g, i)
        r = bit(g, (i + 1) % N)
        y |= rule_bit(rule, l, c, r) << i
    return y


def endpoint_pair_code(x: int, w: int) -> int:
    return (bit(x, 0) << 1) | bit(x, w - 1)


def trace_label(x: int, w: int, mode: str) -> int:
    if mode == "pair":
        return endpoint_pair_code(x, w)
    if mode == "left":
        return bit(x, 0)
    if mode == "right":
        return bit(x, w - 1)
    if mode == "parity":
        return bit(x, 0) ^ bit(x, w - 1)
    if mode == "none":
        return 0
    raise KeyError(f"unknown trace mode {mode!r}")


def final_label(x: int, w: int, mode: str) -> int:
    if mode == "full":
        return x
    if mode == "parity":
        return x.bit_count() & 1
    if mode == "site0":
        return bit(x, 0)
    if mode == "siteR":
        return bit(x, w - 1)
    if mode == "none":
        return 0
    raise KeyError(f"unknown final mode {mode!r}")


def trace_label_from_epair(epair: int, mode: str) -> int:
    left = (epair >> 1) & 1
    right = epair & 1
    if mode == "pair":
        return epair
    if mode == "left":
        return left
    if mode == "right":
        return right
    if mode == "parity":
        return left ^ right
    if mode == "none":
        return 0
    raise KeyError(f"unknown trace mode {mode!r}")


def reflect_rule(rule: int) -> int:
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for r in (0, 1):
                out |= rule_bit(rule, r, c, l) << (4 * l + 2 * c + r)
    return out


def dual_rule(rule: int) -> int:
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for r in (0, 1):
                out |= (1 ^ rule_bit(rule, 1 - l, 1 - c, 1 - r)) << (
                    4 * l + 2 * c + r
                )
    return out


# ---------------------------------------------------------------------------
# Boundary-process language generators
# ---------------------------------------------------------------------------


def alphabet_abstraction_language(
    alphabets: Sequence[Sequence[int]], h: int
) -> Set[Tuple[int, ...]]:
    """All length-h streams with per-time symbols from ``alphabets[t]``."""
    if len(alphabets) != h:
        raise ValueError("need one alphabet per time step")
    return set(product(*[tuple(a) for a in alphabets]))


def generator_language(
    trans: Callable[[int, int], int],
    emit: Callable[[int, int], int],
    init_states: Sequence[int],
    h: int,
    alphabet: Sequence[int],
) -> Set[Tuple[int, ...]]:
    """Length-h output streams of a deterministic Mealy generator.

    ``trans(q, a)`` is the next generator state; ``emit(q, a)`` is the symbol.
    """
    langs: Set[Tuple[int, ...]] = set()

    def rec(q: int, t: int, prefix: Tuple[int, ...]) -> None:
        if t == h:
            langs.add(prefix)
            return
        for a in alphabet:
            rec(trans(q, a), t + 1, prefix + (int(emit(q, a)),))

    for q in init_states:
        rec(q, 0, ())
    return langs


def per_time_alphabets(language: Iterable[Sequence[int]], h: int) -> Tuple[FrozenSet[int], ...]:
    out = [set() for _ in range(h)]
    for stream in language:
        if len(stream) != h:
            raise ValueError("stream length mismatch")
        for t, a in enumerate(stream):
            out[t].add(int(a))
    return tuple(frozenset(s) for s in out)


# ---------------------------------------------------------------------------
# Layered response histories and exact arbitrary replacement minimisation
# ---------------------------------------------------------------------------


def collect_histories(
    S0: Sequence[int],
    delta: Callable[[int, int], int],
    language: Iterable[Tuple[int, ...]],
    h: int,
) -> Dict[str, Any]:
    """Enumerate exercised histories of a layered region on a stream language.

    A history is ``(s0, prefix_tuple)``; its state is the region state reached
    after ``prefix``.  Only prefixes of streams actually in ``language`` are
    included.  This is the exact don't-care domain of a layered replacement:
    unexercised ``(class, input)`` pairs impose no constraint.
    """
    lang = sorted({tuple(int(a) for a in s) for s in language})
    for s in lang:
        if len(s) != h:
            raise ValueError("stream length mismatch")
    prefixes_by_depth: List[Set[Tuple[int, ...]]] = [set() for _ in range(h + 1)]
    prefixes_by_depth[0].add(())
    for s in lang:
        for t in range(h + 1):
            prefixes_by_depth[t].add(s[:t])
    # only keep prefixes extendable to full streams (all are, by construction)
    nodes: List[Dict[Tuple[int, Tuple[int, ...]], int]] = []
    for t in range(h + 1):
        layer: Dict[Tuple[int, Tuple[int, ...]], int] = {}
        for s0 in S0:
            for pref in prefixes_by_depth[t]:
                state = int(s0)
                for a in pref:
                    state = int(delta(state, a))
                layer[(int(s0), pref)] = state
        nodes.append(layer)
    possible_next: List[Dict[Tuple[int, ...], List[int]]] = []
    for t in range(h):
        pn: Dict[Tuple[int, ...], List[int]] = defaultdict(list)
        for pref2 in prefixes_by_depth[t + 1]:
            pref = pref2[:t]
            pn[pref].append(pref2[t])
        possible_next.append({k: sorted(set(v)) for k, v in pn.items()})
    children: List[Dict[Tuple[int, Tuple[int, ...]], Dict[int, Tuple[int, Tuple[int, ...]]]]] = []
    for t in range(h):
        ch: Dict[Tuple[int, Tuple[int, ...]], Dict[int, Tuple[int, Tuple[int, ...]]]] = defaultdict(dict)
        for s0, pref in nodes[t]:
            for a in possible_next[t].get(pref, []):
                nxt = pref + (a,)
                if (s0, nxt) in nodes[t + 1]:
                    ch[(s0, pref)][a] = (s0, nxt)
        children.append(dict(ch))
    return {
        "language": set(lang),
        "prefixes_by_depth": prefixes_by_depth,
        "nodes": nodes,
        "children": children,
    }


def _incompatibility_masks_from_pairs(n: int, pairs: Iterable[Tuple[int, int]]) -> List[int]:
    masks = [0] * n
    for i, j in pairs:
        if i != j:
            masks[i] |= 1 << j
            masks[j] |= 1 << i
    return masks


def min_layered_open_exact(
    S0: Sequence[int],
    delta: Callable[[int, int], int],
    language: Iterable[Tuple[int, ...]],
    obs_layers: Sequence[Callable[[int], int]],
    h: int,
    *,
    max_colorings: int = 200000,
) -> Dict[str, Any]:
    """Exact minimum arbitrary layered replacement for an open-loop language.

    Valid for h=1 and h=2 (raises for larger h).  Returns Pareto-optimal
    state-count profiles ``(k_0,...,k_h)`` and explicit colourings.
    A layered replacement may split occurrences of the same region state and
    merge histories with disjoint allowed continuations (don't-cares).
    """
    if len(obs_layers) != h + 1:
        raise ValueError("need h+1 observation functions")
    hist = collect_histories(S0, delta, language, h)
    nodes = hist["nodes"]
    children = hist["children"]
    labels: List[Dict[Tuple[int, Tuple[int, ...]], int]] = []
    for t in range(h + 1):
        labels.append({k: int(obs_layers[t](v)) for k, v in nodes[t].items()})
    if h == 0:
        return {
            "profiles": [(len(set(labels[0].values())),)],
            "best": {"profile": (len(set(labels[0].values())),), "max_states": len(set(labels[0].values()))},
            "histories": hist,
        }
    if h == 1:
        n0k = sorted(nodes[0])
        idx0 = {k: i for i, k in enumerate(n0k)}
        final_classes: Dict[int, int] = {}
        for k, lab in sorted(labels[1].items()):
            if lab not in final_classes:
                final_classes[lab] = len(final_classes)
        k1 = len(final_classes)
        pairs = []
        for i, k in enumerate(n0k):
            for j in range(i + 1, len(n0k)):
                k2 = n0k[j]
                bad = labels[0][k] != labels[0][k2]
                if not bad:
                    c1 = children[0].get(k, {})
                    c2 = children[0].get(k2, {})
                    for a in set(c1) & set(c2):
                        if labels[1][c1[a]] != labels[1][c2[a]]:
                            bad = True
                            break
                if bad:
                    pairs.append((i, j))
        masks = _incompatibility_masks_from_pairs(len(n0k), pairs)
        k0 = chromatic_number(masks)
        col = _greedy_coloring(masks)[1] if n0k else []
        # refine greedy to exact k0 with a canonical coloring
        for cand in enumerate_colorings(masks, k0):
            if len(set(cand)) == k0:
                col = list(cand)
                break
        profile = (k0, k1)
        return {
            "profiles": [profile],
            "best": {
                "profile": profile,
                "max_states": max(profile),
                "persistent_bits": ceil_log2(max(profile)),
                "layer0_coloring": {k: col[i] for i, k in enumerate(n0k)},
            },
            "final_classes": final_classes,
            "histories": hist,
        }
    if h == 2:
        # depth 2: final classes by observation label
        final_classes: Dict[int, int] = {}
        for k, lab in sorted(labels[2].items()):
            if lab not in final_classes:
                final_classes[lab] = len(final_classes)
        k2 = len(final_classes)
        # depth 1 compatibility
        n1k = sorted(nodes[1])
        idx1 = {k: i for i, k in enumerate(n1k)}
        pairs1 = []
        for i, k in enumerate(n1k):
            for j in range(i + 1, len(n1k)):
                k2n = n1k[j]
                bad = labels[1][k] != labels[1][k2n]
                if not bad:
                    c1 = children[1].get(k, {})
                    c2 = children[1].get(k2n, {})
                    for a in set(c1) & set(c2):
                        if labels[2][c1[a]] != labels[2][c2[a]]:
                            bad = True
                            break
                if bad:
                    pairs1.append((i, j))
        masks1 = _incompatibility_masks_from_pairs(len(n1k), pairs1)
        k1_min = chromatic_number(masks1)
        # enumerate valid depth1 colorings with k1 up to a safe bound:
        # a larger k1 can only increase max(k0,k1), but may allow smaller k0
        # via a different partition structure; explore up to min(n1, current best).
        n0k = sorted(nodes[0])
        idx0 = {k: i for i, k in enumerate(n0k)}
        best_by_profile: Dict[Tuple[int, int, int], Tuple[Tuple[int, ...], Dict]] = {}
        cap = len(n1k)
        all_cols = enumerate_colorings(masks1, cap, limit=max_colorings)
        truncated = len(all_cols) >= max_colorings
        for col1 in all_cols:
            k1 = len(set(col1))
            c1map = {n1k[i]: col1[i] for i in range(len(n1k))}
            pairs0 = []
            for i, k in enumerate(n0k):
                for j in range(i + 1, len(n0k)):
                    k2n = n0k[j]
                    bad = labels[0][k] != labels[0][k2n]
                    if not bad:
                        c1 = children[0].get(k, {})
                        c2 = children[0].get(k2n, {})
                        for a in set(c1) & set(c2):
                            if c1map[c1[a]] != c1map[c2[a]]:
                                bad = True
                                break
                    if bad:
                        pairs0.append((i, j))
            masks0 = _incompatibility_masks_from_pairs(len(n0k), pairs0)
            k0 = chromatic_number(masks0)
            profile = (k0, k1, k2)
            if profile not in best_by_profile:
                best_by_profile[profile] = (col1, c1map)
        profiles = sorted(best_by_profile)
        best_profile = min(profiles, key=lambda p: (max(p), ceil_log2(max(p)), sum(p), p))
        col1, c1map = best_by_profile[best_profile]
        max_states = max(best_profile)
        return {
            "profiles": profiles,
            "truncated": truncated,
            "best": {
                "profile": best_profile,
                "max_states": max_states,
                "persistent_bits": ceil_log2(max_states),
                "layer1_coloring": {k: col1[i] for i, k in enumerate(n1k)},
                "final_classes": final_classes,
            },
            "final_classes": final_classes,
            "histories": hist,
        }
    raise NotImplementedError("exact open-loop solver implemented only for h<=2")


# ---------------------------------------------------------------------------
# Layered region and observed behavior on a stream language
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class LayeredRegion:
    w: int
    rule: int
    h: int
    initial_states: Tuple[int, ...]
    trace_modes: Tuple[str, ...]
    final_mode: str

    def delta(self, x: int, a: int) -> int:
        return block_step(self.rule, self.w, x, a)

    def obs_layers(self) -> List[Callable[[int], int]]:
        fns: List[Callable[[int], int]] = []
        for t in range(self.h):
            mode = self.trace_modes[t]
            fns.append(lambda x, m=mode: trace_label(x, self.w, m))
        fm = self.final_mode
        fns.append(lambda x, m=fm: final_label(x, self.w, m))
        return fns

    def response_on_language(self, language: Iterable[Tuple[int, ...]]) -> Dict[int, Dict[Tuple[int, ...], Tuple[int, ...]]]:
        """For each initial state, mapping stream -> full observation tuple."""
        out: Dict[int, Dict[Tuple[int, ...], Tuple[int, ...]]] = {}
        obs = self.obs_layers()
        for s0 in self.initial_states:
            rows: Dict[Tuple[int, ...], Tuple[int, ...]] = {}
            for stream in language:
                x = int(s0)
                seq: List[int] = []
                for t, a in enumerate(stream):
                    seq.append(int(obs[t](x)))
                    x = self.delta(x, int(a))
                seq.append(int(obs[self.h](x)))
                rows[tuple(int(a) for a in stream)] = tuple(seq)
            out[int(s0)] = rows
        return out


def response_trees_equal(
    region: LayeredRegion, language: Iterable[Tuple[int, ...]]
) -> bool:
    """True iff all initial states have identical response functions."""
    resp = region.response_on_language(language)
    vals = list(resp.values())
    return all(v == vals[0] for v in vals[1:])


# ---------------------------------------------------------------------------
# Exact layered partition quotient (arbitrary partition, don't-care inputs)
# ---------------------------------------------------------------------------


def trajectories_from_language(
    region: LayeredRegion, language: Iterable[Tuple[int, ...]]
) -> List[Tuple[Tuple[int, ...], Tuple[int, ...]]]:
    """List of (state path length h+1, input stream) for all initial states."""
    trajs: List[Tuple[Tuple[int, ...], Tuple[int, ...]]] = []
    for s0 in region.initial_states:
        for stream in language:
            x = int(s0)
            states = [x]
            for a in stream:
                x = region.delta(x, int(a))
                states.append(x)
            trajs.append((tuple(states), tuple(int(a) for a in stream)))
    return trajs


def exact_quotient_profile(
    region: LayeredRegion,
    trajectories: Sequence[Tuple[Tuple[int, ...], Tuple[int, ...]]],
) -> Dict[str, Any]:
    """Exact minimum-state profile of layered partition quotients of R.

    A layered quotient P_t maps reachable states at layer t to classes with
    constant observation and deterministic transition tables on every
    exercised (class, input) pair.  For partial state-dependent input
    availability, minimal partitions are not unique and not given by simple
    back-refinement; this function runs an exact dynamic program over all
    partitions refining the observation labels at each layer (state count
    <= 6 recommended; Bell(6)=203).
    """
    h = region.h
    obs = region.obs_layers()
    layer_states: List[List[int]] = []
    layer_labels: List[Dict[int, int]] = []
    # exercised transitions per layer: map (s, a) -> set of successors
    trans: List[Dict[Tuple[int, int], Set[int]]] = [defaultdict(set) for _ in range(h)]
    for states, inputs in trajectories:
        for t in range(h + 1):
            if t >= len(layer_states):
                layer_states.append([])
            if states[t] not in layer_states[t]:
                layer_states[t].append(states[t])
        for t in range(h):
            trans[t][(states[t], int(inputs[t]))].add(states[t + 1])
    for t in range(h + 1):
        layer_states[t] = sorted(layer_states[t])
        layer_labels.append({s: int(obs[t](s)) for s in layer_states[t]})

    # candidate partitions per layer refining labels
    cand_parts: List[List[Tuple[Tuple[int, ...], Dict[int, int], int]]] = []
    for t in range(h + 1):
        states = layer_states[t]
        labels = [layer_labels[t][s] for s in states]
        parts = partitions_of_labels(labels)
        lst = []
        for p in parts:
            k = max(p) + 1
            mapping = {states[i]: p[i] for i in range(len(states))}
            lst.append((p, mapping, k))
        cand_parts.append(lst)

    # DP forward/backward: feasible[t][part_index] = Pareto set of profiles
    # from layer t..h given that P_t is chosen, represented as list of tuples
    # with next part index chosen.
    # We compute backward: for each candidate partition at t, find all valid
    # next partitions and combine.
    valid_next: List[List[List[int]]] = [[] for _ in range(h)]
    for t in range(h):
        for pi, (p, mp, k) in enumerate(cand_parts[t]):
            nxts: List[int] = []
            for qi, (q, mq, kq) in enumerate(cand_parts[t + 1]):
                ok = True
                for (s, a), succs in trans[t].items():
                    if s not in mp:
                        continue
                    for s2, a2 in trans[t]:
                        if a2 != a or s2 not in mp:
                            continue
                        if mp[s] != mp[s2]:
                            continue
                        # same input a exercised by s and s2
                        for su in succs:
                            for su2 in trans[t][(s2, a)]:
                                if mq.get(su) != mq.get(su2):
                                    ok = False
                                    break
                            if not ok:
                                break
                        if not ok:
                            break
                    if not ok:
                        break
                if ok:
                    nxts.append(qi)
            valid_next[t].append(nxts)

    # DP profiles: map (t, pi) -> list of (profile_tuple, choices)
    memo: Dict[Tuple[int, int], Optional[List[Tuple[Tuple[int, ...], Tuple[int, ...]]]]] = {}

    def dp(t: int, pi: int) -> Optional[List[Tuple[Tuple[int, ...], Tuple[int, ...]]]]:
        key = (t, pi)
        if key in memo:
            return memo[key]
        k = cand_parts[t][pi][2]
        if t == h:
            res = [((k,), (pi,))]
            memo[key] = res
            return res
        out: Dict[Tuple[int, ...], Tuple[int, ...]] = {}
        for qi in valid_next[t][pi]:
            sub = dp(t + 1, qi)
            if sub is None:
                continue
            for prof, choices in sub:
                full = (k,) + prof
                if full not in out:
                    out[full] = (pi,) + choices
        if not out:
            memo[key] = None
            return None
        res = sorted(out.items(), key=lambda kv: (max(kv[0]), sum(kv[0]), kv[0]))
        memo[key] = res
        return res

    all_profiles: Dict[Tuple[int, ...], Tuple[int, ...]] = {}
    for pi in range(len(cand_parts[0])):
        sub = dp(0, pi)
        if not sub:
            continue
        for prof, choices in sub:
            if prof not in all_profiles:
                all_profiles[prof] = choices
    if not all_profiles:
        raise ValueError("no admissible quotient")
    profiles = sorted(all_profiles, key=lambda p: (max(p), sum(p), p))
    best = min(profiles, key=lambda p: (max(p), ceil_log2(max(p)), sum(p), p))
    return {
        "profiles": profiles,
        "best_profile": best,
        "max_states": max(best),
        "persistent_bits": ceil_log2(max(best)),
        "choices": all_profiles[best],
        "layer_states": layer_states,
        "layer_labels": layer_labels,
        "candidate_partition_counts": [len(c) for c in cand_parts],
    }


# ---------------------------------------------------------------------------
# Coupled ring model and exact verifier
# ---------------------------------------------------------------------------


def ring_block_positions(N: int, w: int, pos: int) -> List[int]:
    return [((pos + i) % N) for i in range(w)]


def extract_positions(g: int, positions: Sequence[int]) -> int:
    x = 0
    for i, p in enumerate(positions):
        x |= bit(g, p) << i
    return x


def ring_initial_globals(N: int, initial_mode: str = "all") -> List[int]:
    if initial_mode == "all":
        return list(range(1 << N))
    if initial_mode == "zero":
        return [0]
    raise KeyError(initial_mode)


def simulate_ring_region(
    rule: int,
    w: int,
    h: int,
    N: int,
    pos: int,
    trace_modes: Sequence[str],
    final_mode: str,
    initial_mode: str = "all",
    exterior_rule: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """Exact joint R x E rollouts for a homogeneous (or exterior-rule) ring."""
    block_pos = ring_block_positions(N, w, pos)
    ext_pos = [c for c in range(N) if c not in set(block_pos)]
    rows = []
    for g0 in ring_initial_globals(N, initial_mode):
        g = g0
        block_states: List[int] = []
        inputs: List[int] = []
        observations: List[int] = []
        for t in range(h + 1):
            x = extract_positions(g, block_pos)
            block_states.append(x)
            if t < h:
                observations.append(trace_label(x, w, trace_modes[t]))
                L = bit(g, (pos - 1) % N)
                R = bit(g, (pos + w) % N)
                inputs.append((L << 1) | R)
                # next global state: block cells use block rule, exterior cells
                # use exterior_rule (default same rule)
                ng = 0
                for c in range(N):
                    rule_c = rule if c in set(block_pos) else (
                        rule if exterior_rule is None else exterior_rule
                    )
                    l = bit(g, (c - 1) % N)
                    cc = bit(g, c)
                    r = bit(g, (c + 1) % N)
                    ng |= rule_bit(rule_c, l, cc, r) << c
                g = ng
            else:
                observations.append(final_label(x, w, final_mode))
        rows.append(
            {
                "initial_global": g0,
                "initial_block": block_states[0],
                "block_states": block_states,
                "inputs": inputs,
                "observations": observations,
                "exterior_initial": [bit(g0, c) for c in ext_pos],
            }
        )
    return rows


def coupled_inputs_from_rows(rows: Sequence[Dict[str, Any]], h: int) -> Tuple[
    Set[Tuple[int, ...]], Tuple[FrozenSet[int], ...]
]:
    language = {tuple(r["inputs"][:h]) for r in rows}
    return language, per_time_alphabets(language, h)


def exterior_update(
    rule: int,
    w: int,
    N: int,
    pos: int,
    ext_state: int,
    epair: int,
) -> int:
    """Update exterior cells using a block endpoint interface output."""
    block_pos = ring_block_positions(N, w, pos)
    bset = set(block_pos)
    ext_pos = [c for c in range(N) if c not in bset]
    ge = ext_state
    left_out = (epair >> 1) & 1
    right_out = epair & 1
    p_left = block_pos[0]
    p_right = block_pos[-1]
    if left_out:
        ge |= 1 << p_left
    else:
        ge &= ~(1 << p_left)
    if right_out:
        ge |= 1 << p_right
    else:
        ge &= ~(1 << p_right)
    for p in block_pos[1:-1]:
        ge &= ~(1 << p)
    ng = 0
    for c in ext_pos:
        l = bit(ge, (c - 1) % N)
        cc = bit(ge, c)
        r = bit(ge, (c + 1) % N)
        ng |= rule_bit(rule, l, cc, r) << c
    return ng


def verify_coupled_ring_replacement(
    rule: int,
    w: int,
    h: int,
    N: int,
    pos: int,
    repl: Mapping[str, Any],
    trace_modes: Sequence[str],
    final_mode: str,
    initial_mode: str = "all",
) -> Dict[str, Any]:
    """Exact coupled rollout verification of a layered replacement.

    ``repl`` has ``initial_map`` (block initial state -> replacement state),
    per-layer ``transition_table`` maps ``(u, boundary_pair) -> u'``,
    ``trace_class_labels`` (per-layer state -> observed trace label),
    ``final_class_labels`` (state -> final observation), and
    ``interface_outputs`` (per-layer state -> endpoint pair emitted).
    The replacement drives the exterior with its own interface outputs.
    Validity requires exact equality of the observed tuple for every declared
    initial global configuration (all exterior states when initial_mode=all).
    """
    block_pos = ring_block_positions(N, w, pos)
    ext_pos = [c for c in range(N) if c not in set(block_pos)]
    ext_mask = 0
    for c in ext_pos:
        ext_mask |= 1 << c
    region_rows = simulate_ring_region(
        rule, w, h, N, pos, trace_modes, final_mode, initial_mode=initial_mode
    )
    errors: List[str] = []
    rollouts: List[Dict[str, Any]] = []
    for rrow in region_rows:
        g0 = rrow["initial_global"]
        x0 = rrow["initial_block"]
        u = repl["initial_map"].get(x0)
        if u is None:
            errors.append(f"g0={g0}: initial block state {x0} unmapped")
            continue
        ext = g0 & ext_mask
        us: List[int] = []
        eps: List[int] = []
        a_hist: List[int] = []
        obs: List[int] = []
        for t in range(h + 1):
            us.append(int(u))
            if t < h:
                ep = repl["interface_outputs"][t].get(u)
                if ep is None:
                    errors.append(f"g0={g0} t={t}: missing interface for u={u}")
                    break
                if w == 1 and ((ep >> 1) & 1) != (ep & 1):
                    errors.append(f"g0={g0} t={t}: invalid w=1 endpoint {ep}")
                lab_from_ep = trace_label_from_epair(int(ep), trace_modes[t])
                lab_decl = repl["trace_class_labels"][t].get(u)
                if lab_from_ep != lab_decl:
                    errors.append(
                        f"g0={g0} t={t}: interface {ep} trace {lab_from_ep} != declared {lab_decl}"
                    )
                eps.append(int(ep))
                obs.append(int(lab_from_ep))
                L = bit(ext, (pos - 1) % N)
                R = bit(ext, (pos + w) % N)
                a = (L << 1) | R
                a_hist.append(a)
                key = (int(u), a)
                if key not in repl["transition_table"][t]:
                    errors.append(f"g0={g0} t={t}: missing coupled transition {key}")
                    break
                u = repl["transition_table"][t][key]
                ext = exterior_update(rule, w, N, pos, ext, int(ep))
            else:
                got = repl["final_class_labels"].get(u)
                obs.append(got)
        if list(obs) != list(rrow["observations"]):
            errors.append(
                f"g0={g0}: obs {obs} != region {rrow['observations']}"
            )
        rollouts.append(
            {
                "initial_global": g0,
                "initial_block": x0,
                "region_block_states": rrow["block_states"],
                "region_inputs": rrow["inputs"],
                "region_observations": rrow["observations"],
                "replacement_states": us,
                "interface_outputs": eps,
                "coupled_inputs": a_hist,
                "replacement_observations": obs,
            }
        )
    return {
        "ok": not errors,
        "errors": errors[:20],
        "error_count": len(errors),
        "initial_global_count": len(region_rows),
        "rollouts": rollouts,
    }


# ---------------------------------------------------------------------------
# Small exact table/program accounting helpers (used by amortized and
# hierarchy audits; kept convention-explicit)
# ---------------------------------------------------------------------------


def table_bits_transition(states: int, inputs: int, bits_per_state: int) -> int:
    """Flat transition table bits: states*inputs entries * bits_per_state."""
    return states * inputs * bits_per_state


def decision_tree_size(table: Mapping[int, int], nvars: int) -> Dict[str, Any]:
    """Exact minimum full/shared binary decision tree for a small Boolean
    multi-output table (truth table over nvars inputs) under all variable
    orders, counting internal decision nodes and leaf bits (output bits).

    The table is interpreted as a function of the nvars input bits (state +
    boundary bits, bit-packed) to a ``out_bits``-bit output.  This is an
    exact structural cost only for the declared decision-tree convention.
    """
    keys = sorted(table)
    if not keys:
        return {"nodes": 0, "leaves": 0, "out_bits": 0, "orders": 0, "min_order": []}
    max_key = max(keys)
    out_bits = max(1, max(table.values()).bit_length())
    best: Optional[Tuple[int, int, Tuple[int, ...]]] = None

    def build(vars_left: Tuple[int, ...], fixed_key: int) -> Dict[str, Any]:
        # returns {"nodes", "leaves", "out_bits", "consistent_value"}
        # evaluate possible outputs consistent with fixed bits
        cand = [
            k
            for k in keys
            if all(((k >> v) & 1) == ((fixed_key >> v) & 1) for v in range(nvars) if v not in vars_left)
        ]
        if not cand:
            return {"nodes": 0, "leaves": 0, "out_bits": 0, "value": None}
        vals = {table[k] for k in cand}
        if len(vals) == 1:
            return {"nodes": 0, "leaves": 1, "out_bits": out_bits, "value": next(iter(vals))}
        if not vars_left:
            raise ValueError("inconsistent table")
        v = vars_left[0]
        left = build(vars_left[1:], fixed_key & ~(1 << v))
        right = build(vars_left[1:], fixed_key | (1 << v))
        return {
            "nodes": 1 + left["nodes"] + right["nodes"],
            "leaves": left["leaves"] + right["leaves"],
            "out_bits": out_bits,
            "value": None,
        }

    from itertools import permutations

    for order in permutations(range(nvars)):
        r = build(order, 0)
        cost = (r["nodes"], r["leaves"])
        if best is None or cost < (best[0], best[1]):
            best = (r["nodes"], r["leaves"], order)
    assert best is not None
    return {
        "nodes": best[0],
        "leaves": best[1],
        "out_bits": out_bits,
        "min_order": list(best[2]),
        "total_bits_one_convention": best[0] * 2 + best[1] * out_bits,
    }
