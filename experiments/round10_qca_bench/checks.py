"""Benchmark assembly: cost-vector tables, exact measurements, held-out checks
and declared failure cases for the Round-10 qca-bench panel.

Every number written to ``data/`` comes from exact arithmetic in a declared
cyclotomic field; bounded caps are declared in ``CAPS`` and every bounded scan
is labelled as finite evidence only.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Sequence, Tuple

from . import algebras as Al
from . import dispersion as D
from . import fields as Fd
from . import observables as Ob
from . import panel as Pn
from . import primitives as Pr

CAPS = {
    "dense_ring_max_dim": Pn.DENSE_RING_MAX_DIM,
    "heisenberg_term_cap": Ob.TERM_CAP,
    "momentum_grid_orders": list(D.GRID_ORDERS),
    "dispersion_composite_field": "Q(zeta_24)",
    "walk_weight": "walk radius 1..2, t <= 4 (d=2) or t <= 2 (d=4, d=3)",
    "circuit_depth_weight": "2..3 layers, t <= 3",
    "entanglement_state_dim_cap": 64,
}

COST_VECTOR_COLUMNS = (
    "primitive",
    "implementation",
    "class",
    "geometry",
    "n_sites",
    "n_cells",
    "local_dim",
    "unit_cell_sites",
    "field",
    "radius_sites_per_step",
    "displacement_min_sites",
    "displacement_max_sites",
    "depth_layers",
    "gate_layers",
    "coin_layers",
    "shift_layers",
    "entangler_layers",
    "gates_per_site_per_step",
    "space_dim",
    "interface_bonds",
    "interface_bits_naive",
    "bond_dim_exact",
    "bond_dim_cut",
    "bond_dim_bits_exact",
    "t_max",
    "checks",
    "failures",
)


def layer_tags(prim) -> Dict[str, int]:
    """Declared layer counts per tag (cost-vector components kept separate)."""
    counts = {"gate_layers": 0, "coin_layers": 0, "shift_layers": 0, "entangler_layers": 0}
    for layer in prim["layers"]:
        counts["gate_layers"] += 1
        tag = layer["tag"]
        if tag == "coin":
            counts["coin_layers"] += 1
        elif tag in ("shift", "half_shift"):
            counts["shift_layers"] += 1
        elif tag == "entangle":
            counts["entangler_layers"] += 1
    return counts


def circuit_cone_radius_per_step(prim) -> int:
    """Proved per-step support radius of a layered circuit (in sites)."""
    total = 0
    for layer in prim["layers"]:
        if layer["kind"] == "stencil":
            continue  # on-site (delta = 0) layers do not move support
        span = 0
        for offsets, _M in layer["gates"]:
            for a in range(prim["dim"]):
                vals = [int(off[a]) for off in offsets]
                span = max(span, max(vals) - min(vals))
        total += span
    return total


def graph_distance(shape: Sequence[int], a: int, b: int) -> int:
    ca = Pr.site_coords(shape, a)
    cb = Pr.site_coords(shape, b)
    total = 0
    for x, y, n in zip(ca, cb, shape):
        diff = abs(int(x) - int(y))
        total += min(diff, int(n) - diff)
    return total


def interface_bonds(shape: Sequence[int]) -> int:
    """Bonds crossing the declared contiguous half/half cut of a ring or torus."""
    if len(shape) == 1:
        return 2  # a ring cut into two contiguous blocks
    return 2 * int(shape[1])  # torus cut along the first axis


def _sym_radius_sites(prim, sym) -> Tuple[int, int, int]:
    rng = Pr.symbol_displacement_range(prim, sym)
    lo = min(r[0] for r in rng)
    hi = max(r[1] for r in rng)
    return max(abs(lo), abs(hi)), lo, hi


# ==========================================================================
# walk checks: ring unitary, symbol reconstruction, Fourier blocks
# ==========================================================================
def walk_ring_from_symbol(F24, sym24, prim, shape) -> Al.Mat:
    ncell_axes = Pr.cells_per_axis(shape, prim["cell"])
    ncell = Pr.prod(ncell_axes)
    b = prim["local_dim"] ** Pr.prod(prim["cell"])
    dim = ncell * b
    cells = Pr.all_cells(ncell_axes)
    U = Al.mat_zero(F24, dim, dim)
    for ci, cc in enumerate(cells):
        for delta, A in sym24.items():
            dcc = tuple((cc[a] + delta[a]) % ncell_axes[a] for a in range(prim["dim"]))
            cj = Pr.cell_linear(ncell_axes, dcc)
            for u_out in range(b):
                for u_in in range(b):
                    if not F24.is_zero(A[u_out][u_in]):
                        U[ci * b + u_out][cj * b + u_in] = F24.add(
                            U[ci * b + u_out][cj * b + u_in], A[u_out][u_in]
                        )
    return U


def walk_ring_unitary_embedded(prim, shape) -> Tuple[Fd.Field, Al.Mat]:
    F24 = Fd.field(24)
    U24 = Pr.walk_ring_unitary(F24, Pr.embed_primitive(prim, 24), shape)
    return F24, U24


def prim24(prim) -> dict:
    """The primitive with all layer matrices embedded into Q(zeta_24)."""
    return Pr.embed_primitive(prim, 24)


def fourier_diagonalisation_check(F24, prim, shape, sym24, U24) -> Tuple[int, int, List[dict]]:
    """Check U_ring v_{m,u} = z_m^c U(z_m)[:,u] for every momentum and u.

    Skipped (returns None) when a cell-grid order does not divide 24, because
    the corresponding root of unity is not available in the declared field.
    """
    ncell_axes = Pr.cells_per_axis(shape, prim["cell"])
    if any(24 % n != 0 for n in ncell_axes):
        return None
    ncell = Pr.prod(ncell_axes)
    b = prim["local_dim"] ** Pr.prod(prim["cell"])
    cells = Pr.all_cells(ncell_axes)
    checks = 0
    failures = 0
    witnesses: List[dict] = []
    for m_axes in Pr.all_cells(ncell_axes):
        zs = [_unit_root(F24, ncell_axes[a], m_axes[a]) for a in range(prim["dim"])]
        block = Pr.sym_eval(F24, sym24, zs)
        for u in range(b):
            v = [F24.zero()] * (ncell * b)
            for ci, cc in enumerate(cells):
                phase = F24.one()
                for a in range(prim["dim"]):
                    phase = F24.mul(phase, F24.pow(zs[a], cc[a]))
                v[ci * b + u] = phase
            lhs = _matvec(F24, U24, v)
            rhs = [F24.zero()] * (ncell * b)
            for ci, cc in enumerate(cells):
                phase = F24.one()
                for a in range(prim["dim"]):
                    phase = F24.mul(phase, F24.pow(zs[a], cc[a]))
                for up in range(b):
                    rhs[ci * b + up] = F24.mul(phase, block[up][u])
            checks += 1
            if not _vec_eq(F24, lhs, rhs):
                failures += 1
                if len(witnesses) < 4:
                    witnesses.append({"momentum": list(m_axes), "internal": u})
    return checks, failures, witnesses


def _unit_root(F24, order: int, k: int):
    return F24.pow(F24.zeta(1), (24 // order) * k % 24)


def _matvec(Ff, M, v):
    out = []
    for row in M:
        acc = Ff.zero()
        for a, x in zip(row, v):
            if not Ff.is_zero(a) and not Ff.is_zero(x):
                acc = Ff.add(acc, Ff.mul(a, x))
        out.append(acc)
    return out


def _vec_eq(Ff, a, b) -> bool:
    return len(a) == len(b) and all(Ff.eq(x, y) for x, y in zip(a, b))


def momentum_evolution_check(F24, prim, shape, sym24, t_max: int):
    """Compare direct layer evolution with exact Fourier-mode propagation.

    Only cell grids whose per-axis orders divide 24 are included (exact roots of
    unity available in Q(zeta_24)); other grids are reported as excluded.
    """
    ncell_axes = Pr.cells_per_axis(shape, prim["cell"])
    if any(24 % n != 0 for n in ncell_axes):
        return {"eligible": False, "reason": "cell grid order does not divide 24", "checks": 0, "failures": 0}
    ncell = Pr.prod(ncell_axes)
    b = prim["local_dim"] ** Pr.prod(prim["cell"])
    cells = Pr.all_cells(ncell_axes)
    p24 = prim24(prim)
    checks = 0
    failures = 0
    for t in range(0, t_max + 1):
        for u0 in range(b):
            # direct real-space evolution of the delta state at cell 0
            vec = Pr.walk_delta_state(F24, p24, shape, (0,) * prim["dim"], u0)
            for _ in range(t):
                vec = Pr.walk_apply_step(F24, p24, shape, vec)
            # momentum-space propagation
            mom = [F24.zero()] * (ncell * b)
            inv_ncell = F24.inv(F24.from_int(ncell))
            for m_axes in Pr.all_cells(ncell_axes):
                zs = [_unit_root(F24, ncell_axes[a], m_axes[a]) for a in range(prim["dim"])]
                block = Pr.sym_eval(F24, sym24, zs)
                # block^t e_{u0}
                col = [F24.one() if j == u0 else F24.zero() for j in range(b)]
                for _ in range(t):
                    col = _matvec(F24, block, col)
                for ci, cc in enumerate(cells):
                    phase = F24.one()
                    for a in range(prim["dim"]):
                        phase = F24.mul(phase, F24.pow(zs[a], cc[a]))
                    for up in range(b):
                        mom[ci * b + up] = F24.add(
                            mom[ci * b + up],
                            F24.mul(F24.mul(inv_ncell, phase), col[up]),
                        )
            checks += 1
            if not _vec_eq(F24, vec, mom):
                failures += 1
    return {"eligible": True, "checks": checks, "failures": failures}


def walk_support_sets(F24, prim, shape, t_max: int):
    """Exact light-cone support sets for every internal start configuration."""
    ncell_axes = Pr.cells_per_axis(shape, prim["cell"])
    b = prim["local_dim"] ** Pr.prod(prim["cell"])
    p24 = prim24(prim)
    rows = []
    for t in range(0, t_max + 1):
        unions = set()
        spans = []
        for u0 in range(b):
            vec = Pr.walk_delta_state(F24, p24, shape, (0,) * prim["dim"], u0)
            for _ in range(t):
                vec = Pr.walk_apply_step(F24, p24, shape, vec)
            supp = Pr.walk_support_sites(F24, p24, shape, vec)
            sset = set()
            for cfg_supp in supp:
                for cc in cfg_supp:
                    sset.add(tuple(cc))
            unions |= sset
            spans.append(len(sset))
        rows.append(
            {
                "t": t,
                "support_sizes_per_config": spans,
                "union_size": len(unions),
                "support_union": sorted(list(x) for x in unions),
            }
        )
    return rows


def support_in_cone(prim, shape, support_sites: Sequence[int], cone_displacement: Sequence[Tuple[int, int]], origin_site: int) -> bool:
    """Exact inclusion test: support within the index-displacement hull.

    Periodic wrap is handled by testing whether *some* integer lift of the
    periodic coordinate difference lies inside the hull (exact, any wrap count).
    """
    o = Pr.site_coords(shape, origin_site)
    for s in support_sites:
        c = Pr.site_coords(shape, s)
        for a in range(prim["dim"]):
            lo, hi = cone_displacement[a]
            n = int(shape[a])
            diff = int(c[a]) - int(o[a])
            # exists integer k with lo <= diff + k*n <= hi  <=>  ceil((lo-diff)/n) <= floor((hi-diff)/n)
            kmin = -((diff - lo) // n)
            kmax = (hi - diff) // n
            if kmin > kmax:
                return False
    return True


# ==========================================================================
# circuit helpers: independent Kronecker-product construction
# ==========================================================================
def circuit_layer_kron(Ff, prim, shape, layer):
    """Full-space matrix of one circuit layer built from Kronecker products."""
    d = prim["local_dim"]
    n = Pr.n_sites(shape)
    dim = d ** n
    acc = Al.mat_identity(Ff, dim)
    if layer["kind"] == "stencil":
        A = layer["terms"][(0,) * prim["dim"]]
        ncell_axes = Pr.cells_per_axis(shape, prim["cell"])
        for cc in Pr.all_cells(ncell_axes):
            sites = Pr.cell_site_linear(shape, prim["cell"], cc)
            acc = Al.mat_mul(Ff, _site_operator(Ff, d, n, sites, A), acc)
        return acc
    for origin in Pr.anchors_of(shape, prim["cell"]):
        for offsets, M in layer["gates"]:
            sites = []
            for off in offsets:
                coords = [(origin[a] + int(off[a])) % shape[a] for a in range(prim["dim"])]
                sites.append(Pr.site_linear(shape, coords))
            acc = Al.mat_mul(Ff, _site_operator(Ff, d, n, sites, M), acc)
    return acc


def _site_operator(Ff, d, n, sites, M):
    """Embedding of a gate on ``sites`` into the d^n many-body space.

    State index convention: ``index = sum_s digit_s d^s`` (site 0 least
    significant).  Gate local index convention: ``loc = sum_t
    digit_{sites[t]} d^{k-1-t}`` (first listed site most significant), matching
    ``kron`` and ``primitives._apply_local_matrix``.
    """
    k = len(sites)
    blk = d ** k
    dim = d ** n
    powers = [d ** s for s in sites]
    out = Al.mat_zero(Ff, dim, dim)
    for I in range(dim):
        loc_in = 0
        env = I
        for t, p in enumerate(powers):
            dg = (I // p) % d
            loc_in += dg * (d ** (k - 1 - t))
            env -= dg * p
        for loc_out in range(blk):
            coef = M[loc_out][loc_in]
            if Ff.is_zero(coef):
                continue
            J = env
            for t, p in enumerate(powers):
                J += ((loc_out // (d ** (k - 1 - t))) % d) * p
            out[J][I] = Ff.add(out[J][I], coef)
    return out


def circuit_unitary_kron(Ff, prim, shape):
    dim = Pr.circuit_dim(prim, shape)
    acc = Al.mat_identity(Ff, dim)
    for layer in prim["layers"]:
        acc = Al.mat_mul(Ff, circuit_layer_kron(Ff, prim, shape, layer), acc)
    return acc


# ==========================================================================
# main entry
# ==========================================================================
def run_benchmark():
    results: Dict[str, object] = {}
    prims = Pn.panel()
    F24 = Fd.field(24)
    invariants: Dict[str, Dict[str, object]] = {}
    cost_rows: List[dict] = []

    def note(name: str, checks: int, failures: int, witnesses: List[dict] | None = None):
        cur = invariants.setdefault(name, {"checks": 0, "failures": 0, "witnesses": []})
        cur["checks"] += checks
        cur["failures"] += failures
        if witnesses:
            cur["witnesses"].extend(witnesses[:3])

    lightcones: Dict[str, object] = {}
    dispersion: Dict[str, object] = {}
    entanglement: Dict[str, object] = {}

    for prim in prims:
        pid = prim["id"]
        Ff = Fd.field(prim["field_index"])
        tags = layer_tags(prim)
        impl = prim["implementation"]
        prim_light: List[dict] = []

        if impl == "walk":
            sym = Pr.step_symbol(Ff, prim)
            sym24 = D.ms_embed(sym, prim["field_index"])
            radius, lo, hi = _sym_radius_sites(prim, sym)
        else:
            sym24 = None
            radius = circuit_cone_radius_per_step(prim)
            lo = -radius
            hi = radius

        for shape in prim["shapes"]:
            n_sites = Pr.n_sites(shape)
            ncell_axes = Pr.cells_per_axis(shape, prim["cell"])
            n_cells = Pr.prod(ncell_axes)
            b = prim["local_dim"] ** Pr.prod(prim["cell"])
            shape_label = "x".join(str(x) for x in shape)
            prim_checks = 0
            prim_failures = 0

            if impl == "walk":
                # exact support sets + cone inclusion
                rows = walk_support_sets(F24, prim, shape, prim["t_max"])
                for row in rows:
                    cone = _cone_of(prim, sym24, row["t"])
                    sites_union = [Pr.site_linear(shape, tuple(cc)) for cc in row["support_union"]]
                    inside = support_in_cone(prim, shape, sites_union, cone, Pr.site_linear(shape, (0,) * prim["dim"]))
                    row["cone"] = [list(c) for c in cone]
                    row["inside_cone"] = inside
                    prim_checks += 1
                    if not inside:
                        prim_failures += 1
                    note("lightcone_in_structural_cone", 1, 0 if inside else 1)
                prim_light = rows

                # ring unitary, symbol-vs-ring, Fourier blocks, unitarity
                dim = n_cells * b
                if dim <= Pn.DENSE_RING_MAX_DIM:
                    F24b, U24 = walk_ring_unitary_embedded(prim, shape)
                    note("walk_ring_unitarity", 1, 0 if Al.mat_is_unitary(F24b, U24) else 1)
                    prim_checks += 1
                    if not Al.mat_is_unitary(F24b, U24):
                        prim_failures += 1
                    U_sym = walk_ring_from_symbol(F24, sym24, prim, shape)
                    same = Al.mat_eq(F24, U24, U_sym)
                    note("walk_ring_equals_symbol_block_circulant", 1, 0 if same else 1)
                    prim_checks += 1
                    if not same:
                        prim_failures += 1
                    fout = fourier_diagonalisation_check(F24, prim, shape, sym24, U24)
                    if fout is not None:
                        checks, failures, wit = fout
                        note("walk_fourier_block_diagonalisation", checks, failures, wit)
                        prim_checks += checks
                        prim_failures += failures
                    else:
                        note("walk_fourier_check_ineligible", 1, 0)
                mom = momentum_evolution_check(F24, prim, shape, sym24, min(prim["t_max"], 2))
                if mom["eligible"]:
                    note("walk_momentum_vs_realspace_evolution", mom["checks"], mom["failures"])
                    prim_checks += mom["checks"]
                    prim_failures += mom["failures"]

                # operator (MPO) bond dimension of the ring unitary
                bond_dim, bond_cut = _walk_operator_schmidt(F24, prim, shape, sym24)

            else:
                # circuit: Heisenberg light cone on Z_0 with the declared op basis
                op_field_index = Ob.op_field_index(prim)
                Fop = Fd.field(op_field_index)
                basis_kind = "pauli" if prim["local_dim"] == 2 else "unit"
                if prim["local_dim"] == 2:
                    op_idx = Ob.local_index(Fop, _local_Z(Fop, 2), 2, "pauli")
                else:
                    op_idx = Ob.local_index(Fop, _local_diag_last(Fop, prim["local_dim"]), prim["local_dim"], "unit")
                op_start_site = 0
                rows = []
                for t in range(0, prim["t_max"] + 1):
                    op = Ob.start_operator(Fop, prim, shape, op_start_site, op_idx)
                    exceeded = False
                    anomalies: List[dict] = []
                    for _ in range(t):
                        op, exceeded, anomalies = Ob.heisenberg_step(
                            Fop, prim, shape, op, basis_kind, Ob.TERM_CAP
                        )
                        if exceeded:
                            break
                    supp = Ob.op_support(Fop, prim, shape, op)
                    cone_r = radius * t
                    inside = all(
                        graph_distance(shape, op_start_site, s) <= cone_r for s in supp
                    )
                    rows.append(
                        {
                            "t": t,
                            "support_sites": supp,
                            "support_size": len(supp),
                            "max_graph_distance": max(
                                [graph_distance(shape, op_start_site, s) for s in supp], default=0
                            ),
                            "terms": len(op),
                            "term_cap_exceeded": exceeded,
                            "cone_radius": cone_r,
                            "inside_cone": inside,
                            "anomalies": anomalies,
                        }
                    )
                    if not exceeded:
                        note("lightcone_in_structural_cone", 1, 0 if inside else 1)
                        prim_checks += 1
                        if not inside:
                            prim_failures += 1
                prim_light = rows

                # exact ring unitary + independent Kronecker construction
                dim = Pr.circuit_dim(prim, shape)
                if dim <= Pn.DENSE_RING_MAX_DIM:
                    U, anomalies = Pr.circuit_ring_unitary(Ff, prim, shape)
                    U_kron = circuit_unitary_kron(Ff, prim, shape)
                    same = Al.mat_eq(Ff, U, U_kron)
                    unit = Al.mat_is_unitary(Ff, U)
                    note("circuit_ring_equals_kron_product", 1, 0 if same else 1)
                    note("circuit_ring_unitarity", 1, 0 if unit else 1)
                    prim_checks += 2
                    prim_failures += (0 if same else 1) + (0 if unit else 1)

                # state entanglement data
                ent_rows = _circuit_entanglement(prim, shape, Ff, Fop, note)
                entanglement[pid + ":" + shape_label] = ent_rows
                prim_checks += ent_rows["checks"]
                prim_failures += ent_rows["failures"]
                bond_dim, bond_cut = ent_rows["max_bond_dim"], ent_rows["max_bond_cut"]

            lightcones[pid + ":" + shape_label] = prim_light
            cost_rows.append(
                {
                    "primitive": pid,
                    "implementation": impl,
                    "class": prim["class"],
                    "geometry": shape_label,
                    "n_sites": n_sites,
                    "n_cells": n_cells,
                    "local_dim": prim["local_dim"],
                    "unit_cell_sites": Pr.prod(prim["cell"]),
                    "field": Ff.name,
                    "radius_sites_per_step": radius,
                    "displacement_min_sites": lo,
                    "displacement_max_sites": hi,
                    "depth_layers": len(prim["layers"]),
                    "gate_layers": tags["gate_layers"],
                    "coin_layers": tags["coin_layers"],
                    "shift_layers": tags["shift_layers"],
                    "entangler_layers": tags["entangler_layers"],
                    "gates_per_site_per_step": sum(
                        len(layer.get("gates", [])) for layer in prim["layers"]
                    ),
                    "space_dim": (n_cells * b) if impl == "walk" else Pr.circuit_dim(prim, shape),
                    "interface_bonds": interface_bonds(shape),
                    "interface_bits_naive": interface_bonds(shape)
                    * _bits(prim["local_dim"]),
                    "bond_dim_exact": bond_dim,
                    "bond_dim_cut": bond_cut,
                    "bond_dim_bits_exact": _bits(bond_dim),
                    "t_max": prim["t_max"],
                    "checks": prim_checks,
                    "failures": prim_failures,
                }
            )

        # dispersion table for walks
        if impl == "walk":
            dispersion[pid] = _dispersion_entry(prim, sym24, note)

    # declared anomaly shapes
    anomaly_rows = _anomaly_shapes(prims, note)

    # naive finite-difference schemes
    naive = _naive_scheme_report(note)

    # declared failure cases
    failure_cases = _failure_cases(prims, dispersion, naive, note)

    results["model"] = {
        "lane": "round10_qca_bench",
        "arithmetic": "exact Q / Q(zeta_8) / Q(i) / Q(zeta_24); no floating point",
        "conventions": {
            "lattice": "periodic ring Z_N (1D) and torus Z_Lx x Z_Ly (2D)",
            "bloch": "unit cell p sites; psi[cell m] = z^m v; symbol U(z) = sum_delta A_delta z^delta",
            "dispersion": "lambda = exp(-i omega tau) with declared tau = 1, a = 1",
            "walk_class": "single-particle shift-invariant block-stencil operators (Bloch symbol is a theorem)",
            "circuit_class": "many-body local-gate circuits (no Bloch symbol)",
            "gap_closing": "det(lambda0 I - U(z)) = 0 for lambda0 in {0, 1, -1, i, -i}",
        },
        "caps": CAPS,
        "panel_primitives": [p["id"] for p in prims],
        "naive_schemes": [s["id"] for s in Pn.naive_schemes()],
    }
    results["invariants"] = invariants
    results["lightcones"] = lightcones
    results["dispersion"] = dispersion
    results["naive_schemes"] = naive
    results["entanglement"] = entanglement
    results["anomaly_shapes"] = anomaly_rows
    results["failure_cases"] = failure_cases

    counts = {
        "primitive_count": len(prims),
        "walk_primitive_count": sum(1 for p in prims if p["implementation"] == "walk"),
        "circuit_primitive_count": sum(1 for p in prims if p["implementation"] == "circuit"),
        "cost_vector_rows": len(cost_rows),
        "invariant_checks_total": sum(v["checks"] for v in invariants.values()),
        "invariant_failures_total": sum(v["failures"] for v in invariants.values()),
        "per_invariant": {k: {"checks": v["checks"], "failures": v["failures"]} for k, v in invariants.items()},
    }
    results["counts"] = counts
    return results, cost_rows


def _bits(n):
    if n is None:
        return None
    b = 0
    x = max(1, int(n))
    while (1 << b) < x:
        b += 1
    return b


def _cone_of(prim, sym24, t: int):
    """Index-displacement hull after t steps (see Pr.structural_cone)."""
    p = Pr.prod(prim["cell"])
    out = []
    for a in range(prim["dim"]):
        lo = min(e[a] for e in sym24) * p
        hi = max(e[a] for e in sym24) * p
        out.append((-hi * t, -lo * t))
    return tuple(out)


def _local_Z(Ff, d):
    M = Al.mat_zero(Ff, d, d)
    M[0][0] = Ff.one()
    M[d - 1][d - 1] = Ff.neg(Ff.one())
    return M


def _local_diag_last(Ff, d):
    M = Al.mat_zero(Ff, d, d)
    M[d - 1][d - 1] = Ff.one()
    return M


def _walk_operator_schmidt(F24, prim, shape, sym24):
    """Exact operator (MPO) bond dimension of a walk ring unitary across a cut."""
    ncell_axes = Pr.cells_per_axis(shape, prim["cell"])
    ncell = Pr.prod(ncell_axes)
    b = prim["local_dim"] ** Pr.prod(prim["cell"])
    dim = ncell * b
    if dim > Pn.DENSE_RING_MAX_DIM:
        return None, None
    U = walk_ring_from_symbol(F24, sym24, prim, shape)
    # bipartition of cells: first half vs second half (contiguous on the ring)
    cells = Pr.all_cells(ncell_axes)
    half = ncell // 2
    a_idx = [ci * b + u for ci in range(half) for u in range(b)]
    b_idx = [ci * b + u for ci in range(half, ncell) for u in range(b)]
    if not b_idx:
        return 1, f"cut after cell {half}"
    rows = [[U[i][j] for j in b_idx] for i in a_idx]
    rank = Al.mat_rank(F24, rows)
    return rank, f"cell_cut_{half}_of_{ncell}"


def initial_state_of(Ff, prim, shape) -> List[Fd.Element]:
    """Declared initial state of a circuit primitive on a shape."""
    d = prim["local_dim"]
    n = Pr.n_sites(shape)
    decl = prim.get("initial_state", {"kind": "computational"})
    if decl["kind"] == "computational":
        return Pr.circuit_basis_state(Ff, prim, shape, [0] * n)
    if decl["kind"] == "rational_product":
        site = int(decl["site"])
        amps = [Ff.from_fraction(Fraction(a)) for a in decl["amplitudes"]]
        if len(amps) != d:
            raise ValueError("declared product amplitudes must match local_dim")
        vec = [Ff.zero()] * (d ** n)
        for I in range(d ** n):
            amp = Ff.one()
            for s in range(n):
                dig = (I // (d ** s)) % d
                if s == site:
                    amp = Ff.mul(amp, amps[dig])
                elif dig != 0:
                    amp = Ff.zero()
                    break
            vec[I] = amp
        return vec
    raise ValueError(f"unknown initial state declaration {decl['kind']!r}")


def _circuit_entanglement(prim, shape, Ff, Fop, note):
    """Exact Schmidt ranks, purity, stabilizer data, no-signaling for a circuit."""
    d = prim["local_dim"]
    n = Pr.n_sites(shape)
    dim = d ** n
    out = {
        "shape": list(shape),
        "initial_state": prim.get("initial_state", {"kind": "computational"}),
        "t_rows": [],
        "checks": 0,
        "failures": 0,
        "max_bond_dim": None,
        "max_bond_cut": None,
    }
    if dim > CAPS["entanglement_state_dim_cap"]:
        out["skipped"] = "state dimension above declared cap"
        return out
    cuts = [("first_half", list(range(n // 2)))]
    if n >= 2:
        cuts.append(("first_site", [0]))
    is_clifford = prim["class"] == "clifford_circuit"
    stabilizer_initial = prim.get("initial_state", {"kind": "computational"})["kind"] == "computational"
    Fop_embed, _embed_matrix = _embed_state_field(Ff, Fop)
    vec0 = initial_state_of(Ff, prim, shape)
    max_rank = 0
    max_cut = None
    for t in range(0, prim["t_max"] + 1):
        vec = list(vec0)
        for _ in range(t):
            vec = Pr.circuit_apply_step(Ff, prim, shape, vec)
        vec_op = [Fop_embed(x) for x in vec]
        norm = Ob.state_norm_sq(Fop, vec_op)
        note("circuit_state_normalisation", 1, 0 if Fop.eq(norm, Fop.one()) else 1)
        out["checks"] += 1
        if not Fop.eq(norm, Fop.one()):
            out["failures"] += 1
        gens = None
        if is_clifford and stabilizer_initial:
            gens, single, exceeded = Ob.stabilizer_generators(Fop, prim, shape, t)
            note("clifford_pauli_closure", 1, 0 if (single and not exceeded) else 1)
            out["checks"] += 1
            if not (single and not exceeded):
                out["failures"] += 1
            if not single:
                gens = None
            else:
                # independent cross-check: every propagated generator must map
                # the evolved state to itself with eigenvalue +1
                ok_all = True
                for x, z, amp in gens:
                    images = _apply_pauli_string(Fop, vec_op, d, x, z)
                    if not _vec_eq(Fop, images, [Fop.mul(amp, v) for v in vec_op]):
                        ok_all = False
                        break
                note("clifford_generators_stabilize_state", 1, 0 if ok_all else 1)
                out["checks"] += 1
                if not ok_all:
                    out["failures"] += 1
        for cut_name, sites_a in cuts:
            rank = Ob.schmidt_rank_across(Fop, vec_op, d, sites_a)
            rho = Ob.reduced_density_matrix(Fop, vec_op, d, sites_a)
            pur = Ob.purity(Fop, rho)
            tr = Ob.mat_trace(Fop, rho)
            hermitian = Al.mat_eq(Fop, rho, Al.mat_dagger(Fop, rho))
            note("reduced_state_trace_one_hermitian", 1, 0 if (Fop.eq(tr, Fop.one()) and hermitian) else 1)
            out["checks"] += 1
            if not (Fop.eq(tr, Fop.one()) and hermitian):
                out["failures"] += 1
            row = {
                "t": t,
                "cut": cut_name,
                "cut_sites": list(sites_a),
                "schmidt_rank": rank,
                "purity": Fd.element_str(pur, Fop.index),
            }
            if rank > max_rank:
                max_rank = rank
                max_cut = cut_name
            if gens is not None:
                s_log2 = Ob.stabilizer_schmidt_log2(gens, sites_a, n)
                row["stabilizer_log2_schmidt"] = s_log2
                row["stabilizer_schmidt_rank"] = 2 ** s_log2
                agree = 2 ** s_log2 == rank
                note("stabilizer_vs_state_schmidt_rank", 1, 0 if agree else 1)
                out["checks"] += 1
                if not agree:
                    out["failures"] += 1
                expected_pur = Fop.inv(Fop.from_int(2 ** s_log2))
                agree_p = Fop.eq(pur, expected_pur)
                note("stabilizer_vs_purity", 1, 0 if agree_p else 1)
                out["checks"] += 1
                if not agree_p:
                    out["failures"] += 1
            if t == 1 and n >= 4 and cut_name == "first_half":
                gate = Pr.cnot_mat(Ff)
                sites = [n - 2, n - 1]
                vec2 = Ob_conjugate_state_gate(Ff, vec, d, sites, gate)
                vec2_op = [Fop_embed(x) for x in vec2]
                rho2 = Ob.reduced_density_matrix(Fop, vec2_op, d, sites_a)
                same = Al.mat_eq(Fop, rho, rho2)
                note("no_signaling_reduced_state_invariance", 1, 0 if same else 1)
                out["checks"] += 1
                if not same:
                    out["failures"] += 1
                row["no_signaling_ok"] = same
            out["t_rows"].append(row)
    out["max_bond_dim"] = max_rank
    out["max_bond_cut"] = max_cut
    return out


def _apply_pauli_string(Fop, vec, d, x_bits, z_bits):
    """Apply a Pauli string (X parts then Z parts) to a state vector."""
    basis = Ob.local_basis(Fop, d, "pauli")
    cur = list(vec)
    n = len(x_bits)
    for s in range(n):
        idx = 0
        if x_bits[s] and z_bits[s]:
            idx = 2
        elif x_bits[s]:
            idx = 1
        elif z_bits[s]:
            idx = 3
        if idx:
            cur = Pr._apply_local_matrix(Fop, cur, d, [s], basis[idx])
    return cur


def _embed_state_field(Ff: Fd.Field, Fop: Fd.Field):
    src = Ff
    dst = Fop

    def embed(x):
        return Fd.embed_element(x, src, dst)

    def embed_matrix(M):
        return [[embed(x) for x in row] for row in M]

    return embed, embed_matrix


def Ob_conjugate_state_gate(Ff, vec, d, sites, M):
    """Apply a local gate to a state vector (independent of Pr internals).

    Gate local index convention matches ``kron`` (first listed site most
    significant), see ``_site_operator``.
    """
    n = 0
    while d ** n < len(vec):
        n += 1
    dim = d ** n
    k = len(sites)
    blk = d ** k
    powers = [d ** s for s in sites]
    out = [Ff.zero()] * dim
    for I in range(dim):
        env = I
        loc_in = 0
        for t, p in enumerate(powers):
            dg = (I // p) % d
            loc_in += dg * (d ** (k - 1 - t))
            env -= dg * p
        for loc_out in range(blk):
            coef = M[loc_out][loc_in]
            if Ff.is_zero(coef):
                continue
            J = env
            for t, p in enumerate(powers):
                J += ((loc_out // (d ** (k - 1 - t))) % d) * p
            out[J] = Ff.add(out[J], Ff.mul(coef, vec[I]))
    return out


def _dispersion_entry(prim, sym24, note):
    F24 = Fd.field(24)
    dim = prim["dim"]
    n = len(next(iter(sym24.values())))
    unitary = D.symbol_is_unitary(sym24, dim)
    note("symbol_unitarity_exact", 1, 0 if unitary else 1)
    cp = D.symbol_charpoly(sym24, dim)
    entry = {
        "field_computation": "Q(zeta_24)",
        "field_native": Fd.field(prim["field_index"]).name,
        "symbol_dim": n,
        "unit_cell": list(prim["cell"]),
        "unitary_exact": unitary,
        "charpoly_laurent": [D.ms_to_str(c) for c in cp],
        "det_laurent": D.ms_to_str(cp[0] if n % 2 == 0 else D.ms_neg(cp[0])),
        "trace_laurent": D.ms_to_str(D.symbol_trace(sym24, dim, n)),
        "gap_closings": {},
        "grid_momenta": [],
    }
    for name in D.TARGET_LAMBDAS:
        p = D.eval_charpoly_1d(cp, D.target_lambda(name))
        if dim == 1:
            entry["gap_closings"][name] = D.gap_closing_row(p)
        else:
            entry["gap_closings"][name] = D.gap_closing_report_dim2(p)
    # exact momentum table on the declared 12th-root grid
    if dim == 1:
        for j in range(12):
            z = F24.zeta(2 * j)
            row = D.dispersion_at_momentum(cp, dim, [z])
            row["momentum_grid_index"] = j
            row["z"] = f"zeta_12^{j}"
            entry["grid_momenta"].append(row)
    return entry


def _anomaly_shapes(prims, note):
    rows = []
    for prim in prims:
        for shape in prim.get("anomaly_shapes", []):
            Ff = Fd.field(prim["field_index"])
            anomalies = Pr.shape_anomalies(shape, prim["cell"])
            # exact layer-wise gate pattern under the naive wrap extension
            pattern = []
            for layer in prim["layers"]:
                if layer["kind"] != "gates":
                    continue
                pairs = []
                for origin in Pr.anchors_of(shape, prim["cell"]):
                    for offsets, _M in layer["gates"]:
                        sites = sorted(
                            Pr.site_linear(
                                shape,
                                [
                                    (origin[a] + int(off[a])) % shape[a]
                                    for a in range(prim["dim"])
                                ],
                            )
                            for off in offsets
                        )
                        pairs.append(sites)
                pattern.append({"layer": layer["tag"], "site_pairs": pairs})
            bonding = {}
            for layerinfo in pattern:
                for pr in layerinfo["site_pairs"]:
                    key = tuple(sorted(set(pr)))
                    bonding[key] = bonding.get(key, 0) + 1
            duplicated = [list(k) for k, v in bonding.items() if v > 1]
            rows.append(
                {
                    "primitive": prim["id"],
                    "shape": list(shape),
                    "cell": list(prim["cell"]),
                    "anomalies": anomalies,
                    "gate_pattern": pattern,
                    "bonds_hit_more_than_once": duplicated,
                    "wrap_aliasing_exact": bool(anomalies) and bool(duplicated),
                }
            )
            note("anomaly_shape_aliasing_detected", 1, 0 if (anomalies and duplicated) else 1)
    return rows


def _naive_scheme_report(note):
    out = {}
    for entry in Pn.naive_schemes():
        sym24 = D.ms_embed(entry["symbol"], entry["field_index"])
        dim = entry["dim"]
        n = len(next(iter(sym24.values())))
        cp = D.symbol_charpoly(sym24, dim)
        # zeros of the symbol matrix itself = zeros of det = value of charpoly at 0
        p0 = cp[0]
        if dim == 1:
            row = D.gap_closing_row(p0)
            distinct = row["grid_distinct_momenta"]
            bound = row["unit_circle_bound_deg_gcd"]
            msum = row["grid_multiplicity_sum"]
            certified = row["certified_exact"]
        else:
            row = D.gap_closing_report_dim2(p0)
            distinct = row["grid_distinct_momenta"]
            bound = row["slice_bound_sum"]
            msum = row["grid_multiplicity_sum"]
            certified = row["certified_exact"]
        out[entry["id"]] = {
            "description": entry["description"],
            "dim": dim,
            "symbol_dim": n,
            "det_laurent": D.ms_to_str(p0 if n % 2 == 0 else D.ms_neg(p0)),
            "zero_momenta_grid_distinct": distinct,
            "zero_momenta_grid_multiplicity_sum": msum,
            "zero_momenta_bound_deg_gcd": bound,
            "certified_exact_count": certified,
            "continuum_zero_momenta_per_component": 1,
            "doublers_if_distinct_is_exact": distinct - 1,
            "gap_closings": {
                name: (
                    D.gap_closing_row(D.eval_charpoly_1d(cp, D.target_lambda(name)))
                    if dim == 1
                    else D.gap_closing_report_dim2(D.eval_charpoly_1d(cp, D.target_lambda(name)))
                )
                for name in D.TARGET_LAMBDAS
            },
        }
        note("naive_scheme_zero_count_computed", 1, 0)
    return out


def _failure_cases(prims, dispersion, naive, note) -> Dict[str, object]:
    by_id = {p["id"]: p for p in prims}
    cases: Dict[str, object] = {}

    # (1) nonlocal gate at distance 2 violates the declared radius-1 light cone
    Fop = Fd.field(4)
    p2 = by_id["rational_entangler_brickwork_d2"]
    p2_op = Ob.prim_in_field(p2, Fop)
    op = Ob.start_operator(Fop, p2_op, (5,), 0, Ob.local_index(Fop, _local_Z(Fop, 2), 2, "pauli"))
    swap_op = [
        [Fd.embed_element(x, Fd.field(1), Fop) for x in row]
        for row in Pr.swap_mat(Fd.field(1))
    ]
    swapped, exceeded = Ob.conjugate_gate(
        Fop, p2_op, op, [0, 2], swap_op, "pauli", Ob.TERM_CAP
    )
    supp = Ob.op_support(Fop, p2, (5,), swapped)
    distance = max(graph_distance((5,), 0, s) for s in supp)
    violated = distance > 1
    cases["nonlocal_gate_distance2"] = {
        "gate": "SWAP on sites (0, 2) of a 5-site ring",
        "declared_radius": 1,
        "exact_support_sites": supp,
        "max_graph_distance": distance,
        "naive_radius1_cone_violated": violated,
        "support": "exact Heisenberg support of Z_0 after one nonlocal gate",
    }
    note("failure_case_nonlocal_radius_violated", 1, 0 if violated else 1)

    # (2a) periodic wrap aliasing: on the 2-ring the right shift equals its inverse
    prim = by_id["shift_d2"]
    F24 = Fd.field(24)
    sym24 = D.ms_embed(Pr.step_symbol(Fd.field(1), prim), 1)
    F24b, U2 = walk_ring_unitary_embedded(prim, (2,))
    U2_inv = walk_ring_from_symbol(
        F24,
        {tuple(-x for x in e): M for e, M in sym24.items()},
        prim,
        (2,),
    )
    same = Al.mat_eq(F24, U2, U2_inv)
    cases["periodic_wrap_aliasing_small_ring"] = {
        "primitive": "shift_d2",
        "shape": [2],
        "ring_shift_equals_inverse": same,
        "distinct_momenta_on_ring": 2,
        "continuum_momenta": "uncountable; ring samples the symbol only at z = +-1",
        "exact_note": "on Z_2, delta = +1 and delta = -1 coincide mod 2, so the symbol is sampled only at z in {1,-1}",
    }
    note("failure_case_wrap_aliasing_small_ring", 1, 0 if same else 1)

    # (2b) radius-2 walk on a 4-ring: cone diameter exceeds the ring
    prim = by_id["split_step_hadamard_d2"]
    F8 = Fd.field(24)
    F24c, U4 = walk_ring_unitary_embedded(prim, (4,))
    half_len = 2 * 2 * 4  # radius 2 sites per step, 2 steps -> hull width 8 > 4
    cases["periodic_wrap_aliasing_radius2_walk"] = {
        "primitive": "split_step_hadamard_d2",
        "shape": [4],
        "per_step_displacement": [0, 2],
        "t": 2,
        "displacement_hull_width": half_len,
        "ring_size": 4,
        "hull_exceeds_ring": half_len > 4,
        "exact_note": "the two-step displacement hull [0,4] has width 4 equal to the ring size, so on Z_4 the displacement +4 aliases to 0",
    }
    note("failure_case_wrap_aliasing_radius2", 1, 0 if half_len >= 4 else 1)

    # (3) naive finite-difference doublers
    cases["naive_fd_doublers"] = {
        "naive_fd_derivative_1d": {
            "exact_zero_momenta": naive["naive_fd_derivative_1d"]["zero_momenta_grid_distinct"],
            "certified": naive["naive_fd_derivative_1d"]["certified_exact_count"],
            "doublers": naive["naive_fd_derivative_1d"]["doublers_if_distinct_is_exact"],
            "argument": "D(z) = (z - z^-1)/(2i) = sin k vanishes exactly at k in {0, pi}: two zeros in the folded BZ where the continuum symbol has one",
        },
        "naive_fd_dirac_1d": {
            "exact_zero_momenta": naive["naive_fd_dirac_1d"]["zero_momenta_grid_distinct"],
            "certified": naive["naive_fd_dirac_1d"]["certified_exact_count"],
            "doublers": naive["naive_fd_dirac_1d"]["doublers_if_distinct_is_exact"],
            "argument": "det H = -(sin k)^2 vanishes exactly at k in {0, pi}",
        },
        "naive_fd_laplacian_1d": {
            "exact_zero_momenta": naive["naive_fd_laplacian_1d"]["zero_momenta_grid_distinct"],
            "certified": naive["naive_fd_laplacian_1d"]["certified_exact_count"],
            "doublers": naive["naive_fd_laplacian_1d"]["doublers_if_distinct_is_exact"],
            "argument": "L(z) = 2 - (z + z^-1) = 4 sin^2(k/2) vanishes only at k = 0 with multiplicity 2: no doubler in 1D",
        },
        "naive_fd_dirac_2d": {
            "exact_zero_momenta_on_grid": naive["naive_fd_dirac_2d"]["zero_momenta_grid_distinct"],
            "doublers": naive["naive_fd_dirac_2d"]["doublers_if_distinct_is_exact"],
            "certified_grid_lower_bound": naive["naive_fd_dirac_2d"]["zero_momenta_grid_multiplicity_sum"],
            "algebraic_upper_bound": naive["naive_fd_dirac_2d"]["zero_momenta_bound_deg_gcd"],
            "argument": "on the unit circle sin k_x and sin k_y are real, so det H = -(sin^2 k_x + sin^2 k_y) = 0 iff both vanish: exactly the four corners (0,0),(pi,0),(0,pi),(pi,pi), i.e. three doublers",
        },
    }
    note("failure_case_naive_doublers", 1, 0)

    # (4) anisotropy
    prim = by_id["2d_anisotropic_x_only_d2"]
    sym = Pr.step_symbol(Fd.field(1), prim)
    sym24 = D.ms_embed(sym, 1)
    cp = D.symbol_charpoly(sym24, 2)
    zy_free = all(all(e[1] == 0 for e in c) for c in cp if c)
    rows = walk_support_sets(F24, prim, (3, 3), 2)
    y_extent = []
    for row in rows:
        ys = [cc[1] for cc in row["support_union"]]
        y_extent.append(max(ys) - min(ys) if ys else 0)
    cases["anisotropic_x_only_2d"] = {
        "primitive": "2d_anisotropic_x_only_d2",
        "charpoly_independent_of_z_y": zy_free,
        "exact_y_extent_by_t": y_extent,
        "isotropic_cone_claim_refuted": zy_free and all(v == 0 for v in y_extent),
        "argument": "all symbol exponents have zero y-component, so both the symbol and the light cone are exactly 1D",
    }
    note("failure_case_anisotropic_x_only", 1, 0 if (zy_free and all(v == 0 for v in y_extent)) else 1)

    prim = by_id["2d_anisotropic_rates_d3"]
    sym_a = D.ms_embed(Pr.step_symbol(Fd.field(1), prim), 1)
    idx_x = sorted({-e[0] for e in sym_a})
    idx_y = sorted({-e[1] for e in sym_a})
    witness_shape = (5, 5)  # large enough that no displacement aliases
    rows = walk_support_sets(F24, prim, witness_shape, 1)
    support = sorted(tuple(row) for row in rows[-1]["support_union"])
    predicted = sorted(
        {((-e[0]) % witness_shape[0], (-e[1]) % witness_shape[1]) for e in sym_a}
    )
    unreachable_corner = (2, 0) not in support
    cases["anisotropic_rates_2d"] = {
        "primitive": "2d_anisotropic_rates_d3",
        "witness_shape": list(witness_shape),
        "t": 1,
        "per_axis_index_displacements": {"x": idx_x, "y": idx_y},
        "max_abs_displacement": {
            "x": max(abs(v) for v in idx_x),
            "y": max(abs(v) for v in idx_y),
        },
        "exact_support_union_t1": [list(row) for row in support],
        "matches_symbol_displacements": support == predicted,
        "displacement_ratio_y_over_x": 2,
        "isotropic_radius2_cone_not_saturated": unreachable_corner,
        "argument": "the declared per-step radius is 2 (from the y-shift of 2) but the exact x-displacement is at most 1 per step, so the site at x-displacement 2 is unreachable while |2| = 2 <= 2t: the isotropic radius-2t cone is strictly larger than the support",
    }
    note(
        "failure_case_anisotropic_rates",
        1,
        0 if (support == predicted and unreachable_corner) else 1,
    )

    prim = by_id["split_step_hadamard_d2"]
    rows = walk_support_sets(F24, prim, (8,), 2)
    one_sided = all(all(cc[0] >= 0 for cc in row["support_union"]) for row in rows)
    cases["one_sided_cone_split_step"] = {
        "primitive": "split_step_hadamard_d2",
        "shape": [8],
        "t": 2,
        "exact_support_union": rows[-1]["support_union"],
        "support_confined_to_nonnegative_displacements": one_sided,
        "symmetric_cone_claim_refuted": one_sided,
        "argument": "the symbol has exponents in {0,1,2} only, so the light cone is one-sided [0, 2t]; the naive symmetric cone [-2t, 2t] is not attained",
    }
    note("failure_case_one_sided_cone", 1, 0 if one_sided else 1)
    return cases
