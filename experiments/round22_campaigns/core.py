"""Exact scoped campaign checks for Round 22.

Covers:
- distributed vs common-source observation topology (XOR gap, all t);
- directed vs undirected triangle index coding;
- Vamos matroid rank/Ingleton obstruction;
- Zhang-Yeung Shannon-polymatroid witness.
Only int/Fraction/itertools/stdlib; no floats/RNG/clock/third-party/sibling imports.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product

CAPS = {
    "xor_exact_t_max": 2,
    "triangle_exact_inputs": 8,
    "matroid_elements": 8,
    "polymatroid_variables": 4,
}


def partitions(n):
    out = []

    def rec(i, cur, mx):
        if i == n:
            out.append(tuple(cur))
            return
        for lab in range(mx + 1):
            cur.append(lab)
            rec(i + 1, cur, max(mx, lab + 1))
            cur.pop()

    rec(0, [], 0)
    return tuple(out)


def nclasses(p):
    return len(set(p))


def bits_for_count(q):
    # exact bit length only when power of two; here q up to 4 for 4 states except 3.
    if q <= 0 or (q & (q - 1)) != 0:
        return None
    return q.bit_length() - 1


# ---------------------------------------------------------------------------
# Distributed vs common-source XOR recovery
# ---------------------------------------------------------------------------


def xor_partition_exhaustive(t: int):
    """Exact minimum message-bit product for distributed XOR on t-bit sources."""
    n = 1 << t
    ps = partitions(n)
    qs = [nclasses(p) for p in ps]
    # Each local map f0(X), f1(Y); joint transcript must determine X xor Y for all x,y.
    best_prod = None
    best_profile = None
    feasible_count = 0
    for i0, p0 in enumerate(ps):
        for i1, p1 in enumerate(ps):
            good = True
            # For every transcript pair (a,b), all (x,y) mapping to it have same x^y.
            seen = {}
            for x in range(n):
                for y in range(n):
                    key = (p0[x], p1[y])
                    val = x ^ y
                    if key in seen and seen[key] != val:
                        good = False
                        break
                    seen[key] = val
                if not good:
                    break
            if not good:
                continue
            feasible_count += 1
            prof = (qs[i0], qs[i1])
            prod = prof[0] * prof[1]
            if best_prod is None or prod < best_prod:
                best_prod = prod
                best_profile = list(prof)
    # Numerical minimum bit cost is log2(best_prod); best product is a power of two here.
    best_bits = bits_for_count(best_prod) if best_prod is not None else None
    # Common-source (both observe x,y) minimum: one sends x^y (n classes), other constant.
    common_product = n
    common_bits = t
    return {
        "t": t,
        "local_alphabet": n,
        "partition_count": len(ps),
        "pairs_checked": len(ps) ** 2,
        "feasible_pairs": feasible_count,
        "distributed_min_product": best_prod,
        "distributed_min_profile": best_profile,
        "distributed_min_bits": best_bits,
        "common_source_min_product": common_product,
        "common_source_min_bits": common_bits,
        "distributed_exact_2t": best_bits == 2 * t,
        "common_exact_t": common_bits == t,
        "gap_bits": (best_bits - common_bits) if best_bits is not None else None,
    }


def distributed_xor_all_t_certificate():
    return {
        "statement": (
            "For every t>=1, two independent t-bit sources X,Y and local encoders f(X), g(Y) whose "
            "joint transcript determines X xor Y have |im f|>=2^t and |im g|>=2^t: if f(x)=f(x') for x!=x', "
            "fix any y; then the transcript is identical but xor differs. Thus cost >=2t bits; sending X and Y "
            "raw attains 2t. Common-source encoders observing (X,Y) only need |im|>=2^t and cost t (send X xor Y). "
            "Gap exactly t bits (1 per period) persists for every t."
        ),
        "all_t_claim": "distributed C_t=2t; common-source C_t=t; normalized gap 1",
    }


# ---------------------------------------------------------------------------
# Directed vs undirected triangle index coding
# ---------------------------------------------------------------------------


def triangle_codes():
    # Undirected triangle: each receiver knows the other two bits; send XOR of all 3.
    # Directed 3-cycle: receiver i knows x_{(i+1)%3}; send (x0^x1, x1^x2).
    undirected_classes = {}
    directed_classes = {}
    ok_u = True
    ok_d = True
    dec_u = []
    dec_d = []
    for s in range(8):
        x = [(s >> i) & 1 for i in range(3)]
        # undirected
        yu = x[0] ^ x[1] ^ x[2]
        undirected_classes[yu] = undirected_classes.get(yu, 0) + 1
        for i in range(3):
            known = [x[j] for j in range(3) if j != i]
            got = yu ^ known[0] ^ known[1]
            if got != x[i]:
                ok_u = False
        # directed cycle: receiver i knows x[(i+1)%3]
        yd = (x[0] ^ x[1], x[1] ^ x[2])
        directed_classes[yd] = directed_classes.get(yd, 0) + 1
        # rec0 knows x1 -> x0=yd0^x1
        # rec1 knows x2 -> x1=yd1^x2
        # rec2 knows x0 -> x1=yd0^x0; x2=yd1^x1
        got_d = [yd[0] ^ x[1], yd[1] ^ x[2], yd[1] ^ ((yd[0] ^ x[0]))]
        if got_d != x:
            ok_d = False
        if s == 0:
            dec_u = ["x_i = y xor XOR(other two known bits)" for i in range(3)]
            dec_d = [
                "rec0: x0 = y0 xor x1",
                "rec1: x1 = y1 xor x2",
                "rec2: x1 = y0 xor x0; x2 = y1 xor x1",
            ]
    return {
        "undirected": {
            "ok": ok_u and len(undirected_classes) == 2,
            "broadcast_classes": len(undirected_classes),
            "bits": 1,
            "decoders": dec_u,
            "all_8_states_verified": ok_u,
        },
        "directed": {
            "ok": ok_d and len(directed_classes) == 4,
            "broadcast_classes": len(directed_classes),
            "bits": 2,
            "decoders": dec_d,
            "all_8_states_verified": ok_d,
        },
        "rates_all_t": {
            "undirected": "1 bit per copy (send XOR of t-bit vectors; lower q>=2^t by fixing other two)",
            "directed": "2 bits per copy (send y0=x0 xor x1, y1=x1 xor x2; all-t entropy lower 2t)",
        },
    }


def directed_triangle_entropy_certificate():
    # Variables X0,X1,X2 bits 0,1,2 and Y bit3 (mask8). For directed cycle:
    # receiver0 knows X1: h(Y,X1)=h(Y,X0,X1)
    # receiver1 knows X2: h(Y,X2)=h(Y,X1,X2)
    # Submodularity on sets {Y,X0,X1} (mask11) and {Y,X1,X2} (mask14):
    # h11+h14 >= h10 + h15. Substitute h11=h10 and h14=h12:
    # h12 >= h15 = 3t. Since H(Y,X2)<=H(Y)+H(X2)=H(Y)+t, H(Y)>=2t.
    Y = 8
    h11 = 0b1011
    h14 = 0b1110
    h10 = 0b1010
    h15 = 0b1111
    h12 = 0b1100
    # Exact symbolic identity: h11+h14-h10-h15 = h12 - h15 under decoding equalities
    # row vectors over masks with h15=3t.
    coeff = {h11: 1, h14: 1, h10: -1, h15: -1}
    # decoding equalities: h11-h10=0, h14-h12=0. Add to get h12-h15.
    combined = dict(coeff)
    combined[h10] = combined.get(h10, 0) + 1
    combined[h11] = combined.get(h11, 0) - 1
    combined[h14] = combined.get(h14, 0) - 1
    combined[h12] = combined.get(h12, 0) + 1
    combined = {k: v for k, v in combined.items() if v}
    return {
        "ok": combined == {h12: 1, h15: -1},
        "submod_sets": [h11, h14],
        "intersection": h10,
        "union": h15,
        "decoding_equalities": ["h11=h10 (rec0 knows X1 decodes X0)", "h14=h12 (rec1 knows X2 decodes X1)"],
        "result": "H(Y,X2) >= 3t; H(Y)>=2t because H(X2)=t",
        "unnormalized_identity": "submod + (h10-h11) + (h12-h14) = h12-h15 = H(Y,X2)-H(X0,X1,X2)",
    }


# ---------------------------------------------------------------------------
# Vamos matroid rank/Ingleton obstruction
# ---------------------------------------------------------------------------

VAMOS_NONBASES = (
    frozenset({0, 1, 2, 3}),
    frozenset({0, 1, 4, 5}),
    frozenset({0, 1, 6, 7}),
    frozenset({2, 3, 4, 5}),
    frozenset({2, 3, 6, 7}),
)


def vamos_rank(S):
    S = frozenset(S)
    k = len(S)
    if k <= 3:
        return k
    if k == 4 and S in VAMOS_NONBASES:
        return 3
    return min(4, k)


def check_vamos_matroid():
    elems = range(8)
    subsets = [frozenset(s) for r in range(9) for s in combinations(elems, r)]
    # matroid rank axioms: normalization, monotonicity, submodularity, r(S)<=|S|
    normalized = vamos_rank(()) == 0
    unit = all(0 <= vamos_rank(S) <= len(S) for S in subsets)
    mono = all(vamos_rank(A) <= vamos_rank(B) for A in subsets for B in subsets if A <= B)
    submod_bad = []
    for A in subsets:
        for B in subsets:
            if vamos_rank(A) + vamos_rank(B) < vamos_rank(A & B) + vamos_rank(A | B):
                submod_bad.append((sorted(A), sorted(B)))
    A = frozenset({0, 1})
    B = frozenset({2, 3})
    C = frozenset({4, 5})
    D = frozenset({6, 7})
    lhs = (vamos_rank(A | B) + vamos_rank(A | C) + vamos_rank(A | D)
           + vamos_rank(B | C) + vamos_rank(B | D))
    rhs = (vamos_rank(A) + vamos_rank(B) + vamos_rank(C | D)
           + vamos_rank(A | B | C) + vamos_rank(A | B | D))
    return {
        "ok": normalized and unit and mono and not submod_bad and lhs < rhs,
        "subset_count": len(subsets),
        "normalized": normalized,
        "unit_bound": unit,
        "monotone": mono,
        "submodularity_failures": submod_bad,
        "nonbases": [sorted(x) for x in VAMOS_NONBASES],
        "partition": [[0, 1], [2, 3], [4, 5], [6, 7]],
        "ingleton_lhs": lhs,
        "ingleton_rhs": rhs,
        "ingleton_defect": lhs - rhs,
        "interpretation": (
            "Vamos V8 is a rank-4 matroid on 8 elements violating Ingleton's inequality by defect -1. "
            "Since every linearly representable matroid satisfies Ingleton for every choice of four subsets, "
            "this is an exact representability obstruction over every field."
        ),
    }


# ---------------------------------------------------------------------------
# Zhang-Yeung non-Shannon witness (4-variable Shannon polymatroid)
# ---------------------------------------------------------------------------

ZY_H = {
    frozenset(): 0,
    frozenset({0}): 2, frozenset({1}): 2, frozenset({2}): 2, frozenset({3}): 2,
    frozenset({0, 1}): 4,
    frozenset({0, 2}): 3, frozenset({0, 3}): 3,
    frozenset({1, 2}): 3, frozenset({1, 3}): 3, frozenset({2, 3}): 3,
    frozenset({0, 1, 2}): 4, frozenset({0, 1, 3}): 4,
    frozenset({0, 2, 3}): 4, frozenset({1, 2, 3}): 4,
    frozenset({0, 1, 2, 3}): 4,
}


def hval(S):
    return Fraction(ZY_H[frozenset(S)])


def mutual(A, B, C=None):
    A, B, C = frozenset(A), frozenset(B), frozenset(C) if C is not None else frozenset()
    if C:
        return hval(A | C) + hval(B | C) - hval(A | B | C) - hval(C)
    return hval(A) + hval(B) - hval(A | B)


def check_zhang_yeung_polymatroid():
    subsets = [frozenset(s) for r in range(5) for s in combinations(range(4), r)]
    # Shannon polymatroid: normalized, monotone, submodular
    norm = hval(()) == 0
    mono_bad = []
    submod_bad = []
    for A in subsets:
        for B in subsets:
            if A <= B and hval(A) > hval(B):
                mono_bad.append((sorted(A), sorted(B)))
            if hval(A) + hval(B) < hval(A & B) + hval(A | B):
                submod_bad.append((sorted(A), sorted(B)))
    # Variables indices 0=A,1=B,2=C,3=D for ZY:
    # I(A;B) + I(A;C,D) + 3 I(C;D|A) + I(C;D|B) - 2 I(C;D) >= 0
    I_AB = mutual({0}, {1})
    I_A_CD = mutual({0}, {2, 3})
    I_CD_A = mutual({2}, {3}, {0})
    I_CD_B = mutual({2}, {3}, {1})
    I_CD = mutual({2}, {3})
    zy_lhs = I_AB + I_A_CD + 3 * I_CD_A + I_CD_B - 2 * I_CD
    return {
        "ok": norm and not mono_bad and not submod_bad and zy_lhs == -1,
        "normalized": norm,
        "monotonicity_failures": mono_bad,
        "submodularity_failures": submod_bad,
        "values": {str(sorted(k)): str(v) for k, v in ZY_H.items()},
        "mutual_informations": {
            "I(A;B)": str(I_AB), "I(A;CD)": str(I_A_CD),
            "I(C;D|A)": str(I_CD_A), "I(C;D|B)": str(I_CD_B),
            "I(C;D)": str(I_CD),
        },
        "zy_expression_left_minus_rhs": str(zy_lhs),
        "interpretation": (
            "This 4-variable Shannon polymatroid satisfies monotonicity and all submodularity inequalities "
            "but gives -1 for the Zhang-Yeung non-Shannon expression. Since every entropic vector satisfies "
            "the Zhang-Yeung inequality, the polymatroid is not entropic, certifying strict inclusion of "
            "the Shannon cone in the entropic cone (and showing Shannon-only relaxation can fail)."
        ),
    }


def structural_summary():
    return {
        "collapse_conditions_proved": [
            "finite common-source full-recovery hypergraphs with unrestricted local messages collapse to t*tau_f (R22HG-03)",
            "finite pairwise graph joint encoding with constants allowed collapses to 2t*tau_f beyond threshold (R21JE-03/R22CF-03)",
            "undirected triangle index coding rate1 and directed 3-cycle rate2 are exact all-t constants; MAIS matches for these small topologies",
        ],
        "persistent_separations_proved": [
            "distributed XOR local observation: 2t vs common-source t (gap t, all t)",
            "C5 index coding: Shannon/operational 5t/2 vs MAIS/cut 2t (gap t/2, all t)",
            "constants-forbidden stars: additive W-2tau gap survives finite t but normalized gap vanishes",
        ],
        "obstruction_certificates": [
            "Zhang-Yeung Shannon polymatroid with ZY=-1: Shannon cone strictly wider than entropic cone",
            "Vamos matroid Ingleton defect -1: non-representability over every field",
        ],
        "open_classification": (
            "No general necessity-and-sufficiency theorem for arbitrary finite operational instances is claimed; "
            "observation locality, side information, non-Shannon/matroid obstructions, and entropy decidability "
            "remain explicit open/undecidability frontiers."
        ),
    }
