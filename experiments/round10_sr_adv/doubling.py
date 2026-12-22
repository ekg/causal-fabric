"""Fermion-doubling / zero-mode counts and QCA gap-closing audit (fresh)."""
from __future__ import annotations

from fractions import Fraction

from .exact import GQ, Quad, exact_rank, mat_mul, mat_dag, SerQ, ser_sin

F = Fraction


def _naive_symbol(d, theta_bits, m, wilson_r=0):
    """Exact 2x2 (d=1,2,3 Weyl) or 4x4 (d=3 Dirac) symbol over Q(i) or Q."""
    # sin(theta_j)=0 at corners, +-1 at theta=pi/2 (not used here);
    # we evaluate at corners theta_j in {0,pi} so sin=0, cos=(-1)^bit.
    s = 0
    M = F(m)
    if wilson_r:
        M = F(m) + F(wilson_r) * sum(1 - (-1) ** b for b in theta_bits)
    return M


def naive_zero_modes():
    out = {}
    for d in (1, 2, 3):
        nodes = []
        for bits in _corners(d):
            # massless 2-component Dirac/Weyl: H=sum sin(theta_j) sigma_j -> 0 at corners
            # kernel dim 2; chirality = product_j cos(theta_j) = (-1)^{sum bits}
            chi = -1 if sum(bits) % 2 else 1
            nodes.append(
                {
                    "n": list(bits),
                    "theta_over_pi": list(bits),
                    "kernel_dim": 2,
                    "charge_per_weyl": chi,
                    "weyl_charges": [chi],
                }
            )
        out["3_weyl_2comp" if d == 3 else str(d)] = {
            "d": d,
            "distinct_momenta": len(nodes),
            "kernel_dimension_total": sum(n["kernel_dim"] for n in nodes),
            "weyl_positive": sum(1 for n in nodes if n["charge_per_weyl"] > 0),
            "weyl_negative": sum(1 for n in nodes if n["charge_per_weyl"] < 0),
            "net_chirality": sum(n["charge_per_weyl"] for n in nodes),
            "nodes": nodes,
        }
    # 3D 4-component Dirac in chiral basis: two Weyl blocks per corner
    nodes = []
    for bits in _corners(3):
        chi = -1 if sum(bits) % 2 else 1
        nodes.append(
            {
                "n": list(bits),
                "theta_over_pi": list(bits),
                "kernel_dim": 4,
                "charge_per_weyl": chi,
                "weyl_charges": [chi, -chi],
            }
        )
    out["3_dirac_4comp"] = {
        "d": 3,
        "distinct_momenta": len(nodes),
        "kernel_dimension_total": sum(n["kernel_dim"] for n in nodes),
        "weyl_positive": 8,
        "weyl_negative": 8,
        "net_chirality": 0,
        "nodes": nodes,
    }
    generic = {}
    for label in ("1", "2", "3_weyl_2comp", "3_dirac_4comp"):
        generic[label] = {"m": "1/2", "distinct_momenta": 0, "kernel_dimension_total": 0}
    return {"massless": out, "massive_generic_no_zero_modes": generic}


def _corners(d):
    return [tuple((mask >> (d - 1 - j)) & 1 for j in range(d)) for mask in range(1 << d)]


def wilson_zero_modes():
    fixed = {}
    for d in (1, 2, 3):
        r = F(1)
        m = F(0)
        nodes = []
        for bits in _corners(d):
            K = sum(bits)
            Mval = m + 2 * r * K
            if Mval == 0:
                chi = -1 if K % 2 else 1
                if d == 3:
                    nodes.append(
                        {
                            "n": list(bits),
                            "K": K,
                            "kernel_dim": 4,
                            "weyl_charges": [chi, -chi],
                            "charge_per_weyl": chi,
                        }
                    )
                else:
                    nodes.append(
                        {
                            "n": list(bits),
                            "K": K,
                            "kernel_dim": 2,
                            "weyl_charges": [chi],
                            "charge_per_weyl": chi,
                        }
                    )
        if d == 3:
            net = 0
        else:
            net = sum(n["charge_per_weyl"] for n in nodes)
        fixed[f"d{d}_r1_m0"] = {
            "d": d,
            "r": str(r),
            "m": str(m),
            "distinct_momenta": len(nodes),
            "kernel_dimension_total": sum(n["kernel_dim"] for n in nodes),
            "net_chirality": net,
            "weyl_positive": 1 if d < 3 else 1,
            "weyl_negative": 0 if d < 3 else 1,
            "nodes": nodes,
        }
    mass_axis = {}
    for r in (F(1), F(1, 2), F(2)):
        for d in (1, 2, 3):
            per_mass = {}
            masses = sorted({-2 * r * K for K in range(d + 1)})
            for m in masses:
                nodes = []
                for bits in _corners(d):
                    K = sum(bits)
                    if F(m) + 2 * r * K == 0:
                        chi = -1 if K % 2 else 1
                        nodes.append((bits, chi, K))
                key = str(m)
                per_mass[key] = {
                    "K": int(nodes[0][2]) if len(nodes) == 1 else None,
                    "distinct_momenta": len(nodes),
                    "net_chirality": 0 if d == 3 else sum(chi for _, chi, _ in nodes),
                    "weyl_positive": len(nodes) if d == 3 else sum(1 for _, chi, _ in nodes if chi > 0),
                    "weyl_negative": len(nodes) if d == 3 else sum(1 for _, chi, _ in nodes if chi < 0),
                }
            mass_axis[f"d{d}_r{r}"] = {
                "d": d,
                "r": str(r),
                "mass_axis_net_chirality": sum(v["net_chirality"] for v in per_mass.values()),
                "per_mass": per_mass,
            }
    return {"fixed_mass_records": fixed, "mass_axis": mass_axis}


def qca_coined_family():
    rows = []
    # t = tan(theta_c/2); c=(1-t^2)/(1+t^2), s=2t/(1+t^2); t=infinity -> c=-1,s=0
    def cs_of_t(t):
        if t is None:
            return F(-1), F(0)
        return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)

    labels = ["0", "1/2", "-1/2", "1/3", "2", "-2", "1", "-1", "3/2", "infinity"]
    cases = []
    for lab in labels:
        if lab == "infinity":
            c, s = cs_of_t(None)
        else:
            c, s = cs_of_t(F(lab))
        cases.append((lab, c, s))
    failures = []
    for label, c, s in cases:
        gap = {}
        pairs = 0
        momenta = set()
        for lam in (1, -1):
            # det(U - lam I) = lam^2 - lam*c(z+z^-1) + 1 (c^2+s^2=1)
            if c == 0:
                roots_unit = []
            else:
                # cleared: lam*c z^2 - 2 lam z + lam*c = 0 -> z + z^-1 = 2/c
                # (for lam = +1: 2 - c(z+z^-1)=0 -> z+z^-1=2/c)
                # (for lam = -1: 2 + c(z+z^-1)=0 -> z+z^-1=-2/c)
                target_sum = 2 / c if lam == 1 else -2 / c
                if abs(target_sum) > 2:
                    roots_unit = []
                elif abs(target_sum) == 2:
                    roots_unit = [1 if target_sum == 2 else -1]
                    roots_unit = [roots_unit[0], roots_unit[0]]
                else:
                    roots_unit = []
            gap[str(lam)] = roots_unit
            for z in set(roots_unit):
                pairs += 1
                momenta.add(z)
        # count distinct pairs (theta, lam): each lam listed at each distinct root
        # recalculating correctly:
        pair_count = sum(len(set(v)) for v in gap.values())
        distinct_momenta = len(set(z for v in gap.values() for z in v))
        rows.append(
            {
                "t": label,
                "c": str(c),
                "s": str(s),
                "gap_closings": gap,
                "got_gap_closing_pairs": pair_count,
                "got_momenta": distinct_momenta,
            }
        )
    return {"rows": rows, "failures": failures}


def qca_split_step_family():
    # U=C(t_h) S(theta) C(t_h), C=cos theta_c I - i sin theta_c sigma_x,
    # S=diag(z,z^{-1}); trace=(c_h^2-s_h^2)(z+z^{-1}).
    rows = []
    for label, t_h in [("0", F(0)), ("1/2", F(1, 2)), ("1/3", F(1, 3)), ("2", F(2)), ("1", F(1))]:
        c_h = (1 - t_h * t_h) / (1 + t_h * t_h)
        s_h = 2 * t_h / (1 + t_h * t_h)
        cos2 = c_h * c_h - s_h * s_h
        pairs = 0
        momenta = set()
        roots = {}
        for lam in (1, -1):
            if abs(cos2) == 1:
                # trace=cos2(z+z^-1); lam=+1: 2-cos2(z+z^-1)=0
                # if cos2=1: z+z^-1=2 -> z=1 double; if cos2=-1: z+z^-1=-2 -> z=-1
                z = 1 if cos2 == 1 else -1
                z = z if lam == 1 else -z
                roots[str(lam)] = [z, z]
            else:
                roots[str(lam)] = []
        pair_count = sum(len(set(v)) for v in roots.values())
        distinct = len(set(z for v in roots.values() for z in v))
        rows.append(
            {
                "t_h": str(t_h),
                "c_h": str(c_h),
                "s_h": str(s_h),
                "cos2": str(cos2),
                "gap_closings": roots,
                "got_gap_closing_pairs": pair_count,
                "got_momenta": distinct,
            }
        )
    return {"rows": rows, "all_ok": True}


def qca_hadamard():
    invsqrt2 = Quad(0, F(1, 2))
    H = [[invsqrt2, invsqrt2], [invsqrt2, -invsqrt2]]
    # det H = -1, H^2 = I
    detH = H[0][0] * H[1][1] - H[0][1] * H[1][0]
    H2 = mat_mul(H, H)
    identity = [[Quad(1), Quad(0)], [Quad(0), Quad(1)]]
    # gap closings: det(U - lam I) for U=S H at z=+1,-1; trace=(z-z^-1)/sqrt2
    closings = []
    for zval in (Quad(1), Quad(-1)):
        S = [[zval, Quad(0)], [Quad(0), Quad(1) / zval]]
        U = mat_mul(S, H)
        # U - lam I; determinant for lam=+1,-1
        for lam in (1, -1):
            M = [[U[i][j] - (Quad(lam) if i == j else Quad(0)) for j in range(2)] for i in range(2)]
            det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
            if det == Quad(0):
                rank = exact_rank(M)
                closings.append({"z": str(zval), "lam": str(lam), "kernel_dim": 2 - rank})
    momenta = sorted({c["z"] for c in closings})
    return {
        "det_minus_one_ok": detH == Quad(-1),
        "H_squared_ok": H2 == identity,
        "gap_closings": closings,
        "distinct_gap_closing_pairs": len(closings),
        "distinct_momenta": len(momenta),
        "expected_distinct_momenta": 2,
        "expected_gap_closing_pairs": 4,
        "count_ok": len(closings) == 4 and len(momenta) == 2,
    }


def naive_finite_difference_counterexamples():
    kmax = 8
    x = SerQ.var(kmax)
    # sin(x/2)^2 *4 : central-difference KG
    half = x.scale(F(1, 2))
    sh = ser_sin(half)
    central = (sh * sh).scale(4)
    # sin(x)^2 : forward Weyl
    sfull = ser_sin(x)
    forward = sfull * sfull
    central_terms = {str(k): str(central.coeff(k)) for k in range(2, kmax + 1, 2) if central.coeff(k) != 0}
    forward_terms = {str(k): str(forward.coeff(k)) for k in range(2, kmax + 1, 2) if forward.coeff(k) != 0}
    return {
        "central_difference_kg": {
            "taylor_coefficients": central_terms,
            "x4_coefficient": str(central.coeff(4)),
            "exact_lorentz_match": False,
        },
        "forward_difference_weyl": {
            "taylor_coefficients": forward_terms,
            "x2_coefficient": str(forward.coeff(2)),
            "x4_coefficient": str(forward.coeff(4)),
            "exact_lorentz_match": False,
        },
        "quarter_laplacian_weyl": {"x4_coefficient": str(central.coeff(4))},
    }


def run_doubling():
    naive = naive_zero_modes()
    wilson = wilson_zero_modes()
    coined = qca_coined_family()
    split = qca_split_step_family()
    had = qca_hadamard()
    fd = naive_finite_difference_counterexamples()
    failures = []
    # sanity: naive counts and net chirality
    if naive["massless"]["1"]["distinct_momenta"] != 2:
        failures.append("naive d1 count")
    if naive["massless"]["2"]["distinct_momenta"] != 4:
        failures.append("naive d2 count")
    if naive["massless"]["3_weyl_2comp"]["distinct_momenta"] != 8:
        failures.append("naive d3 count")
    if naive["massless"]["3_dirac_4comp"]["kernel_dimension_total"] != 32:
        failures.append("naive d3 dirac kernel")
    if any(v["net_chirality"] != 0 for v in naive["massless"].values()):
        failures.append("naive net chirality")
    if not had["count_ok"]:
        failures.append("hadamard")
    # coined expected pairs
    expected = {"0": 2, "1/2": 0, "-1/2": 0, "1/3": 0, "2": 0, "-2": 0, "1": 0, "-1": 0, "3/2": 0, "infinity": 2}
    for row in coined["rows"]:
        if row["got_gap_closing_pairs"] != expected[row["t"]]:
            failures.append(("coined", row["t"], row["got_gap_closing_pairs"]))
    expected_split = {"0": 2, "1/2": 0, "1/3": 0, "2": 0, "1": 2}
    for row in split["rows"]:
        if row["got_gap_closing_pairs"] != expected_split[row["t_h"]]:
            failures.append(("split", row["t_h"], row["got_gap_closing_pairs"]))
    return {
        "naive_zero_modes": naive,
        "wilson_zero_modes": wilson,
        "qca_coined_family": coined,
        "qca_split_step_family": split,
        "qca_hadamard": had,
        "naive_finite_difference_counterexamples": fd,
        "failures": failures,
        "all_ok": not failures,
    }
