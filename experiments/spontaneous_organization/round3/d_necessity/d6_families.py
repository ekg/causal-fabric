#!/usr/bin/env python3
"""Infinite families and exhaustive classes for Round 3 D6.

Families (all exact finite one-site-write worlds):

* single-guard binary monotone guarded-repair (MGR) worlds, from D3;
* directed-cycle minimal cores Cyc_r;
* the two-mode ternary family Mode(k; gen_modes, rep_modes): sites a,b plus
  extension sites v_1..v_k; each extension site has a generation mode
  (chain/flat) and a repair mode (chain/flat/none).  Chain/flat refers to
  whether the event reads the immediate predecessor v_{i-1} (a for i=1) or
  reads the core site a.  Generation events write 0 -> 1; repair events write
  2 -> 1; single-site damage writes 1 -> 2.
"""
from __future__ import annotations

from typing import List, Optional, Sequence

from d6_model import Event, World


# ---------------------------------------------------------------------------
# Binary monotone guarded-repair (MGR) worlds
# ---------------------------------------------------------------------------

def mgr_world(n: int, guard_masks: Sequence[int], name: Optional[str] = None) -> World:
    """Binary MGR world: one event r_v per site, guard mask P(v)."""
    if len(guard_masks) != n:
        raise ValueError("need one guard mask per site")
    events: List[Event] = []
    for v in range(n):
        guards = tuple(u for u in range(n) if (guard_masks[v] >> u) & 1)
        if v in guards:
            raise ValueError("guard must exclude write site")
        fp = tuple(sorted(set(guards) | {v}))
        wpos = fp.index(v)
        gpos = tuple(fp.index(u) for u in guards)

        def rule(vals, wpos=wpos, gpos=gpos):
            if vals[wpos] != 0:
                return None
            if all(vals[k] == 1 for k in gpos):
                return 1
            return None

        events.append(Event(f"r_{v}", fp, v, rule))
    return World(
        name or f"MGR_{guard_masks}",
        n,
        2,
        events,
        damage_value=0,
        x0=(0,) * n,
    )


def decode_mgr_masks(n: int, code: int) -> List[int]:
    """Decode code in [0, (2^{n-1})^n) into n guard masks."""
    options = 1 << (n - 1)
    masks = []
    t = code
    for v in range(n):
        raw = t % options
        t //= options
        mask = 0
        bit = 0
        for u in range(n):
            if u == v:
                continue
            if (raw >> bit) & 1:
                mask |= 1 << u
            bit += 1
        masks.append(mask)
    return masks


def mgr_from_code(n: int, code: int) -> World:
    """Decode code in [0, (2^{n-1})^n) into an n-site single-guard MGR world."""
    masks = decode_mgr_masks(n, code)
    return mgr_world(n, masks, name=f"MGR_n{n}_{code}")


def mgr_source_sccs(n: int, guard_masks: Sequence[int]) -> List[List[int]]:
    """Source SCCs of the guard digraph u -> v for u in P(v)."""
    return mgr_source_scc_members(n, guard_masks)


def _sccs(nodes: Sequence[int], edges: Sequence[tuple]) -> tuple:
    """Tarjan SCCs and condensation; returns (components, dag_edges)."""
    nodes = sorted(nodes)
    adj = {v: [] for v in nodes}
    for u, v in edges:
        if u != v and u in adj and v in adj and v not in adj[u]:
            adj[u].append(v)
    index = 0
    stack = []
    onstack = set()
    indices = {}
    low = {}
    comps = []
    for root in nodes:
        if root in indices:
            continue
        work = [(root, 0)]
        while work:
            v, i = work[-1]
            if i == 0:
                indices[v] = low[v] = index
                index += 1
                stack.append(v)
                onstack.add(v)
            if i < len(adj[v]):
                w = adj[v][i]
                work[-1] = (v, i + 1)
                if w not in indices:
                    work.append((w, 0))
                elif w in onstack:
                    low[v] = min(low[v], indices[w])
            else:
                work.pop()
                if work:
                    parent = work[-1][0]
                    low[parent] = min(low[parent], low[v])
                if low[v] == indices[v]:
                    members = []
                    while True:
                        w = stack.pop()
                        onstack.remove(w)
                        members.append(w)
                        if w == v:
                            break
                    comps.append(sorted(members))
    comp_of = {}
    for cid, members in enumerate(comps):
        for v in members:
            comp_of[v] = cid
    dag_edges = set()
    indeg = [0] * len(comps)
    for u in nodes:
        for v in adj[u]:
            a, b = comp_of[u], comp_of[v]
            if a != b and (a, b) not in dag_edges:
                dag_edges.add((a, b))
                indeg[b] += 1
    return comps, sorted(dag_edges), indeg


def mgr_source_scc_members(n: int, guard_masks: Sequence[int]) -> List[List[int]]:
    edges = []
    for v in range(n):
        for u in range(n):
            if (guard_masks[v] >> u) & 1:
                edges.append((u, v))
    comps, _, indeg = _sccs(list(range(n)), edges)
    return [c for i, c in enumerate(comps) if indeg[i] == 0]


def mgr_condensation_height(n: int, guard_masks: Sequence[int], mask: Optional[int] = None) -> int:
    if mask is None:
        mask = (1 << n) - 1
    nodes = [v for v in range(n) if (mask >> v) & 1]
    edges = []
    for v in nodes:
        for u in nodes:
            if (guard_masks[v] >> u) & 1:
                edges.append((u, v))
    from d6_model import condensation_height

    return condensation_height(nodes, edges)[0]


def d3_binary_chain(k: int) -> World:
    """D3 catalyst chain C_k in the binary MGR model (core 0,1)."""
    guards = [0] * (k + 2)
    guards[0] = 1 << 1  # c0 repaired from c1
    guards[1] = 1 << 0  # c1 repaired from c0
    for i in range(1, k + 1):
        site = i + 1
        pred = 0 if i == 1 else i
        guards[site] = 1 << pred
    return mgr_world(k + 2, guards, name=f"D3_C_{k}")


def d3_binary_fork(k: int) -> World:
    """D3 flat fork F_k in the binary MGR model (core 0,1)."""
    guards = [0] * (k + 2)
    guards[0] = 1 << 1
    guards[1] = 1 << 0
    for i in range(1, k + 1):
        guards[i + 1] = 1 << 0
    return mgr_world(k + 2, guards, name=f"D3_F_{k}")


def cycle_core_world(r: int) -> World:
    """r-site directed repair cycle: P(v) = {v-1 mod r}; a minimal RC core."""
    if r < 2:
        raise ValueError("cycle length must be >=2")
    guards = [0] * r
    for v in range(r):
        guards[v] = 1 << ((v - 1) % r)
    return mgr_world(r, guards, name=f"Cyc_{r}")


# ---------------------------------------------------------------------------
# Ternary two-mode family
# ---------------------------------------------------------------------------

def _event_from_rule(name: str, footprint: Sequence[int], write: int, rule) -> Event:
    return Event(name, tuple(footprint), write, rule)


def ternary_mode_world(
    k: int,
    gen_modes: Sequence[str],
    rep_modes: Sequence[str],
    name: Optional[str] = None,
) -> World:
    """Two-mode ternary world on sites {a=0,b=1,v_1=2,...,v_k=k+1}.

    gen_modes[i-1] and rep_modes[i-1] are each in {"chain","flat"} (plus
    "none" for rep_modes), for extension site v_i (i=1..k).  Core sites a,b
    have mutual 2 -> 1 repair events.  Origin x0 has a=b=1 and extensions 0.
    """
    if k < 0 or len(gen_modes) != k or len(rep_modes) != k:
        raise ValueError("mode lists must have length k")
    for m in gen_modes:
        if m not in ("chain", "flat"):
            raise ValueError("generation mode must be chain or flat")
    for m in rep_modes:
        if m not in ("chain", "flat", "none"):
            raise ValueError("repair mode must be chain, flat or none")

    events: List[Event] = []

    def core_rule_a(vals):
        a, b = vals
        return 1 if (a == 2 and b == 1) else None

    def core_rule_b(vals):
        a, b = vals
        return 1 if (b == 2 and a == 1) else None

    events.append(_event_from_rule("repair_a", (0, 1), 0, core_rule_a))
    events.append(_event_from_rule("repair_b", (0, 1), 1, core_rule_b))

    for i in range(1, k + 1):
        site = i + 1
        pred = 0 if i == 1 else i  # v_1 reads a; v_i (i>=2) reads v_{i-1}
        if gen_modes[i - 1] == "chain":
            source = pred
        else:
            source = 0
        fp = (source, site)

        def gen_rule(vals):
            src, target = vals
            return 1 if (target == 0 and src == 1) else None

        events.append(_event_from_rule(f"gen_v{i}", fp, site, gen_rule))

        if rep_modes[i - 1] == "chain":
            rsource = pred
        elif rep_modes[i - 1] == "flat":
            rsource = 0
        else:
            rsource = None
        if rsource is not None:
            rfp = (rsource, site)

            def rep_rule(vals):
                src, target = vals
                return 1 if (target == 2 and src == 1) else None

            events.append(_event_from_rule(f"rep_v{i}", rfp, site, rep_rule))

    n = k + 2
    x0 = (1, 1) + (0,) * k
    return World(
        name or f"Mode_k{k}_{''.join(gen_modes)}_{''.join(rep_modes)}",
        n,
        3,
        events,
        damage_value=2,
        x0=x0,
    )


def cc_world(k: int) -> World:
    return ternary_mode_world(k, ["chain"] * k, ["chain"] * k, name=f"CC_{k}")


def ff_world(k: int) -> World:
    return ternary_mode_world(k, ["flat"] * k, ["flat"] * k, name=f"FF_{k}")


def cf_world(k: int) -> World:
    """Chain generation, flat repair: MD=1, SED=k (k>=2)."""
    return ternary_mode_world(k, ["chain"] * k, ["flat"] * k, name=f"CF_{k}")


def fc_world(k: int) -> World:
    """Flat generation, chain repair: MD=k, SED=1 (k>=2)."""
    return ternary_mode_world(k, ["flat"] * k, ["chain"] * k, name=f"FC_{k}")


def no_repair_chain_world(k: int) -> World:
    """Chain generation from supplied core; no extension repair (RC fails)."""
    return ternary_mode_world(
        k, ["chain"] * k, ["none"] * k, name=f"NR_{k}"
    )


def core_pair_world() -> World:
    return ternary_mode_world(0, [], [], name="Core_pair")


# ---------------------------------------------------------------------------
# Exact formulas for the two-mode family
# ---------------------------------------------------------------------------

def formula_md(k: int, rep_modes: Sequence[str]) -> Optional[int]:
    """MD(full) for Mode(k; gen_modes, rep_modes), or None if RC fails."""
    if len(rep_modes) != k:
        raise ValueError("length mismatch")
    if k == 0:
        return 0
    if any(m == "none" for m in rep_modes):
        return None
    depth = 1
    best = 1
    for i in range(2, k + 1):
        if rep_modes[i - 1] == "chain":
            depth += 1
        else:
            depth = 1
        best = max(best, depth)
    return best


def formula_sed(k: int, gen_modes: Sequence[str]) -> int:
    """SED(full; x0 core active) for any generation modes, k>=0."""
    if len(gen_modes) != k:
        raise ValueError("length mismatch")
    if k == 0:
        return 0
    depth = 1
    best = 1
    for i in range(2, k + 1):
        if gen_modes[i - 1] == "chain":
            depth += 1
        else:
            depth = 1
        best = max(best, depth)
    return best
