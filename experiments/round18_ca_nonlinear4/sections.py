"""Exact checks for lane ``round18_ca_nonlinear4`` (R18CNL4-).

Each check is deterministic and exact; every numeric field is a Python int.
``build()`` returns the canonical results dictionary written to
``data/results.json`` by ``run_all.py``.
"""

from __future__ import annotations

import ast
from pathlib import Path

from . import core

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]

CAPS = {
    "profile_vs_mealy_exhaustive_W": 3,
    "profile_vs_mealy_past_window_W": 1,
    "symmetric_exhaustive_W": 6,
    "attainment_criterion_W": 6,
    "threshold_closed_W": 10,
    "threshold_mealy_W": 6,
    "threshold_decomposition_W": 8,
    "single_point_polarity_W": 4,
    "and_shift_W": 6,
    "power_W": 4,
    "power_m": 4,
}

MAX_W_EXHAUSTIVE_ALL_RULES = 3


# ---------------------------------------------------------------------------
# C01 conventions and exact-arithmetic contract
# ---------------------------------------------------------------------------

FORBIDDEN_IMPORTS = {"numpy", "scipy", "random", "time", "datetime", "sympy", "mpmath"}
SIBLING_PREFIX = "experiments.round18_ca_"


def _lane_sources():
    names = ["__init__.py", "core.py", "sections.py", "run_all.py"]
    out = []
    for n in names:
        p = LANE_DIR / n
        if p.exists():
            out.append(p)
    t = ROOT / "tests" / "test_round18_ca_nonlinear4.py"
    if t.exists():
        out.append(t)
    return out


def ast_contract_scan():
    """Scan owned sources for float literals, forbidden and sibling imports."""
    findings = []
    files = _lane_sources()
    for path in files:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                findings.append("float_literal:%s:%d" % (path.name, node.lineno))
            if isinstance(node, ast.Import):
                for al in node.names:
                    if al.name.split(".")[0] in FORBIDDEN_IMPORTS:
                        findings.append("forbidden_import:%s" % al.name)
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if mod.split(".")[0] in FORBIDDEN_IMPORTS:
                    findings.append("forbidden_import:%s" % mod)
                if mod.startswith(SIBLING_PREFIX) and not mod.startswith(
                        "experiments.round18_ca_nonlinear4"):
                    findings.append("sibling_import:%s" % mod)
    return findings


def check_c01():
    rows = []
    # model parameters on representative reduced windows
    cases = [
        (0, 1, "crossing [0,1]"),
        (-1, 0, "crossing [-1,0]"),
        (-1, 1, "crossing [-1,1]"),
        (0, 3, "nonnegative [0,3]"),
        (-2, -1, "strictly past [-2,-1]"),
        (-4, -1, "strictly past [-4,-1]"),
    ]
    for a, b, label in cases:
        d0, L, W = core.machine_params(a, b)
        rows.append({"window": [a, b], "label": label, "d0": d0, "L": L, "W": W,
                     "L_equals_W": L == W})
    findings = ast_contract_scan()
    ok = (not findings) and all(r["L"] >= r["W"] for r in rows)
    return {
        "ast_findings": findings,
        "model_parameter_rows": rows,
        "exact_arithmetic_only": True,
        "all_ok": ok,
    }


# ---------------------------------------------------------------------------
# C02 suffix-profile formula vs exact Mealy minimization
# ---------------------------------------------------------------------------


def check_c02():
    mismatches = []
    total = 0
    by_w = {}
    for W in range(0, MAX_W_EXHAUSTIVE_ALL_RULES + 1):
        cnt = 0
        for t in range(1 << (1 << (W + 1))):
            tt = tuple((t >> i) & 1 for i in range(1 << (W + 1)))
            q1, _ = core.mealy_q(0, W, tt)
            q2, _ = core.profile_q(0, W, tt)
            cnt += 1
            if q1 != q2:
                mismatches.append({"W": W, "tt_index": t, "mealy": q1, "profile": q2})
        by_w[str(W)] = cnt
        total += cnt
    # strictly-past windows (b < 0): all 16 reduced-width-1 rules on [-2,-1]
    past_total = 0
    for t in range(16):
        tt = tuple((t >> i) & 1 for i in range(4))
        q1, _ = core.mealy_q(-2, -1, tt)
        q2, _ = core.profile_q(-2, -1, tt)
        past_total += 1
        if q1 != q2:
            mismatches.append({"window": [-2, -1], "tt_index": t, "mealy": q1, "profile": q2})
    # committed cross-checks (read as text, recomputed here): AND on {-2,-1}
    and_tt = core.rule_from_fn(1, lambda z0, z1: z0 & z1)
    q_and, _ = core.mealy_q(-2, -1, and_tt)
    xcopy_tt = core.rule_from_fn(0, lambda z0: z0)
    q_xcopy, _ = core.mealy_q(-1, -1, xcopy_tt)
    return {
        "exhaustive_rules_checked": total,
        "rules_by_W": by_w,
        "past_window_rules_checked": past_total,
        "mismatch_count": len(mismatches),
        "mismatch_examples": mismatches[:5],
        "and_on_minus2_minus1_q": q_and,
        "copy_x_im1_q": q_xcopy,
        "all_ok": not mismatches and q_and == 3 and q_xcopy == 2,
    }


# ---------------------------------------------------------------------------
# C03 symmetric class-graph path formula vs Mealy
# ---------------------------------------------------------------------------


def check_c03():
    mismatches = []
    total = 0
    rows = []
    for W in range(1, CAPS["symmetric_exhaustive_W"] + 1):
        m = W + 1
        nonconst = 0
        bad = 0
        attain = 0
        hide_a = 0
        triples = 0
        for mask in range(1 << (m + 1)):
            F = [(mask >> k) & 1 for k in range(m + 1)]
            if len(set(F)) == 1:
                continue
            nonconst += 1
            tt = core.symmetric_tt(W, F)
            q_mealy, _ = core.mealy_q(0, W, tt)
            q_path = core.sym_path_count(W, F)
            if q_mealy != q_path:
                bad += 1
                if len(mismatches) < 5:
                    mismatches.append({"W": W, "F": F, "mealy": q_mealy, "path": q_path})
            if q_mealy == (1 << W):
                attain += 1
            if core.has_three_consecutive_equal(F):
                triples += 1
        total += nonconst
        rows.append({
            "W": W,
            "nonconstant_symmetric_rules": nonconst,
            "mismatches": bad,
            "attain_window_bound": attain,
            "two_F_shift3": 2 * core.fibonacci(W + 3)[W + 2],
            "three_consecutive_equal": triples,
        })
    return {
        "exhaustive_rules_checked": total,
        "rows": rows,
        "mismatch_count": len(mismatches),
        "mismatch_examples": mismatches[:5],
        "all_ok": not mismatches,
    }


# ---------------------------------------------------------------------------
# C04 window-bound attainment criterion for symmetric rules
# ---------------------------------------------------------------------------


def check_c04():
    rows = []
    violations = 0
    for W in range(1, CAPS["attainment_criterion_W"] + 1):
        m = W + 1
        attain = 0
        no_triple = 0
        both = 0
        for mask in range(1 << (m + 1)):
            F = [(mask >> k) & 1 for k in range(m + 1)]
            if len(set(F)) == 1:
                continue
            q = core.sym_path_count(W, F)
            is_attain = (q == (1 << W))
            is_free = not core.has_three_consecutive_equal(F)
            if is_attain != is_free:
                violations += 1
            if is_attain:
                attain += 1
            if is_free:
                no_triple += 1
            if is_attain and is_free:
                both += 1
        fib3 = 2 * core.fibonacci(W + 3)[W + 2]
        cnt = core.binary_strings_no_three_equal(W + 2)
        rows.append({
            "W": W,
            "attain_count": attain,
            "no_three_consecutive_count": no_triple,
            "count_2F_{W+3}": fib3,
            "binary_strings_length_Wplus2_no_triple": cnt,
            "agree_attain_equals_free": attain == no_triple == fib3 == cnt,
        })
    ok = violations == 0 and all(r["agree_attain_equals_free"] for r in rows)
    return {
        "rows": rows,
        "criterion_violations": violations,
        "criterion": "q_min = 2^W iff the weight sequence F(0..W+1) has no three consecutive equal values",
        "all_ok": ok,
    }


# ---------------------------------------------------------------------------
# C05 threshold closed form
# ---------------------------------------------------------------------------


def check_c05():
    rows = []
    bad_closed = 0
    bad_decomp = 0
    bad_mealy = 0
    maxima = []
    for W in range(1, CAPS["threshold_closed_W"] + 1):
        for theta in range(1, W + 2):
            F = core.threshold_F(W, theta)
            closed = core.threshold_closed(W, theta)
            path = core.sym_path_count(W, F)
            if closed != path:
                bad_closed += 1
            Nex, Nl, Nh = core.threshold_s_decomposition(W, theta)
            pred_ex = core.binom(W, theta - 1)
            pred_l = core.binom(W, theta - 2)
            pred_h = core.binom(W, theta)
            got_l = Nl + (1 if theta == W + 1 else 0)
            got_h = Nh + (1 if theta == 1 else 0)
            if (Nex, got_l, got_h) != (pred_ex, pred_l, pred_h):
                bad_decomp += 1
            if W <= CAPS["threshold_mealy_W"]:
                q_mealy, _ = core.mealy_q(0, W, core.symmetric_tt(W, F))
                if q_mealy != closed:
                    bad_mealy += 1
            if theta == 1 or theta == W + 2 - 1:
                pass
        vals = [core.threshold_closed(W, th) for th in range(1, W + 2)]
        mx = max(vals)
        maxima.append({"W": W, "values": vals, "max": mx, "window_bound": 1 << W,
                       "strictly_below_window_bound": mx < (1 << W) if W >= 3 else None})
    return {
        "closed_form": "q_min(W,theta) = C(W,theta-2) + C(W,theta-1) + C(W,theta), C(W,k)=0 off-range",
        "bad_closed_vs_classgraph": bad_closed,
        "bad_decomposition_vs_binomials": bad_decomp,
        "bad_mealy_cross_check": bad_mealy,
        "rows": maxima,
        "strict_below_window_bound_for_all_W_ge_3": all(
            r["max"] < r["window_bound"] for r in maxima if r["W"] >= 3),
        "all_ok": bad_closed == 0 and bad_decomp == 0 and bad_mealy == 0,
    }


# ---------------------------------------------------------------------------
# C06 absorbing-class decomposition counts (proved in notes.md section 6)
# ---------------------------------------------------------------------------


def check_c06():
    rows = []
    bad = 0
    for W in range(1, CAPS["threshold_decomposition_W"] + 1):
        for theta in range(1, W + 2):
            Nex, Nl, Nh = core.threshold_s_decomposition(W, theta)
            pred = (
                core.binom(W, theta - 1),
                core.binom(W, theta - 2) - (1 if theta == W + 1 else 0),
                core.binom(W, theta) - (1 if theta == 1 else 0),
            )
            if (Nex, Nl, Nh) != pred:
                bad += 1
            rows.append({"W": W, "theta": theta, "N_exact": Nex, "N_Lexit": Nl,
                         "N_Hexit": Nh})
    return {
        "rows_checked": len(rows),
        "bad": bad,
        "identities": [
            "N_exact_end = C(W, theta-1)",
            "N_Lexit = C(W, theta-2) - [theta = W+1]",
            "N_Hexit = C(W, theta) - [theta = 1]",
        ],
        "all_ok": bad == 0,
    }


# ---------------------------------------------------------------------------
# C07 class-A single-point monomial family: q_min = W+1
# ---------------------------------------------------------------------------


def check_c07():
    polarity_rows = 0
    polarity_bad = 0
    for W in range(1, CAPS["single_point_polarity_W"] + 1):
        for pattern in range(1 << W):
            tt = core.polarity_shift_tt(W, pattern)
            q, _ = core.mealy_q(0, W, tt)
            polarity_rows += 1
            if q != W + 1:
                polarity_bad += 1
    shift_rows = []
    shift_bad = 0
    for W in range(1, CAPS["and_shift_W"] + 1):
        qa, _ = core.mealy_q(0, W, core.and_shift_tt(W))
        qo, _ = core.mealy_q(0, W, core.or_shift_tt(W))
        qb, _ = core.profile_q(0, W, core.and_shift_tt(W))
        if qa != W + 1 or qo != W + 1 or qb != W + 1:
            shift_bad += 1
        shift_rows.append({"W": W, "AND_shift_q": qa, "OR_shift_q": qo,
                           "profile_q": qb, "prediction_W_plus_1": W + 1,
                           "window_bound": 1 << W})
    # dependency set and Boolean degree of AND-shift (single-point monomial)
    anf_rows = []
    for W in range(1, 5):
        tt = core.and_shift_tt(W)
        deps = core.dependency_set(W, tt)
        deg = _anf_degree(W, tt)
        anf_rows.append({"W": W, "dependency_set": deps, "boolean_anf_degree": deg,
                         "q": core.mealy_q(0, W, tt)[0]})
    return {
        "polarity_rules_checked": polarity_rows,
        "polarity_failures": polarity_bad,
        "and_or_shift_rows": shift_rows,
        "anf_rows": anf_rows,
        "all_ok": polarity_bad == 0 and shift_bad == 0,
    }


def _anf_degree(W, tt):
    """Exact Boolean algebraic degree (ANF) of a rule on W+1 variables."""
    n = 1 << (W + 1)
    vals = list(tt)
    # Mobius transform over GF(2)
    i = 0
    while i < (W + 1):
        step = 1 << i
        for base in range(0, n, step * 2):
            for off in range(step):
                vals[base + step + off] ^= vals[base + off]
        i += 1
    # vals[mask] is the ANF coefficient of the monomial given by mask bits;
    # mask bit (W - j) corresponds to variable z_j (MSB = z_0 convention)
    deg = 0
    for mask, c in enumerate(vals):
        if c:
            deg = max(deg, bin(mask).count("1"))
    return deg


# ---------------------------------------------------------------------------
# C08 composition, class-A closure and powers
# ---------------------------------------------------------------------------


def check_c08():
    # class-A closure: f,g in class A (window [0,W]) -> f o g is class A
    closure_rows = []
    closure_bad = 0
    for (W1, pat1) in [(1, 1), (2, 3), (2, 1), (3, 5)]:
        for (W2, pat2) in [(1, 1), (2, 3), (3, 2)]:
            t1 = core.polarity_shift_tt(W1, pat1)
            t2 = core.polarity_shift_tt(W2, pat2)
            comp = core.compose(W1, t1, W2, t2)
            W = W1 + W2
            # class A iff comp(z) xor z_W is independent of z_W
            is_a = True
            for idx in range(1 << (W + 1)):
                z = [(idx >> (W - j)) & 1 for j in range(W + 1)]
                z0 = list(z)
                z0[W] ^= 1
                if core.tt_eval(W, comp, z) ^ z[W] != core.tt_eval(W, comp, z0) ^ z0[W]:
                    is_a = False
                    break
            q1, _ = core.mealy_q(0, W1, t1)
            q2, _ = core.mealy_q(0, W2, t2)
            qc, _ = core.mealy_q(0, W, comp)
            if not is_a:
                closure_bad += 1
            closure_rows.append({
                "W1": W1, "pattern1": pat1, "W2": W2, "pattern2": pat2,
                "q_f": q1, "q_g": q2, "q_fog": qc, "product_q": q1 * q2,
                "submultiplicative": qc <= q1 * q2,
                "class_A_closed": is_a,
            })
    # powers of the AND-shift rule
    power_rows = []
    for W in range(1, CAPS["power_W"] + 1):
        t = core.and_shift_tt(W)
        cur = t
        Wc = W
        qs = []
        for m in range(1, CAPS["power_m"] + 1):
            q, _ = core.mealy_q(0, Wc, cur)
            qs.append(q)
            if m < CAPS["power_m"]:
                cur = core.compose(W, t, Wc, cur)
                Wc += W
        power_rows.append({"W": W, "q_m": qs,
                           "q_m1_equals_W_plus_1": qs[0] == W + 1,
                           "q_m2_equals_3W_plus_1": qs[1] == 3 * W + 1,
                           "strict_submultiplicative_at_m2": qs[1] < qs[0] * qs[0]})
    # explicit strict submultiplicativity witness with nonlinear class-A rules
    t2 = core.and_shift_tt(2)
    t3 = core.and_shift_tt(3)
    comp = core.compose(2, t2, 3, t3)
    q2 = core.mealy_q(0, 2, t2)[0]
    q3 = core.mealy_q(0, 3, t3)[0]
    qc = core.mealy_q(0, 5, comp)[0]
    witness = {"f": "AND-shift W=2", "g": "AND-shift W=3", "q_f": q2, "q_g": q3,
               "q_fog": qc, "q_f_times_q_g": q2 * q3, "strict": qc < q2 * q3}
    return {
        "closure_rows": closure_rows,
        "closure_failures": closure_bad,
        "power_rows": power_rows,
        "submultiplicativity_witness": witness,
        "all_ok": closure_bad == 0 and witness["strict"]
        and all(r["submultiplicative"] for r in closure_rows),
    }


# ---------------------------------------------------------------------------
# C09 obstruction register, negatives and open questions
# ---------------------------------------------------------------------------


def check_c09():
    obstruction_register = [
        "O1: q_min and all cost coordinates here are rule-intrinsic (they depend on a declared "
        "delay and on the rule's absolute offsets); no function of the complete labelled boundary "
        "spectrum B(T) is claimed to determine them (committed sibling R18CAN-07/R18CNL3-07 read as text).",
        "O2: for b < 0 the state length L = -a exceeds the window W = b - a and q_min is not a "
        "function of the reduced rule alone (AND on {-2,-1} gives 3 < 4 = 2^W, reproduced here from "
        "own code); for b >= 0, L = W so q_min depends only on the reduced rule and W.",
        "O3: the symmetric and threshold families are window families with b = W >= 0; every formula "
        "here is proved for the reduced symmetric class on offsets [0,W] and is not asserted for "
        "other weight-based forms (e.g. rules symmetric only up to reflection).",
        "O4: the bond between 2^W attainment and permutivity in the minimal offset is only "
        "sufficient in general (committed) and here sharpened inside the symmetric class: exactly "
        "the no-three-consecutive-equal weight sequences attain, a vanishing fraction 2F_{W+3}/2^{W+2}.",
        "O5: threshold rules have q_min = C(W,theta-2)+C(W,theta-1)+C(W,theta) = Theta(W^3) at worst, "
        "so every threshold rule with W >= 3 is strictly below the window bound; no claim is made for "
        "non-symmetric monotone rules in several variables (only weight-based thresholds are proved).",
        "O6: class-A rules f = z_W xor psi are right-permutive in the maximum offset; their q_min can "
        "be linear (single-point psi gives exactly W+1) so Boolean ANF degree W and a full dependency "
        "interval do not force exponential streaming memory.",
        "O7: submultiplicativity q_min(f o g) <= q_min(f) q_min(g) is inherited from committed text; "
        "the class-A composition and power tables are bounded exact certificates (W <= 4, m <= 4) and "
        "no closed form for q_min(f_W^m) is proved beyond m = 1.",
        "O8: no matched complete-spectrum nonlinear pair with an all-W cost separation is produced here; "
        "no geometric-price, quantum/SR/physics, biological/agency, matrix-multiplication or "
        "completed-theory claim is made.",
    ]
    open_questions = [
        "Q1: characterise, for general (non-symmetric) rules with all variables genuine, exactly "
        "when q_min = 2^W (a local structural criterion); the symmetric case is settled here.",
        "Q2: closed form for q_min of the class-A rules with psi a monomial over a proper subset "
        "(exact tables: W=6,k=2 gives 28; no formula proved).",
        "Q3: closed form for q_min(f_W^m) for the AND-shift rule (exact values: W+1, 3W+1, 7W+1, "
        "14W+2 for W <= 4, m <= 4; the m-dependence is open).",
        "Q4: is there an all-n matched complete-spectrum pair of genuinely nonlinear Boolean local "
        "rules whose q_min ratio is unbounded? (Only GF(2)-linear non-monomial rules, which are "
        "nonlinear as Boolean functions, give the committed exponential separation.)",
        "Q5: joint classification of (dependency set, q_min) beyond exhaustive width 3 and the "
        "structured families here.",
        "Q6: extension of the absorbing-class and class-graph methods to partitioned or 2D models.",
    ]
    non_claims = [
        "No claim that q_min is a monotone or B-determined function of the boundary spectrum.",
        "No priority or novelty claim beyond the self-contained proofs in notes.md.",
        "No bounded-scan result promoted to an all-W theorem; each theorem is proved separately.",
        "No claim about general alphabets (all results are binary, GF(2) truth tables).",
        "No claim that the transitive pattern is a general nonlinear classification.",
    ]
    return {
        "obstruction_register": obstruction_register,
        "open_questions": open_questions,
        "non_claims": non_claims,
        "counts": {"obstructions": len(obstruction_register),
                   "open_questions": len(open_questions),
                   "non_claims": len(non_claims)},
        "all_ok": len(obstruction_register) >= 8,
    }


# ---------------------------------------------------------------------------
# C10 honest negatives and reproductions
# ---------------------------------------------------------------------------


def check_c10():
    negatives = []
    # negative 1: strict submultiplicativity defect witnessed explicitly (not an equality law)
    t2 = core.and_shift_tt(2)
    t3 = core.and_shift_tt(3)
    comp = core.compose(2, t2, 3, t3)
    q2 = core.mealy_q(0, 2, t2)[0]
    q3 = core.mealy_q(0, 3, t3)[0]
    qc = core.mealy_q(0, 5, comp)[0]
    negatives.append({
        "id": "N1",
        "statement": "class-A composition is strictly submultiplicative in general",
        "values": {"q_f": q2, "q_g": q3, "q_fog": qc, "q_f_q_g": q2 * q3},
    })
    # negative 2: partial monomials are NOT covered by the W+1 law
    partial = []
    for k in range(1, 5):
        W = 4
        # psi = indicator that the first k variables are all 1 (a subcube, not a single point)
        psi = tuple(1 if (i >> (W - k)) == ((1 << k) - 1) else 0 for i in range(1 << W))
        tt = core.class_a_tt(W, psi)
        partial.append({"W": W, "k": k, "q": core.mealy_q(0, W, tt)[0],
                        "single_point_would_be": W + 1})
    negatives.append({
        "id": "N2",
        "statement": "for a proper subcube indicator psi the W+1 law fails "
                     "(only single-point psi, i.e. all W variables in literal form, gives W+1)",
        "rows": partial,
    })
    # negative 3: window bound is NOT attained by any threshold rule for W >= 3
    th_neg = []
    for W in (3, 4, 5):
        th_neg.append({"W": W, "max_q_threshold": max(
            core.threshold_closed(W, th) for th in range(1, W + 2)),
            "window_bound": 1 << W})
    negatives.append({
        "id": "N3",
        "statement": "no threshold rule attains 2^W for W >= 3 (majority of 3 at W=2 is permutive)",
        "rows": th_neg,
    })
    n2 = [n for n in negatives if n["id"] == "N2"][0]["rows"]
    n3 = [n for n in negatives if n["id"] == "N3"][0]["rows"]
    ok = (n2[0]["q"] == 16 and n2[1]["q"] == 9 and n2[2]["q"] == 6 and n2[3]["q"] == 5
          and all(r["max_q_threshold"] < r["window_bound"] for r in n3)
          and negatives[0]["values"]["q_fog"] == 8)
    return {
        "negatives": negatives,
        "all_ok": ok,
    }


# ---------------------------------------------------------------------------
# assembly
# ---------------------------------------------------------------------------


THEOREM_INDEX = [
    "R18CNL4-01", "R18CNL4-02", "R18CNL4-03", "R18CNL4-04",
    "R18CNL4-05", "R18CNL4-06", "R18CNL4-07", "R18CNL4-08",
]


def build():
    checks = {
        "C01_conventions": check_c01(),
        "C02_profile_formula": check_c02(),
        "C03_symmetric_path_formula": check_c03(),
        "C04_attainment_criterion": check_c04(),
        "C05_threshold_closed_form": check_c05(),
        "C06_threshold_decomposition": check_c06(),
        "C07_single_point_monomial": check_c07(),
        "C08_composition_powers": check_c08(),
        "C09_obstruction_register": check_c09(),
        "C10_honest_negatives": check_c10(),
    }
    passed = sum(1 for c in checks.values() if c.get("all_ok"))
    conventions = {
        "lane": "round18_ca_nonlinear4",
        "prefix": "R18CNL4-",
        "field": "GF(2) truth tables and Python exact integers (no floats)",
        "models": {
            "T4": "causal deterministic streaming transducer with declared delay d >= max(0,b); "
                  "state length L = d - a; canonical de Bruijn Mealy machine on {0,1}^L; "
                  "q_f(d) exact Myhill-Nerode class count; q_min = q_f(max(0,b))",
            "S": "reduced weight-symmetric binary rules F(k) on offsets [0,W] (b = W >= 0, L = W)",
            "TS": "threshold rules F(k) = [k >= theta] on offsets [0,W]",
            "A": "class-A rules f = z_W xor psi(z_0..z_{W-1}) on offsets [0,W]",
            "P": "single-point monomial rules f = z_W xor [z_0..z_{W-1} = pattern]",
        },
        "definitions": {
            "W": "b - a (window width)",
            "L": "d - a (state length); L = W iff b >= 0",
            "q_min": "minimum number of states of a causal deterministic streaming transducer, "
                     "attained at delay d0 = max(0,b)",
            "window_bound": "2^W",
            "F_n": "Fibonacci numbers F_1 = F_2 = 1, F_n = F_{n-1} + F_{n-2}",
        },
        "caps": CAPS,
        "status_legend": {
            "proved": "analytic all-W proof in notes.md, certified within declared caps",
            "bounded": "exact finite certificate within the declared cap only",
        },
        "primary_provenance": {
            "search_response_id": "my14915g1et65r",
            "notes": "permutivity terminology (left-/right-/bipermutive) checked against fetched "
                     "search snippets; Fibonacci count 2F_{n+1} for binary strings with no three "
                     "consecutive equal letters checked against MathOverflow 277573 snippet; "
                     "follower-set / minimal right-resolving presentation background for the "
                     "Myhill-Nerode transducer-state principle (Lind-Marcus) checked against "
                     "fetched search snippets"
        },
    }
    results = {
        "lane": "round18_ca_nonlinear4",
        "owner": "round18-ca-nonlinear4",
        "round": 18,
        "prefix": "R18CNL4-",
        "theorem_index": THEOREM_INDEX,
        "conventions": conventions,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "all_checks_passed": passed == len(checks),
        },
    }
    return results
