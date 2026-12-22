"""Exact observables for the qca-bench panel.

Three independent exact computations, all over a declared cyclotomic field:

1. **Heisenberg operator support (light cone).**  A local operator on one site
   is conjugated exactly through the declared layered circuit; the support of
   the result is the set of sites carrying a non-identity local factor.  Two
   local operator bases are declared: the Pauli basis (``d = 2``, orthogonal
   under the Hilbert-Schmidt inner product) and the canonical unit basis
   ``{I} u {E_ab : (a,b) != (d-1,d-1)}`` (any ``d``).  Sparse dictionary growth
   is capped by ``TERM_CAP``; a cap overflow is reported, never hidden.

2. **Clifford stabilizer data.**  For ``d = 2`` Clifford circuits the Pauli
   conjugation of each generator stays a single Pauli string (exact phase in
   ``Q(i)``).  From the generator matrix over GF(2) we read off the log2
   Schmidt rank ``s_P = |P| - dim L_P`` across each declared cut.

3. **State-vector entanglement and no-signaling.**  Exact Schmidt rank of the
   reshaped amplitude tensor, exact reduced density matrix, purity, and exact
   invariance of ``rho_A`` under unitaries acting only on the complement of
   ``A``.

No floating point is used.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Sequence, Tuple

from . import algebras as Al
from . import fields as Fd
from . import primitives as Pr

Element = Fd.Element
Key = Tuple[int, ...]

TERM_CAP = 20000


def prim_in_field(prim: dict, Ff: Fd.Field) -> dict:
    """Return ``prim`` with layer matrices in ``Ff`` (embedding when needed)."""
    if prim["field_index"] == Ff.index:
        return prim
    if Ff.index % prim["field_index"] != 0:
        raise ValueError(
            f"cannot embed {prim['id']} from Q(zeta_{prim['field_index']}) into {Ff.name}"
        )
    return Pr.embed_primitive(prim, Ff.index)


def lcm(a: int, b: int) -> int:
    x, y = a, b
    while y:
        x, y = y, x % y
    return a * b // x if x else 0


def op_field_index(prim) -> int:
    """Coefficient field for operators: the primitive field extended by i."""
    return lcm(prim["field_index"], 4)


def gf2_rank(rows: List[List[int]], ncols: int) -> int:
    m = [r[:] for r in rows]
    rank = 0
    for col in range(ncols):
        piv = -1
        for i in range(rank, len(m)):
            if m[i][col]:
                piv = i
                break
        if piv < 0:
            continue
        m[rank], m[piv] = m[piv], m[rank]
        for i in range(len(m)):
            if i != rank and m[i][col]:
                m[i] = [x ^ y for x, y in zip(m[i], m[rank])]
        rank += 1
    return rank


# ==========================================================================
# local operator bases
# ==========================================================================
def local_basis(Ff: Fd.Field, d: int, kind: str) -> List[List[List[Element]]]:
    if kind == "pauli":
        if d != 2:
            raise ValueError("Pauli basis requires d = 2")
        if Ff.index % 4 != 0:
            raise ValueError("Pauli basis requires a field containing i")
        i_el = Ff.zeta(Ff.index // 4)
        zero, one = Ff.zero(), Ff.one()
        X = [[zero, one], [one, zero]]
        Y = [[zero, Ff.neg(i_el)], [i_el, zero]]
        Z = [[one, zero], [zero, Ff.neg(one)]]
        return [Al.mat_identity(Ff, 2), X, Y, Z]
    if kind != "unit":
        raise ValueError(f"unknown local operator basis {kind!r}")
    basis = [Al.mat_identity(Ff, d)]
    for a in range(d):
        for b in range(d):
            if (a, b) == (d - 1, d - 1):
                continue
            M = Al.mat_zero(Ff, d, d)
            M[a][b] = Ff.one()
            basis.append(M)
    if len(basis) != d * d:
        raise AssertionError("unit basis must have d^2 elements")
    return basis


_EXPANSION_CACHE: Dict[Tuple[int, int, str, int], List[List[Element]]] = {}


def _expansion_inverse(Ff: Fd.Field, d: int, kind: str, k: int) -> List[List[Element]]:
    """Inverse of the (d^(2k) x d^(2k)) product-basis flattening matrix."""
    key = (Ff.index, d, kind, k)
    if key in _EXPANSION_CACHE:
        return _EXPANSION_CACHE[key]
    basis = local_basis(Ff, d, kind)
    nb = d * d
    dim = d ** (2 * k)
    cols = []
    for pattern in _patterns(nb, k):
        M = [[Ff.one()]]
        for idx in pattern:
            M = Pr.kron(Ff, M, basis[idx])
        cols.append(_flatten(Ff, M, d ** k))
    # solve via Gauss-Jordan: matrix rows = equations
    n = dim
    aug = [[cols[c][r] for c in range(n)] + [Ff.one() if r == c else Ff.zero() for c in range(n)] for r in range(n)]
    for c in range(n):
        piv = None
        for r in range(c, n):
            if not Ff.is_zero(aug[r][c]):
                piv = r
                break
        if piv is None:
            raise AssertionError("product basis is not a basis")
        aug[c], aug[piv] = aug[piv], aug[c]
        inv = Ff.inv(aug[c][c])
        aug[c] = [Ff.mul(v, inv) for v in aug[c]]
        for r in range(n):
            if r != c and not Ff.is_zero(aug[r][c]):
                fac = aug[r][c]
                aug[r] = [Ff.sub(v, Ff.mul(fac, w)) for v, w in zip(aug[r], aug[c])]
    inv_mat = [row[n:] for row in aug]
    _EXPANSION_CACHE[key] = inv_mat
    return inv_mat


def _patterns(nb: int, k: int) -> List[Tuple[int, ...]]:
    out: List[Tuple[int, ...]] = [()]
    for _ in range(k):
        out = [p + (j,) for p in out for j in range(nb)]
    return out


def _flatten(Ff: Fd.Field, M, n: int) -> List[Element]:
    return [M[i][j] for i in range(n) for j in range(n)]


def decompose_local(Ff: Fd.Field, M, d: int, kind: str) -> List[Element]:
    """Coefficients of a single-site operator in the declared local basis."""
    basis = local_basis(Ff, d, kind)
    if kind == "pauli":
        inv_d = Ff.inv(Ff.from_int(d))
        out = []
        for B in basis:
            # tr(B^dag M)/d
            tr = Ff.zero()
            for i in range(d):
                for j in range(d):
                    tr = Ff.add(tr, Ff.mul(Ff.conj(B[j][i]), M[j][i]))
            out.append(Ff.mul(tr, inv_d))
        return out
    # unit basis: coefficient of I is the (d-1,d-1) entry
    c0 = M[d - 1][d - 1]
    out = [c0]
    for a in range(d):
        for b in range(d):
            if (a, b) == (d - 1, d - 1):
                continue
            out.append(Ff.sub(M[a][b], c0 if a == b else Ff.zero()))
    return out


def local_index(Ff: Fd.Field, M, d: int, kind: str) -> int:
    """Index of the local basis element equal to M (for basis elements)."""
    coeffs = decompose_local(Ff, M, d, kind)
    one = Ff.one()
    for idx, c in enumerate(coeffs):
        if Ff.eq(c, one) and all(
            Ff.is_zero(v) for k, v in enumerate(coeffs) if k != idx
        ):
            return idx
    raise ValueError("operator is not a single local basis element")


# ==========================================================================
# sparse Heisenberg propagation
# ==========================================================================
def start_operator(Ff: Fd.Field, prim, shape, site: int, local_idx: int) -> Dict[Key, Element]:
    d = prim["local_dim"]
    n = Pr.n_sites(shape)
    key = tuple(local_idx if s == site else 0 for s in range(n))
    return {key: Ff.one()}


def conjugate_gate(Ff: Fd.Field, prim, op: Dict[Key, Element], sites: Sequence[int], G, kind: str, cap: int):
    """Conjugate every term by a gate G on ``sites`` (exact, with cap)."""
    d = prim["local_dim"]
    k = len(sites)
    nb = d * d
    inv_mat = _expansion_inverse(Ff, d, kind, k)
    basis = local_basis(Ff, d, kind)
    Gd = [[Ff.conj(G[j][i]) for j in range(len(G))] for i in range(len(G))]
    out: Dict[Key, Element] = {}
    cached: Dict[Tuple[int, ...], List[Tuple[Tuple[int, ...], Element]]] = {}
    for key, amp in op.items():
        pattern = tuple(key[s] for s in sites)
        if pattern not in cached:
            M = [[Ff.one()]]
            for idx in pattern:
                M = Pr.kron(Ff, M, basis[idx])
            M2 = Al.mat_mul(Ff, Al.mat_mul(Ff, G, M), Gd)
            flat = _flatten(Ff, M2, d ** k)
            coeffs = []
            for row in inv_mat:
                acc = Ff.zero()
                for v, w in zip(row, flat):
                    if not Ff.is_zero(v) and not Ff.is_zero(w):
                        acc = Ff.add(acc, Ff.mul(v, w))
                coeffs.append(acc)
            expanded = []
            for pos, pat in enumerate(_patterns(nb, k)):
                if not Ff.is_zero(coeffs[pos]):
                    expanded.append((pat, coeffs[pos]))
            cached[pattern] = expanded
        for pat, coef in cached[pattern]:
            new_key = list(key)
            for t, s in enumerate(sites):
                new_key[s] = pat[t]
            nk = tuple(new_key)
            term = Ff.mul(amp, coef)
            prev = out.get(nk)
            val = term if prev is None else Ff.add(prev, term)
            if Ff.is_zero(val):
                out.pop(nk, None)
            else:
                out[nk] = val
        if len(out) > cap:
            return out, True
    return out, False


def heisenberg_step(
    Ff: Fd.Field,
    prim,
    shape,
    op: Dict[Key, Element],
    kind: str,
    cap: int = TERM_CAP,
    forward: bool = False,
):
    """One full time step of exact conjugation for a circuit primitive.

    The Schrödinger step is the ordered gate sequence ``g_1, ..., g_N`` with
    ``U = g_N ... g_1``.  With ``forward=False`` this computes the Heisenberg
    picture map ``O -> U^dag O U`` (conjugate by ``g_N`` first, ``g_1`` last,
    i.e. traverse the sequence in reverse).  With ``forward=True`` it computes
    ``O -> U O U^dag`` (traverse in forward order), which is the map that
    carries stabilizers of the initial state to stabilizers of ``U|psi>``.
    """
    anomalies: List[dict] = Pr.shape_anomalies(shape, prim["cell"])
    prim = prim_in_field(prim, Ff)
    seq: List[Tuple[List[int], object]] = []
    for layer in prim["layers"]:
        if layer["kind"] == "stencil":
            A = layer["terms"][(0,) * prim["dim"]]
            ncell_axes = Pr.cells_per_axis(shape, prim["cell"])
            for cc in Pr.all_cells(ncell_axes):
                seq.append((Pr.cell_site_linear(shape, prim["cell"], cc), A))
        else:
            for origin in Pr.anchors_of(shape, prim["cell"]):
                for offsets, M in layer["gates"]:
                    sites = []
                    for off in offsets:
                        coords = [
                            (origin[a] + int(off[a])) % shape[a]
                            for a in range(prim["dim"])
                        ]
                        sites.append(Pr.site_linear(shape, coords))
                    if len(set(sites)) != len(sites):
                        anomalies.append(
                            {
                                "kind": "gate_wrap_collision",
                                "layer": layer["tag"],
                                "offsets": [list(o) for o in offsets],
                                "sites": sites,
                            }
                        )
                    seq.append((sites, M))
    cur = dict(op)
    exceeded = False
    for sites, M in (seq if forward else list(reversed(seq))):
        cur, ex = conjugate_gate(Ff, prim, cur, sites, M, kind, cap)
        exceeded = exceeded or ex
        if ex:
            return cur, True, anomalies
    return cur, exceeded, anomalies


def op_support(Ff: Fd.Field, prim, shape, op: Dict[Key, Element]) -> List[int]:
    """Sites carrying a non-identity local factor in at least one term."""
    supp = set()
    for key, amp in op.items():
        if Ff.is_zero(amp):
            continue
        for s, idx in enumerate(key):
            if idx != 0:
                supp.add(s)
    return sorted(supp)


# ==========================================================================
# state-vector entanglement quantities
# ==========================================================================

def digit_of_index(I: int, s: int, d: int) -> int:
    return (I // (d ** s)) % d


def schmidt_rank_across(Ff: Fd.Field, vec: Sequence[Element], d: int, sites_a: Sequence[int]) -> int:
    """Exact Schmidt rank of a state vector across a declared site subset."""
    n = 0
    while d ** n < len(vec):
        n += 1
    if d ** n != len(vec):
        raise ValueError("vector length is not a power of d")
    sites_b = [s for s in range(n) if s not in set(sites_a)]
    rows = []
    for ia in range(d ** len(sites_a)):
        row = []
        for ib in range(d ** len(sites_b)):
            idx = 0
            for pos, s in enumerate(sites_a):
                idx += digit_of_index(ia, pos, d) * (d ** s)
            for pos, s in enumerate(sites_b):
                idx += digit_of_index(ib, pos, d) * (d ** s)
            row.append(vec[idx])
        rows.append(row)
    return Al.mat_rank(Ff, rows)


def reduced_density_matrix(Ff: Fd.Field, vec: Sequence[Element], d: int, sites_a: Sequence[int]):
    """Exact rho_A with rho_A[x][y] = sum_b psi[x,b] conj(psi[y,b])."""
    n = 0
    while d ** n < len(vec):
        n += 1
    sites_b = [s for s in range(n) if s not in set(sites_a)]
    dim_a = d ** len(sites_a)
    dim_b = d ** len(sites_b)
    psi = [[None] * dim_b for _ in range(dim_a)]
    for ia in range(dim_a):
        for ib in range(dim_b):
            idx = 0
            for pos, s in enumerate(sites_a):
                idx += digit_of_index(ia, pos, d) * (d ** s)
            for pos, s in enumerate(sites_b):
                idx += digit_of_index(ib, pos, d) * (d ** s)
            psi[ia][ib] = vec[idx]
    rho = Al.mat_zero(Ff, dim_a, dim_a)
    for x in range(dim_a):
        for y in range(dim_a):
            acc = Ff.zero()
            for b in range(dim_b):
                acc = Ff.add(acc, Ff.mul(psi[x][b], Ff.conj(psi[y][b])))
            rho[x][y] = acc
    return rho


def mat_trace(Ff: Fd.Field, M) -> Element:
    acc = Ff.zero()
    for i in range(len(M)):
        acc = Ff.add(acc, M[i][i])
    return acc


def purity(Ff: Fd.Field, rho) -> Element:
    return mat_trace(Ff, Al.mat_mul(Ff, rho, rho))


def state_norm_sq(Ff: Fd.Field, vec: Sequence[Element]) -> Element:
    acc = Ff.zero()
    for v in vec:
        acc = Ff.add(acc, Ff.mul(v, Ff.conj(v)))
    return acc


# ==========================================================================
# Clifford stabilizer bookkeeping (d = 2)
# ==========================================================================
def pauli_vector(Ff: Fd.Field, prim, shape, key: Key):
    """(x_bits, z_bits, phase) of a single-term Pauli string in the Pauli basis.

    Basis order is [I, X, Y, Z] so index 1 -> X, 2 -> Y, 3 -> Z.
    """
    n = len(key)
    x = [0] * n
    z = [0] * n
    for s, idx in enumerate(key):
        if idx == 1:
            x[s] = 1
        elif idx == 2:
            x[s] = 1
            z[s] = 1
        elif idx == 3:
            z[s] = 1
        elif idx != 0:
            raise ValueError("not a Pauli basis index")
    return x, z


def stabilizer_generators(Ff: Fd.Field, prim, shape, t: int):
    """Propagate the N stabilizer generators of |0..0> for t steps.

    Returns (generators, all_single_term, cap_exceeded) where each generator is
    (x_bits, z_bits, phase) with phase in Q(i).
    """
    d = prim["local_dim"]
    if d != 2:
        raise ValueError("stabilizer bookkeeping requires d = 2")
    prim = prim_in_field(prim, Ff)
    n = Pr.n_sites(shape)
    gens = []
    single = True
    exceeded = False
    for site in range(n):
        op = start_operator(Ff, prim, shape, site, 3)  # Z on this site
        for _ in range(t):
            op, ex, _ = heisenberg_step(Ff, prim, shape, op, "pauli", forward=True)
            exceeded = exceeded or ex
            if ex:
                break
        if len(op) != 1:
            single = False
            gens.append(None)
            continue
        key, amp = next(iter(op.items()))
        x, z = pauli_vector(Ff, prim, shape, key)
        gens.append((x, z, amp))
    return gens, single, exceeded


def stabilizer_schmidt_log2(gens, sites_a: Sequence[int], n: int) -> int:
    """log2 Schmidt rank across A from the GF(2) stabilizer matrix."""
    rows = []
    for x, z, _amp in gens:
        rows.append(list(x) + list(z))
    # dim of L_P for P = A: stabilizers supported only inside A
    sites_b = [s for s in range(n) if s not in set(sites_a)]
    proj_b = [[row[s] for s in sites_b] + [row[n + s] for s in sites_b] for row in rows]
    dim_L_A = n - gf2_rank(proj_b, 2 * len(sites_b))
    return len(sites_a) - dim_L_A
