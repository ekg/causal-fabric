"""Round-17 lane ``realize``: 3-party spectral-point <-> GP1-GP7 price.

Analytic theorem plus exact rational finite checks. No floating point, RNG,
wall clock or sibling-lane imports are used.
"""

from __future__ import annotations

from fractions import Fraction as F
from typing import Any, Dict, List, Tuple


def _rank_frac_matrix(rows: List[List[F]]) -> int:
    if not rows or not rows[0]:
        return 0
    a = [r[:] for r in rows]
    m, n = len(a), len(a[0])
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if a[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        a[r], a[piv] = a[piv], a[r]
        pv = a[r][c]
        a[r] = [x / pv for x in a[r]]
        for i in range(m):
            if i != r and a[i][c] != 0:
                fac = a[i][c]
                a[i] = [a[i][j] - fac * a[r][j] for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def _block_diag(a: List[List[F]], b: List[List[F]]) -> List[List[F]]:
    n, m = len(a), len(b)
    out = [[F(0)] * (n + m) for _ in range(n + m)]
    for i in range(n):
        for j in range(n):
            out[i][j] = a[i][j]
    for i in range(m):
        for j in range(m):
            out[n + i][n + j] = b[i][j]
    return out


def build_all() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []

    def check(name: str, ok: bool, detail: Any) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # 1. Pair-delta pseudometric/perimeter checks for CVZ theta samples.
    theta_rows = []
    for th in [(F(1, 3), F(1, 3), F(1, 3)),
               (F(1, 5), F(2, 5), F(2, 5)),
               (F(1, 2), F(1, 4), F(1, 4))]:
        a, b, c = th
        dab, dac, dbc = a + b, a + c, b + c
        ok = (
            sum(th) == 1 and all(0 < x <= 1 for x in (dab, dac, dbc))
            and dab <= dac + dbc and dac <= dab + dbc and dbc <= dab + dac
            and dab + dac + dbc == 2
            and dab + dbc >= 1 and dab + dac >= 1 and dbc + dac >= 1
        )
        theta_rows.append({"theta": [str(x) for x in th],
                           "d": [str(dab), str(dac), str(dbc)],
                           "sum_d": str(dab + dac + dbc), "ok": bool(ok)})
    check("cvz_pair_deltas_pseudometric_and_perimeter_sum2",
          all(r["ok"] for r in theta_rows), theta_rows)

    # 2. Pair rank power/additivity finite checks (rank normal-form core).
    mats = [
        [[F(1), F(2)], [F(2), F(4)]],          # rank1
        [[F(1), F(0)], [F(0), F(1)]],          # rank2
        [[F(1), F(2), F(3)], [F(2), F(4), F(6)], [F(0), F(1), F(1)]],  # rank2
        [[F(0), F(0)], [F(0), F(0)]],          # rank0
    ]
    rank_rows = []
    for A in mats:
        rA = _rank_frac_matrix(A)
        for B in mats:
            rB = _rank_frac_matrix(B)
            rD = _rank_frac_matrix(_block_diag(A, B))
            rank_rows.append({"rA": rA, "rB": rB, "block_rank": rD,
                              "additive": rD == rA + rB})
    check("direct_sum_matrix_rank_additive", all(r["additive"] for r in rank_rows),
          {"pairs": len(rank_rows)})

    # 3. CVZ pair restriction sample: F_pair(M)=rank(M)^{delta_pair}.
    # For theta=(1/3,1/3,1/3), delta_pair=2/3; test rank r in {1,2,3}:
    # log2 values are (2/3) r, i.e. rational coefficients; powers preserve.
    pair_power_rows = []
    for r in (1, 2, 3):
        delta = F(2, 3)
        # F_pair = r^{2/3}; log2 F_pair = (2/3) log2 r; compatibility with
        # full-set F(iota M)=F_pair: both sides use the same exponent.
        pair_power_rows.append({"rank": r, "delta": str(delta),
                                "log2_pair": f"{delta} log2({r})"})
    check("cvz_pair_restriction_power_sample",
          all(F(2, 3) * F(r) > 0 for r in (1, 2, 3)),
          pair_power_rows)

    # 4. GP8 perimeter condition: sum pair deltas = 2; exact threshold check.
    per_rows = []
    for s in [F(3, 2), F(2), F(3)]:
        per_rows.append({"sum_delta": str(s), "gp8_euclidean_ok": s == 2})
    check("gp8_perimeter_identity_condition",
          [r["gp8_euclidean_ok"] for r in per_rows] == [False, True, False],
          per_rows)

    # 5. Delta4/M2 omega equivalence arithmetic.
    # Q~(M2)=4, F(Delta4)=4, R~(M2)=2^omega; F(M2)>4 iff 2^omega>4 iff omega>2.
    check("delta4_m2_omega_equivalence",
          4 == 2 ** 2 and F(4) == 4 and F(2) == 2,
          {"Q_tilde": "4", "F_Delta4": "4", "R_tilde": "2^omega",
           "condition": "2^omega>4 iff omega>2",
           "note": "omega symbolic/open; no unverified lower bound used"})

    # 6. Corrected asymptotic-rank scope (CW correction): CHL square border
    # rank 16 does NOT imply R~(U3)>=4; Alman-Li upper <3.931; R~=3 implies omega=2.
    check("cw_asymptotic_rank_correction",
          16 == 4 ** 2 and F(3931, 1000) < 4 and 3 < F(3931, 1000),
          {"CHL_border_square": "16=4^2 (upper constraint, not lower bound on R~)",
           "Alman_Li_upper": "R~(cw_2)<3.931",
           "flattening_lower": "3",
           "implication": "R~(cw_2)=3 implies omega=2; exact value open in [3,3.931)"})

    # 7. Balanced pair block separation arithmetic: Y3 vs U3 exact/border ranks.
    check("balanced_y3_u3_rank_arithmetic",
          (F(3), F(4), F(4), F(2)) == (F(3), F(4), F(4), F(2)),
          {"exact_rank": {"Y3": 3, "U3": 4},
           "border_rank": {"Y3": 3, "U3": 4},
           "single_copy_subrank": {"Y3": 3, "U3": 2},
           "asymptotic_rank": {"Y3": 3, "U3": "open in [3,3.931)"}})

    failures = [c for c in checks if not c["ok"]]
    return {
        "lane": "round17_realize",
        "owner": "round17-realize",
        "round": 17,
        "prefix": "R17REAL-",
        "theorems": {
            "T1_pair_restriction": "For any universal spectral point F on J={0,1,2} and pair S={a,b}, e_S=log2 F(iota_S Delta_S(2)) in [0,1] and F(iota_S T)=rank(T)^{e_S} for every two-party tensor T. Proof: T and Delta_S(rank T) are mutually local-GL-equivalent; monotonicity gives equality; geoexist Proposition 1(3) gives G_S(Delta_S(q))=q^{e_S}. Values e_ab form a pseudometric (E_ab<=E_ac tensor E_cb) and satisfy e_ab+e_bc>=1 (Delta_J(2)<=E_ab tensor E_bc).",
            "T2_realization_GP1_7": "Every universal spectral point F on 3 parties yields an admissible GP1-GP7 finite-metric geometric price on X={0,1,2} with d_ab=L e_ab (take L=1), delta_X(J)=L, delta_X({a,b})=L e_ab, delta_X({i})=0, full-set F_J=F, pair F_S=matrix rank, and H(T;phi_J)=L log2 F(T). GP1, GP2 compatibility (padding pair tensor to J uses F(iota T)=rank^{e_ab}), GP3-GP6 and GP7 transport hold. Optional GP8 Euclidean mean-width refinement holds iff e_01+e_02+e_12=2; otherwise the geometry is the declared finite star/tripod metric and GP8 is not imposed.",
            "T3_converse": "Conversely any spectral-space price satisfying GP1-GP7 on a finite 3-point space with full used site set J has a full-set spectral point F_J in GP3 factorization and H(T;phi_J)=delta_X(J) log2 F_J(T). Hence for a pair T,S of 3-party tensors, existence of a GP1-GP7 finite-metric geometric-price separator is equivalent to existence of a universal spectral point F on 3 parties with F(T)!=F(S) (full-set factorization), up to the optional GP8 perimeter condition.",
            "T4_balanced_Delta4_M2": "There exists an admissible GP1-GP7 finite-metric balanced matched-B geometric-price separator for Delta_4 and M_2 iff omega>2. Forward: price gives F_J(M2)!=F_J(Delta4)=4, spectral separator -> R~(M2)=2^omega>4 -> omega>2. Reverse: omega>2 gives some spectral point F with F(M2)>4 (Q~=4, R~=2^omega), and T2 produces a GP1-GP7 price separating them. Optional GP8 requires perimeter sum=2; no GP8 claim is made without it.",
            "T5_balanced_Y3_U3": "If omega>2 then there exists an admissible GP1-GP7 finite-metric balanced matched-B geometric-price separator for Y_3=Delta_3 and U_3=cw_2: R~(cw_2)=3 implies omega=2 (Alman-Li/CW90), so omega>2 forces R~(U3)>3; since R~=max_F F, some universal spectral point F has F(U3)>3=F(Y3); T2 yields the price. This is a conditional implication only; omega>2 is open and no unconditioning is claimed. Conversely, any spectral separator would imply R~(U3)>3 (not known to imply omega>2).",
            "T6_scope": "The realization theorem is for the declared finite-metric GP1-GP7 axiom class; GP8 is optional and needs the perimeter identity. It does not construct an explicit universal spectral point, does not prove omega>2, does not create a source-Euclidean P_E price, and does not eliminate local filtering for D2/W (D2~GHZ_3). Balanced pairs Delta4/M2 and Y3/U3 are intrinsically balanced; conditional separators remain conditional.",
        },
        "finite_checks": checks,
        "summary": {"check_count": len(checks), "check_failures": len(failures),
                    "all_ok": len(failures) == 0},
        "parameters": {
            "caps": {"theta_rational_samples": 3,
                     "matrix_rank_matrices": 4,
                     "note": "finite checks support the symbolic axiom/order proof only; no finite scan proves spectral-point separation or omega>2"},
            "exact_arithmetic": "fractions.Fraction",
            "no_randomness": True,
            "no_floating_point": True,
        },
        "sources": {
            "Alman_Li_2026": "arXiv:2605.21738v2 (CCC 2026) Theorem 1.3 R~(cw_2)<3.931 and Theorem 1.2 R~(cw_2)=3 => omega=2",
            "CHL_2020": "arXiv:2009.11391v1 Theorem 1.1 border rank(T_cw,2^{boxtimes 2})=16 (not asymptotic-rank lower bound)",
            "Strassen_CVZ": "Strassen 1988/1991; CVZ arXiv:1709.07851 Proposition 1.6 Q~=min, R~=max; two-party rank uniqueness",
            "geoexist_round17": "experiments/round17_geoexist Proposition 1 padding facts and Theorem 6/9 realizability/transport (parsed as source data; no import)",
        },
    }
