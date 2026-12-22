"""Exact primitives for Round-13 lane B3 (unified classification/reconciliation).

All arithmetic is exact integer / Boolean / rational (``fractions.Fraction``)
plus SHA-256 over declared canonical serializations.  No floating point and no
randomness are used.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction
from typing import Dict, Iterable, List, Sequence, Set, Tuple

RULE_CONVENTION = "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1"
RING_CONVENTION = (
    "cell i is bit i of an integer, cell 0 leftmost; neighbours i-1,i+1 mod N"
)
SHIFT_CONVENTION = (
    "shift_s(w)[i] = w[(i - s) mod p] (pattern moves right for s>0)"
)
PHASE_MINUS_CONVENTION = (
    "phase_minus row at time t: row[i] = w[(i - s*t - phi) mod p] "
    "(closure_chemistry, bench, refdom_discovery)"
)
PHASE_PLUS_CONVENTION = (
    "phase_plus row at time t: row[i] = w[(i - s*t + phi) mod p] "
    "(topo_charges; identical to the brief's displacement delta when phi=delta)"
)
INTRINSIC_PLACEMENT_CONVENTION = (
    "placement label rho = phi_minus + base_offset (base_offset cancels in "
    "differences); intrinsic_id defines Q = rho_L - rho_R mod p, the negative "
    "of the brief's phi_right - phi_left; with the declared presentation "
    "offset s1/s9 the numeric Q agrees with the phase_plus charge"
)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_canonical_json(obj: object) -> str:
    import json

    return sha256_text(json.dumps(obj, sort_keys=True, separators=(",", ":")))


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def truth_table(rule: int) -> Dict[str, int]:
    return {
        f"{l}{c}{h}": rule_bit(rule, l, c, h)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    }


def truth_table_bitstring(rule: int) -> str:
    """Truth values in lexicographic ``(l,c,h)`` order ``000,001,...,111``."""
    return "".join(str(rule_bit(rule, l, c, h)) for l in (0, 1) for c in (0, 1) for h in (0, 1))


def reflected_rule(rule: int) -> int:
    """Rule with left/right inputs exchanged: f'(l,c,h)=f(h,c,l)."""
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                if rule_bit(rule, h, c, l):
                    out |= 1 << (4 * l + 2 * c + h)
    return out


def is_reflection_symmetric(rule: int) -> bool:
    return reflected_rule(rule) == rule


def center_only(rule: int) -> bool:
    """True iff f is independent of both neighbours l and h."""
    for c in (0, 1):
        values = {rule_bit(rule, l, c, h) for l in (0, 1) for h in (0, 1)}
        if len(values) != 1:
            return False
    return True


def quiescent(rule: int) -> bool:
    return rule_bit(rule, 0, 0, 0) == 0


def anf_coefficients(rule: int) -> List[int]:
    """Algebraic normal form coefficients over GF(2).

    Mask bits: bit 2 = l, bit 1 = c, bit 0 = h.  ``a[mask]`` multiplies the
    monomial given by the variables whose bits are set.
    """
    f = [rule_bit(rule, (i >> 2) & 1, (i >> 1) & 1, i & 1) for i in range(8)]
    a = f[:]
    for bit in range(3):
        for mask in range(8):
            if mask & (1 << bit):
                a[mask] ^= a[mask ^ (1 << bit)]
    return a


def algebraic_degree(rule: int) -> int:
    coeffs = anf_coefficients(rule)
    return max((bin(mask).count("1") for mask, v in enumerate(coeffs) if v), default=0)


def affine_gf2(rule: int) -> bool:
    """True iff the Boolean local rule is affine over GF(2) (degree <= 1)."""
    return algebraic_degree(rule) <= 1


def linear_gf2(rule: int) -> bool:
    """True iff the local rule is GF(2)-linear (affine and f(0,0,0)=0)."""
    return affine_gf2(rule) and quiescent(rule)


def coarse_exact_profile(rule: int) -> Dict:
    coeffs = anf_coefficients(rule)
    monomials = [
        ("".join(v for bit, v in ((2, "l"), (1, "c"), (0, "h")) if mask & (1 << bit)) or "1")
        for mask, v in enumerate(coeffs)
        if v
    ]
    return {
        "rule": int(rule),
        "truth_table_lex_000_to_111": truth_table_bitstring(rule),
        "truth_table": truth_table(rule),
        "truth_table_sha256": sha256_text(truth_table_bitstring(rule)),
        "reflected_rule": reflected_rule(rule),
        "reflection_symmetric": is_reflection_symmetric(rule),
        "center_only": center_only(rule),
        "quiescent": quiescent(rule),
        "algebraic_degree": algebraic_degree(rule),
        "affine_gf2": affine_gf2(rule),
        "linear_gf2": linear_gf2(rule),
        "anf_monomials": monomials,
    }


def signed_shift(s_raw: int, p: int) -> int:
    """Balanced signed representative of ``s_raw mod p`` in ``(-p/2, p/2]``."""
    s = s_raw % p
    return s if s <= p // 2 else s - p


def balanced_charge(charge: int, p: int) -> int:
    q = charge % p
    return q if q <= p // 2 else q - p


def reduced_fraction_string(num: int, den: int) -> str:
    if den == 0:
        raise ZeroDivisionError("zero velocity denominator")
    frac = Fraction(num, den)
    return f"{frac.numerator}/{frac.denominator}"


def parse_velocity(text: str) -> Fraction:
    num, den = text.split("/")
    return Fraction(int(num), int(den))


# ---------------------------------------------------------------------------
# Exact ECA ring evolution
# ---------------------------------------------------------------------------


def ring_step_naive(row: int, rule: int, n: int) -> int:
    bits = [(row >> i) & 1 for i in range(n)]
    out = 0
    for i in range(n):
        l = bits[(i - 1) % n]
        c = bits[i]
        h = bits[(i + 1) % n]
        if rule_bit(rule, l, c, h):
            out |= 1 << i
    return out


def ring_step_int(row: int, rule: int, n: int) -> int:
    """Exact bitwise ring step; bit i is cell i (cell 0 leftmost)."""
    mask = (1 << n) - 1
    c = row & mask
    l = ((c << 1) & mask) | (c >> (n - 1))
    h = (c >> 1) | ((c & 1) << (n - 1))
    out = 0
    for idx in range(8):
        if (rule >> idx) & 1:
            lbit = (idx >> 2) & 1
            cbit = (idx >> 1) & 1
            hbit = idx & 1
            m = mask
            m &= l if lbit else (~l & mask)
            m &= c if cbit else (~c & mask)
            m &= h if hbit else (~h & mask)
            out |= m
    return out & mask


def phase_row_int(
    word: Sequence[int], s: int, t: int, phi: int, convention: str, n: int
) -> int:
    """Return an n-cell row matching a declared pure-shift phase.

    ``convention`` is ``"minus"`` (``w[(i - s*t - phi) mod p]``) or ``"plus"``
    (``w[(i - s*t + phi) mod p]``).  Requires ``n`` to be a multiple of ``p``
    for the fast repeated-pattern path; otherwise falls back to a cell loop.
    """
    p = len(word)
    if convention == "minus":
        idx_of = lambda r: (r - s * t - phi) % p  # noqa: E731
    elif convention == "plus":
        idx_of = lambda r: (r - s * t + phi) % p  # noqa: E731
    else:
        raise ValueError(f"unknown phase convention {convention!r}")
    if n % p == 0:
        pattern = 0
        for r in range(p):
            if word[idx_of(r)]:
                pattern |= 1 << r
        row = 0
        for j in range(n // p):
            row |= pattern << (j * p)
        return row
    row = 0
    for i in range(n):
        if word[idx_of(i % p)]:
            row |= 1 << i
    return row


def hash_row_int(row: int, n: int, header: str) -> str:
    """Canonical row hash matching the topo-charges row serialization."""
    width = (n + 3) // 4
    body = header + "\n" + f"{row:0{width}x}" + "\n"
    return sha256_text(body)


def interval_mask(a: int, b: int) -> int:
    """Bit mask for the half-open interval [a, b) with 0 <= a <= b."""
    if a < 0 or b < a:
        raise ValueError(f"invalid interval [{a},{b})")
    return ((1 << b) - 1) ^ ((1 << a) - 1)


# ---------------------------------------------------------------------------
# Declared witness: Rule-110 ring 1120, interval [281,302) shifted phase
# ---------------------------------------------------------------------------

RULE110_WORD = "00010011011111"
RULE110_P = 14
RULE110_S = 10
RULE110_L = 7
RULE110_RING_N = 1120
RULE110_INTERVAL = (281, 302)
RULE110_PHI_MINUS = 8  # w[(i - s*t - 8)] == w[(i - s*t + 6)] == brief's displacement 6
RULE110_PHI_PLUS = 6
RULE110_SAMPLE_TIMES = (0, 84, 168, 252, 336, 420)
RULE110_HORIZON = 420
EXPECTED_DIFF_COUNTS = {0: 11, 84: 67, 168: 123, 252: 179, 336: 235, 420: 291}
EXPECTED_INITIAL_ROW_SHA256 = "a343ca15062dcd31cfa1e5bac4824c19283db8664d85f97883b2be11dab8b023"
EXPECTED_FINAL_ROW_SHA256 = "d8ea22917034709c509af980c6c338011f778d1e7f318b908d981c5f79d49382"


def rule110_left_boundary(t: int) -> int:
    return 281 - (t + 1) // 2  # 281 - ceil(t/2)


def rule110_right_boundary(t: int) -> int:
    offsets = {0: 0, 1: -1, 2: 1}
    return 303 + 2 * (t // 3) + offsets[t % 3]


def minimal_rigid_recurrence(sequence: Sequence[int], max_q: int = 12) -> Dict:
    """Smallest clock q with constant difference over the observed sequence."""
    n = len(sequence)
    for q in range(1, max_q + 1):
        if n - q < 2:
            break
        diffs = {sequence[t + q] - sequence[t] for t in range(n - q)}
        if len(diffs) == 1:
            d = diffs.pop()
            return {
                "q": q,
                "d": d,
                "velocity": reduced_fraction_string(d, q),
                "checks": n - q,
                "constant": True,
            }
    return {"q": None, "d": None, "velocity": None, "checks": 0, "constant": False}


def ring1120_independent_witness() -> Dict:
    """Independent exact recomputation of the Rule-110 ring-1120 witness.

    Reconstructs the row from both phase conventions, evolves Rule 110 for 421
    steps with exact bitwise ring arithmetic, verifies every cell at every time
    against the two-domain piecewise formula, and checks the row hashes against
    the committed topo-charges certificate.
    """
    word = [int(ch) for ch in RULE110_WORD]
    n = RULE110_RING_N
    a0, b0 = RULE110_INTERVAL

    # Construct via the two declared phase conventions.
    row_minus = phase_row_int(word, RULE110_S, 0, 0, "minus", n)
    mask_minus = interval_mask(a0, b0)
    if RULE110_PHI_MINUS:
        interior_m = phase_row_int(word, RULE110_S, 0, RULE110_PHI_MINUS, "minus", n)
        row_minus = (row_minus & ~mask_minus) | (interior_m & mask_minus)
    row_plus = phase_row_int(word, RULE110_S, 0, 0, "plus", n)
    if RULE110_PHI_PLUS:
        interior_p = phase_row_int(word, RULE110_S, 0, RULE110_PHI_PLUS, "plus", n)
        row_plus = (row_plus & ~mask_minus) | (interior_p & mask_minus)
    construction_conventions_agree = row_minus == row_plus

    # The two conventions must produce the same row for every cell and time.
    convention_equal_checks = 0
    convention_equal_failures = 0
    for t in range(RULE110_HORIZON + 1):
        row_t_minus = phase_row_int(word, RULE110_S, t, RULE110_PHI_MINUS, "minus", n)
        row_t_plus = phase_row_int(word, RULE110_S, t, RULE110_PHI_PLUS, "plus", n)
        convention_equal_checks += 1
        if row_t_minus != row_t_plus:
            convention_equal_failures += 1

    row = row_minus
    initial_hash = hash_row_int(row, n, "r110_ring1120_initial")
    diff_counts: Dict[int, int] = {}
    piecewise_checks = 0
    piecewise_failures = 0
    left_sequences: List[int] = []
    right_sequences: List[int] = []
    for t in range(RULE110_HORIZON + 1):
        a_t = rule110_left_boundary(t)
        b_t = rule110_right_boundary(t)
        left_sequences.append(a_t)
        right_sequences.append(b_t)
        ref0 = phase_row_int(word, RULE110_S, t, 0, "minus", n)
        ref8 = phase_row_int(word, RULE110_S, t, RULE110_PHI_MINUS, "minus", n)
        imask = interval_mask(a_t, b_t)
        piecewise = (ref0 & ~imask) | (ref8 & imask)
        piecewise_checks += 1
        if piecewise != row:
            piecewise_failures += 1
        if t in EXPECTED_DIFF_COUNTS:
            diff_counts[t] = (row ^ ref0).bit_count()
        if t < RULE110_HORIZON:
            row = ring_step_int(row, 110, n)
    final_hash = hash_row_int(row, n, "r110_ring1120_final_t420")

    left_recurrence = minimal_rigid_recurrence(left_sequences)
    right_recurrence = minimal_rigid_recurrence(right_sequences)

    charges_minus = {
        "left_0_to_8": RULE110_PHI_MINUS % RULE110_P,
        "right_8_to_0": (0 - RULE110_PHI_MINUS) % RULE110_P,
        "sum_mod_p": (RULE110_PHI_MINUS + (0 - RULE110_PHI_MINUS)) % RULE110_P,
        "raw_lift_sum": RULE110_PHI_MINUS + (0 - RULE110_PHI_MINUS) % RULE110_P,
        "balanced_representatives": [
            balanced_charge(RULE110_PHI_MINUS, RULE110_P),
            balanced_charge((0 - RULE110_PHI_MINUS) % RULE110_P, RULE110_P),
        ],
    }
    charges_plus = {
        "left_0_to_6": RULE110_PHI_PLUS % RULE110_P,
        "right_6_to_0": (0 - RULE110_PHI_PLUS) % RULE110_P,
        "sum_mod_p": (RULE110_PHI_PLUS + (0 - RULE110_PHI_PLUS)) % RULE110_P,
        "raw_lift_sum": RULE110_PHI_PLUS + (0 - RULE110_PHI_PLUS) % RULE110_P,
        "balanced_representatives": [
            balanced_charge(RULE110_PHI_PLUS, RULE110_P),
            balanced_charge((0 - RULE110_PHI_PLUS) % RULE110_P, RULE110_P),
        ],
    }
    checks = {
        "construction_conventions_agree": construction_conventions_agree,
        "phase_minus_8_equals_phase_plus_6_all_t": convention_equal_failures == 0,
        "initial_row_sha256_matches_topo": initial_hash == EXPECTED_INITIAL_ROW_SHA256,
        "final_row_sha256_matches_topo": final_hash == EXPECTED_FINAL_ROW_SHA256,
        "diff_counts_match_expected": diff_counts == EXPECTED_DIFF_COUNTS,
        "piecewise_two_domain_exact_all_t": piecewise_failures == 0,
        "left_recurrence_velocity_minus_half": left_recurrence["velocity"] == "-1/2",
        "right_recurrence_velocity_two_thirds": right_recurrence["velocity"] == "2/3",
        "left_boundary_formula_diff_q2_d_minus1": all(
            left_sequences[t + 2] - left_sequences[t] == -1
            for t in range(len(left_sequences) - 2)
        ),
        "right_boundary_formula_diff_q3_d2": all(
            right_sequences[t + 3] - right_sequences[t] == 2
            for t in range(len(right_sequences) - 3)
        ),
        "charges_sum_zero_mod_p_minus": charges_minus["sum_mod_p"] == 0,
        "charges_sum_zero_mod_p_plus": charges_plus["sum_mod_p"] == 0,
        "charge_conventions_negative_mod_p": (
            charges_minus["left_0_to_8"] + charges_plus["left_0_to_6"]
        )
        % RULE110_P
        == 0,
    }
    return {
        "rule": 110,
        "word": RULE110_WORD,
        "p": RULE110_P,
        "s": RULE110_S,
        "signed_s": signed_shift(RULE110_S, RULE110_P),
        "L": RULE110_L,
        "ring_size": n,
        "interval": [a0, b0],
        "horizon": RULE110_HORIZON,
        "phase_minus_interior_label": RULE110_PHI_MINUS,
        "phase_plus_interior_label": RULE110_PHI_PLUS,
        "construction_conventions_agree": construction_conventions_agree,
        "convention_equal_checks": convention_equal_checks,
        "convention_equal_failures": convention_equal_failures,
        "initial_row_sha256": initial_hash,
        "final_row_sha256": final_hash,
        "expected_initial_row_sha256": EXPECTED_INITIAL_ROW_SHA256,
        "expected_final_row_sha256": EXPECTED_FINAL_ROW_SHA256,
        "diff_counts": {str(k): v for k, v in diff_counts.items()},
        "piecewise_checks": piecewise_checks,
        "piecewise_failures": piecewise_failures,
        "boundary_formulas": {
            "left": "a(t) = 281 - ceil(t/2)",
            "right": "b(t) = 303 + 2*floor(t/3) + offset[t mod 3], offset=[0,-1,1]",
        },
        "left_recurrence": left_recurrence,
        "right_recurrence": right_recurrence,
        "charges_phase_minus": charges_minus,
        "charges_phase_plus": charges_plus,
        "charges_balanced_phase_minus": charges_minus["balanced_representatives"],
        "charges_balanced_phase_plus": charges_plus["balanced_representatives"],
        "checks": checks,
        "all_checks_passed": all(checks.values()),
    }


# ---------------------------------------------------------------------------
# Domain-aware closure recomputation (bench track-level transitive closure)
# ---------------------------------------------------------------------------


def transitive_closure_rounds(
    base_edges: Iterable[Sequence[int]], max_iterations: int = 64
) -> Dict:
    """Synchronous path-composition closure of a directed edge set.

    ``E_{n+1} = E_n union {(a,c): (a,b),(b,c) in E_n}``.  Returns the history of
    edge-set sizes, the number of strict growth rounds, and the fixed point.
    """
    edges: Set[Tuple[int, int]] = {(int(a), int(b)) for a, b in base_edges}
    history = [len(edges)]
    iterations = 0
    while iterations < max_iterations:
        out_adj: Dict[int, Set[int]] = {}
        for a, b in edges:
            out_adj.setdefault(a, set()).add(b)
        new_edges = set(edges)
        for a, b in edges:
            for c in out_adj.get(b, ()):
                new_edges.add((a, c))
        iterations += 1
        if new_edges == edges:
            break
        edges = new_edges
        history.append(len(edges))
    return {
        "history_sizes": history,
        "base_size": history[0],
        "closure_size": history[-1],
        "growth_rounds": len(history) - 1,
        "iterations_executed": iterations,
        "fixed_point_reached": iterations < max_iterations,
        "base_edges_sha256": sha256_canonical_json(sorted([list(e) for e in base_edges])),
    }
