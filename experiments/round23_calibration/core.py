"""Round-23 exact calibration campaigns (stdlib + Fraction only).

Reproduces independent exact calibrations for:
- C5 index coding: scalar t=1 3-bit code, t=2 vector-linear code rate 5/2,
  MAIS cut 2, exact Shannon certificate H(Y)>=5t/2.
- Distributed observation XOR 2t vs common-source t.
- Undirected K3 vs directed 3-cycle rates 1 vs 2 with entropy certificate.
- Zhang-Yeung Shannon-polymatroid witness and Vamos/Ingleton obstruction.
- Locality/spatial swap cut 2tL and conflicting-layout gap 2.
"""
from __future__ import annotations
from fractions import Fraction
from itertools import combinations, permutations

CAPS = {
    "c5_scalar_states": 32,
    "c5_vector_states": 1024,
    "triangle_states": 8,
    "swap_L": [2, 3, 4],
    "swap_t": [1, 2, 5],
    "exact_arithmetic": "int/Fraction only",
}

C5_NEIGHBORS = {i: ((i - 1) % 5, (i + 1) % 5) for i in range(5)}


def gf2_rank(vectors, nbits):
    rows = list(vectors)
    rank = 0
    for col in range(nbits):
        piv = None
        for r in range(rank, len(rows)):
            if (rows[r] >> col) & 1:
                piv = r; break
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for r in range(len(rows)):
            if r != rank and ((rows[r] >> col) & 1):
                rows[r] ^= rows[rank]
        rank += 1
    return rank


def c5_scalar_code():
    classes = {}
    ok = True
    for s in range(32):
        b = [(s >> i) & 1 for i in range(5)]
        y = ((b[0] ^ b[1]) << 2) | ((b[2] ^ b[3]) << 1) | b[4]
        classes[y] = classes.get(y, 0) + 1
        dec = [
            ((y >> 2) & 1) ^ b[1],
            ((y >> 2) & 1) ^ b[0],
            ((y >> 1) & 1) ^ b[3],
            ((y >> 1) & 1) ^ b[2],
            y & 1,
        ]
        if dec != b:
            ok = False
    return {"ok": ok and len(classes) == 8 and all(v == 4 for v in classes.values()),
            "classes": len(classes), "states": 32}


def c5_vector_code():
    bases = [
        (0b00001, 0b01000),
        (0b00100, 0b01000),
        (0b01100, 0b10010),
        (0b01010, 0b10100),
        (0b00001, 0b01010),
    ]
    decoders = [
        (0b00001, 0b11110),
        (0b10100, 0b01010),
        (0b00100, 0b10000),
        (0b00010, 0b10000),
        (0b00001, 0b10010),
    ]
    def dot(mask, v): return (mask & v).bit_count() & 1
    classes = {}
    ok = True
    for inp in range(1 << 10):
        xs = [tuple((inp >> (2 * i + b)) & 1 for b in range(2)) for i in range(5)]
        y = 0
        for i in range(5):
            a, b = bases[i]
            if xs[i][0]: y ^= a
            if xs[i][1]: y ^= b
        classes[y] = classes.get(y, 0) + 1
        for i in range(5):
            yred = y
            for j in C5_NEIGHBORS[i]:
                a, b = bases[j]
                if xs[j][0]: yred ^= a
                if xs[j][1]: yred ^= b
            l0, l1 = decoders[i]
            if dot(l0, yred) != xs[i][0] or dot(l1, yred) != xs[i][1]:
                ok = False
    cols = [c for pair in bases for c in pair]
    rank = gf2_rank(cols, 5)
    return {"ok": ok and len(classes) == 32 and all(v == 32 for v in classes.values()) and rank == 5,
            "classes": len(classes), "states": 1024, "rank": rank,
            "bases": bases, "decoders": decoders}


def c5_mais():
    acyclic = []
    for r in range(1, 6):
        for S in combinations(range(5), r):
            S = set(S)
            if not any(((u + 1) % 5) in S for u in S):
                acyclic.append(sorted(S))
    alpha = max(len(s) for s in acyclic)
    return {"mais": alpha, "max_sets": [s for s in acyclic if len(s) == alpha]}


def c5_shannon_certificate():
    Y = 1 << 5; all_mask = (1 << 6) - 1
    def h(mask): return {("h", mask): Fraction(1)}
    def add(*es):
        out = {}
        for e in es:
            for k, v in e.items():
                out[k] = out.get(k, Fraction(0)) + v
        return {k: v for k, v in out.items() if v}
    def sc(e, c): return {k: v * Fraction(c) for k, v in e.items() if v * Fraction(c)}
    def submod(a, b): return add(h(a), h(b), sc(h(a & b), -1), sc(h(a | b), -1))
    sub_pairs = [(9, 32), (18, 32), (21, 49), (39, 61), (46, 59), (51, 57), (53, 60)]
    dec_pairs = []
    for i in range(5):
        neigh = (1 << C5_NEIGHBORS[i][0]) | (1 << C5_NEIGHBORS[i][1])
        A = Y | neigh; B = A | (1 << i)
        dec_pairs.append((A, B))
    total = {}
    for a, b in sub_pairs:
        total = add(total, submod(a, b))
    for A, B in dec_pairs:
        total = add(total, h(A), sc(h(B), -1))
    fixed = {0: 0, 9: 2, 18: 2, 17: 2, 21: 3, 63: 5}
    out = {}; const = Fraction(0)
    for (_, mask), v in total.items():
        if mask in fixed:
            const += v * fixed[mask]
        else:
            out[mask] = out.get(mask, Fraction(0)) + v
    expected = {32: Fraction(2)}
    # compare coefficients plus constant -5
    out = {k: v for k, v in out.items() if v}
    # affine expression includes constant -5; represent as tuple (dict,const)
    ok = out == expected and const == Fraction(-5)
    return {"ok": ok, "submod_pairs": sub_pairs, "decoding_equalities": dec_pairs,
            "coefficients": {str(k): str(v) for k, v in out.items()},
            "constant": str(const),
            "result": "2 H(Y) - 5t >= 0 -> H(Y) >= 5t/2"}


def c5_calibration():
    sc = c5_scalar_code(); vc = c5_vector_code(); mais = c5_mais(); sh = c5_shannon_certificate()
    # t=2 lower 5 bits upper5; t=1 lower 2.5 upper3
    subadd = {"t2_lower": "5", "t2_upper": "5", "t1_upper": "3",
              "rate_C_inf": "5/2", "subadditivity": "C_{t+s} <= C_t + C_s via product blocks"}
    return {"ok": sc["ok"] and vc["ok"] and mais["mais"] == 2 and sh["ok"],
            "scalar": sc, "vector": vc, "mais": mais, "shannon": sh,
            "block_bounds": subadd}


def xor_calibration():
    # t=1 distributed identity cost2 vs common XOR cost1; t=2 exhaustive check
    def xor_common(bits2):
        return bits2[0] ^ bits2[1]
    # common source observer sees both, sends XOR: 2 classes (1 bit)
    cs_classes = {}
    # distributed o0 sees bit0, o1 sees bit1; identity messages: 4 pairs (2 bits)
    dx_classes = {}
    for s in range(4):
        b = [(s >> i) & 1 for i in range(2)]
        cs_classes[xor_common(b)] = cs_classes.get(xor_common(b), 0) + 1
        dx_classes[(b[0], b[1])] = dx_classes.get((b[0], b[1]), 0) + 1
    # t=2: common sends 2-bit XOR vector (4 classes), distributed identity sends 4-bit vector (16 classes)
    cs_classes2 = {}; dx_classes2 = {}
    for s in range(16):
        x = [((s >> i) & 1) for i in range(4)]
        # layout two copies of two bits: copy0 bits0,1; copy1 bits2,3
        xorvec = ((x[0] ^ x[1]) << 1) | (x[2] ^ x[3])
        cs_classes2[xorvec] = cs_classes2.get(xorvec, 0) + 1
        dx_classes2[tuple(x)] = dx_classes2.get(tuple(x), 0) + 1
    # injection: non-injective local map has two x with same msg; choose y=0 -> XOR differs
    ok = (len(cs_classes) == 2 and len(dx_classes) == 4 and
          len(cs_classes2) == 4 and len(dx_classes2) == 16)
    return {"ok": ok, "t1_common_classes": len(cs_classes), "t1_distributed_classes": len(dx_classes),
            "t2_common_classes": len(cs_classes2), "t2_distributed_classes": len(dx_classes2),
            "exact_all_t": "distributed C_t=2t; common-source C_t=t (injectivity lower bound + identity/XOR upper)"}


def triangle_calibration():
    u_classes = {}; d_classes = {}
    ok_u = ok_d = True
    for s in range(8):
        x = [(s >> i) & 1 for i in range(3)]
        yu = x[0] ^ x[1] ^ x[2]
        u_classes[yu] = u_classes.get(yu, 0) + 1
        for i in range(3):
            known = [x[j] for j in range(3) if j != i]
            if (yu ^ known[0] ^ known[1]) != x[i]:
                ok_u = False
        yd = (x[0] ^ x[1], x[1] ^ x[2])
        d_classes[yd] = d_classes.get(yd, 0) + 1
        got = [yd[0] ^ x[1], yd[1] ^ x[2], yd[1] ^ (yd[0] ^ x[0])]
        if got != x:
            ok_d = False
    # entropy certificate for directed cycle: masks over X0,X1,X2,Y=8
    h11, h14, h10, h15, h12 = 0b1011, 0b1110, 0b1010, 0b1111, 0b1100
    # submod h11+h14-h10-h15 plus decoder equalities (h10-h11)+(h12-h14) = h12-h15
    expr = {h11: 1, h14: 1, h10: -1, h15: -1}
    for k, v in [(h10, 1), (h11, -1), (h12, 1), (h14, -1)]:
        expr[k] = expr.get(k, 0) + v
    expr = {k: v for k, v in expr.items() if v}
    return {"ok": ok_u and ok_d and len(u_classes) == 2 and len(d_classes) == 4 and expr == {h12: 1, h15: -1},
            "undirected_classes": len(u_classes), "directed_classes": len(d_classes),
            "entropy_identity": expr, "rates": {"undirected": "1", "directed": "2"}}


def zy_witness_and_vamos():
    # 4-var Shannon polymatroid witness h(single)=2, h(01)=4, other pairs=3, triples/all=4
    h = {0: Fraction(0)}
    for mask in range(1, 16):
        c = mask.bit_count()
        if c == 1: val = 2
        elif c == 2: val = 4 if (mask & 3) == 3 else 3
        else: val = 4
        h[mask] = Fraction(val)
    # verify all monotonic/submod pairs (subset check)
    shannon_ok = True
    for A in range(16):
        for B in range(16):
            if h[A] + h[B] < h[A | B] + h[A & B]:
                shannon_ok = False
            if (A & ~B) == 0 and h[A] > h[B]:
                shannon_ok = False
    def I(A, B, C=0): return h[A | C] + h[B | C] - h[A | B | C] - h[C]
    zy = I(1, 2) + I(1, 6) + 3 * I(4, 8, 1) + I(4, 8, 2) - 2 * I(4, 8)
    # Vamos V8 matroid rank with five 4-element nonbases
    nonbases = {frozenset({0,1,2,3}), frozenset({0,1,4,5}), frozenset({0,1,6,7}),
                frozenset({2,3,4,5}), frozenset({2,3,6,7})}
    def rank(S):
        S = frozenset(S); k = len(S)
        if k <= 3: return k
        if k == 4 and S in nonbases: return 3
        return min(4, k)
    # verify rank axioms over all 256 subsets
    subsets = [frozenset(x for x in range(8) if (m >> x) & 1) for m in range(256)]
    matroid_ok = rank(()) == 0 and all(0 <= rank(S) <= len(S) for S in subsets)
    for A in subsets:
        for B in subsets:
            if A <= B and rank(A) > rank(B): matroid_ok = False
            if rank(A) + rank(B) < rank(A & B) + rank(A | B): matroid_ok = False
    A, B, C, D = (frozenset({0,1}), frozenset({2,3}), frozenset({4,5}), frozenset({6,7}))
    lhs = rank(A|B)+rank(A|C)+rank(A|D)+rank(B|C)+rank(B|D)
    rhs = rank(A)+rank(B)+rank(C|D)+rank(A|B|C)+rank(A|B|D)
    defect = lhs - rhs
    return {"ok": shannon_ok and zy == Fraction(-1) and matroid_ok and defect == -1,
            "zy_functional": str(zy), "shannon_valid": shannon_ok,
            "vamos_ingleton_lhs": lhs, "vamos_ingleton_rhs": rhs,
            "vamos_ingleton_defect": defect, "matroid_ok": matroid_ok}


def swap_schedule_certificate(L, t):
    """Concrete bit-moving schedule swapping X,Y across a path of L edges.

    Sites 0..L hold tokens: X at 0, Y at L, blanks in between (per copy).
    Move X right to L-1 by L-1 adjacent moves; swap X,Y across edge L-1/L
    (2 bit-crossings); move Y left to 0 by L-1 adjacent moves.  Count exact
    bit-crossings and verify initial/final site occupancy for each copy.
    """
    per_copy = []
    for copy in range(t):
        sites = [None] * (L + 1)
        sites[0] = f"X{copy}"; sites[L] = f"Y{copy}"
        start = list(sites)
        crossings = 0
        # move X right from 0 to L-1
        for i in range(L - 1):
            assert sites[i] == f"X{copy}" and sites[i + 1] is None
            sites[i], sites[i + 1] = sites[i + 1], sites[i]
            crossings += 1
        # adjacent swap X,Y at edge L-1 -- L: each token moves one edge => 2 bit-crossings
        assert sites[L - 1] == f"X{copy}" and sites[L] == f"Y{copy}"
        sites[L - 1], sites[L] = sites[L], sites[L - 1]
        crossings += 2
        # move Y left from L-1 to 0
        for i in range(L - 1, 0, -1):
            assert sites[i] == f"Y{copy}" and sites[i - 1] is None
            sites[i], sites[i - 1] = sites[i - 1], sites[i]
            crossings += 1
        final_ok = (sites[0] == f"Y{copy}" and sites[L] == f"X{copy}"
                    and all(sites[i] is None for i in range(1, L)))
        per_copy.append({"copy": copy, "initial": start, "final": sites,
                         "final_ok": final_ok, "bit_crossings": crossings})
    total = sum(x["bit_crossings"] for x in per_copy)
    return {"ok": all(x["final_ok"] and x["bit_crossings"] == 2 * L for x in per_copy)
                  and total == 2 * L * t,
            "L": L, "t": t, "total_bit_crossings": total,
            "per_copy": per_copy}


def locality_calibration():
    # Swap schedule model-level certificates + cut dependency counts
    swap_rows = []
    for L in (2, 3, 4):
        for t in (1, 2, 5):
            sch = swap_schedule_certificate(L, t)
            swap_rows.append({"L": L, "t": t, "total_bit_crossings": sch["total_bit_crossings"],
                              "per_copy_bit_distance": str(Fraction(sch["total_bit_crossings"], t)),
                              "equals_2L": sch["ok"],
                              "model_schedule": sch})
            # Each of L cuts separates endpoints; each independent copy needs both
            # X and Y bits across every cut (dependency counts t+t = 2t per cut).
    # conflicting layouts G1 path 0-1-2-3, G2 path 0-2-1-3; exhaustive 24 permutations
    def layout(perm, edges):
        pos = {v: i for i, v in enumerate(perm)}
        return sum(abs(pos[u] - pos[v]) for u, v in edges)
    G1 = [(0,1),(1,2),(2,3)]
    G2 = [(0,2),(2,1),(1,3)]
    perms = list(permutations(range(4)))
    vals = [(layout(p, G1), layout(p, G2)) for p in perms]
    min1 = min(a for a, b in vals); min2 = min(b for a, b in vals)
    min_both = min(a + b for a, b in vals)
    return {"ok": all(r["equals_2L"] for r in swap_rows) and min1 == 3 and min2 == 3 and min_both == 8,
            "swap_rows": swap_rows,
            "layout": {"min_G1": min1, "min_G2": min2,
                       "min_combined": min_both, "separate_sum": min1 + min2,
                       "conflict_gap": min_both - (min1 + min2)}}

