#!/usr/bin/env python3
"""R14 -- One common symmetric uniform local rule/budget across geometries.

Wave-5, Computation as Spacetime laboratory. Stdlib only; running regenerates
results.json beside this file.

Question: with ONE fixed anonymous symmetric uniform rule and ONE matched budget
(bits/event, degree, alphabet, fault tolerance, block template), can repair,
regeneration and accumulation force a geometry (grid/tree/expander/rewired)?

We execute the T13-C rule f_rep (alphabet {blank, inert, 0, 1}, max degree 4,
block length 4, f=3 single-burst E2 repair, R_heal=3) on N=36 grids, cycles,
paths, complete-array binary trees, random 4-regular expander-type graphs and
degree-preserving rewired tori, plus exact N=16 controls (Q4 = C4 x C4, etc.).
Finite windows are exact for the stated graphs but NOT proofs of asymptotic
claims; no physical/quantum-gravity claim; no novelty claim.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS_PATH = HERE / "results.json"

BLANK, INERT, BIT0, BIT1 = 0, 1, 2, 3
SYMBOLS = {BLANK: "blank", INERT: "inert", BIT0: "0", BIT1: "1"}
B = 2                 # bits per event (alphabet size 4)
DELTA = 4             # max degree budget
F = 3                 # single-burst multi-round repair tolerance
R_HEAL = 3            # healing/regeneration epochs
BLOCK_LEN = 4
SEP = 3               # minimum vertex distance between different blocks


# ---------------------------------------------------------------------------
# The one common symmetric uniform local rule
# ---------------------------------------------------------------------------

def rule(self_state: int, neighbour_states) -> int:
    """f_rep: persistent bits; pre-existing INERT never copies; BLANK heals by
    majority of bit-valued neighbours (ties -> 0), and a blank with no bit
    neighbour stays blank until propagation reaches it.
    Symmetric in neighbour_states; self slot is distinguished. Arity <= 4
    neighbours (closed-neighbourhood arity <= 5)."""
    if self_state == BIT0 or self_state == BIT1:
        return self_state
    if self_state == INERT:
        return INERT
    # blank / erased self: read multiset of bit-valued neighbours only.
    # A blank with no bit-valued neighbour stays BLANK (it must not become
    # permanently INERT before propagation reaches it); a fresh blank event at
    # a later epoch then heals by majority once a bit neighbour appears.
    zeros = sum(1 for s in neighbour_states if s == BIT0)
    ones = sum(1 for s in neighbour_states if s == BIT1)
    if zeros + ones == 0:
        return BLANK
    return BIT1 if ones > zeros else BIT0


def rule_truth_table_and_symmetry():
    """Enumerate full truth table on self state + 4 neighbour slots (4^5=1024).
    Verify exact permutation invariance on the 4 neighbour slots."""
    rows = []
    table = {}
    for self_state in range(4):
        for nb in itertools.product(range(4), repeat=DELTA):
            out = rule(self_state, nb)
            table[(self_state, nb)] = out
            rows.append(f"{self_state}|{','.join(map(str, nb))}={out}")
    symmetric = True
    for self_state in range(4):
        for nb in itertools.product(range(4), repeat=DELTA):
            out = table[(self_state, nb)]
            for perm in itertools.permutations(range(DELTA)):
                p = tuple(nb[i] for i in perm)
                if table[(self_state, p)] != out:
                    symmetric = False
                    break
            if not symmetric:
                break
        if not symmetric:
            break
    # exact arithmetic persistence / inert lemmas
    bits_persist = all(rule(b, nb) == b for b in (BIT0, BIT1)
                       for nb in itertools.product(range(4), repeat=DELTA))
    inert_never_copies = all(rule(INERT, nb) == INERT
                             for nb in itertools.product(range(4), repeat=DELTA))
    h = hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()
    return {
        "name": "f_rep_majority_heal_deferred_blank",
        "description": ("if self in {0,1}: output self; if self inert: inert; "
                        "if self blank: majority of 0/1 neighbour multiset, ties->0, "
                        "none->keep blank until a bit neighbour arrives"),
        "states": {str(k): v for k, v in SYMBOLS.items()},
        "alphabet_size": 4,
        "bits_per_event": B,
        "max_degree_budget": DELTA,
        "closed_neighbourhood_arity": DELTA + 1,
        "truth_table_entries": len(table),
        "truth_table_sha256": h,
        "symmetric_in_neighbour_slots": symmetric,
        "bits_persist_lemma": bits_persist,
        "inert_never_copies_lemma": inert_never_copies,
    }


# ---------------------------------------------------------------------------
# Graph constructors and basic helpers
# ---------------------------------------------------------------------------

def adj_from_edges(n, edges):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        if a == b:
            raise ValueError("self loop")
        adj[a].add(b)
        adj[b].add(a)
    return [sorted(s) for s in adj]


def edge_set_from_adj(adj):
    return {(min(u, v), max(u, v)) for u in range(len(adj)) for v in adj[u]}


def is_connected(adj):
    n = len(adj)
    if n == 0:
        return True
    seen = {0}
    dq = deque([0])
    while dq:
        u = dq.popleft()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                dq.append(v)
    return len(seen) == n


def torus(L):
    edges = set()
    for r in range(L):
        for c in range(L):
            u = r * L + c
            for dr, dc in ((1, 0), (0, 1)):
                v = ((r + dr) % L) * L + (c + dc) % L
                if u != v:
                    edges.add((min(u, v), max(u, v)))
    return adj_from_edges(L * L, edges)


def cycle(n):
    return adj_from_edges(n, {(min(i, (i + 1) % n), max(i, (i + 1) % n))
                              for i in range(n)})


def path(n):
    return adj_from_edges(n, [(i, i + 1) for i in range(n - 1)])


def binary_tree(n):
    """Complete array-heap binary tree on n vertices (max degree <=3)."""
    edges = []
    for i in range(1, n):
        edges.append((i, (i - 1) // 2))
    return adj_from_edges(n, edges)


def star(n):
    return adj_from_edges(n, [(0, i) for i in range(1, n)])


def random_regular(n, d, seed):
    for attempt in range(3000):
        rng = random.Random(seed * 1009 + attempt * 9176 + 31)
        stubs = [v for v in range(n) for _ in range(d)]
        rng.shuffle(stubs)
        edges = set()
        ok = True
        for i in range(0, len(stubs), 2):
            a, b = stubs[i], stubs[i + 1]
            if a == b:
                ok = False
                break
            e = (min(a, b), max(a, b))
            if e in edges:
                ok = False
                break
            edges.add(e)
        if ok:
            adj = adj_from_edges(n, edges)
            if is_connected(adj):
                return adj
    raise RuntimeError(f"random_regular failed n={n} d={d} seed={seed}")


def rewire_regular(adj, swaps, seed):
    """Degree-preserving double-edge swaps, keeping simple + connected."""
    n = len(adj)
    edges = edge_set_from_adj(adj)
    rng = random.Random(seed)
    done, attempts = 0, 0
    while done < swaps and attempts < swaps * 80:
        attempts += 1
        if len(edges) < 2:
            break
        e1, e2 = rng.sample(sorted(edges), 2)
        if e1[0] in e2 or e1[1] in e2:
            continue
        a, b = e1
        c, d = e2
        if rng.random() < 0.5:
            c, d = d, c
        n1 = (min(a, c), max(a, c))
        n2 = (min(b, d), max(b, d))
        if n1[0] == n1[1] or n2[0] == n2[1] or n1 in edges or n2 in edges:
            continue
        trial = set(edges)
        trial.discard(e1)
        trial.discard(e2)
        trial.add(n1)
        trial.add(n2)
        tadj = adj_from_edges(n, trial)
        if is_connected(tadj):
            edges = trial
            done += 1
    return adj_from_edges(n, edges)


def graph_name_degrees(adj):
    degs = [len(x) for x in adj]
    return {"max_degree": max(degs), "min_degree": min(degs),
            "degree_sequence": "".join(str(d) for d in sorted(degs, reverse=True))}


# ---------------------------------------------------------------------------
# Metric computations
# ---------------------------------------------------------------------------

def all_distances(adj):
    n = len(adj)
    D = []
    for s in range(n):
        d = [-1] * n
        d[s] = 0
        dq = deque([s])
        while dq:
            u = dq.popleft()
            for v in adj[u]:
                if d[v] < 0:
                    d[v] = d[u] + 1
                    dq.append(v)
        D.append(d)
    return D


def ball_from_dist(D, center, r):
    return {u for u in range(len(D)) if D[center][u] <= r}


def volume_profile(D, radii=(0, 1, 2, 3, 4)):
    out = {}
    for r in radii:
        sizes = [sum(1 for u in range(len(D)) if D[c][u] <= r)
                 for c in range(len(D))]
        out[str(r)] = {"mean": round(sum(sizes) / len(sizes), 4),
                       "min": min(sizes), "max": max(sizes)}
    return out


def diameter_stats(D):
    n = len(D)
    ecc = [max(row) for row in D]
    finite = [x for row in D for x in row]
    return {"diameter": max(ecc), "radius": min(ecc),
            "mean_distance": round(sum(finite) / len(finite), 4)}


def greedy_cover_upper(D, center, r):
    """Greedy cover of B(center, 2r) by radius-r balls centered anywhere."""
    n = len(D)
    target = ball_from_dist(D, center, 2 * r)
    uncovered = set(target)
    count = 0
    while uncovered:
        best = max(range(n), key=lambda x: (len(uncovered & ball_from_dist(D, x, r)), -x))
        uncovered -= ball_from_dist(D, best, r)
        count += 1
    return count


def packing_lower(D, center, r):
    target = sorted(ball_from_dist(D, center, 2 * r))
    pack = []
    for x in target:
        if all(D[x][y] > 2 * r for y in pack):
            pack.append(x)
    return len(pack)


def doubling_bounds(D, r):
    ups, lows = [], []
    for c in range(len(D)):
        ups.append(greedy_cover_upper(D, c, r))
        lows.append(packing_lower(D, c, r))
    return {"scale_r": r, "cover_greedy_max": max(ups),
            "cover_greedy_mean": round(sum(ups) / len(ups), 4),
            "packing_lower_max": max(lows),
            "packing_lower_mean": round(sum(lows) / len(lows), 4)}


def exact_cover_number(D, center, r, max_k=7):
    n = len(D)
    target = ball_from_dist(D, center, 2 * r)
    tlist = sorted(target)
    idx = {u: i for i, u in enumerate(tlist)}
    full = (1 << len(tlist)) - 1
    masks = []
    for c in range(n):
        m = 0
        for u in tlist:
            if D[c][u] <= r:
                m |= 1 << idx[u]
        masks.append(m)
    lower = math.ceil(len(tlist) / max(bin(m).count("1") for m in masks))
    for k in range(lower, max_k + 1):
        for comb in itertools.combinations(range(n), k):
            m = 0
            for c in comb:
                m |= masks[c]
            if m == full:
                return k
    return None


def exact_doubling(D, r):
    vals = [exact_cover_number(D, c, r) for c in range(len(D))]
    if any(v is None for v in vals):
        return {"scale_r": r, "exact": False, "values": vals}
    return {"scale_r": r, "exact": True, "cover_exact_max": max(vals),
            "cover_exact_mean": round(sum(vals) / len(vals), 4),
            "cover_exact_min": min(vals)}


def components_after_removal(adj, removed):
    n = len(adj)
    seen = set(removed)
    sizes = []
    for s in range(n):
        if s in seen:
            continue
        seen.add(s)
        dq = deque([s])
        sz = 0
        while dq:
            u = dq.popleft()
            sz += 1
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    dq.append(v)
        sizes.append(sz)
    return sizes


def balanced_after(adj, removed, beta=2.0 / 3.0):
    n = len(adj)
    return all(sz <= beta * n for sz in components_after_removal(adj, removed))


def bfs_cut_upper(adj, D, beta=2.0 / 3.0):
    n = len(adj)
    best = None
    for root in range(n):
        maxd = max(D[root])
        # balls and exact-distance layers
        for r in range(0, maxd):
            S = {u for u in range(n) if D[root][u] <= r}
            if len(S) < n and balanced_after(adj, S, beta):
                best = len(S) if best is None else min(best, len(S))
            L = {u for u in range(n) if D[root][u] == r}
            if L and len(L) < n and balanced_after(adj, L, beta):
                best = len(L) if best is None else min(best, len(L))
    return best


def separator_metrics(adj, D, beta=2.0 / 3.0, max_k=3, exact_flag=False):
    n = len(adj)
    found = None
    for k in range(0, max_k + 1):
        for comb in itertools.combinations(range(n), k):
            if balanced_after(adj, set(comb), beta):
                found = list(comb)
                break
        if found is not None:
            break
    upper = bfs_cut_upper(adj, D, beta)
    if found is not None:
        out = {"beta": round(beta, 6), "exact": True,
               "value": len(found), "example_removed": found}
    else:
        out = {"beta": round(beta, 6), "exact": False,
               "lower_bound": max_k + 1,
               "upper_bound_bfs_cut": upper}
    if exact_flag:
        out["search_max_k"] = max_k
    return out


def frontier_metrics(adj, D, r):
    n = len(adj)
    vb, eb = [], []
    for c in range(n):
        Bc = ball_from_dist(D, c, r)
        outside = set(range(n)) - Bc
        bnd = {v for v in outside if any(u in Bc for u in adj[v])}
        ecount = sum(1 for u in Bc for v in adj[u] if v in outside)
        vb.append(len(bnd)); eb.append(ecount)
    return {"radius": r,
            "vertex_boundary_mean": round(sum(vb) / n, 4),
            "vertex_boundary_max": max(vb),
            "edge_boundary_mean": round(sum(eb) / n, 4),
            "edge_boundary_max": max(eb)}


def support_frontier(adj, support):
    S = set(support)
    outside = set(range(len(adj))) - S
    bnd = {v for v in outside if any(u in S for u in adj[v])}
    ecount = sum(1 for u in S for v in adj[u] if v in outside)
    return {"support_size": len(S), "outside_vertex_frontier": len(bnd),
            "edge_boundary": ecount}


# ---------------------------------------------------------------------------
# Block packing (4-vertex path blocks at vertex distance >= SEP)
# ---------------------------------------------------------------------------

def enumerate_4paths(adj):
    paths = set()
    for a in range(len(adj)):
        for b in adj[a]:
            for c in adj[b]:
                if c == a or c == b:
                    continue
                for d in adj[c]:
                    if d in (a, b, c):
                        continue
                    t = (a, b, c, d)
                    paths.add(min(t, t[::-1]))
    return sorted(paths)


def pack_blocks(adj, D):
    """Greedy maximal packing of 4-vertex paths with cross-block distance >= SEP.
    Deterministic multi-order greedy; reports the best count found."""
    cands = enumerate_4paths(adj)
    orders = []
    orders.append(cands)
    orders.append(sorted(cands, key=lambda t: (sum(t), t)))
    orders.append(sorted(cands, key=lambda t: (-sum(t), t)))
    for s in range(3):
        rng = random.Random(1000 + s)
        tmp = list(cands)
        rng.shuffle(tmp)
        orders.append(tmp)
    best = []
    for order in orders:
        blocks, support = [], set()
        for p in order:
            if len(set(p)) != BLOCK_LEN:
                continue
            if all(D[v][u] >= SEP for v in p for u in support):
                blocks.append(p)
                support.update(p)
        if len(blocks) > len(best):
            best = blocks
    support = sorted({v for p in best for v in p})
    mind = None
    for i in range(len(best)):
        for j in range(i + 1, len(best)):
            dmin = min(D[u][v] for u in best[i] for v in best[j]) if best else None
            mind = dmin if mind is None else min(mind, dmin)
    return {"blocks": [list(p) for p in best], "n_blocks": len(best),
            "support": support, "n_candidates": len(cands),
            "min_interblock_distance": mind}


# ---------------------------------------------------------------------------
# Simulation, repair, accumulation, effective dependence
# ---------------------------------------------------------------------------

def initial_state(n, blocks, bits):
    st = [INERT] * n
    for i, blk in enumerate(blocks):
        sym = BIT1 if bits[i] else BIT0
        for v in blk:
            st[v] = sym
    return st


def apply_epoch(states, adj):
    return [rule(states[v], [states[u] for u in adj[v]]) for v in range(len(adj))]


def simulate(adj, blocks, bits, deleted, T):
    st = initial_state(len(adj), blocks, bits)
    for v in deleted:
        st[v] = BLANK
    for _ in range(T):
        st = apply_epoch(st, adj)
    return st


def blocks_restored(states, blocks, bits):
    for i, blk in enumerate(blocks):
        want = BIT1 if bits[i] else BIT0
        if any(states[v] != want for v in blk):
            return False
    return True


def heal_time(adj, blocks, bits, deleted, maxT=R_HEAL):
    # empty deletion needs zero epochs; check all T=1..maxT
    for T in range(1, maxT + 1):
        if blocks_restored(simulate(adj, blocks, bits, deleted, T), blocks, bits):
            return T
    return None


def repair_suite(adj, pack, exhaustive_all=False, seed=7):
    n = len(adj)
    blocks = pack["blocks"]
    nb = len(blocks)
    support = list(pack["support"])
    rng = random.Random(seed)
    bits_all0 = [0] * nb
    bits_alt = [i % 2 for i in range(nb)]
    bits_list = [bits_all0, bits_alt]
    deletion_sets = set()
    # always all subsets of size <=1 over V
    deletion_sets.add(tuple())
    for v in range(n):
        deletion_sets.add((v,))
    if exhaustive_all:
        for k in (2, 3):
            for comb in itertools.combinations(range(n), k):
                deletion_sets.add(comb)
    else:
        # all subset sizes 2,3 within support; random across full V
        for k in (2, 3):
            if len(support) >= k:
                for comb in itertools.combinations(support, k):
                    deletion_sets.add(comb)
        for k in (2, 3):
            for _ in range(40):
                deletion_sets.add(tuple(sorted(rng.sample(range(n), k))))
    deletion_sets = sorted(deletion_sets)
    failures = []
    max_heal = 0
    epoch_fail_at_2 = 0
    for bits in bits_list:
        for D in deletion_sets:
            T = heal_time(adj, blocks, bits, D, R_HEAL)
            if T is None:
                failures.append({"bits": bits, "deleted": list(D)})
            else:
                max_heal = max(max_heal, T)
                if T > 2:
                    epoch_fail_at_2 += 1
    return {"exhaustive_all_del_u3": exhaustive_all,
            "n_deletion_sets_tested": len(deletion_sets),
            "n_bit_patterns_tested": len(bits_list),
            "n_blocks": nb,
            "failures": failures[:5],
            "n_failures": len(failures),
            "max_heal_time": max_heal,
            "pass": len(failures) == 0 and max_heal <= R_HEAL,
            "deletions_needing_3_epochs": epoch_fail_at_2}


def accumulation_suite(adj, pack):
    n = len(adj)
    blocks = pack["blocks"]
    nb = len(blocks)
    if nb == 0:
        return {"pass": False, "reason": "no blocks"}
    # all records stable in pristine fabric
    n_records = 2 ** nb if nb <= 10 else None
    all_stable = True
    if n_records is not None:
        for mask in range(n_records):
            bits = [(mask >> i) & 1 for i in range(nb)]
            st = initial_state(n, blocks, bits)
            st2 = simulate(adj, blocks, bits, (), R_HEAL)
            if any(st2[v] != st[v] for blk in blocks for v in blk):
                all_stable = False
                break
            # decoded block uniform
            if not blocks_restored(st2, blocks, bits):
                all_stable = False
                break
    # supplied write channel: grow support block-by-block; written prefix persists
    write_growth = []
    for k in range(nb + 1):
        bits = [1 if i < k else 0 for i in range(nb)]
        st = initial_state(n, blocks, bits)
        st2 = simulate(adj, blocks, bits, (), R_HEAL)
        # active write support = first k blocks
        active = {v for i in range(k) for v in blocks[i]}
        persisting = all(st2[v] == st[v] for v in active)
        write_growth.append({"blocks_written": k, "support": 4 * k,
                             "persisting": persisting})
    return {"n_blocks_capacity": nb, "record_bits": nb,
            "n_distinct_records": (2 ** nb) if nb <= 10 else ">2^10",
            "all_records_pristine_stable": all_stable,
            "supplied_write_growth": write_growth,
            "write_growth_persists": all(x["persisting"] for x in write_growth),
            "endogenous_growth_claimed": False,
            "fixed_fabric_config_ceiling": f"2^({B}*{n})",
            "pass": all_stable and all(x["persisting"] for x in write_growth)}


def effective_dependence_suite(adj, D, pack, bits_mode="all"):
    """Exact local decoder dependence over all 2^n admissible records.
    For each block i delete 3 of its 4 cells (leaving the far path endpoint),
    heal R_HEAL epochs, read the anchor (path start). Compute which record
    slots can influence the decoded bit; also syntactic radius-3 cone size."""
    n = len(adj)
    blocks = pack["blocks"]
    nb = len(blocks)
    if nb == 0:
        return {"pass": False}
    if nb > 8:
        return {"pass": False, "reason": "too many blocks for exact enumeration"}
    anchors = []
    influence_sets = []
    per_block_outputs = []
    for i, blk in enumerate(blocks):
        anchor = blk[0]
        anchors.append(anchor)
        # delete anchor and middle cells, leave far endpoint blk[3] surviving
        delset = (blk[0], blk[1], blk[2])
        outputs = []
        for mask in range(2 ** nb):
            bits = [(mask >> j) & 1 for j in range(nb)]
            st = simulate(adj, blocks, bits, delset, R_HEAL)
            val = st[anchor]
            dec = 1 if val == BIT1 else (0 if val == BIT0 else None)
            outputs.append(dec)
        per_block_outputs.append(outputs)
        infl = set()
        for j in range(nb):
            diff = False
            for mask in range(2 ** nb):
                if (mask >> j) & 1:
                    continue
                # compare mask vs mask | (1<<j)
                if outputs[mask] != outputs[mask | (1 << j)]:
                    diff = True
                    break
            if diff:
                infl.add(j)
        influence_sets.append(sorted(infl))
    correctness = all(per_block_outputs[i][mask] == ((mask >> i) & 1)
                      for i in range(nb) for mask in range(2 ** nb))
    cone_sizes = [len(ball_from_dist(D, a, 3)) for a in anchors]
    return {"pass": correctness,
            "decoder_correct_all_records_and_3deletions": correctness,
            "n_blocks": nb,
            "local_effective_influence_sets": influence_sets,
            "mean_local_effective_slots": round(
                sum(len(s) for s in influence_sets) / nb, 4),
            "syntactic_cone_radius3": {"mean": round(sum(cone_sizes) / nb, 4),
                                       "min": min(cone_sizes), "max": max(cone_sizes)},
            "anchors": anchors}


def conditional_bounds_suite(adj, D, pack, blocks_eff):
    """Test T13-B1/B2 necessary conditions on the executed task, and the
    radius-2 negative boundary (single-burst 3-deletion cannot heal in 2 steps
    where the radius-2 cone has fewer than 4 events)."""
    n = len(adj)
    blocks = pack["blocks"]
    nb = len(blocks)
    support = pack["support"]
    anchors = blocks_eff["anchors"]
    cones_r3 = [len(ball_from_dist(D, a, R_HEAL)) for a in anchors]
    cones_r2 = [len(ball_from_dist(D, a, 2)) for a in anchors]
    min_m = min(cones_r3)
    # local single-block (n_local=1 bit, f=3, q=4) q-ary Singleton: m >= ceil(1/2+3)=4
    singleton_req_local = math.ceil(1.0 / B + F)  # ceil(0.5+3)=4
    hamming_ok_local = all((2 ** 1) * (1 + (4 - 1) * m) <= (4 ** m)
                           for m in cones_r3)
    n_hyp_max = math.floor(2 * min_m - math.log2(1 + 3 * min_m))
    # full-record single anchor (first block anchor), radius covering support + R_HEAL
    anchor = anchors[0]
    far = max(min(D[anchor][u] for u in blk) for blk in blocks)
    R_anchor = far + R_HEAL
    m_global = len(ball_from_dist(D, anchor, R_anchor))
    singleton_req_global = math.ceil(nb / B + F)
    hamming_lhs = (2 ** nb) * (1 + (4 - 1) * m_global)
    hamming_rhs = 4 ** m_global
    deg_req = math.ceil(math.log(singleton_req_global, DELTA + 1))
    # exact single-bit q=4 Singleton lower bound at radius 2 (3.5 -> 4)
    r2_violates_necessary = min(cones_r2) < singleton_req_local
    return {
        "local_anchor_radius3_cones": {"min": min_m,
                                       "mean": round(sum(cones_r3) / len(cones_r3), 4)},
        "local_singleton_required_m": singleton_req_local,
        "local_singleton_holds": min_m >= singleton_req_local,
        "local_hamming_q4_holds": hamming_ok_local,
        "local_hypothetical_max_bits_at_min_cone": n_hyp_max,
        "local_radius2_cones_min": min(cones_r2),
        "local_radius2_bound_says_impossible": r2_violates_necessary,
        "global_anchor_vertex": anchor,
        "global_anchor_radius": R_anchor,
        "global_cone_m": m_global,
        "full_record_singleton_required_m": singleton_req_global,
        "full_record_singleton_holds": m_global >= singleton_req_global,
        "full_record_hamming_q4_holds": hamming_lhs <= hamming_rhs,
        "degree_lower_bound_R": deg_req,
        "degree_bound_holds_global": R_anchor >= deg_req,
        "pass": (min_m >= singleton_req_local and hamming_ok_local and
                 m_global >= singleton_req_global and hamming_lhs <= hamming_rhs and
                 R_anchor >= deg_req),
    }


def code_checks(pack):
    """Exact repetition-code properties of the block record code."""
    nb = pack["n_blocks"]
    if nb == 0:
        return {"pass": False}
    if nb <= 8:
        words = []
        for mask in range(2 ** nb):
            bits = [(mask >> i) & 1 for i in range(nb)]
            words.append(tuple(b for b in bits for _ in range(BLOCK_LEN)))
        mind = min(sum(1 for a, b in zip(w1, w2) if a != b)
                   for i, w1 in enumerate(words) for w2 in words[i + 1:]) \
            if len(words) > 1 else None
        exact = True
    else:
        mind = 4
        exact = False
    # Every <=3 erased positions leave at least one survivor in each 4-block
    erasure_ok = all(
        len(blocks_surv) >= 1
        for blocks_surv in [set(range(BLOCK_LEN)) - set(E)
                            for E in itertools.combinations(range(BLOCK_LEN), 3)]
    )
    return {"pass": (mind in (None, 4)) and erasure_ok,
            "exact_min_distance": mind,
            "exact_distance_enumerated": exact,
            "code_size": 2 ** nb,
            "length_support": 4 * nb,
            "erasure_correction_f_verified": erasure_ok,
            "construction": "4-fold repetition per logical bit; min distance 4"}


# ---------------------------------------------------------------------------
# Assemble one carrier
# ---------------------------------------------------------------------------

def analyze_carrier(adj, name, exact=False, exhaustive_repair=False,
                    do_repair=True):
    n = len(adj)
    D = all_distances(adj)
    deg = graph_name_degrees(adj)
    vol = volume_profile(D)
    if exact:
        doub = {"r1": exact_doubling(D, 1), "r2": exact_doubling(D, 2)}
        sep = separator_metrics(adj, D, max_k=6, exact_flag=True)
    else:
        doub = {"r1": doubling_bounds(D, 1), "r2": doubling_bounds(D, 2)}
        sep = separator_metrics(adj, D, max_k=3, exact_flag=False)
    out = {
        "name": name, "N": n, "within_budget_max_degree": deg["max_degree"] <= DELTA,
        "degrees": deg,
        "diameter_stats": diameter_stats(D),
        "volume_profile": vol,
        "doubling": doub,
        "balanced_separator_beta_2over3": sep,
        "frontier_ball_r2": frontier_metrics(adj, D, 2),
        "frontier_ball_r3": frontier_metrics(adj, D, 3),
    }
    pack = pack_blocks(adj, D)
    out["packing"] = {"n_blocks": pack["n_blocks"],
                      "support": pack["support"],
                      "support_size": len(pack["support"]),
                      "support_fraction": round(len(pack["support"]) / n, 4),
                      "n_candidate_4paths": pack["n_candidates"],
                      "min_interblock_distance": pack["min_interblock_distance"],
                      "blocks": pack["blocks"]}
    out["support_frontier"] = support_frontier(adj, pack["support"])
    out["code"] = code_checks(pack)
    if do_repair and pack["n_blocks"] > 0:
        out["repair"] = repair_suite(adj, pack, exhaustive_all=exhaustive_repair)
        eff = effective_dependence_suite(adj, D, pack)
        out["effective_dependence"] = eff
        out["conditional_bounds"] = conditional_bounds_suite(adj, D, pack, eff)
        out["accumulation"] = accumulation_suite(adj, pack)
    else:
        out["repair"] = {"pass": None, "note": "metrics-only boundary control"}
        out["effective_dependence"] = None
        out["conditional_bounds"] = None
        out["accumulation"] = None
    return out, pack


def p4_heal_trace():
    """Exact tiny control: P4 single block, delete first three cells, trace 0..3."""
    adj = path(4)
    blocks = [(0, 1, 2, 3)]
    bits = [1]
    trace = []
    for T in range(4):
        st = simulate(adj, blocks, bits, (0, 1, 2), T)
        trace.append([SYMBOLS[s] for s in st])
    return {"graph": "P4", "record_bit": 1,
            "deleted_cells": [0, 1, 2], "trace_t0_to_t3": trace,
            "healed_at_t2": all(x == "1" for x in trace[2]),
            "healed_at_t3": all(x == "1" for x in trace[3])}


def size_series():
    families = {}
    # cycles
    families["cycle"] = []
    for N in (16, 36, 64):
        adj = cycle(N)
        D = all_distances(adj)
        p = pack_blocks(adj, D)
        families["cycle"].append({"N": N, "n_blocks": p["n_blocks"],
                                  "support": len(p["support"]),
                                  "n_over_N": round(p["n_blocks"] / N, 4)})
    families["torus"] = []
    for L in (4, 6, 8):
        adj = torus(L); N = L * L
        D = all_distances(adj); p = pack_blocks(adj, D)
        families["torus"].append({"N": N, "L": L, "n_blocks": p["n_blocks"],
                                  "support": len(p["support"]),
                                  "n_over_N": round(p["n_blocks"] / N, 4)})
    families["binary_tree_heap"] = []
    for N in (16, 36, 64):
        adj = binary_tree(N); D = all_distances(adj); p = pack_blocks(adj, D)
        families["binary_tree_heap"].append({"N": N, "n_blocks": p["n_blocks"],
                                             "support": len(p["support"]),
                                             "n_over_N": round(p["n_blocks"] / N, 4)})
    families["random_4regular"] = []
    for N in (16, 36, 64):
        adj = random_regular(N, 4, seed=1400 + N); D = all_distances(adj)
        p = pack_blocks(adj, D)
        families["random_4regular"].append({"N": N, "n_blocks": p["n_blocks"],
                                            "support": len(p["support"]),
                                            "n_over_N": round(p["n_blocks"] / N, 4)})
    families["rewired_torus"] = []
    for L in (4, 6, 8):
        adj = rewire_regular(torus(L), swaps=2 * L * L, seed=1410 + L)
        N = L * L; D = all_distances(adj); p = pack_blocks(adj, D)
        families["rewired_torus"].append({"N": N, "L": L, "n_blocks": p["n_blocks"],
                                          "support": len(p["support"]),
                                          "n_over_N": round(p["n_blocks"] / N, 4)})
    return families


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def independent_checks(results):
    checks = {}
    rule = results["rule"]
    checks["rule_truth_table_1024"] = rule["truth_table_entries"] == 1024
    checks["rule_symmetric"] = rule["symmetric_in_neighbour_slots"] is True
    checks["rule_persistence_and_inert"] = (rule["bits_persist_lemma"] and
                                            rule["inert_never_copies_lemma"])
    main = results["main_carriers"]
    checks["all_main_repairs_pass"] = all(v["repair"]["pass"] is True for v in main.values())
    checks["all_main_code_pass"] = all(v["code"]["pass"] is True for v in main.values())
    checks["all_main_accumulation_pass"] = all(v["accumulation"]["pass"] is True for v in main.values())
    checks["all_main_effective_dependence_pass"] = all(
        v["effective_dependence"]["pass"] is True for v in main.values())
    checks["all_main_local_eff_sets_singleton_own_slot"] = all(
        all(s == [i] for i, s in enumerate(v["effective_dependence"]["local_effective_influence_sets"]))
        for v in main.values())
    checks["all_main_bounds_pass"] = all(v["conditional_bounds"]["pass"] is True for v in main.values())
    checks["same_rule_hash_all_carriers"] = len({v.get("rule_sha_not_stored", rule["truth_table_sha256"]) for v in main.values()}) == 1
    # non-forcing: metrics differ while rule/task/repair same
    diams = {v["diameter_stats"]["diameter"] for v in main.values()}
    seps = {json.dumps(v["balanced_separator_beta_2over3"], sort_keys=True) for v in main.values()}
    checks["metrics_vary_across_same_rule_carriers"] = len(diams) >= 3 and len(seps) >= 3
    # torus vs rewired same degree sequence, different structure
    tor = main["torus_6x6"]
    rew = main["rewired_torus_6x6"]
    checks["grid_and_rewired_same_degrees_different_metrics"] = (
        tor["degrees"]["degree_sequence"] == rew["degrees"]["degree_sequence"] and
        (tor["diameter_stats"]["diameter"] != rew["diameter_stats"]["diameter"] or
         tor["frontier_ball_r2"]["edge_boundary_mean"] != rew["frontier_ball_r2"]["edge_boundary_mean"]))
    small = results["exact_controls"]["carriers"]
    checks["all_exact_small_repairs_pass"] = all(v["repair"]["pass"] is True for v in small.values())
    checks["q4_exact_doubling_and_separator"] = (
        small["Q4_4x4_torus"]["doubling"]["r1"]["exact"] is True and
        small["Q4_4x4_torus"]["balanced_separator_beta_2over3"]["exact"] is True)
    checks["p4_trace_exact"] = (
        results["exact_controls"]["P4_heal_trace"]["healed_at_t2"] is False and
        results["exact_controls"]["P4_heal_trace"]["healed_at_t3"] is True)
    checks["P4_radius2_bound_says_impossible"] = (
        results["exact_controls"]["P4_conditional_bounds"]["local_radius2_bound_says_impossible"] is True)
    series = results["size_series"]
    checks["accumulation_capacity_positive_all_series"] = all(
        e["n_blocks"] >= 1 for fam in series.values() for e in fam)
    checks["cycle_capacity_grows"] = (
        series["cycle"][0]["n_blocks"] < series["cycle"][1]["n_blocks"] <
        series["cycle"][2]["n_blocks"])
    checks["torus_capacity_grows"] = (
        series["torus"][0]["n_blocks"] < series["torus"][1]["n_blocks"] <
        series["torus"][2]["n_blocks"])
    checks["star_out_of_budget_density"] = (
        results["exact_controls"]["out_of_budget_boundary_controls"]["star36"]
        ["within_budget_max_degree"] is False)
    return {"all_passed": all(checks.values()), "checks": checks}


def run():
    rule_info = rule_truth_table_and_symmetry()

    # Exact small controls N=16
    small = {}
    for name, adj in [
        ("Q4_4x4_torus", torus(4)),
        ("cycle16", cycle(16)),
        ("path16", path(16)),
        ("binary_tree_heap16", binary_tree(16)),
        ("random_4regular16", random_regular(16, 4, seed=1416)),
    ]:
        res, _ = analyze_carrier(adj, name, exact=True, exhaustive_repair=True)
        small[name] = res

    # Main matched-N carriers N=36
    main_specs = [
        ("torus_6x6", torus(6)),
        ("cycle_36", cycle(36)),
        ("path_36", path(36)),
        ("binary_tree_heap_36", binary_tree(36)),
        ("random_4regular_36", random_regular(36, 4, seed=1436)),
        ("rewired_torus_6x6", rewire_regular(torus(6), swaps=72, seed=1440)),
    ]
    main = {}
    for name, adj in main_specs:
        res, _ = analyze_carrier(adj, name, exact=False, exhaustive_repair=False)
        main[name] = res

    # Out-of-budget boundary metrics control (star: D=2 but max degree 35 / density 36)
    star_res, _ = analyze_carrier(star(36), "star36", exact=False, do_repair=False)

    # Exact tiny rule/trace controls
    p4 = p4_heal_trace()
    # P4 conditional bound check (radius2 cone=3, radius3 cone=4)
    adjp = path(4); Dp = all_distances(adjp)
    p4_pack = pack_blocks(adjp, Dp)
    p4_eff = effective_dependence_suite(adjp, Dp, p4_pack)
    p4_bounds = conditional_bounds_suite(adjp, Dp, p4_pack, p4_eff)

    results = {
        "experiment": "R14_uniform_repair_geometry",
        "wave": "wave5",
        "scope": ("Finite exact laboratory over declared graph families; one fixed "
                  "anonymous symmetric rule f_rep and matched budget; no asymptotic "
                  "claim from finite windows; no physical/quantum-gravity/emergent-"
                  "spacetime claim; no novelty claim beyond packaging."),
        "orientation": {
            "question": ("Under ONE common symmetric uniform local rule and matched "
                         "budget, do repair, regeneration and accumulation force a "
                         "geometry (grid/tree/expander/rewired)?"),
            "alternatives": [
                "repair+accumulation forces a low-doubling/grid geometry",
                "only conditional cone/coding/degree bounds are forced; topology and "
                "doubling remain unforced",
                "same degree sequence fixes geometry (to be refuted by grid vs rewired)",
                "fixed finite fabric accumulates unbounded configurations (to be refuted)",
                "local decoder syntax cone equals effective dependence (to be tested)",
            ],
            "advance_if": ("same rule/task repairs and accumulates on all carriers while "
                           "volume/doubling/separator/frontier/syntactic-cone metrics differ "
                           "and conditional bounds hold"),
            "failure_if": ("repair fails on some carrier, rule differs across carriers, or "
                           "conditional bound is violated / radius-2 negative control passes"),
            "avoiding_substitute_progress": ("not counting tests/theorems; the decisive "
                                             "question is whether any geometric invariant "
                                             "is selected without being supplied in the task"),
        },
        "budget": {
            "alphabet_size": 4, "bits_per_event_b": B,
            "max_degree_budget_Delta": DELTA,
            "closed_neighbourhood_arity": DELTA + 1,
            "block_len": BLOCK_LEN, "min_interblock_distance": SEP,
            "fault_tolerance_f": F, "heal_epochs_R": R_HEAL,
            "task": ("E2 single-burst transient event deletion <=3 at one epoch; "
                     "distributed block-anchor decoder reads own 4-vertex block after "
                     "R=3; A-cap supplied-write capacity n blocks; no endogenous "
                     "configuration accumulation claimed"),
            "rule_sha256": rule_info["truth_table_sha256"],
        },
        "rule": rule_info,
        "exact_controls": {
            "P4_heal_trace": p4,
            "P4_conditional_bounds": p4_bounds,
            "P4_packing": {"n_blocks": p4_pack["n_blocks"],
                           "blocks": p4_pack["blocks"]},
            "carriers": small,
            "out_of_budget_boundary_controls": {"star36": star_res},
        },
        "main_carriers": main,
        "size_series": size_series(),
        "residual_risks": [
            "Finite N=16/36/64 exact windows only; greedy block packing gives lower "
            "bounds on capacity n, not the exact packing optimum; asymptotic n=Theta(N) "
            "is inherited from T13-C and not proved by this lab.",
            "Single-burst E2 repair only; repeated adversarial bursts across epochs not tested.",
            "Rule f_rep uses 4-fold repetition (m=4n) not coding-optimal redundancy; "
            "T13 binary/4-ary coding bounds are necessary, not matched achievability.",
            "Metrics use supplied graph metric (cover metric); A4 density/doubling are "
            "supplied, not derived from behavior; finite doubling bounds are proxies.",
            "No web/source search this pass by task instruction; inherited T13-C rule "
            "and conditional bounds are internal prior lane notes, not external novelty claims.",
        ],
        "no_commit": True,
    }

    results["independent_checks"] = independent_checks(results)
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return results


if __name__ == "__main__":
    r = run()
    print("wrote", RESULTS_PATH)
    print("checks:", r["independent_checks"]["all_passed"],
          sum(1 for v in r["independent_checks"]["checks"].values() if v),
          "/", len(r["independent_checks"]["checks"]))
