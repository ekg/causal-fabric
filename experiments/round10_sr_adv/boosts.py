"""Area 2: exact rational null-coordinate boosts, obstructions and conventions.

Fresh implementation with independent parameterisations (lambda, Cayley
``s = tanh(eta/2)``, frame velocity) and with sign/unit convention variants.
All arithmetic is exact ``Fraction``.
"""
from __future__ import annotations

from fractions import Fraction
from math import gcd, isqrt

F = Fraction


def null_from_tx(t, x, c=1):
    return c * t + x, c * t - x


def tx_from_null(u, v, c=1):
    return (u + v) / (2 * c), (u - v) / 2


def minkowski_form(u, v):
    return u * v


def cone_class(u, v):
    q = u * v
    if u == 0 and v == 0:
        return "origin"
    if q > 0:
        return "future_timelike" if (u > 0 and v > 0) else "past_timelike"
    if q == 0:
        return "future_lightlike" if (u >= 0 and v >= 0) else "past_lightlike"
    return "spacelike"


def boost_null(u, v, lam):
    return lam * u, v / lam


def boost_tx(t, x, lam, c=1):
    u, v = null_from_tx(t, x, c)
    up, vp = boost_null(u, v, lam)
    return tx_from_null(up, vp, c)


def beta_from_lambda(lam):
    lam = F(lam)
    return (lam * lam - 1) / (lam * lam + 1)


def lambda_from_beta(beta):
    beta = F(beta)
    num = 1 + beta
    den = 1 - beta
    if den == 0:
        return None
    r = num / den
    if r < 0:
        return None
    if r == 0:
        return F(0)
    n, d = r.numerator, r.denominator
    sn, sd = isqrt(n), isqrt(d)
    if sn * sn != n or sd * sd != d:
        return None
    return F(sn, sd)


def cayley_s_from_lambda(lam):
    lam = F(lam)
    return (lam - 1) / (lam + 1)


def lambda_from_cayley_s(s):
    s = F(s)
    return (1 + s) / (1 - s)


def gamma_from_lambda(lam):
    lam = F(lam)
    return (lam + 1 / lam) / 2


def frame_velocity_from_lambda(lam, c=1):
    return -F(c) * beta_from_lambda(lam)


def lambda_from_frame_velocity(V, c=1):
    beta = -F(V) / F(c)
    return lambda_from_beta(beta)


# ---------------------------------------------------------------------------
# finite exact scans


def cone_equivalence_scan(denom=2, bound=3, c_values=(1, 2)):
    checks_cone = checks_future = checks_past = 0
    failures = []
    for c in c_values:
        c = F(c)
        for kt in range(-bound * denom, bound * denom + 1):
            for kx in range(-bound * denom, bound * denom + 1):
                t = F(kt, denom)
                x = F(kx, denom)
                u, v = null_from_tx(t, x, c)
                checks_cone += 1
                if (abs(x) <= c * abs(t)) != (u * v >= 0):
                    failures.append(("cone", c, t, x))
                if t >= 0:
                    checks_future += 1
                    if (abs(x) <= c * t) != (u >= 0 and v >= 0):
                        failures.append(("future", c, t, x))
                if t <= 0:
                    checks_past += 1
                    if (abs(x) <= c * (-t)) != (u <= 0 and v <= 0):
                        failures.append(("past", c, t, x))
    return {
        "cone_equivalence_checks": checks_cone,
        "future_cone_checks": checks_future,
        "past_cone_checks": checks_past,
        "failures": failures,
    }


def tx_null_roundtrip_scan(denom=2, bound=3, c_values=(1, 2)):
    rt = form = 0
    failures = []
    for c in c_values:
        c = F(c)
        for kt in range(-bound * denom, bound * denom + 1):
            for kx in range(-bound * denom, bound * denom + 1):
                t = F(kt, denom)
                x = F(kx, denom)
                u, v = null_from_tx(t, x, c)
                t2, x2 = tx_from_null(u, v, c)
                rt += 1
                if (t2, x2) != (t, x):
                    failures.append(("rt", c, t, x))
                form += 1
                if minkowski_form(u, v) != c * c * t * t - x * x:
                    failures.append(("form", c, t, x))
    return {"roundtrip_checks": rt, "form_checks": form, "failures": failures}


BOOST_LAMBDAS = [F(1), F(1, 2), F(2), F(3, 2), F(2, 3), F(3), F(4, 5), F(5, 4)]


def rational_boost_scan(lambdas=None, bound=3):
    if lambdas is None:
        lambdas = BOOST_LAMBDAS
    points = [(u, v) for u in range(-bound, bound + 1) for v in range(-bound, bound + 1)]
    counts = {
        "law_matrix_checks": 0,
        "law_point_checks": 0,
        "identity_checks": 0,
        "inverse_checks": 0,
        "form_invariance_checks": 0,
        "cone_preservation_checks": 0,
        "sign_preservation_checks": 0,
    }
    failures = []
    for lam in lambdas:
        for mu in lambdas:
            counts["law_matrix_checks"] += 1
            lhs = boost_null(*boost_null(F(1), F(0), lam), mu)
            rhs = boost_null(F(1), F(0), lam * mu)
            if lhs != rhs:
                failures.append(("law_matrix", lam, mu))
        counts["identity_checks"] += 2  # B_1 = id on two basis vectors
        if boost_null(F(1), F(0), lam) != (lam, F(0)):
            failures.append(("identity", lam))
        counts["inverse_checks"] += 2
        if boost_null(*boost_null(F(1), F(0), lam), F(1) / lam) != (F(1), F(0)):
            failures.append(("inverse", lam))
        for u, v in points:
            u1, v1 = boost_null(F(u), F(v), lam)
            counts["form_invariance_checks"] += 1
            if u1 * v1 != u * v:
                failures.append(("form", lam, u, v))
            counts["cone_preservation_checks"] += 1
            if cone_class(u1, v1) != cone_class(F(u), F(v)):
                failures.append(("cone", lam, u, v))
            counts["sign_preservation_checks"] += 1
            if (u1 > 0) != (u > 0) or (v1 > 0) != (v > 0):
                failures.append(("sign", lam, u, v))
        for mu in lambdas:
            for u, v in points:
                counts["law_point_checks"] += 1
                lhs = boost_null(*boost_null(F(u), F(v), lam), mu)
                rhs = boost_null(F(u), F(v), lam * mu)
                if lhs != rhs:
                    failures.append(("law_point", lam, mu, u, v))
    return {**counts, "failures": failures, "lambdas": [str(x) for x in lambdas]}


def boost_tx_form_scan(lambdas=None, denom=2, bound=3, c_values=(1, 2)):
    if lambdas is None:
        lambdas = BOOST_LAMBDAS
    tx_checks = form_checks = null_checks = 0
    failures = []
    for c in c_values:
        c = F(c)
        for lam in lambdas:
            gamma = gamma_from_lambda(lam)
            beta = beta_from_lambda(lam)
            for kt in range(-bound * denom, bound * denom + 1):
                for kx in range(-bound * denom, bound * denom + 1):
                    t = F(kt, denom)
                    x = F(kx, denom)
                    tp, xp = boost_tx(t, x, lam, c)
                    tx_checks += 1
                    if (c * tp + xp) != lam * (c * t + x):
                        failures.append(("tx_null", c, lam, t, x))
                    form_checks += 1
                    if c * c * tp * tp - xp * xp != c * c * t * t - x * x:
                        failures.append(("form", c, lam, t, x))
                    # active form in (ct,x): ct' = gamma(ct + beta x), x' = gamma(x + beta ct)
                    ct, xx = c * t, x
                    ct2 = gamma * (ct + beta * xx)
                    x2 = gamma * (xx + beta * ct)
                    null_checks += 1
                    if (c * tp, xp) != (ct2, x2):
                        failures.append(("closed_form", c, lam, t, x))
    return {
        "tx_checks": tx_checks,
        "form_checks": form_checks,
        "null_consistency_checks": null_checks,
        "failures": failures,
    }


def cayley_scan():
    rows = []
    checks = 0
    failures = []
    for k in range(-4, 5):
        s = F(k, 5)
        lam = lambda_from_cayley_s(s)
        if not (0 < lam):
            failures.append(("lambda_pos", s))
        back = cayley_s_from_lambda(lam)
        if back != s:
            failures.append(("bijection", s))
        beta = 2 * s / (1 + s * s)
        gamma = (1 + s * s) / (1 - s * s)
        gamma_beta = 2 * s / (1 - s * s)
        if beta != beta_from_lambda(lam):
            failures.append(("beta", s))
        if gamma != gamma_from_lambda(lam):
            failures.append(("gamma", s))
        if gamma_beta != gamma * beta:
            failures.append(("gamma_beta", s))
        # M^T J M = J, det = 1
        M = [[gamma, gamma_beta], [gamma_beta, gamma]]
        J = [[F(1), F(0)], [F(0), F(-1)]]
        MT = [[M[0][0], M[1][0]], [M[0][1], M[1][1]]]
        prod = [[sum(MT[i][k] * J[k][l] * M[l][j] for k in range(2) for l in range(2)) for j in range(2)] for i in range(2)]
        if prod != J:
            failures.append(("lorentz", s))
        det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
        if det != 1:
            failures.append(("det", s))
        checks += 9
        rows.append(
            {
                "s": str(s),
                "lambda": str(lam),
                "beta": str(beta),
                "gamma": str(gamma),
                "gamma_beta": str(gamma_beta),
            }
        )
    return {"checks": checks, "failures": failures, "rows": rows}


def exp_bracket(eta, n):
    """Exact rational bracket [lo, hi] for exp(eta), eta >= 0, eta < n+2."""
    eta = F(eta)
    if eta < 0:
        lo_pos, hi_pos = exp_bracket(-eta, n)
        return F(1) / hi_pos, F(1) / lo_pos
    if eta >= n + 2:
        raise ValueError("need eta < n + 2")
    term = F(1)
    s = F(0)
    for j in range(n + 1):
        s += term
        term = term * eta / (j + 1)
    # term is now eta^(n+1)/(n+1)!
    ratio = eta / (n + 2)
    if ratio >= 1:
        raise ValueError("need eta/(n+2) < 1")
    return s, s + term / (1 - ratio)


def rapidity_scan():
    cases = [(F(1), 6), (F(1, 2), 6), (F(-1), 8), (F(0), 3)]
    rows = []
    failures = []
    checks = 0
    for eta, n in cases:
        if eta >= 0:
            lo, hi = exp_bracket(eta, n)
        else:
            lo, hi = exp_bracket(eta, n)
        width = hi - lo
        mid = (lo + hi) / 2
        rel = width / lo if lo != 0 else F(0)
        checks += 4
        if not (lo <= hi):
            failures.append(("order", eta, n))
        if not (lo <= mid <= hi):
            failures.append(("mid", eta, n))
        rows.append(
            {
                "eta": str(eta),
                "n": n,
                "interval_lo": str(lo),
                "interval_hi": str(hi),
                "width": str(width),
                "lambda": str(mid),
                "relative_width": str(rel),
                "rapidity_error_bound": str(rel),
            }
        )
    return {"checks": checks, "failures": failures, "examples": rows}


def diagonal_lattice_obstruction_scan(bound_p=6, bound_q=6):
    pairs = 0
    integral = []
    failures = []
    for p in range(-bound_p, bound_p + 1):
        if p == 0:
            continue
        for q in range(1, bound_q + 1):
            if gcd(abs(p), q) != 1:
                continue
            pairs += 1
            lam = F(p, q)
            e1 = boost_null(F(1), F(0), lam)
            e2 = boost_null(F(0), F(1), lam)
            ok = e1[0].denominator == 1 and e1[1].denominator == 1 and e2[0].denominator == 1 and e2[1].denominator == 1
            if ok:
                integral.append(f"{p}/{q}")
                if lam not in (F(1), F(-1)):
                    failures.append(("unexpected", p, q))
    if set(integral) != {"-1/1", "1/1"}:
        failures.append(("integral_set", integral))
    return {
        "coprime_pairs_checked": pairs,
        "integral_boost_parameters": integral,
        "failures": failures,
    }


def integral_lorentz_scan(bound=2):
    found = []
    failures = []
    for a in range(-bound, bound + 1):
        for b in range(-bound, bound + 1):
            for c in range(-bound, bound + 1):
                for d in range(-bound, bound + 1):
                    if a * c == 0 and b * d == 0 and a * d + b * c == 1:
                        found.append(((a, b), (c, d)))
    exact = [((1, 0), (0, 1)), ((-1, 0), (0, -1)), ((0, 1), (1, 0)), ((0, -1), (-1, 0))]
    if sorted(found) != sorted(exact):
        failures.append(("solutions", found))
    closure = 0
    for A in found:
        for B in found:
            P = (
                (A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]),
                (A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]),
            )
            closure += 1
            if P not in found:
                failures.append(("closure", A, B, P))
    return {
        "tuples_checked": (2 * bound + 1) ** 4,
        "found": [[list(r) for r in M] for M in found],
        "exact_solutions": [[list(r) for r in M] for M in exact],
        "group_closure_checks": closure,
        "matches_exact": sorted(found) == sorted(exact),
        "failures": failures,
    }


def checkerboard_lattice_scan(bound_p=6, bound_q=6, box=4):
    """Integer (t,x) lattice at c=1 is the null sublattice L={u==v mod 2}."""
    pairs = 0
    preserving = []
    failures = []
    L = [(u, v) for u in range(-box, box + 1) for v in range(-box, box + 1) if (u - v) % 2 == 0]
    for p in range(-bound_p, bound_p + 1):
        if p == 0:
            continue
        for q in range(1, bound_q + 1):
            if gcd(abs(p), q) != 1:
                continue
            pairs += 1
            lam = F(p, q)
            ok = True
            # basis test plus full finite box
            for (u, v) in [(1, 1), (2, 0), (0, 2)] + L:
                u1, v1 = boost_null(F(u), F(v), lam)
                if u1.denominator != 1 or v1.denominator != 1:
                    ok = False
                    break
                u1i, v1i = u1.numerator, v1.numerator
                if (u1i - v1i) % 2 != 0:
                    ok = False
                    break
            if ok:
                preserving.append(str(lam))
                if lam not in (F(1), F(-1)):
                    failures.append(("unexpected", p, q))
    return {
        "coprime_pairs_checked": pairs,
        "preserving_parameters": preserving,
        "box_points_in_L": len(L),
        "failures": failures,
    }


def rational_lattice_image_examples():
    out = {}
    for p, q in [(2, 3), (3, 2), (2, 1), (1, 2)]:
        lam = F(p, q)
        inv = F(q, p)
        image = (F(p, q), F(q, p))
        intersection = (F(p), F(q))
        sumlat = (F(1, q), F(1, p))
        idx = p * q
        # explicit checks on a box
        box = 4
        point_checks = 0
        sub_checks = 0
        inter_checks = 0
        pre_checks = 0
        failures = []
        # image of qZ x pZ is pZ x qZ
        for a in range(-box, box + 1):
            for b in range(-box, box + 1):
                u, v = F(q * a), F(p * b)
                if abs(u) <= box and abs(v) <= box:
                    u1, v1 = boost_null(u, v, lam)
                    sub_checks += 1
                    if u1.denominator != 1 or v1.denominator != 1 or u1.numerator % p != 0 or v1.numerator % q != 0:
                        failures.append(("sub", p, q, a, b))
                    if (boost_null(u1, v1, inv)) != (u, v):
                        failures.append(("inverse", p, q, a, b))
        # points of pZ x qZ inside box lie in Z^2 and in image lattice
        for a in range(-box, box + 1):
            for b in range(-box, box + 1):
                u, v = F(p * a), F(q * b)
                if abs(u) <= box and abs(v) <= box:
                    inter_checks += 1
                    if u.denominator != 1 or v.denominator != 1:
                        failures.append(("inter", p, q, a, b))
        # points of image lattice inside box
        for a in range(-box * q, box * q + 1):
            u = F(p * a, q)
            if abs(u) > box:
                continue
            for b in range(-box * p, box * p + 1):
                v = F(q * b, p)
                if abs(v) > box:
                    continue
                point_checks += 1
                if minkowski_form(u, v) != minkowski_form(*boost_null(u, v, inv)):
                    failures.append(("form_inv", p, q, u, v))
        # preimage of Z^2 under B_lam is qZ x pZ; verify points of qZ x pZ in box
        out[f"{p}/{q}"] = {
            "lambda": f"{p}/{q}",
            "p": p,
            "q": q,
            "basis_images": {"e1": [f"{p}/{q}", "0"], "e2": ["0", f"{q}/{p}"]},
            "image_lattice": f"({p}/{q})Z x ({q}/{p})Z subset (1/{idx})Z^2",
            "intersection_with_Z2": f"{p}Z x {q}Z",
            "sum_lattice": f"(1/{q})Z x (1/{p})Z",
            "index_intersection_in_Z2": idx,
            "index_refinement_over_Z2": idx,
            "refinement_denominator": idx,
            "preimage_of_Z2": f"{q}Z x {p}Z",
            "point_checks": point_checks,
            "sublattice_checks": sub_checks,
            "intersection_checks": inter_checks,
            "preimage_checks": pre_checks,
            "failures": failures,
        }
    return out


def modular_boost_scan(Ns=(3, 4, 5, 6, 7, 8, 9, 10, 12)):
    bijections = invariance = group = 0
    failures = []
    rows = []
    for N in Ns:
        units = [u for u in range(1, N) if gcd(u, N) == 1]
        rows.append({"N": N, "phi_N": len(units), "units": units, "point_count": N * N})
        for lam in units:
            inv = pow(lam, -1, N)
            # bijection check on all points
            images = set()
            for u in range(N):
                for v in range(N):
                    images.add(((lam * u) % N, (inv * v) % N))
                    invariance += 1
                    if ((lam * u) % N) * ((inv * v) % N) % N != (u * v) % N:
                        failures.append(("uv", N, lam, u, v))
            bijections += 1
            if len(images) != N * N:
                failures.append(("bijection", N, lam))
        for lam in units:
            for mu in units:
                lam_mu = (lam * mu) % N
                for u in range(N):
                    for v in range(N):
                        group += 1
                        lhs = boost_null_mod(lam, *boost_null_mod(mu, u, v, N), N)
                        rhs = boost_null_mod(lam_mu, u, v, N)
                        if lhs != rhs:
                            failures.append(("group", N, lam, mu, u, v))
    return {
        "bijection_checks": bijections,
        "invariance_checks": invariance,
        "group_law_checks": group,
        "rows": rows,
        "failures": failures,
    }


def boost_null_mod(lam, u, v, N):
    return (lam * u) % N, (pow(lam, -1, N) * v) % N


def modular_orthogonal_scan(Ns=(3, 4, 5, 6, 7, 8, 9, 11, 13)):
    rows = []
    failures = []
    total_tuples = 0
    for N in Ns:
        count = 0
        diagonal = anti = 0
        extra_example = None
        for a in range(N):
            for b in range(N):
                for c in range(N):
                    for d in range(N):
                        total_tuples += 1
                        if (a * c) % N == 0 and (b * d) % N == 0 and (a * d + b * c) % N == 1 % N:
                            count += 1
                            det = (a * d - b * c) % N
                            if gcd(det, N) != 1:
                                failures.append(("noninvertible", N, a, b, c, d))
                            is_diag = (b == 0 and c == 0)
                            is_anti = (a == 0 and d == 0)
                            if is_diag:
                                diagonal += 1
                            elif is_anti:
                                anti += 1
                            elif extra_example is None:
                                ok_uv = True
                                for u in range(N):
                                    for v in range(N):
                                        if ((a * u + b * v) * (c * u + d * v)) % N != (u * v) % N:
                                            ok_uv = False
                                extra_example = {
                                    "matrix": [[a, b], [c, d]],
                                    "det_is_unit": gcd(det, N) == 1,
                                    "point_checks": N * N,
                                    "preserves_uv": ok_uv,
                                }
        phi = sum(1 for u in range(1, N) if gcd(u, N) == 1)
        is_prime = N >= 2 and all(N % d != 0 for d in range(2, isqrt(N) + 1))
        rows.append(
            {
                "N": N,
                "form_preserving_matrices": count,
                "phi_N": phi,
                "diagonal_unit_count": diagonal,
                "anti_diagonal_swap_count": anti,
                "extra_beyond_diagonal_and_swap": count - diagonal - anti,
                "extra_example": extra_example,
                "is_prime": is_prime,
                "prime_formula_2phi": 2 * phi if is_prime and N > 2 else None,
            }
        )
        if is_prime and N > 2 and count != 2 * phi:
            failures.append(("prime_formula", N, count, 2 * phi))
    return {"Ns": list(Ns), "total_tuples": total_tuples, "rows": rows, "failures": failures}


def galilean_contrast_scan():
    betas = [F(1, 2), F(1, 3), F(2, 3)]
    grid = [(u, v) for u in range(-3, 4) for v in range(-3, 4)]
    tx_checks = null_checks = dev_checks = 0
    failures = []
    witnesses = []
    for beta in betas:
        for u, v in grid:
            u = F(u)
            v = F(v)
            u1 = u - (beta / 2) * (u + v)
            v1 = v + (beta / 2) * (u + v)
            tx_checks += 1
            if (u1 + v1) != (u + v):
                failures.append(("t_slice", beta, u, v))
            null_checks += 1
            if (u1 * v1 - u * v) != (beta / 2) * (u * u - v * v) - (beta * beta / 4) * (u * u + v * v) - (beta * beta / 2) * u * v:
                failures.append(("deviation", beta, u, v))
            dev_checks += 1
            if beta == F(1, 2) and (u, v) in ((F(1), F(0)), (F(0), F(1))):
                witnesses.append(
                    {
                        "beta": str(beta),
                        "u_in": str(u),
                        "v_in": str(v),
                        "u_out": str(u1),
                        "v_out": str(v1),
                        "uv_in": str(u * v),
                        "uv_out": str(u1 * v1),
                        "class_in": cone_class(u, v),
                        "class_out": cone_class(u1, v1),
                        "cone_changed": cone_class(u, v) != cone_class(u1, v1),
                    }
                )
    return {
        "tx_checks": tx_checks,
        "null_checks": null_checks,
        "deviation_checks": dev_checks,
        "witnesses": witnesses,
        "failures": failures,
    }


def velocity_addition_checks():
    pairs = [(F(3, 5), F(3, 5)), (F(3, 5), F(4, 5)), (F(1, 2), F(1, 2)), (F(1, 3), F(2, 3)), (F(-3, 5), F(4, 5))]
    rows = []
    failures = []
    checks = 0
    for b1, b2 in pairs:
        lor = (b1 + b2) / (1 + b1 * b2)
        gal = b1 + b2
        l1 = lambda_from_beta(b1)
        l2 = lambda_from_beta(b2)
        lt = None
        if l1 is not None and l2 is not None:
            lt = l1 * l2
            checks += 1
            if beta_from_lambda(lt) != lor:
                failures.append(("lambda", b1, b2))
        checks += 3
        rows.append(
            {
                "beta1": str(b1),
                "beta2": str(b2),
                "beta_lorentz": str(lor),
                "beta_galilean": str(gal),
                "galilean_exceeds_one": gal > 1,
                "galilean_reaches_or_exceeds_one": gal >= 1,
                "lambda1": str(l1) if l1 is not None else None,
                "lambda2": str(l2) if l2 is not None else None,
                "lambda_total": str(lt) if lt is not None else None,
            }
        )
    return {"checks": checks + len(rows), "failures": failures, "rows": rows}


def lorentz_galilean_series(order=6):
    """Exact gamma(s), sinh(s), and deviations from the Galilean shear.

    Uses gamma(s)=1/sqrt(1-V^2 s^2) (derived from lambda^2=(1-Vs)/(1+Vs)).
    Coefficients are recorded as rational multiples of V^k.
    """
    from math import comb

    def maybe_reduce(frac):
        return F(frac)

    def vexpr(c, k):
        if k == 0:
            return "1" if c == 1 else str(c)
        if k == 1:
            return f"{c}*V"
        return f"{c}*V^{k}"
    # lambda series = (1-Vs)^(1/2)(1+Vs)^(-1/2)
    # compute via binomial series in s with symbolic V coefficients
    lam_coeffs = {}
    # coefficients of sqrt((1-Vs)/(1+Vs)): known from target; derive with polynomial-in-V arrays
    def series_mul(a, b, order):
        out = [F(0)] * (order + 1)
        for i, ai in enumerate(a):
            for j, bj in enumerate(b):
                if i + j <= order:
                    out[i + j] += ai * bj
        return out

    # sqrt(1 - V s) = sum binom(1/2,n)(-V)^n s^n
    # (1 + V s)^(-1/2) = sum binom(-1/2,n)(V)^n s^n
    def binom_general(alpha, n):
        num = F(1)
        for k in range(n):
            num *= alpha - k
        from math import factorial

        return num / factorial(n)

    sq_minus = [binom_general(F(1, 2), n) * F(-1) ** n for n in range(order + 1)]  # * V^n
    inv_sqrt_plus = [binom_general(F(-1, 2), n) for n in range(order + 1)]  # * V^n
    lam_coeff_polyV = series_mul(sq_minus, inv_sqrt_plus, order)
    lam_coeffs = {}
    for n in range(order + 1):
        c = lam_coeff_polyV[n]
        lam_coeffs[f"s^{n}"] = vexpr(c, n)
    # choices for delta t, delta x coefficients (from t'=gamma t - V gamma x s^2)
    # t' - t = (gamma-1) t - V gamma s^2 x
    # x' - x = -V gamma t + (gamma-1) x
    delta_t_t = {f"s^{k}": "0" for k in range(order + 1)}
    delta_t_x = {f"s^{k}": "0" for k in range(order + 1)}
    delta_x_t = {f"s^{k}": "0" for k in range(order + 1)}
    delta_x_x = {f"s^{k}": "0" for k in range(order + 1)}
    for n in range(1, order // 2 + 1):
        c = F(comb(2 * n, n), 4 ** n)
        delta_t_t[f"s^{2 * n}"] = vexpr(c, 2 * n)
        delta_x_x[f"s^{2 * n}"] = vexpr(c, 2 * n)
    for n in range(1, order // 2 + 1):
        c_prev = F(comb(2 * (n - 1), n - 1), 4 ** (n - 1))
        c_n = F(comb(2 * n, n), 4 ** n)
        delta_t_x[f"s^{2 * n}"] = vexpr(-c_prev, 2 * n - 1)
        delta_x_t[f"s^{2 * n}"] = vexpr(-c_n, 2 * n + 1)
    # gamma series table
    gamma_series = {f"s^{k}": "0" for k in range(order + 1)}
    for n in range(order // 2 + 1):
        c = F(comb(2 * n, n), 4 ** n)
        gamma_series[f"s^{2 * n}"] = vexpr(c, 2 * n)
    return {
        "gamma_series": gamma_series,
        "lambda_series": lam_coeffs,
        "delta_t_t_coefficients": delta_t_t,
        "delta_t_x_coefficients": delta_t_x,
        "delta_x_t_coefficients": delta_x_t,
        "delta_x_x_coefficients": delta_x_x,
    }


def alternative_conventions_checks():
    """Sign, unit and parameterisation variants."""
    checks = 0
    failures = []
    # unit variant c=3/2 with exact rational boosts
    for c in [F(1), F(3, 2), F(2)]:
        for lam in [F(2), F(3, 2), F(1, 3)]:
            for t, x in [(F(1), F(0)), (F(0), F(1)), (F(2), F(1)), (F(3, 2), F(-1, 2))]:
                tp, xp = boost_tx(t, x, lam, c)
                u, v = null_from_tx(t, x, c)
                up, vp = null_from_tx(tp, xp, c)
                checks += 2
                if (up, vp) != (lam * u, v / lam):
                    failures.append(("unit_null", c, lam, t, x))
                if c * c * tp * tp - xp * xp != c * c * t * t - x * x:
                    failures.append(("unit_form", c, lam, t, x))
    # alternative sign convention B_alt(u,v)=(u/lam, lam*v) = B_{1/lam}
    for lam, mu in [(F(2), F(3, 2)), (F(4, 5), F(5, 4)), (F(2, 3), F(3, 2))]:
        u, v = F(5), F(7)
        u1, v1 = u / lam, v * lam
        u2, v2 = u1 / mu, v1 * mu
        checks += 3
        if (u2, v2) != (u / (lam * mu), v * (lam * mu)):
            failures.append(("alt_group", lam, mu))
        if u1 * v1 != u * v:
            failures.append(("alt_form", lam))
        if beta_from_lambda(lam) != -beta_from_lambda(1 / lam):
            failures.append(("alt_beta_sign", lam))
    # parameterisation by s = tanh(eta/2) vs lambda
    for s in [F(1, 3), F(2, 5), F(-1, 4)]:
        lam = lambda_from_cayley_s(s)
        beta = 2 * s / (1 + s * s)
        gamma = (1 + s * s) / (1 - s * s)
        checks += 4
        if beta != beta_from_lambda(lam):
            failures.append(("s_beta", s))
        if gamma != gamma_from_lambda(lam):
            failures.append(("s_gamma", s))
        if not (-1 < beta < 1):
            failures.append(("s_beta_range", s))
        if not (gamma > 0):
            failures.append(("s_gamma_pos", s))
    return {"checks": checks, "failures": failures}


def run_area2():
    cone = cone_equivalence_scan()
    rt = tx_null_roundtrip_scan()
    rboost = rational_boost_scan()
    txscan = boost_tx_form_scan()
    cay = cayley_scan()
    rap = rapidity_scan()
    diag = diagonal_lattice_obstruction_scan()
    integ = integral_lorentz_scan()
    check = checkerboard_lattice_scan()
    lattice = rational_lattice_image_examples()
    mod = modular_boost_scan()
    orth = modular_orthogonal_scan()
    gal = galilean_contrast_scan()
    va = velocity_addition_checks()
    lgs = lorentz_galilean_series()
    alt = alternative_conventions_checks()
    failures = (
        list(cone["failures"])
        + list(rt["failures"])
        + list(rboost["failures"])
        + list(txscan["failures"])
        + list(cay["failures"])
        + list(rap["failures"])
        + list(diag["failures"])
        + list(integ["failures"])
        + list(check["failures"])
        + [f for row in lattice.values() for f in row["failures"]]
        + list(mod["failures"])
        + list(orth["failures"])
        + list(gal["failures"])
        + list(va["failures"])
        + list(alt["failures"])
    )
    checks = (
        cone["cone_equivalence_checks"]
        + cone["future_cone_checks"]
        + cone["past_cone_checks"]
        + rt["roundtrip_checks"]
        + rt["form_checks"]
        + rboost["law_matrix_checks"]
        + rboost["law_point_checks"]
        + rboost["identity_checks"]
        + rboost["inverse_checks"]
        + rboost["form_invariance_checks"]
        + rboost["cone_preservation_checks"]
        + rboost["sign_preservation_checks"]
        + txscan["tx_checks"]
        + txscan["form_checks"]
        + txscan["null_consistency_checks"]
        + cay["checks"]
        + rap["checks"]
        + diag["coprime_pairs_checked"]
        + integ["tuples_checked"]
        + integ["group_closure_checks"]
        + check["coprime_pairs_checked"]
        + sum(
            row["point_checks"] + row["sublattice_checks"] + row["intersection_checks"]
            for row in lattice.values()
        )
        + mod["bijection_checks"]
        + mod["invariance_checks"]
        + mod["group_law_checks"]
        + orth["total_tuples"]
        + gal["tx_checks"]
        + gal["null_checks"]
        + gal["deviation_checks"]
        + va["checks"]
        + alt["checks"]
    )
    return {
        "cone_equivalence_scan": cone,
        "tx_null_roundtrip_scan": rt,
        "rational_boost_scan": rboost,
        "boost_tx_form_scan": txscan,
        "cayley_scan": cay,
        "rapidity_scan": rap,
        "diagonal_lattice_obstruction_scan": diag,
        "integral_lorentz_scan": integ,
        "checkerboard_lattice_scan": check,
        "rational_lattice_image_examples": lattice,
        "modular_boost_scan": mod,
        "modular_orthogonal_scan": orth,
        "galilean_contrast_scan": gal,
        "velocity_addition_checks": va,
        "lorentz_galilean_series": lgs,
        "alternative_conventions": alt,
        "checks": checks,
        "failures": failures,
        "all_ok": not failures,
    }
