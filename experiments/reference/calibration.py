"""Calibration fixtures: local maps, normal forms, spectra, gluing, rank checks."""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Any, Dict, List, Mapping, Sequence, Tuple

from .ca import (
    graph_tensor,
    party_cut_partitions,
    rule_output,
    bits,
)
from .tensors import (
    SparseTensor,
    contract_network,
    exact_rank_rational,
    find_scalar_identity,
    flatten_rows,
    gram_matrix_from_rows,
    multiply_tensors,
    tensor_equal,
)


# ----------------------------------------------------------------------
# Local party maps.  Local basis ordering is (first_bit, second_bit) with
# index = 2*first_bit + second_bit, so party pair (x, y) has index 2*x + y.
# ----------------------------------------------------------------------
def cnot_party_matrix() -> Tuple[Tuple[int, ...], ...]:
    """Local permutation ``(x, y) -> (x, x XOR y)`` as rows=new, cols=old."""
    matrix = [[0] * 4 for _ in range(4)]
    for old in range(4):
        x = (old >> 1) & 1
        y = old & 1
        new = (x << 1) | (x ^ y)
        matrix[new][old] = 1
    return tuple(tuple(row) for row in matrix)


def swap_party_matrix() -> Tuple[Tuple[int, ...], ...]:
    """Local permutation ``(u, v) -> (v, u)`` as rows=new, cols=old."""
    matrix = [[0] * 4 for _ in range(4)]
    for old in range(4):
        u = (old >> 1) & 1
        v = old & 1
        new = (v << 1) | u
        matrix[new][old] = 1
    return tuple(tuple(row) for row in matrix)


def rule90_sign_gate_matrix() -> Tuple[Tuple[int, ...], ...]:
    """Diagonal gate ``(-1)^(b*z)`` in basis (b, z), index 2*b + z."""
    return (
        (1, 0, 0, 0),
        (0, 1, 0, 0),
        (0, 0, 1, 0),
        (0, 0, 0, -1),
    )


def apply_cnot_all_parties(
    tensor: SparseTensor, n: int, rename_y_to_z: bool = True
) -> SparseTensor:
    out = tensor
    matrix = cnot_party_matrix()
    for i in range(n):
        out = out.apply_matrix((f"x{i}", f"y{i}"), matrix)
        if rename_y_to_z:
            out = out.rename({f"y{i}": f"z{i}"})
    return out


# ----------------------------------------------------------------------
# Rule 90 explicit unnormalized transform
# ----------------------------------------------------------------------
def rule90_parity_tensor() -> SparseTensor:
    """Expected tensor after local CNOT: legs (x_i, z_i), z_i = parity(x)."""
    legs = tuple(leg for i in range(3) for leg in (f"x{i}", f"z{i}"))
    entries = {}
    for x in bits(3):
        p = x[0] ^ x[1] ^ x[2]
        key = tuple(value for i in range(3) for value in (x[i], p))
        entries[key] = 1
    return SparseTensor(legs, entries)


def rule90_normal_form_stages() -> Dict[str, SparseTensor]:
    """Return the exact sparse tensors at each stated stage of the derivation."""
    raw = graph_tensor(90, 3, 1)
    parity = apply_cnot_all_parties(raw, 3, rename_y_to_z=True)

    after_h = parity
    for i in range(3):
        after_h = after_h.hadamard(f"x{i}").rename({f"x{i}": f"b{i}"})

    final = after_h.apply_matrix(("b0", "z0"), rule90_sign_gate_matrix())
    return {
        "raw": raw,
        "parity": parity,
        "after_hadamard": after_h,
        "final": final,
    }


def rule90_ghz2_expected() -> SparseTensor:
    """``4 * sum_q |q>_A |q>_B |q>_C`` in basis (b_i, z_i), q in {0,1}^2."""
    legs = tuple(leg for i in range(3) for leg in (f"b{i}", f"z{i}"))
    entries = {}
    for qb, qz in bits(2):
        key = tuple(value for _ in range(3) for value in (qb, qz))
        entries[key] = 4
    return SparseTensor(legs, entries)


def rule90_ghz2_dense_expected() -> List[Any]:
    """Dense 4x4x4 party array for ``4 * sum_q |q,q,q>``."""
    return [
        [[4 if a == b == c else 0 for c in range(4)] for b in range(4)]
        for a in range(4)
    ]


# ----------------------------------------------------------------------
# Rule 102 / Rule 170 local equivalence and triangle equality pairs
# ----------------------------------------------------------------------
def rule170_triangle_expected() -> SparseTensor:
    """Triangle of three equality pairs E=|00>+|11> in T170 party ordering.

    Triangle legs ``(a_ab, a_ca, b_ab, b_bc, c_bc, c_ca)`` obey
    a_ab=b_ab, b_bc=c_bc, c_ca=a_ca.  The tensor is built directly from the
    three edge bits and independently as a product of three E tensors.
    """
    triangle_legs = ("a_ab", "a_ca", "b_ab", "b_bc", "c_bc", "c_ca")
    direct_entries = {}
    for e_ab, e_bc, e_ca in bits(3):
        key = (e_ab, e_ca, e_ab, e_bc, e_bc, e_ca)
        direct_entries[key] = 1
    direct = SparseTensor(triangle_legs, direct_entries)

    e_ab = copy_tensor(("a_ab", "b_ab"))
    e_bc = copy_tensor(("b_bc", "c_bc"))
    e_ca = copy_tensor(("c_ca", "a_ca"))
    factored = multiply_tensors(multiply_tensors(e_ab, e_bc), e_ca).reorder(triangle_legs)
    if not tensor_equal(direct, factored):
        raise AssertionError("triangle equality-pair factorization mismatch")
    return direct


def triangle_to_rule170(triangle: SparseTensor) -> SparseTensor:
    """Map triangle tensor to T170 by swapping the two bits of party A."""
    mapped = triangle.apply_matrix(("a_ab", "a_ca"), swap_party_matrix())
    mapped = mapped.rename(
        {
            "a_ab": "x0",  # after swap this position holds old a_ca
            "a_ca": "y0",  # after swap this position holds old a_ab
            "b_ab": "x1",
            "b_bc": "y1",
            "c_bc": "x2",
            "c_ca": "y2",
        }
    )
    return mapped.reorder(("x0", "y0", "x1", "y1", "x2", "y2"))


# ----------------------------------------------------------------------
# Copy tensors and fanout
# ----------------------------------------------------------------------
def copy_tensor(legs: Sequence[str]) -> SparseTensor:
    """Equality copy tensor ``sum_{b in {0,1}} |b>^{otimes k}``."""
    legs = tuple(legs)
    if not legs:
        raise ValueError("copy tensor needs at least one leg")
    entries = {tuple([0] * len(legs)): 1, tuple([1] * len(legs)): 1}
    return SparseTensor(legs, entries)


# ----------------------------------------------------------------------
# Party-cut Gram / Schmidt analysis
# ----------------------------------------------------------------------
def analyze_party_cut(
    tensor: SparseTensor,
    left_legs: Sequence[str],
    right_legs: Sequence[str],
    include_gram: bool = False,
) -> Dict[str, Any]:
    """Exact Gram matrix, rank, and flat-spectrum certificate for one cut."""
    left_legs = tuple(left_legs)
    right_legs = tuple(right_legs)
    rows = flatten_rows(tensor, left_legs, right_legs)
    row_keys = sorted(product((0, 1), repeat=len(left_legs)))
    row_keys, gram = gram_matrix_from_rows(rows, row_keys)
    norm_sq = tensor.norm_squared()
    rank = exact_rank_rational(gram)
    scalar = find_scalar_identity(gram)
    dimension = len(row_keys)
    result: Dict[str, Any] = {
        "dimension": dimension,
        "rank": rank,
        "norm_squared": norm_sq,
        "flat_gram": scalar is not None,
    }
    if include_gram or dimension <= 4:
        result["gram"] = gram
    if scalar is not None:
        result["gram_scalar"] = scalar
        if norm_sq != 0:
            if isinstance(scalar, complex) or isinstance(norm_sq, complex):
                result["normalized_squared_schmidt_each"] = scalar / norm_sq
            else:
                result["normalized_squared_schmidt_each"] = Fraction(scalar, norm_sq)
        if dimension and (dimension & (dimension - 1)) == 0 and scalar != 0:
            result["entropy_bits"] = dimension.bit_length() - 1
        else:
            result["entropy_bits"] = None
    return result


def party_cut_spectra(tensor: SparseTensor, n: int, t: int) -> Dict[str, Dict[str, Any]]:
    cuts = party_cut_partitions(n, t)
    return {
        cut_name: analyze_party_cut(tensor, left_legs, right_legs)
        for cut_name, (left_legs, right_legs) in cuts.items()
    }


# ----------------------------------------------------------------------
# Gluing: temporal composition, fanout network, spatial blocks
# ----------------------------------------------------------------------
def ordered_graph_tensor(rule: int, n: int, steps: int = 1) -> SparseTensor:
    """Graph tensor with legs ordered ``(x0..x_{n-1}, y0..y_{n-1})``."""
    tensor = graph_tensor(rule, n, steps)
    legs = tuple(f"x{i}" for i in range(n)) + tuple(f"y{i}" for i in range(n))
    return tensor.reorder(legs)


def temporal_gluing_tensor(rule: int, n: int) -> SparseTensor:
    """Compose two one-step transition tensors by summing the middle state."""
    first = graph_tensor(rule, n, 1).rename({f"y{i}": f"m{i}" for i in range(n)})
    second = graph_tensor(rule, n, 1).rename({f"x{i}": f"m{i}" for i in range(n)})
    external = [f"x{i}" for i in range(n)] + [f"y{i}" for i in range(n)]
    return contract_network([first, second], external)


def fanout_network_tensor(rule: int, n: int) -> SparseTensor:
    """Build one CA step from local copy fanout tensors and local rule tensors."""
    factors: List[SparseTensor] = []
    for i in range(n):
        copy_legs = (
            f"x{i}",
            f"l{(i + 1) % n}",
            f"c{i}",
            f"h{(i - 1) % n}",
        )
        factors.append(copy_tensor(copy_legs))
    for j in range(n):
        legs = (f"l{j}", f"c{j}", f"h{j}", f"y{j}")
        entries = {}
        for left, center, right in bits(3):
            key = (left, center, right, rule_output(rule, left, center, right))
            entries[key] = entries.get(key, 0) + 1
        factors.append(SparseTensor(legs, entries))
    external = [f"x{i}" for i in range(n)] + [f"y{i}" for i in range(n)]
    return contract_network(factors, external)


def spatial_block_gluing_tensor(rule: int, n: int, split: int) -> SparseTensor:
    """Split a ring of n cells into blocks [0, split) and [split, n) and glue.

    Each block tensor exposes only its own cell inputs/outputs plus the two
    external boundary input bits it reads from the neighbouring block.  Shared
    x legs enforce equality when the two block factors are multiplied.
    """
    if not 0 < split < n:
        raise ValueError("split must be strictly inside the ring")
    if split < 2 or n - split < 2:
        raise ValueError("each block needs at least two cells for distinct boundary ports")
    factors: List[SparseTensor] = []

    # Block 1: cells 0 .. split-1, boundary inputs x_{n-1} and x_{split}.
    boundary1 = (f"x{n - 1}", f"x{split}")
    local1 = [f"x{i}" for i in range(split)]
    legs1 = tuple(local1 + list(boundary1) + [f"y{i}" for i in range(split)])
    entries1 = {}
    for values in bits(split + 2):
        local_vals = values[:split]
        left_boundary = values[split]
        right_boundary = values[split + 1]
        xmap = {i: local_vals[i] for i in range(split)}
        xmap[n - 1] = left_boundary
        xmap[split] = right_boundary
        ys = []
        for i in range(split):
            ys.append(
                rule_output(
                    rule,
                    xmap[(i - 1) % n],
                    xmap[i],
                    xmap[(i + 1) % n],
                )
            )
        key = tuple(local_vals) + (left_boundary, right_boundary) + tuple(ys)
        entries1[key] = 1
    factors.append(SparseTensor(legs1, entries1))

    # Block 2: cells split .. n-1, boundary inputs x_{split-1} and x_0.
    boundary2 = (f"x{split - 1}", f"x0")
    local2 = [f"x{i}" for i in range(split, n)]
    legs2 = tuple(local2 + list(boundary2) + [f"y{i}" for i in range(split, n)])
    entries2 = {}
    for values in bits((n - split) + 2):
        local_vals = values[: n - split]
        left_boundary = values[n - split]
        right_boundary = values[n - split + 1]
        xmap = {i: local_vals[i - split] for i in range(split, n)}
        xmap[split - 1] = left_boundary
        xmap[0] = right_boundary
        ys = []
        for i in range(split, n):
            ys.append(
                rule_output(
                    rule,
                    xmap[(i - 1) % n],
                    xmap[i],
                    xmap[(i + 1) % n],
                )
            )
        key = tuple(local_vals) + (left_boundary, right_boundary) + tuple(ys)
        entries2[key] = 1
    factors.append(SparseTensor(legs2, entries2))

    external = [f"x{i}" for i in range(n)] + [f"y{i}" for i in range(n)]
    return contract_network(factors, external)


# ----------------------------------------------------------------------
# Exact tensor-rank certificates at t = 1
# ----------------------------------------------------------------------
def ghz4_tensor() -> SparseTensor:
    """``sum_{q in {0,1}^2} |q>_A |q>_B |q>_C`` (two GHZ copies)."""
    legs = ("a0", "a1", "b0", "b1", "c0", "c1")
    entries = {}
    for q0, q1 in bits(2):
        entries[(q0, q1, q0, q1, q0, q1)] = 1
    return SparseTensor(legs, entries)


def ghz4_parties() -> Tuple[Tuple[str, str], Tuple[str, str], Tuple[str, str]]:
    return (("a0", "a1"), ("b0", "b1"), ("c0", "c1"))


def triangle_parties() -> Tuple[Tuple[str, str], Tuple[str, str], Tuple[str, str]]:
    return (("a_ab", "a_ca"), ("b_ab", "b_bc"), ("c_bc", "c_ca"))


def _nested_get(array: Any, indices: Sequence[int]) -> Any:
    value = array
    for index in indices:
        value = value[index]
    return value


def verify_three_party_decomposition(
    tensor: SparseTensor,
    parties: Sequence[Sequence[str]],
    terms: Sequence[Sequence[Sequence[Any]]],
) -> bool:
    """Check ``tensor == sum_t u_t (x) v_t (x) w_t`` exactly in local bases."""
    if len(parties) != 3:
        raise ValueError("expected three parties")
    array = tensor.party_array(parties)
    dims = [1 << len(party) for party in parties]
    expected: Dict[Tuple[int, int, int], Any] = {}
    for indices in product(*(range(dim) for dim in dims)):
        total = 0
        for u, v, w in terms:
            total += u[indices[0]] * v[indices[1]] * w[indices[2]]
        expected[indices] = total
    for indices in product(*(range(dim) for dim in dims)):
        if _nested_get(array, indices) != expected[indices]:
            return False
    return True


def ghz4_rank4_terms() -> List[Tuple[Tuple[int, ...], Tuple[int, ...], Tuple[int, ...]]]:
    terms = []
    for q in range(4):
        vector = tuple(1 if index == q else 0 for index in range(4))
        terms.append((vector, vector, vector))
    return terms


def strassen_rank7_terms() -> List[Tuple[Tuple[int, ...], Tuple[int, ...], Tuple[int, ...]]]:
    """Strassen's seven-product decomposition of the 2x2 matrix product tensor.

    The decomposition is written in the triangle basis
    ``A=(p,q), B=(p,r), C=(r,q)`` where standard matrix entries satisfy
    ``p=j, q=i, r=k``.  Basis indices use the lane convention 2*first+second.
    """
    # Linear forms in standard entries, represented as {(row, col): coeff}.
    L = [
        {(0, 0): 1, (1, 1): 1},   # A11 + A22
        {(1, 0): 1, (1, 1): 1},   # A21 + A22
        {(0, 0): 1},              # A11
        {(1, 1): 1},              # A22
        {(0, 0): 1, (0, 1): 1},   # A11 + A12
        {(1, 0): 1, (0, 0): -1},  # A21 - A11
        {(0, 1): 1, (1, 1): -1},  # A12 - A22
    ]
    R = [
        {(0, 0): 1, (1, 1): 1},   # B11 + B22
        {(0, 0): 1},              # B11
        {(0, 1): 1, (1, 1): -1},  # B12 - B22
        {(1, 0): 1, (0, 0): -1},  # B21 - B11
        {(1, 1): 1},              # B22
        {(0, 0): 1, (0, 1): 1},   # B11 + B12
        {(1, 0): 1, (1, 1): 1},   # B21 + B22
    ]
    S = [
        {(0, 0): 1, (1, 1): 1},   # C11 + C22
        {(1, 0): 1, (1, 1): -1},  # C21 - C22
        {(0, 1): 1, (1, 1): 1},   # C12 + C22
        {(0, 0): 1, (1, 0): 1},   # C11 + C21
        {(0, 0): -1, (0, 1): 1},  # -C11 + C12
        {(1, 1): 1},              # C22
        {(0, 0): 1},              # C11
    ]

    def map_a(form: Mapping[Tuple[int, int], int]) -> Tuple[int, ...]:
        # A basis bits are (p, q) = (j, i); local index 2*j + i.
        vector = [0, 0, 0, 0]
        for (i, j), coeff in form.items():
            vector[2 * j + i] += coeff
        return tuple(vector)

    def map_b(form: Mapping[Tuple[int, int], int]) -> Tuple[int, ...]:
        # B basis bits are (p, r) = (j, k); local index 2*j + k.
        vector = [0, 0, 0, 0]
        for (j, k), coeff in form.items():
            vector[2 * j + k] += coeff
        return tuple(vector)

    def map_c(form: Mapping[Tuple[int, int], int]) -> Tuple[int, ...]:
        # C basis bits are (r, q) = (k, i); local index 2*k + i.
        vector = [0, 0, 0, 0]
        for (i, k), coeff in form.items():
            vector[2 * k + i] += coeff
        return tuple(vector)

    return [
        (map_a(l_form), map_b(r_form), map_c(s_form))
        for l_form, r_form, s_form in zip(L, R, S)
    ]
