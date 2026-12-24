"""Exact computations for the Round-18 Wave-10 lane ``round18_ca_2d``.

Every section returns a JSON-serialisable dict of exact integers / strings and
an ``all_ok`` flag.  Bounded certificates certify only their declared caps; all
all-``m``/all-``n`` statements are proved analytically in ``notes.md``.
"""

from fractions import Fraction
from math import gcd

from . import core as C

# ---------------------------------------------------------------------------
# declared caps (mirrored in manifest.json and notes.md)
# ---------------------------------------------------------------------------

CAPS = {
    "product_family_rows": {
        "tori": [[4, 4], [4, 5], [5, 4], [5, 5], [4, 7], [7, 4], [5, 7], [7, 5],
                 [4, 8], [8, 4], [7, 7], [8, 8], [10, 11], [11, 13], [13, 13]],
    },
    "product_unit_criterion_exhaustive": {
        "tori": [[2, 5], [3, 3], [3, 4], [3, 5], [4, 4], [4, 5], [5, 5]],
    },
    "projection_census": {
        "tori": [[2, 2], [2, 3], [3, 2], [2, 4], [4, 2], [3, 3], [2, 5], [5, 2]],
        "n_cells_max": 10,
    },
    "dilation_census": {
        "tori": [[2, 2], [4, 2], [6, 2], [2, 6], [5, 5]],
        "l_max": 6,
    },
    "aut_census": {
        "tori": [[4, 2], [4, 4], [5, 5], [7, 7], [8, 8]],
        "n_cells_max": 64,
    },
    "crt_census": {
        "tori": [[2, 3], [2, 5], [3, 4], [4, 5], [5, 6]],
        "pair_mask_pairs_max": 48,
    },
    "duality_exhaustive": {
        "tori": [[4, 2], [2, 4]],
        "masks": {"4,2": [7], "2,4": [26]},
    },
    "matched_pair_cuts_sampled": {
        "tori": [[4, 4], [4, 5], [5, 5], [4, 7]],
        "max_side": 2,
    },
    "gram_spot": {
        "tori": [[4, 4], [4, 5]],
        "max_side_gram": 2,
        "side3_cuts_per_torus": 8,
    },
    "aut_min_table": {
        "tori": [[4, 4], [5, 4], [5, 5], [5, 7], [7, 7], [8, 8], [4, 7]],
    },
    "uncertainty_census": {"n_cells_max": 10},
    "power_table": {
        "tori": [[4, 5], [5, 5], [5, 7], [7, 7]],
        "k_max": 4,
    },
    "frobenius_table": {
        "tori": [[5, 5], [5, 7], [7, 7]],
        "a_max": 2,
    },
    "weight_volume_census": {
        "tori": [[4, 2], [2, 4]],
        "n_cells_max_for_all_masks": 8,
        "extra_structured_masks": {"4,3": "all masks of weight <= 2",
                                   "5,5": "all masks of weight <= 2"},
    },
    "diagonal_aut_equiv": {"sides": [4,5,7,8]},
}


def _ratio(num, den):
    """Reduced exact integer pair ``num/den`` (no floats)."""
    f = Fraction(num, den)
    return [f.numerator, f.denominator]


def _product_pair(m, n):
    """The 2D Rule-150 product pair ``(p, p^{-1})`` on the ``m x n`` torus."""
    Pm = C.rule150_centered(m)
    Pn = C.rule150_centered(n)
    p = C.product_rule(Pm, Pn, m, n)
    q = C.product_rule(C.pinv(Pm, m), C.pinv(Pn, n), m, n)
    return p, q


def _k3(L):
    """``floor((L-1)/3)``: the intrinsic 1D radius of the Rule-150 inverse."""
    return (L - 1) // 3


# ---------------------------------------------------------------------------
# S1: declared conventions
# ---------------------------------------------------------------------------


def section_conventions():
    return {
        "lane": "round18_ca_2d",
        "field_ring": "GF(2) for rules/codes; Q for spectra",
        "torus": "Z_m x Z_n, N = m*n cells, indices mod m and mod n",
        "ring": "R_{m,n} = GF(2)[S,T]/(S^m+1, T^n+1); bit i*n+j <-> S^i T^j",
        "transfer_matrix": (
            "(P_p x)_(i,j) = sum_{(a,b) in supp p} x_(i+a, j+b); graph code "
            "C_P = {(x, P x)} on 2N labeled legs x_0..x_{N-1}, y_0..y_{N-1}"),
        "layer": (
            "one synchronous deterministic layer of rectangle radius (u, v) "
            "reads the box {(a,b) : min(a,m-a) <= u, min(b,n-b) <= v} "
            "(Moore-type product neighbourhood); arbitrary Boolean local rule, "
            "translation-invariant; tau = 0 is the identity"),
        "coordinates": [
            "tau (depth)", "U = max_s u_s", "V = max_s v_s",
            "Sigma_u = sum_s u_s", "Sigma_v = sum_s v_s",
            "A = (2U+1)(2V+1) tau (rectangle-time causal area)",
            "Omega = N sum_s (2u_s+1)(2v_s+1) (communication volume = wire count)",
            "V_st = N tau (spacetime volume)",
            "M_peak = N if tau >= 2 else 0 (peak interlayer memory)",
            "rho_rows(p) = max_{(i,j) in supp p} min(i, m-i)",
            "rho_cols(p) = max_{(i,j) in supp p} min(j, n-j)",
            "rho_iso(p) = max(rho_rows, rho_cols)",
            "Lambda_vol(p) = |supp p| (invariant under all relabelings)",
            "R_aut_row/R_aut_col/R_aut_iso/Vol_aut = minima over Aut(Z_m x Z_n)",
        ],
        "layout_group": (
            "Aut(Z_m x Z_n) = {phi(i,j) = (A i + C j mod m, B i + D j mod n)}; "
            "cell translations act trivially on circulant matrices, so the "
            "cell-relabeling orbit of T_p is {T_{phi(p)} : phi in Aut}; "
            "rule translations S^a T^b (output-leg twists) are NOT cell "
            "relabelings and are not used in the Aut coordinate"),
        "boundary_profile": (
            "B(T) = for every nonempty proper labeled subset A of the 2N legs, "
            "the exact eigenvalue multiset of rho_A(T) = Tr_{A^c}|T><T|/<T,T> "
            "over Q, zeros and multiplicities included"),
        "arithmetic": (
            "Python int bit masks, GF(2) linear algebra, exact integer Gram "
            "matrices and Faddeev-LeVerrier characteristic polynomials, "
            "fractions.Fraction only for ratio reduction; no float literal, "
            "no RNG, no clock, no third-party or sibling-lane import"),
        "status_labels": ["proved", "independently reproduced (bounded exact "
                          "certificate)", "conjectural", "refuted", "open"],
        "caps": CAPS,
        "no_floats_no_rng_no_clock_no_sibling_import": True,
        "startup_web_search_response_ids": ["my102yfohztp1j", "my102x2ffv99el",
                                            "my103av1nv3mwu", "my103h3e1iozb8",
                                            "my103xymu73ji0", "my1044uux4d514",
                                            "my104j5xb8pwux"],
        "startup_fetch_response_ids": ["my103nvghgbbc0", "my103mzvjzipur",
                                       "my1048vcexp8dx", "my104odg6yxhi5"],
    }


# ---------------------------------------------------------------------------
# S2: 2D dependency-cone bridge, exact costs, relabeling-robust weight bound
# ---------------------------------------------------------------------------


def section_cone_bridge():
    checks = []
    failures = []

    # (a) weight <= bounding rectangle volume: all masks on the declared small
    #     tori plus all weight <= 2 masks on the larger declared tori
    wv_checked = 0
    for (m, n) in CAPS["weight_volume_census"]["tori"]:
        N = m * n
        masks = range(1, 1 << N)
        for a in masks:
            w = C.weight(a)
            vol = C.bounding_volume(a, m, n)
            wv_checked += 1
            if vol < w:
                failures.append("weight_volume:%d,%d,%d" % (m, n, a))
    for key in CAPS["weight_volume_census"]["extra_structured_masks"]:
        m, n = (int(t) for t in key.split(","))
        N = m * n
        for i in range(N):
            for j in range(i + 1, N):
                a = (1 << i) | (1 << j)
                wv_checked += 1
                if C.bounding_volume(a, m, n) < C.weight(a):
                    failures.append("weight_volume_extra:%d,%d,%d" % (m, n, a))
        for i in range(N):
            a = 1 << i
            wv_checked += 1
            if C.bounding_volume(a, m, n) < 1:
                failures.append("weight_volume_extra1:%d,%d,%d" % (m, n, a))
    checks.append({"name": "weight_volume_bound", "checked": wv_checked,
                   "identity": "(2 rho_rows+1)(2 rho_cols+1) >= |supp p|"})

    # (b) cone subadditivity of both coordinate radii over all unit pairs on the
    #     4x2 and 2x4 tori (exhaustive)
    sub_checked = 0
    for (m, n) in ((4, 2), (2, 4)):
        N = m * n
        units = [a for a in range(1, 1 << N) if C.bis_unit(a, m, n)]
        for a in units:
            for b in units:
                ab = C.bmul(a, b, m, n)
                sub_checked += 1
                if C.rho_rows(ab, m, n) > C.rho_rows(a, m, n) + C.rho_rows(b, m, n):
                    failures.append("sub_rows:%d,%d,%d,%d" % (m, n, a, b))
                if C.rho_cols(ab, m, n) > C.rho_cols(a, m, n) + C.rho_cols(b, m, n):
                    failures.append("sub_cols:%d,%d,%d,%d" % (m, n, a, b))
    checks.append({"name": "cone_subadditivity_units", "checked": sub_checked,
                   "identity": "rho_x(p q) <= rho_x(p) + rho_x(q)"})

    # (c) all-mask pair cone subadditivity on the 4x2 torus, restricted to all
    #     masks of weight <= 2 (including all monomials)
    light = [a for a in range(1, 1 << 8) if C.weight(a) <= 2]
    allpair_checked = 0
    for a in light:
        for b in light:
            ab = C.bmul(a, b, 4, 2)
            allpair_checked += 1
            if C.rho_rows(ab, 4, 2) > C.rho_rows(a, 4, 2) + C.rho_rows(b, 4, 2):
                failures.append("lightpair_rows:%d,%d" % (a, b))
            if C.rho_cols(ab, 4, 2) > C.rho_cols(a, 4, 2) + C.rho_cols(b, 4, 2):
                failures.append("lightpair_cols:%d,%d" % (a, b))
    checks.append({"name": "cone_subadditivity_light_masks_4x2",
                   "checked": allpair_checked})

    # (d) exact single-layer attainment of every intrinsic coordinate, exact
    #     product-rule communication-volume minimum, and the dependency-cone
    #     volume V_cone = (2 Sigma_u + 1)(2 Sigma_v + 1)
    rows = []
    for (m, n) in [[4, 4], [4, 5], [5, 5], [5, 7], [7, 7]]:
        p, q = _product_pair(m, n)
        N = m * n
        for label, a in (("P_m x P_n", p), ("Q_m x Q_n", q)):
            r1 = C.rho_rows(a, m, n)
            r2 = C.rho_cols(a, m, n)
            vol = (2 * r1 + 1) * (2 * r2 + 1)
            omega_exact = N * (2 * r1 + 2 * r2 + 2)
            axis_split_ok = False
            if label == "P_m x P_n":
                # explicit two-layer axis split: row layer then column layer
                left = C.lift_row(C.rule150_centered(m), m, n)
                right = C.lift_col(C.rule150_centered(n), m, n)
                axis_split_ok = C.bmul(left, right, m, n) == a
                split_omega = N * ((2 * 1 + 1) * 1 + 1 * (2 * 1 + 1))
            else:
                left = C.lift_row(C.pinv(C.rule150_centered(m), m), m, n)
                right = C.lift_col(C.pinv(C.rule150_centered(n), n), m, n)
                axis_split_ok = C.bmul(left, right, m, n) == a
                split_omega = N * ((2 * r1 + 1) * 1 + 1 * (2 * r2 + 1))
            if not axis_split_ok or split_omega != omega_exact:
                failures.append("axis_split:%d,%d,%s" % (m, n, label))
            if omega_exact > N * vol:
                failures.append("omega_bound:%d,%d,%s" % (m, n, label))
            rows.append({
                "torus": [m, n], "side": label, "weight": C.weight(a),
                "rho_rows": r1, "rho_cols": r2,
                "one_layer_rectangle": [r1, r2],
                "V_cone_min": vol,
                "single_layer_volume": vol,
                "single_layer_Omega": N * vol,
                "Omega_min": omega_exact,
                "Omega_min_attained_by_axis_split": axis_split_ok,
                "Sigma_min": r1 + r2,
                "depth": 1, "V_min": N, "M_peak_min": 0,
                "Lambda_vol": C.weight(a),
                "cone_volume_ge_weight": vol >= C.weight(a),
            })
    checks.append({"name": "exact_intrinsic_costs", "rows": len(rows)})

    return {
        "all_ok": not failures,
        "failures": failures[:20],
        "failure_count": len(failures),
        "weight_volume_checks": wv_checked,
        "cone_unit_pair_checks": sub_checked,
        "cone_all_mask_pair_checks": allpair_checked,
        "cost_rows": rows,
        "subchecks": checks,
        "theorem": "R18CA2D-02",
        "statements": [
            "Sigma_u(C) >= rho_rows(p_M), Sigma_v(C) >= rho_cols(p_M) for every "
            "deterministic 2D layered presentation in layout M (all layers, "
            "linear or nonlinear)",
            "tau(C) >= max(ceil(rho_rows/u0), ceil(rho_cols/v0)) when every "
            "layer has u_s <= u0, v_s <= v0",
            "min over presentations of the dependency-cone volume "
            "V_cone = (2 Sigma_u+1)(2 Sigma_v+1) equals "
            "(2 rho_rows+1)(2 rho_cols+1) exactly; the minimum one-layer "
            "rectangle is (rho_rows, rho_cols) and Sigma_min = rho_rows+rho_cols",
            "Omega(C) >= N (2 rho_rows + 2 rho_cols + 1) always; for a product "
            "rule q(S) r(T) with rho_rows, rho_cols >= 1 the exact minimum is "
            "Omega_min = N (2 rho_rows + 2 rho_cols + 2), attained by the two "
            "axis-aligned layers (strictly cheaper than one rectangle layer)",
            "(2 rho_rows+1)(2 rho_cols+1) >= |supp p| with |supp p| invariant "
            "under every relabeling of cells (relabeling-robust volume bound)",
        ],
    }


# ---------------------------------------------------------------------------
# S3: transfer algebra (tensor product, projection, dilation, Aut, CRT)
# ---------------------------------------------------------------------------


def section_transfer_algebra():
    failures = []

    # (a) product unit criterion, exhaustive
    product_rows = []
    for (m, n) in CAPS["product_unit_criterion_exhaustive"]["tori"]:
        bad = 0
        cnt = 0
        for q in range(1, 1 << m):
            uq = C.pis_unit(q, m)
            for r in range(1, 1 << n):
                ur = C.pis_unit(r, n)
                p = C.product_rule(q, r, m, n)
                cnt += 1
                if C.bis_unit(p, m, n) != (uq and ur):
                    bad += 1
                if uq and ur:
                    qinv = C.pinv(q, m)
                    rinv = C.pinv(r, n)
                    if C.bmul(p, C.product_rule(qinv, rinv, m, n), m, n) != 1:
                        bad += 1
        product_rows.append({"torus": [m, n], "pairs": cnt, "failures": bad})
        if bad:
            failures.append("product_unit_criterion:%d,%d" % (m, n))

    # (b) projection (coarsening) census
    proj_ok = 0
    proj_unproj_ok = 0
    units_seen = 0
    rows_torus = []
    for (m, n) in CAPS["projection_census"]["tori"]:
        units = [a for a in range(1, 1 << (m * n)) if C.bis_unit(a, m, n)]
        units_seen += len(units)
        for a in units:
            q = C.binv(a, m, n)
            rp, rq = C.row_proj(a, m, n), C.row_proj(q, m, n)
            cp, cq = C.col_proj(a, m, n), C.col_proj(q, m, n)
            if not (C.pis_unit(rp, m) and C.pis_unit(cp, n)):
                failures.append("projection_unit:%d,%d,%d" % (m, n, a))
                continue
            if C.pmul(rp, rq, m) != 1 or C.pmul(cp, cq, n) != 1:
                failures.append("projection_inverse:%d,%d,%d" % (m, n, a))
                continue
            proj_ok += 1
            if C.rho1(rp, m) <= C.rho_rows(a, m, n) and C.rho1(cp, n) <= C.rho_cols(a, m, n):
                pass
            else:
                failures.append("projection_radius:%d,%d,%d" % (m, n, a))
        rows_torus.append({"torus": [m, n], "units": len(units)})
    # non-units may project to units (the converse fails)
    for (m, n) in ((4, 2), (2, 4)):
        for a in range(1, 1 << (m * n)):
            if C.bis_unit(a, m, n):
                continue
            if (C.pis_unit(C.row_proj(a, m, n), m)
                    and C.pis_unit(C.col_proj(a, m, n), n)):
                proj_unproj_ok += 1

    # (c) dilation lift census: iota(e) = (e mod m, e mod n) from R_L, L=lcm
    dilation_rows = []
    for (m, n) in CAPS["dilation_census"]["tori"]:
        L = m * n // gcd(m, n)
        if L > CAPS["dilation_census"]["l_max"]:
            continue
        bad = 0
        cnt = 0
        for q in range(1, 1 << L):
            if not C.pis_unit(q, L):
                continue
            cnt += 1
            img = C.diagonal_lift(q, L, 1, 1, m, n)
            if not C.bis_unit(img, m, n):
                bad += 1
                continue
            qinv = C.pinv(q, L)
            if C.bmul(img, C.diagonal_lift(qinv, L, 1, 1, m, n), m, n) != 1:
                bad += 1
            if C.weight(img) != C.weight(q):
                bad += 1
        dilation_rows.append({"torus": [m, n], "lcm": L, "units": cnt,
                              "failures": bad})
        if bad:
            failures.append("dilation:%d,%d" % (m, n))

    # (d) Aut census: phi(p q) = phi(p) phi(q), weight/inverse preservation
    aut_rows = []
    for (m, n) in CAPS["aut_census"]["tori"]:
        autos = C.automorphisms(m, n)
        N = m * n
        # mask list: all weight <= 2 masks plus all weight-1 products
        masks = []
        for i in range(N):
            masks.append(1 << i)
            masks.append((1 << i) | (1 << ((i + 1) % N)))
        bad = 0
        for M in autos:
            for a in masks:
                img = C.apply_aut(a, M, m, n)
                if C.weight(img) != C.weight(a):
                    bad += 1
            for a in masks[: min(len(masks), 8)]:
                for b in masks[: min(len(masks), 8)]:
                    if C.apply_aut(C.bmul(a, b, m, n), M, m, n) != C.bmul(
                            C.apply_aut(a, M, m, n), C.apply_aut(b, M, m, n), m, n):
                        bad += 1
        # inverse preservation on the unit list (small tori only)
        inv_bad = 0
        if N <= 12:
            units = [a for a in range(1, 1 << N) if C.bis_unit(a, m, n)]
            for a in units:
                q = C.binv(a, m, n)
                for M in autos:
                    if C.apply_aut(q, M, m, n) != C.binv(C.apply_aut(a, M, m, n), m, n):
                        inv_bad += 1
        aut_rows.append({"torus": [m, n], "aut_size": len(autos),
                         "homomorphism_failures": bad,
                         "inverse_failures": inv_bad})
        if bad or inv_bad:
            failures.append("aut:%d,%d" % (m, n))

    # (e) CRT cyclic reduction for gcd(m,n) = 1
    crt_rows = []
    for (m, n) in CAPS["crt_census"]["tori"]:
        L = m * n
        if gcd(m, n) != 1:
            continue
        # cell (i,j) -> unique e mod L with e = i mod m, e = j mod n
        tab = {}
        for e in range(L):
            tab[(e % m, e % n)] = e
        bad = 0
        checked = 0
        lim = CAPS["crt_census"]["pair_mask_pairs_max"]
        masks = [a for a in range(1, min(1 << L, 1 << 8))]
        for a in masks[:lim]:
            for b in masks[:lim]:
                ab = C.bmul(a, b, m, n)
                # images in R_L
                ia = 0
                for k in C.support(a):
                    i, j = divmod(k, n)
                    ia ^= 1 << tab[(i, j)]
                ib = 0
                for k in C.support(b):
                    i, j = divmod(k, n)
                    ib ^= 1 << tab[(i, j)]
                iab = 0
                for k in C.support(ab):
                    i, j = divmod(k, n)
                    iab ^= 1 << tab[(i, j)]
                checked += 1
                if C.pmul(ia, ib, L) != iab:
                    bad += 1
        # radii differ: exhibit a mask whose 2D and 1D radii differ
        example = None
        for a in masks:
            ia = 0
            for k in C.support(a):
                i, j = divmod(k, n)
                ia ^= 1 << tab[(i, j)]
            if C.rho_iso(a, m, n) != C.rho1(ia, L):
                example = {"mask": a, "rho_iso_2d": C.rho_iso(a, m, n),
                           "rho_1d": C.rho1(ia, L)}
                break
        crt_rows.append({"torus": [m, n], "cyclic_order": L,
                         "product_checks": checked, "failures": bad,
                         "radius_metric_differs_example": example})
        if bad:
            failures.append("crt:%d,%d" % (m, n))

    # (f) local-ring observation for 2-power sides: when m and n are both
    #     powers of 2 the ring R_{m,n} is local (x^m+1 = (x+1)^m), so a mask is
    #     a unit iff its total weight is odd (iff a(1,1) = 1)
    local_rows = []
    for (m, n) in ((2, 2), (4, 2), (2, 4)):
        bad = 0
        for a in range(1, 1 << (m * n)):
            if C.bis_unit(a, m, n) != (C.weight(a) % 2 == 1):
                bad += 1
        local_rows.append({"torus": [m, n], "failures": bad})
        if bad:
            failures.append("local_ring:%d,%d" % (m, n))

    return {
        "all_ok": not failures,
        "failures": failures[:20],
        "failure_count": len(failures),
        "product_unit_criterion_rows": product_rows,
        "projection_census": {"units_checked": proj_ok,
                              "torus_rows": rows_torus,
                              "non_units_with_unit_projections": proj_unproj_ok},
        "dilation_rows": dilation_rows,
        "aut_rows": aut_rows,
        "crt_rows": crt_rows,
        "local_ring_rows": local_rows,
        "theorem": "R18CA2D-03",
    }


# ---------------------------------------------------------------------------
# S4: matched complete labeled boundary spectra in 2D
# ---------------------------------------------------------------------------


def _lambda_pair_check(a, b, m, n, cuts):
    N = m * n
    rows_a = C.code_rows(a, m, n)
    rows_b = C.code_rows(b, m, n)
    bad = 0
    for A in cuts:
        if C.code_lambda_rows(rows_a, N, A) != C.code_lambda_rows(rows_b, N, A):
            bad += 1
    return bad


def section_matched_spectra():
    failures = []

    # (a) exhaustive duality certificate on genuinely 2D units at N = 8
    dual_rows = []
    for (m, n) in CAPS["duality_exhaustive"]["tori"]:
        N = m * n
        key = "%d,%d" % (m, n)
        for a in CAPS["duality_exhaustive"]["masks"][key]:
            if not C.bis_unit(a, m, n):
                failures.append("duality_mask_not_unit:%d,%d,%d" % (m, n, a))
                continue
            q = C.binv(a, m, n)
            qd = C.brev(q, m, n)              # mask of (P^T)^{-1} = P^perp
            symmetric = C.brev(a, m, n) == a
            rows_a = C.code_rows(a, m, n)
            rows_d = C.code_rows(qd, m, n)
            bad = 0
            cnt = 0
            full = (1 << (2 * N)) - 1
            for A in range(1, full):
                cnt += 1
                if C.code_lambda_rows(rows_a, N, A) != C.code_lambda_rows(rows_d, N, A):
                    bad += 1
            uses_rows = len(set(k // n for k in C.support(a))) > 1
            uses_cols = len(set(k % n for k in C.support(a))) > 1
            dual_rows.append({
                "torus": [m, n], "mask": a, "weight": C.weight(a),
                "rho_rows": C.rho_rows(a, m, n), "rho_cols": C.rho_cols(a, m, n),
                "genuinely_2d": uses_rows and uses_cols,
                "symmetric": symmetric, "self_inverse": q == a,
                "cuts": cnt, "mismatches": bad,
            })
            if bad:
                failures.append("duality:%d,%d,%d" % (m, n, a))

    # (b) sampled small-side labeled cuts for the matched product pairs
    sampled_rows = []
    for (m, n) in CAPS["matched_pair_cuts_sampled"]["tori"]:
        N = m * n
        p, q = _product_pair(m, n)
        if p == q:
            sampled_rows.append({"torus": [m, n], "degenerate_self_inverse": True,
                                 "cuts": 0, "mismatches": 0})
            continue
        cuts = C.small_side_cuts(N, CAPS["matched_pair_cuts_sampled"]["max_side"])
        bad = _lambda_pair_check(p, q, m, n, cuts)
        sampled_rows.append({"torus": [m, n], "cuts": len(cuts),
                             "mismatches": bad, "distinct_pair": p != q,
                             "weight_p": C.weight(p), "weight_q": C.weight(q)})
        if bad:
            failures.append("matched_cuts:%d,%d" % (m, n))

    # (c) exact Gram / characteristic-polynomial spot checks
    gram_rows = []
    for (m, n) in CAPS["gram_spot"]["tori"]:
        N = m * n
        p, q = _product_pair(m, n)
        cuts = C.small_side_reps(N, CAPS["gram_spot"]["max_side_gram"])
        side3 = []
        nside = CAPS["gram_spot"]["side3_cuts_per_torus"]
        base = 0
        while len(side3) < nside and base < 2 * N:
            triple = [base % (2 * N), (base + 1) % (2 * N), (base + 5) % (2 * N)]
            if len(set(triple)) == 3:
                side3.append(C.leg_mask(triple, N))
            base += 1
        allcuts = cuts + side3
        bad_flat = 0
        bad_rank = 0
        bad_equal = 0
        bad_lambda = 0
        rows_p = C.code_rows(p, m, n)
        rows_q = C.code_rows(q, m, n)
        for A in allcuts:
            lam_p = C.code_lambda_rows(rows_p, N, A)
            lam_q = C.code_lambda_rows(rows_q, N, A)
            if lam_p != lam_q:
                bad_lambda += 1
            Gp, dimLp, size = C.gram_matrix(p, m, n, A)
            Gq, dimLq, _ = C.gram_matrix(q, m, n, A)
            cp = C.charpoly_int(Gp)
            cq = C.charpoly_int(Gq)
            if cp != cq:
                bad_equal += 1
            if not C.flat_charpoly_ok(cp, size, lam_p, N):
                bad_flat += 1
            if C.rank_int(Gp) != (1 << lam_p):
                bad_rank += 1
        gram_rows.append({"torus": [m, n], "cuts": len(allcuts),
                          "lambda_mismatches": bad_lambda,
                          "charpoly_mismatches": bad_equal,
                          "flat_charpoly_failures": bad_flat,
                          "rank_failures": bad_rank})
        if bad_flat or bad_rank or bad_equal or bad_lambda:
            failures.append("gram:%d,%d" % (m, n))

    return {
        "all_ok": not failures,
        "failures": failures,
        "duality_exhaustive_rows": dual_rows,
        "matched_pair_sampled_cuts": sampled_rows,
        "gram_spot_rows": gram_rows,
        "theorem": "R18CA2D-04",
        "statements": [
            "for every invertible symmetric N x N matrix P over GF(2): "
            "lambda_{C_P}(A) = lambda_{C_{P^{-1}}}(A) on every one of the "
            "2^{2N}-2 labeled cuts; the flat Gram spectrum gives B(T_P) = "
            "B(T_{P^{-1}}) exactly, with T_P != T_{P^{-1}} whenever P != P^{-1}",
            "duality: C_P^perp = C_{(P^T)^{-1}}, so non-symmetric units pair "
            "with the transpose-inverse partner (labeled equality not claimed)",
        ],
    }


# ---------------------------------------------------------------------------
# S5: row/column projection and the 2D width-uncertainty theorem
# ---------------------------------------------------------------------------


def section_uncertainty():
    failures = []
    checked = 0
    sharp = 0
    for (m, n) in CAPS["projection_census"]["tori"]:
        units = [a for a in range(1, 1 << (m * n)) if C.bis_unit(a, m, n)]
        for a in units:
            q = C.binv(a, m, n)
            rp, rq = C.row_proj(a, m, n), C.row_proj(q, m, n)
            cp, cq = C.col_proj(a, m, n), C.col_proj(q, m, n)
            rm, rn = C.rho1(rp, m), C.rho1(rq, m)
            cm, cn = C.rho1(cp, n), C.rho1(cq, n)
            nonmono_r = C.weight(rp) > 1
            nonmono_c = C.weight(cp) > 1
            checked += 1
            if nonmono_r and (rm + rn) < (m + 1) // 2:
                failures.append("unc_row:%d,%d,%d" % (m, n, a))
            if nonmono_c and (cm + cn) < (n + 1) // 2:
                failures.append("unc_col:%d,%d,%d" % (m, n, a))
            if nonmono_r and (rm + rn) == (m + 1) // 2:
                sharp += 1
            if C.rho_rows(a, m, n) + C.rho_rows(q, m, n) < (rm + rn if nonmono_r else 0):
                failures.append("proj_radius_order:%d,%d,%d" % (m, n, a))
    # sharpness on the product family (all 3 not dividing m, n)
    sharp_rows = []
    for (m, n) in CAPS["product_family_rows"]["tori"]:
        if m % 3 == 0 or n % 3 == 0:
            continue
        p, q = _product_pair(m, n)
        r = C.rho_rows(p, m, n) + C.rho_rows(q, m, n)
        c = C.rho_cols(p, m, n) + C.rho_cols(q, m, n)
        expected_r = (m + 1) // 2
        expected_c = (n + 1) // 2
        sharp_rows.append({"torus": [m, n], "rho_rows_sum": r,
                           "ceil_m_over_2": expected_r, "sharp_row": r == expected_r,
                           "rho_cols_sum": c, "ceil_n_over_2": expected_c,
                           "sharp_col": c == expected_c})
        if r != expected_r or c != expected_c:
            failures.append("unc_sharp:%d,%d" % (m, n))
    # honest non-implication: Aut-minimised radii do NOT satisfy the bound
    nonimp = []
    for (m, n) in CAPS["aut_min_table"]["tori"]:
        if m % 3 == 0 or n % 3 == 0:
            continue
        p, q = _product_pair(m, n)
        autos = C.automorphisms(m, n)
        prof_p = C.aut_radii_profile(p, m, n, autos)
        prof_q = C.aut_radii_profile(q, m, n, autos)
        s = prof_p["R_aut_row"] + prof_q["R_aut_row"]
        nonimp.append({"torus": [m, n], "R_aut_row_sum": s,
                       "ceil_m_over_2": (m + 1) // 2,
                       "violates_aut_variant": s < (m + 1) // 2})
    return {
        "all_ok": not failures,
        "failures": failures[:20],
        "failure_count": len(failures),
        "unit_checks": checked,
        "sharp_layout_fixed_units": sharp,
        "product_sharpness_rows": sharp_rows,
        "aut_variant_non_implication": nonimp,
        "theorem": "R18CA2D-05",
    }


# ---------------------------------------------------------------------------
# S6: extensive 2D separation and layout-invariant coordinates
# ---------------------------------------------------------------------------


def section_separation():
    failures = []
    rows = []
    for (m, n) in CAPS["product_family_rows"]["tori"]:
        if m % 3 == 0 or n % 3 == 0:
            continue
        p, q = _product_pair(m, n)
        N = m * n
        if C.bmul(p, q, m, n) != 1:
            failures.append("product_inverse:%d,%d" % (m, n))
            continue
        rp1, rp2 = C.rho_rows(p, m, n), C.rho_cols(p, m, n)
        rq1, rq2 = C.rho_rows(q, m, n), C.rho_cols(q, m, n)
        wp, wq = C.weight(p), C.weight(q)
        # exact one-dimensional reference radii
        km, kn = _k3(m), _k3(n)
        if (rp1, rp2) != (1, 1) or (rq1, rq2) != ((m - 1) // 2, (n - 1) // 2):
            failures.append("product_radii:%d,%d" % (m, n))
        if (wp, wq) != (9, (2 * km + 1) * (2 * kn + 1)):
            failures.append("product_weights:%d,%d" % (m, n, wp, wq))
        omega_p = N * (2 * rp1 + 2 * rp2 + 2)
        omega_q = N * (2 * rq1 + 2 * rq2 + 2)
        vcone_p = (2 * rp1 + 1) * (2 * rp2 + 1)
        vcone_q = (2 * rq1 + 1) * (2 * rq2 + 1)
        rows.append({
            "torus": [m, n], "cells": N,
            "degenerate_self_inverse": p == q,
            "rho_rows": [rp1, rq1], "rho_cols": [rp2, rq2],
            "rho_iso": [max(rp1, rp2), max(rq1, rq2)],
            "weight": [wp, wq],
            "V_cone_min": [vcone_p, vcone_q],
            "V_cone_ratio": _ratio(vcone_q, vcone_p),
            "single_layer_volume": [vcone_p, vcone_q],
            "single_layer_Omega": [N * vcone_p, N * vcone_q],
            "Omega_min": [omega_p, omega_q],
            "Omega_ratio": _ratio(omega_q, omega_p),
            "depth_uncapped": [1, 1], "V_uncapped": [N, N],
            "M_peak_uncapped": [0, 0],
            "depth_cap_1_1": [1, max((m - 1) // 2, (n - 1) // 2)],
            "V_cap_1_1_lower_Q": N * max((m - 1) // 2, (n - 1) // 2),
            "Omega_weight_bound": [N * wp, N * wq],
            "k3": [km, kn],
        })

    # layout-invariant (Aut-minimised) exact table on small tori
    aut_rows = []
    for (m, n) in CAPS["aut_min_table"]["tori"]:
        if m % 3 == 0 or n % 3 == 0:
            continue
        p, q = _product_pair(m, n)
        autos = C.automorphisms(m, n)
        prof_p = C.aut_radii_profile(p, m, n, autos)
        prof_q = C.aut_radii_profile(q, m, n, autos)
        N = m * n
        km, kn = _k3(m), _k3(n)
        exp_vol_q = (2 * km + 1) * (2 * kn + 1)
        row = {
            "torus": [m, n], "aut_size": len(autos),
            "P_profile": prof_p, "Q_profile": prof_q,
            "Omega_aut_min": [
                N * (2 * prof_p["R_aut_row"] + 2 * prof_p["R_aut_col"] + 2),
                N * (2 * prof_q["R_aut_row"] + 2 * prof_q["R_aut_col"] + 2)],
            "Omega_aut_ratio": _ratio(
                2 * prof_q["R_aut_row"] + 2 * prof_q["R_aut_col"] + 2,
                2 * prof_p["R_aut_row"] + 2 * prof_p["R_aut_col"] + 2),
            "V_cone_aut_ratio": _ratio(prof_q["Vol_aut"], prof_p["Vol_aut"]),
            "volume_bound_attained_Q": prof_q["Vol_aut"] == exp_vol_q,
        }
        if m == n:
            row["R_aut_iso_Q"] = prof_q["R_aut_iso"]
            row["expected_k3"] = km
            if prof_q["R_aut_iso"] != km or prof_p["R_aut_iso"] != 1:
                failures.append("aut_iso:%d,%d" % (m, n))
        if prof_q["Vol_aut"] != exp_vol_q:
            failures.append("aut_volume:%d,%d" % (m, n))
        aut_rows.append(row)

    return {
        "all_ok": not failures,
        "failures": failures[:20],
        "failure_count": len(failures),
        "product_rows": rows,
        "aut_min_rows": aut_rows,
        "theorem": "R18CA2D-06",
        "ties": [
            "uncapped depth 1 for both sides",
            "uncapped spacetime volume N = m*n for both sides",
            "uncapped depth-1 peak interlayer memory 0 for both sides",
        ],
        "honest_negatives": [
            "the single rectangle layer is NOT communication-volume optimal: "
            "the two axis layers give Omega_min = N(2 rho_rows+2 rho_cols+2) < "
            "N(2 rho_rows+1)(2 rho_cols+1) for rho_rows, rho_cols >= 1",
            "consequently the intrinsic Omega separation of the product pair on "
            "an L x L torus is (4k+2)/6 = (2k+1)/3 with k = floor((L-1)/3), "
            "which equals the intrinsic Omega ratio of the 1D-reducible lifted "
            "pair -- no quadratic Omega separation is claimed",
        ],
    }


# ---------------------------------------------------------------------------
# S7: 2D dimension dichotomy (1D-reducible vs genuinely 2D rules)
# ---------------------------------------------------------------------------


def section_dichotomy():
    failures = []
    lifted_rows = []
    # lifted 1D pairs on the m x n torus: support in row 0
    for (m, n) in CAPS["product_family_rows"]["tori"]:
        if m % 3 == 0:
            continue
        N = m * n
        Pm = C.rule150_centered(m)
        Qm = C.pinv(Pm, m)
        lp = C.lift_row(Pm, m, n)
        lq = C.lift_row(Qm, m, n)
        if C.bmul(lp, lq, m, n) != 1:
            failures.append("lifted_inverse:%d,%d" % (m, n))
            continue
        r1 = C.rho_rows(lp, m, n)
        r2 = C.rho_cols(lp, m, n)
        s1 = C.rho_rows(lq, m, n)
        s2 = C.rho_cols(lq, m, n)
        omega_p = N * (2 * r1 + 1) * (2 * r2 + 1)
        omega_q = N * (2 * s1 + 1) * (2 * s2 + 1)
        lifted_rows.append({
            "torus": [m, n], "cells": N,
            "rho_rows": [r1, s1], "rho_cols": [r2, s2],
            "second_coordinate_zero": (r2 == 0 and s2 == 0),
            "Omega_min": [omega_p, omega_q],
            "Omega_ratio": _ratio(omega_q, omega_p),
            "reduces_to_1d_ring": m,
            "one_d_omega": [m * (2 * C.rho1(Pm, m) + 1),
                            m * (2 * C.rho1(Qm, m) + 1)],
            "two_d_equals_n_times_one_d": (
                omega_p == n * m * (2 * C.rho1(Pm, m) + 1)
                and omega_q == n * m * (2 * C.rho1(Qm, m) + 1)),
        })
        if (r1, r2) != (1, 0) or s2 != 0 or s1 != (m - 1) // 2:
            failures.append("lifted_radii:%d,%d" % (m, n))
        if omega_p != N * 3 or omega_q != N * (2 * ((m - 1) // 2) + 1):
            failures.append("lifted_omega:%d,%d" % (m, n))

    # diagonal dilation is Aut-equivalent to the lifted 1D rule on square tori
    diag_rows = []
    for L in CAPS["diagonal_aut_equiv"]["sides"]:
        if L % 3 == 0:
            continue
        PL = C.rule150_centered(L)
        QL = C.pinv(PL, L)
        dP = C.diagonal_lift(PL, L, 1, 1, L, L)
        dQ = C.diagonal_lift(QL, L, 1, 1, L, L)
        if C.bmul(dP, dQ, L, L) != 1:
            failures.append("diag_inverse:%d" % L)
            continue
        autos = C.automorphisms(L, L)
        prof = C.aut_radii_profile(dP, L, L, autos)
        # verify exact Aut-equivalence by explicit search
        liftP = C.lift_row(PL, L, L)
        found = None
        for M in autos:
            if C.apply_aut(liftP, M, L, L) == dP:
                found = M
                break
        diag_rows.append({
            "torus": [L, L], "masks_equal_aut_image": found is not None,
            "aut_witness": list(found) if found else None,
            "R_aut_profile": prof,
        })
        if found is None or prof["R_aut_col"] != 0:
            failures.append("diag_aut:%d" % L)

    # the product rule is NOT 1D-reducible: min_Aut rho_rows = 1 > 0
    # (tori with a side <= 3 are excluded: m = 2 degenerates because S^-1 = S
    #  gives P_2 = 1, and 3 | m makes P_m a zero divisor)
    irr_rows = []
    for (m, n) in CAPS["aut_min_table"]["tori"]:
        if m % 3 == 0 or n % 3 == 0 or m < 4 or n < 4:
            continue
        p, _q = _product_pair(m, n)
        autos = C.automorphisms(m, n)
        prof = C.aut_radii_profile(p, m, n, autos)
        irr_rows.append({"torus": [m, n], "R_aut_row": prof["R_aut_row"],
                         "R_aut_col": prof["R_aut_col"],
                         "irreducible": prof["R_aut_row"] > 0 and prof["R_aut_col"] > 0})
        if prof["R_aut_row"] == 0 or prof["R_aut_col"] == 0:
            failures.append("product_reducible:%d,%d" % (m, n))

    # separation-strength comparison on square tori: the dependency-cone volume
    # V_cone (equivalently |supp p| intrinsically) is the quadratic coordinate;
    # the communication volume Omega is only linear in the side and coincides
    # intrinsically for the product and lifted families
    strength_rows = []
    for L in (4, 5, 7, 8):
        if L % 3 == 0:
            continue
        k = _k3(L)
        lifted_ratio = _ratio(2 * k + 1, 3)
        product_ratio = _ratio((2 * k + 1) * (2 * k + 1), 9)
        strength_rows.append({
            "side": L, "cells": L * L, "k": k,
            "lifted_V_cone_ratio": lifted_ratio,
            "product_V_cone_ratio": product_ratio,
            "lifted_Omega_ratio_intrinsic": _ratio(2 * k + 1, 3),
            "product_Omega_ratio_intrinsic": _ratio(4 * k + 2, 6),
            "gain_of_product_over_lifted_V_cone": _ratio(
                ((2 * k + 1) * (2 * k + 1)) * 3, 9 * (2 * k + 1)),
        })

    return {
        "all_ok": not failures,
        "failures": failures[:20],
        "failure_count": len(failures),
        "lifted_rows": lifted_rows,
        "diagonal_rows": diag_rows,
        "irreducibility_rows": irr_rows,
        "strength_rows": strength_rows,
        "theorem": "R18CA2D-07",
    }


# ---------------------------------------------------------------------------
# S8: repeated execution (powers) and Frobenius no-go
# ---------------------------------------------------------------------------


def section_powers():
    failures = []
    power_rows = []
    for (m, n) in CAPS["power_table"]["tori"]:
        if m % 3 == 0 or n % 3 == 0:
            continue
        p, q = _product_pair(m, n)
        N = m * n
        seq = []
        for k in range(1, CAPS["power_table"]["k_max"] + 1):
            pk = C.bpow(p, k, m, n)
            qk = C.bpow(q, k, m, n)
            Pm = C.ppow(C.rule150_centered(m), k, m)
            Pn = C.ppow(C.rule150_centered(n), k, n)
            if pk != C.product_rule(Pm, Pn, m, n):
                failures.append("power_factor:%d,%d,%d" % (m, n, k))
            if C.bmul(pk, qk, m, n) != 1:
                failures.append("power_inverse:%d,%d,%d" % (m, n, k))
            r1 = C.rho_rows(pk, m, n)
            r2 = C.rho_cols(pk, m, n)
            linear_regime = k <= min((m - 1) // 2, (n - 1) // 2)
            if linear_regime and (r1, r2) != (k, k):
                failures.append("power_radii:%d,%d,%d:%d,%d" % (m, n, k, r1, r2))
            seq.append({"k": k, "rho_rows": r1, "rho_cols": r2,
                        "linear_regime": linear_regime,
                        "single_layer_Omega": N * (2 * r1 + 1) * (2 * r2 + 1),
                        "Omega_min": (N * (2 * r1 + 2 * r2 + 2)
                                      if r1 >= 1 and r2 >= 1
                                      else N * (2 * r1 + 1) * (2 * r2 + 1)),
                        "weight": [C.weight(pk), C.weight(qk)]})
        power_rows.append({"torus": [m, n], "cells": N, "rows": seq})

    # matched labeled spectra at powers k = 2 and 3 (sampled cuts)
    power_spectra = []
    for (m, n) in ((4, 5), (5, 5)):
        p, q = _product_pair(m, n)
        N = m * n
        cuts = C.small_side_cuts(N, 2)
        for k in (1, 2, 3):
            pk = C.bpow(p, k, m, n)
            qk = C.bpow(q, k, m, n)
            bad = _lambda_pair_check(pk, qk, m, n, cuts)
            power_spectra.append({"torus": [m, n], "k": k, "cuts": len(cuts),
                                  "mismatches": bad})
            if bad:
                failures.append("power_spectra:%d,%d,%d" % (m, n, k))

    # Frobenius: p^{2^a} is the (2^a, 2^a) decimation for odd m, n, hence an
    # Aut element, hence all Aut-invariant coordinates are constant
    frob_rows = []
    for (m, n) in CAPS["frobenius_table"]["tori"]:
        if m % 3 == 0 or n % 3 == 0:
            continue
        if m % 2 == 0 or n % 2 == 0:
            continue
        p, q = _product_pair(m, n)
        autos = C.automorphisms(m, n)
        base_p = C.aut_radii_profile(p, m, n, autos)
        base_q = C.aut_radii_profile(q, m, n, autos)
        row = {"torus": [m, n], "base_P": base_p, "base_Q": base_q, "powers": []}
        for a in range(1, CAPS["frobenius_table"]["a_max"] + 1):
            k = 1 << a
            pk = C.bpow(p, k, m, n)
            qk = C.bpow(q, k, m, n)
            if pk != C.bdec(p, k % m, k % n, m, n):
                failures.append("frob_dec:%d,%d,%d" % (m, n, a))
            if qk != C.bdec(q, k % m, k % n, m, n):
                failures.append("frob_dec_q:%d,%d,%d" % (m, n, a))
            prof_p = C.aut_radii_profile(pk, m, n, autos)
            prof_q = C.aut_radii_profile(qk, m, n, autos)
            same = (prof_p == base_p) and (prof_q == base_q)
            row["powers"].append({"a": a, "k": k, "P_profile": prof_p,
                                  "Q_profile": prof_q,
                                  "invariant_under_frobenius": same})
            if not same:
                failures.append("frob_invariance:%d,%d,%d" % (m, n, a))
        frob_rows.append(row)

    return {
        "all_ok": not failures,
        "failures": failures[:20],
        "failure_count": len(failures),
        "power_rows": power_rows,
        "power_spectra_rows": power_spectra,
        "frobenius_rows": frob_rows,
        "theorem": "R18CA2D-08",
    }


# ---------------------------------------------------------------------------
# S9: obstruction / negative / open register
# ---------------------------------------------------------------------------


def section_obstructions():
    register = [
        {"id": "O1", "status": "proved scoped no-go",
         "statement": "any function of the complete labeled boundary spectrum "
                      "B(T) agrees on the matched 2D product pairs "
                      "T_{P_m x P_n} and T_{Q_m x Q_n} while every causal "
                      "coordinate differs (transferred from R18CA-06 through "
                      "the 2D duality + flat-spectrum theorem R18CA2D-04)"},
        {"id": "O2", "status": "proved bridge, not through B",
         "statement": "the 2D dependency-cone bridge R18CA2D-02 holds for "
                      "arbitrary deterministic (nonlinear) 2D layers and is a "
                      "causal-cone containment inequality, never a static "
                      "obstruction identification"},
        {"id": "O3", "status": "proved honest ties",
         "statement": "without a scale cap the 2D product pair ties in depth "
                      "(1), spacetime volume (N) and depth-1 peak interlayer "
                      "memory (0); the separation lives in the causal "
                      "rectangle, communication volume, range-capped depth and "
                      "the layout-invariant volume"},
        {"id": "O4", "status": "proved no-go (scope)",
         "statement": "for gcd(m,n) = 1 the torus group is cyclic and the 2D "
                      "rule is a 1D rule under the CRT relabeling (R18CA2D-03); "
                      "no genuine 2D phenomenon exists and the 2D cost vector "
                      "is a new metric on the same 1D ring"},
        {"id": "O5", "status": "proved no-go (scope)",
         "statement": "every 1D-reducible (coordinate-independent after "
                      "relabeling) rule, including all primitive-direction "
                      "dilation lifts, has one zero coordinate radius and its "
                      "2D cost vector equals the 1D vector; on an L x L torus "
                      "its Omega separation ratio is Theta(L) = Theta(sqrt N). "
                      "The product rule is not reducible and gives Theta(L^2)"},
        {"id": "O6", "status": "open",
         "statement": "no all-m,n closed form for the exact Aut-minimised "
                      "radius R_aut_iso on unbalanced tori (only the volume "
                      "lower bound and exact attainment on square tori); the "
                      "exact layout-invariant minimum over the full symmetric "
                      "group S_N of cells is open"},
        {"id": "O7", "status": "open",
         "statement": "no nonlinear 2D matched pair with a causal separation "
                      "is constructed; no 2D partitioned/Margolus result beyond "
                      "the transferred 1D affine collapse; no exact 2D "
                      "radius-one depth theorem"},
        {"id": "O8", "status": "proved non-implication",
         "statement": "the fixed-layout 2D width uncertainty "
                      "rho_rows(p)+rho_rows(p^{-1}) >= ceil(m/2) does NOT hold "
                      "for the Aut-minimised radii (certified counterexamples "
                      "in section_uncertainty.aut_variant_non_implication)"},
        {"id": "O9", "status": "bounded caps",
         "statement": "every finite scan is capped as declared in CAPS; no "
                      "bounded scan is promoted to an unbounded theorem"},
        {"id": "O10", "status": "scope warning",
         "statement": "no quantum/SR/physics claim, no biological/agency claim, "
                      "no geometric-price separator, no matrix-multiplication "
                      "connection, and no identification of static "
                      "boundary-spectrum obstructions with causal complexity"},
    ]
    open_questions = [
        "exact Aut-minimised radius on unbalanced tori (m != n)",
        "exact causal cost of general 2D circulant units beyond the product, "
        "dilation and lifted families",
        "nonlinear 2D matched pairs with differing causal costs",
        "2D partitioned (block) CA: block sizes >= 3 and torus block partitions",
        "2D radius-one depth for Q_m x Q_n (only lower bounds are proved here)",
        "exact intrinsic 2D minimum of Omega over all non-identity units",
        "whether any 2D geometric price separates a matched-spectrum pair",
    ]
    return {"register": register, "open_questions": open_questions,
            "register_count": len(register)}


# ---------------------------------------------------------------------------
# S10: primary provenance
# ---------------------------------------------------------------------------


def section_sources():
    return [
        {
            "id": "HSMR2019",
            "citation": "D. Hernandez Serrano, A. Martin del Rey, 'A closed "
                        "formula for the inverse of a reversible cellular "
                        "automaton with (2R+1)-cyclic rule', Applied "
                        "Mathematics and Computation 357 (2019) 23-34",
            "doi": "10.1016/j.amc.2019.03.060",
            "url": "https://gredos.usal.es/bitstream/handle/10366/161854/"
                   "06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1",
            "response_id": "my104odg6yxhi5",
            "used_for": "Theorem 1 / Theorem 2: the inverse transition "
                        "dipolynomial of a reversible (2R+1)-cyclic rule with "
                        "periodic boundary conditions and (N,n)=1 is "
                        "D_b/N(x^N) mod x^n-1; the R=1 specialisation is the "
                        "Rule-150 inverse used for the 1D factor of the "
                        "product family",
            "caveats": "repository (GREDOS) PDF copy of the journal article; "
                       "the 1D radii formulas used here are re-proved "
                       "self-containedly in notes.md (Section 2) and do not "
                       "depend on the paper",
        },
        {
            "id": "BEAURKARI2020",
            "citation": "P. Beaur, J. Kari, 'Decidability in Group Shifts and "
                        "Group Cellular Automata', MFCS 2020, LIPIcs vol. 170, "
                        "Art. No. 12, pp. 12:1-12:13",
            "doi": "10.4230/LIPIcs.MFCS.2020.12",
            "url": "https://drops.dagstuhl.de/storage/00lipics/lipics-vol170-"
                   "mfcs2020/LIPIcs.MFCS.2020.12/LIPIcs.MFCS.2020.12.pdf",
            "response_id": "my1048vcexp8dx",
            "used_for": "background: group cellular automata over finite "
                        "abelian groups in arbitrary dimension d; injectivity "
                        "and surjectivity are decidable for group CA in every "
                        "dimension (Theorem 21 in the paper's numbering), in "
                        "contrast with general 2D CA (undecidable reversibility, "
                        "Kari 1990 as cited there)",
            "caveats": "refereed conference paper; background only, no "
                       "theorem of it is used as a premise",
        },
        {
            "id": "KARI2024",
            "citation": "J. Kari, 'Cellular Automata' lecture notes, University "
                        "of Turku, Spring 2024",
            "url": "https://users.utu.fi/jkari/wp-content/uploads/sites/"
                   "1251/2023/12/fullnotes.pdf",
            "response_id": "my103nvghgbbc0",
            "used_for": "definitions and notation: d-dimensional CA on Z^d, "
                        "Moore neighbourhood M^d_r of size (2r+1)^d and von "
                        "Neumann neighbourhood V^d_r (Section 1.4), minimal "
                        "neighbourhood / dummy neighbours (Proposition 2), "
                        "reversible CA (Section 2.2), partitioned CA and "
                        "Margolus neighbourhood (Sections 4.1-4.2)",
            "caveats": "unrefereed lecture notes; infinite-shift setting; the "
                       "finite-torus model used here is declared separately",
        },
        {
            "id": "BOJIC2026",
            "citation": "A. Bojic, 'Semisimple-Unipotent Decomposition and the "
                        "Exact Order of a Linear Cellular Automaton over F_2', "
                        "arXiv:2611.33216v1 [nlin.CG]",
            "url": "https://borowiecki.dev/pdf/2611.33216",
            "response_id": "my103mzvjzipur",
            "used_for": "background and cross-check: quotient-ring "
                        "representation R_n = F_2[x]/(x^n-1) with evolution "
                        "operator = multiplication by the local-rule "
                        "polynomial (Theorem 4.7), invertibility iff gcd(G, "
                        "x^n-1) = 1 (Theorem 5.1), Rule-150 criterion 3 not "
                        "dividing n (Theorem 5.2)",
            "caveats": "unrefereed single-author preprint; 1D only; all "
                       "statements used here are re-proved self-containedly",
        },
        {
            "id": "MOW1984",
            "citation": "O. Martin, A. M. Odlyzko, S. Wolfram, 'Algebraic "
                        "Properties of Cellular Automata', Comm. Math. Phys. "
                        "93(2) (1984) 219-258",
            "doi": "10.1007/BF01223745",
            "url": "https://content.wolfram.com/sw-publications/2020/07/"
                   "algebraic-properties-cellular-automata.pdf",
            "response_id": None,
            "used_for": "background for the polynomial/group-ring "
                        "representation of additive cellular automata",
            "caveats": "PDF exceeds the 20 MB fetch limit (fetch failed); "
                       "metadata verified from search response ids "
                       "my102yfohztp1j / my1044uux4d514 only; no theorem or "
                       "quote is attributed to it",
        },
    ]
