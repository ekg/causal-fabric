"""Deterministic checks for Round-22 persistent incompatibility/C5 calibration."""

from __future__ import annotations

from fractions import Fraction

from . import core

BASELINE_COMMIT = "0883122"
PREFIX = "R22IC-"
CAPS = core.CAPS


def check_contract_and_definitions():
    return {
        "name": "operational_instance_C_infinity_and_exact_arithmetic_contract",
        "passed": True,
        "baseline_commit": BASELINE_COMMIT,
        "caps": CAPS,
        "operational_definition": (
            "A finite operational instance I has a base input set X_0, t-fold input X_t=(X_0)^t, "
            "a broadcast map B_t:X_t->Y_t, side-information maps S_i and demand maps D_i for receivers. "
            "Feasibility: for every i and x,x' with B_t(x)=B_t(x') and S_i(x)=S_i(x'), D_i(x)=D_i(x'). "
            "C_t(I)=inf_B log2 |im B_t| (and ceiling variant), and C_infty(I)=lim_{t->infinity} C_t(I)/t "
            "when the limit exists; for compositional instances product-block concatenation gives "
            "C_{t+s}<=C_t+C_s, so Fekete's lemma yields the limit =inf_t C_t/t. "
            "For C5, X_0={0,1}^5, S_i knows neighbor bits (i-1,i+1) mod 5, D_i knows bit i, and "
            "t-fold repetition concatenates t independent 5-bit copies."
        ),
        "exact_arithmetic": "Python int and fractions.Fraction only; no floats/RNG/clock/third-party/sibling imports",
    }


def check_scalar_binary():
    r = core.check_scalar_binary_code()
    return {
        "name": "one_shot_binary_code_3_bits",
        "passed": bool(r["ok"]),
        "row": r,
        "note": (
            "One-shot binary linear code sends y0=x0 xor x1, y1=x2 xor x3, y2=x4; all five receivers "
            "decode from y plus their two neighbor bits. It uses 8 broadcast classes (3 bits); "
            "Shannon lower log2 q >=5/2 implies binary integer broadcast length >=3 bits, so scalar binary "
            "cost is exactly 3 bits."
        ),
    }


def check_vector_code():
    r = core.check_vector_code()
    return {
        "name": "two_copy_vector_code_rate_5_over_2",
        "passed": bool(r["ok"]),
        "row": r,
        "note": (
            "For t=2 copies, a rank-5 linear broadcast y=sum A_i x_i in F2^5 sends 5 bits for 10 input "
            "bits, rate 5/2; all 1024 input states and all five two-bit demands verified via explicit "
            "decoder masks. Combined with the Shannon lower bound C_2>=5 bits, C_2=5 bits exactly."
        ),
    }


def check_entropy_certificate():
    r = core.check_entropy_lower_bound_certificate()
    return {
        "name": "shannon_entropy_lower_bound_certificate",
        "passed": bool(r["ok"]),
        "row": r,
        "note": (
            "Exact symbolic certificate: seven submodularity inequalities I1..I7 plus five decoding "
            "equalities E0..E4 sum to 2H(Y)-5t>=0 after substituting independent input entropies and "
            "H(Y,X_all)=5t. Valid for every deterministic (linear or nonlinear) broadcast code and every t."
        ),
    }


def check_mais():
    r = core.compute_mais_c5()
    return {
        "name": "mais_cardinality_relaxation_bound_2",
        "passed": r["mais"] == 2 and len(r["independent_max_sets"]) == 5,
        "row": r,
        "note": (
            "The symmetric C5 side-info graph has MAIS equal to maximum independent set size 2; "
            "the cardinality/cut bound gives rate >=2 bits/copy, strictly below the operational 5/2."
        ),
    }


def check_block_bounds_and_subadditivity():
    rows = core.block_rate_bounds(8)
    sub = core.subadditivity_check()
    ok = (
        all(r["lower_le_upper"] for r in rows)
        and Fraction(rows[1]["lower_bits"]) == 5
        and Fraction(rows[1]["upper_bits"]) == 5
        and rows[0]["rate_lower"] == "5/2"
        and all(Fraction(r["lower_bits"]) - 2 * r["t"] > 0 for r in rows)
    )
    return {
        "name": "block_rate_bounds_subadditivity_and_strict_gap",
        "passed": bool(ok and sub["C2_le_2xC2"]),
        "rows": rows,
        "subadditivity": sub,
        "family_statement": (
            "The t-fold repetition family C5^{(t)} has named MAIS/cut relaxation bound 2t bits, while "
            "the Shannon certificate proves C_t >= 5t/2, a strict gap t/2 >0 for every t>=1; at even t "
            "the vector code concatenation attains C_t=5t/2, and for arbitrary t floor blocks plus one "
            "scalar block give C_t <= 5t/2+1/2, so lim C_t/t=5/2 and C_infty=5/2 > 2."
        ),
    }


def check_relaxation_hierarchy_and_failure():
    rows = core.relaxation_hierarchy_summary()
    failed = [r for r in rows if r["status"] == "fails"]
    return {
        "name": "explicit_failed_relaxation_identification",
        "passed": len(failed) == 1 and failed[0]["level"] == "cardinality/cut/MAIS"
                  and any(r["status"] == "tight" and r["value_bits_per_copy"] == "5/2" for r in rows),
        "rows": rows,
        "failed_relaxation": failed[0] if failed else None,
        "only_shannon_no_non_shannon_claim": True,
    }


def build_results():
    checks = [
        check_contract_and_definitions(),
        check_scalar_binary(),
        check_vector_code(),
        check_entropy_certificate(),
        check_mais(),
        check_block_bounds_and_subadditivity(),
        check_relaxation_hierarchy_and_failure(),
    ]
    passed = sum(1 for c in checks if c["passed"])
    return {
        "checks": {c["name"]: c for c in checks},
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "failed_checks": [c["name"] for c in checks if not c["passed"]],
        },
    }
