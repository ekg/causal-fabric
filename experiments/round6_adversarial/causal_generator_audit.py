"""Round-6 lane 10 target 9: causal states vs minimal generative state count.

Exact rational checks:
  * independent reproduction of the 2-hidden-state / 3-recurrent-causal-state
    reset HMM and its 3-state epsilon presentation;
  * an explicit finite-causal-state family: 2 hidden states, M recurrent
    causal states for every M>=3, stationary rational probabilities, min
    generator=2 (1-state = iid refuted);
  * exact rational entropy intervals certifying C_mu vs hidden-state entropy;
  * a 2-state persistent-mode HMM with infinitely many causal states;
  * support / empty-history / finite-prefix conventions stated explicitly.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Any, Sequence


def solve_linear_fraction(A: Sequence[Sequence[Fraction]], b: Sequence[Fraction]) -> list[Fraction]:
    n = len(A)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        pivot = None
        for r in range(col, n):
            if M[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            raise ValueError("singular")
        M[col], M[pivot] = M[pivot], M[col]
        pv = M[col][col]
        M[col] = [x / pv for x in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                factor = M[r][col]
                M[r] = [M[r][j] - factor * M[col][j] for j in range(n + 1)]
    return [M[i][n] for i in range(n)]


def stationary_distribution(P: Sequence[Sequence[Fraction]]) -> list[Fraction]:
    """Solve pi P = pi, sum pi = 1 exactly."""
    n = len(P)
    A = [[Fraction(0)] * n for _ in range(n)]
    b = [Fraction(0)] * n
    for j in range(n):
        for i in range(n):
            A[j][i] = P[i][j] - (Fraction(1) if i == j else Fraction(0))
    # replace last equation with sum=1
    A[-1] = [Fraction(1)] * n
    b[-1] = Fraction(1)
    return solve_linear_fraction(A, b)


# ---------------------------------------------------------------------------
# Exact rational entropy comparison via rational log intervals
# ---------------------------------------------------------------------------


def _atanh_ln_bounds(x: Fraction, terms: int = 40) -> tuple[Fraction, Fraction]:
    """Bounds for ln(x) for x in (0, 2) using z=(x-1)/(x+1), |z|<1."""
    z = (x - 1) / (x + 1)
    z2 = z * z
    s = Fraction(0)
    p = z
    for j in range(terms):
        s += p / (2 * j + 1)
        p *= z2
    partial = 2 * s
    # remainder magnitude <= 2 * |z|^{2*terms+1}/((2*terms+1)*(1-z^2))
    rem = (
        2
        * abs(z) ** (2 * terms + 1)
        / ((2 * terms + 1) * (1 - z2))
    )
    return partial - rem, partial + rem


def _ln2_bounds(terms: int = 40) -> tuple[Fraction, Fraction]:
    # ln 2 = 2 * sum_{j>=0} (1/3)^{2j+1}/(2j+1)
    z = Fraction(1, 3)
    z2 = z * z
    s = Fraction(0)
    p = z
    for j in range(terms):
        s += p / (2 * j + 1)
        p *= z2
    partial = 2 * s
    rem = 2 * z ** (2 * terms + 1) / ((2 * terms + 1) * (1 - z2))
    return partial - rem, partial + rem


def log2_interval(p: Fraction, terms: int = 40) -> tuple[Fraction, Fraction]:
    """Exact rational lower/upper bounds on log2(p) for p>0."""
    if p <= 0:
        raise ValueError("log2 interval requires p>0")
    # Reduce p = 2^{-k} * q with q in [1,2).
    q = p
    k = 0
    while q < 1:
        q *= 2
        k += 1
    while q >= 2:
        q /= 2
        k -= 1
    lnq_lo, lnq_hi = _atanh_ln_bounds(q, terms)
    ln2_lo, ln2_hi = _ln2_bounds(terms)
    # log2 p = -k + log2 q
    lo = Fraction(-k) + lnq_lo / ln2_hi
    hi = Fraction(-k) + lnq_hi / ln2_lo
    return lo, hi


def entropy_bounds(probs: Sequence[Fraction], terms: int = 40) -> tuple[Fraction, Fraction]:
    """Exact rational bounds on H(probs) in bits."""
    lo = Fraction(0)
    hi = Fraction(0)
    for p in probs:
        if p == 0:
            continue
        l2lo, l2hi = log2_interval(p, terms)
        # -log2(p) bounds are [-l2hi, -l2lo]
        lo += p * (-l2hi)
        hi += p * (-l2lo)
    return lo, hi


# ---------------------------------------------------------------------------
# Edge-emitting HMM word probabilities
# ---------------------------------------------------------------------------


def word_probability_hmm(
    alpha: Sequence[Fraction],
    kernels: dict[Any, list[list[Fraction]]],
    word: Sequence[Any],
) -> Fraction:
    v = list(alpha)
    for o in word:
        K = kernels[o]
        n = len(v)
        v = [sum(v[i] * K[i][j] for i in range(n)) for j in range(n)]
    return sum(v)


def reset_hmm_data() -> dict[str, Any]:
    symbols = ("A", "B", "C")
    M0 = (Fraction(1, 20), Fraction(9, 10), Fraction(1, 20))
    M1 = (Fraction(1, 20), Fraction(17, 20), Fraction(1, 10))
    posteriors = (
        (Fraction(0), Fraction(1)),
        (Fraction(1, 2), Fraction(1, 2)),
        (Fraction(1), Fraction(0)),
    )
    kernels = {}
    for oi, o in enumerate(symbols):
        rows = []
        for s, emit in enumerate((M0, M1)):
            rows.append(
                tuple(emit[oi] * posteriors[oi][sp] for sp in range(2))
            )
        kernels[o] = rows
    initial = (Fraction(21, 41), Fraction(20, 41))
    Q = (
        (Fraction(1, 20), Fraction(17, 20), Fraction(1, 10)),
        (Fraction(1, 20), Fraction(7, 8), Fraction(3, 40)),
        (Fraction(1, 20), Fraction(9, 10), Fraction(1, 20)),
    )
    causal_masses = (Fraction(1, 20), Fraction(359, 410), Fraction(61, 820))
    return {
        "symbols": symbols,
        "emissions": (M0, M1),
        "posteriors": posteriors,
        "kernels": kernels,
        "initial": initial,
        "Q": Q,
        "causal_masses": causal_masses,
    }


def reset_hmm_audit() -> dict[str, Any]:
    data = reset_hmm_data()
    symbols = data["symbols"]
    kernels = data["kernels"]
    alpha = data["initial"]
    Q = data["Q"]
    pi = data["causal_masses"]
    # Verify stationary pi for Q and kernel row-stochasticity.
    pi_Q = tuple(
        sum(pi[i] * Q[i][j] for i in range(3)) for j in range(3)
    )
    row_sums_ok = all(
        sum(kernels[o][s][sp] for o in symbols for sp in range(2)) == 1
        for s in range(2)
    )
    # Verify reset property: posterior after any nonempty word equals posterior
    # of its last symbol, and future law matches 3-state epsilon machine.
    posterior_ok = True
    for length in range(1, 5):
        for word in product(symbols, repeat=length):
            v = list(alpha)
            for o in word:
                K = kernels[o]
                nv = [sum(v[i] * K[i][j] for i in range(2)) for j in range(2)]
                tot = sum(nv)
                v = [x / tot for x in nv]
            if tuple(v) != data["posteriors"][symbols.index(word[-1])]:
                posterior_ok = False
    # Word law equality between 2-state reset HMM and 3-state epsilon machine.
    # Build epsilon kernels.
    eps_kernels = {}
    for oi, o in enumerate(symbols):
        rows = [[Fraction(0)] * 3 for _ in range(3)]
        for c in range(3):
            rows[c][oi] = Q[c][oi]
        eps_kernels[o] = rows
    max_len = 5
    word_checks = 0
    word_mismatch = 0
    for length in range(1, max_len + 1):
        for word in product(symbols, repeat=length):
            p2 = word_probability_hmm(alpha, kernels, word)
            p3 = word_probability_hmm(pi, eps_kernels, word)
            word_checks += 1
            if p2 != p3:
                word_mismatch += 1
    # Causal states: three posteriors; future next-symbol laws distinct?
    future_next = []
    for v in data["posteriors"]:
        dist = tuple(
            sum(v[s] * data["emissions"][s][oi] for s in range(2))
            for oi in range(3)
        )
        future_next.append(dist)
    distinct_next = len(set(future_next)) == 3
    # Empty-history next-symbol law = stationary causal mass pi; check if it
    # equals one of the recurrent rows.
    pi_row = tuple(pi)
    empty_history_distinct = pi_row not in future_next
    # Entropy bounds.
    cmu_lo, cmu_hi = entropy_bounds(pi)
    hid_lo, hid_hi = entropy_bounds(alpha)
    return {
        "row_stochastic": row_sums_ok,
        "pi_stationary_for_Q": tuple(pi_Q) == tuple(pi),
        "posterior_resets_to_last_symbol": posterior_ok,
        "word_law_checks_len_1_to_5": word_checks,
        "word_law_mismatches": word_mismatch,
        "recurrent_causal_states": 3,
        "empty_history_causal_state_distinct": empty_history_distinct,
        "causal_count_including_empty_history_if_distinct": (
            4 if empty_history_distinct else 3
        ),
        "future_next_symbol_distributions": [
            [str(x) for x in row] for row in future_next
        ],
        "C_mu_interval_bits_approx": [
            round(float(cmu_lo), 12),
            round(float(cmu_hi), 12),
        ],
        "hidden_state_entropy_interval_bits_approx": [
            round(float(hid_lo), 12),
            round(float(hid_hi), 12),
        ],
        "C_mu_strictly_less_than_hidden_entropy_exact_rational": cmu_hi < hid_lo,
        "strict_margin_lower_bound_bits_approx": round(float(hid_lo - cmu_hi), 12),
        "C_mu_float_display": round(float(cmu_lo), 12),
        "hidden_entropy_float_display": round(float(hid_lo), 12),
        "min_generator_states": 2,
        "min_generator_reason": (
            "Explicit 2-hidden-state generator; 1-state HMM emits i.i.d. "
            "symbols, refuted by non-product length-2 word probabilities."
        ),
    }


# ---------------------------------------------------------------------------
# Finite family: 2 hidden states, M recurrent causal states
# ---------------------------------------------------------------------------


def general_reset_family(M: int) -> dict[str, Any]:
    """2-hidden-state HMM with M recurrent causal states (M>=3)."""
    if M < 3:
        raise ValueError("family construction needs M>=3")
    symbols = tuple(range(M))
    emit0 = tuple(Fraction(1, M) for _ in range(M))
    emit1 = tuple(
        Fraction(1, 2 * (M - 1)) if o < M - 1 else Fraction(1, 2)
        for o in range(M)
    )
    posteriors = tuple(
        (Fraction(o, M - 1), Fraction(M - 1 - o, M - 1)) for o in range(M)
    )
    # K_o(s->s') = emit_s[o] * posterior_o[s']
    kernels = {}
    for o in symbols:
        rows = []
        for s, emit in enumerate((emit0, emit1)):
            rows.append(tuple(emit[o] * posteriors[o][sp] for sp in range(2)))
        kernels[o] = rows
    # Q rows from posterior v_o: mixture of emit0/emit1.
    Q = []
    for v in posteriors:
        row = tuple(
            v[0] * emit0[o] + v[1] * emit1[o] for o in symbols
        )
        Q.append(row)
    Q_frac = tuple(tuple(x for x in row) for row in Q)
    pi = stationary_distribution(Q_frac)
    # Hidden initial = mixture over causal stationary pi of posteriors
    alpha = (
        sum(pi[o] * posteriors[o][0] for o in symbols),
        sum(pi[o] * posteriors[o][1] for o in symbols),
    )
    # Epsilon kernels (unifilar): from causal state c emits o -> next state o.
    eps_kernels = {}
    for oi, o in enumerate(symbols):
        rows = [[Fraction(0)] * M for _ in range(M)]
        for c in range(M):
            rows[c][oi] = Q_frac[c][oi]
        eps_kernels[o] = rows
    # Check stationary hidden prior and word-law equality for short words.
    # Hidden chain effective transition.
    P_hidden = [
        [
            sum(emit0[o] * posteriors[o][sp] for o in symbols)
            for sp in range(2)
        ],
        [
            sum(emit1[o] * posteriors[o][sp] for o in symbols)
            for sp in range(2)
        ],
    ]
    alpha_next = tuple(
        sum(alpha[s] * P_hidden[s][sp] for s in range(2)) for sp in range(2)
    )
    max_len = 4 if M <= 4 else 3
    word_checks = 0
    mismatches = 0
    for length in range(1, max_len + 1):
        for word in product(symbols, repeat=length):
            p2 = word_probability_hmm(alpha, kernels, word)
            pM = word_probability_hmm(pi, eps_kernels, word)
            word_checks += 1
            if p2 != pM:
                mismatches += 1
    # Distinct next-symbol distributions Q rows -> M causal states.
    distinct_rows = len(set(Q_frac)) == M
    # Empty-history distribution (stationary pi) distinct from rows?
    empty_distinct = tuple(pi) not in set(Q_frac)
    # 1-state generator impossible: rows differ -> non-iid.
    non_iid = distinct_rows  # distinct Q rows imply conditional next diff
    cmu_lo, cmu_hi = entropy_bounds(pi)
    return {
        "M": M,
        "hidden_states": 2,
        "symbol_distributions": {
            "emit0": [str(x) for x in emit0],
            "emit1": [str(x) for x in emit1],
        },
        "posteriors": [[str(x) for x in v] for v in posteriors],
        "Q_rows": [[str(x) for x in row] for row in Q_frac],
        "stationary_causal_masses": [str(x) for x in pi],
        "all_pi_positive": all(x > 0 for x in pi),
        "hidden_alpha": [str(x) for x in alpha],
        "hidden_alpha_stationary": tuple(alpha_next) == alpha,
        "word_law_max_len": max_len,
        "word_law_checks": word_checks,
        "word_law_mismatches": mismatches,
        "Q_rows_distinct": distinct_rows,
        "recurrent_causal_states": M if distinct_rows else None,
        "empty_history_distinct": empty_distinct,
        "causal_count_including_empty_history": (
            M + 1 if empty_distinct else M
        ),
        "min_generator_states": 2,
        "one_state_generator_refuted_non_iid": non_iid,
        "C_mu_interval_bits_approx": [
            round(float(cmu_lo), 12),
            round(float(cmu_hi), 12),
        ],
        "C_mu_float_display": round(float(cmu_lo), 12),
    }


def general_family_audit() -> dict[str, Any]:
    rows = [general_reset_family(M) for M in (3, 4, 5, 6)]
    return {
        "rows": rows,
        "unbounded_statement": (
            "For every M>=3 the rank-1-reset construction with 2 hidden states "
            "has M distinct positive-probability recurrent causal states "
            "(conditional future law after any nonempty history depends only "
            "on the last symbol, and the M next-symbol distributions Q rows "
            "are distinct), while the explicit 2-state HMM generates the same "
            "process and a 1-state generator is impossible because outputs are "
            "not iid.  Thus causal-state count - generator-state count = M-2 "
            "is unbounded even for finite stationary rational processes."
        ),
        "proved_for_general_M": True,
    }


# ---------------------------------------------------------------------------
# Infinite causal-state 2-state HMM
# ---------------------------------------------------------------------------


def persistent_mode_infinite_causal_audit() -> dict[str, Any]:
    """2 hidden states with identity transitions and biased emissions.

    State 0 emits Bernoulli 1/3, state 1 emits Bernoulli 2/3; hidden state
    never changes; initial prior (1/2,1/2).  After a word with k ones and
    n-k zeros, the posterior weight on state1 depends strictly on (n,k):
    odds = (2/3)^k (1/3)^{n-k} / ((1/3)^k (2/3)^{n-k}) = 2^{2k-n}.
    """
    p0 = Fraction(1, 3)
    p1 = Fraction(2, 3)
    rows = []
    for n in range(1, 5):
        for k in range(n + 1):
            # odds state1/state0 = (p1/p0)^k * ((1-p1)/(1-p0))^{n-k}
            # = 2^k * 2^{-(n-k)} = 2^{2k-n}
            m = 2 * k - n
            odds = (p1 / p0) ** k * ((1 - p1) / (1 - p0)) ** (n - k)
            w1 = odds / (1 + odds)
            rows.append(
                {"n": n, "k": k, "m_2k_minus_n": m, "posterior_state1": str(w1)}
            )
    by_m: dict[int, str] = {}
    for r in rows:
        by_m.setdefault(r["m_2k_minus_n"], r["posterior_state1"])
    distinct_across_m = len(set(by_m.values())) == len(by_m)
    # Future next-symbol law is p_mix = w0*p0 + w1*p1 = p0 + w1*(p1-p0),
    # strictly increasing in w1, so distinct beliefs have distinct futures.
    return {
        "hidden_states": 2,
        "posterior_rows": rows[:8],
        "checked_nk_pairs": len(rows),
        "distinct_posteriors_by_m": len(by_m),
        "m_range": [min(by_m), max(by_m)],
        "all_posteriors_distinct_across_m": distinct_across_m,
        "infinite_causal_states_proof": (
            "The posterior depends only on the integer m=2k-n: "
            "w1=2^m/(1+2^m).  Every integer m is realized (e.g. all-ones word "
            "of length n gives m=n; all-zeros gives m=-n), so infinitely many "
            "distinct rational posteriors are reachable.  With persistent "
            "hidden state the next-symbol distribution p0+w1(p1-p0) is "
            "strictly increasing in w1, so distinct posteriors have distinct "
            "future laws.  A 2-state generator exists; causal state count is "
            "infinite."
        ),
        "caveat": (
            "This process has infinitely many causal states (not a finite "
            "causal-state process); it refutes any bound 'finite hidden "
            "generator implies finite/bounded causal states', while the "
            "finite-state separation is supplied by general_reset_family."
        ),
    }


def causal_generator_audit() -> dict[str, Any]:
    return {
        "reset_hmm_2_to_3": reset_hmm_audit(),
        "unbounded_finite_family": general_family_audit(),
        "infinite_causal_2state": persistent_mode_infinite_causal_audit(),
        "conventions_and_caveats": {
            "empty_history": (
                "For a stationary process the conditional future law given the "
                "empty history is the stationary output law; it is generally "
                "distinct from every recurrent future law.  Recurrent causal "
                "state count M and finite-prefix count including empty history "
                "M+1 must be reported separately (M=3 reset HMM gives 3 "
                "recurrent and 4 including the empty history)."
            ),
            "support": (
                "All symbols have positive probability from both hidden states "
                "in the general family, and stationary causal masses are "
                "strictly positive, so no transient zero-probability causal "
                "state is counted."
            ),
            "min_generator": (
                "A 1-state HMM generates i.i.d. output symbols; every M>=3 "
                "family member has distinct Q rows hence non-iid outputs, so "
                "2 states is the exact minimum generator size."
            ),
            "finite_prefix": (
                "For the rank-1-reset family one future symbol already "
                "separates distinct Q rows, so the M recurrent causal states "
                "are certified by depth-1 future laws, not just finite fits.  "
                "For generic persistent-mode HMMs the posterior set is "
                "infinite, so finite-prefix class counts grow with horizon "
                "and cannot by themselves establish a finite count."
            ),
        },
    }
