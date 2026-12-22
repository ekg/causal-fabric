"""Exact sparse tensor utilities for the reference lane.

Conventions
-----------
* Every tensor leg is a GF(2) bit with value 0 or 1.
* A leg name is a string.  A tensor is stored sparsely as ``{bit_tuple: amplitude}``
  with zero amplitudes removed.
* Amplitudes are exact Python numbers.  Integer and ``Fraction`` arithmetic is
  exact; Python ``complex`` is supported for Gaussian-integer/rational checks,
  and exactness is only claimed where the underlying operations are exact.
* A matrix applied to legs ``(l0, l1, ...)`` has rows indexed by the output bits
  and columns by the input bits, with ``l0`` the most significant bit.  Thus a
  two-leg party basis ``(x, y)`` has local index ``2*x + y``.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

BitTuple = Tuple[int, ...]
EntryKey = Tuple[int, ...]
Amplitude = Any


def conjugate(value: Amplitude) -> Amplitude:
    """Exact conjugation for the amplitude types used in this lane."""
    if isinstance(value, complex):
        return value.conjugate()
    return value


class SparseTensor:
    """A sparse tensor whose legs are named GF(2) bits."""

    def __init__(self, legs: Sequence[str], entries: Mapping[EntryKey, Amplitude]):
        legs = tuple(legs)
        if len(set(legs)) != len(legs):
            raise ValueError(f"duplicate leg names: {legs}")
        cleaned: Dict[EntryKey, Amplitude] = {}
        n = len(legs)
        for raw_key, amp in entries.items():
            key = tuple(int(bit) for bit in raw_key)
            if len(key) != n:
                raise ValueError(f"entry key {key!r} has wrong length for legs {legs!r}")
            if any(bit not in (0, 1) for bit in key):
                raise ValueError(f"entry key {key!r} contains a non-bit value")
            if amp != 0:
                if key in cleaned:
                    new_amp = cleaned[key] + amp
                    if new_amp == 0:
                        del cleaned[key]
                    else:
                        cleaned[key] = new_amp
                else:
                    cleaned[key] = amp
        self.legs: Tuple[str, ...] = legs
        self.entries: Dict[EntryKey, Amplitude] = cleaned

    # ------------------------------------------------------------------
    # Basic structure
    # ------------------------------------------------------------------
    def copy(self) -> "SparseTensor":
        return SparseTensor(self.legs, dict(self.entries))

    def scale(self, factor: Amplitude) -> "SparseTensor":
        if factor == 0:
            return SparseTensor(self.legs, {})
        return SparseTensor(self.legs, {key: amp * factor for key, amp in self.entries.items()})

    def rename(self, mapping: Mapping[str, str]) -> "SparseTensor":
        new_legs = tuple(mapping.get(leg, leg) for leg in self.legs)
        return SparseTensor(new_legs, dict(self.entries))

    def reorder(self, new_legs: Sequence[str]) -> "SparseTensor":
        new_legs = tuple(new_legs)
        if set(new_legs) != set(self.legs) or len(new_legs) != len(self.legs):
            raise ValueError(f"cannot reorder {self.legs!r} to {new_legs!r}")
        old_positions = [self.legs.index(leg) for leg in new_legs]
        return SparseTensor(
            new_legs,
            {tuple(key[pos] for pos in old_positions): amp for key, amp in self.entries.items()},
        )

    def add(self, other: "SparseTensor") -> "SparseTensor":
        if set(self.legs) != set(other.legs):
            raise ValueError("cannot add tensors with different legs")
        b = other.reorder(self.legs)
        out = dict(self.entries)
        for key, amp in b.entries.items():
            out[key] = out.get(key, 0) + amp
        return SparseTensor(self.legs, out)

    def norm_squared(self) -> Amplitude:
        total: Amplitude = 0
        for amp in self.entries.values():
            total += amp * conjugate(amp)
        return total

    def support(self) -> List[EntryKey]:
        return sorted(self.entries)

    def dense_dict(self) -> Dict[EntryKey, Amplitude]:
        """All 2**len(legs) assignments, including zeros."""
        out: Dict[EntryKey, Amplitude] = {}
        for key in product((0, 1), repeat=len(self.legs)):
            out[key] = self.entries.get(key, 0)
        return out

    # ------------------------------------------------------------------
    # Local linear operations and contractions
    # ------------------------------------------------------------------
    def apply_matrix(self, targets: Sequence[str], matrix: Sequence[Sequence[Amplitude]]) -> "SparseTensor":
        """Apply a local matrix to ``targets`` (rows=output, cols=input)."""
        targets = tuple(targets)
        if not targets:
            raise ValueError("targets must be non-empty")
        if len(set(targets)) != len(targets):
            raise ValueError(f"duplicate target legs: {targets}")
        k = len(targets)
        dim = 1 << k
        if len(matrix) != dim or any(len(row) != dim for row in matrix):
            raise ValueError(f"matrix must be {dim}x{dim} for targets {targets}")
        positions = [self.legs.index(leg) for leg in targets]
        out: Dict[EntryKey, Amplitude] = {}
        for key, amp in self.entries.items():
            input_index = 0
            for pos in positions:
                input_index = (input_index << 1) | key[pos]
            for output_index in range(dim):
                coeff = matrix[output_index][input_index]
                if coeff == 0:
                    continue
                new_key = list(key)
                for offset, pos in enumerate(positions):
                    shift = k - 1 - offset
                    new_key[pos] = (output_index >> shift) & 1
                new_key_t = tuple(new_key)
                new_amp = out.get(new_key_t, 0) + coeff * amp
                if new_amp == 0:
                    out.pop(new_key_t, None)
                else:
                    out[new_key_t] = new_amp
        return SparseTensor(self.legs, out)

    def hadamard(self, leg: str) -> "SparseTensor":
        """Apply the unnormalized Hadamard [[1, 1], [1, -1]] to one leg."""
        return self.apply_matrix((leg,), ((1, 1), (1, -1)))

    def contract(self, legs: Sequence[str]) -> "SparseTensor":
        """Sum over the named legs, dropping them from the tensor."""
        drop = set(legs)
        if not drop.issubset(self.legs):
            raise ValueError(f"cannot contract absent legs {drop - set(self.legs)}")
        keep = [i for i, leg in enumerate(self.legs) if leg not in drop]
        new_legs = tuple(self.legs[i] for i in keep)
        out: Dict[EntryKey, Amplitude] = {}
        for key, amp in self.entries.items():
            new_key = tuple(key[i] for i in keep)
            out[new_key] = out.get(new_key, 0) + amp
        return SparseTensor(new_legs, out)

    # ------------------------------------------------------------------
    # Dense views
    # ------------------------------------------------------------------
    def party_array(self, parties: Sequence[Sequence[str]]) -> List[Any]:
        """Dense nested array over the given party leg groups."""
        flat_parties = [tuple(party) for party in parties]
        flat_legs = [leg for party in flat_parties for leg in party]
        if set(flat_legs) != set(self.legs) or len(flat_legs) != len(self.legs):
            raise ValueError("parties must partition the tensor legs")
        reordered = self.reorder(flat_legs)
        dims = [1 << len(party) for party in flat_parties]

        offsets: List[Tuple[int, int]] = []
        pos = 0
        for party in flat_parties:
            offsets.append((pos, pos + len(party)))
            pos += len(party)

        def build_bits(party_indices: Tuple[int, ...], depth: int) -> Any:
            if depth == len(flat_parties):
                key_bits: List[int] = []
                for party_index, (start, end) in zip(party_indices, offsets):
                    width = end - start
                    for bit_pos in range(width):
                        key_bits.append((party_index >> (width - 1 - bit_pos)) & 1)
                return reordered.entries.get(tuple(key_bits), 0)
            return [build_bits(party_indices + (value,), depth + 1) for value in range(dims[depth])]

        return build_bits((), 0)


def multiply_tensors(a: SparseTensor, b: SparseTensor) -> SparseTensor:
    """Multiply tensors, enforcing equality on shared leg names (no summation)."""
    common = set(a.legs) & set(b.legs)
    a_pos = {leg: a.legs.index(leg) for leg in common}
    b_pos = {leg: b.legs.index(leg) for leg in common}
    b_only = [leg for leg in b.legs if leg not in common]
    b_only_pos = [b.legs.index(leg) for leg in b_only]
    out_legs = a.legs + tuple(b_only)
    out: Dict[EntryKey, Amplitude] = {}
    for key_a, amp_a in a.entries.items():
        for key_b, amp_b in b.entries.items():
            if any(key_a[a_pos[leg]] != key_b[b_pos[leg]] for leg in common):
                continue
            key = key_a + tuple(key_b[pos] for pos in b_only_pos)
            out[key] = out.get(key, 0) + amp_a * amp_b
    return SparseTensor(out_legs, out)


def contract_network(
    factors: Sequence[SparseTensor], external_legs: Sequence[str]
) -> SparseTensor:
    """Contract a factor graph by summing out internal legs.

    Shared legs with the same name are identified (equality enforced) and are
    summed over exactly when they are not in ``external_legs``.
    """
    external = set(external_legs)
    remaining = list(factors)
    result = SparseTensor((), {(): 1})
    while remaining:
        # Choose the next factor with the smallest support for predictable cost.
        remaining.sort(key=lambda t: len(t.entries))
        factor = remaining.pop(0)
        result = multiply_tensors(result, factor)
        used_later = set()
        for other in remaining:
            used_later.update(other.legs)
        to_sum = [leg for leg in result.legs if leg not in external and leg not in used_later]
        if to_sum:
            result = result.contract(to_sum)
    if set(result.legs) != external:
        raise ValueError(
            f"network result legs {result.legs!r} do not match external legs {tuple(external_legs)!r}"
        )
    return result.reorder(external_legs)


def tensor_equal(a: SparseTensor, b: SparseTensor) -> bool:
    """Exact equality, allowing a differing order of named legs."""
    if set(a.legs) != set(b.legs):
        return False
    b_reordered = b.reorder(a.legs)
    a_dense = a.dense_dict()
    b_dense = b_reordered.dense_dict()
    return all(a_dense[key] == b_dense[key] for key in a_dense)


def flatten_rows(tensor: SparseTensor, left_legs: Sequence[str], right_legs: Sequence[str]):
    """Flatten into sparse rows keyed by left/right bit tuples."""
    left_legs = tuple(left_legs)
    right_legs = tuple(right_legs)
    if set(left_legs) & set(right_legs):
        raise ValueError("left and right leg sets must be disjoint")
    if set(left_legs) | set(right_legs) != set(tensor.legs):
        raise ValueError("left and right legs must partition tensor legs")
    left_pos = [tensor.legs.index(leg) for leg in left_legs]
    right_pos = [tensor.legs.index(leg) for leg in right_legs]
    rows: Dict[BitTuple, Dict[BitTuple, Amplitude]] = {}
    for key, amp in tensor.entries.items():
        lkey = tuple(key[pos] for pos in left_pos)
        rkey = tuple(key[pos] for pos in right_pos)
        rows.setdefault(lkey, {})[rkey] = amp
    return rows


def _all_bit_keys(width: int) -> List[BitTuple]:
    return sorted(product((0, 1), repeat=width))


def gram_matrix_from_rows(
    rows: Mapping[BitTuple, Mapping[BitTuple, Amplitude]],
    row_keys: Optional[Sequence[BitTuple]] = None,
) -> Tuple[List[BitTuple], List[List[Amplitude]]]:
    """Exact Gram matrix ``G[i][j] = sum_c rows[i][c] * conj(rows[j][c])``."""
    if row_keys is None:
        row_keys = sorted(rows)
    row_keys = list(row_keys)
    row_maps = [rows.get(key, {}) for key in row_keys]
    n = len(row_keys)
    gram: List[List[Amplitude]] = [[0 for _ in range(n)] for _ in range(n)]
    for i in range(n):
        ri = row_maps[i]
        for j in range(i, n):
            rj = row_maps[j]
            total: Amplitude = 0
            for col, amp_i in ri.items():
                amp_j = rj.get(col)
                if amp_j is not None:
                    total += amp_i * conjugate(amp_j)
            gram[i][j] = total
            gram[j][i] = conjugate(total)
    return row_keys, gram


def exact_rank_rational(matrix: Sequence[Sequence[Amplitude]]) -> int:
    """Exact rank over Q for a matrix with int/Fraction/real-complex entries."""
    if not matrix:
        return 0
    n_rows = len(matrix)
    n_cols = len(matrix[0])
    if any(len(row) != n_cols for row in matrix):
        raise ValueError("ragged matrix")
    rows: List[List[Fraction]] = []
    for row in matrix:
        rational_row: List[Fraction] = []
        for value in row:
            if isinstance(value, complex):
                if value.imag != 0:
                    raise ValueError("exact_rank_rational requires real entries")
                value = value.real
            rational_row.append(Fraction(value))
        rows.append(rational_row)

    rank = 0
    for col in range(n_cols):
        pivot = None
        for r in range(rank, n_rows):
            if rows[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        pivot_value = rows[rank][col]
        # Normalize pivot row only from the pivot column onward.
        for c in range(col, n_cols):
            rows[rank][c] /= pivot_value
        for r in range(n_rows):
            if r == rank:
                continue
            factor = rows[r][col]
            if factor == 0:
                continue
            for c in range(col, n_cols):
                rows[r][c] -= factor * rows[rank][c]
        rank += 1
        if rank == n_rows:
            break
    return rank


def is_scalar_identity(matrix: Sequence[Sequence[Amplitude]], scalar: Amplitude) -> bool:
    n = len(matrix)
    for i in range(n):
        if len(matrix[i]) != n:
            return False
        for j in range(n):
            expected = scalar if i == j else 0
            if matrix[i][j] != expected:
                return False
    return True


def find_scalar_identity(matrix: Sequence[Sequence[Amplitude]]) -> Optional[Amplitude]:
    """Return ``lambda`` if ``matrix == lambda * I`` exactly, else ``None``."""
    n = len(matrix)
    if n == 0:
        return 0
    if any(len(row) != n for row in matrix):
        return None
    scalar = matrix[0][0]
    if is_scalar_identity(matrix, scalar):
        return scalar
    return None


def gf2_rank(bit_rows: Sequence[int]) -> int:
    """Rank over GF(2) of integer bitmasks (LSB = column 0)."""
    rows = [row for row in bit_rows if row]
    rank = 0
    # Eliminate by highest set bit.
    pivots: Dict[int, int] = {}
    for row in rows:
        r = row
        while r:
            pivot_bit = r.bit_length() - 1
            if pivot_bit in pivots:
                r ^= pivots[pivot_bit]
            else:
                pivots[pivot_bit] = r
                rank += 1
                break
    return rank


def fraction_to_string(value: Fraction) -> str:
    return f"{value.numerator}/{value.denominator}" if value.denominator != 1 else str(value.numerator)
