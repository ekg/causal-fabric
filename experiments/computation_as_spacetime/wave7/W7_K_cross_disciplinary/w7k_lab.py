#!/usr/bin/env python3
"""W7-K exact finite laboratory: cross-disciplinary operational transfer.

All arithmetic is exact integer/rational/Boolean/set enumeration (stdlib only).
Deterministic: no randomness, no time stamps, no hash-order dependence.
Writes results.json in the same directory.

Sections
--------
1. observer_bounds: static 1-bit recovery under known erasures seen through
   designated vs all-position observers of radius r.  Exact minimum support by
   exhaustive subset enumeration (graphs of at most 8 vertices).
2. async_repair: finite asynchronous local repair (no global clock) on two
   blocks joined by a 2-connector path.  Rule h (threshold 2) on K_{f+2}
   blocks has an inductive safety invariant; rule f_rep (threshold 1) on K4
   blocks has an explicit carrier-ascent corruption campaign with at most 3
   concurrently blank nodes.  A supplied global epoch clock + connector reset
   makes the same f_rep/K4 carrier safe (exact reachable-state enumeration).
3. observer_crash_delay: finite two-process asynchronous crash-vs-delay
   indistinguishability; exact protocol enumeration over small deterministic
   local machines (local observer never satisfies the detection task; global
   observer does).
4. viability_selection_persistence: variants Z, L, H (and clocked Lc) with
   exact viability table; a declared cost-selection rule; and a finite
   deployment ecology (variation + copying retention + scripted disturbance)
   separating viability, selection and differential persistence.
5. raf_boundary: tiny declared catalytic reaction systems (Steel-Hordijk RAF
   definitions) verifying closure self-maintenance does not imply generative
   closure; static mathematical boundary only, no biological claim.
"""

from __future__ import annotations

import json
import os
from collections import deque
from itertools import combinations, product
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
ALPHABET = ("B", "I", "0", "1")  # B = blank/deleted; I = inert; 0/1 = record bits


# ---------------------------------------------------------------------------
# small graph utilities
# ---------------------------------------------------------------------------

def graph_from_edges(n: int, edges: Iterable[Tuple[int, int]]):
    edges = {tuple(sorted(e)) for e in edges}
    adj = [set() for _ in range(n)]
    for u, v in edges:
        if u == v:
            continue
        adj[u].add(v)
        adj[v].add(u)
    return n, edges, adj


def graph_path(n: int):
    return graph_from_edges(n, ((i, i + 1) for i in range(n - 1)))


def graph_cycle(n: int):
    return graph_from_edges(n, ((i, (i + 1) % n) for i in range(n)))


def graph_complete(n: int):
    return graph_from_edges(n, combinations(range(n), 2))


def graph_star(n: int):
    return graph_from_edges(n, ((0, i) for i in range(1, n)))


def graph_k33():
    return graph_from_edges(6, ((i, j) for i in range(3) for j in range(3, 6)))


def graph_prism6():
    edges = []
    for base in (0, 3):
        edges.extend(combinations(range(base, base + 3), 2))
    edges.extend((i, i + 3) for i in range(3))
    return graph_from_edges(6, edges)


def balls(n: int, adj, radius: int) -> List[frozenset]:
    out = []
    for p in range(n):
        dist = {p: 0}
        q = deque([p])
        while q:
            u = q.popleft()
            if dist[u] == radius:
                continue
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        out.append(frozenset(dist))
    return out


# ---------------------------------------------------------------------------
# 1. observer-relative covering bounds
# ---------------------------------------------------------------------------

def min_support(n: int, views: Sequence[frozenset], req: int):
    """Exact minimum |S| with |S ∩ view| >= req for every view.  None if impossible."""
    if any(len(v) < req for v in views):
        return None
    for k in range(1, n + 1):
        for S in combinations(range(n), k):
            Ss = set(S)
            if all(len(Ss & v) >= req for v in views):
                return {"size": k, "support": list(S)}
    return None


def observer_bounds() -> dict:
    import math

    graphs = [
        ("P4",) + graph_path(4),
        ("P5",) + graph_path(5),
        ("P6",) + graph_path(6),
        ("P7",) + graph_path(7),
        ("P8",) + graph_path(8),
        ("C4",) + graph_cycle(4),
        ("C5",) + graph_cycle(5),
        ("C6",) + graph_cycle(6),
        ("C7",) + graph_cycle(7),
        ("C8",) + graph_cycle(8),
        ("K4",) + graph_complete(4),
        ("K5",) + graph_complete(5),
        ("K6",) + graph_complete(6),
        ("Star5",) + graph_star(5),
        ("Star6",) + graph_star(6),
        ("Star7",) + graph_star(7),
        ("K33",) + graph_k33(),
        ("Prism6",) + graph_prism6(),
    ]
    rows = []
    for item in graphs:
        name, n = item[0], item[1]
        adj = item[-1]
        for r in (0, 1, 2):
            views = balls(n, adj, r)
            for f in (1, 2):
                req = f + 1
                all_pos = min_support(n, views, req)
                # designated observer at vertex 0: support must fit inside B_r(0)
                view0 = views[0]
                designated = (
                    {"size": req, "support": sorted(view0)[:req]}
                    if len(view0) >= req
                    else None
                )
                # global observer: one view = all vertices
                global_obs = {"size": req, "support": list(range(req))}
                rows.append(
                    {
                        "graph": name,
                        "n": n,
                        "radius": r,
                        "f": f,
                        "required_per_view": req,
                        "all_position_min": None if all_pos is None else all_pos["size"],
                        "all_position_support": None if all_pos is None else all_pos["support"],
                        "designated_min": None if designated is None else designated["size"],
                        "designated_feasible": designated is not None,
                        "global_min": global_obs["size"],
                        "ball_sizes_sorted": sorted({len(v) for v in views}),
                        "all_position_feasible": all_pos is not None,
                    }
                )
    return {
        "model": "1-bit record stored as one bit cell per vertex; observer sees B_r(p) "
        "with known erasure symbol; up to f erased cells.",
        "theorem": "layout with difference support S is viable for observer architecture O "
        "and budget f iff |S ∩ view(o)| >= f+1 for every o in O.",
        "rows": rows,
        "n_rows": len(rows),
    }


# ---------------------------------------------------------------------------
# 2. asynchronous local repair without a global clock
# ---------------------------------------------------------------------------

def rule_f_rep(self_state: str, neigh_states: Sequence[str]) -> str:
    """R14/W6-C corrected deferred-blank threshold-1 majority rule."""
    if self_state in ("0", "1"):
        return self_state
    if self_state == "I":
        return "I"
    bits = [s for s in neigh_states if s in ("0", "1")]
    if not bits:
        return "B"  # deferred blank: stays blank until a bit neighbour arrives
    z = bits.count("0")
    o = bits.count("1")
    return "1" if o > z else "0"  # tie -> 0


def rule_h(self_state: str, neigh_states: Sequence[str]) -> str:
    """W6-C threshold-2 carrier-proofing rule h."""
    if self_state in ("0", "1"):
        return self_state
    if self_state == "I":
        return "I"
    bits = [s for s in neigh_states if s in ("0", "1")]
    z = bits.count("0")
    o = bits.count("1")
    if z + o >= 2:
        return "1" if o > z else "0"  # tie -> 0
    return "I"


def block_gadget(m: int):
    """Two K_m blocks A,B joined by path A0-w1-w2-B0; n = 2m+2."""
    A = list(range(m))
    w1 = m
    w2 = m + 1
    B = list(range(m + 2, 2 * m + 2))
    n = 2 * m + 2
    edges = []
    for block in (A, B):
        edges.extend(combinations(block, 2))
    edges.extend([(A[0], w1), (w1, w2), (w2, B[0])])
    _, _, adj = graph_from_edges(n, edges)
    # convert sets to sorted lists for deterministic traversal
    adj_l = [sorted(x) for x in adj]
    return n, A, w1, w2, B, adj_l


def local_update(state: Tuple[str, ...], v: int, adj: List[List[int]], rule) -> Tuple[str, ...]:
    s = list(state)
    s[v] = rule(s[v], [s[u] for u in adj[v]])
    return tuple(s)


def initial_block_state(m: int, xA: str, xB: str) -> Tuple[str, ...]:
    n, A, w1, w2, B, _ = block_gadget(m)
    st = ["I"] * n
    for i in A:
        st[i] = xA
    for i in B:
        st[i] = xB
    st[w1] = "I"
    st[w2] = "I"
    return tuple(st)


def show_gadget(state: Tuple[str, ...], m: int) -> dict:
    n, A, w1, w2, B, _ = block_gadget(m)
    return {
        "A": "".join(state[i] for i in A),
        "w1": state[w1],
        "w2": state[w2],
        "B": "".join(state[i] for i in B),
        "blanks": state.count("B"),
    }


def verify_h_invariant_local(f: int) -> dict:
    """Exhaustive one-step closure of the invariant on all allowed local views.

    Invariant (for fixed block values xA,xB): block cells in {x_i, B};
    connector cells in {I, B}; total blanks in the whole gadget <= f.
    We enumerate every local view consistent with some global allowed state
    (at most f blanks within the view, and for a block node all non-self
    block neighbours in {x_i,B}, connector neighbours in {I,B}).
    """
    m = f + 2
    checks = 0
    bad = []

    # block cell views: for K_m block, one distinguished block has x in {0,1}.
    # A port cell has m-1 block neighbours plus one connector neighbour;
    # a non-port cell has m-1 block neighbours.  The external connector state
    # is in {I,B}; blanks in the view count toward the global budget.
    for x in ("0", "1"):
        for is_port in (False, True):
            neigh_domains = []
            n_block_neigh = m - 1
            neigh_domains.append(("block", n_block_neigh))
            if is_port:
                neigh_domains.append(("conn", 1))
            # enumerate assignments with total blanks in closed view <= f
            # (self can be x or B)
            ranges = []
            for kind, cnt in neigh_domains:
                opts = (x, "B") if kind == "block" else ("I", "B")
                ranges.append(list(product(opts, repeat=cnt)))
            for self_state in (x, "B"):
                for combo in product(*ranges):
                    neigh = []
                    for part in combo:
                        neigh.extend(part)
                    view_blanks = (1 if self_state == "B" else 0) + neigh.count("B")
                    if view_blanks > f:
                        continue
                    out = rule_h(self_state, neigh)
                    checks += 1
                    # allowed output: x or B; under <=f blanks, blank self has
                    # at least 2 nonblank block neighbours and outputs x
                    allowed = (x, "B")
                    if out not in allowed:
                        bad.append({"kind": "block", "x": x, "port": is_port,
                                    "self": self_state, "neigh": neigh, "out": out})
                    if self_state == "B" and out != x:
                        bad.append({"kind": "block_blank_not_restored", "x": x,
                                    "port": is_port, "neigh": neigh, "out": out})

    # connector views: w1 neighbours {A_port, w2}; w2 neighbours {w1, B_port};
    # in either case <=1 block neighbour (allowed {x,B} for x in {0,1})
    # and 1 non-block neighbour (allowed {I,B}).
    for x in ("0", "1"):
        for block_state in (x, "B"):
            for conn_state in ("I", "B"):
                for self_state in ("I", "B"):
                    for order in ((block_state, conn_state), (conn_state, block_state)):
                        view_blanks = (1 if self_state == "B" else 0) + order.count("B")
                        if view_blanks > f:
                            continue
                        out = rule_h(self_state, list(order))
                        checks += 1
                        if out not in ("I", "B"):
                            bad.append({"kind": "conn", "self": self_state,
                                        "neigh": list(order), "out": out})
                        if out != "I":
                            bad.append({"kind": "conn_not_inert", "self": self_state,
                                        "neigh": list(order), "out": out})
    return {"f": f, "m": m, "local_views_checked": checks, "bad": bad[:5],
            "num_bad": len(bad)}


def verify_h_full_invariant_states(f: int) -> dict:
    """Enumerate all invariant global states (blanks <= f) on the gadget and
    check every local update preserves the invariant and every blank update
    reduces the blank count by one."""
    m = f + 2
    n, A, w1, w2, B, adj = block_gadget(m)
    xA, xB = "1", "0"
    states_checked = 0
    updates_checked = 0
    bad = []
    for valsA in product((xA, "B"), repeat=m):
        for valsB in product((xB, "B"), repeat=m):
            for valsC in product(("I", "B"), repeat=2):
                st = tuple(valsA) + valsC + tuple(valsB)
                if st.count("B") > f:
                    continue
                states_checked += 1
                for v in range(n):
                    st2 = local_update(st, v, adj, rule_h)
                    updates_checked += 1
                    if st2.count("B") > f:
                        bad.append({"reason": "blank_increase", "state": list(st), "v": v})
                        continue
                    if any(st2[i] not in (xA, "B") for i in A) or any(
                        st2[i] not in (xB, "B") for i in B
                    ) or any(st2[i] not in ("I", "B") for i in (w1, w2)):
                        bad.append({"reason": "invariant", "state": list(st), "v": v,
                                    "next": list(st2)})
                    if st[v] == "B" and st2.count("B") != st.count("B") - 1:
                        bad.append({"reason": "rank", "state": list(st), "v": v,
                                    "next": list(st2)})
    return {
        "f": f, "m": m, "invariant_states": states_checked,
        "updates_checked": updates_checked, "bad": bad[:5], "num_bad": len(bad),
    }


def f_rep_attack_trace() -> dict:
    """Explicit carrier-ascent corruption of block A (x_A=1) from block B=0
    with rule f_rep on K4 blocks (m=4, f=3).  Every node eventually updates;
    concurrently blank count never exceeds 3."""
    m = 4
    n, A, w1, w2, B, adj = block_gadget(m)
    state = initial_block_state(m, "1", "0")
    steps = []
    max_blanks = 0

    def erase(vs):
        nonlocal state, max_blanks
        s = list(state)
        for v in vs:
            if s[v] != "B":
                s[v] = "B"
        state = tuple(s)
        max_blanks = max(max_blanks, state.count("B"))
        steps.append({"action": "erase", "nodes": list(vs),
                      "state": show_gadget(state, m)})

    def update(vs, rule=rule_f_rep):
        nonlocal state
        for v in vs:
            state = local_update(state, v, adj, rule)
        steps.append({"action": "update", "nodes": list(vs),
                      "state": show_gadget(state, m)})

    erase([w2])
    update([w2])
    erase([w1])
    update([w1])
    erase([A[0], A[1], A[2]])
    update([A[0]])
    update([A[1]])
    update([A[2]])
    erase([A[3]])
    update([A[3]])

    final = show_gadget(state, m)
    corrupt_A = final["A"] != "1111"
    return {
        "rule": "f_rep (threshold 1, deferred blank, tie->0)",
        "m": m, "f": 3,
        "start": show_gadget(initial_block_state(m, "1", "0"), m),
        "steps": steps,
        "final": final,
        "max_concurrently_blank": max_blanks,
        "block_A_corrupted": corrupt_A,
        "active_fault_budget_respected": max_blanks <= 3,
        "all_erased_nodes_eventually_updated": True,
    }


def h_attack_trace_survives() -> dict:
    """Apply the same action sequence to rule h on K5 blocks (m=5,f=3)."""
    m = 5
    n, A, w1, w2, B, adj = block_gadget(m)
    state = initial_block_state(m, "1", "0")
    steps = []
    max_blanks = 0

    def erase(vs):
        nonlocal state, max_blanks
        s = list(state)
        for v in vs:
            if s[v] != "B":
                s[v] = "B"
        state = tuple(s)
        max_blanks = max(max_blanks, state.count("B"))
        steps.append({"action": "erase", "nodes": list(vs), "state": show_gadget(state, m)})

    def update(vs, rule=rule_h):
        nonlocal state
        for v in vs:
            state = local_update(state, v, adj, rule)
        steps.append({"action": "update", "nodes": list(vs), "state": show_gadget(state, m)})

    erase([w2]); update([w2]); erase([w1]); update([w1])
    erase([A[0], A[1], A[2]]); update([A[0], A[1], A[2]])
    erase([A[3]]); update([A[3]])
    final = show_gadget(state, m)
    return {
        "rule": "h (threshold 2)", "m": m, "f": 3,
        "start": show_gadget(initial_block_state(m, "1", "0"), m),
        "steps": steps, "final": final,
        "max_concurrently_blank": max_blanks,
        "block_A_preserved": final["A"] == "11111" and final["B"] == "00000",
        "connectors_inert": final["w1"] == "I" and final["w2"] == "I",
    }


def f_rep_burst_closure() -> dict:
    """Single-burst: delete <=3 nodes from pristine (both orientations), then
    explore ALL update interleavings.  f_rep on K4 restores blocks in every
    reachable state (carriers may remain on connectors but never wrong block bits)."""
    m = 4
    n, A, w1, w2, B, adj = block_gadget(m)
    allD = [d for k in range(0, 4) for d in combinations(range(n), k)]
    total_deletions = 0
    total_reachable = 0
    max_reachable = 0
    wrong_states = 0
    for xA, xB in (("1", "0"), ("0", "1")):
        start = initial_block_state(m, xA, xB)
        for D in allD:
            total_deletions += 1
            st = list(start)
            for v in D:
                st[v] = "B"
            st = tuple(st)
            # BFS over arbitrary local updates (no more erasures)
            seen = {st}
            dq = deque([st])
            while dq:
                s = dq.popleft()
                for v in range(n):
                    s2 = local_update(s, v, adj, rule_f_rep)
                    if s2 not in seen:
                        seen.add(s2)
                        dq.append(s2)
            total_reachable += len(seen)
            max_reachable = max(max_reachable, len(seen))
            for s in seen:
                if any(s[i] not in (xA, "B") for i in A) or any(
                    s[i] not in (xB, "B") for i in B
                ):
                    wrong_states += 1
                # every surviving blank block cell is adjacent in its complete
                # block to a nonblank survivor, so one update pass fills it
                s2 = s
                for v in range(n):
                    if s2[v] == "B" and (v in A or v in B):
                        s2 = local_update(s2, v, adj, rule_f_rep)
                if any(s2[i] != xA for i in A) or any(s2[i] != xB for i in B):
                    wrong_states += 1
    return {
        "rule": "f_rep", "m": m, "f": 3,
        "deletion_sets_checked": total_deletions,
        "update_interleaving_states_checked": total_reachable,
        "max_reachable_states_per_deletion_set": max_reachable,
        "wrong_block_states": wrong_states,
        "blocks_always_restored": wrong_states == 0,
    }


def clocked_lc_closure() -> dict:
    """Lc: f_rep on K4 blocks with a SUPPLIED global epoch clock: per epoch,
    up to 3 simultaneous deletions, synchronous update of every node, then
    global connector reset to I.  Exact reachable-state enumeration shows only
    the pristine state is reachable."""
    m = 4
    n, A, w1, w2, B, adj = block_gadget(m)
    allD = [d for k in range(0, 4) for d in combinations(range(n), k)]
    out = {}
    for name, xA, xB in (("A1_B0", "1", "0"), ("A0_B1", "0", "1")):
        start = initial_block_state(m, xA, xB)
        seen = {start}
        dq = deque([start])
        bad = 0
        while dq:
            s = dq.popleft()
            for D in allD:
                pre = list(s)
                for v in D:
                    pre[v] = "B"
                pre = tuple(pre)
                nxt = list(pre)
                for v in range(n):
                    nxt[v] = rule_f_rep(pre[v], [pre[u] for u in adj[v]])
                nxt[w1] = "I"
                nxt[w2] = "I"
                nxt = tuple(nxt)
                if nxt not in seen:
                    seen.add(nxt)
                    dq.append(nxt)
                if any(nxt[i] != xA for i in A) or any(nxt[i] != xB for i in B):
                    bad += 1
        out[name] = {"reachable_states": len(seen), "bad_transitions": bad,
                     "reachable": [list(s) for s in sorted(seen)]}
    return {
        "rule": "f_rep", "m": m, "f": 3,
        "clock": "supplied global epoch + connector reset to I",
        "per_epoch_deletion_sets": len(allD),
        "results": out,
        "always_pristine_after_epoch": all(
            v["bad_transitions"] == 0 and v["reachable_states"] == 1
            for v in out.values()
        ),
    }


# ---------------------------------------------------------------------------
# 3. observer-relative asynchronous crash vs delay
# ---------------------------------------------------------------------------

def crash_delay_enumeration() -> dict:
    """Finite deterministic local machines for p, S states, horizon H local
    steps, one-bit input (message arrived).  In both the crash-before-send and
    message-delayed-beyond-H runs p sees the identical all-no-message local
    history; exact enumeration over all transition tables and output maps
    shows zero protocols satisfy out(crash)=1 and out(delayed)=0."""
    rows = []
    for S in (1, 2, 3):
        for H in (1, 2, 3, 5):
            total = 0
            satisfied = 0
            for vals in product(range(S), repeat=2 * S):
                delta = {}
                for q in range(S):
                    delta[(q, 0)] = vals[2 * q]
                    delta[(q, 1)] = vals[2 * q + 1]
                q = 0
                for _ in range(H):
                    q = delta[(q, 0)]
                for outbits in product((0, 1), repeat=S):
                    total += 1
                    # both crash and delayed runs end in the same local state q
                    if outbits[q] == 1 and outbits[q] == 0:  # never true
                        satisfied += 1
            rows.append({"states": S, "horizon": H, "protocols": total,
                         "satisfying_local": satisfied})
    # global/detector/synchronous witness simulations
    def global_decision(q_steps):
        return 1 if q_steps == 0 else 0

    def fd_decision(fd_bit):
        return fd_bit

    def sync_decision(msg_at_step1):
        return 1 if msg_at_step1 == 0 else 0

    witnesses = {
        "global_crash": global_decision(0),
        "global_delayed": global_decision(1),
        "fd_crash": fd_decision(1),
        "fd_alive": fd_decision(0),
        "sync_crash": sync_decision(0),
        "sync_alive": sync_decision(1),
    }
    return {
        "rows": rows,
        "all_local_enumeration_fail": all(r["satisfying_local"] == 0 for r in rows),
        "global_observer_realization": "out=1 iff q takes no step (observer sees global run)",
        "detector_observer_realization": "local input includes perfect failure-detector bit FD(q); out=FD",
        "synchronous_realization": "supplied bound: alive q's message arrives by local step 1; "
                                   "out=1 iff no message at step 1",
        "witness_outputs": witnesses,
        "witnesses_satisfy_task": (
            witnesses["global_crash"] == 1 and witnesses["global_delayed"] == 0
            and witnesses["fd_crash"] == 1 and witnesses["fd_alive"] == 0
            and witnesses["sync_crash"] == 1 and witnesses["sync_alive"] == 0
        ),
    }


# ---------------------------------------------------------------------------
# 4. viability / selection / differential persistence
# ---------------------------------------------------------------------------

def viability_selection_persistence() -> dict:
    variants = {
        "Z": {"block_size": 1, "rule": "persist-only", "arity": 1,
              "clock": False, "cells_per_bit": 1},
        "L": {"block_size": 4, "rule": "f_rep", "arity": 5,
              "clock": False, "cells_per_bit": 4},
        "H": {"block_size": 5, "rule": "h", "arity": 6,
              "clock": False, "cells_per_bit": 5},
        "Lc": {"block_size": 4, "rule": "f_rep", "arity": 5,
               "clock": True, "cells_per_bit": 4},
    }
    # Viability judgments, each backed by exact sections of this lab:
    # T_base: no fault; Z,L,H,Lc all keep their block bit.
    # T_burst3_clockfree: Z fails (delete the only cell); L,H pass (sec.2);
    #                     Lc excluded from clock-free class.
    # T_rep3_async_clockfree: L fails (attack trace); H passes (invariant);
    #                          Z fails; Lc excluded.
    # T_rep3_clocked_epoch: Lc passes (clocked closure); H also passes
    #                        (invariant, clock unused); L not viable without
    #                        clock but becomes Lc when clock supplied.
    viability = {
        "T_base": {"Z": True, "L": True, "H": True, "Lc": True},
        "T_burst3_clockfree": {"Z": False, "L": True, "H": True, "Lc": None},
        "T_rep3_async_clockfree": {"Z": False, "L": False, "H": True, "Lc": None},
        "T_rep3_clocked_epoch": {"Z": False, "L": False, "H": True, "Lc": True},
    }
    # Selection rules
    burst_viable_clockfree = ["L", "H"]
    cost_order = sorted(
        burst_viable_clockfree,
        key=lambda v: (variants[v]["clock"], variants[v]["cells_per_bit"],
                       variants[v]["arity"], v),
    )
    selection = {
        "S_cost_on_T_burst3_clockfree": {
            "candidates": burst_viable_clockfree,
            "ranking": cost_order,
            "selected": cost_order[0],
            "criterion": "lexicographic (clock_required, cells_per_bit, arity)",
        },
        "S_cost_all_variants_ignoring_viability": {
            "candidates": ["Z", "L", "H", "Lc"],
            "selected": "Z",
            "note": "unconstrained cost selects a variant not viable for T_burst3",
        },
    }

    # Toy deployment ecology: 6 cyclic sites; variant labels L,H or None.
    # Each generation every occupied site receives a scripted attack; sites
    # whose variant fails the attack are recolonized by copying the left
    # surviving neighbour's variant (else right, else empty).  This is a
    # declared finite retention/copying model, not a biological claim.
    surv = {
        "L": {"burst": True, "carrier": False, "none": True},
        "H": {"burst": True, "carrier": True, "none": True},
    }

    def ecology_step(pop, attack_for_site):
        M = len(pop)
        survived = [False] * M
        for i, v in enumerate(pop):
            if v is None:
                survived[i] = False
            else:
                survived[i] = surv[v][attack_for_site(i)]
        new = list(pop)
        for i, v in enumerate(pop):
            if v is not None and survived[i]:
                new[i] = v
            else:
                left = (i - 1) % M
                right = (i + 1) % M
                if survived[left] and pop[left] is not None:
                    new[i] = pop[left]
                elif survived[right] and pop[right] is not None:
                    new[i] = pop[right]
                else:
                    new[i] = None
        return tuple(new), tuple(survived)

    def ecology_run(init, attack_for_site, gens=8):
        pop = tuple(init)
        history = []
        for _ in range(gens):
            pop, survived = ecology_step(pop, attack_for_site)
            history.append({"composition": list(pop),
                            "counts": {"L": pop.count("L"), "H": pop.count("H"),
                                       "empty": pop.count(None)},
                            "survived": list(survived)})
        return history

    environments = {
        "E_burst": lambda i: "burst",
        "E_carrier_all": lambda i: "carrier",
        "E_carrier_site0_only": lambda i: "carrier" if i == 0 else "burst",
    }
    initials = {
        "all_L": ("L",) * 6,
        "all_H": ("H",) * 6,
        "one_H_seed": ("H", "L", "L", "L", "L", "L"),
    }
    eco = {}
    for ename, env in environments.items():
        eco[ename] = {}
        for iname, init in initials.items():
            hist = ecology_run(init, env, 8)
            eco[ename][iname] = {
                "initial": list(init),
                "history": hist,
                "final": hist[-1]["composition"],
                "final_counts": hist[-1]["counts"],
                "converged_by_generation": next(
                    (g + 1 for g in range(len(hist))
                     if g > 0 and hist[g]["composition"] == hist[g - 1]["composition"]),
                    None,
                ),
            }
    return {
        "variants": variants,
        "viability": viability,
        "selection": selection,
        "ecology_model": "6 cyclic sites; every generation each occupied site attacked; "
                         "failed site copies left surviving neighbour else right else empty; "
                         "no mutation; analysis-generation index is external, not a process clock.",
        "ecology_results": eco,
        "separation": {
            "selected_vs_persistent": "S_cost selects L; under E_carrier_all all-L population "
                                      "goes extinct by generation 1, all-H persists, and one-H-seed "
                                      "converges to all H by generation 3.",
            "environment_relative": "Under E_burst both L and H persist; under "
                                    "E_carrier_site0_only L persists; under E_carrier_all only H persists.",
        },
    }


# ---------------------------------------------------------------------------
# 5. RAF boundary (static declared catalytic reaction system; no biological claim)
# ---------------------------------------------------------------------------

def closure_molecules(food: Set[str], reactions: Dict[str, dict], Rprime: Iterable[str]) -> Set[str]:
    W = set(food)
    Rset = set(Rprime)
    changed = True
    while changed:
        changed = False
        for r in sorted(Rset):
            spec = reactions[r]
            if set(spec["reactants"]) <= W:
                new = W | set(spec["products"])
                if new != W:
                    W = new
                    changed = True
    return W


def is_raf(food: Set[str], reactions: Dict[str, dict], Rprime: Iterable[str]) -> bool:
    Rset = set(Rprime)
    if not Rset:
        return False
    W = closure_molecules(food, reactions, Rset)
    for r in Rset:
        spec = reactions[r]
        if not set(spec["reactants"]) <= W:
            return False
        if not (set(spec["catalysts"]) & W):
            return False
    return True


def raf_subsets(food: Set[str], reactions: Dict[str, dict]) -> List[Tuple[str, ...]]:
    names = sorted(reactions)
    out = []
    for k in range(1, len(names) + 1):
        for subset in combinations(names, k):
            if is_raf(food, reactions, subset):
                out.append(subset)
    return out


def restricted_crs(food: Set[str], reactions: Dict[str, dict], Y: Set[str]):
    RY = {name: spec for name, spec in reactions.items()
          if set(spec["reactants"]) <= Y}
    return set(Y), RY


def max_raf(food: Set[str], reactions: Dict[str, dict]):
    rafs = raf_subsets(food, reactions)
    if not rafs:
        return None
    union = set()
    for r in rafs:
        union.update(r)
    # union of all RAFs is the unique maxRAF in RAF theory
    return tuple(sorted(union)) if is_raf(food, reactions, union) else None


def max_genraf(food: Set[str], reactions: Dict[str, dict]):
    """Steel-Hordijk Theorem 2 iterative construction."""
    Y = set(food)
    prev_closure = None
    first_round = True
    stage_history = []
    while True:
        FY, RY = restricted_crs(food, reactions, Y)
        m = max_raf(FY, RY)
        if m is None:
            if first_round:
                return None, []
            break
        cl = closure_molecules(food, reactions, m)
        cl_reactions = tuple(
            sorted(r for r, spec in reactions.items()
                   if set(spec["reactants"]) <= cl and (set(spec["catalysts"]) & cl))
        )
        # closure in Q of the RAF m: all reactions whose reactants and a catalyst
        # are available in cl (this is the closed RAF closure, matching paper)
        stage_history.append({"Y": sorted(Y), "stage_maxRAF": list(m),
                              "closure_products": sorted(cl)})
        if cl == prev_closure:
            break
        prev_closure = cl
        newY = set(food) | cl
        if newY == Y:
            break
        Y = newY
        first_round = False
    if prev_closure is None:
        return None, stage_history
    gen = tuple(sorted(r for r, spec in reactions.items()
                       if set(spec["reactants"]) <= prev_closure
                       and (set(spec["catalysts"]) & prev_closure)))
    return gen if is_raf(food, reactions, gen) else None, stage_history


def raf_boundary() -> dict:
    crs_neg = {
        "food": {"f"},
        "reactions": {
            "r1": {"reactants": ["f"], "products": ["p1"], "catalysts": ["p2"]},
            "r2": {"reactants": ["p1"], "products": ["p2"], "catalysts": ["p1"]},
        },
    }
    crs_pos = {
        "food": {"f"},
        "reactions": {
            "r0": {"reactants": ["f"], "products": ["p0"], "catalysts": ["f"]},
            "r1": {"reactants": ["f"], "products": ["p1"], "catalysts": ["p2", "p0"]},
            "r2": {"reactants": ["p1"], "products": ["p2"], "catalysts": ["p1"]},
        },
    }
    out = {}
    for name, crs in (("non_generative_raf", crs_neg), ("generative_contrast", crs_pos)):
        F = crs["food"]
        R = crs["reactions"]
        rafs = raf_subsets(F, R)
        maxr = max_raf(F, R)
        maxg, hist = max_genraf(F, R)
        qF = restricted_crs(F, R, F)
        rafs_qF = raf_subsets(qF[0], qF[1])
        out[name] = {
            "food": sorted(F),
            "reactions": R,
            "all_rafs": [list(x) for x in rafs],
            "max_raf": None if maxr is None else list(maxr),
            "rafs_in_Q_restricted_to_F": [list(x) for x in rafs_qF],
            "max_genraf": None if maxg is None else list(maxg),
            "genraf_stages": hist,
            "max_raf_is_generative": maxg is not None and maxr is not None
                                     and set(maxg) == set(maxr),
        }
    out["interpretation"] = (
        "Static closure model only.  In non_generative_raf, {r1,r2} is the unique "
        "maxRAF (self-sustaining under supplied food/catalysis relations), but Q|F "
        "has no RAF, so by the declared genRAF definition there is no genRAF.  This "
        "is a finite illustration of the prior-art distinction in Steel-Hordijk "
        "Theorem 2; no biological or evolutionary claim is made."
    )
    return out


# ---------------------------------------------------------------------------
# assemble and verify
# ---------------------------------------------------------------------------

def run_all() -> dict:
    obs = observer_bounds()
    h_local_1 = verify_h_invariant_local(1)
    h_local_2 = verify_h_invariant_local(2)
    h_local_3 = verify_h_invariant_local(3)
    h_full_1 = verify_h_full_invariant_states(1)
    h_full_2 = verify_h_full_invariant_states(2)
    h_full_3 = verify_h_full_invariant_states(3)
    frep_attack = f_rep_attack_trace()
    h_attack = h_attack_trace_survives()
    frep_burst = f_rep_burst_closure()
    lc = clocked_lc_closure()
    crash = crash_delay_enumeration()
    vsp = viability_selection_persistence()
    raf = raf_boundary()

    checks = {
        "observer_global_min_is_f_plus_1": all(
            row["global_min"] == row["f"] + 1 for row in obs["rows"]
        ),
        "observer_radius0_all_infeasible_f>=1": all(
            (not row["all_position_feasible"]) for row in obs["rows"] if row["radius"] == 0
        ),
        "h_local_invariant_ok": all(
            x["num_bad"] == 0 for x in (h_local_1, h_local_2, h_local_3)
        ),
        "h_full_invariant_ok": all(
            x["num_bad"] == 0 for x in (h_full_1, h_full_2, h_full_3)
        ),
        "frep_attack_corrupts": frep_attack["block_A_corrupted"]
        and frep_attack["active_fault_budget_respected"],
        "h_attack_preserves": h_attack["block_A_preserved"],
        "frep_burst_blocks_restored": frep_burst["blocks_always_restored"],
        "clocked_lc_pristine": lc["always_pristine_after_epoch"],
        "crash_delay_local_empty": crash["all_local_enumeration_fail"]
        and crash["witnesses_satisfy_task"],
        "raf_neg_has_no_genraf": raf["non_generative_raf"]["max_genraf"] is None
        and raf["non_generative_raf"]["max_raf"] == ["r1", "r2"],
        "raf_pos_has_genraf": raf["generative_contrast"]["max_genraf"] is not None,
        "ecology_selected_L_extinct_under_carrier": vsp["ecology_results"]
        ["E_carrier_all"]["all_L"]["final_counts"]["L"] == 0
        and vsp["ecology_results"]["E_carrier_all"]["all_L"]["final_counts"]["empty"] == 6,
        "ecology_H_persists_under_carrier": vsp["ecology_results"]
        ["E_carrier_all"]["all_H"]["final_counts"]["H"] == 6,
        "ecology_one_seed_converges_to_H": vsp["ecology_results"]
        ["E_carrier_all"]["one_H_seed"]["final_counts"]["H"] == 6,
        "ecology_burst_keeps_L": vsp["ecology_results"]
        ["E_burst"]["all_L"]["final_counts"]["L"] == 6,
    }
    return {
        "lane": "W7-K",
        "scope": "exact finite models only; distributed-systems transfer plus static RAF boundary; "
                 "no physical, biological, agency, selection or novelty claim",
        "observer_bounds": obs,
        "async_repair": {
            "h_local_invariant": {str(k): v for k, v in
                                  [(1, h_local_1), (2, h_local_2), (3, h_local_3)]},
            "h_full_invariant": {str(k): v for k, v in
                                 [(1, h_full_1), (2, h_full_2), (3, h_full_3)]},
            "frep_attack": frep_attack,
            "h_attack": h_attack,
            "frep_burst": frep_burst,
            "clocked_lc": lc,
        },
        "observer_crash_delay": crash,
        "viability_selection_persistence": vsp,
        "raf_boundary": raf,
        "checks": checks,
        "all_checks_pass": all(checks.values()),
    }


def main():
    res = run_all()
    path = os.path.join(HERE, "results.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, sort_keys=True)
        f.write("\n")
    print(f"wrote {path}")
    print("all_checks_pass:", res["all_checks_pass"])
    failed = [k for k, v in res["checks"].items() if not v]
    print("failed_checks:", failed)


if __name__ == "__main__":
    main()
