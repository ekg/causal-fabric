"""Exact sparse graph tensors and local linear maps.

Conventions follow seed.py and context.md:
- bits are 0/1; intended sums are XOR (GF(2)), while tensor amplitudes are
  exact elements of Q (and hence the integer/rational specialisation of C).
- a local party basis state is a tuple of (input_bit, output_bit) pairs.
- rule convention: y_i = (rule >> (4*x_{i-1} + 2*x_i + x_{i+1})) & 1.
- graph tensors are unnormalized sums with coefficient 1 per input x.
"""

from fractions import Fraction
from itertools import product
from typing import Dict, Hashable, Iterable, List, Sequence, Tuple

LocalState = Hashable
Tensor3 = Dict[Tuple[LocalState, LocalState, LocalState], Fraction]


def compute_rule_step(bits: Sequence[int], rule: int) -> Tuple[int, ...]:
    n = len(bits)
    out = []
    for i in range(n):
        l = bits[(i - 1) % n]
        c = bits[i]
        h = bits[(i + 1) % n]
        out.append((rule >> (4 * l + 2 * c + h)) & 1)
    return tuple(out)


def evolve_rule(bits: Sequence[int], rule: int, steps: int) -> Tuple[int, ...]:
    state = tuple(bits)
    for _ in range(steps):
        state = compute_rule_step(state, rule)
    return state


def rule_tensor_raw(n_cells: int, rule: int, steps: int = 1) -> Tensor3:
    """Unnormalized graph tensor on n_cells cells, keyed by local pairs (x_i,y_i)."""
    T: Tensor3 = {}
    for x in product((0, 1), repeat=n_cells):
        y = evolve_rule(x, rule, steps)
        key = tuple((x[i], y[i]) for i in range(n_cells))
        T[key] = T.get(key, Fraction(0)) + 1
    return T


def group_tensor(T_raw: Tensor3, group_size: int) -> Tensor3:
    """Group consecutive cells into three parties, each of size group_size.

    The raw key must have length 3*group_size.
    """
    T: Tensor3 = {}
    for key, val in T_raw.items():
        if len(key) != 3 * group_size:
            raise ValueError("raw tensor length does not match 3*group_size")
        if group_size == 1:
            k = (key[0], key[1], key[2])
        else:
            k = (
                tuple(key[0:group_size]),
                tuple(key[group_size:2 * group_size]),
                tuple(key[2 * group_size:3 * group_size]),
            )
        T[k] = T.get(k, Fraction(0)) + val
    return {k: v for k, v in T.items() if v != 0}


def rule_tensor(n_cells: int, rule: int, steps: int = 1, group_size: int = 1) -> Tensor3:
    if n_cells != 3 * group_size:
        raise ValueError("n_cells must equal 3*group_size")
    return group_tensor(rule_tensor_raw(n_cells, rule, steps), group_size)


def scalar_mul(T: Tensor3, c) -> Tensor3:
    c = Fraction(c)
    return {k: c * v for k, v in T.items() if c * v != 0}


def add_tensors(A: Tensor3, B: Tensor3) -> Tensor3:
    out = dict(A)
    for k, v in B.items():
        out[k] = out.get(k, Fraction(0)) + v
    return {k: v for k, v in out.items() if v != 0}


def tensor_product(A: Tensor3, B: Tensor3) -> Tensor3:
    """Grouped tensor product: local state is a pair (state_from_A, state_from_B)."""
    out: Tensor3 = {}
    for ka, va in A.items():
        for kb, vb in B.items():
            key = ((ka[0], kb[0]), (ka[1], kb[1]), (ka[2], kb[2]))
            out[key] = out.get(key, Fraction(0)) + va * vb
    return {k: v for k, v in out.items() if v != 0}


def apply_local_maps(T: Tensor3, maps: Sequence[Dict[LocalState, Dict[LocalState, Fraction]]]) -> Tensor3:
    """Apply one local linear map to each party.

    maps[p][old_state][new_state] = coefficient.  This is the tensor restriction
    map U = (A tensor B tensor C) T when maps are arbitrary local linear maps,
    and invertible local equivalence when each map is an invertible square map.
    """
    if len(maps) != 3:
        raise ValueError("expected three local maps")
    out: Tensor3 = {}
    for key, val in T.items():
        choices = []
        for p in range(3):
            m = maps[p].get(key[p], {})
            if not m:
                choices = []
                break
            choices.append([(new, Fraction(c)) for new, c in m.items() if c != 0])
        if not choices:
            continue
        for comb in product(*choices):
            nk = (comb[0][0], comb[1][0], comb[2][0])
            coeff = val
            for _, c in comb:
                coeff *= c
            if coeff != 0:
                out[nk] = out.get(nk, Fraction(0)) + coeff
    return {k: v for k, v in out.items() if v != 0}


def flattening_rows(T: Tensor3, party: int) -> Dict[LocalState, Dict[Tuple, Fraction]]:
    """Rows indexed by party basis state, columns by the other two party states."""
    if party not in (0, 1, 2):
        raise ValueError("party must be 0, 1, or 2")
    others = [p for p in range(3) if p != party]
    rows: Dict[LocalState, Dict[Tuple, Fraction]] = {}
    for key, val in T.items():
        row = rows.setdefault(key[party], {})
        col = (key[others[0]], key[others[1]])
        row[col] = row.get(col, Fraction(0)) + val
    return rows


def flattening_matrix(T: Tensor3, party: int) -> List[List[Fraction]]:
    rows = flattening_rows(T, party)
    row_keys = sorted(rows.keys(), key=repr)
    col_keys = sorted({c for r in rows.values() for c in r.keys()}, key=repr)
    cidx = {c: j for j, c in enumerate(col_keys)}
    M = [[Fraction(0)] * len(col_keys) for _ in row_keys]
    for i, rk in enumerate(row_keys):
        for col, v in rows[rk].items():
            M[i][cidx[col]] += v
    return M


def flattening_rank_q(T: Tensor3, party: int) -> int:
    from .exact_linear import rank_q

    return rank_q(flattening_matrix(T, party))


def cut_spectrum_data(T: Tensor3, party: int, n_cells_scaled: int):
    """Exact party-cut Gram data for a graph tensor normalized by 2^(-N/2).

    Returns dict with rank (number of nonzero rows; all rows considered),
    gram_scalar_sq (unnormalized row Gram diagonal squared), scalar_gram flag,
    and normalized_squared_singular_value if the Gram matrix is a nonzero scalar
    multiple of the identity (flat spectrum).  All arithmetic is exact Q.
    """
    rows = flattening_rows(T, party)
    row_keys = sorted(rows.keys(), key=repr)
    # Include zero rows?  They do not change rank or flat nonzero spectrum; but
    # check all local basis states appearing in the tensor support.
    gram: List[List[Fraction]] = []
    for ra in row_keys:
        row = []
        for rb in row_keys:
            rbmap = rows[rb]
            s = Fraction(0)
            small, big = (rows[ra], rbmap) if len(rows[ra]) <= len(rbmap) else (rbmap, rows[ra])
            for k, v in small.items():
                if k in big:
                    s += v * big[k]
            row.append(s)
        gram.append(row)
    if not row_keys:
        return {"rank": 0, "gram_scalar_sq": Fraction(0), "scalar_gram": True,
                "normalized_squared_singular_value": Fraction(0)}
    diag_val = gram[0][0]
    scalar_gram = all(
        gram[i][j] == (diag_val if i == j else 0)
        for i in range(len(row_keys)) for j in range(len(row_keys))
    )
    from .exact_linear import rank_q
    matrix_rows = []
    for rk in row_keys:
        matrix_rows.append([rows[rk].get(c, Fraction(0)) for c in
                            sorted({c for r in rows.values() for c in r.keys()}, key=repr)])
    result = {
        "rank": rank_q(matrix_rows),
        "gram_scalar_sq": diag_val,
        "scalar_gram": scalar_gram,
        "normalized_squared_singular_value": None,
    }
    if scalar_gram and diag_val != 0:
        # Normalized tensor is 2^(-N/2) T; Gram scales by 2^(-N).
        result["normalized_squared_singular_value"] = diag_val / (2 ** n_cells_scaled)
    return result
