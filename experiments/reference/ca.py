"""Exact radius-one binary cellular automata over GF(2).

Rule convention (BRIEF.md / context.md):
    f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1
where ``l`` is the left neighbour, ``c`` the centre, and ``h`` the right
neighbour.  All rings are periodic.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import product
from math import log2
from typing import Callable, Dict, Iterable, List, Mapping, Sequence, Tuple

from .tensors import SparseTensor, gf2_rank

BitState = Tuple[int, ...]


def rule_output(rule: int, left: int, center: int, right: int) -> int:
    if not 0 <= rule <= 255:
        raise ValueError(f"elementary rule must be in 0..255, got {rule}")
    return (rule >> (4 * left + 2 * center + right)) & 1


def bits(n: int) -> Iterable[BitState]:
    return product((0, 1), repeat=n)


# Explicit named linear rule definitions.  Each is checked against the bit
# extraction convention in tests.
def rule90_named(left: int, center: int, right: int) -> int:
    return left ^ right


def rule102_named(left: int, center: int, right: int) -> int:
    return center ^ right


def rule170_named(left: int, center: int, right: int) -> int:
    return right


RULE_DEFINITIONS: Dict[int, Dict[str, object]] = {
    90: {
        "name": "Rule 90",
        "formula": "y_i = x_{i-1} XOR x_{i+1}",
        "function": rule90_named,
    },
    102: {
        "name": "Rule 102",
        "formula": "y_i = x_i XOR x_{i+1}",
        "function": rule102_named,
    },
    170: {
        "name": "Rule 170",
        "formula": "y_i = x_{i+1}",
        "function": rule170_named,
    },
}


def evolve(state: Sequence[int], rule: int, steps: int = 1) -> BitState:
    """Evolve a periodic binary ring synchronously for ``steps`` steps."""
    n = len(state)
    if n == 0:
        raise ValueError("ring must have at least one cell")
    if steps < 0:
        raise ValueError("steps must be non-negative")
    current = tuple(int(bit) for bit in state)
    for bit in current:
        if bit not in (0, 1):
            raise ValueError("state bits must be 0 or 1")
    for _ in range(steps):
        current = tuple(
            rule_output(rule, current[(i - 1) % n], current[i], current[(i + 1) % n])
            for i in range(n)
        )
    return current


def graph_tensor(rule: int, n: int, steps: int = 1, amplitude=1) -> SparseTensor:
    """Sparse graph tensor ``sum_x |x_0,y_0> ... |x_{n-1},y_{n-1}>``.

    Leg order is ``(x0, y0, x1, y1, ..., x_{n-1}, y_{n-1})``.  The tensor is
    unnormalized; each input contributes one entry of the supplied amplitude.
    """
    if n < 1:
        raise ValueError("n must be positive")
    legs = tuple(f"{kind}{i}" for i in range(n) for kind in ("x", "y"))
    entries: Dict[Tuple[int, ...], object] = {}
    for x in bits(n):
        y = evolve(x, rule, steps)
        key = tuple(value for i in range(n) for value in (x[i], y[i]))
        entries[key] = entries.get(key, 0) + amplitude
    return SparseTensor(legs, entries)


def graph_tensor_from_linear_rows(rows: Sequence[int], amplitude=1) -> SparseTensor:
    """Build a graph tensor from GF(2) row bitmasks (LSB = input coordinate 0)."""
    n = len(rows)
    legs = tuple(f"{kind}{i}" for i in range(n) for kind in ("x", "y"))
    entries: Dict[Tuple[int, ...], object] = {}
    for x_mask in range(1 << n):
        x = tuple((x_mask >> i) & 1 for i in range(n))
        y_mask = gf2_apply(rows, x_mask)
        y = tuple((y_mask >> i) & 1 for i in range(n))
        key = tuple(value for i in range(n) for value in (x[i], y[i]))
        entries[key] = entries.get(key, 0) + amplitude
    return SparseTensor(legs, entries)


def state_to_mask(state: Sequence[int]) -> int:
    mask = 0
    for i, bit in enumerate(state):
        if bit:
            mask |= 1 << i
    return mask


def mask_to_state(mask: int, n: int) -> BitState:
    return tuple((mask >> i) & 1 for i in range(n))


# ----------------------------------------------------------------------
# GF(2) linear maps
# ----------------------------------------------------------------------
def gf2_identity(n: int) -> List[int]:
    return [1 << i for i in range(n)]


def gf2_zero(n: int) -> List[int]:
    return [0 for _ in range(n)]


def gf2_shift(n: int, power: int = 1) -> List[int]:
    """Matrix for ``(S x)_i = x_{i+1 mod n}``; power may be negative."""
    power %= n
    rows = [0 for _ in range(n)]
    for i in range(n):
        rows[i] = 1 << ((i + power) % n)
    return rows


def gf2_add(a: Sequence[int], b: Sequence[int]) -> List[int]:
    if len(a) != len(b):
        raise ValueError("matrix dimension mismatch")
    return [x ^ y for x, y in zip(a, b)]


def gf2_matmul(a: Sequence[int], b: Sequence[int]) -> List[int]:
    """Composition ``a @ b`` (apply ``b`` first, then ``a``)."""
    if len(a) != len(b):
        raise ValueError("matrix dimension mismatch")
    out: List[int] = []
    for row in a:
        acc = 0
        remaining = row
        while remaining:
            lsb = remaining & -remaining
            j = lsb.bit_length() - 1
            acc ^= b[j]
            remaining ^= lsb
        out.append(acc)
    return out


def gf2_power(matrix: Sequence[int], exponent: int) -> List[int]:
    if exponent < 0:
        raise ValueError("negative exponent not supported directly")
    n = len(matrix)
    result = gf2_identity(n)
    base = list(matrix)
    e = exponent
    while e:
        if e & 1:
            result = gf2_matmul(result, base)
        base = gf2_matmul(base, base)
        e >>= 1
    return result


def gf2_apply(matrix: Sequence[int], input_mask: int) -> int:
    output = 0
    for i, row in enumerate(matrix):
        if (row & input_mask).bit_count() & 1:
            output |= 1 << i
    return output


def gf2_equal(a: Sequence[int], b: Sequence[int]) -> bool:
    return list(a) == list(b)


def linear_rule_coefficients(rule: int) -> Tuple[int, int, int]:
    """Derive (left, center, right) GF(2) coefficients of a linear rule."""
    if rule_output(rule, 0, 0, 0) != 0:
        raise ValueError(f"rule {rule} is not linear: f(0,0,0) != 0")
    cl = rule_output(rule, 1, 0, 0)
    cc = rule_output(rule, 0, 1, 0)
    ch = rule_output(rule, 0, 0, 1)
    for left, center, right in product((0, 1), repeat=3):
        expected = (cl & left) ^ (cc & center) ^ (ch & right)
        if rule_output(rule, left, center, right) != expected:
            raise ValueError(f"rule {rule} is not linear")
    return cl, cc, ch


def linear_rule_matrix(rule: int, n: int) -> List[int]:
    """One-step GF(2) matrix of a linear radius-one rule on a ring of size n."""
    cl, cc, ch = linear_rule_coefficients(rule)
    rows: List[int] = []
    for i in range(n):
        row = 0
        if cl:
            row ^= 1 << ((i - 1) % n)
        if cc:
            row ^= 1 << i
        if ch:
            row ^= 1 << ((i + 1) % n)
        rows.append(row)
    return rows


# ----------------------------------------------------------------------
# Output distributions, shifts, entropy
# ----------------------------------------------------------------------
def rotate_left(sequence: Sequence[int], shift: int) -> Tuple[int, ...]:
    n = len(sequence)
    if n == 0:
        return tuple(sequence)
    shift %= n
    return tuple(sequence[shift:]) + tuple(sequence[:shift])


def output_distribution(rule: int, n: int, steps: int = 1) -> Counter:
    counts: Counter = Counter()
    for x in bits(n):
        counts[evolve(x, rule, steps)] += 1
    return counts


def entropy_bits_from_counts(counts: Mapping[object, int]):
    """Return exact int bits if uniform on a power-of-two number of outputs.

    Otherwise return a floating-point estimate and callers must label it as an
    estimate.
    """
    total = sum(counts.values())
    if total == 0:
        raise ValueError("empty distribution")
    values = list(counts.values())
    if len(set(values)) == 1 and total % len(values) == 0:
        support_size = len(values)
        if support_size & (support_size - 1) == 0:
            return support_size.bit_length() - 1
    probs = [Fraction(value, total) for value in values]
    return -sum(float(p) * log2(float(p)) for p in probs if p)


def output_support_is_block_even_parity(state: Sequence[int], t: int) -> bool:
    """Every residue class mod t has even parity across its three cells."""
    n = len(state)
    if n != 3 * t:
        raise ValueError("expected ring size 3*t")
    for r in range(t):
        if state[r] ^ state[r + t] ^ state[r + 2 * t]:
            return False
    return True


# ----------------------------------------------------------------------
# Scaled checks (N = 3t, t = 2^k)
# ----------------------------------------------------------------------
def scaled_output_checks(t: int) -> Dict[str, object]:
    """Exact output, shift, formula, and distribution checks for N = 3t."""
    n = 3 * t
    counts90: Counter = Counter()
    counts102: Counter = Counter()
    counts170: Counter = Counter()
    shift_ok = True
    formula_ok = True
    for x in bits(n):
        y90 = evolve(x, 90, t)
        y102 = evolve(x, 102, t)
        y170 = evolve(x, 170, t)
        if y90 != rotate_left(y102, t):
            shift_ok = False
        for i in range(n):
            if y90[i] != (x[(i - t) % n] ^ x[(i + t) % n]):
                formula_ok = False
            if y102[i] != (x[i] ^ x[(i + t) % n]):
                formula_ok = False
            if y170[i] != x[(i + t) % n]:
                formula_ok = False
        counts90[y90] += 1
        counts102[y102] += 1
        counts170[y170] += 1

    image90 = set(counts90)
    image102 = set(counts102)
    even_parity_image = {
        y for y in bits(n) if output_support_is_block_even_parity(y, t)
    }
    return {
        "t": t,
        "n": n,
        "shift_ok": shift_ok,
        "formula_ok": formula_ok,
        "distinct90": len(counts90),
        "distinct102": len(counts102),
        "distinct170": len(counts170),
        "uniform90": set(counts90.values()) == {1 << t},
        "uniform102": set(counts102.values()) == {1 << t},
        "uniform170": set(counts170.values()) == {1},
        "entropy90_bits": entropy_bits_from_counts(counts90),
        "entropy102_bits": entropy_bits_from_counts(counts102),
        "entropy170_bits": entropy_bits_from_counts(counts170),
        "image90_equals_even_parity": image90 == even_parity_image,
        "image102_equals_even_parity": image102 == even_parity_image,
        "output_shift_relation": "y90 = rotate_left(y102, t); M90 = S^t M102",
    }


def frobenius_matrix_checks(t: int) -> Dict[str, object]:
    """Check GF(2) matrix identities for linear rules at N = 3t."""
    n = 3 * t
    m90 = gf2_power(linear_rule_matrix(90, n), t)
    m102 = gf2_power(linear_rule_matrix(102, n), t)
    m170 = gf2_power(linear_rule_matrix(170, n), t)
    s_pow_t = gf2_shift(n, t)
    s_pow_minus_t = gf2_shift(n, -t)
    identity = gf2_identity(n)
    expected90 = gf2_add(s_pow_minus_t, s_pow_t)
    expected102 = gf2_add(identity, s_pow_t)
    expected170 = s_pow_t
    # Also verify the direct maps agree with these matrices on every input.
    direct_matches_matrix = True
    for x in bits(n):
        mask = state_to_mask(x)
        if mask_to_state(gf2_apply(m90, mask), n) != evolve(x, 90, t):
            direct_matches_matrix = False
        if mask_to_state(gf2_apply(m102, mask), n) != evolve(x, 102, t):
            direct_matches_matrix = False
        if mask_to_state(gf2_apply(m170, mask), n) != evolve(x, 170, t):
            direct_matches_matrix = False
    shift_identity = gf2_equal(gf2_matmul(s_pow_t, m102), m90)
    shift_order = gf2_equal(gf2_power(gf2_shift(n, 1), n), identity)
    return {
        "t": t,
        "n": n,
        "M90_equals_Sminus_t_plus_St": gf2_equal(m90, expected90),
        "M102_equals_I_plus_St": gf2_equal(m102, expected102),
        "M170_equals_St": gf2_equal(m170, expected170),
        "M90_equals_St_M102": shift_identity,
        "S_order_divides_n": shift_order,
        "direct_matches_matrix": direct_matches_matrix,
    }


# ----------------------------------------------------------------------
# Party grouping
# ----------------------------------------------------------------------
def party_legs(n: int, t: int) -> Dict[str, Tuple[str, ...]]:
    """Three contiguous party blocks of t cells, each holding (x_i, y_i)."""
    if n != 3 * t:
        raise ValueError("party blocks require n = 3*t")
    blocks = {
        "A": tuple(leg for i in range(0, t) for leg in (f"x{i}", f"y{i}")),
        "B": tuple(leg for i in range(t, 2 * t) for leg in (f"x{i}", f"y{i}")),
        "C": tuple(leg for i in range(2 * t, 3 * t) for leg in (f"x{i}", f"y{i}")),
    }
    return blocks


def party_cut_partitions(n: int, t: int) -> Dict[str, Tuple[Tuple[str, ...], Tuple[str, ...]]]:
    """Return each party cut as (left_legs, right_legs)."""
    blocks = party_legs(n, t)
    a, b, c = blocks["A"], blocks["B"], blocks["C"]
    return {
        "A|BC": (a, b + c),
        "B|AC": (b, a + c),
        "C|AB": (c, a + b),
    }


def support_is_gf2_subspace(tensor: SparseTensor) -> Tuple[bool, int]:
    """Check whether the support is a GF(2) linear subspace; return (ok, dim)."""
    keys = sorted(tensor.entries)
    count = len(keys)
    if count == 0:
        return True, 0
    zero_key = tuple([0] * len(tensor.legs))
    if zero_key not in tensor.entries:
        return False, 0
    if count & (count - 1):
        return False, 0
    bit_rows: List[int] = []
    for key in keys:
        mask = 0
        for bit in key:
            mask = (mask << 1) | bit
        bit_rows.append(mask)
    rank = gf2_rank(bit_rows)
    expected_dim = count.bit_length() - 1
    return rank == expected_dim, rank
