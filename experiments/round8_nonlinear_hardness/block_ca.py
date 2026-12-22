"""Binary block CA, q-ary radius-one encoding, and direct-simulation obstruction.

All computations here are exact integer/boolean arithmetic.  The lane studies
two models that are distinct from a single-cell binary radius-one CA:

* **BlockCA(b)** — radius-one cellular automaton whose symbols are binary
  blocks ``{0,1}^b``; a local update reads three adjacent blocks (``3b`` bits)
  and writes one block (``b`` bits).  Equivalently it is a ``q``-ary
  radius-one CA with ``q = 2^b`` and symbols recoded as ``b``-bit blocks.
* **Binary radius-one** — the 256 elementary rules updating one bit from three
  adjacent bits.

The module provides the exact symbol-code embedding, conversion of q-ary rules
and tables to block rules, flattened bit encodings, ANF nonlinearity helpers,
and the exhaustive checker for the no-go theorem: a q-ary CA with ``q >= 3``
cannot be simulated blockwise, in one synchronous step, by a binary
radius-one rule under a symbolwise injective encoding.  The reason is purely
local: the output block's boundary cells see at most the last bit of the left
neighbour block and the first bit of the right neighbour block.
"""

from __future__ import annotations

import itertools
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.round7b_hardness import ca_core as ca


BlockRule = Callable[[int, int, int], int]


# ---------------------------------------------------------------------------
# Arithmetic helpers and rule counts
# ---------------------------------------------------------------------------


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def validate_q(q: int) -> None:
    if q < 2:
        raise ValueError("q must be at least 2")


def validate_block_width(b: int) -> None:
    if b < 1:
        raise ValueError("block width b must be at least 1")


def block_alphabet_size(b: int) -> int:
    return 1 << b


def qary_rule_count(q: int) -> int:
    """Number of radius-one local rules q^3 -> q."""
    validate_q(q)
    return q ** (q ** 3)


def direct_block_simulation_rule_bound(q: int) -> int:
    """Upper bound on q-ary rules simulable by one binary block step.

    A binary block output depends on the left neighbour only through its
    last code bit, on the right only through its first code bit, and on the
    center through at most q symbols.  Thus an induced q-ary rule factors
    through at most ``2 * q * 2 = 4q`` signatures, so at most ``q^(4q)``
    q-ary rules can be directly simulated for any fixed code and binary rule.
    """
    validate_q(q)
    return q ** (4 * q)


def block_rule_count(b: int) -> int:
    """Number of radius-one block rules (2^b)^3 -> 2^b."""
    validate_block_width(b)
    q = 1 << b
    return q ** (q ** 3)


def qary_table_bits(q: int, bits_per_symbol: Optional[int] = None) -> int:
    validate_q(q)
    w = ceil_log2(q) if bits_per_symbol is None else bits_per_symbol
    return (q ** 3) * w


def block_table_bits(b: int) -> int:
    """Bits in a full block-rule table (every triple of blocks -> b bits)."""
    validate_block_width(b)
    return b * ((1 << b) ** 3)


def required_block_width(q: int) -> int:
    validate_q(q)
    return ceil_log2(q)


# ---------------------------------------------------------------------------
# Symbol codes and block/q-ary rule conversion
# ---------------------------------------------------------------------------


def identity_codes(q: int, b: Optional[int] = None) -> Tuple[int, ...]:
    """Injective symbol codes ``s -> s`` into ``b`` bits (identity embedding)."""
    validate_q(q)
    if b is None:
        b = required_block_width(q)
    validate_block_width(b)
    if q > (1 << b):
        raise ValueError("q does not fit in b-bit blocks")
    return tuple(range(q))


def qary_rule_fn(q: int, rule: object) -> BlockRule:
    """Wrap a callable or explicit table (q^3 ints) as a callable."""
    validate_q(q)
    if isinstance(rule, (list, tuple)):
        table = rule
        if len(table) != q ** 3:
            raise ValueError("q-ary table has wrong length")

        def fn(l: int, c: int, r: int) -> int:
            return int(ca.table_output(table, q, l, c, r))

        return fn
    if not callable(rule):
        raise TypeError("rule must be a table or callable")
    return rule  # type: ignore[return-value]


def qary_to_block_rule_fn(q: int, b: int, rule: object) -> BlockRule:
    """Lift a q-ary rule to a total block rule on ``{0,1}^b`` triples.

    Valid block symbols are ``0..q-1`` (identity code); every triple containing
    an unused code is mapped to the default block 0.  Valid rows stay valid
    because the lifted rule returns a q-ary symbol ``0..q-1``.
    """
    validate_q(q)
    validate_block_width(b)
    if q > (1 << b):
        raise ValueError("q does not fit in b-bit blocks")
    f = qary_rule_fn(q, rule)
    qblock = 1 << b

    def block_rule(l: int, c: int, r: int) -> int:
        for value in (l, c, r):
            if not 0 <= value < qblock:
                raise ValueError("block symbol out of range")
        if l < q and c < q and r < q:
            out = int(f(l, c, r))
            if not 0 <= out < q:
                raise ValueError("q-ary rule output outside alphabet")
            return out
        return 0

    return block_rule


def qary_to_block_table(q: int, b: int, rule: object) -> List[int]:
    """Materialize the lifted block-rule table over all ``2^(3b)`` triples."""
    validate_q(q)
    validate_block_width(b)
    if q > (1 << b):
        raise ValueError("q does not fit in b-bit blocks")
    f = qary_rule_fn(q, rule)
    qblock = 1 << b
    table = [0] * (qblock ** 3)
    for l in range(qblock):
        for c in range(qblock):
            for r in range(qblock):
                out = int(f(l, c, r)) if (l < q and c < q and r < q) else 0
                if not 0 <= out < qblock:
                    raise ValueError("block rule output out of range")
                table[(l * qblock + c) * qblock + r] = out
    return table


def block_table_rule_fn(qblock: int, table: Sequence[int]) -> BlockRule:
    if len(table) != qblock ** 3:
        raise ValueError("block table length mismatch")

    def fn(l: int, c: int, r: int) -> int:
        return int(ca.table_output(table, qblock, l, c, r))

    return fn


def block_to_qary_rule_fn(q: int, b: int, block_rule: BlockRule) -> BlockRule:
    """Restrict a block rule to valid codes (requires ``q == 2^b``)."""
    validate_q(q)
    validate_block_width(b)
    if q != (1 << b):
        raise ValueError("exact reverse conversion requires q == 2^b")

    def qrule(l: int, c: int, r: int) -> int:
        for value in (l, c, r):
            if not 0 <= value < q:
                raise ValueError("q-ary symbol out of range")
        return int(block_rule(l, c, r))

    return qrule


def block_to_qary_table(b: int, block_table: Sequence[int]) -> List[int]:
    """For q=2^b, the block table and q-ary table are the same indexed list."""
    validate_block_width(b)
    q = 1 << b
    if len(block_table) != q ** 3:
        raise ValueError("block table length mismatch")
    return [int(v) for v in block_table]


# ---------------------------------------------------------------------------
# Ring simulation and flattened bit encoding
# ---------------------------------------------------------------------------


def simulate_block_ring(
    row_blocks: Sequence[int],
    b: int,
    block_rule: object,
    steps: int,
) -> Tuple[int, ...]:
    """Simulate BlockCA(b) on a ring of ``len(row_blocks)`` blocks."""
    validate_block_width(b)
    qblock = 1 << b
    fn = (
        block_table_rule_fn(qblock, block_rule)
        if isinstance(block_rule, (list, tuple))
        else block_rule
    )
    return ca.simulate_qary_ring(row_blocks, qblock, fn, steps)


def encode_blocks_to_bits(row_blocks: Sequence[int], b: int) -> Tuple[int, ...]:
    """Flatten blocks little-endian: block ``i`` occupies bits ``i*b .. i*b+b-1``.

    Thus the first bit of block ``i+1`` is immediately to the right of the last
    bit of block ``i``; this is the ordering used in the no-go theorem.
    """
    validate_block_width(b)
    qblock = 1 << b
    bits: List[int] = []
    for value in row_blocks:
        value = int(value)
        if not 0 <= value < qblock:
            raise ValueError("block symbol out of range")
        for j in range(b):
            bits.append((value >> j) & 1)
    return tuple(bits)


def decode_bits_to_blocks(bits: Sequence[int], b: int) -> Tuple[int, ...]:
    validate_block_width(b)
    if len(bits) % b:
        raise ValueError("bit string length is not a multiple of block width")
    blocks: List[int] = []
    for start in range(0, len(bits), b):
        value = 0
        for j in range(b):
            value |= (int(bits[start + j]) & 1) << j
        blocks.append(value)
    return tuple(blocks)


def binary_step_bits(bits: Sequence[int], binary_rule: int) -> Tuple[int, ...]:
    """One synchronous binary radius-one step on a ring of bits."""
    n = len(bits)
    if n == 0:
        raise ValueError("empty binary ring")
    return tuple(
        ca.binary_rule_output(
            binary_rule,
            int(bits[(i - 1) % n]) & 1,
            int(bits[i]) & 1,
            int(bits[(i + 1) % n]) & 1,
        )
        for i in range(n)
    )


def blockwise_binary_step(
    row_blocks: Sequence[int], b: int, binary_rule: int
) -> Tuple[int, ...]:
    """Apply a binary radius-one step to the flattened bits and regroup blocks."""
    bits = encode_blocks_to_bits(row_blocks, b)
    stepped = binary_step_bits(bits, binary_rule)
    return decode_bits_to_blocks(stepped, b)


# ---------------------------------------------------------------------------
# Exhaustive no-go checker for direct symbolwise block simulation
# ---------------------------------------------------------------------------


def all_injective_code_maps(q: int, width: int) -> List[Tuple[int, ...]]:
    """All injective maps from symbols ``0..q-1`` to ``width``-bit codes."""
    validate_q(q)
    if width < 1:
        raise ValueError("code width must be positive")
    codes = range(1 << width)
    if q > (1 << width):
        return []
    return [tuple(p) for p in itertools.permutations(codes, q)]


def _last_bit(code: int, width: int) -> int:
    return (code >> (width - 1)) & 1


def _first_bit(code: int, width: int) -> int:
    return code & 1


def find_last_bit_collision(
    phi_codes: Sequence[int], width: int
) -> Tuple[int, int]:
    """Find two different symbols whose codes share the same last bit."""
    seen: Dict[int, int] = {}
    for symbol, code in enumerate(phi_codes):
        bit = _last_bit(code, width)
        if bit in seen and seen[bit] != symbol:
            return (seen[bit], symbol)
        seen[bit] = symbol
    raise ValueError("no last-bit collision exists")


def find_first_bit_collision(
    phi_codes: Sequence[int], width: int
) -> Tuple[int, int]:
    """Find two different symbols whose codes share the same first bit."""
    seen: Dict[int, int] = {}
    for symbol, code in enumerate(phi_codes):
        bit = _first_bit(code, width)
        if bit in seen and seen[bit] != symbol:
            return (seen[bit], symbol)
        seen[bit] = symbol
    raise ValueError("no first-bit collision exists")


def encoded_ring_bits(
    symbols: Sequence[int], phi_codes: Sequence[int], width: int
) -> Tuple[int, ...]:
    """Encode a ring of symbols using a symbolwise ``width``-bit code."""
    bits: List[int] = []
    for symbol in symbols:
        code = int(phi_codes[symbol])
        for j in range(width):
            bits.append((code >> j) & 1)
    return tuple(bits)


def center_block_after_binary_step(
    symbols: Sequence[int],
    phi_codes: Sequence[int],
    width: int,
    binary_rule: int,
) -> int:
    """Center-block output after one flattened binary step on a 3-symbol ring.

    ``symbols`` is ``(left, center, right)``; the returned integer is the
    block at center position 1 after applying ``binary_rule`` to all
    ``3*width`` bits.  It may be a block code outside the image of the symbols.
    """
    if len(symbols) != 3:
        raise ValueError("expected a 3-symbol ring")
    bits = encoded_ring_bits(symbols, phi_codes, width)
    stepped = binary_step_bits(bits, binary_rule)
    value = 0
    for j in range(width):
        value |= stepped[width + j] << j
    return value


def no_go_witness_for_encoding(
    q: int, width: int, binary_rule: int, phi_codes: Sequence[int]
) -> Dict[str, object]:
    """Construct a q-ary rule that cannot commute with one binary step.

    Uses a last-bit collision on the left neighbour: two symbols ``l1,l2``
    whose codes share the last bit.  For any center/right symbols, the binary
    output block at the center is identical for left=l1 and left=l2 because
    the left boundary bit is the only left-neighbour bit visible to the block.
    The witness rule returns 1 when the left symbol is ``l1`` and 0 otherwise,
    so the q-ary output differs while the binary output block does not.
    """
    validate_q(q)
    l1, l2 = find_last_bit_collision(phi_codes, width)
    center = 0
    right = 0
    out_l1 = center_block_after_binary_step(
        (l1, center, right), phi_codes, width, binary_rule
    )
    out_l2 = center_block_after_binary_step(
        (l2, center, right), phi_codes, width, binary_rule
    )

    def witness_rule(l: int, c: int, r: int) -> int:
        if not (0 <= l < q and 0 <= c < q and 0 <= r < q):
            raise ValueError("witness rule input out of range")
        return 1 if l == l1 else 0

    expected_l1 = int(phi_codes[witness_rule(l1, center, right)])
    expected_l2 = int(phi_codes[witness_rule(l2, center, right)])
    # Commutation fails on at least one of the two configurations.
    mismatch_l1 = out_l1 != expected_l1
    mismatch_l2 = out_l2 != expected_l2
    return {
        "left_pair": [l1, l2],
        "center": center,
        "right": right,
        "binary_output_l1": out_l1,
        "binary_output_l2": out_l2,
        "binary_outputs_equal": bool(out_l1 == out_l2),
        "expected_block_l1": expected_l1,
        "expected_block_l2": expected_l2,
        "expected_blocks_differ": bool(expected_l1 != expected_l2),
        "mismatch_l1": bool(mismatch_l1),
        "mismatch_l2": bool(mismatch_l2),
        "commutation_fails": bool(mismatch_l1 or mismatch_l2),
        "witness_rule": witness_rule,
    }


# ---------------------------------------------------------------------------
# ANF nonlinearity helpers
# ---------------------------------------------------------------------------


def anf_degree(truth_table: Sequence[int], nvars: int) -> int:
    """Algebraic degree of a Boolean function over GF(2) by Mobius transform."""
    size = 1 << nvars
    if len(truth_table) != size:
        raise ValueError("truth table length must be 2^nvars")
    arr = [int(v) & 1 for v in truth_table]
    for j in range(nvars):
        bit = 1 << j
        for mask in range(size):
            if mask & bit:
                arr[mask] ^= arr[mask ^ bit]
    degree = 0
    for mask, coefficient in enumerate(arr):
        if coefficient:
            degree = max(degree, mask.bit_count())
    return degree


def qary_rule_code_truth_table(
    q: int, b: int, rule: object, output_bit: int
) -> List[int]:
    """Truth table of one output bit over all ``3b``-bit block triples.

    Valid block triples (all codes < q) evaluate the q-ary rule; triples with
    an unused code are assigned output 0.  The variable order is little-endian
    across the three blocks: left bits 0..b-1, center bits b..2b-1, right bits
    2b..3b-1.
    """
    validate_q(q)
    validate_block_width(b)
    if q > (1 << b):
        raise ValueError("q does not fit in b-bit blocks")
    f = qary_rule_fn(q, rule)
    qblock = 1 << b
    nbits = 3 * b
    table = [0] * (1 << nbits)
    for l in range(qblock):
        for c in range(qblock):
            for r in range(qblock):
                out = int(f(l, c, r)) if (l < q and c < q and r < q) else 0
                mask = l | (c << b) | (r << (2 * b))
                table[mask] = (out >> output_bit) & 1
    return table


def qary_rule_is_nonlinear_on_codes(q: int, b: int, rule: object) -> bool:
    """True iff some output bit of the block rule has ANF degree >= 2."""
    nbits = 3 * b
    for output_bit in range(b):
        tt = qary_rule_code_truth_table(q, b, rule, output_bit)
        if anf_degree(tt, nbits) >= 2:
            return True
    return False


def qary_rule_max_anf_degree(q: int, b: int, rule: object) -> int:
    nbits = 3 * b
    return max(
        anf_degree(qary_rule_code_truth_table(q, b, rule, output_bit), nbits)
        for output_bit in range(b)
    )
