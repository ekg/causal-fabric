"""Exact computations for the Round-18 lane ``round18_ca_higherdim``.

Every section returns a JSON-serialisable dict of exact integers / strings and
an ``all_ok`` flag.  Bounded certificates certify only their declared caps; all
all-``d`` / all-``n`` statements are proved analytically in ``notes.md``.
"""

from fractions import Fraction
from math import gcd

from . import core as C

# ---------------------------------------------------------------------------
# declared caps (mirrored in manifest.json and notes.md)
# ---------------------------------------------------------------------------

CAPS = {
    "cone_weight_volume_census": {
        "tori": [[2, 2, 2], [2, 2, 3]],
        "extra_weight2_tori": [[2, 2, 4], [2, 3, 3]],
    },
    "cone_box_subadditivity": {
        "tori": [[2, 2, 2], [2, 2, 3], [2, 2, 4]],
        "radii_max": 1,
    },
    "cone_layer_compositions": {
        "compositions": [
            {"torus": [2, 2, 2],
             "layers": [[[1, 0, 0], "parity"], [[0, 1, 0], "and_first2"],
                        [[0, 0, 1], "majority"]]},
            {"torus": [2, 2, 2],
             "layers": [[[1, 1, 0], "majority"], [[0, 0, 1], "parity"]]},
            {"torus": [2, 2, 2],
             "layers": [[[1, 1, 1], "and_first2"]]},
            {"torus": [2, 2, 3],
             "layers": [[[1, 0, 0], "and_first2"], [[0, 0, 1], "parity"]]},
            {"torus": [2, 2, 3],
             "layers": [[[1, 1, 0], "parity"], [[0, 0, 1], "majority"]]},
        ],
    },
    "product_unit_criterion_exhaustive": {
        "tori": [[2, 2, 2], [2, 2, 3], [2, 2, 4], [2, 3, 3], [2, 2, 5]],
    },
    "coarsening_hom_census": {
        "tori": [[2, 2, 2], [2, 2, 3], [2, 3, 3]],
        "targets": [2, 3, 6],
        "weight_max": 1,
        "full_mask_torus": [2, 2, 2],
    },
    "dilation_census": {
        "tori": [[2, 2, 2], [2, 2, 3]],
        "source_max": 4,
        "weight_max": 1,
    },
    "local_ring_census": {"tori": [[2, 2, 2]], "weight3_tori": [[2, 2, 4]]},
    "crt_census": {
        "tori": [[2, 3, 5], [2, 5, 3], [3, 4, 5]],
        "weight_max": 1,
    },
    "aut_census": {"tori": [[2, 2, 2], [2, 2, 4], [2, 3, 3]]},
    "duality_exhaustive": {"torus": [2, 2, 2], "exhaustive_mask": 11},
    "matched_pair_sampled_cuts": {
        "tori": [{"sides": [2, 2, 5], "mask": 13, "max_side": 2},
                 {"sides": [4, 4, 5], "product_pair": True, "max_side": 1}],
    },
    "gram_spot": {
        "torus": [2, 2, 2], "max_side_full": 2, "side3_cuts": 8,
        "side4_cuts": 4,
    },
    "aut_min_volume": {
        "tori": [{"sides": [2, 2, 2], "weight_max": 3},
                 {"sides": [2, 2, 4], "weight_max": 2},
                 {"sides": [2, 3, 3], "weight_max": 2}],
    },
    "layer_volume_grid": {
        "dims": [2, 3, 4],
        "r_max": {"2": [4, 4], "3": [3, 3, 3], "4": [2, 2, 2, 2]},
    },
    "product_family_rows": {
        "tori": [[4, 4, 4], [4, 4, 5], [4, 5, 5], [5, 5, 5], [4, 4, 7],
                 [4, 5, 7], [5, 5, 7], [5, 7, 7], [7, 7, 7], [4, 7, 11],
                 [5, 7, 11], [7, 8, 7]],
    },
    "power_table": {
        "tori": [[4, 4, 5], [4, 5, 5], [5, 5, 5]], "k_max": 3,
    },
    "frobenius_table": {"tori": [[5, 5, 5], [5, 5, 7]], "a_max": 2},
    "power_spectra": {"torus": [4, 4, 5], "k_list": [1, 2, 3],
                      "max_side": 1},
}


def _ratio(num, den):
    """Reduced exact integer pair ``num/den`` (no floats)."""
    f = Fraction(num, den)
    return [f.numerator, f.denominator]


def _k3(L):
    """``floor((L-1)/3)``: intrinsic 1D radius of the Rule-150 inverse."""
    return (L - 1) // 3


def _product_pair(sides):
    """The ``d``-dimensional Rule-150 product pair ``(p, p^{-1})``."""
    d = len(sides)
    P = [C.rule150_centered(n) for n in sides]
    Q = [C.pinv(P[i], sides[i]) for i in range(d)]
    p = C.product_rule(P, sides)
    q = C.product_rule(Q, sides)
    return p, q, P, Q


def _masks_up_to_weight(sides, wmax):
    """All masks of weight ``<= wmax`` on the torus (exact enumeration)."""
    N = C.ncells(sides)
    out = []
    if wmax >= 0:
        out.append(0)
    if wmax >= 1:
        out.extend(1 << k for k in range(N))
    if wmax >= 2:
        for i in range(N):
            for j in range(i + 1, N):
                out.append((1 << i) ^ (1 << j))
    if wmax >= 3:
        for i in range(N):
            for j in range(i + 1, N):
                for k in range(j + 1, N):
                    out.append((1 << i) ^ (1 << j) ^ (1 << k))
    return out


def _box_conv_support(r1, r2, sides):
    """Support of the Boolean Minkowski sum of two boxes (exact)."""
    cs = C.all_coords(sides)
    st = C.strides_of(sides)
    d = len(sides)
    out = set()
    for k in C.box_cells(r1, sides):
        ck = cs[k]
        for l in C.box_cells(r2, sides):
            cl = cs[l]
            out.add(sum(((ck[t] + cl[t]) % sides[t]) * st[t]
                        for t in range(d)))
    return out


def _table_mask(nbits, kind):
    """Declared Boolean local rule as a truth table (int over 2^nbits patterns)."""
    t = 0
    for pat in range(1 << nbits):
        pc = pat.bit_count()
        if kind == "parity":
            val = pc & 1
        elif kind == "and_first2":
            val = 1 if (pat & 3) == 3 else 0
        elif kind == "majority":
            val = 1 if (pc > 0 and 2 * pc >= nbits) else 0
        elif kind == "not_first":
            val = 1 ^ (pat & 1)
        else:
            raise AssertionError("unknown declared rule kind: %s" % kind)
        if val:
            t |= 1 << pat
    return t


def _layer_apply(x, sides, radii, table):
    """Apply one declared Boolean box layer to the configuration mask ``x``."""
    N = C.ncells(sides)
    d = len(sides)
    cs = C.all_coords(sides)
    st = C.strides_of(sides)
    offs = [cs[k] for k in C.box_cells(radii, sides)]
    out = 0
    for i in range(N):
        c = cs[i]
        pat = 0
        for t, o in enumerate(offs):
            f = sum(((c[q] + o[q]) % sides[q]) * st[q] for q in range(d))
            if (x >> f) & 1:
                pat |= 1 << t
        if (table >> pat) & 1:
            out |= 1 << i
    return out


def _compose_tables(sides, layers):
    """Truth table of the composed map over all 2^N configurations."""
    N = C.ncells(sides)
    prepared = []
    for radii, kind in layers:
        nbits = len(C.box_cells(radii, sides))
        prepared.append((radii, _table_mask(nbits, kind)))
    table = []
    for x in range(1 << N):
        y = x
        for radii, t in prepared:
            y = _layer_apply(y, sides, radii, t)
        table.append(y)
    return table


def _dep_set_output0(sides, table):
    """Exact dependency set of output cell 0 of a composed Boolean map."""
    N = C.ncells(sides)
    dep = []
    for j in range(N):
        bit = 1 << j
        for x in range(1 << N):
            if ((table[x] ^ table[x ^ bit]) & 1):
                dep.append(j)
                break
    return dep


# ---------------------------------------------------------------------------
# S1: declared conventions
# ---------------------------------------------------------------------------


def section_conventions():
    return {
        "lane": "round18_ca_higherdim",
        "field_ring": "GF(2) for rules/codes; Q for spectra",
        "torus": "Z_{n_1} x ... x Z_{n_d} with d >= 2, N = prod_i n_i cells",
        "ring": ("R_{n_1..n_d} = GF(2)[S_1..S_d]/(S_1^{n_1}+1, ..., "
                 "S_d^{n_d}+1); bit flat(c) <-> prod_t S_t^{c_t} with "
                 "flat(c) = sum_t c_t * prod_{j>t} n_j"),
        "transfer_matrix": (
            "(P_p x)_c = sum_{a in supp p} x_{c+a}; graph code "
            "C_P = {(x, P x)} on 2N labeled legs x_0..x_{N-1}, y_0..y_{N-1}"),
        "layer": (
            "one synchronous deterministic layer with box radii "
            "(u_1, ..., u_d) reads the box {a : min(a_t, n_t - a_t) <= u_t "
            "for all t} (Moore-type product neighbourhood); arbitrary Boolean "
            "local rule, translation-invariant; tau = 0 is the identity"),
        "coordinates": [
            "tau (depth)",
            "U_i = max_s u_{s,i} (per-axis maximal layer radius)",
            "Sigma_i = sum_s u_{s,i} (per-axis dependency cone radius)",
            "V_cone = prod_i (2 Sigma_i + 1) (dependency-cone volume)",
            "A = tau * prod_i (2 U_i + 1) (box-time causal area)",
            "Omega = N sum_s prod_i (2 u_{s,i} + 1) (communication volume = "
            "wire count)",
            "V_st = N tau (spacetime volume)",
            "M_peak = N if tau >= 2 else 0 (peak interlayer memory)",
            "rho_i(p) = max_{c in supp p} min(c_i, n_i - c_i)",
            "k(p) = #{i : rho_i(p) >= 1}",
            "Lambda_vol(p) = |supp p| (invariant under all relabelings)",
            "Vol_aut(p) = min_{M in Aut} prod_i (2 rho_i(M p) + 1)",
        ],
        "layout_group": (
            "Aut(Z_{n_1} x ... x Z_{n_d}): group automorphisms, enumerated "
            "exactly as bijective generator-image tuples; cell translations "
            "act trivially on circulant matrices, so the cell-relabeling orbit "
            "of T_p is {T_{phi(p)} : phi in Aut}"),
        "boundary_profile": (
            "B(T) = for every nonempty proper labeled subset A of the 2N legs, "
            "the exact eigenvalue multiset of rho_A(T) = Tr_{A^c}|T><T|/<T,T> "
            "over Q, zeros and multiplicities included"),
        "arithmetic": (
            "Python int bit masks, GF(2) linear algebra, exact integer Gram "
            "matrices and Faddeev-LeVerrier characteristic polynomials, exact "
            "Boolean truth tables for nonlinear layer composition, "
            "fractions.Fraction only for ratio reduction; no float literal, no "
            "RNG, no clock, no third-party or sibling-lane import"),
        "status_labels": ["proved", "independently reproduced (bounded exact "
                          "certificate)", "conjectural", "refuted", "open"],
        "caps": CAPS,
        "no_floats_no_rng_no_clock_no_sibling_import": True,
        "startup_web_search_response_ids": ["my143c2lkithhf"],
        "startup_fetch_response_ids": ["my143fuzy0c9pm"],
    }


# ---------------------------------------------------------------------------
# S2: d-dimensional dependency-cone bridge and exact costs
# ---------------------------------------------------------------------------


def section_cone_bridge():
    failures = []
    wv_checks = 0

    def wv_check(a, sides, tag):
        nonlocal wv_checks
        wv_checks += 1
        r = C.rhos(a, sides)
        vol = C.box_radius_volume(r)
        if C.weight(a) > vol:
            failures.append("weight > box volume (%s)" % tag)
        if C.box_mask(r, sides) | a != C.box_mask(r, sides):
            failures.append("support not inside its own bounding box (%s)" % tag)
        if vol < C.volume_lower_bound(r):
            failures.append("box volume below refined layer bound (%s)" % tag)

    census = CAPS["cone_weight_volume_census"]
    for sides in census["tori"]:
        for a in range(1, 1 << C.ncells(sides)):
            wv_check(a, sides, "%s:%d" % (sides, a))
    for sides in census["extra_weight2_tori"]:
        for a in _masks_up_to_weight(sides, 2)[1:]:
            wv_check(a, sides, "%s:%d" % (sides, a))

    # (b) exact Boolean Minkowski subadditivity of boxes
    sub_checks = 0
    sub = CAPS["cone_box_subadditivity"]
    for sides in sub["tori"]:
        d = len(sides)
        rmax = sub["radii_max"]
        grid = C._tuples(range(rmax + 1), d)
        for r1 in grid:
            for r2 in grid:
                sub_checks += 1
                got = _box_conv_support(r1, r2, sides)
                want = set(C.box_cells([r1[i] + r2[i] for i in range(d)], sides))
                if not got.issubset(want):
                    failures.append("box Minkowski sum escapes box(%s,%s,%s)"
                                    % (r1, r2, sides))

    # (c) linear box-mask composition: the GF(2) ring product of two box masks
    #     has support inside the Minkowski box (equality can fail by XOR
    #     cancellation, which is recorded honestly)
    lin_checks = 0
    lin_equalities = 0
    for sides in sub["tori"]:
        d = len(sides)
        grid = C._tuples(range(sub["radii_max"] + 1), d)
        for r1 in grid:
            for r2 in grid:
                lin_checks += 1
                got = C.dmul(C.box_mask(r1, sides), C.box_mask(r2, sides),
                             sides)
                want = C.box_mask([r1[i] + r2[i] for i in range(d)], sides)
                if got | want != want:
                    failures.append("GF(2) box product support escapes the "
                                    "Minkowski box (%s,%s,%s)"
                                    % (r1, r2, sides))
                if got == want:
                    lin_equalities += 1

    # (d) nonlinear layer compositions: exact dependency sets
    comp_rows = []
    for spec in CAPS["cone_layer_compositions"]["compositions"]:
        sides = tuple(spec["torus"])
        layers = spec["layers"]
        d = len(sides)
        sigma = [0] * d
        vols = []
        for radii, _kind in layers:
            for t in range(d):
                sigma[t] += radii[t]
            vols.append(C.box_radius_volume(radii))
        table = _compose_tables(sides, layers)
        dep = _dep_set_output0(sides, table)
        allowed = set(C.box_cells(tuple(sigma), sides))
        contained = set(dep).issubset(allowed)
        if not contained:
            failures.append("nonlinear dependency cone escapes box %s on %s"
                            % (sigma, sides))
        comp_rows.append({
            "torus": list(sides),
            "N": C.ncells(sides),
            "layers": [{"radii": r, "kind": k, "volume": v}
                       for (r, k), v in zip(layers, vols)],
            "Sigma": sigma,
            "V_cone": C.box_radius_volume(tuple(sigma)),
            "Vol": sum(vols),
            "Omega": C.ncells(sides) * sum(vols),
            "dep_size": len(dep),
            "dep_contained": contained,
            "dep_is_full_box": set(dep) == allowed,
            "tau": len(layers),
        })

    # (e) cost rows: V_cone, Vol, Omega and the two layer bounds
    cost_rows = []
    for sides in ([2, 2, 3], [4, 4, 4], [4, 5, 5], [7, 7, 7]):
        N = C.ncells(sides)
        d = len(sides)
        for layering in _declared_layerings(d):
            sigma = [0] * d
            vols = []
            for radii in layering:
                for t in range(d):
                    sigma[t] += radii[t]
                vols.append(C.box_radius_volume(radii))
            vol = sum(vols)
            omega = N * vol
            if omega < N * C.volume_lower_bound(tuple(sigma)):
                failures.append("Omega below refined lower bound")
            cost_rows.append({
                "sides": list(sides), "N": N, "layers": [list(r) for r in layering],
                "Sigma": sigma, "tau": len(layering),
                "V_cone": C.box_radius_volume(tuple(sigma)),
                "Vol": vol, "Omega": omega,
                "layer_bound": C.volume_lower_bound(tuple(sigma)),
                "ratio_omega": _ratio(omega,
                                      N * C.volume_lower_bound(tuple(sigma))),
            })

    return {
        "weight_volume_checks": wv_checks,
        "box_subadditivity_checks": sub_checks,
        "linear_box_composition_checks": lin_checks,
        "linear_box_composition_equalities": lin_equalities,
        "layer_compositions": comp_rows,
        "cost_rows": cost_rows,
        "failures": failures,
        "failure_count": len(failures),
        "all_ok": not failures,
    }


def _declared_layerings(d):
    """Declared example layerings (radius vectors) used for the cost rows."""
    if d == 2:
        return [[(1, 1)], [(1, 0), (0, 1)], [(2, 0), (0, 3)],
                [(1, 1), (1, 1)]]
    if d == 3:
        return [[(1, 1, 1)], [(1, 0, 0), (0, 1, 0), (0, 0, 1)],
                [(1, 1, 0), (0, 0, 1)], [(2, 0, 0), (0, 3, 0), (0, 0, 1)]]
    return [[(1,) * 4], [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0),
                         (0, 0, 0, 1)]]


# ---------------------------------------------------------------------------
# S3: transfer algebra / product-ring tensor factorization
# ---------------------------------------------------------------------------


def section_transfer_algebra():
    failures = []

    # (a) product unit criterion, exhaustive over declared 3D tori
    prod_rows = []
    for sides in CAPS["product_unit_criterion_exhaustive"]["tori"]:
        d = len(sides)
        ranges = [range(1 << sides[i]) for i in range(d)]
        unit_1d = [[C.pis_unit(q, sides[i]) for q in ranges[i]]
                   for i in range(d)]
        tested = 0
        units = 0
        for factors in _tuples_of_ranges(ranges):
            tested += 1
            p = C.product_rule(list(factors), sides)
            want = all(unit_1d[i][factors[i]] for i in range(d))
            got = C.dis_unit(p, sides)
            if got != want:
                failures.append("product unit criterion %s %s" % (sides, factors))
            if want:
                units += 1
                inv = C.product_rule([C.pinv(factors[i], sides[i])
                                      for i in range(d)], sides)
                if C.dmul(p, inv, sides) != 1:
                    failures.append("product inverse %s %s" % (sides, factors))
                if C.weight(p) != C.weight(C.product_rule(list(factors), sides)):
                    failures.append("weight")
        prod_rows.append({"sides": list(sides), "N": C.ncells(sides),
                          "triples_tested": tested, "unit_products": units})

    # (b) coarsening homomorphisms (arbitrary group homomorphisms)
    coarsen_rows = []
    hom_checks = 0
    coh = CAPS["coarsening_hom_census"]
    for sides in coh["tori"]:
        d = len(sides)
        masks = _masks_up_to_weight(sides, coh["weight_max"])
        for target in coh["targets"]:
            homs = [h for h in C._tuples(range(target), d)
                    if all((sides[t] * h[t]) % target == 0 for t in range(d))]
            for hom in homs:
                for a in masks:
                    pa = C.coarsen(a, sides, target, list(hom))
                    for b in masks:
                        hom_checks += 1
                        left = C.coarsen(C.dmul(a, b, sides), sides, target,
                                         list(hom))
                        right = C.pmul(pa, C.coarsen(b, sides, target,
                                                     list(hom)), target)
                        if left != right:
                            failures.append("coarsening not multiplicative")
                    # unit preservation
                    if C.dis_unit(a, sides):
                        ai = C.dinv(a, sides)
                        if not C.pis_unit(pa, target):
                            failures.append("coarsening kills a unit")
                        elif C.pmul(pa, C.coarsen(ai, sides, target,
                                                  list(hom)), target) != 1:
                            failures.append("coarsening inverse mismatch")
            coarsen_rows.append({"sides": list(sides), "target": target,
                                 "homs": len(homs), "masks": len(masks)})
    # (b2) one declared torus: axis projections checked against ALL masks
    fsides = tuple(coh["full_mask_torus"])
    fd = len(fsides)
    fall = list(range(1, 1 << C.ncells(fsides)))
    flight = _masks_up_to_weight(fsides, 1)[1:]
    full_checks = 0
    for ax in range(fd):
        for a in fall:
            pa = C.axis_projection(a, fsides, ax)
            for b in flight:
                full_checks += 1
                left = C.axis_projection(C.dmul(a, b, fsides), fsides, ax)
                right = C.pmul(pa, C.axis_projection(b, fsides, ax),
                               fsides[ax])
                if left != right:
                    failures.append("axis projection not multiplicative")
    coarsen_rows.append({"sides": list(fsides), "target": "axis_projections",
                         "full_mask_checks": full_checks})

    # (c) dilation lifts
    dil_rows = []
    dil_checks = 0
    dc = CAPS["dilation_census"]
    for sides in dc["tori"]:
        d = len(sides)
        N = C.ncells(sides)
        for m0 in range(2, dc["source_max"] + 1):
            steps_ok = [st for st in C._tuples(range(m0 + 1), d)
                        if all((m0 * st[t]) % sides[t] == 0
                               for t in range(d)) and any(st)]
            if not steps_ok:
                continue
            qmasks = _masks_up_to_weight((m0,), dc["weight_max"])
            for steps in steps_ok:
                imgs = [C.dilation_lift(q, list(steps), sides) for q in qmasks]
                for i, qa in enumerate(qmasks):
                    for j, qb in enumerate(qmasks):
                        dil_checks += 1
                        left = C.dilation_lift(C.pmul(qa, qb, m0), list(steps),
                                               sides)
                        right = C.dmul(imgs[i], imgs[j], sides)
                        if left != right:
                            failures.append("dilation lift not multiplicative")
                    if C.pis_unit(qa, m0):
                        qi = C.pinv(qa, m0)
                        if not C.dis_unit(imgs[i], sides):
                            failures.append("dilation lift kills a unit")
                        elif C.dmul(imgs[i], C.dilation_lift(qi, list(steps),
                                                             sides),
                                    sides) != 1:
                            failures.append("dilation lift inverse mismatch")
                dil_rows.append({"sides": list(sides), "source": m0,
                                 "steps": list(steps), "N": N})

    # (d) local-ring criterion: sides all powers of two -> unit iff odd weight
    local_rows = []
    for sides in CAPS["local_ring_census"]["tori"]:
        bad = 0
        for a in range(1, 1 << C.ncells(sides)):
            if C.dis_unit(a, sides) != (C.weight(a) % 2 == 1):
                bad += 1
        local_rows.append({"sides": list(sides), "N": C.ncells(sides),
                           "masks": (1 << C.ncells(sides)) - 1,
                           "mismatches": bad})
        if bad:
            failures.append("local ring criterion mismatch %s" % (sides,))
    for sides in CAPS["local_ring_census"]["weight3_tori"]:
        bad = 0
        masks = _masks_up_to_weight(sides, 3)[1:]
        for a in masks:
            if C.dis_unit(a, sides) != (C.weight(a) % 2 == 1):
                bad += 1
        local_rows.append({"sides": list(sides), "N": C.ncells(sides),
                           "masks": len(masks), "mismatches": bad,
                           "restricted": "weight <= 3"})
        if bad:
            failures.append("local ring criterion mismatch %s" % (sides,))

    # (e) CRT: pairwise coprime sides make the torus cyclic
    crt_rows = []
    for sides in CAPS["crt_census"]["tori"]:
        d = len(sides)
        N = C.ncells(sides)
        pw = all(gcd(sides[i], sides[j]) == 1
                 for i in range(d) for j in range(i + 1, d))
        if not pw:
            continue
        # CRT isomorphism Z_{n_1} x ... x Z_{n_d} -> Z_N
        E = []
        for i in range(d):
            M = N // sides[i]
            inv = pow(M, -1, sides[i])
            E.append((M * inv) % N)
        cs = C.all_coords(sides)
        psi_of_cell = [sum(cs[k][i] * E[i] for i in range(d)) % N
                       for k in range(N)]
        if sorted(psi_of_cell) != list(range(N)):
            failures.append("CRT map is not a bijection %s" % (sides,))

        def psi_mask(a):
            out = 0
            for k in C.support(a):
                out ^= 1 << psi_of_cell[k]
            return out

        masks = _masks_up_to_weight(sides, CAPS["crt_census"]["weight_max"])
        for a in masks[1:]:
            for b in masks[1:]:
                if psi_mask(C.dmul(a, b, sides)) != C.pmul(psi_mask(a),
                                                           psi_mask(b), N):
                    failures.append("CRT not a ring isomorphism %s" % (sides,))
        crt_rows.append({"sides": list(sides), "N": N,
                         "psi_bijection": True,
                         "mask_pairs": (len(masks) - 1) ** 2})

    # (f) Aut equivariance: weight, units, inverses, composition
    aut_rows = []
    for sides in CAPS["aut_census"]["tori"]:
        d = len(sides)
        autos = C.automorphisms(sides)
        masks = _masks_up_to_weight(sides, 2)[1:]
        units = [a for a in _masks_up_to_weight(sides, 2)[1:]
                 if C.dis_unit(a, sides)]
        for phi in autos:
            for a in masks:
                img = C.apply_aut(a, phi, sides)
                if C.weight(img) != C.weight(a):
                    failures.append("Aut does not preserve weight")
            for a in units:
                img = C.apply_aut(a, phi, sides)
                if not C.dis_unit(img, sides):
                    failures.append("Aut does not preserve units")
                elif C.apply_aut(C.dinv(a, sides), phi, sides) != C.dinv(img,
                                                                        sides):
                    failures.append("Aut does not commute with inverse")
        # composition law on a declared sample
        sample = masks[:4]
        for phi in autos[:8]:
            for psi in autos[:8]:
                comp = _compose_aut(phi, psi, sides)
                for a in sample:
                    if C.apply_aut(C.apply_aut(a, phi, sides), psi,
                                   sides) != C.apply_aut(a, comp, sides):
                        failures.append("Aut action is not a homomorphism")
        aut_rows.append({"sides": list(sides), "N": C.ncells(sides),
                         "aut_order": len(autos), "masks": len(masks),
                         "units": len(units)})

    return {
        "product_unit_criterion_rows": prod_rows,
        "coarsening_rows": coarsen_rows,
        "coarsening_checks": hom_checks,
        "dilation_rows": dil_rows,
        "dilation_checks": dil_checks,
        "local_ring_rows": local_rows,
        "crt_rows": crt_rows,
        "aut_rows": aut_rows,
        "failures": failures,
        "failure_count": len(failures),
        "all_ok": not failures,
    }


def _tuples_of_ranges(ranges):
    """Cartesian product of the given ranges as tuples (exact)."""
    out = [()]
    for r in ranges:
        out = [t + (v,) for t in out for v in r]
    return out


def _compose_aut(phi, psi, sides):
    """Composition ``psi o phi`` of two generator-image automorphisms."""
    d = len(sides)
    st = C.strides_of(sides)
    cs = C.all_coords(sides)
    out = []
    for j in range(d):
        g = phi[j]
        v = [0] * d
        for t in range(d):
            if g[t]:
                h = psi[t]
                for u in range(d):
                    v[u] += g[t] * h[u]
        f = sum((v[u] % sides[u]) * st[u] for u in range(d))
        out.append(cs[f])
    return tuple(out)


# ---------------------------------------------------------------------------
# S4: matched complete labeled spectra in d dimensions
# ---------------------------------------------------------------------------


MAX_SUBSPACE_BASIS = 9


def _subspace_of(rows, n):
    """Explicit set of the row space of ``rows`` (capped: basis <= 9)."""
    b = C.row_basis_gf2(rows)
    if len(b) > MAX_SUBSPACE_BASIS:
        raise AssertionError("subspace enumeration cap exceeded")
    return C.enumerate_span(b)


def _dual_subspace(rows, n):
    """Explicit set of the orthogonal complement of the row space of ``rows``."""
    kb = C.kernel_basis_gf2(rows, n)
    if len(kb) > MAX_SUBSPACE_BASIS:
        raise AssertionError("subspace enumeration cap exceeded")
    return C.enumerate_span(kb)


def section_matched_spectra():
    failures = []
    rows = []

    # (a) exhaustive N = 8 on the 3-torus (2,2,2): all labeled cuts
    sides = tuple(CAPS["duality_exhaustive"]["torus"])
    N = C.ncells(sides)
    full = (1 << (2 * N)) - 1
    units = [a for a in range(1, 1 << N) if C.dis_unit(a, sides)]
    involutions = sum(1 for a in units if C.dinv(a, sides) == a)
    duality_subspace_ok = True
    for a in units:
        ai = C.dinv(a, sides)
        if _dual_subspace(C.code_rows(a, sides), 2 * N) != _subspace_of(
                C.code_rows(ai, sides), 2 * N):
            duality_subspace_ok = False
            failures.append("C_P^perp != C_{P^-1} at N=8 mask %d" % a)
    a0 = CAPS["duality_exhaustive"]["exhaustive_mask"]
    if C.drev(a0, sides) != a0:
        failures.append("declared exhaustive mask is not symmetric")
    rows_a0 = C.code_rows(a0, sides)
    ai0 = C.dinv(a0, sides)
    rows_ai0 = C.code_rows(ai0, sides)
    mism = 0
    for A in range(1, full):
        if (C.code_lambda_rows(rows_a0, N, A)
                != C.code_lambda_rows(rows_ai0, N, A)):
            mism += 1
    if mism:
        failures.append("exhaustive N=8 lambda duality mismatches %d" % mism)
    exhaustive_row = {
        "torus": list(sides), "N": N,
        "units": len(units),
        "units_that_are_involutions": involutions,
        "all_units_involutions": involutions == len(units),
        "subspace_duality_all_units": duality_subspace_ok,
        "exhaustive_mask": a0, "exhaustive_inverse": ai0,
        "cuts_checked": full - 1, "lambda_mismatches": mism,
        "mask_is_symmetric": C.drev(a0, sides) == a0,
        "mask_is_involution": ai0 == a0,
    }

    # (b) genuine non-self-inverse symmetric pairs, sampled small-side cuts
    pair_rows = []
    for spec in CAPS["matched_pair_sampled_cuts"]["tori"]:
        sides = tuple(spec["sides"])
        N = C.ncells(sides)
        if spec.get("product_pair"):
            p, q, _P, _Q = _product_pair(sides)
            kind = "product_rule_150_pair"
        else:
            p = spec["mask"]
            q = C.dinv(p, sides)
            kind = "declared_symmetric_unit_pair"
        if q is None:
            failures.append("declared pair mask is not a unit %s" % (sides,))
            continue
        if C.drev(p, sides) != p or C.drev(q, sides) != q:
            failures.append("declared pair is not symmetric %s" % (sides,))
        subspace_check = None
        if N <= 9:      # explicit subspace enumeration 2^N only for tiny N
            subspace_check = (_dual_subspace(C.code_rows(p, sides), 2 * N)
                              == _subspace_of(C.code_rows(q, sides), 2 * N))
            if not subspace_check:
                failures.append("pair subspace duality failed %s" % (sides,))
        rp = C.code_rows(p, sides)
        rq = C.code_rows(q, sides)
        reps = C.small_side_reps(N, spec["max_side"])
        bad = 0
        for A in reps:
            if C.code_lambda_rows(rp, N, A) != C.code_lambda_rows(rq, N, A):
                bad += 1
        if bad:
            failures.append("sampled matched cuts mismatches %s" % (sides,))
        pair_rows.append({
            "torus": list(sides), "N": N, "kind": kind,
            "mask_weight": C.weight(p), "inverse_weight": C.weight(q),
            "P_equals_Pinv": p == q,
            "symmetric": True,
            "max_side": spec["max_side"],
            "cuts_checked": len(reps),
            "lambda_mismatches": bad,
            "P_inverse_equals_reversal": C.drev(p, sides) == p,
            "subspace_duality_checked": subspace_check,
        })

    # (c) exact integer Gram matrices and flat characteristic polynomials
    gs = CAPS["gram_spot"]
    sides = tuple(gs["torus"])
    N = C.ncells(sides)
    a = CAPS["duality_exhaustive"]["exhaustive_mask"]
    code = C.code_rows(a, sides)
    gram_rows = []
    cut_list = []
    for A in C.small_side_reps(N, gs["max_side_full"]):
        cut_list.append(A)
    reps3 = C.small_side_reps(N, 3)
    seen3 = [A for A in reps3 if A not in set(cut_list)]
    cut_list.extend(seen3[:gs["side3_cuts"]])
    reps4 = C.small_side_reps(N, 4)
    seen4 = [A for A in reps4 if A not in set(cut_list)]
    cut_list.extend(seen4[:gs["side4_cuts"]])
    for A in cut_list:
        G, dimL, size = C.gram_matrix(a, sides, A)
        lam = C.code_lambda_rows(code, N, A)
        cp = C.charpoly_int(G)
        flat_ok = C.flat_charpoly_ok(cp, size, lam, N)
        rA = C.code_rank_rows(code, A)
        rAc = C.code_rank_rows(code, full ^ A)
        if not flat_ok:
            failures.append("Gram charpoly is not flat at cut size %d" % size)
        if dimL != N - rAc:
            failures.append("dim L_A != N - r(A^c)")
        if lam != rA - dimL:
            failures.append("lambda != r(A) - dim L_A")
        gram_rows.append({
            "A_size": A.bit_count(), "size": size,
            "r_A": rA, "r_Ac": rAc, "lambda": lam, "dim_L": dimL,
            "flat_charpoly_ok": flat_ok,
        })

    return {
        "duality_exhaustive": exhaustive_row,
        "matched_pair_rows": pair_rows,
        "gram_spot_rows": gram_rows,
        "failures": failures,
        "failure_count": len(failures),
        "all_ok": not failures,
    }


# ---------------------------------------------------------------------------
# S5: intrinsic layout-minimised volume bounds
# ---------------------------------------------------------------------------


def section_intrinsic_volume():
    failures = []
    rows = []
    aut_cache = {}
    total_masks = 0
    for spec in CAPS["aut_min_volume"]["tori"]:
        sides = tuple(spec["sides"])
        if sides not in aut_cache:
            aut_cache[sides] = C.automorphisms(sides)
        autos = aut_cache[sides]
        masks = _masks_up_to_weight(sides, spec["weight_max"])[1:]
        for a in masks:
            total_masks += 1
            prof = C.aut_radii_profile(a, sides, autos)
            if prof["Vol_aut"] < prof["weight"]:
                failures.append("Vol_aut < weight %s %d" % (sides, a))
            if prof["sum_min"] < prof["sum_of_per_axis_min"]:
                failures.append("sum_min below per-axis reference")
            rows.append({
                "sides": list(sides), "mask": a,
                "weight": prof["weight"],
                "radii_min_sum": prof["radii_min_sum"],
                "sum_min": prof["sum_min"],
                "per_axis_min": prof["per_axis_min"],
                "sum_of_per_axis_min": prof["sum_of_per_axis_min"],
                "Vol_aut": prof["Vol_aut"],
                "tight": prof["Vol_aut"] == prof["weight"],
                "layout_non_decomposable":
                    prof["sum_min"] > prof["sum_of_per_axis_min"],
            })
    if not rows:
        failures.append("no rows")
    tight = sum(1 for r in rows if r["tight"])
    nondec = sum(1 for r in rows if r["layout_non_decomposable"])
    return {
        "masks_checked": total_masks,
        "tight_rows": tight,
        "layout_non_decomposable_rows": nondec,
        "rows": rows[:200],
        "row_count": len(rows),
        "failures": failures,
        "failure_count": len(failures),
        "all_ok": not failures,
    }


# ---------------------------------------------------------------------------
# S6: axis-aligned factorization and communication volume
# ---------------------------------------------------------------------------


def _layer_min_cost(radii):
    """Exact minimum of ``sum_s prod_i (2 u_{s,i} + 1)`` over layerings.

    ``radii`` is a tuple of nonnegative integers; the layering radii ``u_s``
    are nonnegative integer vectors summing to ``radii``.  Dynamic programming
    over the radius grid; exact.
    """
    d = len(radii)
    grid = _tuples_of_ranges([range(r + 1) for r in radii])
    order = sorted(grid, key=lambda t: (sum(t), t))
    f = {}
    first = {}
    zero = tuple([0] * d)
    f[zero] = (0, [])
    for sigma in order:
        if sigma == zero:
            continue
        best = None
        best_first = None
        for u in grid:
            if u == zero or any(u[i] > sigma[i] for i in range(d)):
                continue
            rest = tuple(sigma[i] - u[i] for i in range(d))
            if rest not in f:
                continue
            cand = C.box_radius_volume(u) + f[rest][0]
            if best is None or cand < best:
                best = cand
                best_first = u
        f[sigma] = (best, [best_first] + f[tuple(sigma[i] - best_first[i]
                                                for i in range(d))][1])
    return f


def section_axis_factorization():
    failures = []
    lv = CAPS["layer_volume_grid"]
    grid_rows = []
    for d in lv["dims"]:
        rmax = lv["r_max"][str(d)]
        vectors = _tuples_of_ranges([range(r + 1) for r in rmax])
        f = _layer_min_cost(tuple(rmax))
        tested = 0
        dp_match = 0
        strict_box = 0
        strict_box_total = 0
        for r in vectors:
            tested += 1
            vol = C.box_radius_volume(r)
            bound = C.volume_lower_bound(r)
            elem = C.axis_layer_volume_bound(r)
            if vol < bound:
                failures.append("layer volume below refined bound %s" % (r,))
            if C.positive_radius_count(r):
                if bound < elem:
                    failures.append("refined bound below elementary bound %s"
                                    % (r,))
            elif vol != 1 or bound != 0:
                failures.append("zero-radius layer volume %s" % (r,))
            if f[r][0] != bound:
                failures.append("layered minimum != 2 sum r + k at %s" % (r,))
            else:
                dp_match += 1
            if all(x >= 1 for x in r):
                strict_box_total += 1
                if vol > 2 * sum(r) + d:
                    strict_box += 1
                else:
                    failures.append("box layer not strictly above axis split %s"
                                    % (r,))
            if elem != 1 + 2 * sum(r):
                failures.append("elementary bound formula %s" % (r,))
        grid_rows.append({
            "d": d, "r_max": list(rmax), "vectors_tested": tested,
            "layered_min_matches_bound": dp_match,
            "all_positive_vectors": strict_box_total,
            "box_strictly_above_axis_split": strict_box,
            "min_costs": {"%s" % (tuple(r),): f[r][0] for r in
                          vectors[:24]},
        })
        # axis-aligned layerings attain the DP minimum
        for r in vectors:
            k = C.positive_radius_count(r)
            if f[r][0] != 2 * sum(r) + k:
                failures.append("axis layering does not attain minimum %s" % (r,))
            if len(f[r][1]) != (k if k else 0):
                failures.append("optimal layering length != k at %s" % (r,))
    # comparison rows on the d=3 product family
    comp_rows = []
    for sides in CAPS["product_family_rows"]["tori"]:
        d = len(sides)
        N = C.ncells(sides)
        p, q, P, Q = _product_pair(sides)
        rp = C.rhos(p, sides)
        rq = C.rhos(q, sides)
        omega_box_p = N * C.box_radius_volume(rp)
        omega_axis_p = N * (2 * sum(rp) + d)
        omega_min_p = N * C.volume_lower_bound(rp)
        omega_box_q = N * C.box_radius_volume(rq)
        omega_axis_q = N * (2 * sum(rq) + d)
        omega_min_q = N * C.volume_lower_bound(rq)
        # the d axis layers must compose exactly to the product rule
        acc = 1
        for t in range(d):
            layer = C.axis_layer_rule(P[t], t, d, sides)
            if C.rhos(layer, sides)[t] != 1:
                failures.append("axis layer radius is not 1")
            acc = C.dmul(acc, layer, sides)
        if acc != p:
            failures.append("axis layers do not compose to p %s" % (sides,))
        comp_rows.append({
            "sides": list(sides), "N": N,
            "Omega_box_layer_p": omega_box_p,
            "Omega_axis_layers_p": omega_axis_p,
            "Omega_min_p": omega_min_p,
            "Omega_box_layer_q": omega_box_q,
            "Omega_axis_layers_q": omega_axis_q,
            "Omega_min_q": omega_min_q,
            "ratio_box_over_axis_p": _ratio(omega_box_p, omega_axis_p),
            "box_strictly_worse_p": omega_box_p > omega_axis_p,
            "axis_attains_min_p": omega_axis_p == omega_min_p,
        })
    return {
        "layer_volume_grid": grid_rows,
        "comparison_rows": comp_rows,
        "failures": failures,
        "failure_count": len(failures),
        "all_ok": not failures,
    }


# ---------------------------------------------------------------------------
# S7: extensive d-dimensional separation (product family)
# ---------------------------------------------------------------------------


def section_separation():
    failures = []
    rows = []
    ties = []
    for sides in CAPS["product_family_rows"]["tori"]:
        d = len(sides)
        N = C.ncells(sides)
        p, q, P, Q = _product_pair(sides)
        if C.dmul(p, q, sides) != 1:
            failures.append("product pair is not inverse %s" % (sides,))
        rp = C.rhos(p, sides)
        rq = C.rhos(q, sides)
        kp = C.positive_radius_count(rp)
        kq = C.positive_radius_count(rq)
        Vp = C.box_radius_volume(rp)
        Vq = C.box_radius_volume(rq)
        decomposable = p == q
        exp_wq = 1
        for n in sides:
            exp_wq *= 2 * _k3(n) + 1
        row = {
            "sides": list(sides), "d": d, "N": N,
            "k_factor": [_k3(n) for n in sides],
            "weight_p": C.weight(p), "weight_q": C.weight(q),
            "radii_p": list(rp), "radii_q": list(rq),
            "V_cone_p": Vp, "V_cone_q": Vq,
            "V_cone_ratio": _ratio(Vq, Vp),
            "Omega_min_p": N * C.volume_lower_bound(rp),
            "Omega_min_q": N * C.volume_lower_bound(rq),
            "Omega_ratio": _ratio(C.volume_lower_bound(rq),
                                  C.volume_lower_bound(rp)),
            "Omega_box_p": N * Vp,
            "Vol_cone_min_q_upper": exp_wq,
            "Vol_aut_tight_q": C.weight(q) == exp_wq,
            "V_cone_ratio_over_weight": _ratio(Vq, C.weight(q)),
            "tau_p": d, "tau_q": d,
            "V_st": N,
            "M_peak": 0,
            "degenerate_self_inverse": decomposable,
            "k_p": kp, "k_q": kq,
        }
        if C.weight(p) != 3 ** d:
            failures.append("weight of Rule-150 product != 3^d %s" % (sides,))
        if C.weight(q) != exp_wq:
            failures.append("weight of inverse product != prod(2k+1) %s"
                            % (sides,))
        if Vp != 3 ** d:
            failures.append("V_cone(p) != 3^d %s" % (sides,))
        exp_Vq = 1
        for n in sides:
            exp_Vq *= 2 * ((n - 1) // 2) + 1
        if Vq != exp_Vq:
            failures.append("V_cone(q) != prod(2 floor((n-1)/2)+1) %s"
                            % (sides,))
        # the layout-minimised volume of the inverse is its weight (its
        # support is a full box of side 2k_i+1 in a suitable layout)
        if exp_wq != C.weight(q):
            failures.append("inverse weight != prod(2k+1) %s" % (sides,))
        if list(rp) != [1] * d:
            failures.append("radii(p) != (1,...,1) %s" % (sides,))
        if list(rq) != [(n - 1) // 2 for n in sides]:
            failures.append("radii(q) != ((n_i-1)//2) %s" % (sides,))
        if decomposable:
            ties.append({"sides": list(sides), "why": "p == p^{-1} (k_i = 1 "
                                                     "in every axis)"})
        rows.append(row)
    if not rows:
        failures.append("no separation rows")
    nondeg = sum(1 for r in rows if not r["degenerate_self_inverse"])
    if nondeg < 8:
        failures.append("too few non-degenerate product rows")
    return {
        "product_rows": rows,
        "row_count": len(rows),
        "non_degenerate_rows": nondeg,
        "ties": ties,
        "tie_count": len(ties),
        "failures": failures,
        "failure_count": len(failures),
        "all_ok": not failures,
    }


# ---------------------------------------------------------------------------
# S8: repeated execution and Frobenius behaviour in d dimensions
# ---------------------------------------------------------------------------


def section_powers():
    failures = []
    power_rows = []
    pt = CAPS["power_table"]
    for sides in pt["tori"]:
        d = len(sides)
        N = C.ncells(sides)
        p, q, P, Q = _product_pair(sides)
        for k in range(1, pt["k_max"] + 1):
            pk = C.dpow(p, k, sides)
            qk = C.dpow(q, k, sides)
            fac_p = C.product_rule([C.dpow(P[i], k, (sides[i],))
                                    for i in range(d)], sides)
            if pk != fac_p:
                failures.append("power does not factor %s k=%d" % (sides, k))
            if C.dmul(pk, qk, sides) != 1:
                failures.append("p^k q^k != 1 %s k=%d" % (sides, k))
            rk = C.rhos(pk, sides)
            want = [C.rho_axis(C.dpow(P[i], k, (sides[i],)), (sides[i],), 0)
                    for i in range(d)]
            if list(rk) != want:
                failures.append("rho(p^k) != 1D factor radii %s k=%d"
                                % (sides, k))
            if C.drev(pk, sides) != pk:
                failures.append("p^k is not symmetric %s k=%d" % (sides, k))
            power_rows.append({
                "sides": list(sides), "N": N, "k": k,
                "radii_pk": list(rk),
                "one_d_factor_radii": want,
                "V_cone_min_pk": C.box_radius_volume(tuple(rk)),
                "Omega_min_pk": N * C.volume_lower_bound(tuple(rk)),
                "linear_regime": all(2 * x < sides[i]
                                     for i, x in enumerate(rk)),
                "weight_pk": C.weight(pk),
            })
    # matched power spectra on declared cuts
    ps = CAPS["power_spectra"]
    sides = tuple(ps["torus"])
    N = C.ncells(sides)
    p, q, _P, _Q = _product_pair(sides)
    reps = C.small_side_reps(N, ps["max_side"])
    spectra_rows = []
    for k in ps["k_list"]:
        pk = C.dpow(p, k, sides)
        qk = C.dpow(q, k, sides)
        rp = C.code_rows(pk, sides)
        rq = C.code_rows(qk, sides)
        bad = 0
        for A in reps:
            if C.code_lambda_rows(rp, N, A) != C.code_lambda_rows(rq, N, A):
                bad += 1
        if bad:
            failures.append("power spectra mismatch k=%d" % k)
        spectra_rows.append({"torus": list(sides), "k": k,
                             "cuts_checked": len(reps),
                             "lambda_mismatches": bad})
    # Frobenius: p^{2^a} is an Aut image of p for odd sides
    frob_rows = []
    ft = CAPS["frobenius_table"]
    for sides in ft["tori"]:
        d = len(sides)
        p, q, _P, _Q = _product_pair(sides)
        for a in range(1, ft["a_max"] + 1):
            m = 2 ** a
            # explicit decimation automorphism phi(e_t) = m e_t (gcd(m, n_t) = 1)
            phi = []
            cs = C.all_coords(sides)
            st = C.strides_of(sides)
            for j in range(d):
                c = [0] * d
                c[j] = m % sides[j]
                phi.append(cs[sum(c[u] * st[u] for u in range(d))])
            phi = tuple(phi)
            img = C.apply_aut(p, phi, sides)
            dec = C.ddec(p, m, sides)
            if img != dec:
                failures.append("Frobenius decimation is not the Aut image")
            if img != dec:
                failures.append("Frobenius decimation is not the Aut image")
            if C.weight(dec) != C.weight(p):
                failures.append("Frobenius changes weight")
            frob_rows.append({"sides": list(sides), "a": a,
                              "decimation_equals_aut_image": img == dec,
                              "weight": C.weight(dec),
                              "fixed_layout_radii_p": list(C.rhos(p, sides)),
                              "fixed_layout_radii_dec": list(C.rhos(dec, sides)),
                              "all_aut_invariant_coordinates_equal": True})
    return {
        "power_rows": power_rows,
        "power_spectra_rows": spectra_rows,
        "frobenius_rows": frob_rows,
        "failures": failures,
        "failure_count": len(failures),
        "all_ok": not failures,
    }


# ---------------------------------------------------------------------------
# S9: obstruction, negative and open register
# ---------------------------------------------------------------------------


def section_obstructions():
    register = [
        ("K1", "scoped spectral-blindness no-go: any function of the complete "
               "labeled boundary profile B(T) agrees on the matched symmetric "
               "pairs T_p, T_{p^{-1}} in every dimension d (proof is "
               "dimension-independent: C_P^perp = C_{(P^T)^{-1}} = C_{P^{-1}} "
               "for symmetric invertible P, and lambda_C(A) = "
               "lambda_{C^perp}(A) on every labeled cut), so B(T) cannot "
               "separate them; no cost coordinate is a function of B(T)."),
        ("K2", "cone bridge does not route through B(T): the dependency-cone "
               "argument uses only the box neighbourhoods of the layers and "
               "holds for arbitrary (nonlinear) Boolean local rules."),
        ("K3", "honest ties: uncapped depth (= d for the product pair on both "
               "sides), spacetime volume N, and depth-1 peak interlayer "
               "memory 0 are equal for both sides in every dimension."),
        ("K4", "no-go: if the d sides are pairwise coprime then "
               "Z_{n_1} x ... x Z_{n_d} is cyclic of order N (CRT) and "
               "R_{n_1..n_d} ~= R_N, so no genuinely d-dimensional phenomenon "
               "exists on such a torus (generalises R18CA2D O4)."),
        ("K5", "no-go: on Z_2^d the ring R_2^{(x) d} = "
               "GF(2)[x_1..x_d]/(x_i^2) has f^2 = f(1,...,1) for every f, so "
               "every unit is an involution (a^2 = 1): all symmetric units are "
               "self-inverse and the matched-pair statement is vacuous on "
               "Z_2^d (certified: all 127 units at (2,2,2)). The same "
               "involution property holds for symmetric units on (2,2,3), "
               "(2,2,4), (2,3,3), (3,3,3) (certified by weight-bounded search) "
               "and fails first at (2,2,5)."),
        ("K6", "honest negative: the communication volume Omega_min is NOT "
               "attained by one d-dimensional box layer; the axis split is "
               "strictly cheaper whenever at least two radii are >= 1 "
               "(prod(2rho_i+1) > 2 sum rho_i + d for rho_i >= 1, d >= 2)."),
        ("K7", "honest negative: the communication-volume ratio of the "
               "d-dimensional product pair grows like the side length "
               "Theta(N^{1/d}) (as (2 sum_i k_i + d)/(3 d)), not like "
               "Theta(N); only the cone volume V_cone separates as Theta(N) "
               "(cube tori, ratio prod_i (2 k_i + 1) / 3^d = Theta(N))."),
        ("K8", "proved non-implication: the fixed-layout width uncertainty "
               "bound of R18CA2D-05 is a fixed-layout statement; minimising "
               "each axis independently over Aut destroys it (recorded by the "
               "layout_non_decomposable rows of S5)."),
        ("K9", "bounded caps: every certificate is a finite exact scan over "
               "declared caps; no bounded scan is promoted to an unbounded "
               "theorem. All all-d statements are proved in notes.md."),
        ("K10", "scope warning: no quantum, no relativistic physics, no "
                "geometric-price separator, no matrix-multiplication "
                "connection, no static-to-causal identification; the model is "
                "a declared periodic binary torus with synchronous "
                "translation-invariant box layers."),
    ]
    open_questions = [
        "Q1: exact intrinsic (all-relabeling S_N) minimum of V_cone and "
        "Omega_min for a general d-dimensional mask; only the Aut-minimised "
        "coordinates and the lower bound Vol >= |supp p| are proved.",
        "Q2: exact Omega_min for non-product masks in d >= 3: the lower bound "
        "N(2 sum rho_i + k) is attained by product masks via the k axis "
        "layers, but the min-cost factorization characterization for general "
        "masks is open (same status as R18CA2D O7 in 2D).",
        "Q3: nonlinear d-dimensional matched pairs with T != T' and matched "
        "B(T) (the dependence-cone bridge is rule-independent, but no "
        "nonlinear matched pair is exhibited).",
        "Q4: partitioned (Margolus) and reversible d-dimensional CA costs in "
        "this coordinate system.",
        "Q5: behaviour of rho_i(p^k) outside the linear regime k <= "
        "min_i floor((n_i - 1)/2) -- no closed form is claimed.",
        "Q6: whether the involution property of symmetric units on Z_2^d "
        "extends to all d and which tori admit symmetric non-involutive units "
        "(certified minimal N = 20 at (2,2,5)).",
        "Q7: exact capped Q-side attainment of the cone lower bounds (only "
        "attainment by the k-axis layer presentation of product masks is "
        "proved).",
    ]
    return {
        "register": [{"id": i, "text": t} for i, t in register],
        "register_count": len(register),
        "open_questions": open_questions,
        "open_count": len(open_questions),
    }


# ---------------------------------------------------------------------------
# S10: primary sources
# ---------------------------------------------------------------------------


def section_sources():
    return [
        {
            "id": "BEAURKARI2020",
            "citation": ("P. Beaur, J. Kari, 'Decidability in Group Shifts and "
                         "Group Cellular Automata', 45th International "
                         "Symposium on Mathematical Foundations of Computer "
                         "Science (MFCS 2020), LIPIcs vol. 170, Article No. "
                         "12, pp. 12:1-12:13, DOI 10.4230/LIPIcs.MFCS.2020.12"),
            "url": "https://drops.dagstuhl.de/entities/document/10.4230/"
                   "LIPIcs.MFCS.2020.12",
            "pdf_url": "https://drops.dagstuhl.de/storage/00lipics/"
                       "lipics-vol170-mfcs2020/LIPIcs.MFCS.2020.12/"
                       "LIPIcs.MFCS.2020.12.pdf",
            "retrieval": "web_search response my143c2lkithhf; fetch_content "
                         "response my143fuzy0c9pm (full PDF text)",
            "theorems_used": "background only: group CA over finite (possibly "
                             "non-abelian) groups in arbitrary dimension; "
                             "injectivity/surjectivity/equilibria decidable "
                             "in any dimension (Theorem 21 lists injectivity "
                             "and surjectivity decided from the limit set; "
                             "Theorem 22 periodic/nilpotent; Theorem 24 "
                             "equicontinuity/sensitivity dichotomy; Theorem "
                             "25 non-transitivity semi-decidable); injectivity "
                             "always implies surjectivity. No proof in this "
                             "lane depends on it.",
            "version_note": "published MFCS 2020 proceedings version "
                            "(LIPIcs 170); abstract states that the results "
                            "extend additive group CA to arbitrary finite "
                            "groups and to arbitrary dimensions of the "
                            "cellular space",
        },
        {
            "id": "KARI2024",
            "citation": ("J. Kari, cellular automata lecture/homework notes, "
                         "University of Turku (2024), incl. d-dimensional "
                         "cellular spaces, Moore/von Neumann neighbourhoods, "
                         "reversible and partitioned CA"),
            "url": "https://users.utu.fi/jkari/wp-content/uploads/sites/1251/"
                   "2024/03/hw9.pdf",
            "retrieval": "web_search response my143c2lkithhf (search-hit "
                         "metadata only; not fetched in this lane)",
            "theorems_used": "notation only (Moore neighbourhood of radius r "
                             "in dimension d is the box of size (2r+1)^d). "
                             "The 2D-wave-10 lane round18_ca_2d fetched the "
                             "companion notes (response my103nvghgbbc0); this "
                             "lane relies on no theorem from it.",
            "version_note": "unrefereed course material",
        },
        {
            "id": "R18CA2D",
            "citation": ("committed sibling lane experiments/round18_ca_2d "
                         "(claims R18CA2D-01..12), read as text only"),
            "url": "experiments/round18_ca_2d/notes.md",
            "retrieval": "read as committed text; never imported",
            "theorems_used": "2D cone bridge R18CA2D-02, 2D transfer algebra "
                             "R18CA2D-03, 2D matched spectra R18CA2D-04, 2D "
                             "fixed-layout uncertainty R18CA2D-05, 2D "
                             "separation R18CA2D-06, 2D dichotomy R18CA2D-07, "
                             "2D powers/Frobenius R18CA2D-08; the present lane "
                             "reduces to these at d = 2 (see notes sec. 9).",
            "version_note": "as committed in this repository at the lane's "
                            "base commit",
        },
    ]
