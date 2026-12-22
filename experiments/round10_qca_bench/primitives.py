"""Declared panel machinery for the qca-bench lane: two declared model classes.

**Class A — single-particle shift-invariant walks** (declared
``implementation="walk"``).  Hilbert space ``C^{cells} ⊗ C^{b}`` with
``b = d^p``, ``p = prod(cell)``; one step is a block stencil

    (L psi)[c] = sum_delta A_delta psi[c + delta],   A_delta a b x b matrix

over the declared exact field.  For this class the Bloch symbol
``U(z) = sum_delta A_delta z^delta`` (``z_a = exp(i k_a)``, one variable per
lattice axis) is well defined, and the ring/torus operator is exactly the
block-circulant operator obtained from the symbol with periodic wrap.  This is
the class for which a Fourier/dispersion analysis is a theorem (exact
block-diagonalisation by the finite Fourier transform).

**Class B — many-body local-gate circuits** (declared
``implementation="circuit"``).  Hilbert space ``(C^d)^{⊗N}``; one step is an
ordered list of parallel layers of local gates on disjoint supports.  For this
class there is **no** ``d x d`` Bloch symbol (the dynamics is interacting /
non-quadratic); the exact objects reported are the dense ring unitary, exact
Heisenberg operator-support (light cone), exact Schmidt ranks and, for
Clifford circuits, exact stabilizer data.

Declared conventions shared by both classes: periodic boundary; exact
arithmetic ``Q`` (field index 1) or ``Q(zeta_m)`` (field index m); unit cell
``cell``; ``a = 1``, ``tau = 1``; dispersion convention ``lambda = exp(-i omega
tau)`` so exact ``omega`` is reported only where ``lambda`` is an exact root
of unity; structural light cone = ``t``-fold Minkowski sum of the step's
displacement support (proved by induction).

No floating point is used in this module.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Sequence, Tuple

from . import algebras as Al
from . import fields as Fd

Exp = Tuple[int, ...]
Mat = List[List[Fd.Element]]
Symbol = Dict[Exp, Mat]


def prod(xs: Sequence[int]) -> int:
    n = 1
    for x in xs:
        n *= int(x)
    return n


# ==========================================================================
# small matrix builders
# ==========================================================================
def mat(Ff: Fd.Field, rows: Sequence[Sequence]) -> Mat:
    out = []
    for row in rows:
        r = []
        for x in row:
            if isinstance(x, tuple):
                r.append(x)
            elif isinstance(x, (int, Fraction)):
                r.append(Ff.from_fraction(Fraction(x)))
            else:
                raise TypeError(f"unsupported matrix entry {x!r}")
        out.append(r)
    return out


def eye(Ff: Fd.Field, n: int) -> Mat:
    return Al.mat_identity(Ff, n)


def kron(Ff: Fd.Field, A: Mat, B: Mat) -> Mat:
    n, m = len(A), len(A[0])
    k, l = len(B), len(B[0])
    out = Al.mat_zero(Ff, n * k, m * l)
    for i in range(n):
        for j in range(m):
            for a in range(k):
                for b in range(l):
                    out[i * k + a][j * l + b] = Ff.mul(A[i][j], B[a][b])
    return out


def diag_mat(Ff: Fd.Field, entries: Sequence) -> Mat:
    out = Al.mat_zero(Ff, len(entries), len(entries))
    for i, v in enumerate(entries):
        out[i][i] = v if isinstance(v, tuple) else Ff.from_fraction(Fraction(v))
    return out


def proj_states(Ff: Fd.Field, d: int, states: Sequence[int]) -> Mat:
    out = Al.mat_zero(Ff, d, d)
    for s in states:
        out[s][s] = Ff.one()
    return out


def cnot_mat(Ff: Fd.Field, d: int = 2) -> Mat:
    """Two-qudit CNOT |a>|b> -> |a>|b + a>, control = first site."""
    out = Al.mat_zero(Ff, d * d, d * d)
    for a in range(d):
        for b in range(d):
            out[a * d + ((b + a) % d)][a * d + b] = Ff.one()
    return out


def swap_mat(Ff: Fd.Field, d: int = 2) -> Mat:
    out = Al.mat_zero(Ff, d * d, d * d)
    for a in range(d):
        for b in range(d):
            out[b * d + a][a * d + b] = Ff.one()
    return out


def hadamard2(Ff: Fd.Field) -> Mat:
    """(1/sqrt2)[[1,1],[1,-1]]; requires sqrt2 in the declared field."""
    if Ff.index % 8 != 0:
        raise ValueError("Hadamard coin requires a field containing sqrt2")
    z = Ff.zeta(Ff.index // 8)  # zeta_8 lies in Q(zeta_index) for 8 | index
    sqrt2 = Ff.add(z, Ff.conj(z))
    inv = Ff.inv(sqrt2)
    return mat(Ff, [[inv, inv], [inv, Ff.neg(inv)]])


def rational_orth2(Ff: Fd.Field) -> Mat:
    """(1/5)[[3,4],[4,-3]]: exact rational orthogonal coin (det = -1)."""
    return mat(Ff, [[Fraction(3, 5), Fraction(4, 5)], [Fraction(4, 5), Fraction(-3, 5)]])


def rational_rot2(Ff: Fd.Field) -> Mat:
    """(1/5)[[3,-4],[4,3]]: exact rational rotation coin (det = +1)."""
    return mat(Ff, [[Fraction(3, 5), Fraction(-4, 5)], [Fraction(4, 5), Fraction(3, 5)]])


def hadamard4(Ff: Fd.Field) -> Mat:
    """Hadamard of order 4: (1/2)*[[1,1,1,1],[1,-1,1,-1],[1,1,-1,-1],[1,-1,-1,1]]."""
    h = Fraction(1, 2)
    rows = [
        [h, h, h, h],
        [h, -h, h, -h],
        [h, h, -h, -h],
        [h, -h, -h, h],
    ]
    return mat(Ff, rows)


def rational_entangler4(Ff: Fd.Field) -> Mat:
    """Exact rational orthogonal entangling 4x4 gate, non-Clifford.

    In the two-site basis (|00>,|01>,|10>,|11>) it rotates the {|00>,|11>} and
    {|01>,|10>} planes by the rational orthogonal coin, so
    ``|00> -> (3/5)|00> + (4/5)|11>`` is entangled.  Non-Clifford witness: its
    entries are in {3/5, 4/5} whose squared moduli {9/25, 16/25} are not dyadic,
    while every two-qubit Clifford matrix has entries in Z[i, 1/sqrt2] with
    dyadic squared moduli.
    """
    a, b = Fraction(3, 5), Fraction(4, 5)
    rows = [
        [a, 0, 0, b],
        [0, a, -b, 0],
        [0, b, a, 0],
        [b, 0, 0, -a],
    ]
    return mat(Ff, rows)


def rational_orth3(Ff: Fd.Field) -> Mat:
    """[[1,0,0],[0,3/5,4/5],[0,4/5,-3/5]]: exact rational orthogonal 3x3."""
    rows = [
        [1, 0, 0],
        [0, Fraction(3, 5), Fraction(4, 5)],
        [0, Fraction(4, 5), Fraction(-3, 5)],
    ]
    return mat(Ff, rows)


def cell_gate(Ff: Fd.Field, G: Mat, pos: int, cell_sites: int = 2) -> Mat:
    """Apply a d x d gate G on site ``pos`` of a ``cell_sites``-site unit cell.

    Cell local index convention matches ``kron`` and ``_apply_local_matrix``:
    the first site of the cell is the most significant base-d digit.
    """
    d = len(G)
    b = d ** cell_sites
    out = Al.mat_zero(Ff, b, b)
    pw = d ** (cell_sites - 1 - pos)
    for u in range(b):
        dig = (u // pw) % d
        base = u - dig * pw
        for dig2 in range(d):
            val = G[dig2][dig]
            if not Ff.is_zero(val):
                out[base + dig2 * pw][u] = val
    return out


# ==========================================================================
# layer / primitive constructors
# ==========================================================================
def stencil_layer(tag: str, terms: Dict[Exp, Mat]) -> dict:
    return {"kind": "stencil", "tag": tag, "terms": dict(terms)}


def gates_layer(tag: str, gates: Sequence[Tuple[Sequence[Sequence[int]], Mat]]) -> dict:
    """Parallel local-gate layer.

    ``gates`` is a sequence of ``(offsets, M)`` with ``offsets`` a sequence of
    per-site offset tuples and ``M`` the ``d**k x d**k`` gate matrix for those
    ``k`` sites in the listed order.
    """
    return {
        "kind": "gates",
        "tag": tag,
        "gates": [
            (tuple(tuple(int(c) for c in off) for off in offs), M) for offs, M in gates
        ],
    }


def primitive(
    pid: str,
    implementation: str,
    dim: int,
    local_dim: int,
    field_index: int,
    cell: Sequence[int],
    layers: Sequence[dict],
    shapes: Sequence[Sequence[int]],
    cls: str,
    t_max: int,
    description: str,
    op_basis: str = "pauli",
    anomaly_shapes: Sequence[Sequence[int]] = (),
    initial_state: dict | None = None,
) -> dict:
    if implementation not in ("walk", "circuit"):
        raise ValueError("implementation must be 'walk' or 'circuit'")
    return {
        "id": pid,
        "implementation": implementation,
        "dim": dim,
        "local_dim": local_dim,
        "field_index": field_index,
        "cell": tuple(int(c) for c in cell),
        "layers": list(layers),
        "shapes": [tuple(int(x) for x in s) for s in shapes],
        "anomaly_shapes": [tuple(int(x) for x in s) for s in anomaly_shapes],
        "class": cls,
        "op_basis": op_basis,
        "t_max": int(t_max),
        "description": description,
        "initial_state": initial_state or {"kind": "computational"},
    }


# ==========================================================================
# geometry helpers
# ==========================================================================
def n_sites(shape: Sequence[int]) -> int:
    return prod(shape)


def cells_per_axis(shape: Sequence[int], cell: Sequence[int]) -> Tuple[int, ...]:
    return tuple(int(s) // int(c) for s, c in zip(shape, cell))


def cell_ok(shape: Sequence[int], cell: Sequence[int]) -> bool:
    return all(int(s) % int(c) == 0 for s, c in zip(shape, cell))


def site_linear(shape: Sequence[int], coords: Sequence[int]) -> int:
    idx = 0
    for x, n in zip(coords, shape):
        idx = idx * int(n) + int(x)
    return idx


def site_coords(shape: Sequence[int], linear: int) -> Tuple[int, ...]:
    coords = [0] * len(shape)
    for a in range(len(shape) - 1, -1, -1):
        coords[a] = linear % int(shape[a])
        linear //= int(shape[a])
    return tuple(coords)


def all_cells(ncell_axes: Sequence[int]) -> List[Tuple[int, ...]]:
    cells: List[Tuple[int, ...]] = [()]
    for n in ncell_axes:
        cells = [c + (i,) for c in cells for i in range(n)]
    return cells


def cell_linear(ncell_axes: Sequence[int], coords: Sequence[int]) -> int:
    idx = 0
    for x, n in zip(coords, ncell_axes):
        idx = idx * n + int(x)
    return idx


def shape_anomalies(shape: Sequence[int], cell: Sequence[int]) -> List[dict]:
    """Declared anomaly: the unit cell does not tile this shape."""
    if cell_ok(shape, cell):
        return []
    return [
        {
            "kind": "shape_not_divisible_by_cell",
            "shape": [int(x) for x in shape],
            "cell": [int(x) for x in cell],
            "note": "naive wrap extension applies the pattern at every site along axis 0",
        }
    ]


def anchors_of(shape: Sequence[int], cell: Sequence[int]) -> List[Tuple[int, ...]]:
    """Site-space origins of the translated gate pattern.

    When ``cell`` divides ``shape`` these are the cell origins; otherwise the
    naive wrap extension applies the pattern at every site along axis 0
    (declared anomaly, recorded by the caller).
    """
    if cell_ok(shape, cell):
        return [
            tuple(cc[a] * int(cell[a]) for a in range(len(shape)))
            for cc in all_cells(cells_per_axis(shape, cell))
        ]
    return [tuple(j if a == 0 else 0 for a in range(len(shape))) for j in range(int(shape[0]))]


def cell_site_linear(shape: Sequence[int], cell: Sequence[int], cc: Sequence[int]) -> List[int]:
    """Site linear indices of one unit cell in cell-configuration digit order."""
    dim = len(shape)
    px = prod(cell)
    out = []
    for u in range(px):
        digs = [0] * dim
        rem = u
        for a in range(dim - 1, -1, -1):
            digs[a] = rem % int(cell[a])
            rem //= int(cell[a])
        coords = [int(cc[a]) * int(cell[a]) + digs[a] for a in range(dim)]
        out.append(site_linear(shape, coords))
    return out



# ==========================================================================
# class A: single-particle walk evolution
# ==========================================================================
def walk_dim(prim, shape) -> int:
    ncell = prod(cells_per_axis(shape, prim["cell"]))
    b = prim["local_dim"] ** prod(prim["cell"])
    return ncell * b


def walk_apply_step(Ff, prim, shape, vec) -> List[Fd.Element]:
    d = prim["local_dim"]
    cell = prim["cell"]
    dim = prim["dim"]
    ncell_axes = cells_per_axis(shape, cell)
    ncell = prod(ncell_axes)
    b = d ** prod(cell)
    cells = all_cells(ncell_axes)
    cur = list(vec)
    for layer in prim["layers"]:
        if layer["kind"] != "stencil":
            raise ValueError("walk primitives support only stencil layers")
        out = [Ff.zero()] * (ncell * b)
        for ci, cc in enumerate(cells):
            for delta, A in layer["terms"].items():
                dcc = tuple((cc[a] + delta[a]) % ncell_axes[a] for a in range(dim))
                c2 = cell_linear(ncell_axes, dcc)
                for u_out in range(b):
                    acc = None
                    for u_in in range(b):
                        a = A[u_out][u_in]
                        if Ff.is_zero(a):
                            continue
                        term = Ff.mul(a, cur[c2 * b + u_in])
                        acc = term if acc is None else Ff.add(acc, term)
                    if acc is None:
                        continue
                    I = ci * b + u_out
                    out[I] = Ff.add(out[I], acc)
        cur = out
    return cur


def walk_delta_state(Ff, prim, shape, cell_coords: Sequence[int], config: int) -> List[Fd.Element]:
    """Delta state at one cell in one cell configuration."""
    ncell_axes = cells_per_axis(shape, prim["cell"])
    b = prim["local_dim"] ** prod(prim["cell"])
    ncell = prod(ncell_axes)
    vec = [Ff.zero()] * (ncell * b)
    ci = cell_linear(ncell_axes, cell_coords)
    vec[ci * b + config] = Ff.one()
    return vec


def walk_support_sites(Ff, prim, shape, vec) -> List[List[int]]:
    """Cell coordinates with nonzero amplitude, grouped by cell config support.

    Returns one sorted list of cell coordinates per internal configuration, and
    the union is returned by ``walk_support_union``.
    """
    ncell_axes = cells_per_axis(shape, prim["cell"])
    b = prim["local_dim"] ** prod(prim["cell"])
    cells = all_cells(ncell_axes)
    out = []
    for u in range(b):
        supp = []
        for ci, cc in enumerate(cells):
            if not Ff.is_zero(vec[ci * b + u]):
                supp.append(list(cc))
        out.append(supp)
    return out


def walk_ring_unitary(Ff, prim, shape) -> Mat:
    """Exact dense ring/torus unitary of a walk (dimension ncell*b)."""
    D = walk_dim(prim, shape)
    cols = []
    for i in range(D):
        vec = [Ff.zero()] * D
        vec[i] = Ff.one()
        cols.append(walk_apply_step(Ff, prim, shape, vec))
    return [[cols[j][i] for j in range(D)] for i in range(D)]


# ==========================================================================
# symbol of a walk step (exact Laurent-polynomial matrix)
# ==========================================================================
def sym_identity(Ff, b: int, dim: int) -> Symbol:
    return {(0,) * dim: eye(Ff, b)}


def sym_mul(Ff, A: Symbol, B: Symbol) -> Symbol:
    b = len(next(iter(A.values())))
    out: Symbol = {}
    for ea, Ma in A.items():
        for eb, Mb in B.items():
            e = tuple(x + y for x, y in zip(ea, eb))
            prod_mat = Al.mat_mul(Ff, Ma, Mb)
            if e in out:
                out[e] = Al.mat_add(Ff, out[e], prod_mat)
            else:
                out[e] = prod_mat
    return {
        e: M
        for e, M in out.items()
        if any(not Ff.is_zero(M[i][j]) for i in range(b) for j in range(b))
    }


def sym_eval(Ff, sym: Symbol, zs: Sequence[Fd.Element]) -> Mat:
    b = len(next(iter(sym.values())))
    acc = Al.mat_zero(Ff, b, b)
    for e, M in sym.items():
        coef = Ff.one()
        for ea, za in zip(e, zs):
            if ea:
                coef = Ff.mul(coef, Ff.pow(za, ea))
        if Ff.is_zero(coef):
            continue
        for i in range(b):
            for j in range(b):
                if not Ff.is_zero(M[i][j]):
                    acc[i][j] = Ff.add(acc[i][j], Ff.mul(coef, M[i][j]))
    return acc



def step_symbol(Ff, prim) -> Symbol:
    """Symbol of one walk step: ordered product of the layer symbols."""
    if prim["implementation"] != "walk":
        raise ValueError("no Bloch symbol for circuit primitives")
    dim = prim["dim"]
    b = prim["local_dim"] ** prod(prim["cell"])
    acc = sym_identity(Ff, b, dim)
    for layer in prim["layers"]:
        if layer["kind"] != "stencil":
            raise ValueError("walk primitives support only stencil layers")
        acc = sym_mul(Ff, layer["terms"], acc)
    return acc


def symbol_displacement_range(prim, sym: Symbol) -> Tuple[Tuple[int, int], ...]:
    """Per-axis (min, max) site displacement over the symbol's exponent support."""
    p = prod(prim["cell"])
    out = []
    for a in range(prim["dim"]):
        lo = min(e[a] for e in sym) * p
        hi = max(e[a] for e in sym) * p
        out.append((lo, hi))
    return tuple(out)


def structural_cone(prim, sym: Symbol, t: int) -> Tuple[Tuple[int, int], ...]:
    """Proved light-cone hull after t steps, per axis.

    Convention: with ``(L psi)[c] = sum_delta A_delta psi[c + delta]`` an
    amplitude moves from index ``c + delta`` to index ``c``, so the index
    displacement hull after ``t`` steps is ``[-hi * t, -lo * t]`` where
    ``[lo, hi]`` is the symbol exponent range in sites.  Proved by induction on
    ``t`` (the support of ``L^t psi`` from a delta state is contained in the
    ``t``-fold Minkowski sum of the negated exponent support).
    """
    rng = symbol_displacement_range(prim, sym)
    return tuple((-hi * t, -lo * t) for lo, hi in rng)


# ==========================================================================
# class B: many-body circuit evolution
# ==========================================================================
def circuit_dim(prim, shape) -> int:
    return prim["local_dim"] ** n_sites(shape)


def _circuit_stencil_layer(Ff, prim, layer, shape, vec):
    """On-site (delta = 0) cell-block layer applied to a many-body state."""
    d = prim["local_dim"]
    cell = prim["cell"]
    for cc in layer["terms"]:
        if tuple(cc) != (0,) * prim["dim"]:
            raise ValueError("circuit stencil layers must be on-site (delta = 0)")
    A = layer["terms"][(0,) * prim["dim"]]
    ncell_axes = cells_per_axis(shape, cell)
    cur = list(vec)
    for cc in all_cells(ncell_axes):
        sites = cell_site_linear(shape, cell, cc)
        cur = _apply_local_matrix(Ff, cur, d, sites, A)
    return cur


def _circuit_gates_layer(Ff, prim, layer, shape, vec, anomalies):
    d = prim["local_dim"]
    cell = prim["cell"]
    dim = prim["dim"]
    for origin in anchors_of(shape, cell):
        for offsets, M in layer["gates"]:
            sites = []
            for off in offsets:
                coords = [(origin[a] + int(off[a])) % shape[a] for a in range(dim)]
                sites.append(site_linear(shape, coords))
            if len(set(sites)) != len(sites):
                anomalies.append(
                    {
                        "kind": "gate_wrap_collision",
                        "layer": layer["tag"],
                        "origin": list(origin),
                        "offsets": [list(o) for o in offsets],
                        "sites": sites,
                    }
                )
            vec = _apply_local_matrix(Ff, vec, d, sites, M)
    return vec


def _apply_local_matrix(Ff, vec, d, sites, M):
    """Apply a k-site gate to a many-body state vector.

    Convention: the gate matrix acts on the k-site local index
    ``loc = sum_t digit_{sites[t]} * d^{k-1-t}`` (first listed site most
    significant), i.e. the same convention as ``kron``.
    """
    k = len(sites)
    blk = d ** k
    D = len(vec)
    out = list(vec)
    powers = [d ** s for s in sites]
    groups: Dict[int, List[Tuple[int, int]]] = {}
    for I in range(D):
        env = I
        loc = 0
        for t, p in enumerate(powers):
            dg = (I // p) % d
            loc += dg * (d ** (k - 1 - t))
            env -= dg * p
        groups.setdefault(env, []).append((loc, I))
    for env, items in groups.items():
        by_loc = {loc: I for loc, I in items}
        for loc_out in range(blk):
            acc = None
            for loc_in in range(blk):
                a = M[loc_out][loc_in]
                if Ff.is_zero(a):
                    continue
                I_in = by_loc.get(loc_in)
                if I_in is None:
                    continue
                term = Ff.mul(a, vec[I_in])
                acc = term if acc is None else Ff.add(acc, term)
            I_out = by_loc.get(loc_out)
            if I_out is None or acc is None:
                continue
            out[I_out] = acc
    return out


def circuit_apply_step(Ff, prim, shape, vec, anomalies=None):
    anomalies = anomalies if anomalies is not None else []
    if not anomalies:
        anomalies.extend(shape_anomalies(shape, prim["cell"]))
    cur = list(vec)
    for layer in prim["layers"]:
        if layer["kind"] == "stencil":
            cur = _circuit_stencil_layer(Ff, prim, layer, shape, cur)
        else:
            cur = _circuit_gates_layer(Ff, prim, layer, shape, cur, anomalies)
    return cur


def circuit_basis_state(Ff, prim, shape, digits: Sequence[int]) -> List[Fd.Element]:
    d = prim["local_dim"]
    D = circuit_dim(prim, shape)
    vec = [Ff.zero()] * D
    I = 0
    for s, dg in enumerate(digits):
        I += int(dg) * (d ** s)
    vec[I] = Ff.one()
    return vec


def circuit_ring_unitary(Ff, prim, shape) -> Tuple[Mat, List[dict]]:
    """Exact dense many-body ring unitary by applying the step to basis states."""
    D = circuit_dim(prim, shape)
    anomalies: List[dict] = shape_anomalies(shape, prim["cell"])
    cols = []
    for i in range(D):
        vec = [Ff.zero()] * D
        vec[i] = Ff.one()
        cols.append(circuit_apply_step(Ff, prim, shape, vec, anomalies))
    return [[cols[j][i] for j in range(D)] for i in range(D)], anomalies


def embed_primitive(prim: dict, target_index: int) -> dict:
    """Copy of ``prim`` with every layer matrix embedded into Q(zeta_target)."""
    src = Fd.field(prim["field_index"])
    dst = Fd.field(target_index)
    layers = []
    for layer in prim["layers"]:
        _check_layer_field(layer, src)
        if layer["kind"] == "stencil":
            terms = {
                e: [[Fd.embed_element(x, src, dst) for x in row] for row in M]
                for e, M in layer["terms"].items()
            }
            layers.append({"kind": "stencil", "tag": layer["tag"], "terms": terms})
        else:
            gates = [
                (offs, [[Fd.embed_element(x, src, dst) for x in row] for row in M])
                for offs, M in layer["gates"]
            ]
            layers.append({"kind": "gates", "tag": layer["tag"], "gates": gates})
    out = dict(prim)
    out["field_index"] = target_index
    out["layers"] = layers
    return out


def _check_layer_field(layer: dict, src: Fd.Field) -> None:
    """Declared requirement: every layer matrix is an element of the primitive field."""
    mats = []
    if layer["kind"] == "stencil":
        mats = [M for M in layer["terms"].values()]
    else:
        mats = [M for _offs, M in layer["gates"]]
    for M in mats:
        for row in M:
            for x in row:
                if not isinstance(x, tuple) or len(x) != src.deg:
                    raise ValueError(
                        "layer matrix entry is not an element of the declared primitive field"
                    )
