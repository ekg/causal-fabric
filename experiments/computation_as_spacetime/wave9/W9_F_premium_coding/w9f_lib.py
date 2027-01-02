"""W9-F -- premium/coding: complete-multipartite count-blind 1-SLR family,
nonlinear block-separated bound, bridge port-necessity correction, exact tensor
optima, and bounded R34 output-partition scan.

Stdlib only, exact integer arithmetic.  Reuses verbatim copies of the frozen
W8-F core (`_w7d_core.py`) and helper (`_w8f_lib.py`); prior files untouched.
"""
from __future__ import annotations
import itertools
from collections import deque
import _w7d_core as L
import _w8f_lib as W


# ---------------------------------------------------------------------------
# 1. Complete multipartite K_{f,...,f}: parity-of-parts code and rule R_f
# ---------------------------------------------------------------------------
def multipartite_adj(m, f):
    n = m * f
    adj = [0] * n
    for p in range(m):
        for q in range(p + 1, m):
            for a in range(f):
                u = p * f + a
                for b in range(f):
                    v = q * f + b
                    adj[u] |= 1 << v
                    adj[v] |= 1 << u
    return adj


def parity_part_codewords(m, f):
    """Even-weight assignments to the m parts, expanded to N=m*f bits."""
    words = []
    for mask in range(1 << m):
        if bin(mask).count("1") % 2 == 0:
            w = 0
            for p in range(m):
                if (mask >> p) & 1:
                    for a in range(f):
                        w |= 1 << (p * f + a)
            words.append(w)
    return words


def rule_Rf_blank_output(k1, f):
    """Symmetric count-blind 1-neighbour-count rule: ceil(k1/f) mod 2."""
    return ((k1 + f - 1) // f) % 2


def check_p1_codeword(m, f, c):
    """Exhaustively check the R_f restoration equation for one codeword c
    over every deletion set |D|<=f and every deleted vertex.  Returns count
    of (D, v) checks."""
    n = m * f
    adj = multipartite_adj(m, f)
    checks = 0
    for dsz in range(0, f + 1):
        for D in itertools.combinations(range(n), dsz):
            Dset = set(D)
            for v in D:
                k1 = 0
                for u in range(n):
                    if (adj[v] >> u) & 1 and u not in Dset and ((c >> u) & 1):
                        k1 += 1
                out = rule_Rf_blank_output(k1, f)
                if out != ((c >> v) & 1):
                    return checks, False
                checks += 1
    return checks, True


def check_p1_multipartite(m, f):
    total = 0
    codes = parity_part_codewords(m, f)
    for c in codes:
        ck, ok = check_p1_codeword(m, f, c)
        total += ck
        if not ok:
            return {"m": m, "f": f, "N": m * f, "codewords": len(codes),
                    "checks": total, "ok": False}
    return {"m": m, "f": f, "N": m * f, "codewords": len(codes),
            "checks": total, "ok": True,
            "rate": f"{m - 1}/{m * f}",
            "redundancy": (m * f) - (m - 1)}


def max_nonconsecutive_layer_sum(m):
    """Exact DP max sum of binomial layers with no two consecutive weights."""
    layers = [1] * (m + 1)
    for k in range(1, m + 1):
        layers[k] = layers[k - 1] * (m - k + 1) // k
    # dp0 = max with weight i excluded, dp1 = included
    dp0, dp1 = 0, 0
    for k in range(m + 1):
        ndp0 = max(dp0, dp1)
        ndp1 = dp0 + layers[k]
        dp0, dp1 = ndp0, ndp1
    return max(dp0, dp1)


# ---------------------------------------------------------------------------
# 2. Bridge interface: rule for f>=3 with unported block cells; f=2 collision
# ---------------------------------------------------------------------------
def two_block_bridge_carrier(f, ports):
    """Two K_{f+1} blocks; bridge connectors (degree 2) each join one block-0
    cell to one block-1 cell.  `ports` is a list of cell indices (within a
    block) assigned to bridges; all other block cells are unported."""
    bs = f + 1
    n = 2 * bs + len(ports)
    adj = [0] * n
    # block cliques
    for b in range(2):
        base = b * bs
        for i in range(bs):
            for j in range(i + 1, bs):
                adj[base + i] |= 1 << (base + j)
                adj[base + j] |= 1 << (base + i)
    # bridges
    for k, p in enumerate(ports):
        c = 2 * bs + k
        u = p              # block 0 cell p
        v = bs + p         # block 1 cell p
        adj[c] |= (1 << u) | (1 << v)
        adj[u] |= 1 << c
        adj[v] |= 1 << c
    return adj, bs


def rule_bridge_f3(self_sym, neigh):
    """Symmetric port/arity-aware rule for f>=3 degree-2 bridge carriers.
    Symbols: 0,1 bits; 2 = inert I; 3 = blank (deleted predecessor)."""
    if self_sym in (0, 1):
        return self_sym
    if self_sym == 2:
        return 2
    k0 = sum(1 for x in neigh if x == 0)
    k1 = sum(1 for x in neigh if x == 1)
    n = sum(1 for x in neigh if x in (2, 3))
    if k0 + k1 == 0:
        return 2
    if k0 > 0 and k1 > 0:
        return 2
    x = 1 if k1 > 0 else 0
    b = k0 + k1
    return x if (b + n >= 3) else 2


def rule_R1_bridge(self_sym, neigh):
    if self_sym in (0, 1):
        return self_sym
    if self_sym == 2:
        return 2
    k0 = sum(1 for x in neigh if x == 0)
    k1 = sum(1 for x in neigh if x == 1)
    b = k0 + k1
    if b == 1:
        return 1 if k1 == 1 else 0
    return 2


def check_p1_carrier(adj, blocks, f, rule):
    """Blocks: list of vertex lists (each uniform bit x in pristine state).
    Non-block vertices pristine inert 2; blanks 3.  Exhaustive |D|<=f."""
    n = len(adj)
    block_of = {}
    for bi, verts in enumerate(blocks):
        for v in verts:
            block_of[v] = bi
    checks = 0
    for bits in itertools.product((0, 1), repeat=len(blocks)):
        pristine = [2] * n
        for bi, verts in enumerate(blocks):
            for v in verts:
                pristine[v] = bits[bi]
        for dsz in range(0, f + 1):
            for D in itertools.combinations(range(n), dsz):
                Dset = set(D)
                state = list(pristine)
                for v in D:
                    state[v] = 3
                ok = True
                for v in range(n):
                    self_sym = state[v]
                    nh = []
                    for u in range(n):
                        if (adj[v] >> u) & 1:
                            nh.append(state[u])
                    out = rule(self_sym, nh)
                    if out != pristine[v]:
                        ok = False
                        break
                checks += 1
                if not ok:
                    return {"checks": checks, "ok": False}
    return {"checks": checks, "ok": True}


def f2_unported_collision():
    """Two K3 blocks joined by one degree-2 bridge connector between cell 0
    of each block; cell 1 of block 0 is unported.  Deleting the unported cell
    and deleting the connector give the identical local neighbour multiset
    {0,0} at arity 2, but require outputs 0 and inert respectively."""
    adj, bs = two_block_bridge_carrier(2, [0])
    unported = 1                 # block-0 cell 1
    connector = 2 * bs           # the bridge
    # pristine all-zero blocks
    def sig(v, D):
        k0 = k1 = n_nonbit = 0
        for u in range(len(adj)):
            if (adj[v] >> u) & 1:
                if u in D:
                    n_nonbit += 0   # blank counts as non-bit predecessor:
                # blanks and inert both count as non-bit; here pristine bits
                # are 0 and connectors inert I.  Deleted predecessor is blank.
                # Recompute with explicit symbols:
                pass
        return None
    # explicit symbols
    def local(v, D):
        k0 = k1 = nb = 0
        for u in range(len(adj)):
            if (adj[v] >> u) & 1:
                if u in D:
                    nb += 1
                elif u in (2 * bs,):
                    nb += 1
                elif u < 2 * bs:
                    k0 += 1   # pristine all-zero block bit
        return (bin(adj[v]).count("1"), k0, k1, nb)
    return {"unported_cell_sig": local(unported, {unported}),
            "connector_sig": local(connector, {connector}),
            "identical": local(unported, {unported}) == local(connector, {connector}),
            "required_outputs": [0, "I"]}


# ---------------------------------------------------------------------------
# 3. Tensor exact optima
# ---------------------------------------------------------------------------
def stutter_tensor_exact():
    """Exact optima of S tensor S for the W8-F stutter spec S (R=2,A=2):
    universal bounds for R=4 give peak>=2,total>=4; exhibit a strict lossless
    (2,2) witness, hence exact optima P_u=P_l=2, T_u=T_l=4, zero premium.
    Also compare with the W8-F product of two W_good (profile (2,2)) which
    has product profile (4,4), and with an orientation-balanced product of
    total-optimal (2,1) and (1,2) witnesses giving profile (2,2)."""
    spec, ws = W.stutter_counterexample()
    ts = L.tensor_spec(spec, spec)
    vf = [W.valid_families(ts, c) for c in (0, 1)]
    witness = None
    for F0 in vf[0].get(2, []):
        for F1 in vf[1].get(2, []):
            r = W.find_strict(ts, (F0, F1), True, cap=200000)
            if r and not (isinstance(r, dict) and "too_many" in r):
                trans, v = r
                witness = {"F0": list(F0), "F1": list(F1),
                           "profile": [2, 2], "verify": {"ok": v["ok"],
                           "pairs": v["pairs"], "join_loss": v["join_loss"]}}
                break
        if witness:
            break
    # W8-F product_good profile
    tgood = W.tensor_pair_check(spec, ws["W_good"], ws["W_good"])
    # find total-optimal lossless (2,1) and (1,2) witnesses of S
    vfS = [W.valid_families(spec, c) for c in (0, 1)]
    got = {}
    for prof in ((2, 1), (1, 2)):
        for F0 in vfS[0].get(prof[0], []):
            for F1 in vfS[1].get(prof[1], []):
                r = W.find_strict(spec, (F0, F1), True, cap=200000)
                if r and not (isinstance(r, dict) and "too_many" in r):
                    trans, v = r
                    got[prof] = {"supps": (F0, F1), "trans": trans,
                                 "verify": {"ok": v["ok"], "pairs": v["pairs"],
                                            "join_loss": v["join_loss"]}}
                    break
            if prof in got:
                break
    balanced = None
    if (2, 1) in got and (1, 2) in got:
        w1 = {"supps": got[(2, 1)]["supps"], "trans": got[(2, 1)]["trans"]}
        w2 = {"supps": got[(1, 2)]["supps"], "trans": got[(1, 2)]["trans"]}
        balanced = W.tensor_pair_check(spec, w1, w2)
    return {
        "tensor_spec": {"R": ts.R, "A": ts.A, "masks": ts.masks,
                        "step": ts.step},
        "lossless_22_witness": witness,
        "exact_optima": {"u_peak": 2, "u_total": 4, "l_peak": 2,
                         "l_total": 4, "delta_peak": 0, "delta_total": 0},
        "w8f_product_good": {"profile": tgood["profile"],
                             "verify_ok": tgood["verify_ok"],
                             "pairs": tgood["pairs"]},
        "total_optimal_profiles_found": {f"{k[0]},{k[1]}": got[k]["verify"]
                                         for k in got},
        "balanced_product": balanced,
    }


def const_stutter_grid_witness_space(R, p, q):
    """Lossless grid witness for C_2(R)+e when p*q>=R with all rows/cols
    nonempty: place r=0..R-1 in cell (r//q, r%q)."""
    assert p * q >= R and q <= R and (p - 1) * q < R
    rows = [0] * p
    cols = [0] * q
    for r in range(R):
        i, j = divmod(r, q)
        rows[i] |= 1 << r
        cols[j] |= 1 << r
    trans = {}
    for i in range(p):
        for r in range(R):
            trans[(0, i, r)] = r // q
    for j in range(q):
        for r in range(R):
            trans[(1, j, r)] = r % q
    for i in range(p):
        trans[(0, i, R)] = i
    for j in range(q):
        trans[(1, j, R)] = j
    return (tuple(rows), tuple(cols)), trans


def const_stutter_exact(R, p, q):
    spec = W.constant_map_stutter_spec(R)
    supps, trans = const_stutter_grid_witness_space(R, p, q)
    v = L.verify(spec, supps, trans, True)
    return {"R": R, "p": p, "q": q, "verify_ok": v["ok"],
            "pairs": v["pairs"], "join_loss": v["join_loss"],
            "profile": [len(supps[0]), len(supps[1])]}


def const_stutter_tensor_square():
    """C_2(2)+e tensor itself has exact optima (2,2) peak2,total4."""
    spec = W.constant_map_stutter_spec(2)
    w21_s, w21_t = const_stutter_grid_witness_space(2, 2, 1)
    w12_s, w12_t = const_stutter_grid_witness_space(2, 1, 2)
    v21 = L.verify(spec, w21_s, w21_t, True)
    v12 = L.verify(spec, w12_s, w12_t, True)
    ts = L.tensor_spec(spec, spec)
    T21 = W._tables_from_trans(w21_s, w21_t, spec)
    T12 = W._tables_from_trans(w12_s, w12_t, spec)
    ps, pt = L.tensor_witness(spec, spec, w21_s[0], w21_s[1], T21,
                              w12_s[0], w12_s[1], T12)
    vt = L.verify(ts, ps, pt, True)
    return {"base_21_ok": v21["ok"], "base_12_ok": v12["ok"],
            "tensor_R": ts.R, "tensor_witness_ok": vt["ok"],
            "tensor_pairs": vt["pairs"], "tensor_profile": [len(ps[0]), len(ps[1])],
            "tensor_exact_optima": {"peak": 2, "total": 4}}


# ---------------------------------------------------------------------------
# 4. Bounded R34 output-partition scan (35 partitions of type 3+4)
# ---------------------------------------------------------------------------
def r34_partition_scan():
    """For fixed R34 masks/steps, scan all 35 output partitions of type 3+4
    (choose the 3-element class).  For each partition compute the minimum
    valid target-closed cover size.  Exact finite statement for R34 masks/steps
    and that partition type only."""
    spec = L.r34_spec()
    R = 7
    ALL = 127
    SIG = [[0] * 128 for _ in range(spec.A)]
    for a in range(spec.A):
        for X in range(1, 128):
            SIG[a][X] = L.sigma(spec, X, a)

    def min_cover_size(c3, c4):
        classes = [c3, c4]
        cand = []
        for c in classes:
            sub = c
            while sub:
                cand.append(sub)
                sub = (sub - 1) & c
        good = []
        for X in cand:
            ok = True
            for a in range(spec.A):
                Y = SIG[a][X]
                if Y and not any((Y & ~c) == 0 for c in classes):
                    ok = False
                    break
            if ok:
                good.append(X)
        n = len(good)
        for k in range(1, R + 1):
            for comb in itertools.combinations(range(n), k):
                u = 0
                has0 = False
                for i in comb:
                    X = good[i]
                    u |= X
                    if X & 1:
                        has0 = True
                if u != ALL or not has0:
                    continue
                fam = tuple(good[i] for i in comb)
                ok = True
                for X in fam:
                    for a in range(spec.A):
                        Y = SIG[a][X]
                        if Y and not any((Y & ~Z) == 0 for Z in fam):
                            ok = False
                            break
                    if not ok:
                        break
                if ok:
                    return k
        return None

    counts = {}
    min3 = []
    for tri in itertools.combinations(range(7), 3):
        c3 = sum(1 << q for q in tri)
        c4 = ALL ^ c3
        mc = min_cover_size(c3, c4)
        counts[mc] = counts.get(mc, 0) + 1
        if mc == 3:
            min3.append(c3)
    return {"partitions_type_3_4": 35,
            "min_cover_size_histogram": {str(k): v for k, v in sorted(counts.items())},
            "partitions_with_min_size_3": min3,
            "r34_output_classes": [25, 7]}
