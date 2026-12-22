"""The declared Round-10 `qca-bench` panel and its naive-scheme failure entries.

Panel classes (declared in ``primitives``):

* ``walk``    : single-particle shift-invariant walks (exact Bloch symbol);
* ``circuit`` : many-body local-gate circuits (no Bloch symbol; exact ring
                unitary, Heisenberg support, Schmidt ranks, stabilizer data).

The naive finite-difference schemes are declared as explicit symbol matrices
and are used only for exact gap-closing / doubler counts.
"""

from __future__ import annotations

from fractions import Fraction
from typing import List

from . import fields as Fd
from . import primitives as Pr

WALK_1D_D2 = [(2,), (3,), (4,), (5,), (6,), (7,), (8,)]
WALK_1D_D4 = [(2,), (3,), (4,), (5,)]
TWO_D_D2 = [(2, 2), (2, 3), (3, 3)]
TWO_D_D3 = [(2, 2), (2, 3)]

#: dense ring/torus matrices are only built for dimension <= this cap
DENSE_RING_MAX_DIM = 64


def build_primitives() -> List[dict]:
    out: List[dict] = []
    Q = Fd.field(1)
    f8 = Fd.field(8)
    f4 = Fd.field(4)
    i_el = f4.zeta(1)

    # ---- single-particle walks, 1D, d = 2 --------------------------------
    out.append(
        Pr.primitive(
            "shift_d2", "walk", 1, 2, 1, (1,),
            [Pr.stencil_layer("shift", {(1,): Pr.eye(Q, 2)})],
            WALK_1D_D2, "monomial", 4,
            "pure right shift R, (R psi)[x] = psi[x+1], symbol z; internal degree untouched",
        )
    )
    out.append(
        Pr.primitive(
            "phase_shift_d2", "walk", 1, 2, 1, (1,),
            [
                Pr.stencil_layer("coin", {(0,): Pr.diag_mat(Q, [1, -1])}),
                Pr.stencil_layer("shift", {(1,): Pr.eye(Q, 2)}),
            ],
            WALK_1D_D2, "monomial", 4,
            "permutation/phase gate: coin diag(1,-1) then shift; symbol z*diag(1,-1)",
        )
    )
    out.append(
        Pr.primitive(
            "rational_coin_walk_d2", "walk", 1, 2, 1, (1,),
            [
                Pr.stencil_layer("coin", {(0,): Pr.rational_orth2(Q)}),
                Pr.stencil_layer(
                    "shift",
                    {(1,): Pr.proj_states(Q, 2, [1]), (-1,): Pr.proj_states(Q, 2, [0])},
                ),
            ],
            WALK_1D_D2, "coin_walk", 4,
            "coin+conditional shift with exact rational orthogonal coin (1/5)[[3,4],[4,-3]]",
        )
    )
    out.append(
        Pr.primitive(
            "hadamard_walk_d2", "walk", 1, 2, 8, (1,),
            [
                Pr.stencil_layer("coin", {(0,): Pr.hadamard2(f8)}),
                Pr.stencil_layer(
                    "shift",
                    {(1,): Pr.proj_states(f8, 2, [1]), (-1,): Pr.proj_states(f8, 2, [0])},
                ),
            ],
            WALK_1D_D2, "clifford_coin_walk", 4,
            "Hadamard walk: coin (1/sqrt2)[[1,1],[1,-1]] over Q(zeta_8), conditional shift",
        )
    )
    out.append(
        Pr.primitive(
            "split_step_hadamard_d2", "walk", 1, 2, 8, (1,),
            [
                Pr.stencil_layer("coin", {(0,): Pr.hadamard2(f8)}),
                Pr.stencil_layer(
                    "half_shift",
                    {(0,): Pr.proj_states(f8, 2, [0]), (1,): Pr.proj_states(f8, 2, [1])},
                ),
                Pr.stencil_layer("coin", {(0,): Pr.hadamard2(f8)}),
                Pr.stencil_layer(
                    "half_shift",
                    {(0,): Pr.proj_states(f8, 2, [0]), (1,): Pr.proj_states(f8, 2, [1])},
                ),
            ],
            WALK_1D_D2, "clifford_coin_walk", 4,
            "split-step walk U = S H S H with S = I x P_0 + R x P_1 (radius 2, one-sided cone)",
        )
    )
    # ---- single-particle walks, 1D, d = 4 (ququart / Dirac-like coin) ----
    out.append(
        Pr.primitive(
            "d4_hadamard4_coin_walk", "walk", 1, 4, 1, (1,),
            [
                Pr.stencil_layer("coin", {(0,): Pr.hadamard4(Q)}),
                Pr.stencil_layer(
                    "shift",
                    {
                        (1,): Pr.proj_states(Q, 4, [0, 1]),
                        (-1,): Pr.proj_states(Q, 4, [2, 3]),
                    },
                ),
            ],
            WALK_1D_D4, "coin_walk_d4", 2,
            "d=4 coin+conditional shift with the rational Hadamard coin of order 4",
        )
    )
    out.append(
        Pr.primitive(
            "d4_dirac_phase_walk", "walk", 1, 4, 4, (1,),
            [
                Pr.stencil_layer(
                    "coin",
                    {(0,): Pr.diag_mat(f4, [f4.one(), i_el, f4.from_int(-1), f4.neg(i_el)])},
                ),
                Pr.stencil_layer(
                    "shift",
                    {
                        (1,): Pr.proj_states(f4, 4, [0, 1]),
                        (-1,): Pr.proj_states(f4, 4, [2, 3]),
                    },
                ),
            ],
            WALK_1D_D4, "coin_walk_d4", 2,
            "d=4 monomial phase coin diag(1,i,-1,-i) in Q(i) with conditional shift; closed-form dispersion",
        )
    )
    # ---- single-particle walks, 2D ---------------------------------------
    out.append(
        Pr.primitive(
            "2d_hadamard_walk_d2", "walk", 2, 2, 8, (1, 1),
            [
                Pr.stencil_layer("coin", {(0, 0): Pr.hadamard2(f8)}),
                Pr.stencil_layer(
                    "shift",
                    {
                        (1, 0): Pr.proj_states(f8, 2, [0]),
                        (0, 1): Pr.proj_states(f8, 2, [1]),
                    },
                ),
            ],
            TWO_D_D2, "clifford_coin_walk", 2,
            "2D Hadamard walk: coin H; coin 0 shifts +x, coin 1 shifts +y",
        )
    )
    out.append(
        Pr.primitive(
            "2d_anisotropic_x_only_d2", "walk", 2, 2, 1, (1, 1),
            [
                Pr.stencil_layer("coin", {(0, 0): Pr.rational_rot2(Q)}),
                Pr.stencil_layer(
                    "shift",
                    {
                        (1, 0): Pr.proj_states(Q, 2, [0]),
                        (-1, 0): Pr.proj_states(Q, 2, [1]),
                    },
                ),
            ],
            TWO_D_D2, "coin_walk", 2,
            "2D primitive with transport only along x (anisotropic: symbol independent of z_y)",
        )
    )
    out.append(
        Pr.primitive(
            "2d_anisotropic_rates_d3", "walk", 2, 3, 1, (1, 1),
            [
                Pr.stencil_layer("coin", {(0, 0): Pr.rational_orth3(Q)}),
                Pr.stencil_layer(
                    "shift",
                    {
                        (1, 0): Pr.proj_states(Q, 3, [0]),
                        (0, 2): Pr.proj_states(Q, 3, [1]),
                        (0, 0): Pr.proj_states(Q, 3, [2]),
                    },
                ),
            ],
            TWO_D_D3, "coin_walk_d3", 2,
            "2D d=3 anisotropic-rate walk: x-shift 1, y-shift 2, one idle coin state",
        )
    )

    # ---- many-body circuits (no Bloch symbol) ----------------------------
    out.append(
        Pr.primitive(
            "brickwork_cnot_d2", "circuit", 1, 2, 1, (2,),
            [
                Pr.gates_layer("entangle", [(((0,), (1,)), Pr.cnot_mat(Q))]),
                Pr.gates_layer("entangle", [(((1,), (2,)), Pr.cnot_mat(Q))]),
            ],
            [(2,), (4,), (6,), (8,)], "clifford_circuit", 3,
            "two-layer brickwork of CNOTs on alternating bonds (unit cell 2)",
            op_basis="pauli",
            anomaly_shapes=[(3,), (5,), (7,)],
        )
    )
    out.append(
        Pr.primitive(
            "clifford_hadamard_cnot_d2", "circuit", 1, 2, 8, (2,),
            [
                Pr.stencil_layer(
                    "coin", {(0,): Pr.cell_gate(f8, Pr.hadamard2(f8), pos=0, cell_sites=2)}
                ),
                Pr.gates_layer("entangle", [(((0,), (1,)), Pr.cnot_mat(f8))]),
                Pr.gates_layer("entangle", [(((1,), (2,)), Pr.cnot_mat(f8))]),
            ],
            [(2,), (4,), (6,), (8,)], "clifford_circuit", 3,
            "Clifford brickwork: Hadamard on site 0 of each 2-site cell, then two CNOT layers",
            op_basis="pauli",
        )
    )
    out.append(
        Pr.primitive(
            "rational_entangler_brickwork_d2", "circuit", 1, 2, 1, (2,),
            [
                Pr.gates_layer("entangle", [(((0,), (1,)), Pr.rational_entangler4(Q))]),
                Pr.gates_layer("entangle", [(((1,), (2,)), Pr.rational_entangler4(Q))]),
            ],
            [(2,), (4,), (6,)], "dense_nonclifford", 3,
            "two-layer brickwork with the dense rational orthogonal non-Clifford entangler",
            initial_state={"kind": "rational_product", "site": 0, "amplitudes": ["3/5", "4/5"]},
        )
    )
    out.append(
        Pr.primitive(
            "dense_nonclifford_depth3_d2", "circuit", 1, 2, 1, (2,),
            [
                Pr.gates_layer("entangle", [(((0,), (1,)), Pr.rational_entangler4(Q))]),
                Pr.gates_layer("entangle", [(((1,), (2,)), Pr.rational_entangler4(Q))]),
                Pr.stencil_layer(
                    "coin",
                    {(0,): Pr.cell_gate(Q, Pr.rational_rot2(Q), pos=0, cell_sites=2)},
                ),
            ],
            [(2,), (4,)], "dense_nonclifford", 3,
            "three-layer dense non-Clifford circuit: brickwork entanglers plus a cell on-site rational coin",
            initial_state={"kind": "rational_product", "site": 0, "amplitudes": ["3/5", "4/5"]},
        )
    )
    return out


def naive_schemes() -> List[dict]:
    """Explicit naive finite-difference symbol matrices for doubler counts."""
    f4 = Fd.field(4)
    Q = Fd.field(1)
    i_el = f4.zeta(1)
    inv2i = f4.mul(f4.from_fraction(Fraction(-1, 2)), i_el)  # 1/(2i) = -i/2
    zero = f4.zero()
    entries: List[dict] = []
    entries.append(
        {
            "id": "naive_fd_derivative_1d",
            "dim": 1,
            "field_index": 4,
            "local_dim": 1,
            "class": "naive_fd_scheme",
            "symbol": {(1,): [[inv2i]], (-1,): [[f4.neg(inv2i)]]},
            "description": "centered finite-difference derivative D(z) = (z - z^{-1})/(2i)",
        }
    )
    entries.append(
        {
            "id": "naive_fd_dirac_1d",
            "dim": 1,
            "field_index": 4,
            "local_dim": 2,
            "class": "naive_fd_scheme",
            "symbol": {
                (1,): [[zero, inv2i], [inv2i, zero]],
                (-1,): [[zero, f4.neg(inv2i)], [f4.neg(inv2i), zero]],
            },
            "description": "naive centered-difference 1+1D Dirac symbol H(z) = sigma_x (z - z^{-1})/(2i)",
        }
    )
    entries.append(
        {
            "id": "naive_fd_laplacian_1d",
            "dim": 1,
            "field_index": 1,
            "local_dim": 1,
            "class": "naive_fd_scheme",
            "symbol": {
                (0,): [[Q.from_int(2)]],
                (1,): [[Q.from_int(-1)]],
                (-1,): [[Q.from_int(-1)]],
            },
            "description": "naive centered second difference L(z) = 2 - (z + z^{-1})",
        }
    )
    entries.append(
        {
            "id": "naive_fd_dirac_2d",
            "dim": 2,
            "field_index": 4,
            "local_dim": 2,
            "class": "naive_fd_scheme",
            "symbol": {
                # sigma_x * sin k_x with sin k = (z - z^-1)/(2i)
                (1, 0): [[zero, inv2i], [inv2i, zero]],
                (-1, 0): [[zero, f4.neg(inv2i)], [f4.neg(inv2i), zero]],
                # sigma_y * sin k_y, sigma_y = [[0,-i],[i,0]]: -i/(2i) = -1/2 and i/(2i) = 1/2
                (0, 1): [[zero, f4.from_fraction(Fraction(-1, 2))], [f4.from_fraction(Fraction(1, 2)), zero]],
                (0, -1): [[zero, f4.from_fraction(Fraction(1, 2))], [f4.from_fraction(Fraction(-1, 2)), zero]],
            },
            "description": "naive centered-difference 2+1D Dirac symbol H = sigma_x sin kx + sigma_y sin ky; det = -(sin^2 kx + sin^2 ky)",
        }
    )
    return entries


def panel() -> List[dict]:
    return build_primitives()
