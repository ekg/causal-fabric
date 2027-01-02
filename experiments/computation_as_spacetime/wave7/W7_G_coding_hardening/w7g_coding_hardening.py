#!/usr/bin/env python3
"""
W7-G: coding-optimal bounds, exact binary erasure tables for f=4/6,
and classification of repeated-fault hardening under fixed local rules.

Wave-7 lane W7-G (Computation as Spacetime). Stdlib only, deterministic.
Writes results.json next to this script.

No prior files are modified. No commit. No physical/geometry claim.
Evidence labels used in the note:
  [H] proof in W7-G note
  [E] exact finite computation in this lab
  [R] curated database record read this pass (Brouwer / codetables.de)
  [P] primary source read this pass (Guruswami notes; Error Correction Zoo;
      Gacs arXiv abstract)
  [I] inherited from W6-C / W6_CORRECTIONS_T11_T13 / T13 / R14 read this pass
"""
import hashlib
import json
import math
import os
import random
from fractions import Fraction
from itertools import combinations, product

HERE = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------------------
# Symbols: 0 = blank (deleted), 1 = inert I, 2 = bit 0, 3 = bit 1
# ----------------------------------------------------------------------------
BLANK, INERT, BIT0, BIT1 = 0, 1, 2, 3
SYMBOLS = {BLANK: "\u22a5", INERT: "I", BIT0: "0", BIT1: "1"}


# ----------------------------------------------------------------------------
# Local rules
# ----------------------------------------------------------------------------
def rule_threshold(t):
    """Threshold-t majority rule T_t.

    self bit persists; self inert persists; self blank: let z,o be counts
    of bit-0/bit-1 neighbours; if z+o >= t output majority (tie -> 0),
    else output INERT. Ignores all non-bit neighbour symbols (count-blind).
    """
    def rule(self_sym, neigh):
        if self_sym == BIT0 or self_sym == BIT1:
            return self_sym
        if self_sym == INERT:
            return INERT
        z = sum(1 for x in neigh if x == BIT0)
        o = sum(1 for x in neigh if x == BIT1)
        if z + o >= t:
            return BIT1 if o > z else BIT0
        return INERT
    return rule


def rule_C(self_sym, neigh):
    """Arity/blank-aware carrier-safe rule C (f >= 2 connected construction).

    self bit persists; self inert persists; self blank:
      b = #bit-valued neighbours, n = #non-bit neighbours;
      if b >= 2 or (b == 1 and n >= 2): output majority of bit neighbours
      (tie -> 0); else inert.
    """
    if self_sym == BIT0 or self_sym == BIT1:
        return self_sym
    if self_sym == INERT:
        return INERT
    b0 = sum(1 for x in neigh if x == BIT0)
    b1 = sum(1 for x in neigh if x == BIT1)
    b = b0 + b1
    n = len(neigh) - b
    if b >= 2 or (b == 1 and n >= 2):
        return BIT1 if b1 > b0 else BIT0
    return INERT


def rule_L(self_sym, neigh):
    """Leaf/arity-aware rule L (isolated K2 blocks with pendant leaves, f=1)."""
    if self_sym == BIT0 or self_sym == BIT1:
        return self_sym
    if self_sym == INERT:
        return INERT
    b0 = sum(1 for x in neigh if x == BIT0)
    b1 = sum(1 for x in neigh if x == BIT1)
    b = b0 + b1
    n = len(neigh) - b
    if b >= 1 and n >= 1:
        return BIT1 if b1 > b0 else BIT0
    return INERT


def rule_parity_f1(self_sym, neigh):
    """Symmetric parity rule for even-weight code on a clique, f=1."""
    if self_sym == BIT0 or self_sym == BIT1:
        return self_sym
    if self_sym == INERT:
        return INERT
    if any(x in (BLANK, INERT) for x in neigh):
        return INERT
    o = sum(1 for x in neigh if x == BIT1)
    return BIT1 if (o % 2) else BIT0


def truth_table_stats(rule, arity):
    """Enumerate all 4^arity ordered inputs (self distinguished), verify
    symmetry in neighbour slots and bit/inert persistence; hash canonical
    symmetric table."""
    entries = {}
    symmetry = True
    bit_persist = True
    inert_persist = True
    for self_sym in range(4):
        for neigh in product(range(4), repeat=arity - 1):
            out = rule(self_sym, list(neigh))
            key = (self_sym, tuple(sorted(neigh)))
            if key in entries and entries[key] != out:
                symmetry = False
            entries[key] = out
            if self_sym in (BIT0, BIT1) and out != self_sym:
                bit_persist = False
            if self_sym == INERT and out != INERT:
                inert_persist = False
    canon = [[list(k), entries[k]] for k in sorted(entries, key=lambda z: (z[0], z[1]))]
    blob = json.dumps({"arity": arity, "table": canon}, separators=(",", ":"), sort_keys=True)
    h = hashlib.sha256(blob.encode()).hexdigest()
    return {
        "arity": arity,
        "ordered_inputs": 4 ** arity,
        "symmetric_multisets": len(entries),
        "symmetric": symmetry,
        "bits_persist": bit_persist,
        "inert_persists": inert_persist,
        "sha256": h,
    }


# ----------------------------------------------------------------------------
# Graph utilities
# ----------------------------------------------------------------------------
def graph_from_edges(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        if u == v:
            continue
        adj[u].add(v)
        adj[v].add(u)
    return adj


def path_graph(n):
    return graph_from_edges(n, [(i, i + 1) for i in range(n - 1)])


def cycle_graph(n):
    return graph_from_edges(n, [(i, (i + 1) % n) for i in range(n)])


def torus_graph(L):
    edges = []
    n = L * L
    idx = lambda i, j: (i % L) * L + (j % L)
    for i in range(L):
        for j in range(L):
            if i + 1 < L:
                edges.append((idx(i, j), idx(i + 1, j)))
            if j + 1 < L:
                edges.append((idx(i, j), idx(i, j + 1)))
            else:
                # wrap column (gives degree 4 torus C_L x C_L)
                edges.append((idx(i, j), idx(i, 0)))
            if i + 1 == L:
                edges.append((idx(i, j), idx(0, j)))
    return graph_from_edges(n, edges)


def heap_tree_graph(n):
    edges = []
    for i in range(1, n):
        edges.append(((i - 1) // 2, i))
    return graph_from_edges(n, edges)


def prism_graph(n):
    """Cycle n/2 + matching i <-> i+n/2 (3-regular for even n)."""
    edges = []
    h = n // 2
    for i in range(h):
        edges.append((i, (i + 1) % h))
        edges.append((i + h, (i + 1) % h + h))
        edges.append((i, i + h))
    return graph_from_edges(n, edges)


def random_regular_graph(n, d, seed):
    """Deterministic configuration-model simple d-regular graph."""
    rng = random.Random(seed)
    for _ in range(10000):
        stubs = []
        for v in range(n):
            stubs.extend([v] * d)
        rng.shuffle(stubs)
        edges = set()
        ok = True
        for i in range(0, len(stubs), 2):
            u, v = stubs[i], stubs[i + 1]
            if u == v:
                ok = False
                break
            a, b = (u, v) if u < v else (v, u)
            if (a, b) in edges:
                ok = False
                break
            edges.add((a, b))
        if ok:
            return graph_from_edges(n, sorted(edges))
    raise RuntimeError("could not sample simple regular graph")


def adjacency_hash(adj):
    rows = []
    for i, nbrs in enumerate(adj):
        rows.append([i, sorted(nbrs)])
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def bfs_dist(adj, src):
    dist = [-1] * len(adj)
    dist[src] = 0
    q = [src]
    for v in q:
        for u in sorted(adj[v]):
            if dist[u] < 0:
                dist[u] = dist[v] + 1
                q.append(u)
    return dist


def diameter(adj):
    best = 0
    for v in range(len(adj)):
        d = bfs_dist(adj, v)
        if any(x < 0 for x in d):
            return None
        best = max(best, max(d))
    return best


def k_core(adj, k):
    """Return set of vertices in the k-core."""
    alive = set(range(len(adj)))
    changed = True
    while changed:
        changed = False
        for v in list(alive):
            deg = sum(1 for u in adj[v] if u in alive)
            if deg < k:
                alive.remove(v)
                changed = True
    return alive


def k_core_components(adj, core):
    seen = set()
    comps = []
    for s in sorted(core):
        if s in seen:
            continue
        stack = [s]
        seen.add(s)
        comp = []
        while stack:
            v = stack.pop()
            comp.append(v)
            for u in sorted(adj[v]):
                if u in core and u not in seen:
                    seen.add(u)
                    stack.append(u)
        comps.append(sorted(comp))
    return comps


def make_blowup(base_adj, f, force_pendant_all=False):
    """Improved block blow-up B'_f: K_{f+1} blocks, one port per incident
    base edge, length-2 connector path between adjacent ports. For f==2 every
    unported block vertex gets a pendant inert leaf (so every block vertex has
    one external inert neighbour). Optionally attach pendants to all unported
    block vertices for f>=3 too (used in some local checks)."""
    n = len(base_adj)
    m = f + 1
    if max((len(base_adj[v]) for v in range(n)), default=0) > m:
        raise ValueError("base degree exceeds f+1")
    adj = [set() for _ in range(n * m)]
    for i in range(n):
        for a in range(m):
            for b in range(a + 1, m):
                u, v = i * m + a, i * m + b
                adj[u].add(v)
                adj[v].add(u)
    used = [set() for _ in range(n)]
    port = {}
    for i in range(n):
        for k, j in enumerate(sorted(base_adj[i])):
            port[(i, j)] = i * m + k
            used[i].add(k)
    nxt = n * m
    for i in range(n):
        for j in sorted(base_adj[i]):
            if i < j:
                p, q = port[(i, j)], port[(j, i)]
                w1, w2 = nxt, nxt + 1
                nxt += 2
                adj.extend([set(), set()])
                adj[w1].update([p, w2])
                adj[w2].update([w1, q])
                adj[p].add(w1)
                adj[q].add(w2)
    attach_pendants = (f == 2) or force_pendant_all
    if attach_pendants:
        for i in range(n):
            for a in range(m):
                if a not in used[i]:
                    leaf = nxt
                    nxt += 1
                    adj.append(set())
                    v = i * m + a
                    adj[v].add(leaf)
                    adj[leaf].add(v)
    return adj, nxt, m


def min_block_distance(adj, n, m):
    """Min graph distance between distinct block-cell sets (block i cells)."""
    best = None
    # BFS from each block
    for i in range(n):
        src = set(range(i * m, (i + 1) * m))
        dist = {v: 0 for v in src}
        q = sorted(src)
        for v in q:
            for u in sorted(adj[v]):
                if u not in dist:
                    dist[u] = dist[v] + 1
                    q.append(u)
        for j in range(i + 1, n):
            d = min(dist[j * m + a] for a in range(m))
            best = d if best is None else min(best, d)
    return best


def update_state(state, adj, rule):
    return [rule(state[v], [state[u] for u in sorted(adj[v])]) for v in range(len(adj))]


def pristine_blowup(adj, n, m, bits):
    st = [INERT] * len(adj)
    for i in range(n):
        sym = BIT1 if bits[i] else BIT0
        for a in range(m):
            st[i * m + a] = sym
    return st


def decode_block_bits(state, n, m):
    """Supplied decoder from surviving block cells: majority of non-blank
    block cells; returns None if a block has no surviving bit cell."""
    bits = []
    for i in range(n):
        vals = [state[i * m + a] for a in range(m)]
        b0 = sum(1 for x in vals if x == BIT0)
        b1 = sum(1 for x in vals if x == BIT1)
        if b0 + b1 == 0:
            return None
        bits.append(1 if b1 > b0 else 0)
    return bits


def attacked_layer_decodable(state, n, m, bits):
    for i in range(n):
        vals = [state[i * m + a] for a in range(m)]
        b0 = sum(1 for x in vals if x == BIT0)
        b1 = sum(1 for x in vals if x == BIT1)
        if b0 + b1 == 0:
            return False
        if bits[i] == 0 and b1 > 0:
            return False
        if bits[i] == 1 and b0 > 0:
            return False
    return True


# ----------------------------------------------------------------------------
# Coding utilities
# ----------------------------------------------------------------------------
def hamming_weight(x):
    return sum(x)


def min_distance(code):
    if len(code) < 2:
        return None
    best = len(code[0])
    for i in range(len(code)):
        a = code[i]
        for j in range(i + 1, len(code)):
            b = code[j]
            d = sum(1 for x, y in zip(a, b) if x != y)
            if d < best:
                best = d
    return best


def code_hash(code):
    rows = [sorted(list(c)) for c in code]
    rows.sort()
    blob = json.dumps(rows, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()


def puncture_code(code, idx=0):
    return sorted({c[:idx] + c[idx + 1:] for c in code})


def shorten_code(code, idx=0):
    return sorted({c[:idx] + c[idx + 1:] for c in code if c[idx] == 0})


def enumerate_linear_code(gen_rows):
    k = len(gen_rows)
    n = len(gen_rows[0])
    words = []
    for mask in range(1 << k):
        w = [0] * n
        for i in range(k):
            if (mask >> i) & 1:
                w = [a ^ b for a, b in zip(w, gen_rows[i])]
        words.append(tuple(w))
    return sorted(set(words))


def v2_ball(m, t):
    return sum(math.comb(m, i) for i in range(0, min(t, m) + 1))


def ceil_div(a, b):
    return -((-a) // b)


def hamming_lower_r(n, f):
    """Smallest r >= 0 with 2^n V_2(n+r, floor(f/2)) <= 2^(n+r)."""
    t = f // 2
    for r in range(0, 200):
        m = n + r
        if (1 << n) * v2_ball(m, t) <= (1 << m):
            return r
    raise RuntimeError("hamming lower search bound")


def plotkin_lower_r(n, f):
    """Exact integer form of r >= 2(f+1)(1 - 2^-n) - n (Theorem W7-G-2)."""
    d = f + 1
    den = 1 << n
    num = 2 * d * (den - 1) - n * den
    return max(0, ceil_div(num, den))


def gv_entropy_rational_check(m, f):
    """Exact rational check V_2(m,f)*(4f)^f <= (11m)^f (e < 11/4)."""
    if f < 1 or f > m // 2:
        return None
    v = v2_ball(m, f)
    return v * (4 * f) ** f <= (11 * m) ** f


# Transcribed Brouwer table A_2(n,6), n=6..28 (2027-01-02 read).
A26 = {
    6: (2, 2), 7: (2, 2), 8: (2, 2), 9: (4, 4), 10: (6, 6), 11: (12, 12),
    12: (24, 24), 13: (32, 32), 14: (64, 64), 15: (128, 128), 16: (256, 256),
    17: (260, 340), 18: (512, 673), 19: (1024, 1237), 20: (2048, 2279),
    21: (3072, 4096), 22: (4096, 6941), 23: (8192, 13674),
    24: (16384, 24106), 25: (20480, 47538), 26: (40960, 84260),
    27: (81920, 157285), 28: (139264, 291269),
}
# A_2(n,8), n=8..28.
A28 = {
    8: (2, 2), 9: (2, 2), 10: (2, 2), 11: (2, 2), 12: (4, 4), 13: (4, 4),
    14: (8, 8), 15: (16, 16), 16: (32, 32), 17: (36, 36), 18: (64, 64),
    19: (128, 128), 20: (256, 256), 21: (512, 512), 22: (1024, 1024),
    23: (2048, 2048), 24: (4096, 4096), 25: (4096, 5421), 26: (4224, 9275),
    27: (8192, 17099), 28: (16384, 32151),
}


def A25_bounds(m):
    """Bounds on A_2(m,5) = A_2(m+1,6)."""
    if m <= 4:
        return (1, 1)
    if m == 5:
        return (2, 2)
    return A26.get(m + 1)


def A27_bounds(m):
    """Bounds on A_2(m,7) = A_2(m+1,8)."""
    if m <= 6:
        return (1, 1)
    if m == 7:
        return (2, 2)
    return A28.get(m + 1)


def r2_table_from_bounds(bounds_fn, max_n, max_r=40):
    out = {}
    for n in range(1, max_n + 1):
        target = 1 << n
        possible = None
        guaranteed = None
        for r in range(0, max_r + 1):
            b = bounds_fn(n + r)
            if b is None:
                break
            lo, hi = b
            if possible is None and hi >= target:
                possible = r
            if guaranteed is None and lo >= target:
                guaranteed = r
        if possible is None:
            out[str(n)] = {"r_possible_lower": None, "r_guaranteed_upper": None, "kind": "unknown"}
        elif possible == guaranteed:
            out[str(n)] = {
                "r": possible, "r_possible_lower": possible,
                "r_guaranteed_upper": guaranteed, "kind": "exact_database_range",
            }
        else:
            out[str(n)] = {
                "r": None, "r_possible_lower": possible,
                "r_guaranteed_upper": guaranteed, "kind": "interval",
            }
    return out


def octacode_nr():
    """Construct the octacode over Z4 and its Gray image (NR 16,256,6)."""
    G = [
        [1, 1, 2, 1, 3, 0, 0, 0],
        [1, 0, 1, 2, 1, 3, 0, 0],
        [1, 0, 0, 1, 2, 1, 3, 0],
        [1, 0, 0, 0, 1, 2, 1, 3],
    ]
    gray = {0: (0, 0), 1: (0, 1), 2: (1, 1), 3: (1, 0)}
    code = set()
    for a in product(range(4), repeat=4):
        cw = [sum(a[i] * G[i][j] for i in range(4)) % 4 for j in range(8)]
        bits = []
        for x in cw:
            bits.extend(gray[x])
        code.add(tuple(bits))
    code = sorted(code)
    # nonlinearity witness
    witness = None
    cset = set(code)
    for c in code:
        for d in code:
            x = tuple(a ^ b for a, b in zip(c, d))
            if x not in cset:
                witness = [list(c), list(d), list(x)]
                break
        if witness:
            break
    return code, witness


def qr_code_18_9_6():
    """Binary extended quadratic-residue code [18,9,6] from cyclic QR [17,9,5]."""
    def gf_mul(a, b, poly=0x11D):
        r = 0
        for _ in range(8):
            if b & 1:
                r ^= a
            hi = a & 0x80
            a = (a << 1) & 0xFF
            if hi:
                a ^= poly & 0xFF
            b >>= 1
        return r

    def gf_pow(a, e):
        r = 1
        for _ in range(e):
            r = gf_mul(r, a)
        return r

    def poly_mul(p, q):
        r = [0] * (len(p) + len(q) - 1)
        for i, a in enumerate(p):
            if a:
                for j, b in enumerate(q):
                    if b:
                        r[i + j] ^= gf_mul(a, b)
        return r

    alpha = 1
    for _ in range(15):
        alpha = gf_mul(alpha, 2)
    QR = sorted({(i * i) % 17 for i in range(1, 17)})
    g = [1]
    for r in QR:
        g = poly_mul(g, [gf_pow(alpha, r), 1])
    assert all(x in (0, 1) for x in g)
    gbits = [x & 1 for x in g]
    n = 17
    k = 9
    rows = []
    for i in range(k):
        row = [0] * n
        for j, c in enumerate(gbits):
            row[(i + j) % n] ^= c
        rows.append(row)
    cyclic = enumerate_linear_code(rows)
    ext = sorted({tuple(list(c) + [sum(c) % 2]) for c in cyclic})
    return cyclic, ext


def balanced_n2_code(d):
    """Linear [m,2,d] code with m = ceil(3d/2) (d>=1)."""
    if d % 2 == 0:
        x = y = z = d // 2
    else:
        x = (d + 1) // 2
        y = (d + 1) // 2
        z = (d - 1) // 2
    patterns = [(1, 0), (0, 1), (1, 1)]
    counts = [x, y, z]
    cols = []
    for p, c in zip(patterns, counts):
        cols.extend([p] * c)
    m = len(cols)
    weights = []
    for u in (1, 2, 3):
        uu = [(u >> i) & 1 for i in range(2)]
        w = sum(sum(a * b for a, b in zip(uu, p)) % 2 for p in cols)
        weights.append(w)
    return {"d": d, "m": m, "min_weight": min(weights), "weights": weights}


def simplex_repetition_code(n, d):
    """Linear [m,n,>=d] with each nonzero column of F_2^n repeated q=ceil(d/2^(n-1)) times."""
    q = ceil_div(d, 1 << (n - 1))
    allcols = [tuple((x >> i) & 1 for i in range(n)) for x in range(1, 1 << n)]
    cols = allcols * q
    m = len(cols)
    ws = []
    for u in range(1, 1 << n):
        uu = [(u >> i) & 1 for i in range(n)]
        ws.append(sum(sum(a * b for a, b in zip(uu, p)) % 2 for p in cols))
    return {"n": n, "d": d, "q": q, "m": m, "min_weight": min(ws), "expected_weight": q * (1 << (n - 1))}


def construct_10_3_5():
    patterns = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0),
                (1, 0, 1), (0, 1, 1), (1, 1, 1)]
    counts = [2, 2, 2, 1, 1, 1, 1]
    cols = []
    for p, c in zip(patterns, counts):
        cols += [p] * c
    # generator matrix columns: rows from patterns
    rows = [[cols[j][i] for j in range(len(cols))] for i in range(3)]
    return enumerate_linear_code(rows)


def construct_11_4_5():
    allcols = [tuple((x >> i) & 1 for i in range(4)) for x in range(1, 16)]
    remove = {(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (1, 1, 0, 0)}
    cols = [p for p in allcols if p not in remove]
    rows = [[cols[j][i] for j in range(len(cols))] for i in range(4)]
    return enumerate_linear_code(rows)


# ----------------------------------------------------------------------------
# Clique coding analysis helpers
# ----------------------------------------------------------------------------
def interval_set(a, r, s):
    """Possible number of 1s among s-1 neighbours after deleting r of them,
    given a 1s among the s-1 neighbours."""
    lo = max(0, a - r)
    hi = min(a, s - 1 - r)
    return set(range(lo, hi + 1)) if lo <= hi else set()


def clique_conflict_pair(x, y, s, f):
    """Return witness (v, r, overlap_count) if two codewords x,y require
    different outputs on identical symmetric local input; else None."""
    wx, wy = sum(x), sum(y)
    for v in range(s):
        if x[v] == y[v]:
            continue
        a = wx - x[v]
        b = wy - y[v]
        for r in range(0, f):
            ov = interval_set(a, r, s) & interval_set(b, r, s)
            if ov:
                return (v, r, sorted(ov)[0])
    return None


def clique_theorem_check(s, f):
    """Brute-force check for all distinct pairs on {0,1}^s, f>=2:
    |wt(x)-wt(y)| >= f+1  iff  no symmetric-rule conflict."""
    words = []
    for mask in range(1 << s):
        words.append(tuple((mask >> i) & 1 for i in range(s)))
    mismatches = []
    checked = 0
    for i in range(len(words)):
        x = words[i]
        wx = sum(x)
        for j in range(i + 1, len(words)):
            y = words[j]
            wy = sum(y)
            conflict = clique_conflict_pair(x, y, s, f) is not None
            safe = abs(wx - wy) >= f + 1
            checked += 1
            if safe == conflict:
                mismatches.append([list(x), list(y), conflict, abs(wx - wy)])
                if len(mismatches) >= 3:
                    break
        if len(mismatches) >= 3:
            break
    return {"s": s, "f": f, "pairs_checked": checked, "mismatches": mismatches}


# ----------------------------------------------------------------------------
# Producer
# ----------------------------------------------------------------------------
def main():
    checks = []

    def chk(name, cond, detail=""):
        checks.append({"name": name, "passed": bool(cond), "detail": detail})
        if not cond:
            raise AssertionError(f"check failed: {name} {detail}")

    # ---------------- Coding: exact tables and bounds ----------------
    r2_f4_db = r2_table_from_bounds(A25_bounds, 17)
    r2_f6_db = r2_table_from_bounds(A27_bounds, 13)

    # Hamming / Plotkin / Singleton lower bounds for f=4 table
    lower_table_f4 = {}
    for n in range(1, 18):
        h = hamming_lower_r(n, 4)
        p = plotkin_lower_r(n, 4)
        s = 4
        mb = max(h, p, s)
        tgt = 1 << n
        # verify r-1 infeasible per each applicable bound (when r_min possible known)
        entry = r2_f4_db[str(n)]
        if entry["r_possible_lower"] is not None:
            chk(f"f4 lower bound consistent n={n}", mb <= entry["r_possible_lower"],
                f"max lower {mb} <= r_possible {entry['r_possible_lower']}")
        lower_table_f4[str(n)] = {
            "hamming_lower": h,
            "plotkin_lower": p,
            "singleton_lower": s,
            "max_lower": mb,
        }
        # verify Hamming bound actually excludes r = h-1
        if h > 0:
            m = n + h - 1
            chk(f"hamming infeasible f4 n={n}", (1 << n) * v2_ball(m, 2) > (1 << m))
        # verify Plotkin exact integer inequality at r=p-1 if p>0 and condition
        if p > 0:
            m = n + p - 1
            d = 5
            if d > m / 2:
                chk(f"plotkin infeasible f4 n={n}", (1 << n) * (2 * d - m) > 2 * d,
                    f"M(2d-m) > 2d at m={m}")

    # Exactness / independently verified entries for f=4
    # n=1,2 all f formulas; n=5..8 Hamming lower + NR codes; n=9 Hamming + QR.
    nr_code, nr_nonlin_witness = octacode_nr()
    chk("NR size", len(nr_code) == 256)
    nr_dmin = min_distance(nr_code)
    chk("NR dmin 6", nr_dmin == 6)
    chk("NR nonlinear witness", nr_nonlin_witness is not None)

    P15 = puncture_code(nr_code, 0)          # (15,256,5)
    S14 = shorten_code(P15, 0)               # (14,128,5)
    S13 = shorten_code(S14, 0)               # (13,64,5)
    S12 = shorten_code(S13, 0)               # (12,32,5) Nadler
    T15 = shorten_code(nr_code, 0)           # (15,128,6)
    T14 = shorten_code(T15, 0)               # (14,64,6)
    T13 = shorten_code(T14, 0)               # (13,32,6)

    nr_derived = {
        "NR_16_256_6": {"n": 16, "size": len(nr_code), "dmin": nr_dmin, "hash": code_hash(nr_code)},
        "punctured_15_256_5": {"n": 15, "size": len(P15), "dmin": min_distance(P15), "hash": code_hash(P15)},
        "shortened_14_128_5": {"n": 14, "size": len(S14), "dmin": min_distance(S14), "hash": code_hash(S14)},
        "shortened_13_64_5": {"n": 13, "size": len(S13), "dmin": min_distance(S13), "hash": code_hash(S13)},
        "Nadler_12_32_5": {"n": 12, "size": len(S12), "dmin": min_distance(S12), "hash": code_hash(S12)},
        "shortened_15_128_6": {"n": 15, "size": len(T15), "dmin": min_distance(T15), "hash": code_hash(T15)},
        "shortened_14_64_6": {"n": 14, "size": len(T14), "dmin": min_distance(T14), "hash": code_hash(T14)},
        "shortened_13_32_6": {"n": 13, "size": len(T13), "dmin": min_distance(T13), "hash": code_hash(T13)},
    }
    for key, exp in [
        ("punctured_15_256_5", (15, 256, 5)), ("shortened_14_128_5", (14, 128, 5)),
        ("shortened_13_64_5", (13, 64, 5)), ("Nadler_12_32_5", (12, 32, 5)),
        ("shortened_15_128_6", (15, 128, 6)), ("shortened_14_64_6", (14, 64, 6)),
        ("shortened_13_32_6", (13, 32, 6)),
    ]:
        rec = nr_derived[key]
        chk(f"{key} params", (rec["n"], rec["size"], rec["dmin"]) == exp, str(rec))
    chk("NR nonlinear witness xor absent",
        tuple(nr_nonlin_witness[2]) not in set(nr_code))

    # QR [18,9,6] and derived [17,9,5], [16,8,5], [15,7,5]
    qr17, qr18 = qr_code_18_9_6()
    chk("QR 17 size", len(qr17) == 512)
    chk("QR 17 d 5", min_distance(qr17) == 5)
    chk("QR 18 size", len(qr18) == 512)
    chk("QR 18 d 6", min_distance(qr18) == 6)
    qr16 = shorten_code(qr17, 0)   # [16,8,5]
    qr15 = shorten_code(qr16, 0)   # [15,7,5]
    chk("QR16 params", (len(qr16), min_distance(qr16)) == (256, 5))
    chk("QR15 params", (len(qr15), min_distance(qr15)) == (128, 5))
    qr_info = {
        "QR_17_9_5": {"n": 17, "size": len(qr17), "dmin": 5, "hash": code_hash(qr17)},
        "QR_ext_18_9_6": {"n": 18, "size": len(qr18), "dmin": 6, "hash": code_hash(qr18)},
        "shortened_16_8_5": {"n": 16, "size": len(qr16), "dmin": 5, "hash": code_hash(qr16)},
        "shortened_15_7_5": {"n": 15, "size": len(qr15), "dmin": 5, "hash": code_hash(qr15)},
    }

    # Explicit linear codes [10,3,5], [11,4,5] for n=3,4 upper bounds
    c10 = construct_10_3_5()
    c11 = construct_11_4_5()
    chk("linear 10,3,5", (len(c10), min_distance(c10)) == (8, 5))
    chk("linear 11,4,5", (len(c11), min_distance(c11)) == (16, 5))

    # Explicit Hamming-based exactness rows
    # (n, r, reason, witness code length,size,dmin)
    exact_rows = {
        1: {"r": 4, "source": "exact formula r_2(1,f)=f"},
        2: {"r": 6, "source": "exact formula r_2(2,f)=ceil((3f-1)/2)"},
        3: {"r": 7, "source": "upper [10,3,5] explicit; lower A_2(9,5)=6 [R]"},
        4: {"r": 7, "source": "upper [11,4,5] explicit; lower A_2(10,5)=12 [R]"},
        5: {"r": 7, "source": "upper (12,32,5) Nadler [E]; lower Hamming m=11<32"},
        6: {"r": 7, "source": "upper (13,64,5) [E]; lower Hamming m=12<64"},
        7: {"r": 7, "source": "upper (14,128,5) [E]; lower Hamming m=13<128"},
        8: {"r": 7, "source": "upper (15,256,5) [E]; lower Hamming m=14<256"},
        9: {"r": 8, "source": "upper [17,9,5] QR [E]; lower Hamming m=16<512"},
        10: {"r": 8, "source": "upper A_2(18,5)>=1024 [R]; lower Hamming m=17<1024"},
        11: {"r": 8, "source": "upper A_2(19,5)>=2048 [R]; lower Hamming m=18<2048"},
        13: {"r": 9, "source": "upper [22,13,5] [R]; lower A_2(21,5)<=6941<8192 [R]"},
        14: {"r": 9, "source": "upper [23,14,5] [R]; lower A_2(22,5)<=13674<16384 [R]"},
    }
    for n, info in exact_rows.items():
        entry = r2_f4_db[str(n)]
        chk(f"exact f4 n={n} matches transcription", entry["kind"] != "interval" and entry["r"] == info["r"], str(entry))
        # verify lower excludes r-1 by Hamming or database upper where applicable
        r = info["r"]
        if n in (5, 6, 7, 8, 9, 10, 11):
            m = n + r - 1
            chk(f"hamming excludes r-1 f4 n={n}", (1 << n) * v2_ball(m, 2) > (1 << m))
        if n in (3, 4):
            b = A25_bounds(n + r - 1)
            chk(f"db excludes r-1 f4 n={n}", b is not None and b[1] < (1 << n), str(b))
        if n in (13, 14):
            b = A25_bounds(n + r - 1)
            chk(f"db excludes r-1 f4 n={n}", b is not None and b[1] < (1 << n), str(b))

    r2_f4 = {}
    for n in range(1, 18):
        rec = dict(r2_f4_db[str(n)])
        rec["lower_bounds"] = lower_table_f4[str(n)]
        if n in exact_rows:
            rec["exact_source"] = exact_rows[n]["source"]
            rec["kind"] = "exact"
            rec["r"] = exact_rows[n]["r"]
        r2_f4[str(n)] = rec

    # Verify packet-level upper bounds via explicit codes for n=3..9
    code_upper_witnesses = {
        3: ("[10,3,5]", 10, 8, 5),
        4: ("[11,4,5]", 11, 16, 5),
        5: ("Nadler (12,32,5)", 12, 32, 5),
        6: ("shortened (13,64,5)", 13, 64, 5),
        7: ("shortened (14,128,5)", 14, 128, 5),
        8: ("punctured NR (15,256,5)", 15, 256, 5),
        9: ("QR [17,9,5]", 17, 512, 5),
    }
    for n, (name, m, size, d) in code_upper_witnesses.items():
        chk(f"explicit code gives f4 upper n={n}", size >= (1 << n) and m - n >= r2_f4[str(n)]["r_possible_lower"],
            f"{name} m-n={m-n}")
        # stronger: m-n <= guaranteed upper bound on r
        chk(f"explicit code hits transcribed r n={n}", m - n == r2_f4[str(n)]["r"],
            f"{name} m-n={m-n} vs {r2_f4[str(n)]['r']}")

    # f=5 by parity identity
    r2_f5 = {}
    for n in range(1, 18):
        rec = r2_f4[str(n)]
        if rec["kind"] == "exact":
            r2_f5[str(n)] = {"kind": "exact", "r": rec["r"] + 1,
                             "source": "parity extension A_2(m,6)=A_2(m-1,5)"}
        elif rec["kind"] == "interval":
            r2_f5[str(n)] = {"kind": "interval",
                             "r_possible_lower": rec["r_possible_lower"] + 1,
                             "r_guaranteed_upper": rec["r_guaranteed_upper"] + 1,
                             "source": "parity extension"}
        else:
            r2_f5[str(n)] = {"kind": "unknown"}

    # f=6 table
    r2_f6 = {}
    for n in range(1, 14):
        r2_f6[str(n)] = dict(r2_f6_db[str(n)])
        r2_f6[str(n)]["source"] = "Brouwer A_2(m,8) table [R] via A_2(m,7)=A_2(m+1,8)"
    for n in range(1, 14):
        rec = r2_f6[str(n)]
        if rec["kind"] == "exact_database_range":
            rec["kind"] = "exact_database_record"
    # n=1,2 formula checks for f=6
    chk("f6 n=1 formula", r2_f6["1"]["r"] == 6)
    chk("f6 n=2 formula", r2_f6["2"]["r"] == ceil_div(3 * 6 - 1, 2))

    # r_2(2,f) exact formula check for broad f range
    n2_checks = []
    for f in range(0, 201):
        d = f + 1
        code = balanced_n2_code(d)
        r_bal = code["m"] - 2
        r_plot = plotkin_lower_r(2, f)
        ok = (code["min_weight"] >= d and r_bal == r_plot == ceil_div(3 * f - 1, 2) if f >= 1 else r_bal == 0)
        n2_checks.append({"f": f, "r": r_bal, "plotkin_lower": r_plot, "ok": bool(ok)})
    chk("n=2 exact formula f=0..200", all(x["ok"] for x in n2_checks),
        f"{sum(1 for x in n2_checks if not x['ok'])} failures")

    # n=1 exact formula check f=0..200
    n1_ok = all(plotkin_lower_r(1, f) == f and hamming_lower_r(1, f) <= f for f in range(0, 80))
    chk("n=1 exact formula checks f=0..79", n1_ok)

    # Plotkin lower <= exact/possible table for f=4
    for n in range(1, 18):
        chk(f"plotkin lower table f4 n={n}",
            plotkin_lower_r(n, 4) <= r2_f4[str(n)]["r_possible_lower"])

    # simplex repetition construction checks
    simplex_checks = []
    for n in range(3, 6):
        for d in range(2, 21):
            rec = simplex_repetition_code(n, d)
            ok = rec["min_weight"] == rec["expected_weight"] >= d
            simplex_checks.append({**rec, "ok": bool(ok)})
    chk("simplex repetition bounds", all(x["ok"] for x in simplex_checks))

    # GV rational entropy check on small samples
    gv_checks = []
    for m in (12, 16, 24, 40, 60):
        for f in range(1, min(m // 2, 12) + 1):
            ok = gv_entropy_rational_check(m, f)
            gv_checks.append({"m": m, "f": f, "ok": bool(ok)})
    chk("GV rational entropy bound samples", all(x["ok"] for x in gv_checks))

    # r_lin(n,4) table (curated linear database records read this pass)
    r2_lin_f4 = {1: 4, 2: 6, 3: 7, 4: 7, 5: 8, 6: 8, 7: 8, 8: 8,
                 9: 8, 10: 9, 11: 9, 12: 9, 13: 9, 14: 9, 15: 10, 16: 10}
    linear_vs_nonlinear = {}
    for n in range(1, 17):
        rec = r2_f4[str(n)]
        rlin = r2_lin_f4[n]
        if rec["kind"] == "exact":
            sep = rlin > rec["r"]
            txt = "nonlinear_strictly_better" if sep else "equal"
            chk(f"linear>=r2 n={n}", rlin >= rec["r"])
        else:
            sep = None
            txt = "undetermined_r2_interval"
            chk(f"linear<=guaranteed upper n={n}", rlin <= rec["r_guaranteed_upper"])
        linear_vs_nonlinear[str(n)] = {"r2": rec["r"], "r2_kind": rec["kind"],
                                       "r2_interval": [rec["r_possible_lower"], rec["r_guaranteed_upper"]],
                                       "r2_lin": rlin, "relation": txt}

    # ---------------- Local coding / clique checks ----------------
    clique_checks = []
    for s in range(3, 8):
        for f in range(2, 5):
            if f + 1 > s:
                continue
            clique_checks.append(clique_theorem_check(s, f))
    chk("symmetric clique gap theorem brute force", all(not c["mismatches"] for c in clique_checks),
        f"{len(clique_checks)} (s,f) cases")

    # rate bound arithmetic: (t+1) <= 2^t for t>=0
    rate_bound_checks = []
    for f in range(2, 9):
        for s in range(f + 1, 60):
            t = s // (f + 1)
            ok = (t + 1) <= (1 << t)
            rate_bound_checks.append(ok)
    chk("clique rate arithmetic bound", all(rate_bound_checks))

    # f=1 parity code on clique K_s, s=2..8
    parity_checks = []
    for s in range(2, 9):
        codewords = [tuple((mask >> i) & 1 for i in range(s))
                     for mask in range(1 << s) if bin(mask).count("1") % 2 == 0]
        all_ok = True
        for cw in codewords:
            state = [BIT1 if b else BIT0 for b in cw]
            for v in range(s):
                y = state[:]
                y[v] = BLANK
                neigh = [y[u] for u in range(s) if u != v]
                out = rule_parity_f1(BLANK, neigh)
                if out != state[v]:
                    all_ok = False
        parity_checks.append({"s": s, "size": len(codewords), "ok": all_ok})

    # f may fail with interleaved tuple length 1
    chk("f=1 parity clique recovery", all(x["ok"] for x in parity_checks))

    # repetition code on K_{f+1} for f=2..5 using T_1
    rep_checks = []
    for f in range(2, 6):
        m = f + 1
        adj = graph_from_edges(m, [(i, j) for i in range(m) for j in range(i + 1, m)])
        rule = rule_threshold(1)
        ok = True
        for x in (BIT0, BIT1):
            state = [x] * m
            for r in range(f + 1):
                for D in combinations(range(m), r):
                    y = state[:]
                    for v in D:
                        y[v] = BLANK
                    out = update_state(y, adj, rule)
                    if out != state:
                        ok = False
        rep_checks.append({"f": f, "m": m, "rate_numerator": 1, "rate_denominator": m, "ok": ok})
    chk("repetition K_{f+1} clique recovery f=2..5", all(x["ok"] for x in rep_checks))

    # explicit failure witness for [6,2,4] symmetric clique f=2
    code624 = [(0, 0, 0, 0, 0, 0), (1, 1, 1, 1, 0, 0),
               (1, 1, 0, 0, 1, 1), (0, 0, 1, 1, 1, 1)]
    w624 = clique_conflict_pair(code624[1], code624[2], 6, 2)
    chk("witness conflict for 6,2,4", w624 is not None, str(w624))
    # local-support condition: every nonzero support in K6 has min degree >= f=2
    support_min_deg_ok = True
    for cw in code624[1:]:
        supp = [i for i in range(6) if cw[i]]
        deg_in = [sum(1 for j in supp if j != i) for i in supp]
        if min(deg_in) < 2:
            support_min_deg_ok = False
    chk("6,2,4 passes local-support necessary condition", support_min_deg_ok)

    # ---------------- Repeated-fault rules and classification ----------------
    rule_info = {}
    for f in (1, 2, 3, 4):
        Delta = f + 1
        arity = Delta + 1
        rule_info[f"rule_C_arity{arity}"] = truth_table_stats(rule_C, arity)
    for arity in (2, 3, 4, 5, 6):
        rule_info[f"rule_T2_arity{arity}"] = truth_table_stats(rule_threshold(2), arity)
    rule_info["rule_L_arity3"] = truth_table_stats(rule_L, 3)
    rule_info["rule_parity_arity5"] = truth_table_stats(rule_parity_f1, 5)
    for key, rec in rule_info.items():
        chk(f"{key} symmetric", rec["symmetric"])
        chk(f"{key} bits persist", rec["bits_persist"])
        chk(f"{key} inert persists", rec["inert_persists"])

    # Threshold family: isolated block K_m hardens iff m >= f+t.
    threshold_isolated = []
    for f in range(1, 4):
        for t in range(1, 4):
            for m in range(2, f + t + 3):
                adj = graph_from_edges(m, [(i, j) for i in range(m) for j in range(i + 1, m)])
                rule = rule_threshold(t)
                ok = True
                for x in (BIT0, BIT1):
                    state = [x] * m
                    for r in range(f + 1):
                        for D in combinations(range(m), r):
                            y = state[:]
                            for v in D:
                                y[v] = BLANK
                            if update_state(y, adj, rule) != state:
                                ok = False
                expected = m >= f + t
                threshold_isolated.append({"f": f, "t": t, "m": m,
                                           "hardens": ok, "expected": expected,
                                           "ok": ok == expected})
    chk("threshold isolated block iff m>=f+t", all(x["ok"] for x in threshold_isolated),
        f"{sum(1 for x in threshold_isolated if not x['ok'])} mismatches")

    # Threshold carrier check: K_m + one connector adjacent to a block vertex.
    threshold_carrier = []
    for f in range(1, 4):
        for t in range(1, 4):
            m = f + t
            # graph: block 0..m-1 clique, connector c=m adjacent vertex 0
            adj = graph_from_edges(m + 1, [(i, j) for i in range(m) for j in range(i + 1, m)] + [(0, m)])
            rule = rule_threshold(t)
            ok = True
            for x in (BIT0, BIT1):
                state = [x] * m + [INERT]
                for r in range(f + 1):
                    for D in combinations(range(m + 1), r):
                        y = state[:]
                        for v in D:
                            y[v] = BLANK
                        if update_state(y, adj, rule) != state:
                            ok = False
            expected = (t >= 2)
            threshold_carrier.append({"f": f, "t": t, "m": m,
                                      "carrier_safe": ok, "expected_t_ge_2": expected,
                                      "ok": ok == expected})
    chk("threshold carrier-proof iff t>=2 at m=f+t", all(x["ok"] for x in threshold_carrier),
        f"{sum(1 for x in threshold_carrier if not x['ok'])} mismatches")

    # Explicit T_1 carrier leak witness (f=1, m=2 K2 + connector)
    adj_leak = graph_from_edges(3, [(0, 1), (0, 2)])
    state_leak = [BIT1, BIT1, INERT]
    y_leak = state_leak[:]
    y_leak[2] = BLANK
    out_leak = update_state(y_leak, adj_leak, rule_threshold(1))
    chk("T_1 carrier leak witness", out_leak[2] == BIT1 and out_leak != state_leak,
        f"out={[SYMBOLS[x] for x in out_leak]}")

    # Count-blind necessity: same bit-count input at deleted port cell and
    # deleted connector, but different required outputs.
    cb_records = []
    for f in range(1, 5):
        for m in range(2, f + 2):  # 2..f+1
            for x in (BIT0, BIT1):
                # deleted port p=0 plus all but one other block neighbour
                # block neighbourhood of p: {1..m-1}; keep survivor m-1
                # input multiset at p: one x bit, m-2 blanks, connector INERT
                in_p = [x] + [BLANK] * (m - 2) + [INERT]
                in_c = [x]  # connector sees pristine port only
                cnt_p = (sum(1 for z in in_p if z == BIT0), sum(1 for z in in_p if z == BIT1))
                cnt_c = (sum(1 for z in in_c if z == BIT0), sum(1 for z in in_c if z == BIT1))
                cb_records.append({
                    "f": f, "m": m, "x": int(x), "equal_bit_counts": cnt_p == cnt_c,
                    "required_p_block": int(x), "required_c_connector_nonbit": True,
                    "conflict": bool(cnt_p == cnt_c and x in (BIT0, BIT1)),
                })
    chk("count-blind necessity conflicts", all(r["conflict"] for r in cb_records),
        f"{len(cb_records)} conflicts")

    # Rule C local interface exhaustive one-step closure
    def build_local_two_block(f, with_pendants=True):
        """Two K_{f+1} blocks joined by a length-2 connector path between
        port 0 of block 0 and port 0 of block 1; every other block vertex
        gets a pendant inert leaf when with_pendants."""
        m = f + 1
        n_blocks = 2
        adj = [set() for _ in range(n_blocks * m)]
        for i in range(n_blocks):
            for a in range(m):
                for b in range(a + 1, m):
                    u, v = i * m + a, i * m + b
                    adj[u].add(v)
                    adj[v].add(u)
        nxt = n_blocks * m
        p, q = 0, m  # port block0 vertex0, block1 vertex0
        w1, w2 = nxt, nxt + 1
        nxt += 2
        adj.extend([set(), set()])
        adj[w1].update([p, w2])
        adj[w2].update([w1, q])
        adj[p].add(w1)
        adj[q].add(w2)
        if with_pendants:
            for i in range(n_blocks):
                for a in range(m):
                    if (i == 0 and a == 0) or (i == 1 and a == 0):
                        continue
                    leaf = nxt
                    nxt += 1
                    adj.append(set())
                    v = i * m + a
                    adj[v].add(leaf)
                    adj[leaf].add(v)
        return adj, nxt, m

    local_checks = []
    for f in (2, 3, 4):
        adj, V, m = build_local_two_block(f, with_pendants=True)
        chk(f"local two-block max degree f={f}", max(len(a) for a in adj) <= f + 1,
            f"maxdeg={max(len(a) for a in adj)}")
        all_ok = True
        trials = 0
        for bits in product((0, 1), repeat=2):
            state = pristine_blowup(adj, 2, m, list(bits))
            for r in range(f + 1):
                for D in combinations(range(V), r):
                    y = state[:]
                    for v in D:
                        y[v] = BLANK
                    out = update_state(y, adj, rule_C)
                    trials += 1
                    if out != state:
                        all_ok = False
        local_checks.append({"f": f, "V": V, "trials": trials, "ok": all_ok})
    chk("rule C local two-block one-step closure f=2..4", all(x["ok"] for x in local_checks))

    # Rule L isolated K2 + pendant leaves check f=1
    adj_L = graph_from_edges(4, [(0, 1), (0, 2), (1, 3)])  # block 0,1; pendants 2,3
    ok_L = True
    trials_L = 0
    for x in (BIT0, BIT1):
        state = [x, x, INERT, INERT]
        for r in range(2):
            for D in combinations(range(4), r):
                y = state[:]
                for v in D:
                    y[v] = BLANK
                out = update_state(y, adj_L, rule_L)
                trials_L += 1
                if out != state:
                    ok_L = False
    chk("rule L isolated K2+pendants closure", ok_L)

    # f=1 connected K2 with degree-2 connector impossibility check:
    # local input multisets at deleted block vertex and deleted connector match.
    # block vertices 0,1 clique; port0-connector c (deg2); connector has inert w.
    # deleted block vertex 0 sees neighbour multiset {other bit x, connector I};
    # deleted connector c sees {port0 bit x, w I}. Identical for x in {0,1}.
    f1_boundary = []
    for x in (BIT0, BIT1):
        block_view = sorted([x, INERT])
        conn_view = sorted([x, INERT])
        f1_boundary.append({"x": int(x), "identical_multiset": block_view == conn_view,
                            "block_requirement": int(x), "connector_requirement": "INERT"})
    chk("f=1 degree-2 connector indistinguishable", all(r["identical_multiset"] for r in f1_boundary))

    # ---------------- Blow-ups and repeated campaigns ----------------
    base_graphs = {
        "path16": path_graph(16),
        "cycle16": cycle_graph(16),
        "torus4x4": torus_graph(4),
        "heap_tree16": heap_tree_graph(16),
        "prism16": prism_graph(16),
    }
    rand4 = random_regular_graph(16, 4, seed=20270107)
    base_graphs["random4_16"] = rand4

    base_info = {}
    for name, adj in base_graphs.items():
        base_info[name] = {
            "n": len(adj),
            "edges": sum(len(a) for a in adj) // 2,
            "max_degree": max(len(a) for a in adj),
            "degree_sequence": sorted(len(a) for a in adj),
            "diameter": diameter(adj),
            "adjacency_sha256": adjacency_hash(adj),
        }

    # campaign function
    def run_campaign(adj, n, m, f, epochs, seed, rule, block_prefix_only=True):
        rng = random.Random(seed)
        V = len(adj)
        record = [1 if (i % 2 == 0) else 0 for i in range(n)]
        failures = []
        total_deleted = 0
        total_attacked_decodable = 0
        for t in range(epochs):
            state = pristine_blowup(adj, n, m, record)
            # attack up to f random vertices, biased to include block cells and connectors
            candidates = list(range(V))
            rng.shuffle(candidates)
            # choose r and ensure mix; just sample r
            r = rng.randint(0, f)
            D = sorted(candidates[:r])
            y = state[:]
            for v in D:
                y[v] = BLANK
            total_deleted += len(D)
            if attacked_layer_decodable(y, n, m, record):
                total_attacked_decodable += 1
            else:
                failures.append({"epoch": t, "kind": "attacked_layer_undecodable", "D": D})
            out = update_state(y, adj, rule)
            if out != state:
                failures.append({"epoch": t, "kind": "not_pristine_after_update", "D": D})
            # decode at attacked layer through supplied decoder too
            dec = decode_block_bits(y, n, m)
            if dec != record:
                failures.append({"epoch": t, "kind": "decoder_mismatch", "D": D, "dec": dec})
        return {
            "epochs": epochs,
            "seed": seed,
            "total_deleted": total_deleted,
            "attacked_layer_decodable_epochs": total_attacked_decodable,
            "failures": failures,
            "ok": not failures,
        }

    blowups = {}
    # f=3 (headline) and f=4: five bases (max degree <= f+1)
    campaigns = {}
    for f in (3, 4):
        Delta = f + 1
        for name, base in base_graphs.items():
            if max(len(a) for a in base) > Delta:
                continue
            adj, V, m = make_blowup(base, f)
            assert max(len(a) for a in adj) <= Delta
            n = len(base)
            d_blow = diameter(adj) if V <= 200 else None
            md = min_block_distance(adj, n, m)
            key = f"f{f}_{name}"
            blowups[key] = {
                "f": f, "base": name, "n_blocks": n, "block_size": m,
                "V": V, "Delta": Delta, "max_degree": max(len(a) for a in adj),
                "edges": sum(len(a) for a in adj) // 2,
                "diameter": d_blow, "min_block_distance": md,
                "adjacency_sha256": adjacency_hash(adj),
            }
            # campaign with two fixed record patterns: alternating and all ones
            rec_alt = [1 if i % 2 == 0 else 0 for i in range(n)]
            rec_one = [1] * n
            camp_ok = True
            camp_detail = []
            for label, rec in (("alternating", rec_alt), ("all_one", rec_one)):
                # inline campaign with given record to test decoder and pristine
                rng = random.Random(1000 + f * 100 + len(name) + len(label))
                fails = []
                for t in range(12):
                    state = pristine_blowup(adj, n, m, rec)
                    cand = list(range(V))
                    rng.shuffle(cand)
                    r = rng.randint(0, f)
                    D = sorted(cand[:r])
                    y = state[:]
                    for v in D:
                        y[v] = BLANK
                    if not attacked_layer_decodable(y, n, m, rec):
                        fails.append(["undecodable", t, D])
                    if decode_block_bits(y, n, m) != rec:
                        fails.append(["decoder", t, D])
                    out = update_state(y, adj, rule_C)
                    if out != state:
                        fails.append(["not_pristine", t, D])
                camp_detail.append({"record": label, "epochs": 12, "failures": fails, "ok": not fails})
                camp_ok = camp_ok and not fails
            campaigns[key] = {"campaigns": camp_detail, "ok": camp_ok,
                              "min_block_distance": md, "V": V}
            chk(f"blowup {key} constraints",
                blowups[key]["max_degree"] <= Delta and md >= 3 and
                blowups[key]["V"] == (f + 1) * n + 2 * base_info[name]["edges"],
                str(blowups[key]))

    # f=2: carriers with base max degree <= 3
    f = 2
    Delta = 3
    for name in ("path16", "cycle16", "heap_tree16", "prism16"):
        base = base_graphs[name]
        if max(len(a) for a in base) > Delta:
            continue
        adj, V, m = make_blowup(base, f)
        assert max(len(a) for a in adj) <= Delta
        n = len(base)
        md = min_block_distance(adj, n, m)
        key = f"f2_{name}"
        rec = [1 if i % 2 == 0 else 0 for i in range(n)]
        rng = random.Random(5000 + len(name))
        fails = []
        for t in range(12):
            state = pristine_blowup(adj, n, m, rec)
            cand = list(range(V))
            rng.shuffle(cand)
            r = rng.randint(0, f)
            D = sorted(cand[:r])
            y = state[:]
            for v in D:
                y[v] = BLANK
            if not attacked_layer_decodable(y, n, m, rec):
                fails.append(["undecodable", t, D])
            if update_state(y, adj, rule_C) != state:
                fails.append(["not_pristine", t, D])
        blowups[key] = {
            "f": f, "base": name, "n_blocks": n, "block_size": m,
            "V": V, "Delta": Delta, "max_degree": max(len(a) for a in adj),
            "edges": sum(len(a) for a in adj) // 2,
            "diameter": diameter(adj), "min_block_distance": md,
            "adjacency_sha256": adjacency_hash(adj),
        }
        campaigns[key] = {"epochs": 12, "failures": fails, "ok": not fails,
                          "min_block_distance": md, "V": V}
        chk(f"blowup {key} constraints", max(len(a) for a in adj) <= Delta and md >= 3)

    # Structural local-support checks on blow-ups
    structural = {}
    for f, name in ((3, "torus4x4"), (4, "torus4x4"), (2, "cycle16")):
        base = base_graphs[name]
        adj, V, m = make_blowup(base, f)
        n = len(base)
        core = k_core(adj, f)
        comps = k_core_components(adj, core)
        block_vertices = set(range(n * m))
        structural[f"f{f}_{name}"] = {
            "f": f, "V": V, "block_vertices": len(block_vertices),
            "core_size": len(core), "core_components": len(comps),
            "core_component_sizes": sorted(len(c) for c in comps)[:24],
            "core_contains_only_blocks": core <= block_vertices,
            "core_equals_blocks": core == block_vertices,
        }
    chk("f=3 core only blocks", structural["f3_torus4x4"]["core_contains_only_blocks"] and
        structural["f3_torus4x4"]["core_equals_blocks"])
    chk("f=4 core only blocks", structural["f4_torus4x4"]["core_contains_only_blocks"] and
        structural["f4_torus4x4"]["core_equals_blocks"])
    chk("f=2 core crosses connectors", not structural["f2_cycle16"]["core_contains_only_blocks"],
        str(structural["f2_cycle16"]))

    # Local interface and rule results summary
    results = {
        "wave": "Wave 7 W7-G",
        "experiment": "coding bounds, r_2(n,4/6), repeated-fault hardening classification",
        "scope": {
            "coding": "binary erasure r_2(n,f) exact/interval tables for finite n; growing-f exact n=1,2; fixed-n growing-f leading constant; no all-parameter claim for f>=4; database records [R] labelled",
            "repeated_faults": "blank-state per-epoch deletion model; deterministic symmetric radius-1 rules; finite gadgets and finite blow-ups; no universal 1D impossibility; Gacs boundary preserved",
            "metrics": "supplied graph shortest-path metrics only; block templates and tasks supplied; no derived dimension/topology",
            "geometry": "finite blow-up corroboration only; asymptotic non-forcing inheritance/analytic from W6-C with improved block size and degree",
        },
        "coding": {
            "brouwer_A26": {str(k): list(v) for k, v in sorted(A26.items())},
            "brouwer_A28": {str(k): list(v) for k, v in sorted(A28.items())},
            "relations": {
                "A2_parity": "A_2(n-1,2e-1)=A_2(n,2e); A_2(m,5)=A_2(m+1,6), A_2(m,7)=A_2(m+1,8)",
                "source": "Brouwer table https://aeb.win.tue.nl/codes/binary-1.html read 2027-01-02 [R]",
            },
            "r2_f4": r2_f4,
            "r2_f5": r2_f5,
            "r2_f6": r2_f6,
            "r2_lin_f4": {str(k): v for k, v in sorted(r2_lin_f4.items())},
            "linear_vs_nonlinear": linear_vs_nonlinear,
            "n2_exact_checks": {"f_max": 200, "all_ok": all(x["ok"] for x in n2_checks),
                                "failures": [x for x in n2_checks if not x["ok"]][:3]},
            "simplex_repetition_checks": {"count": len(simplex_checks),
                                          "all_ok": all(x["ok"] for x in simplex_checks)},
            "gv_rational_checks": {"count": len(gv_checks),
                                   "all_ok": all(x["ok"] for x in gv_checks)},
            "explicit_codes": {
                "NR": {"octacode_generator_read": "Error Correction Zoo octacode eq (1) [P]",
                       "derived": nr_derived,
                       "nonlinearity_witness": nr_nonlin_witness},
                "QR": {"construction": "binary QR cyclic [17,9,5] from GF(2^8) 17th root; extended parity [18,9,6]",
                       "derived": qr_info},
                "linear_10_3_5": {"size": len(c10), "dmin": min_distance(c10)},
                "linear_11_4_5": {"size": len(c11), "dmin": min_distance(c11)},
            },
            "local_coding": {
                "clique_checks": clique_checks,
                "parity_f1_checks": parity_checks,
                "repetition_checks": rep_checks,
                "code_6_2_4_conflict": w624,
                "code_6_2_4_passes_local_support": support_min_deg_ok,
                "rate_bound_arithmetic_all_ok": all(rate_bound_checks),
                "structural_cores": structural,
            },
        },
        "repeated_faults": {
            "rules": rule_info,
            "threshold_isolated": threshold_isolated,
            "threshold_carrier": threshold_carrier,
            "carrier_leak_witness": {
                "f": 1, "m": 2, "state": [SYMBOLS[x] for x in state_leak],
                "deleted": [2], "output": [SYMBOLS[x] for x in out_leak],
            },
            "count_blind_necessity": cb_records,
            "rule_C_local_closure": local_checks,
            "rule_L_closure": {"trials": trials_L, "ok": ok_L},
            "f1_boundary": f1_boundary,
            "base_graphs": base_info,
            "blowups": blowups,
            "campaigns": campaigns,
        },
        "independent_checks": {
            "count": len(checks),
            "all_passed": all(c["passed"] for c in checks),
            "checks": checks,
        },
        "literature": [
            "Brouwer, Bounds on the size of a binary code, https://aeb.win.tue.nl/codes/binary-1.html [R] read 2027-01-02",
            "Grassl, codetables.de BKLC queries [R] read 2027-01-02 (URLs in note ledger)",
            "Error Correction Zoo: Octacode, Nordstrom-Robinson, Nadler records [P] read 2027-01-02",
            "Guruswami, Introduction to Coding Theory Notes 4, January 2010, pp.1-4 (Singleton Thm1 p.1; GV/Hamming p.1; Plotkin Thm4 p.3; Cor6 p.4) [P]",
            "Gacs, Reliable Cellular Automata with Self-Organization, JSP 103(1-2):45-267 (2001), arXiv:math/0003117v2 abstract [A]",
        ],
        "no_commit": True,
        "notes": "This producer writes only results.json; no prior file modified.",
    }
    outpath = os.path.join(HERE, "results.json")
    with open(outpath, "w") as fh:
        json.dump(results, fh, indent=1, sort_keys=True)
        fh.write("\n")
    npass = sum(1 for c in checks if c["passed"])
    print(f"wrote {outpath}")
    print(f"producer checks: {npass}/{len(checks)} passed; all_passed={all(c['passed'] for c in checks)}")


if __name__ == "__main__":
    main()
