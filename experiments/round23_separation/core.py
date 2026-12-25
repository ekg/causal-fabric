"""Round-23 explicit operational family whose gap survives every Shannon inequality.

The operational family is the 11-message multiple-unicast index-coding instance
from Sun-Jafar (arXiv:1303.7000 / IEEE TIT 2015), represented in the Round-23
distributed observation/demand model as one full-observation broadcast observer
and 11 receivers with heterogeneous side information and demands.

Exact certificates in this module (stdlib + Fraction only):

1. A Shannon-polymatroid entropy vector on 12 variables (11 messages + Y) with
   H(W_i)=10 (normalized source entropy 1/10 scale), H(Y)=25, all source
   independence/determinism/decoder constraints, monotonicity and all 8,386,560
   submodularity pairs verified.  Normalized Shannon objective H(Y)/H(W_i)=5/2.
2. A linear-combination certificate proving 11*H(Y) >= 28*H(W_i) from exact
   operational decoder equalities, Shannon monotonicity/submodularity for the
   conditional-entropy profile T(E)=H(Y|W_{E^c}), and two applications of the
   classical Zhang-Yeung non-Shannon inequality.  Normalized lower bound 28/11.
3. An explicit 3-clique XOR broadcast code verified over all 2^11=2048 states,
   giving asymptotic upper bound C_infinity <= 3 via block concatenation.
4. Thus C_infinity >= 28/11 > 5/2 = Shannon relaxation witness, with exact gap
   1/22, while no finite-block failure is used for the asymptotic claim.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product

CAPS = {
    "messages": 11,
    "shannon_state_checks": 1 << 12,
    "operational_states_t1": 1 << 11,
    "clique_cover_bits": 3,
    "scale_message_entropy": 10,
    "scale_broadcast_entropy": 25,
}

# 1-indexed messages 1..11 -> bit positions 0..10
N_MESSAGES = 11
ALL = (1 << N_MESSAGES) - 1
Y_BIT = 1 << N_MESSAGES


def M(*xs: int) -> int:
    m = 0
    for x in xs:
        if not (1 <= x <= N_MESSAGES):
            raise ValueError(f"message index {x} out of range 1..11")
        m |= 1 << (x - 1)
    return m


INTERFERENCE = {
    1: frozenset({4, 5}),
    2: frozenset({5}),
    3: frozenset(),
    4: frozenset(),
    5: frozenset({2}),
    6: frozenset({2, 3}),
    7: frozenset({1, 3}),
    8: frozenset({2, 4}),
    9: frozenset({3, 4}),
    10: frozenset({3, 5}),
    11: frozenset({4, 6}),
}
SIDE_INFO = {
    i: frozenset(set(range(1, N_MESSAGES + 1)) - ({i} | set(INTERFERENCE[i])))
    for i in range(1, N_MESSAGES + 1)
}

# ---------------------------------------------------------------------------
# Exact conditional-entropy profile and Shannon relaxation witness
# ---------------------------------------------------------------------------

_SMALL_PAIRS = {
    (1, 3), (2, 3), (2, 4), (3, 4), (3, 5), (4, 5), (4, 6)
}
_SMALL_TRIPLES = {
    (1, 2, 3), (1, 3, 5), (1, 3, 4), (2, 3, 4), (3, 4, 5),
    (2, 3, 5), (2, 4, 5), (3, 4, 6), (2, 4, 6), (4, 5, 6),
}


def t_paper(E: int) -> Fraction:
    """Sun-Jafar polymatroid T(E) on message subsets (1-indexed bits)."""
    xs = tuple(i + 1 for i in range(N_MESSAGES) if (E >> i) & 1)
    k = len(xs)
    if k == 0:
        return Fraction(0)
    if k == 1:
        return Fraction(2, 5)
    if k == 2:
        return Fraction(3, 5) if xs in _SMALL_PAIRS else Fraction(4, 5)
    if k == 3:
        return Fraction(4, 5) if xs in _SMALL_TRIPLES else Fraction(1)
    if k == 4:
        return Fraction(4, 5) if xs == (2, 3, 4, 5) else Fraction(1)
    return Fraction(1)


def shannon_h_scaled(mask: int) -> int:
    """Integer-scaled Shannon entropy vector on variables W1..W11,Y.

    Scale: each message entropy is 10, H(Y)=25 (normalized H(Y)/H(W_i)=5/2).
    For a mask without Y: h(W_A)=10|A|.
    For a mask with Y and message set A: h(Y,W_A)=10|A|+25*T(A^c).
    """
    m = mask & ALL
    if mask & Y_BIT:
        return 10 * m.bit_count() + int(25 * t_paper(ALL ^ m))
    return 10 * m.bit_count()


def verify_shannon_vector():
    """Verify all normalization, monotonicity and all-pair submodularity."""
    vals = [shannon_h_scaled(mask) for mask in range(1 << (N_MESSAGES + 1))]
    if vals[0] != 0:
        return {"ok": False, "reason": "h(empty)!=0"}
    # Source independence and Y determinism.
    src_ok = all(vals[m] == 10 * m.bit_count() for m in range(ALL + 1))
    det_ok = vals[Y_BIT | ALL] == vals[ALL] == 110
    # Monotonicity by one-bit deletions is sufficient by transitivity.
    mono_ok = True
    mono_checks = 0
    for A in range(1 << (N_MESSAGES + 1)):
        for i in range(N_MESSAGES + 1):
            if (A >> i) & 1:
                mono_checks += 1
                if vals[A] < vals[A ^ (1 << i)]:
                    mono_ok = False
    # Decoder constraints: H(W_i | Y, side_info_i)=0.
    dec_ok = True
    dec_rows = []
    for i in range(1, N_MESSAGES + 1):
        side = 0
        for j in SIDE_INFO[i]:
            side |= 1 << (j - 1)
        base = Y_BIT | side
        with_i = base | (1 << (i - 1))
        ok = vals[with_i] == vals[base]
        dec_ok = dec_ok and ok
        dec_rows.append({"message": i, "side_info": sorted(SIDE_INFO[i]), "eq_ok": ok})
    # All pair submodularity; exact ints.  8,386,560 unordered pairs for 12 vars.
    submod_ok = True
    submod_checks = 0
    bad_pair = None
    for A in range(1 << (N_MESSAGES + 1)):
        vA = vals[A]
        for B in range(A + 1, 1 << (N_MESSAGES + 1)):
            submod_checks += 1
            if vA + vals[B] < vals[A | B] + vals[A & B]:
                submod_ok = False
                bad_pair = (A, B)
                break
        if not submod_ok:
            break
    return {
        "ok": bool(src_ok and det_ok and mono_ok and dec_ok and submod_ok),
        "source_independence": src_ok,
        "y_determinism": det_ok,
        "monotonicity": mono_ok,
        "mono_checks": mono_checks,
        "decoder_equalities": dec_ok,
        "decoder_rows": dec_rows,
        "submodularity": submod_ok,
        "submod_checks": submod_checks,
        "bad_pair": bad_pair,
        "H_Y_scaled": vals[Y_BIT],
        "H_message_scaled": vals[1],
        "normalized_H_Y": str(Fraction(vals[Y_BIT], vals[1])),
        "raw_witness_values_sample": {
            "h(Y)": vals[Y_BIT],
            "h(W1)": vals[1],
            "h(Y,W_all)": vals[Y_BIT | ALL],
            "h(W_all)": vals[ALL],
        },
    }


def t_profile_checks():
    """Verify monotonicity and all-pair submodularity of T(E) (2048 masks)."""
    T = [t_paper(e) for e in range(1 << N_MESSAGES)]
    mono = True
    for E in range(1 << N_MESSAGES):
        for i in range(N_MESSAGES):
            if (E >> i) & 1 and T[E] < T[E ^ (1 << i)]:
                mono = False
    submod = True
    checks = 0
    for A in range(1 << N_MESSAGES):
        tA = T[A]
        for B in range(A + 1, 1 << N_MESSAGES):
            checks += 1
            if tA + T[B] < T[A | B] + T[A & B]:
                submod = False
                break
        if not submod:
            break
    dec_ok = True
    for i in range(1, N_MESSAGES + 1):
        I = 0
        for j in INTERFERENCE[i]:
            I |= 1 << (j - 1)
        bit = 1 << (i - 1)
        if T[I | bit] - T[I] != Fraction(2, 5):
            dec_ok = False
    return {"ok": mono and submod and dec_ok, "monotonicity": mono,
            "submodularity": submod, "submod_checks": checks,
            "decoder_profile_difference_ok": dec_ok}

# ---------------------------------------------------------------------------
# Exact linear-combination certificate for 11 H(Y) >= 28 H(W_i)
# ---------------------------------------------------------------------------

# T(E) expressions are dicts keyed by message-subset mask E; T(0)=0 omitted.
def _e_zero():
    return [{}, Fraction(0)]


def _e_var(E: int):
    if E == 0:
        return [{}, Fraction(0)]
    return [{(("T", E)): Fraction(1)}, Fraction(0)]


def _e_add(dst, src, coef=Fraction(1)):
    coef = Fraction(coef)
    for k, v in src[0].items():
        nv = dst[0].get(k, Fraction(0)) + coef * v
        if nv:
            dst[0][k] = nv
        elif k in dst[0]:
            del dst[0][k]
    dst[1] += coef * src[1]
    return dst


def _e_repr(e):
    return ({str(k[1]): str(v) for k, v in sorted(e[0].items())}, str(e[1]))


class Proof:
    def __init__(self, expr, kind, ineq=None, eq=None):
        self.expr = expr
        self.kind = kind
        self.ineq = ineq or {}
        self.eq = eq or {}


class Cert:
    def __init__(self):
        self.ineq_atoms = {}
        self.eq_atoms = {}

    def atom_ineq(self, expr, name, family, args):
        key = name
        if key in self.ineq_atoms:
            old = self.ineq_atoms[key]
            if old["expr"] != expr:
                raise ValueError(f"conflicting duplicate atom {key}")
            return Proof(expr, "ineq", {key: Fraction(1)}, {})
        self.ineq_atoms[key] = {"expr": expr, "family": family, "args": args}
        return Proof(expr, "ineq", {key: Fraction(1)}, {})

    def atom_eq(self, expr, name, family, args):
        key = name
        if key in self.eq_atoms:
            old = self.eq_atoms[key]
            if old["expr"] != expr:
                raise ValueError(f"conflicting duplicate eq atom {key}")
            return Proof(expr, "eq", {}, {key: Fraction(1)})
        self.eq_atoms[key] = {"expr": expr, "family": family, "args": args}
        return Proof(expr, "eq", {}, {key: Fraction(1)})

    def combine(self, terms):
        expr = _e_zero()
        ineq, eq = {}, {}
        for p, c in terms:
            c = Fraction(c)
            if p.kind == "ineq" and c < 0:
                raise ValueError("negative multiplier on inequality")
            _e_add(expr, p.expr, c)
            for k, v in p.ineq.items():
                ineq[k] = ineq.get(k, Fraction(0)) + c * v
            for k, v in p.eq.items():
                eq[k] = eq.get(k, Fraction(0)) + c * v
        ineq = {k: v for k, v in ineq.items() if v}
        eq = {k: v for k, v in eq.items() if v}
        if any(v < 0 for v in ineq.values()):
            raise ValueError("negative final inequality weight")
        return Proof(expr, "ineq" if ineq else "eq", ineq, eq)

    # Valid T-level atoms; each is justified in notes.md from tm masks.
    def submod(self, A, B):
        e = _e_zero()
        _e_add(e, _e_var(A), 1)
        _e_add(e, _e_var(B), 1)
        _e_add(e, _e_var(A | B), -1)
        _e_add(e, _e_var(A & B), -1)
        return self.atom_ineq(e, f"shannon_submod_{A}_{B}", "shannon_submod", [A, B])

    def mono(self, A, B):
        if A & ~B:
            raise ValueError("monotonicity requires A subset B")
        e = _e_zero()
        _e_add(e, _e_var(B), 1)
        _e_add(e, _e_var(A), -1)
        return self.atom_ineq(e, f"shannon_mono_{A}_{B}", "shannon_mono", [A, B])

    def dec_eq(self, k, E):
        bit = 1 << (k - 1)
        if E & bit:
            raise ValueError("k in E")
        if not INTERFERENCE[k] >= {i + 1 for i in range(N_MESSAGES) if (E >> i) & 1}:
            raise ValueError("E not subset of interference set")
        e = _e_zero()
        _e_add(e, _e_var(E | bit), 1)
        _e_add(e, _e_var(E), -1)
        e[1] -= 1
        return self.atom_eq(e, f"decoder_eq_{k}_{E}", "decoder_eq", [k, E])

    def zy_cond(self, EA, EB, EC, ED, name):
        def h_expr(mask):
            m = mask & ALL
            out = _e_zero()
            if mask & Y_BIT:
                A = ALL ^ m
                _e_add(out, _e_var(A), 1)
                out[1] += Fraction(m.bit_count())
            else:
                out[1] += Fraction(m.bit_count())
            return out
        g = lambda E: Y_BIT | (ALL ^ E)
        A, B, C, D = map(g, (EA, EB, EC, ED))
        e = _e_zero()
        for mask, c in [
            (A | C, 3), (A | D, 3), (C | D, 3), (B | C, 1), (B | D, 1),
            (C, -2), (D, -2), (A | B, -1), (A, -1), (B | C | D, -1),
            (A | C | D, -4),
        ]:
            _e_add(e, h_expr(mask), c)
        return self.atom_ineq(e, name, "zhang_yeung", [EA, EB, EC, ED])

    def inf_edge(self, dest, i, j, cert):
        pair = M(i, j)
        if not (INTERFERENCE[dest] >= {i, j}):
            raise ValueError("not an alignment edge at dest")
        d = cert.dec_eq(dest, pair)
        mono = cert.mono(pair | (1 << (dest - 1)), ALL)
        return cert.combine([(mono, 1), (d, 1)])


def build_zy_certificate():
    """Construct and verify the exact 11*T(all) - 28 >= 0 certificate."""
    cert = Cert()
    # Two ZY applications on the four message-group random variables.
    zy1 = cert.zy_cond(M(2, 4, 5), M(2, 3, 5), M(2, 3, 4), M(3, 4, 5), "zy_original")
    zy2 = cert.zy_cond(M(2, 3, 5), M(2, 4, 5), M(2, 3, 4), M(3, 4, 5), "zy_switched_AB")

    # First alignment-chain pair.
    p1 = cert.combine([
        (cert.submod(M(1, 3), M(3, 4, 5)), 1),
        (cert.mono(M(1, 4, 5), M(1, 3, 4, 5)), 1),
        (cert.dec_eq(1, M(4, 5)), 1),
        (cert.dec_eq(3, 0), 1),
        (cert.inf_edge(7, 1, 3, cert), 1),
    ])
    # Symmetric alignment-chain pair.
    p2 = cert.combine([
        (cert.submod(M(4, 6), M(2, 3, 4)), 1),
        (cert.mono(M(2, 3, 6), M(2, 3, 4, 6)), 1),
        (cert.dec_eq(6, M(2, 3)), 1),
        (cert.dec_eq(4, 0), 1),
        (cert.inf_edge(11, 4, 6, cert), 1),
    ])
    p22 = cert.combine([(p1, 1), (p2, 1)])  # T234+T345 >= 6-2H+T23+T45

    # T25 = 2 from decoder equalities of receivers 5,2 and T0=0.
    eq25 = cert.combine([
        (cert.dec_eq(5, M(2)), 1),
        (cert.dec_eq(2, 0), 1),
    ])
    eq3 = cert.dec_eq(3, 0)
    eq4 = cert.dec_eq(4, 0)

    p29 = cert.combine([
        (zy1, 1),
        (cert.inf_edge(8, 2, 4, cert), 3),
        (cert.inf_edge(9, 3, 4, cert), 3),
        (cert.inf_edge(10, 3, 5, cert), 1),
        (cert.mono(M(2, 5), M(2, 4, 5)), 1),
        (eq25, 2),
        (eq3, 1),
        (eq4, 4),
    ])
    p30 = cert.combine([
        (zy2, 1),
        (cert.inf_edge(10, 3, 5, cert), 3),
        (cert.inf_edge(9, 3, 4, cert), 3),
        (cert.inf_edge(8, 2, 4, cert), 1),
        (cert.mono(M(2, 5), M(2, 3, 5)), 1),
        (eq25, 2),
        (eq3, 4),
        (eq4, 1),
    ])
    p31 = cert.combine([(p29, Fraction(1, 2)), (p30, Fraction(1, 2))])
    final = cert.combine([(p31, 1), (p22, 2)])

    target = _e_zero()
    _e_add(target, _e_var(ALL), 11)
    target[1] -= 28
    expr_eq_target = final.expr[0] == target[0] and final.expr[1] == target[1]
    all_pos = all(v >= 0 for v in final.ineq.values())
    return {
        "ok": bool(expr_eq_target and all_pos and final.kind == "ineq"),
        "target": _e_repr(target),
        "final_expression": _e_repr(final.expr),
        "inequality_atom_count": len(cert.ineq_atoms),
        "equality_atom_count": len(cert.eq_atoms),
        "final_ineq_weights": {k: str(v) for k, v in sorted(final.ineq.items())},
        "final_eq_weights": {k: str(v) for k, v in sorted(final.eq.items())},
        "intrinsic_inequalities": {
            "shannon_submod": sum(1 for a in cert.ineq_atoms.values() if a["family"] == "shannon_submod"),
            "shannon_mono": sum(1 for a in cert.ineq_atoms.values() if a["family"] == "shannon_mono"),
            "zhang_yeung": sum(1 for a in cert.ineq_atoms.values() if a["family"] == "zhang_yeung"),
            "decoder_eq": len(cert.eq_atoms),
        },
        "certificate_steps": 8,
        "normalized_bound": str(Fraction(28, 11)),
        "shannon_witness_value": str(Fraction(5, 2)),
        "gap_over_shannon": str(Fraction(28, 11) - Fraction(5, 2)),
    }

# ---------------------------------------------------------------------------
# Explicit operational code and exact finite/asymptotic bounds
# ---------------------------------------------------------------------------

CLIQUE_COVER = [
    (6, 7, 8, 9, 10),
    (1, 2, 9, 10, 11),
    (3, 4, 5),
]


def broadcast_clique_code(bits11):
    """3-bit broadcast: XOR of each clique's messages."""
    y = 0
    for idx, clique in enumerate(CLIQUE_COVER):
        val = 0
        for m in clique:
            val ^= bits11[m - 1]
        y |= val << idx
    return y


def verify_operational_code():
    """Exhaustively verify the 3-bit broadcast and all 11 receivers (2048 states)."""
    classes = {}
    ok = True
    decode_fail = None
    for s in range(1 << N_MESSAGES):
        bits = [(s >> i) & 1 for i in range(N_MESSAGES)]
        y = broadcast_clique_code(bits)
        classes[y] = classes.get(y, 0) + 1
        for i in range(1, N_MESSAGES + 1):
            # receiver i knows all messages except i and INTERFERENCE[i]
            # Find the clique containing i; use its XOR bit and known clique peers.
            cidx = None
            for idx, clique in enumerate(CLIQUE_COVER):
                if i in clique:
                    cidx = idx
                    break
            if cidx is None:
                ok = False
                decode_fail = (s, i, "no clique")
                break
            val = (y >> cidx) & 1
            for j in CLIQUE_COVER[cidx]:
                if j == i:
                    continue
                if j not in SIDE_INFO[i]:
                    ok = False
                    decode_fail = (s, i, f"clique peer {j} not in side info")
                    break
                val ^= bits[j - 1]
            if val != bits[i - 1]:
                ok = False
                decode_fail = (s, i, "wrong decoded bit")
                break
        if not ok:
            break
    return {
        "ok": bool(ok and len(classes) == 8 and all(v == 256 for v in classes.values())),
        "states_checked": 1 << N_MESSAGES,
        "broadcast_classes": len(classes),
        "broadcast_bits": 3,
        "uniform_fiber_sizes": sorted(set(classes.values())),
        "clique_cover": [list(c) for c in CLIQUE_COVER],
        "decode_fail": decode_fail,
    }


def asymptotic_bounds():
    """Exact asymptotic lower/upper and Shannon-gap bookkeeping."""
    lower = Fraction(28, 11)
    shannon = Fraction(5, 2)
    upper = Fraction(3, 1)
    return {
        "ok": bool(lower > shannon and upper >= lower),
        "operational_lower_bound": str(lower),
        "operational_explicit_upper_bound": str(upper),
        "shannon_relaxation_value": str(shannon),
        "gap_lower_minus_shannon": str(lower - shannon),
        "gap_exact": "28/11 - 5/2 = 1/22",
        "asymptotic_argument": (
            "3-bit clique-cover code repeated on t independent blocks gives cost 3t and feasible "
            "decoders, so C_t <= 3t and C_infty <= 3. The exact entropy lower bound 11H(Y)>=28t "
            "holds for every t-block deterministic code, so C_t >= (28/11)t and C_infty >=28/11. "
            "The Shannon relaxation admits the explicit 12-variable entropy vector with H(Y)/H(W_i)=5/2. "
            "Thus every Shannon-only lower bound is at most 5/2 < 28/11 <= C_infty, with gap 1/22."
        ),
    }
