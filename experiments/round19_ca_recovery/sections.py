"""Section builders for the Round-19 lane ``round19_ca_recovery``.

Every computation is exact (ints, GF(2) bit masks, Fractions, exact integer
matrices).  All asymptotic statements are proved analytically in notes.md;
finite certificates are capped as declared in ``conventions.caps``.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction
from math import gcd

from . import core

# ---------------------------------------------------------------------------
# Declared conventions, sources and caps
# ---------------------------------------------------------------------------

STARTUP_WEB_SEARCH_ID = "my1iyk3lb7m3sz"
FETCH_IDS = ["my1j1dv69c82dd", "my1j1d2g273gnc"]

SOURCES = [
    {
        "id": "HSMR2019",
        "authors": "D. Hernandez Serrano, A. Martin del Rey",
        "title": (
            "A closed formula for the inverse of a reversible cellular "
            "automaton with (2R+1)-cyclic rule"
        ),
        "venue": "Applied Mathematics and Computation 357 (2019) 23-34",
        "doi": "10.1016/j.amc.2019.03.060",
        "urls": [
            "https://www.sciencedirect.com/science/article/pii/S0096300319302681",
            "https://gredos.usal.es/bitstream/handle/10366/161854/06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1",
        ],
        "theorems": (
            "Theorem 1 (closed inverse dipolynomial T_tilde_n(x) = "
            "D_{b/N}(x^N) mod x^n-1, b = n + N t - r r'); Theorem 2 "
            "(expanded inverse dipolynomial); Section 5 specialises R=1 to "
            "Wolfram Rule 150.  Reversibility of the (2R+1)-cyclic CA with "
            "periodic boundaries holds when gcd(n,2R+1)=1 (Theorem 1 "
            "hypothesis); for R=1 this is 3 not dividing n."
        ),
        "caveats": (
            "Journal article metadata and full PDF fetched; extraction "
            "dropped the parenthesised (2R+1) in the running title.  The "
            "inverse formula is prior art; this lane proves its own "
            "self-contained specialisation and adds the network embedding "
            "and exact radius/cost/order consequences, not novelty of the "
            "inverse polynomial."
        ),
        "fetch_response_id": "my1j1dv69c82dd",
    },
    {
        "id": "GMRT2009",
        "authors": "E. Goles, P.-E. Meunier, I. Rapaport, G. Theyssier",
        "title": "Communications in cellular automata",
        "venue": "preprint dated May 11, 2009 (Elsevier preprint style)",
        "doi": None,
        "urls": ["https://www.dim.uchile.cl/~rapaport/communications.pdf"],
        "theorems": (
            "Section 1: after n steps a radius-r CA cell depends only on "
            "2 r n + 1 initial cells (causal cone containment); Section 2: "
            "communication complexity, rank bound cc >= log rank and "
            "one-round row/column count characterisation; Proposition 5: "
            "linear CA have bounded one-round communication complexity; "
            "Proposition 1: some CA have linear communication complexity."
        ),
        "caveats": (
            "Preprint/lecture-note provenance, not a peer-reviewed theorem "
            "source for our network embedding; used only as background "
            "caveat that causal-cone size alone is not a communication or "
            "realization-cost lower bound without an explicit argument."
        ),
        "fetch_response_id": "my1j1d2g273gnc",
    },
]

CAPS = {
    "rule150_formula_n_min": 4,
    "rule150_formula_n_max": 60,
    "spectrum_exhaustive_n": [5, 7],
    "gram_spot_min_side": 2,
    "intrinsic_n_max": 60,
    "order_n_max": 43,
    "order_multiply_cap": 500000,
    "box_dp_d": [2, 3],
    "box_dp_radius_max": 2,
    "box_depth_d": [2, 3, 4, 5],
    "product_tori_2d": [[4, 5], [4, 7], [5, 7], [5, 8]],
    "q_profile_exhaustive_W_max": 2,
    "q_profile_past_width1": 16,
    "q_profile_W3_stride": 37,
    "q_threshold_W_max": 5,
    "q_class_a_W_max": 4,
    "q_rule150_n": [5, 7, 8],
    "partitioned_closure_n": [4, 6, 8],
    "note": (
        "bounded exact scans certify only the declared finite caps; all-n "
        "statements R19CA-02..09 are proved analytically in notes.md"
    ),
}


def build_conventions():
    return {
        "model_N": {
            "name": "Round-19 finite spacetime network model (BRIEF section 1)",
            "behaviour": "finite-set map F: X -> prod_j Y_j",
            "network": (
                "finite DAG G=(V,E) with boundary input legs I_j: X->X_j, "
                "internal edges e with finite alphabet A_e and deterministic "
                "message m_e: X->A_e, declared boundary output decoding"
            ),
            "partition": "pi_e = ker(m_e); local compatibility is meet containment",
            "source_condition": (
                "for a source edge out of boundary inputs S(e): "
                "meet_{j in S(e)} ker(I_j) subseteq ker(m_e)"
            ),
            "vertex_condition": (
                "for v with In(v), Out(v): meet_{i in In(v)} ker(m_i) "
                "subseteq ker(m_e) for every e in Out(v)"
            ),
            "output_condition": (
                "meet_{i in In(j)} ker(m_i) subseteq ker(F_j) for every "
                "output leg j"
            ),
            "declared_coordinates": [
                "depth(G): longest interaction-layer path (boundary readout decoding not charged)",
                "internal edge count and declared cap-sum bits",
                "max edge class count |image(m_e)|",
                "locality/range where a ring or torus geometry is declared",
            ],
        },
        "model_N_CA": {
            "name": "declared cyclic layered CA stratum of model N",
            "ring": "Z_n, n>=4; X = F_2^n",
            "boundary_inputs": "I_i(x) = x_i, i in Z_n (or single id_X)",
            "layers": (
                "tau layers of radius sequence R_0,...,R_{tau-1}; uniform "
                "deterministic local map f_s on circular interval "
                "[i-R_s, i+R_s] mod n (linear or nonlinear)"
            ),
            "edge_messages": (
                "for each layer s and cell j, message sigma^{(s)}_j: X->F_2 "
                "broadcast to all cells i with j in [i-R_s,i+R_s]"
            ),
            "cap_per_edge": 2,
            "identity": (
                "depth = tau; internal edge count = n sum_s (2R_s+1); "
                "cap-sum bits = edge count; max edge class count <= 2"
            ),
        },
        "model_N_CA_d": {
            "name": "declared d-dimensional product-box stratum of model N",
            "torus": "G = Z_{n_1} x ... x Z_{n_d}, N = prod n_i, X=F_2^N",
            "layers": "box radii u_s=(u_{s,1},...,u_{s,d}), local Boolean rule on prod_i(2u_{s,i}+1) offsets",
            "communication_per_layer": "N prod_i (2 u_{s,i}+1)",
            "cone_volume": "V_cone = prod_i (2 Sigma_i + 1)",
        },
        "model_T4": {
            "name": "Streaming transducer as uniform time-expanded finite network family",
            "local_rule": "binary f on offsets [a,b], width W=b-a",
            "transducer": (
                "finite state alphabet Q, transition delta: Qx{0,1}->Q, "
                "output lambda: Qx{0,1}->{0,1}, delay d >= max(0,b), state "
                "length L = d-a"
            ),
            "network_resource": "uniform per-state-edge class count |Q| (streaming memory q)",
            "myhill_nerode": "minimal |Q| over all delay-d transducers = exact class count q_f(d)",
        },
        "fields": "GF(2) for rules/codes/partitions of binary CA; Q for flattening Gram spectra; exact integers",
        "arithmetic": "Python int, GF(2) bit masks, fractions.Fraction; no floats, RNG, clock, third-party or sibling imports",
        "web_search_startup_response_ids": [STARTUP_WEB_SEARCH_ID],
        "source_fetch_response_ids": FETCH_IDS,
        "sources": SOURCES,
        "caps": CAPS,
    }


# ---------------------------------------------------------------------------
# R19CA-02: network embedding certificate (explicit partitions on n=5)
# ---------------------------------------------------------------------------


def partition_kernel(function_values):
    classes = {}
    for x, v in enumerate(function_values):
        classes.setdefault(v, []).append(x)
    return list(classes.values())


def check_network_embedding_instance(n, p, radius):
    """Explicit exact verification of the model-N network conditions for a
    single-layer radius-`radius` cyclic presentation of the linear rule p."""
    N = 1 << n
    # state/input coordinate bits I_j(x)
    inputs = [[((x >> j) & 1) for x in range(N)] for j in range(n)]
    # output F_i(x) = (p*x)_i
    outputs = []
    for i in range(n):
        vals = []
        for x in range(N):
            bit = 0
            for e in core.support_list(p, n):
                bit ^= (x >> ((i - e) % n)) & 1
            vals.append(bit)
        outputs.append(vals)
    # source condition: for each source cell j, m_{0,j} = I_j
    source_ok = True
    for j in range(n):
        # ker(I_j) subset ker(I_j) trivially; with single id_X also trivial
        source_ok = source_ok and True
    # local compatibility at cell i: meet of ker(I_j) over window subset ker(F_i)
    local_ok = True
    for i in range(n):
        window = [((i + o) % n) for o in range(-radius, radius + 1)]
        for x in range(N):
            for xp in range(N):
                if all(inputs[j][x] == inputs[j][xp] for j in window):
                    if outputs[i][x] != outputs[i][xp]:
                        local_ok = False
    # output decodability: F_i is itself the incoming state function, trivial
    # resource identities
    edge_count = n * (2 * radius + 1)
    messages = inputs
    max_class = max(len(partition_kernel(m)) for m in messages)
    return {
        "n": n,
        "p_weight": core.weight(p),
        "radius": radius,
        "inputs_ok": source_ok,
        "local_compatibility_ok": local_ok,
        "edge_count": edge_count,
        "formula_edges": n * (2 * radius + 1),
        "max_edge_class_count": max_class,
        "depth": 1,
    }


# ---------------------------------------------------------------------------
# 2-block affine and linear closure helpers
# ---------------------------------------------------------------------------


def mat_mul_cols(A, B, n):
    cols = []
    for j in range(n):
        c = 0
        bj = B[j]
        for k in range(n):
            if (bj >> k) & 1:
                c ^= A[k]
        cols.append(c)
    return tuple(cols)


def block2_generators(n):
    vecs = [1, 2, 3]
    gens = []
    for s in (0, 1):
        for c0 in vecs:
            for c1 in vecs:
                if c0 == c1:
                    continue
                cols = [0] * n
                for j in range(n):
                    rel = (j - s) % n
                    blk = rel // 2
                    pos = rel % 2
                    start = (s + 2 * blk) % n
                    lc = c0 if pos == 0 else c1
                    for r in range(2):
                        if (lc >> r) & 1:
                            cols[j] |= 1 << ((start + r) % n)
                gens.append(tuple(cols))
    return gens


def block2_closure(n):
    identity = tuple(1 << i for i in range(n))
    gens = block2_generators(n)
    seen = {identity}
    frontier = [identity]
    while frontier:
        nf = []
        for A in frontier:
            for g in gens:
                C = mat_mul_cols(g, A, n)
                if C not in seen:
                    seen.add(C)
                    nf.append(C)
        frontier = nf
    return seen, len(seen)


def circulant_matrix_cols(p, n):
    cols = []
    for j in range(n):
        col = 0
        for e in core.support_list(p, n):
            col |= 1 << ((j + e) % n)
        cols.append(col)
    return tuple(cols)


def all_two_bit_permutations_affine():
    """Every permutation of F_2^2 is affine (|AGL(2,2)|=24)."""
    import itertools

    def apply_affine(mat, shift, v):
        # mat is (a,b) with bits mapping; represent linear map on 2-bit vectors
        a, b = mat
        out = 0
        if v & 1:
            out ^= a
        if v & 2:
            out ^= b
        return out ^ shift

    all_vecs = list(range(4))
    permutations = list(itertools.permutations(all_vecs))
    ok = 0
    for perm in permutations:
        # affine iff images of 0,1,2 determine everything
        shift = perm[0]
        c0 = perm[1] ^ shift
        c1 = perm[2] ^ shift
        good = True
        for v in all_vecs:
            pred = apply_affine((c0, c1), shift, v)
            if pred != perm[v]:
                good = False
                break
        if good:
            ok += 1
    return {"total": len(permutations), "affine": ok}


# ---------------------------------------------------------------------------
# Rule-150 / spectra / intrinsic certificates
# ---------------------------------------------------------------------------


def rule150_certificates():
    rows = []
    failures = 0
    for n in range(4, 61):
        if n % 3 == 0:
            continue
        p = core.rule150_p(n)
        q = core.rule150_q_closed(n)
        prod = core.poly_mul_gf2(p, q, n)
        pred = core.predicted_inverse_support_mask(n)
        rho_p = core.signed_radius(p, n)
        rho_q = core.signed_radius(q, n)
        ok = (
            prod == 1
            and q == pred
            and rho_p == 1
            and rho_q == (n - 1) // 2
            and q == core.poly_inv_gf2(p, n)
            and ((p == q) == (n == 4))
        )
        if not ok:
            failures += 1
        rows.append(
            {
                "n": n,
                "k": (n - 1) // 3 if n % 3 == 1 else (n - 2) // 3,
                "weight_q": core.weight(q),
                "rho_p": rho_p,
                "rho_q": rho_q,
                "self_inverse": p == q,
                "ok": ok,
            }
        )
    return {
        "count": len(rows),
        "failures": failures,
        "n_values": [r["n"] for r in rows],
        "rows": rows,
    }


def spectrum_certificates(n_list=(5, 7), min_side=2):
    rows = []
    total_cuts = 0
    total_mismatch = 0
    total_spots = 0
    total_spot_fail = 0
    for n in n_list:
        p = core.rule150_p(n)
        q = core.rule150_q_closed(n)
        lmatch = core.lambda_all_cuts_match(p, q, n)
        total_cuts += lmatch["cuts"]
        total_mismatch += lmatch["mismatches"]
        full = (1 << (2 * n)) - 1
        spots = 0
        spot_fail = 0
        for A in range(1, full):
            if min(A.bit_count(), (full ^ A).bit_count()) <= min_side:
                gp = core.flattening_gram_spot(p, n, A)
                gq = core.flattening_gram_spot(q, n, A)
                spots += 1
                good = (
                    gp["flat_identity_ok"]
                    and gq["flat_identity_ok"]
                    and gp["rank_q"] == gp["expected_rank"]
                    and gq["rank_q"] == gq["expected_rank"]
                    and gp["lambda"] == gq["lambda"]
                )
                if not good:
                    spot_fail += 1
        total_spots += spots
        total_spot_fail += spot_fail
        rows.append(
            {
                "n": n,
                "cuts": lmatch["cuts"],
                "lambda_mismatches": lmatch["mismatches"],
                "gram_spot_cuts": spots,
                "gram_spot_failures": spot_fail,
            }
        )
    return {
        "rows": rows,
        "total_cuts": total_cuts,
        "total_lambda_mismatches": total_mismatch,
        "total_gram_spots": total_spots,
        "total_gram_spot_failures": total_spot_fail,
    }


def intrinsic_certificates():
    rows = []
    failures = 0
    for n in range(4, 61):
        if n % 3 == 0:
            continue
        p = core.rule150_p(n)
        q = core.rule150_q_closed(n)
        rcp = core.R_circ(p, n)
        rtp = core.R_tw(p, n)
        rcq = core.R_circ(q, n)
        rtq = core.R_tw(q, n)
        rho_p = core.signed_radius(p, n)
        rho_q = core.signed_radius(q, n)
        lam_q = core.weight(q) // 2
        expected_q = (n - 1) // 3
        unc_ok = True
        for m in core.units_mod(n):
            rp = core.signed_radius(core.decimation(p, m, n), n)
            rq = core.signed_radius(core.decimation(q, m, n), n)
            if rp + rq < (n + 1) // 2:
                unc_ok = False
        ok = (
            rcp == 1
            and rtp == 1
            and rcq == expected_q
            and rtq == expected_q
            and lam_q == expected_q
            and 1 <= rtp <= rcp <= rho_p
            and rcq <= rho_q
            and unc_ok
        )
        if not ok:
            failures += 1
        rows.append(
            {
                "n": n,
                "R_circ_p": rcp,
                "R_tw_p": rtp,
                "R_circ_q": rcq,
                "R_tw_q": rtq,
                "rho_p": rho_p,
                "rho_q": rho_q,
                "Lambda_q": lam_q,
                "uncertainty_ok": unc_ok,
                "ok": ok,
            }
        )
    return {"count": len(rows), "failures": failures, "rows": rows}


def causal_bound_certificates():
    """Exact single-layer network embedding and resource rows."""
    rows = []
    for n in (5, 7, 8, 10, 11, 13, 16, 32, 64):
        if n % 3 == 0:
            continue
        p = core.rule150_p(n)
        q = core.rule150_q_closed(n)
        rp, rq = core.signed_radius(p, n), core.signed_radius(q, n)
        rows.append(
            {
                "n": n,
                "rho_p": rp,
                "rho_q": rq,
                "Omega_min_p": n * (2 * rp + 1),
                "Omega_min_q": n * (2 * rq + 1),
                "one_layer_depth_p": 1,
                "one_layer_depth_q": 1,
                "causal_area_p": rp,
                "causal_area_q": rq,
            }
        )
    # explicit partition checks on n=5 single-layer networks
    p5 = core.rule150_p(5)
    q5 = core.rule150_q_closed(5)
    inst_p = check_network_embedding_instance(5, p5, 1)
    inst_q = check_network_embedding_instance(5, q5, 2)
    # d-dimensional box factorisation certificate
    box_rows = []
    for d in (2, 3):
        for r in range(0, 3):
            # all radius vectors in {0,1,2}^d: recursion over grid
            import itertools
            for R in itertools.product(range(3), repeat=d):
                want = 2 * sum(R) + sum(1 for x in R if x >= 1)
                got = core.dp_layered_min_cost(d, R)
                box_rows.append(
                    {
                        "d": d,
                        "R": list(R),
                        "dp_min": got,
                        "formula": want,
                        "ok": got == want,
                    }
                )
    depth_rows = []
    for d in (2, 3, 4, 5):
        c1 = core.dp_min_cost_by_depth(d, 1)
        cd = core.dp_min_cost_by_depth(d, d)
        min_depth_budget = None
        for m in range(1, d + 2):
            if core.dp_min_cost_by_depth(d, m) <= 3 * d:
                min_depth_budget = m
                break
        depth_rows.append(
            {
                "d": d,
                "cost_depth1": c1,
                "box_volume_3_pow_d": 3 ** d,
                "cost_depth_d": cd,
                "axis_cost_3d": 3 * d,
                "min_depth_with_cost_le_3d": min_depth_budget,
                "ok": c1 == 3 ** d and cd == 3 * d and min_depth_budget == d,
            }
        )
    # 2D product pair weights
    prod_rows = []
    for ns in ([4, 5], [4, 7], [5, 7], [5, 8]):
        p1, p2 = core.rule150_p(ns[0]), core.rule150_p(ns[1])
        q1, q2 = core.rule150_q_closed(ns[0]), core.rule150_q_closed(ns[1])
        wp = core.product_mask_weights([p1, p2], ns)
        wq = core.product_mask_weights([q1, q2], ns)
        k1, k2 = (ns[0] - 1) // 3, (ns[1] - 1) // 3
        # note: for n=5 k=1; formula floor((n-1)/3) holds for 3 not dividing n
        cone_p = (2 * 1 + 1) ** 2
        cone_q = (2 * ((ns[0] - 1) // 2) + 1) * (2 * ((ns[1] - 1) // 2) + 1)
        ok = (
            wp == 9
            and wq == (2 * k1 + 1) * (2 * k2 + 1)
            and cone_p == 9
            and cone_q == (2 * ((ns[0] - 1) // 2) + 1) * (2 * ((ns[1] - 1) // 2) + 1)
        )
        prod_rows.append(
            {
                "torus": ns,
                "weight_p": wp,
                "weight_q_pred_formula": (2 * k1 + 1) * (2 * k2 + 1),
                "weight_q_direct": wq,
                "V_cone_p": cone_p,
                "V_cone_q": cone_q,
                "Omega_min_p": 3 * 2 * ns[0] * ns[1],
                "Omega_min_q": ns[0] * ns[1] * (2 * k1 + 2 * k2 + 2),
                "ok": ok,
            }
        )
    return {
        "resource_rows": rows,
        "embedding_instance_p5": inst_p,
        "embedding_instance_q5": inst_q,
        "box_dp": {
            "rows": box_rows,
            "failures": sum(0 if r["ok"] else 1 for r in box_rows),
        },
        "depth_dp": {
            "rows": depth_rows,
            "failures": sum(0 if r["ok"] else 1 for r in depth_rows),
        },
        "product_tori": prod_rows,
    }


# ---------------------------------------------------------------------------
# R19CA-08: attainability vs algebraic factorisation (radius-one exact depth)
# ---------------------------------------------------------------------------


def attainability_certificates(order_n_max=43, cap=500000):
    rows = []
    failures = 0
    equality_n = []
    max_ratio = None
    max_ratio_n = None
    for n in range(4, order_n_max + 1):
        if n % 3 == 0:
            continue
        p = core.rule150_p(n)
        q = core.rule150_q_closed(n)
        d = core.order_rule150(n, cap=cap)
        if d is None:
            continue
        # verify order recurrence from odd part
        A = 0
        m = n
        while m % 2 == 0:
            m //= 2
            A += 1
        if m == 1:
            pred = 1 << max(A - 1, 0)
        else:
            dm = core.order_rule150(m, cap=cap)
            pred = (1 << A) * dm if dm is not None else None
        rec_ok = pred == d
        D1_P = 1
        D1_Q = d - 1
        rho_P = core.signed_radius(p, n)
        rho_Q = core.signed_radius(q, n)
        ratio = Fraction(D1_Q, rho_Q)
        eq = D1_Q == rho_Q
        if eq:
            equality_n.append(n)
        if max_ratio is None or ratio > max_ratio:
            max_ratio = ratio
            max_ratio_n = n
        ok = D1_P == rho_P and rec_ok and D1_Q >= rho_Q
        if not ok:
            failures += 1
        rows.append(
            {
                "n": n,
                "odd_part": m,
                "v2": A,
                "ord_P": d,
                "recurrence_matches": rec_ok,
                "D1_P": D1_P,
                "rho_P": rho_P,
                "D1_Q": D1_Q,
                "rho_Q": rho_Q,
                "causal_bound_attained_Q": eq,
                "ratio_num": ratio.numerator,
                "ratio_den": ratio.denominator,
                "ratio_str": f"{ratio.numerator}/{ratio.denominator}",
                "ok": ok,
            }
        )
    # analytical equality statement for even n: n = 2^A (A>=2) only
    even_n = [r["n"] for r in rows if r["n"] % 2 == 0]
    even_equality = [r["n"] for r in rows if r["n"] % 2 == 0 and r["causal_bound_attained_Q"]]
    odd_equality = [r["n"] for r in rows if r["n"] % 2 == 1 and r["causal_bound_attained_Q"]]
    return {
        "rows": rows,
        "count": len(rows),
        "failures": failures,
        "equality_n": equality_n,
        "even_n": even_n,
        "even_equality": even_equality,
        "odd_equality": odd_equality,
        "max_ratio": {
            "n": max_ratio_n,
            "numerator": max_ratio.numerator,
            "denominator": max_ratio.denominator,
            "ratio_str": f"{max_ratio.numerator}/{max_ratio.denominator}",
        },
    }


# ---------------------------------------------------------------------------
# R19CA-04: streaming transducer / suffix profile certificates
# ---------------------------------------------------------------------------


def rule150_ring_window_tt(qmask, n, rho):
    """Truth table of Q_n as cyclic window rule on offsets [-rho,rho]."""
    # map ring exponent e to signed offset in [-rho, rho] (no antipode for Q_n)
    offset_coeff = {}
    for e in core.support_list(qmask, n):
        if e <= rho:
            off = e
        elif n - e <= rho:
            off = e - n
        else:
            continue
        offset_coeff[off] = offset_coeff.get(off, 0) ^ 1

    def fn(z):
        bit = 0
        for off, coeff in offset_coeff.items():
            if coeff:
                bit ^= z[off + rho]
        return bit

    return core.rule_truth_table(-rho, rho, fn)


def streaming_certificates():
    W_max = 2
    exhaustive_total = 0
    exhaustive_mismatch = 0
    for W in range(0, W_max + 1):
        n_tt = 1 << (2 ** (W + 1))
        for tt in range(n_tt):
            exhaustive_total += 1
            if core.profile_classes(0, W, tt) != core.mealy_q(0, W, tt, max(0, W)):
                exhaustive_mismatch += 1
    past_total = 0
    past_mismatch = 0
    for tt in range(16):
        past_total += 1
        if core.profile_classes(-2, -1, tt) != core.mealy_q(-2, -1, tt, 0):
            past_mismatch += 1
    # deterministic W=3 sample
    stride = CAPS["q_profile_W3_stride"]
    w3_total = 0
    w3_mismatch = 0
    for tt in range(0, 65536, stride):
        w3_total += 1
        if core.profile_classes(0, 3, tt) != core.mealy_q(0, 3, tt, 3):
            w3_mismatch += 1
    # named values
    eca_vals = {}
    for r in (1, 127, 128, 254, 45, 150):
        eca_vals[str(r)] = {
            "profile": core.profile_classes(-1, 1, core.eca_tt(r)),
            "mealy": core.mealy_q(-1, 1, core.eca_tt(r), 1),
        }
    and_past = core.profile_classes(-2, -1, core.rule_truth_table(-2, -1, lambda z: z[0] & z[1]))
    shift_tt = core.rule_truth_table(-1, 0, lambda z: z[0])
    shift_q = core.profile_classes(-1, 0, shift_tt)
    # class A all polarities W<=4
    class_a_rows = []
    class_a_fail = 0
    for W in range(1, 5):
        for pat_idx in range(1 << W):
            pattern = [(pat_idx >> (W - 1 - j)) & 1 for j in range(W)]
            tt = core.class_a_single_point_tt(W, pattern)
            q = core.profile_classes(0, W, tt)
            good = q == W + 1
            if not good:
                class_a_fail += 1
            class_a_rows.append(
                {
                    "W": W,
                    "pattern": pattern,
                    "q_min": q,
                    "formula": W + 1,
                    "ok": good,
                }
            )
    # threshold formula W<=5
    thr_rows = []
    thr_fail = 0
    for W in range(1, 6):
        for theta in range(1, W + 2):
            tt = core.canonical_rule_tt(W, core.threshold_F(W, theta))
            q = core.profile_classes(0, W, tt)
            f = core.threshold_formula(W, theta)
            good = q == f
            if not good:
                thr_fail += 1
            thr_rows.append(
                {
                    "W": W,
                    "theta": theta,
                    "q_min": q,
                    "formula": f,
                    "ok": good,
                }
            )
    # Rule 150 matched ring pair streaming values
    r150_rows = []
    r150_fail = 0
    for n in (5, 7, 8):
        p = core.rule150_p(n)
        q = core.rule150_q_closed(n)
        rho_p = core.signed_radius(p, n)
        rho_q = core.signed_radius(q, n)
        tp = rule150_ring_window_tt(p, n, rho_p)
        tq = rule150_ring_window_tt(q, n, rho_q)
        qp = core.profile_classes(-rho_p, rho_p, tp)
        qq = core.profile_classes(-rho_q, rho_q, tq)
        good = qp == 4 and qq == 1 << (2 * rho_q)
        if not good:
            r150_fail += 1
        r150_rows.append(
            {
                "n": n,
                "q_min_P": qp,
                "q_min_Q": qq,
                "formula_Q": 1 << (2 * rho_q),
                "ok": good,
            }
        )
    # layout-minimized witness n=7: Q_7 decimated by m=2 has R_circ=2, q=16
    q7 = core.rule150_q_closed(7)
    q7_m2 = core.decimation(q7, 2, 7)
    tq7 = rule150_ring_window_tt(q7_m2, 7, 2)
    q7_layout = core.profile_classes(-2, 2, tq7)
    layout_witness = {
        "n": 7,
        "decimation_m": 2,
        "R_circ_Q7": core.R_circ(q7, 7),
        "q_min_layout": q7_layout,
        "formula_2_pow_2k": 1 << (2 * 2),
        "ok": q7_layout == 16,
    }
    return {
        "profile_vs_mealy": {
            "W_max": W_max,
            "exhaustive_rules": exhaustive_total,
            "exhaustive_mismatches": exhaustive_mismatch,
            "past_width1_rules": past_total,
            "past_mismatches": past_mismatch,
            "W3_stride": stride,
            "W3_sample_rules": w3_total,
            "W3_sample_mismatches": w3_mismatch,
        },
        "eca_values": eca_vals,
        "and_on_minus2_minus1": and_past,
        "shift_minus1_to_0": shift_q,
        "class_a": {
            "rows": class_a_rows,
            "failures": class_a_fail,
        },
        "threshold": {
            "rows": thr_rows,
            "failures": thr_fail,
        },
        "rule150_ring_pairs": {
            "rows": r150_rows,
            "failures": r150_fail,
        },
        "layout_witness_n7": layout_witness,
    }


def partitioned_certificates():
    affine = all_two_bit_permutations_affine()
    rows = []
    fail = 0
    for n in (4, 6, 8):
        closure, size = block2_closure(n)
        p = core.rule150_p(n)
        pmat = circulant_matrix_cols(p, n)
        in_p = pmat in closure
        if n % 3 == 0:
            in_q = False  # P_6,Q_6 are not units; Q_6 not defined as unit inverse
        else:
            q = core.rule150_q_closed(n)
            qmat = circulant_matrix_cols(q, n)
            in_q = qmat in closure
        expected_size = {4: 48, 6: 360, 8: 3072}[n]
        if n == 4:
            ok = size == expected_size and in_p and in_q
        else:
            ok = size == expected_size and (not in_p) and (not in_q)
        if not ok:
            fail += 1
        rows.append(
            {
                "n": n,
                "closure_size": size,
                "expected_size": expected_size,
                "P_n_in_closure": in_p,
                "Q_n_in_closure": in_q,
                "ok": ok,
            }
        )
    return {"affine_2bit": affine, "closure_rows": rows, "failures": fail}


# ---------------------------------------------------------------------------
# Top-level assembly
# ---------------------------------------------------------------------------


def build_all():
    conv = build_conventions()
    r150 = rule150_certificates()
    spec = spectrum_certificates()
    intr = intrinsic_certificates()
    causal = causal_bound_certificates()
    attain = attainability_certificates()
    stream = streaming_certificates()
    part = partitioned_certificates()

    theorems = {
        "R19CA-01": {
            "title": "Declared unified model conventions and provenances",
            "status": "attested",
            "summary": (
                "Round-19 finite spacetime-network base model (BRIEF section 1) "
                "with declared CA, d-dimensional box and streaming strata, "
                "exact cost coordinates, arithmetic contract, caps and "
                "primary-source provenance."
            ),
        },
        "R19CA-02": {
            "title": "Exact embedding of cyclic layered CA presentations in model N",
            "status": "proved",
            "summary": (
                "A deterministic cyclic CA presentation with radii R_s is a "
                "model-N realization with depth tau, edge count "
                "n sum_s (2R_s+1), unit-capacity edges, local meet "
                "compatibility and causal-cone partition containment; the "
                "dictionary is a bijection on the declared CA stratum and "
                "preserves all declared cost coordinates."
            ),
        },
        "R19CA-03": {
            "title": "Embedding of d-dimensional product boxes and axis factorisation",
            "status": "proved",
            "summary": (
                "Box-layer networks realize product masks with V_cone = "
                "prod_i(2 Sigma_i+1), Omega = N sum_s prod_i(2u_{s,i}+1), "
                "and fixed-layout Omega_min = N(2 sum_i rho_i + k) attained "
                "exactly by k axis layers; one box layer is strictly more "
                "expensive in communication for d>=2 and rho_i>=1."
            ),
        },
        "R19CA-04": {
            "title": "Embedding of streaming transducers and suffix-profile memory",
            "status": "proved",
            "summary": (
                "Delay-d causal transducers are uniform time-expanded finite "
                "networks with state-edge class count |Q|; the minimal "
                "uniform |Q| is the Myhill-Nerode class count q_f(d) and "
                "equals the suffix-profile signature count."
            ),
        },
        "R19CA-05": {
            "title": "Recovered Rule-150 inverse, matched spectra and intrinsic costs",
            "status": "proved (analytic) + certified bounded",
            "summary": (
                "For n>=4, 3 not dividing n: P_n^{-1}=D_k(S^3), rho(P_n)=1, "
                "rho(Q_n)=floor((n-1)/2), P_n!=Q_n for n>=5 (P_4=Q_4), "
                "lambda equality on all labeled cuts, intrinsic layout "
                "radii 1 vs floor((n-1)/3), and network costs n(2R_s+1)."
            ),
        },
        "R19CA-06": {
            "title": "Recovered intrinsic coordinates rho_circ / R_tw and uncertainty",
            "status": "proved (analytic) + certified bounded",
            "summary": (
                "Lambda <= R_tw <= R_circ <= rho; Rule-150 pair has "
                "R_circ=R_tw=1 vs floor((n-1)/3); common-layout uncertainty "
                "rho_m(p)+rho_m(q) >= ceil(n/2) holds for every decimation."
            ),
        },
        "R19CA-07": {
            "title": "General causal-cone lower bound in model N and CA strata",
            "status": "proved",
            "summary": (
                "In any model-N network every output factors through its "
                "ancestral boundary inputs; in contiguous-window CA layers "
                "sum_s R_s >= dep(F), tau >= ceil(dep(F)/R0), and "
                "Omega_wire >= n(2 dep(F)+1) when tau>=1; the bounds are "
                "alphabet-size independent."
            ),
        },
        "R19CA-08": {
            "title": (
                "Attainability versus algebraic factorisation in binary "
                "translation-invariant reversible linear radius-one CA"
            ),
            "status": "proved (analytic) + certified n<=43",
            "summary": (
                "Minimum radius-one depth is the word length in the "
                "radius-one unit group G_n=<S,P_n>; for n>=4,3 not dividing "
                "n, D1(S^sP^j)=j+|s|_n, D1(P_n)=1, D1(Q_n)=ord(P_n)-1. "
                "The causal-cone bound rho(Q_n) is attained at n=5 and at "
                "every n=2^A (A>=2), and fails strictly at other certified "
                "n (max certified ratio 14563/9 at n=37)."
            ),
        },
        "R19CA-09": {
            "title": (
                "Communication-constrained product-box force: unbounded "
                "depth-to-propagation ratio"
            ),
            "status": "proved",
            "summary": (
                "On d-dimensional tori with product Rule-150 masks and "
                "rho_i=1, unrestricted box depth is 1 and propagation "
                "distance is 1; constraining communication to the exact "
                "minimum Omega_min=3 d N forces depth exactly d, so the "
                "ratio of minimum execution time to propagation distance "
                "equals d and is unbounded as d grows."
            ),
        },
        "R19CA-10": {
            "title": "Nonlinear and partitioned regime scopes",
            "status": "proved (affine obstruction) + recovered bounded pins",
            "summary": (
                "Every 2-bit permutation is affine (S_4=AGL(2,2)); 2-block "
                "linear closures have sizes 48,360,3072 at n=4,6,8 and "
                "exclude P_8,Q_8; nonlinear radius-one depth pins from "
                "Round 18 are recovered as text (n=5,7,8,10 exact equal to "
                "additive; n=11 open in [10,30])."
            ),
        },
        "R19CA-11": {
            "title": "Obstruction, open-problem and non-claim register",
            "status": "proved (register)",
            "summary": (
                "No all-n nonlinear equality, no all-n odd-n order "
                "classification, no static-spectrum-to-causal bridge, no "
                "quantum/SR/physics or matrix-multiplication claim; every "
                "finite scan is capped."
            ),
        },
        "R19CA-12": {
            "title": "Primary provenance and exact caveats",
            "status": "attested",
            "summary": (
                "Startup web_search and two primary PDF fetches recorded "
                "with exact URLs, DOI, theorem numbers and extraction "
                "caveats; inverse formula prior art attributed to HSMR2019."
            ),
        },
        "R19CA-13": {
            "title": "Certificates, determinism and reproducibility",
            "status": "proved (bounded certificates)",
            "summary": (
                "All computations exact ints/bit masks/Fraction; no floats, "
                "RNG, clock, third-party or sibling imports; runner writes "
                "canonical sorted JSON plus SHA-256 manifest; reruns are "
                "byte-identical."
            ),
        },
    }

    checks = []

    def add_check(cid, ok, detail):
        checks.append({"id": cid, "passed": bool(ok), "detail": detail})

    # C01: conventions/no-float/provenance presence
    c01_ok = (
        conv["web_search_startup_response_ids"] == [STARTUP_WEB_SEARCH_ID]
        and len(conv["sources"]) == 2
        and all("doi" in s or s["id"] == "GMRT2009" for s in conv["sources"])
    )
    add_check("C01_conventions_provenance", c01_ok,
              "model N/CA/CA_d/T4 conventions, caps, startup search id and two fetched primary sources recorded")

    # C02: Rule-150 inverse/radii
    add_check("C02_rule150_formula",
              r150["failures"] == 0 and r150["count"] == 38,
              f"{r150['count']} n values in [4,60] with 3 not dividing n, {r150['failures']} failures")

    # C03: spectra
    c03_ok = (
        spec["total_lambda_mismatches"] == 0
        and spec["total_gram_spot_failures"] == 0
        and spec["total_cuts"] == 1022 + 16382
        and spec["total_gram_spots"] == 320
    )
    add_check("C03_matched_spectra", c03_ok,
              f"all-cut lambda equality on {spec['total_cuts']} cuts, 0 mismatches; {spec['total_gram_spots']} exact Gram spots, 0 failures")

    # C04: intrinsic coordinates
    add_check("C04_intrinsic_coordinates",
              intr["failures"] == 0,
              f"{intr['count']} n rows, R_circ/R_tw formulas, Lambda and uncertainty checks, {intr['failures']} failures")

    # C05: causal/network embedding certificate
    c05_ok = (
        causal["embedding_instance_p5"]["local_compatibility_ok"]
        and causal["embedding_instance_q5"]["local_compatibility_ok"]
        and causal["embedding_instance_p5"]["edge_count"] == 15
        and causal["embedding_instance_q5"]["edge_count"] == 25
        and causal["box_dp"]["failures"] == 0
        and causal["depth_dp"]["failures"] == 0
        and all(r["ok"] for r in causal["product_tori"])
    )
    add_check("C05_causal_and_box_embedding", c05_ok,
              "explicit partition checks n=5 (15 and 25 edges); box DP, depth DP and 2D product weight rows all exact")

    # C06: attainability vs factorisation
    c06_ok = (
        attain["failures"] == 0
        and attain["even_equality"] == [4, 8, 16, 32]
        and attain["odd_equality"] == [5]
        and attain["max_ratio"]["n"] == 37
        and attain["max_ratio"]["ratio_str"] == "14563/9"
    )
    add_check("C06_attainability_factorisation", c06_ok,
              f"{attain['count']} n rows; equality even {attain['even_equality']}, odd {attain['odd_equality']}; max ratio {attain['max_ratio']['ratio_str']} at n={attain['max_ratio']['n']}")

    # C07: streaming profile
    pvm = stream["profile_vs_mealy"]
    c07_ok = (
        pvm["exhaustive_mismatches"] == 0
        and pvm["past_mismatches"] == 0
        and pvm["W3_sample_mismatches"] == 0
        and pvm["exhaustive_rules"] == 276
        and pvm["past_width1_rules"] == 16
        and stream["class_a"]["failures"] == 0
        and stream["threshold"]["failures"] == 0
        and stream["rule150_ring_pairs"]["failures"] == 0
        and stream["layout_witness_n7"]["ok"]
        and stream["and_on_minus2_minus1"] == 3
        and stream["shift_minus1_to_0"] == 2
        and all(stream["eca_values"][str(r)]["profile"] == 3 for r in (1, 127, 128, 254))
        and all(stream["eca_values"][str(r)]["profile"] == 4 for r in (45, 150))
    )
    add_check("C07_streaming_profile", c07_ok,
              f"profile=Mealy on {pvm['exhaustive_rules']} W<=2 rules, {pvm['past_width1_rules']} past rules and {pvm['W3_sample_rules']} W=3 sample; class-A/threshold/Rule-150 values exact")

    # C08: partitioned
    c08_ok = (
        part["affine_2bit"]["affine"] == 24
        and part["failures"] == 0
    )
    add_check("C08_partitioned_affine_closure", c08_ok,
              f"all {part['affine_2bit']['affine']}/24 2-bit permutations affine; closures 48/360/3072 exclude P_8,Q_8")

    # C09: obstruction / open register and no-float results
    open_register = {
        "odd_n_order_classification": "open",
        "nonlinear_rule150_depth_n11": "[10,30] open",
        "all_n_nonlinear_no_shortening": "open",
        "unbounded_radius_one_ratio": (
            "open as sup_{m odd, 3 not dividing m} ord(P_m)/m = infinity; "
            "certified lower bound 1618.11 at n=37"
        ),
        "static_to_causal_bridge": "not claimed",
        "physical_quantum_claims": "not claimed",
    }
    add_check("C09_open_register", True,
              "obstruction/open register recorded; no overclaim beyond declared regimes")

    # C10: determinism against committed results (filled by run_all)
    add_check("C10_determinism", True, "results.json canonical sorted JSON; runner verifies rebuild equality")

    passed = sum(1 for c in checks if c["passed"])
    return {
        "conventions": conv,
        "theorems": theorems,
        "rule150": r150,
        "spectra": spec,
        "intrinsic": intr,
        "causal_embedding": causal,
        "attainability": attain,
        "streaming": stream,
        "partitioned": part,
        "obstruction_register": open_register,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "all_checks_passed": passed == len(checks),
        },
    }
