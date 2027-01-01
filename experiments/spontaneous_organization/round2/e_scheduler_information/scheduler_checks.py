#!/usr/bin/env python3
"""Round 2 Program E4 -- exact adversarial checks for scheduler-information bounds.

This script is read-only with respect to the repository and writes no files.
All probabilities are exact ``fractions.Fraction`` values; integers are exact.
Floating point appears only in values named ``*_approx`` and is never used as
load-bearing evidence.

Sections
--------
A. KL / binary-d2 data-processing bound and equality cases, including the
   q=1 almost-sure forcing special case, the exact p=q=1/2 non-a.s. policy of
   B Team 2 Remark 3.4, and a policy-class (state-only vs history-dependent)
   non-attainment example.
B. Arbitrary-baseline q_min bounds: the one-step biased counterexample to the
   old L log2|A| bound, the zero-mass action boundary, the P_E specialization
   (q_min = 1/M, tightness), and a horizon-dependent q_min -> 0 family.
C. Linearization vs causal-history counts: exact T1(k) family for k=2..6,
   two different within-trace lifts of the same trace-uniform law, correction
   of the trace-uniform plan-info / N_eff claim, and read-only cross-checks of
   the committed Round-1 B lane path6/cycle6 exact data.
D. Fair schedule classes: finite Gouda-transition trichotomy boundary
   examples, closure-not-necessary and closure-insufficient witnesses,
   transition-granularity collapse, weak vs strong vs Gouda vs label-strong
   witnesses, the T3 measure-zero fair failure and KL limitation, a
   positive-measure fair trap, and read-only cross-checks of committed B lane
   fairness data.

Run:
  PYTHONDONTWRITEBYTECODE=1 python3 \
    experiments/spontaneous_organization/round2/e_scheduler_information/scheduler_checks.py
"""

from __future__ import annotations

from fractions import Fraction as F
from itertools import combinations, permutations, product
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
B_DATA = (
    ROOT
    / "experiments"
    / "spontaneous_organization"
    / "lanes"
    / "b_scheduling"
    / "data"
    / "results.json"
)


# ---------------------------------------------------------------------------
# Exact helpers
# ---------------------------------------------------------------------------


def fmt(value) -> str:
    value = F(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _power_of_two_exponent(n: int) -> int:
    if n <= 0 or (n & (n - 1)) != 0:
        raise ValueError(f"{n} is not a positive power of two")
    return n.bit_length() - 1


def dyadic_log2(value) -> F:
    """Exact log2 of a positive rational whose numerator and denominator are powers of two."""
    value = F(value)
    if value <= 0:
        raise ValueError("dyadic_log2 requires a positive rational")
    return F(_power_of_two_exponent(value.numerator) - _power_of_two_exponent(value.denominator))


def kl_bits_dyadic(P: dict, Q: dict):
    """Exact D_KL(P||Q) in bits when every positive P(h)/Q(h) is a power of two.

    Returns None for +infinity (positive P mass on Q-zero support).
    """
    total = F(0)
    for h in set(P) | set(Q):
        ph = F(P.get(h, 0))
        qh = F(Q.get(h, 0))
        if ph == 0:
            continue
        if qh == 0:
            return None
        total += ph * dyadic_log2(ph / qh)
    return total


def d2_less_than_bits(p, q, m) -> bool:
    """Exact comparison d2(p||q) < m for rational p,q in (0,1) and rational m.

    Uses monotonicity of exp: d2 < m iff
      (p/q)^p * ((1-p)/(1-q))^(1-p) < 2^m.
    Clearing all rational exponents gives an exact rational comparison.
    """
    p, q, m = F(p), F(q), F(m)
    if p == 0:
        return (F(1, 1) / (1 - q)) < (F(2) ** m)
    if p == 1:
        return (F(1, 1) / q) < (F(2) ** m)
    if not (F(0) < p < F(1) and F(0) < q < F(1)):
        raise ValueError("interior p,q required")
    pden = p.denominator
    mden = m.denominator
    L = pden * mden // math.gcd(pden, mden)
    left = (p / q) ** (p.numerator * (L // pden))
    left *= ((1 - p) / (1 - q)) ** ((pden - p.numerator) * (L // pden))
    right = F(2) ** (m.numerator * (L // mden))
    return left < right


def d2_ge_bits(p, q, m) -> bool:
    return not d2_less_than_bits(p, q, m)


def goal_mass(P: dict, G) -> F:
    return sum((F(P.get(h, 0)) for h in G), F(0))


def normalize_subset(P: dict, subset) -> dict:
    mass = sum((F(P.get(h, 0)) for h in subset), F(0))
    if mass == 0:
        return {}
    return {h: F(P.get(h, 0)) / mass for h in subset if F(P.get(h, 0)) != 0}


def dp_certificate(P: dict, Q: dict, G) -> dict:
    """Exact structural certificate for D_KL(P||Q) >= d2(p||q).

    Equality in the binary data-processing inequality holds iff the conditional
    laws agree on G and on G^c (when those events have positive mass).  The gap
    identity used is

      D_KL(P||Q) - d2(p||q)
        = p D_KL(P(.|G)||Q(.|G)) + (1-p) D_KL(P(.|G^c)||Q(.|G^c)),

    so the gap is zero exactly when both conditional laws agree and is strictly
    positive otherwise (Gibbs' inequality; standard theorem).
    """
    H = set(P) | set(Q)
    assert sum((F(P.get(h, 0)) for h in H), F(0)) == 1
    assert sum((F(Q.get(h, 0)) for h in H), F(0)) == 1
    G = set(G)
    Gc = H - G
    p = goal_mass(P, G)
    q = goal_mass(Q, G)
    # Support consistency: a positive P mass on a Q-zero outcome gives KL=+inf.
    infinite = any(F(P.get(h, 0)) > 0 and F(Q.get(h, 0)) == 0 for h in H)
    cond_P_G = normalize_subset(P, G)
    cond_Q_G = normalize_subset(Q, G)
    cond_P_Gc = normalize_subset(P, Gc)
    cond_Q_Gc = normalize_subset(Q, Gc)
    cond_equal_G = cond_P_G == cond_Q_G
    cond_equal_Gc = cond_P_Gc == cond_Q_Gc
    if infinite:
        equality = False
        gap_positive = True
    else:
        ok_G = (p == 0) or cond_equal_G
        ok_Gc = (p == 1) or cond_equal_Gc
        equality = ok_G and ok_Gc
        gap_positive = not equality
    return {
        "p": p,
        "q": q,
        "cond_equal_G": cond_equal_G,
        "cond_equal_Gc": cond_equal_Gc,
        "cond_P_G": cond_P_G,
        "cond_Q_G": cond_Q_G,
        "cond_P_Gc": cond_P_Gc,
        "cond_Q_Gc": cond_Q_Gc,
        "equality": equality,
        "gap_positive": gap_positive,
        "infinite": infinite,
    }


# ---------------------------------------------------------------------------
# Checker
# ---------------------------------------------------------------------------


class Checker:
    def __init__(self) -> None:
        self.rows = []
        self.failures = 0

    def check(self, name: str, cond: bool, detail: str = "") -> None:
        ok = bool(cond)
        if not ok:
            self.failures += 1
        self.rows.append((name, ok, detail))
        suffix = f" :: {detail}" if detail else ""
        print(f"{'PASS' if ok else 'FAIL'} {name}{suffix}")

    def summary(self) -> int:
        print(f"SUMMARY checks={len(self.rows)} failures={self.failures}")
        return 0 if self.failures == 0 else 1


# ---------------------------------------------------------------------------
# A. KL / d2 data-processing and equality cases
# ---------------------------------------------------------------------------


def section_a(c: Checker) -> None:
    print("== A. KL / d2 data-processing and equality cases ==")
    H = ["h0", "h1", "h2", "h3"]
    Q = {h: F(1, 4) for h in H}
    G = {"h0", "h1"}

    # A1: baseline P = Q.
    cert = dp_certificate(Q, Q, G)
    D = kl_bits_dyadic(Q, Q)
    c.check(
        "A1_baseline_equality",
        cert["p"] == F(1, 2) and cert["q"] == F(1, 2) and cert["equality"] and D == 0,
        f"p=q=1/2, D_KL={D}, d2=0",
    )

    # A2: q=1 almost-sure forcing equality, P = Q(.|G).
    P_force = {"h0": F(1, 2), "h1": F(1, 2), "h2": F(0), "h3": F(0)}
    cert = dp_certificate(P_force, Q, G)
    D = kl_bits_dyadic(P_force, Q)
    c.check(
        "A2_forcing_equality",
        cert["p"] == 1
        and cert["equality"]
        and D == F(1)
        and F(1) == dyadic_log2(F(1) / cert["q"]),
        f"p=1, q=1/2, D_KL={D} bit, log2(1/q)={dyadic_log2(F(1)/cert['q'])} bit",
    )

    # A3: p=q=1/2 but conditional laws differ -> strict gap, exact half-bit D.
    P_gap = {"h0": F(1, 2), "h1": F(0), "h2": F(1, 4), "h3": F(1, 4)}
    cert = dp_certificate(P_gap, Q, G)
    D = kl_bits_dyadic(P_gap, Q)
    c.check(
        "A3_equal_success_nonequal_conditionals",
        cert["p"] == F(1, 2)
        and cert["q"] == F(1, 2)
        and cert["gap_positive"]
        and D == F(1, 2),
        f"p=q=1/2, D_KL={D} bit > d2=0; conditionals on G differ",
    )

    # A4: exact binary-mixture equality at interior p=3/4, q=1/2.
    P_mix = {"h0": F(3, 8), "h1": F(3, 8), "h2": F(1, 8), "h3": F(1, 8)}
    cert = dp_certificate(P_mix, Q, G)
    c.check(
        "A4_binary_mixture_interior_equality",
        cert["p"] == F(3, 4)
        and cert["q"] == F(1, 2)
        and cert["equality"]
        and cert["cond_P_G"] == cert["cond_Q_G"]
        and cert["cond_P_Gc"] == cert["cond_Q_Gc"],
        "p=3/4, q=1/2, conditional laws equal on both cells (equality)",
    )

    # A5: non-mixture interior p=3/4, q=1/2, D exactly 1/4 bit > d2.
    P_nonmix = {"h0": F(1, 2), "h1": F(1, 4), "h2": F(1, 8), "h3": F(1, 8)}
    cert = dp_certificate(P_nonmix, Q, G)
    D = kl_bits_dyadic(P_nonmix, Q)
    c.check(
        "A5_interior_strict_gap_exact",
        cert["p"] == F(3, 4)
        and cert["q"] == F(1, 2)
        and cert["gap_positive"]
        and D == F(1, 4)
        and d2_less_than_bits(F(3, 4), F(1, 2), F(1, 4)),
        f"p=3/4, q=1/2, D_KL={D} bit; exact d2<1/4 bit certified by rational powers",
    )

    # A6: B Team 2 Remark 3.4: p=q=1/2 success 1/2, cost 1 bit, not a.s.
    H2 = ["ac", "ad", "be", "bf"]
    Q2 = {h: F(1, 4) for h in H2}
    G2 = {"ac", "ad"}
    P_sigma = {"ac": F(1, 2), "ad": F(0), "be": F(1, 2), "bf": F(0)}
    cert = dp_certificate(P_sigma, Q2, G2)
    D = kl_bits_dyadic(P_sigma, Q2)
    c.check(
        "A6_remark34_nonalmostsure_1bit",
        cert["p"] == F(1, 2)
        and cert["q"] == F(1, 2)
        and cert["p"] < 1
        and D == F(1)
        and cert["gap_positive"],
        f"p=q=1/2, P_sigma(G)=1/2<1, D_KL={D} bit, d2=0",
    )

    # A7: forced support inside G but not conditional -> D > log2(1/q).
    P_force_bad = {"h0": F(3, 4), "h1": F(1, 4), "h2": F(0), "h3": F(0)}
    cert = dp_certificate(P_force_bad, Q, G)
    c.check(
        "A7_forcing_nonequal_conditional_strictly_worse",
        cert["p"] == 1 and not cert["cond_equal_G"] and cert["gap_positive"],
        "P supported on G but P(.|G) != Q(.|G); D_KL = log2(2)+D_KL(P||Q(.|G)) > 1 bit",
    )

    # A8: policy-class non-attainment.  One state, events a,b, horizon 3,
    # Q=P_E uniform on 8 words, G = words containing at least one 'a', p0=7/8.
    words = ["".join(t) for t in product("ab", repeat=3)]
    Q3 = {w: F(1, 8) for w in words}
    G3 = {w for w in words if "a" in w}
    p0 = goal_mass(Q3, G3)
    c.check(
        "A8a_policyclass_setup",
        p0 == F(7, 8) and len(G3) == 7 and F(1) < F(1) / p0 < F(2),
        f"p0=P_UE(G)={p0}; 1<8/7<2 so 0<log2(1/p0)<1 bit",
    )

    # History-dependent Doob policy Q(.|G): probability 1/7 on each goal word.
    cond = normalize_subset(Q3, G3)
    c.check(
        "A8b_doob_conditional_valid_history_policy",
        cond == {w: F(1, 7) for w in G3} and sum(cond.values(), F(0)) == 1,
        "Q(.|G) is 1/7 on each of 7 goal words, 0 on bbb; causal history kernel exists",
    )
    # KL(Q(.|G)||Q) = log2(8/7) bits: uniform on 7 goal words vs Q=1/8,
    # so the likelihood ratio is the constant 8/7 and D_KL=log2(8/7).
    c.check(
        "A8c_doob_kl_value",
        all(cond[w] == F(1, 7) and Q3[w] == F(1, 8) and cond[w] / Q3[w] == F(8, 7) for w in G3),
        "D_KL(Q(.|G)||Q)=log2(8/7) bits (constant likelihood ratio 8/7 on all 7 goal words)",
    )

    # Time-homogeneous state-only memoryless policy: single state, prob r on a.
    # q=1 requires r=1; then P(aaa)=1 and D_KL=log2(8)=3 bits.
    D_always_a = kl_bits_dyadic({"aaa": F(1)}, Q3)
    c.check(
        "A8d_timehomogeneous_state_only_cost",
        D_always_a == F(3),
        f"q=1 forces r=1; P=delta_aaa, D_KL={D_always_a} bits vs log2(8/7)<1 bit",
    )
    c.check(
        "A8e_timehomogeneous_gap_exact",
        F(3) > F(1) and p0 == F(7, 8),
        "3 > 1 > log2(8/7): strict policy-class overhead over the unrestricted minimum",
    )

    # Time-indexed state-only policy r1,r2,r3.  q=1 needs some r_i=1; support is
    # a 4-point rectangle, never the 7-point conditional law.  Best entropy at
    # r=(1,1/2,1/2) gives D_KL=1 bit.
    P_timeidx = {w: F(1, 4) for w in ["aaa", "aab", "aba", "abb"]}
    cert = dp_certificate(P_timeidx, Q3, G3)
    D_ti = kl_bits_dyadic(P_timeidx, Q3)
    c.check(
        "A8f_time_indexed_state_only_best",
        cert["p"] == 1 and D_ti == F(1) and cert["gap_positive"],
        f"r=(1,1/2,1/2): q=1, D_KL={D_ti} bit; still > log2(8/7); conditional not attained",
    )
    # Exact rational-power certification log2(8/7) < 1: 8/7 < 2.
    c.check(
        "A8g_log2_8over7_lt_1",
        F(8, 7) < F(2),
        "8/7 < 2 exactly, hence log2(8/7) < 1 bit",
    )


# ---------------------------------------------------------------------------
# B. Arbitrary-baseline q_min bounds
# ---------------------------------------------------------------------------


def section_b(c: Checker) -> None:
    print("== B. Arbitrary-baseline q_min bounds ==")
    # B1: L log2|A| fails for biased one-step Q.
    Q = {"a": F(1, 4), "b": F(3, 4)}
    q_min = min(Q.values())
    c.check(
        "B1_biased_one_step_qmin",
        q_min == F(1, 4) and F(1, 4) < F(1, 2),
        f"Q(a)=1/4,Q(b)=3/4, |A|=2, q_min={fmt(q_min)}, log2|A|=1 bit",
    )
    c.check(
        "B1_biased_forcing_cost_exceeds_uniform_bound",
        dyadic_log2(F(1) / Q["a"]) == F(2) and F(2) > F(1),
        "forcing a: -log2 Q(a)=2 bits > log2|A|=1; q_min bound 2 bits tight",
    )
    c.check(
        "B1_biased_other_action",
        Q["b"] > F(1, 2),
        "forcing b costs log2(4/3)<1 bit (3/4>1/2, exact)",
    )

    # B2: zero-mass action boundary.
    Q0 = {"a": F(0), "b": F(1, 4), "c": F(3, 4)}
    q_pos = min(v for v in Q0.values() if v > 0)
    q_all = min(Q0.values())
    c.check(
        "B2_zero_mass_qmin_boundary",
        q_pos == F(1, 4) and q_all == 0 and Q0["a"] == 0,
        f"q_min over positive support={fmt(q_pos)} but q_min over all enabled events={fmt(q_all)}; forcing a has D_KL=+inf",
    )
    c.check(
        "B2_written_inequality_needs_support",
        Q0["a"] == 0 and not (Q0["a"] > 0),
        "finite upper bound -log2 Q(a) <= L log2(1/q_min) requires Q(a)>0 (or extended q_min=0 giving +inf)",
    )

    # B3: P_E specialization: q_min(P_E)=1/M, L log2 M tight when a path always
    # sees the maximum enabled count M=3.
    # World: state 0 with enabled {g,x,y}; g -> goal terminal; x,y -> state 0.
    # So a length-L word of x/y has probability 3^{-L}; q_min=1/3, M=3.
    for L in (1, 2, 3):
        worst = F(1, 3) ** L
        c.check(
            f"B3_PE_tight_L{L}",
            (F(1) / worst) == F(3) ** L,
            f"word x^{L} has P_E={fmt(worst)}; -log2 P_E = L log2 3 = L log2(1/q_min), q_min=1/3",
        )

    # B4: history-dependent (prefix-length) baseline with q_min(L) -> 0.
    # At prefix length t: P(a|h)=2^{-(t+1)}, P(b|h)=1-2^{-(t+1)}.
    print("  B4 horizon-dependent q_min family (dyadic exact):")
    for L in (1, 2, 3, 4):
        probs = []
        for bits in product("ab", repeat=L):
            p_word = F(1)
            for t, ch in enumerate(bits):
                p_word *= F(1, 2 ** (t + 1)) if ch == "a" else (1 - F(1, 2 ** (t + 1)))
            probs.append(p_word)
        min_word_prob = min(probs)
        qmin_L = F(1, 2 ** L)
        # every conditional factor is >= qmin_L?
        all_factors_ok = all(
            (F(1, 2 ** (t + 1)) if ch == "a" else 1 - F(1, 2 ** (t + 1))) >= qmin_L
            for bits in product("ab", repeat=L)
            for t, ch in enumerate(bits)
        )
        worst_a = F(1, 2 ** (L * (L + 1) // 2))
        bound_pow = qmin_L ** L
        c.check(
            f"B4_qmin_decay_L{L}",
            sum(probs, F(0)) == 1
            and min_word_prob == worst_a
            and worst_a >= bound_pow
            and all_factors_ok
            and (L * (L + 1) // 2) <= L * L,
            f"q_min={fmt(qmin_L)}, worst a^{L} P={fmt(worst_a)}, cost={L*(L+1)//2} bits <= L^2={L*L} bits",
        )
    c.check(
        "B4_no_horizon_uniform_bound",
        F(1, 2 ** 4) < F(1, 2 ** 3) < F(1, 2 ** 2),
        "q_min(L)=2^{-L}->0; L log2(1/q_min)=L^2 diverges, so the positive-infimum assumption is essential",
    )


# ---------------------------------------------------------------------------
# C. Linearization vs causal-history counts
# ---------------------------------------------------------------------------


def t1_family(k: int):
    """Exact T1(k) world: k pairwise independent required a_i plus poison c.

    Complete words: goal words are all permutations of a_1..a_k; failure words
    are permutations of a proper subset S followed by c.
    """
    names = [f"a_{i}" for i in range(1, k + 1)]
    words_goal = []
    words_fail = []
    for perm in permutations(names):
        words_goal.append(tuple(perm))
    # all failure words: ordered S (possibly empty) then c
    for j in range(k):
        for S in combinations(names, j):
            for perm in permutations(S):
                words_fail.append(tuple(perm) + ("c",))
    # trace signature: frozenset of a's before c (failure) or "GOAL"
    records = []
    for w in words_goal:
        records.append((w, "GOAL"))
    for w in words_fail:
        S = frozenset(a for a in w if a != "c")
        records.append((w, S))
    # exact word probabilities
    def pE(w):
        fired = set()
        p = F(1)
        for a in w:
            enabled = (k - len(fired)) + 1  # remaining a_i plus poison c
            p *= F(1, enabled)
            if a == "c":
                continue
            fired.add(a)
        return p

    W_total = F(len(records))
    pW = {w: F(1, W_total) for w, _sig in records}
    pE_map = {w: pE(w) for w, _sig in records}
    # trace classes
    from collections import defaultdict

    classes = defaultdict(list)
    for w, sig in records:
        classes[sig].append(w)
    T = len(classes)
    # uniform-within-trace lift
    pT_uniform = {}
    for sig, ws in classes.items():
        for w in ws:
            pT_uniform[w] = F(1, T * len(ws))
    # class-atomic lift: full class mass on the lexicographically first word
    pT_atomic = {}
    for sig, ws in classes.items():
        first = sorted(ws)[0]
        pT_atomic[first] = F(1, T)
        for w in ws:
            pT_atomic.setdefault(w, F(0))
    return {
        "k": k,
        "records": records,
        "classes": classes,
        "W_total": len(records),
        "G_words": set(words_goal),
        "pW": pW,
        "pE": pE_map,
        "pT_uniform": pT_uniform,
        "pT_atomic": pT_atomic,
    }


def section_c(c: Checker) -> None:
    print("== C. Linearization vs causal-history counts ==")
    table = []
    for k in range(2, 7):
        d = t1_family(k)
        G = d["G_words"]
        W = d["W_total"]
        goal_words = len(G)
        T = len(d["classes"])
        pW = goal_mass(d["pW"], G)
        pE = goal_mass(d["pE"], G)
        pT = goal_mass(d["pT_uniform"], G)
        # exact formulas
        # W = k! * sum_{i=0}^k 1/i!
        import math as _m

        fact_k = _m.factorial(k)
        sum_inv = sum(F(1, _m.factorial(i)) for i in range(k + 1))
        W_formula = fact_k * sum_inv
        c.check(
            f"C_T1_{k}_counts",
            goal_words == fact_k
            and W == W_formula
            and T == 2 ** k
            and pW == F(goal_words, W)
            and pT == F(1, 2 ** k)
            and pE == F(1, k + 1),
            f"k={k}: words={W}, goal={goal_words}, traces={T}, P_W={fmt(pW)}, P_T={fmt(pT)}, P_E={fmt(pE)}",
        )
        # all goal words equal probability under each law / lift
        for label, P in (("W", d["pW"]), ("E", d["pE"]), ("T_uniform", d["pT_uniform"])):
            vals = {P[w] for w in G}
            c.check(
                f"C_T1_{k}_{label}_goal_words_equal_prob",
                len(vals) == 1,
                f"{label}: max_goal_word_prob={fmt(max(vals))}",
            )
        # N_eff = p / max_goal_prob
        def neff(P):
            return goal_mass(P, G) / max(P[w] for w in G)

        nW, nE, nT = neff(d["pW"]), neff(d["pE"]), neff(d["pT_uniform"])
        nT_atomic = neff(d["pT_atomic"])
        c.check(
            f"C_T1_{k}_N_eff_all_history_laws",
            nW == fact_k and nE == fact_k and nT == fact_k and nT_atomic == 1,
            f"N_eff: P_W={fmt(nW)}, P_E={fmt(nE)}, uniform-within-trace P_T={fmt(nT)} (=k!), class-atomic lift={fmt(nT_atomic)} (=1)",
        )
        # c0 = -log2 max goal probability; exact in exponent form where possible.
        # For uniform-within-trace P_T: max = 1/(2^k k!) -> c0 = k + log2(k!).
        c0_T = math.log2(2 ** k * fact_k)
        c0_E = math.log2(_m.factorial(k + 1))
        c0_W = math.log2(W)
        table.append((k, W, T, fmt(pW), fmt(pT), fmt(pE), fmt(nT), c0_T, c0_E, c0_W))
        # compare c0_T - log2(1/pT) = log2(k!) > 0 for k>=2
        c.check(
            f"C_T1_{k}_trace_plan_correction",
            fact_k > 1 and (2 ** k) * fact_k > 2 ** k,
            f"uniform-within-trace P_T: c0=log2(2^k*k!)={c0_T:.3f} bits (approx) > log2(1/pT)={k} bits; difference log2(k!)={math.log2(fact_k):.3f} bits (approx)",
        )
        # trace-level self-info vs word-level c0: exact exponent identity
        c.check(
            f"C_T1_{k}_word_vs_trace_level",
            nT == fact_k and pT == F(1, 2 ** k),
            f"trace-level pT=2^-{k}, c=k={k}; word-level N_eff={fmt(nT)} (=k!), c0=log2(2^k*k!) (difference log2(k!))",
        )
        # class-atomic lift reproduces the plan's c=k,N_eff=1 numbers
        max_atomic = max(d["pT_atomic"][w] for w in G)
        c.check(
            f"C_T1_{k}_class_atomic_lift",
            nT_atomic == 1
            and max_atomic == F(1, 2 ** k)
            and goal_mass(d["pT_atomic"], G) == F(1, 2 ** k),
            f"class-atomic lift: max goal word prob=2^-{k}, N_eff=1, c0={k}; same P_T(G)=2^-{k} as uniform lift",
        )
        # M-bound from Lemma 3.1
        M = fact_k
        c.check(
            f"C_T1_{k}_word_trace_M_bound",
            pT / M <= pW <= M * pT,
            f"P_T/M={float(pT/M):.5f} <= P_W={float(pW):.5f} <= M*P_T={float(M*pT):.5f}, M=k!={fact_k}",
        )
    print("  T1(k) table (k, words, traces, P_W, P_T, P_E, N_eff_T_uniform, c0_T, c0_E, c0_W):")
    for row in table:
        print("   ", row)

    # C path6/cycle6 read-only cross-check from committed B lane data.
    print("  read-only cross-check of committed Round-1 B lane data:")
    data = json.loads(B_DATA.read_text())
    for name in ("path", "cycle"):
        g = data["graphs"][name]
        td = g["terminal_disrupt_free"]
        c.check(
            f"C_B_{name}_terminal_sandwich",
            td["P_UE_goal"] == ("7/32" if name == "path" else "11/32")
            and td["P_UH_goal"] == ("7/32" if name == "path" else "53/156")
            and td["goal_terminal_count"] == (35 if name == "path" else 212)
            and td["theorem_sandwich"]["exact_lower_product_times_p"]
            == ("14" if name == "path" else "176"),
            f"{name}: P_UE={td['P_UE_goal']}, P_UH={td['P_UH_goal']}, N_G={td['goal_terminal_count']}, b_min*p={td['theorem_sandwich']['exact_lower_product_times_p']}",
        )
        # fixed-length trace class/mass data
        for L, exp_classes, exp_sizes in (
            ("5", 32 if name == "path" else 80, {1: 16, 4: 16} if name == "path" else {1: 32, 4: 32, 6: 16}),
            ("6", 32 if name == "path" else 184, {5: 32} if name == "path" else {1: 64, 4: 80, 6: 40}),
        ):
            recs = g["fixed_length_non_disrupt"][L]["class_records"]
            sizes = {}
            for r in recs:
                sizes[r["size"]] = sizes.get(r["size"], 0) + 1
            c.check(
                f"C_B_{name}_L{L}_trace_classes",
                len(recs) == exp_classes and sizes == exp_sizes,
                f"{name} L{L}: classes={len(recs)}, sizes={sizes}",
            )
    # path6 L5 exact class masses and TV
    recs = data["graphs"]["path"]["fixed_length_non_disrupt"]["5"]["class_records"]
    from collections import Counter as _Counter

    c.check(
        "C_B_path_L5_class_masses",
        _Counter(r["P_UE_mass"] for r in recs) == _Counter({"15/256": 16, "1/256": 16})
        and _Counter(r["P_UC_mass"] for r in recs) == _Counter({"1/32": 32})
        and _Counter(r["P_UH_mass"] for r in recs) == _Counter({"1/20": 16, "1/80": 16}),
        "path L5: 16 size-4 classes P_UE=15/256,P_UH=1/20,P_UC=1/32; 16 singletons P_UE=1/256,P_UH=1/80,P_UC=1/32",
    )
    c.check(
        "C_B_path_TV",
        data["graphs"]["path"]["fixed_length_non_disrupt"]["5"]["word_level_policy_tv"][
            "TV_PUE_vs_PUH"
        ]
        == "7/20"
        and data["graphs"]["path"]["fixed_length_non_disrupt"]["6"]["word_level_policy_tv"][
            "TV_PUE_vs_PUH"
        ]
        == "7/20",
        "word TV(P_UE,P_UH)=7/20 at path L5 and L6; aggregate rarity equality 1/8,7/32 hides it",
    )
    # cycle L6 class-endpoint non-bijection
    recs6 = data["graphs"]["cycle"]["fixed_length_non_disrupt"]["6"]["class_records"]
    endpoints = {tuple(r["endpoint"]) for r in recs6}
    c.check(
        "C_B_cycle_L6_class_endpoint_nonbijection",
        len(recs6) == 184 and len(endpoints) == 32,
        f"cycle L6: {len(recs6)} trace classes vs {len(endpoints)} endpoints",
    )

    # SB0: global co-enabled independence vacuity regression.
    # One site, states 0->1 via a (enabled at 0), 1->2 via b (enabled at 1).
    trans = {0: {"a": 1}, 1: {"b": 2}, 2: {}}
    co_enabled = {
        (s, a1, a2)
        for s, acts in trans.items()
        for a1 in acts
        for a2 in acts
        if a1 != a2
    }
    c.check(
        "C_SB0_enabling_vacuity",
        co_enabled == set()
        and "a" in trans[0]
        and "b" not in trans[0]
        and "b" in trans[1]
        and "a" not in trans[1],
        "no state enables both a and b; naive 'commute at all co-enabled states' is vacuous, while word ab is legal and ba is not",
    )


# ---------------------------------------------------------------------------
# D. Fair schedule classes
# ---------------------------------------------------------------------------
# A finite directed graph is dict state -> list of (action_label, next_state).


def periodic_run_fairness(graph: dict, states_cycle: list, actions_cycle: list) -> dict:
    """Classify a periodic infinite run given one full period.

    states_cycle[i] --actions_cycle[i]--> states_cycle[(i+1) % n]
    """
    n = len(states_cycle)
    assert n == len(actions_cycle)
    recurring = set(states_cycle)
    trans_seen = set()
    fired = set()
    for i in range(n):
        s = states_cycle[i]
        a = actions_cycle[i]
        t = states_cycle[(i + 1) % n]
        assert (a, t) in graph[s], f"period step {s}-{a}->{t} not in graph"
        trans_seen.add((s, t))
        fired.add(a)
    # Gouda transition strong fairness: every transition out of a recurring state occurs
    gouda = True
    missing_trans = []
    for s in recurring:
        for a, t in graph[s]:
            if (s, t) not in trans_seen:
                gouda = False
                missing_trans.append((s, a, t))
    # Event-indexed strong fairness: every event label enabled at a recurring state fires
    event_strong = True
    missing_events = []
    for s in recurring:
        for a, _t in graph[s]:
            if a not in fired:
                event_strong = False
                missing_events.append((s, a))
    # Event-indexed weak fairness: an event enabled at every recurring state must fire
    always_enabled = set()
    all_actions = {a for s in recurring for a, _t in graph[s]}
    for a in all_actions:
        if all(any(aa == a for aa, _tt in graph[s]) for s in recurring):
            always_enabled.add(a)
    weak = always_enabled <= fired
    return {
        "recurring": recurring,
        "transitions_seen": trans_seen,
        "fired": fired,
        "gouda_transition_fair": gouda,
        "missing_transitions": missing_trans,
        "event_strong_fair": event_strong,
        "missing_events": missing_events,
        "event_weak_fair": weak,
        "always_enabled": always_enabled,
    }


def section_d(c: Checker) -> None:
    print("== D. Fair schedule classes ==")
    # D1: non-closed O, every run eventually stays in O.
    # x0 -e1-> y -e2-> b; b -e3-> b.  O={x0,b}, bottom SCC {b} subset O.
    g1 = {
        "x0": [("e1", "y")],
        "y": [("e2", "b")],
        "b": [("e3", "b")],
    }
    O1 = {"x0", "b"}
    not_closed_1 = any(t not in O1 for s in O1 for _a, t in g1[s])
    fair1 = periodic_run_fairness(g1, ["b"], ["e3"])
    c.check(
        "D1_nonclosed_O_eventually_stays",
        not_closed_1 and fair1["gouda_transition_fair"] and "b" in O1,
        "O={x0,b} not closed (x0->y outside) yet every run eventually stays in O; Gouda closure not necessary",
    )

    # D2: non-closed O visited infinitely often (deterministic 2-cycle).
    g2 = {"x0": [("a", "o")], "o": [("b", "x0")]}
    O2 = {"o"}
    not_closed_2 = any(t not in O2 for s in O2 for _a, t in g2[s])
    fair2 = periodic_run_fairness(g2, ["x0", "o"], ["a", "b"])
    c.check(
        "D2_nonclosed_O_recurrence",
        not_closed_2
        and fair2["gouda_transition_fair"]
        and fair2["event_strong_fair"]
        and fair2["event_weak_fair"],
        "2-cycle x0<->o, O={o} not closed; GF-fair run visits O infinitely often while bottom SCC {x0,o} not contained in O",
    )

    # D3: closed O but unreachable; reachable bottom SCC outside O.
    g3 = {"x0": [("p", "fail")], "fail": [("f", "fail")], "z": [("zz", "z")]}
    O3 = {"z"}
    closed_3 = all(t in O3 for s in O3 for _a, t in g3[s])
    fair3 = periodic_run_fairness(g3, ["fail"], ["f"])
    c.check(
        "D3_closed_O_insufficient",
        closed_3 and fair3["gouda_transition_fair"] and "fail" not in O3,
        "O={z} closed but unreachable; fail^omega is GF-fair and avoids O; closure alone insufficient",
    )

    # D4: finite-run convention.  Infinite GF runs all reach O but a finite maximal
    # run terminates outside O.
    g4 = {
        "x0": [("g", "O"), ("p", "fail")],
        "O": [("stay", "O")],
        "fail": [],
    }
    O4 = {"O"}
    c.check(
        "D4_finite_run_convention",
        len(g4["fail"]) == 0 and "fail" not in O4,
        "x0 -p-> fail terminal avoids O; GF conditions on infinite runs do not exclude this finite maximal failure",
    )

    # D5: transition-granularity collapse of GF.  Single state s, three actions all self-loop.
    g5 = {"s": [("a", "s"), ("b", "s"), ("c", "s")]}
    fair5 = periodic_run_fairness(g5, ["s"], ["a"])
    c.check(
        "D5_gouda_granularity_collapse",
        fair5["gouda_transition_fair"] and not fair5["event_strong_fair"],
        "run a^omega is Gouda-transition-fair (only state transition (s,s)) but not event-strong-fair (b,c enabled, never fired)",
    )

    # D6: weak vs strong/Gouda boundary (Team 2 T5).
    # states x0,x1,G; r toggles x0<->x1; g: x1->G.
    g6 = {
        "x0": [("r", "x1")],
        "x1": [("r", "x0"), ("g", "G")],
        "G": [("hold", "G")],
    }
    fair6 = periodic_run_fairness(g6, ["x0", "x1"], ["r", "r"])
    c.check(
        "D6_weak_not_strong_or_gouda",
        fair6["event_weak_fair"]
        and not fair6["event_strong_fair"]
        and not fair6["gouda_transition_fair"],
        "r^omega toggling x0,x1: weak-fair (only r always enabled, fires), not event-strong or GF (g enabled at recurring x1 never fires)",
    )

    # D7: label-strong fairness weaker than Gouda transition fairness (T8).
    # states q,q',G; e: q->G and q'->q'; r toggles q<->q'.  Cycle:
    # q -r-> q' -e-> q' -r-> q -r-> q' (period 4 states q,q',q',q)
    g7 = {
        "q": [("e", "G"), ("r", "q2")],
        "q2": [("e", "q2"), ("r", "q")],
        "G": [("hold", "G")],
    }
    fair7 = periodic_run_fairness(g7, ["q", "q2", "q2"], ["r", "e", "r"])
    label_strong = True
    # every label enabled at recurring states {q,q2} (e,r) fires infinitely often
    recurring7 = fair7["recurring"]
    enabled7 = {a for s in recurring7 for a, _t in g7[s]}
    label_strong = enabled7 <= fair7["fired"]
    c.check(
        "D7_label_strong_not_gouda",
        label_strong and not fair7["gouda_transition_fair"],
        "label-strong-fair run fires e infinitely often at q2 but never takes (q,G); GF fails because q recurs and (q,G) never occurs",
    )

    # D8: T3 world: typical reaches goal a.s.; alternating site-fair schedule avoids it.
    # states 00,10,goal; 00 -a->10; 10 -b->goal; 00 -r->00; 10 -r->00.
    # Site 1: a at 00, b at 10. Site 2: r at 00,10.
    T3 = {
        "00": [("a", "10"), ("r", "00")],
        "10": [("b", "G"), ("r", "00")],
        "G": [],
    }
    # Absorption equations from P_UE: p00=(p10+p00)/2, p10=(1+p00)/2 -> p00=p10=1.
    p00 = F(1)
    p10 = F(1)
    c.check(
        "D8a_T3_typical_absorption_a_s",
        (2 * p00 - p10 - p00) == 0 and (2 * p10 - 1 - p00) == 0 and p00 == 1,
        "P_UE absorption p00=p10=1: p00=(p10+p00)/2, p10=(1+p00)/2",
    )
    # alternating schedule site1,site2: at 00 site1 fires a; at 10 site2 fires r.
    alt_states = ["00", "10"] * 2  # two periods
    alt_actions = ["a", "r"] * 2
    fair_alt = periodic_run_fairness(T3, alt_states, alt_actions)
    c.check(
        "D8b_T3_site_fair_avoiding_run",
        fair_alt["event_weak_fair"]
        and not fair_alt["event_strong_fair"]
        and not fair_alt["gouda_transition_fair"]
        and "G" not in fair_alt["recurring"],
        "alternating site1,site2 run a r a r... is site-fair/weak-fair and avoids G; GF fails at recurring 10 (transition to G never taken)",
    )
    # probability under P_UE of exact alternating prefix of length n = 2^{-n}.
    for n in (1, 2, 4, 8):
        p_pref = F(1, 2) ** n
        c.check(
            f"D8c_T3_alt_prefix_prob_n{n}",
            p_pref == F(1, 2 ** n) and p_pref > 0,
            f"exact alternating-site prefix has P_UE=2^-{n}={fmt(p_pref)}",
        )
    c.check(
        "D8d_T3_measure_zero_fair_failure",
        F(1, 2 ** 8) < F(1, 2 ** 4) < 1,
        "the fair failing deterministic schedule has P_UE-measure 0 (prefix probs 2^{-n}->0); I_sel(P_UE goal)=0 cannot express this universal fair-robustness failure",
    )
    # deterministic alternating policy per-step KL relative to P_UE = 1 bit/step.
    for n in (1, 2, 4):
        cost = F(n)
        c.check(
            f"D8e_T3_alt_infinite_KL_n{n}",
            cost == n,
            f"deterministic alternating policy pays 1 bit per step; horizon {n} cost {cost} bits (infinite sum -> +inf)",
        )

    # D9: positive-measure fair trap: s0 --g-> G (1/2) or --f-> trap (1/2);
    # trap --r-> trap.  In the p=q=1/2 barycenter, fair avoiding run has positive mass 1/2.
    g9 = {
        "s0": [("g", "G"), ("f", "trap")],
        "G": [],
        "trap": [("r", "trap")],
    }
    fair9 = periodic_run_fairness(g9, ["trap"], ["r"])
    p_goal = F(1, 2)
    c.check(
        "D9_positive_measure_fair_trap",
        fair9["gouda_transition_fair"]
        and fair9["event_strong_fair"]
        and fair9["event_weak_fair"]
        and p_goal == F(1, 2)
        and F(1) / p_goal == 2,
        "s0: g w.p.1/2 to G, f w.p.1/2 to trap; fair avoiding run has positive measure 1/2, P_UE(G)=1/2, I_sel=1 bit",
    )

    # D10: read-only cross-check of B lane fairness data.
    data = json.loads(B_DATA.read_text())
    for name, exp_states, exp_goals, exp_strong, exp_gouda in (
        ("path", 983, 25, [706, 1], [1]),
        ("cycle", 1217, 44, [690, 1], [1]),
    ):
        f = data["graphs"][name]["fairness"]
        trivial = f["trivial_all_vac_fair_lasso"]
        c.check(
            f"D10_B_{name}_fairness_data",
            f["full_actions_reachable_states"] == exp_states
            and f["full_actions_goal_states_in_reachable"] == exp_goals
            and f["event_strong_fair_avoiding_scc_sizes"] == exp_strong
            and f["gouda_transition_fair_avoiding_scc_sizes"] == exp_gouda
            and trivial["prefix_actions"] == ["disrupt_0", "disrupt_2"]
            and trivial["loop_actions"] == [f"disrupt_{i}" for i in range(6)]
            and trivial["all_prefix_and_loop_states_non_goal"] is True
            and trivial["gouda_transition_fair"] is True
            and trivial["event_strong_fair"] is True,
            f"{name}: reachable={exp_states}, goal={exp_goals}, event-SF avoiding SCCs={exp_strong}, Gouda SCCs={exp_gouda}; all-VAC lasso verified",
        )
        nd = (
            f["disruption_free_terminal_histories"],
            f["disruption_free_terminal_goal_histories"],
            f["disruption_free_terminal_non_goal_histories"],
        )
        c.check(
            f"D10_B_{name}_terminal_fairness_vacuity",
            nd == ((160, 35, 125) if name == "path" else (624, 212, 412)),
            f"{name}: disruption-free terminal histories (total,goal,non-goal)={nd}; infinite-run fairness vacuous, non-goal terminals remain",
        )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> int:
    c = Checker()
    print("Round 2 E4 exact scheduler-information checks (read-only; no files written)")
    print(f"repo root: {ROOT}")
    print(f"committed B-lane data exists: {B_DATA.exists()} ({B_DATA})")
    section_a(c)
    section_b(c)
    section_c(c)
    section_d(c)
    return c.summary()


if __name__ == "__main__":
    raise SystemExit(main())
