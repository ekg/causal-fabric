"""Round-9 renorm-horizon lane: temporal blocking and CRG scaling for additive CA blocks.

Conventions (inherited from experiments/round9_coord_horizon, verified here):
- ECA rule: f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1.
- Affine rule parameters: (a,b,c) and constant e with
  f(l,c,h) = e ^ (a&l) ^ (b&c) ^ (c&h).  All 16 affine elementary rules satisfy this.
- Block width w >= 1, state x_t in GF(2)^w, boundary input u_t=(u_L,u_R) in GF(2)^2:
  x_{t+1,i} = e ^ a*x_{t,i-1} ^ b*x_{t,i} ^ c*x_{t,i+1}, x_{t,-1}=u_L, x_{t,w}=u_R.
- Output y_t = (x_{t,0}, x_{t,w-1}); for w=1 the two ports read the same bit.
- Horizon T: observations at times t = 0..T; all initial rows x_0 in GF(2)^w.
- All arithmetic is exact GF(2) / integer.  Bounded scans are supporting checks, not
  proofs of asymptotic statements.
"""
from __future__ import annotations

import itertools
from typing import Dict, List, Sequence, Tuple


# ---------------------------------------------------------------------------
# Rule classification and the exact rank formula
# ---------------------------------------------------------------------------

def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def affine_parts(rule: int) -> Tuple[Tuple[int, int, int], int] | None:
    """Return ((a,b,c), e) if the rule is affine over GF(2), else None."""
    e = rule_bit(rule, 0, 0, 0)
    a = rule_bit(rule, 1, 0, 0) ^ e
    b = rule_bit(rule, 0, 1, 0) ^ e
    c = rule_bit(rule, 0, 0, 1) ^ e
    for l in (0, 1):
        for cc in (0, 1):
            for h in (0, 1):
                expected = e ^ (a & l) ^ (b & cc) ^ (c & h)
                if rule_bit(rule, l, cc, h) != expected:
                    return None
    return (a, b, c), e


def affine_rules() -> List[Tuple[int, Tuple[int, int, int], int]]:
    out = []
    for rule in range(256):
        parts = affine_parts(rule)
        if parts is not None:
            out.append((rule, parts[0], parts[1]))
    return out


def alpha_of(a: int, c: int) -> int:
    """Propagation rate alpha in {0,1,2}."""
    return a + c


def beta_of(a: int, c: int, T: int) -> int:
    """Horizon budget beta = alpha*T + 2."""
    return alpha_of(a, c) * T + 2


def formula_rank(a: int, b: int, c: int, w: int, T: int) -> int:
    """Unified exact quotient state-bit formula r(w,T) = min(w, (a+c)*T + 2)."""
    if w < 1 or T < 0:
        raise ValueError("w>=1 and T>=0 required")
    return min(w, beta_of(a, c, T))


def coordinator_piecewise_rank(a: int, b: int, c: int, w: int, T: int) -> int:
    """Coordinator baseline piecewise formula, kept for independent agreement check."""
    if w < 1 or T < 0:
        raise ValueError("w>=1 and T>=0 required")
    if a == 0 and c == 0:
        return min(w, 1 if w == 1 else 2)
    if a != c:
        return min(w, T + 2)
    return min(w, 2 * T + 2)


# ---------------------------------------------------------------------------
# Exact GF(2) linear algebra (rows as integer bitmasks)
# ---------------------------------------------------------------------------

def gf2_rank(rows: Sequence[int], ncols: int) -> int:
    del ncols  # kept in the signature to document the ambient dimension
    basis: Dict[int, int] = {}
    rank = 0
    for row in rows:
        r = row
        while r:
            pivot = r.bit_length() - 1
            if pivot in basis:
                r ^= basis[pivot]
            else:
                basis[pivot] = r
                rank += 1
                break
    return rank


def row_mul_mask(v: int, A: Sequence[int]) -> int:
    """Row vector v (bitmask) times matrix A (list of row bitmasks)."""
    out = 0
    while v:
        lsb = v & -v
        i = lsb.bit_length() - 1
        out ^= A[i]
        v ^= lsb
    return out


def mat_vec(A: Sequence[int], v: int) -> int:
    """Matrix A (list of row bitmasks) times column vector v (bitmask)."""
    out = 0
    for i, row in enumerate(A):
        if (row & v).bit_count() & 1:
            out |= 1 << i
    return out


def mat_mul(A: Sequence[int], B: Sequence[int]) -> List[int]:
    return [row_mul_mask(row, B) for row in A]


def identity_rows(w: int) -> List[int]:
    return [1 << i for i in range(w)]


def powers_of(A: Sequence[int], max_power: int) -> List[List[int]]:
    w = len(A)
    powers = [identity_rows(w)]
    for _ in range(max_power):
        powers.append(mat_mul(powers[-1], A))
    return powers


def matrix_A(a: int, b: int, c: int, w: int) -> List[int]:
    """Homogeneous state-transition matrix x -> A x over GF(2)."""
    A = [0] * w
    for i in range(w):
        row = 0
        if b:
            row ^= 1 << i
        if a and i > 0:
            row ^= 1 << (i - 1)
        if c and i + 1 < w:
            row ^= 1 << (i + 1)
        A[i] = row
    return A


def output_rows(w: int) -> List[int]:
    """Rows of the output map C: y_t = (x_{t,0}, x_{t,w-1})."""
    return [1, 1 << (w - 1)]


def observability_rows(a: int, b: int, c: int, w: int, T: int) -> List[int]:
    """All row masks C_row A^t for t = 0..T (both output rows)."""
    A = matrix_A(a, b, c, w)
    gens = [1] if w == 1 else [1, 1 << (w - 1)]
    rows: List[int] = []
    cur = list(gens)
    for t in range(T + 1):
        rows.extend(cur)
        if t < T:
            cur = [row_mul_mask(r, A) for r in cur]
    return rows


def observability_rank_exact(a: int, b: int, c: int, w: int, T: int) -> int:
    return gf2_rank(observability_rows(a, b, c, w, T), w)


# ---------------------------------------------------------------------------
# Direct behavioural quotient check (independent of the observability formula)
# ---------------------------------------------------------------------------

def simulate_step(a: int, b: int, c: int, e: int, w: int, x: int, uL: int, uR: int) -> int:
    out = 0
    for i in range(w):
        l = uL if i == 0 else (x >> (i - 1)) & 1
        cc = (x >> i) & 1
        h = uR if i == w - 1 else (x >> (i + 1)) & 1
        bit = e ^ (a & l) ^ (b & cc) ^ (c & h)
        if bit:
            out |= 1 << i
    return out


def output_code(x: int, w: int) -> int:
    return (x & 1) | (((x >> (w - 1)) & 1) << 1)


def output_word(a: int, b: int, c: int, e: int, w: int, x0: int,
                inputs: Sequence[Tuple[int, int]]) -> Tuple[int, ...]:
    outs = [output_code(x0, w)]
    x = x0
    for uL, uR in inputs:
        x = simulate_step(a, b, c, e, w, x, uL, uR)
        outs.append(output_code(x, w))
    return tuple(outs)


def behavioral_quotient_case(rule: int, w: int, T: int) -> Dict[str, object]:
    """Enumerate all states and all input words; compare quotient with coset kernel."""
    parts = affine_parts(rule)
    if parts is None:
        raise ValueError(f"rule {rule} is not affine")
    (a, b, c), e = parts
    alphabet = [(0, 0), (0, 1), (1, 0), (1, 1)]
    input_words = list(itertools.product(alphabet, repeat=T))
    signatures = {}
    for x in range(1 << w):
        signatures[x] = tuple(
            output_word(a, b, c, e, w, x, word) for word in input_words
        )
    classes = len(set(signatures.values()))
    obs = observability_rows(a, b, c, w, T)
    rank = gf2_rank(obs, w)
    pair_failures = []
    for x in range(1 << w):
        for xp in range(x + 1, 1 << w):
            same_signature = signatures[x] == signatures[xp]
            in_kernel = all(((row & (x ^ xp)).bit_count() & 1) == 0 for row in obs)
            if same_signature != in_kernel:
                pair_failures.append([x, xp])
    return {
        "classes": classes,
        "expected_classes": 1 << rank,
        "rank": rank,
        "pair_failures": pair_failures,
    }


# ---------------------------------------------------------------------------
# Temporal blocking tau
# ---------------------------------------------------------------------------

def block_observability_rows(a: int, b: int, c: int, w: int, tau: int, L: int) -> List[int]:
    """Observability rows of the tau-blocked transducer over output times 0..L-1.

    Built through the block system (A_tau = A^tau, block output map C_tau = stack
    of C A^r) and its block powers A_tau^j, not by reusing the 1-step row list.
    The last block is truncated if tau does not divide L.
    """
    if tau < 1 or L < 1:
        raise ValueError("tau>=1 and L>=1 required")
    A = matrix_A(a, b, c, w)
    powers = powers_of(A, max(tau, L))
    C_rows = output_rows(w)
    rows: List[int] = []
    j = 0
    while j * tau < L:
        start = j * tau
        block_len = min(tau, L - start)
        # block output matrix C_tau (state part): rows C_row A^r, r=0..block_len-1
        c_tau_rows = []
        for r in range(block_len):
            for cr in C_rows:
                c_tau_rows.append(row_mul_mask(cr, powers[r]))
        # blocked state X_j = A^{tau*j} X_0; row relative to X_0 is C_tau_row A^{tau*j}
        A_block_j = powers[tau * j]
        for br in c_tau_rows:
            rows.append(row_mul_mask(br, A_block_j))
        j += 1
    return rows


def boundary_columns(a: int, b: int, c: int, w: int) -> List[int]:
    """Columns of the boundary input matrix B: index 0 for u_L, 1 for u_R."""
    del b
    return [a << 0, c << (w - 1)]


def affine_constant_mask(e: int, w: int) -> int:
    return ((1 << w) - 1) if e else 0


def block_state_formula(a: int, b: int, c: int, e: int, w: int, tau: int,
                        X: int, inputs: Sequence[Tuple[int, int]]) -> int:
    """Matrix formula X' = A^tau X + sum_s A^{tau-1-s} B u_s + sum_r A^r k."""
    A = matrix_A(a, b, c, w)
    powers = powers_of(A, tau)
    B_cols = boundary_columns(a, b, c, w)
    k_mask = affine_constant_mask(e, w)
    Xn = mat_vec(powers[tau], X)
    for s, (uL, uR) in enumerate(inputs):
        if uL:
            Xn ^= mat_vec(powers[tau - 1 - s], B_cols[0])
        if uR:
            Xn ^= mat_vec(powers[tau - 1 - s], B_cols[1])
    for r in range(tau):
        Xn ^= mat_vec(powers[r], k_mask)
    return Xn


def block_outputs_formula(a: int, b: int, c: int, e: int, w: int, tau: int,
                          X: int, inputs: Sequence[Tuple[int, int]]) -> List[int]:
    """Matrix formula for the tau output codes of a block starting at state X."""
    A = matrix_A(a, b, c, w)
    powers = powers_of(A, tau)
    B_cols = boundary_columns(a, b, c, w)
    k_mask = affine_constant_mask(e, w)
    C_rows = output_rows(w)
    ys = []
    for r in range(tau):
        xr = mat_vec(powers[r], X)
        for s in range(r):
            uL, uR = inputs[s]
            if uL:
                xr ^= mat_vec(powers[r - 1 - s], B_cols[0])
            if uR:
                xr ^= mat_vec(powers[r - 1 - s], B_cols[1])
        for q in range(r):
            xr ^= mat_vec(powers[q], k_mask)
        y0 = (C_rows[0] & xr).bit_count() & 1
        y1 = (C_rows[1] & xr).bit_count() & 1
        ys.append(y0 | (y1 << 1))
    return ys


def direct_block(a: int, b: int, c: int, e: int, w: int, tau: int,
                 X: int, inputs: Sequence[Tuple[int, int]]) -> Tuple[int, List[int]]:
    x = X
    ys = []
    for s in range(tau):
        ys.append(output_code(x, w))
        uL, uR = inputs[s]
        x = simulate_step(a, b, c, e, w, x, uL, uR)
    return x, ys


# ---------------------------------------------------------------------------
# Compose -> minimize and compression
# ---------------------------------------------------------------------------

def compose_vs_minimize(a: int, b: int, c: int, w1: int, w2: int, T: int) -> Dict[str, object]:
    """Global minimized state bits vs product of locally minimized subblocks."""
    del b
    beta = beta_of(a, c, T)
    r1 = min(w1, beta)
    r2 = min(w2, beta)
    rg = min(w1 + w2, beta)
    local = r1 + r2
    compression = local - rg
    return {
        "w1": w1,
        "w2": w2,
        "w_global": w1 + w2,
        "T": T,
        "alpha": alpha_of(a, c),
        "beta": beta,
        "local_ranks": [r1, r2],
        "local_product_state_bits": local,
        "global_minimized_state_bits": rg,
        "global_minimized_state_count": 1 << rg,
        "local_product_state_count": 1 << local,
        "compression_bits": compression,
        "strict_compression": compression > 0,
        "no_compression": compression == 0,
        "boundary_beta_equals_w": beta == w1 + w2,
        "predicate_beta_less_than_w": beta < w1 + w2,
    }


# ---------------------------------------------------------------------------
# Dyadic schedule definitions and regime classification
# ---------------------------------------------------------------------------

def schedule_T(name: str, k: int) -> int:
    if name == "constant_T2":
        return 2
    if name == "constant_T0":
        return 0
    if name == "constant_T4":
        return 4
    if name == "log_k":
        return k
    if name == "linear_w":
        return 1 << k
    if name == "linear_half_w":
        return (1 << k) // 2
    raise ValueError(f"unknown schedule {name}")


def schedule_definition(name: str) -> str:
    defs = {
        "constant_T2": "T_k = 2 (constant; Theta(1))",
        "constant_T0": "T_k = 0 (constant; Theta(1))",
        "constant_T4": "T_k = 4 (constant; Theta(1))",
        "log_k": "T_k = k = log2(w_k) (Theta(log w_k))",
        "linear_w": "T_k = w_k = 2^k (Theta(w_k))",
        "linear_half_w": "T_k = w_k // 2 (Theta(w_k))",
    }
    return defs[name]


def rank_sequence(rule: int, schedule: str, k_max: int) -> List[Dict[str, int]]:
    parts = affine_parts(rule)
    if parts is None:
        raise ValueError(f"rule {rule} is not affine")
    (a, b, c), _ = parts
    del b
    out = []
    for k in range(k_max + 1):
        w = 1 << k
        T = schedule_T(schedule, k)
        r = formula_rank(a, 0, c, w, T)
        out.append({
            "k": k,
            "w": w,
            "T": T,
            "state_bits": r,
            "normalized_num": r,
            "normalized_den": w,
        })
    return out


def cost_record(a: int, b: int, c: int, w: int, T: int, tau: int = 1) -> Dict[str, int]:
    """Separated cost vector for a single-block realization (declared units)."""
    del b
    r = formula_rank(a, 0, c, w, T)
    q = 1 << r
    alphabet_bits = 2 * tau          # tau boundary input pairs, 2 bits each
    interface_out_bits = 2 * tau     # tau output pairs, 2 ports each
    table_entries = q * (1 << alphabet_bits)  # uncompressed Mealy table on tau-block words
    program_bits_table = table_entries * max(1, r)
    program_bits_local = 8 + w.bit_length() + tau.bit_length()
    clock_bits_explicit = 0 if tau == 1 else (tau - 1).bit_length()
    return {
        "q": q,
        "state_bits": r,
        "table_entries": table_entries,
        "program_bits_table": program_bits_table,
        "program_bits_local": program_bits_local,
        "interface_bits_per_step": 4,
        "interface_bits_per_block": 4 * tau,
        "clock_bits_explicit": clock_bits_explicit,
        "microsteps_per_block": tau,
        "tau": tau,
        "w": w,
        "T": T,
        "input_alphabet_bits_per_block": alphabet_bits,
        "output_ports_bits_per_block": interface_out_bits,
    }


# ---------------------------------------------------------------------------
# Scan routines used by run_all and tests
# ---------------------------------------------------------------------------

def scan_formula_rank() -> Dict[str, object]:
    rules = affine_rules()
    failures = []
    total = 0
    agreement_failures = []
    # exhaustive grid matching the coordinator baseline (w=1..10, T=0..8)
    for rule, (a, b, c), _ in rules:
        for w in range(1, 11):
            for T in range(0, 9):
                got = observability_rank_exact(a, b, c, w, T)
                exp = formula_rank(a, b, c, w, T)
                piece = coordinator_piecewise_rank(a, b, c, w, T)
                total += 1
                if got != exp:
                    failures.append({"rule": rule, "w": w, "T": T, "got": got, "expected": exp})
                if exp != piece:
                    agreement_failures.append(
                        {"rule": rule, "w": w, "T": T, "unified": exp, "piecewise": piece}
                    )
    coordinator_grid_total = total
    # extended sparse grid beyond the coordinator scan
    for rule, (a, b, c), _ in rules:
        for w in (12, 16, 20, 24, 32):
            for T in (0, 1, 2, 3, 5, 8, 12, 16):
                got = observability_rank_exact(a, b, c, w, T)
                exp = formula_rank(a, b, c, w, T)
                total += 1
                if got != exp:
                    failures.append({"rule": rule, "w": w, "T": T, "got": got, "expected": exp})
    return {
        "total_checks": total,
        "coordinator_grid_checks": coordinator_grid_total,
        "failures": failures,
        "coordinator_piecewise_agreement_failures": agreement_failures,
        "rules_checked": len(rules),
    }


def scan_behavioral_quotient() -> Dict[str, object]:
    rules = affine_rules()
    failures = []
    total = 0
    cases = []
    for rule, _, _ in rules:
        for w in (1, 2, 3):
            for T in (0, 1, 2, 3):
                res = behavioral_quotient_case(rule, w, T)
                total += 1
                if res["classes"] != res["expected_classes"] or res["pair_failures"]:
                    failures.append({"rule": rule, "w": w, "T": T, **res})
                if rule in (90, 102, 204) and w in (1, 2):
                    cases.append({"rule": rule, "w": w, "T": T, **res})
        for w in (4,):
            for T in (0, 1, 2):
                res = behavioral_quotient_case(rule, w, T)
                total += 1
                if res["classes"] != res["expected_classes"] or res["pair_failures"]:
                    failures.append({"rule": rule, "w": w, "T": T, **res})
    return {"total_checks": total, "failures": failures, "sample_cases": cases}


def scan_temporal_blocking() -> Dict[str, object]:
    rules = affine_rules()
    rank_failures = []
    span_failures = []
    rank_checks = 0
    span_checks = 0
    widths = (1, 2, 3, 4, 6, 8)
    taus = (1, 2, 3, 4)
    for rule, (a, b, c), _ in rules:
        for w in widths:
            for tau in taus:
                L_values = sorted(
                    {1, 2, 3, tau, 2 * tau, 3 * tau, tau + 1}
                )
                for L in L_values:
                    if L > 10:
                        continue
                    blocked_rows = block_observability_rows(a, b, c, w, tau, L)
                    orig_rows = observability_rows(a, b, c, w, L - 1)
                    rb = gf2_rank(blocked_rows, w)
                    ro = gf2_rank(orig_rows, w)
                    exp = formula_rank(a, 0, c, w, L - 1)
                    rank_checks += 1
                    if not (rb == ro == exp):
                        rank_failures.append(
                            {"rule": rule, "w": w, "tau": tau, "L": L,
                             "blocked_rank": rb, "original_rank": ro, "formula": exp}
                        )
                    span_checks += 1
                    union_rank = gf2_rank(list(blocked_rows) + list(orig_rows), w)
                    if union_rank != ro or not set(blocked_rows).issubset(set(orig_rows)):
                        span_failures.append(
                            {"rule": rule, "w": w, "tau": tau, "L": L,
                             "union_rank": union_rank, "original_rank": ro}
                        )
    # full block-system simulation validation
    sim_checks = 0
    sim_failures = []
    for rule, (a, b, c), e in rules:
        for w in (1, 2):
            for tau in (2, 3):
                for X in range(1 << w):
                    for inputs in itertools.product(
                        [(0, 0), (0, 1), (1, 0), (1, 1)], repeat=tau
                    ):
                        x_direct, y_direct = direct_block(a, b, c, e, w, tau, X, inputs)
                        x_formula = block_state_formula(a, b, c, e, w, tau, X, inputs)
                        y_formula = block_outputs_formula(a, b, c, e, w, tau, X, inputs)
                        sim_checks += 1
                        if x_direct != x_formula or y_direct != y_formula:
                            sim_failures.append(
                                {"rule": rule, "w": w, "tau": tau, "X": X,
                                 "inputs": [list(u) for u in inputs]}
                            )
    # explicit dropped-intrablock-output counterexample
    a, b, c = 0, 1, 1  # Rule 102 (alpha=1)
    w, tau, L = 4, 2, 4
    A = matrix_A(a, b, c, w)
    powers = powers_of(A, L)
    C_rows = output_rows(w)
    full_rows = block_observability_rows(a, b, c, w, tau, L)
    boundary_only_rows = []
    for j in range((L + tau - 1) // tau):
        A_block_j = powers[tau * j]
        for cr in C_rows:
            boundary_only_rows.append(row_mul_mask(cr, A_block_j))
    dropped = {
        "rule": 102,
        "w": w,
        "tau": tau,
        "L": L,
        "full_output_rank": gf2_rank(full_rows, w),
        "block_boundary_only_rank": gf2_rank(boundary_only_rows, w),
        "full_output_state_bits": formula_rank(a, b, c, w, L - 1),
        "block_boundary_only_state_bits": gf2_rank(boundary_only_rows, w),
    }
    return {
        "rank_checks": rank_checks,
        "rank_failures": rank_failures,
        "span_checks": span_checks,
        "span_failures": span_failures,
        "block_simulation_checks": sim_checks,
        "block_simulation_failures": sim_failures,
        "dropped_intrablock_output_witness": dropped,
    }


def scan_compression() -> Dict[str, object]:
    rules = affine_rules()
    failures = []
    total = 0
    for rule, (a, b, c), _ in rules:
        for w1 in range(1, 7):
            for w2 in range(1, 7):
                for T in range(0, 5):
                    direct_local = (
                        observability_rank_exact(a, b, c, w1, T)
                        + observability_rank_exact(a, b, c, w2, T)
                    )
                    direct_global = observability_rank_exact(a, b, c, w1 + w2, T)
                    rec = compose_vs_minimize(a, b, c, w1, w2, T)
                    total += 1
                    ok = (
                        rec["local_product_state_bits"] == direct_local
                        and rec["global_minimized_state_bits"] == direct_global
                        and rec["compression_bits"] == direct_local - direct_global
                        and rec["strict_compression"]
                        == (rec["beta"] < w1 + w2)
                        and rec["no_compression"] == (rec["beta"] >= w1 + w2)
                        and rec["boundary_beta_equals_w"] == (rec["beta"] == w1 + w2)
                    )
                    if not ok:
                        failures.append(
                            {"rule": rule, "w1": w1, "w2": w2, "T": T,
                             "direct_local": direct_local, "direct_global": direct_global,
                             "record": rec}
                        )
    dyadic_tables = {}
    for sched in ("constant_T2", "log_k", "linear_w"):
        rows = []
        for alpha, rep_rule in ((0, 204), (1, 102), (2, 90)):
            parts = affine_parts(rep_rule)
            (a, b, c), _ = parts
            for k in range(1, 11):
                w = 1 << k
                T = schedule_T(sched, k)
                rec = compose_vs_minimize(a, b, c, w // 2, w // 2, T)
                rows.append({
                    "alpha": alpha,
                    "rule": rep_rule,
                    "k": k,
                    "w": w,
                    "T": T,
                    "beta": rec["beta"],
                    "local_product_state_bits": rec["local_product_state_bits"],
                    "global_minimized_state_bits": rec["global_minimized_state_bits"],
                    "compression_bits": rec["compression_bits"],
                    "strict_compression": rec["strict_compression"],
                    "no_compression": rec["no_compression"],
                    "boundary_beta_equals_w": rec["boundary_beta_equals_w"],
                })
        dyadic_tables[sched] = rows
    strict = compose_vs_minimize(1, 0, 1, 4, 4, 1)   # Rule 90, T=1
    strict_t0 = compose_vs_minimize(0, 1, 1, 2, 2, 0)  # Rule 102, T=0
    no_comp = compose_vs_minimize(1, 0, 1, 2, 2, 2)  # Rule 90, T=2
    boundary = compose_vs_minimize(1, 0, 1, 4, 4, 3)  # Rule 90, beta=8=w
    return {
        "checks": total,
        "failures": failures,
        "strict_witness": strict,
        "strict_witness_T0": strict_t0,
        "no_compression_witness": no_comp,
        "boundary_beta_equals_w_witness": boundary,
        "dyadic_tables": dyadic_tables,
    }


def own_horizon_product(schedule: str, rule: int, k: int) -> Dict[str, object]:
    parts = affine_parts(rule)
    (a, b, c), _ = parts
    beta_k = beta_of(a, c, schedule_T(schedule, k))
    beta_prev = beta_of(a, c, schedule_T(schedule, k - 1))
    child_own_rank = formula_rank(a, b, c, 1 << (k - 1), schedule_T(schedule, k - 1))
    child_same_rank = formula_rank(a, b, c, 1 << (k - 1), schedule_T(schedule, k))
    global_rank = formula_rank(a, b, c, 1 << k, schedule_T(schedule, k))
    own_product = 2 * child_own_rank
    same_product = 2 * child_same_rank
    return {
        "schedule": schedule,
        "rule": rule,
        "k": k,
        "w": 1 << k,
        "T_prev": schedule_T(schedule, k - 1),
        "T": schedule_T(schedule, k),
        "beta_prev": beta_prev,
        "beta": beta_k,
        "child_own_horizon_state_bits": child_own_rank,
        "own_horizon_product_state_bits": own_product,
        "same_horizon_product_state_bits": same_product,
        "global_minimized_state_bits": global_rank,
        "own_horizon_product_sufficient": own_product >= global_rank,
        "same_horizon_product_sufficient": same_product >= global_rank,
        "own_horizon_compression": own_product - global_rank,
        "same_horizon_compression": same_product - global_rank,
    }


def scan_own_horizon_products() -> Dict[str, object]:
    tables = {}
    for sched in ("constant_T2", "constant_T0", "constant_T4", "log_k", "linear_w", "linear_half_w"):
        rows = []
        for alpha, rep_rule in ((0, 204), (1, 102), (2, 90)):
            for k in range(1, 11):
                rows.append({"alpha": alpha, **own_horizon_product(sched, rep_rule, k)})
        tables[sched] = rows
    # sharpness witness: fast horizon jump breaks reuse of own-horizon quotients
    a, b, c = 1, 0, 1  # Rule 90, alpha=2
    w_prev, w = 4, 8
    T_prev, T = 0, 2
    own_child = formula_rank(a, b, c, w_prev, T_prev)
    same_child = formula_rank(a, b, c, w_prev, T)
    global_rank = formula_rank(a, b, c, w, T)
    failure = {
        "rule": 90,
        "alpha": 2,
        "w_prev": w_prev,
        "w": w,
        "T_prev": T_prev,
        "T": T,
        "child_own_horizon_state_bits": own_child,
        "own_horizon_product_state_bits": 2 * own_child,
        "child_same_horizon_state_bits": same_child,
        "same_horizon_product_state_bits": 2 * same_child,
        "global_minimized_state_bits": global_rank,
        "own_horizon_product_sufficient": 2 * own_child >= global_rank,
    }
    return {
        "tables": tables,
        "safe_condition": "own-horizon product >= global whenever 2*r(w/2,T_prev) >= r(w,T); for saturated ranks this is alpha*(T - 2*T_prev) <= 2",
        "fast_jump_failure_witness": failure,
    }


def scan_regimes() -> Dict[str, object]:
    rules = affine_rules()
    by_alpha: Dict[str, List[int]] = {"0": [], "1": [], "2": []}
    for rule, (a, _b, c), _e in rules:
        by_alpha[str(alpha_of(a, c))].append(rule)
    reps = {0: 204, 1: 102, 2: 90}
    schedules = {}
    for sched in ("constant_T0", "constant_T2", "constant_T4", "log_k", "linear_w", "linear_half_w"):
        sched_data = {"definition": schedule_definition(sched), "rank_sequences": {}, "cost_tables": {}}
        for alpha, rep_rule in reps.items():
            seq = rank_sequence(rep_rule, sched, 10)
            sched_data["rank_sequences"][str(alpha)] = seq
            parts = affine_parts(rep_rule)
            (a, b, c), _ = parts
            costs = []
            for row in seq:
                if row["k"] > 6:
                    break
                costs.append({
                    "k": row["k"],
                    "w": row["w"],
                    "T": row["T"],
                    **cost_record(a, b, c, row["w"], row["T"], tau=1),
                    "normalized_num": row["state_bits"],
                    "normalized_den": row["w"],
                })
            sched_data["cost_tables"][str(alpha)] = costs
        schedules[sched] = sched_data
    # verify every affine rule has the same sequence within its alpha class
    agreement_failures = []
    for sched in schedules:
        for alpha, rep_rule in reps.items():
            rep_seq = [x["state_bits"] for x in schedules[sched]["rank_sequences"][str(alpha)]]
            for rule in by_alpha[str(alpha)]:
                got = [x["state_bits"] for x in rank_sequence(rule, sched, 10)]
                if got != rep_seq:
                    agreement_failures.append({"schedule": sched, "alpha": alpha, "rule": rule})
    return {
        "schedule_definitions": {k: v["definition"] for k, v in schedules.items()},
        "rules_by_alpha": by_alpha,
        "alpha_representatives": solve_reps(reps),
        "rank_sequence_agreement_failures": agreement_failures,
        "schedules": schedules,
    }


def solve_reps(reps: Dict[int, int]) -> Dict[str, int]:
    return {str(k): v for k, v in reps.items()}


def blocking_cost_table() -> List[Dict[str, int]]:
    """Rule 90, w=8, aligned window L=8 (T=7), tau in {1,2,4,8}."""
    a, b, c = 1, 0, 1
    w, T = 8, 7
    rows = []
    for tau in (1, 2, 4, 8):
        rec = cost_record(a, b, c, w, T, tau=tau)
        rec["rank"] = formula_rank(a, b, c, w, T)
        rec["block_count"] = (T + 1) // tau
        rows.append(rec)
    return rows


def refutation_witnesses() -> List[Dict[str, object]]:
    refs = []
    # R1: state bits grow linearly under fixed T -> false
    a, b, c = 1, 0, 1  # Rule 90
    fixedT = 1
    seq = [{"w": w, "T": fixedT, "state_bits": formula_rank(a, b, c, w, fixedT)}
           for w in (4, 8, 16, 32, 64)]
    refs.append({
        "id": "R1",
        "statement": "Persistent state bits grow linearly in width under a fixed horizon T.",
        "status": "refuted",
        "reason": "For every affine rule r(w,T)=min(w,alpha*T+2)<=alpha*T+2, independent of w once w>alpha*T+2; normalized r(w,T)/w -> 0.",
        "witness": {"rule": 90, "alpha": 2, "T": fixedT, "sequence": seq},
    })
    # R2: rapid state-count growth implies superlinear state bits -> false
    lin = []
    for k in range(1, 7):
        w = 1 << k
        r = formula_rank(a, b, c, w, w)
        lin.append({"k": k, "w": w, "T": w, "state_bits": r,
                    "state_count": 1 << r, "state_bits_equal_width": r == w})
    refs.append({
        "id": "R2",
        "statement": "H4 rapid state-count growth implies superlinear (in boundary width) persistent state bits.",
        "status": "refuted",
        "reason": "State bits are exactly log2(state count) and r(w,T)<=w for all affine rules and all T; state count 2^w is exponential while state bits w are linear in width.",
        "witness": {"rule": 90, "alpha": 2, "schedule": "T_k=w_k=2^k", "sequence": lin},
    })
    # R3: minimization strictly reduces every nontrivial block -> false
    w1_seq = [{"w": 1, "T": T, "state_bits": formula_rank(a, b, c, 1, T),
               "states": 1 << formula_rank(a, b, c, 1, T)} for T in (0, 1, 2, 4, 8)]
    w2_seq = [{"w": 2, "T": T, "state_bits": formula_rank(a, b, c, 2, T),
               "states": 1 << formula_rank(a, b, c, 2, T)} for T in (0, 1, 2, 4, 8)]
    refs.append({
        "id": "R3",
        "statement": "Behavioral minimization strictly reduces the state set of every nontrivial block (width >= 2).",
        "status": "refuted",
        "reason": "A block of width w is reduced iff w > alpha*T+2; width 1 is never reduced (r=1=w), width 2 is never reduced (r=2=w), and at T=0 width 2 has beta=2=w.",
        "witness": {"rule": 90, "width_1_never_reduced": w1_seq, "width_2_never_reduced": w2_seq},
    })
    # R4: temporal blocking changes persistent state bits -> false
    block_state = []
    for tau in (1, 2, 4, 8):
        block_state.append({
            "tau": tau,
            "L": 8,
            "block_count": 8 // tau,
            "state_bits": formula_rank(0, 1, 1, 8, 7),
        })
    refs.append({
        "id": "R4",
        "statement": "Full-output temporal blocking tau>1 changes the minimal persistent state count or horizon-observability rank.",
        "status": "refuted",
        "reason": "For aligned/truncated full-output blocking the blocked row span equals span{C A^t: t=0..T}, so the rank is unchanged; only interface/block alphabet/table/clock costs change.",
        "witness": {"rule": 102, "w": 8, "T": 7, "records": block_state},
    })
    # R5: log horizon gives logarithmic state count -> false (state count is polynomial in w)
    log_seq = []
    for k in range(4, 11):
        w = 1 << k
        T = k
        r = formula_rank(a, b, c, w, T)  # rule 90 alpha=2, beta=2k+2
        log_seq.append({"k": k, "w": w, "T": T, "state_bits": r, "state_count": 1 << r,
                        "state_count_over_w_squared": (1 << r) // (w * w)})
    refs.append({
        "id": "R5",
        "statement": "H2 logarithmic state bits imply logarithmic minimal state count.",
        "status": "refuted",
        "reason": "For alpha=2, T_k=k and k>=4: r_k=2k+2, so state count 2^{2k+2}=4*w_k^2 is polynomial (quadratic) in width, not logarithmic; for alpha=1 it is 4*w_k.",
        "witness": {"rule": 90, "alpha": 2, "schedule": "T_k=k", "sequence": log_seq},
    })
    return refs


def run_all() -> Dict[str, object]:
    formula_scan = scan_formula_rank()
    quotient_scan = scan_behavioral_quotient()
    blocking_scan = scan_temporal_blocking()
    compression_scan = scan_compression()
    own_horizon_scan = scan_own_horizon_products()
    regimes = scan_regimes()
    refs = refutation_witnesses()
    cost_rows = blocking_cost_table()
    return {
        "model": {
            "convention": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1; affine (a,b,c,e); w>=1; state GF(2)^w; boundary inputs (u_L,u_R); outputs (x_0,x_{w-1}); initial set all rows; horizon observations 0..T",
            "arithmetic": "exact GF(2) and integer; no numerical SVD",
            "lane": "round9-renorm-horizon",
        },
        "parameters": {
            "formula_grid_exhaustive": {"rules": 16, "w": "1..10", "T": "0..8"},
            "formula_grid_extended": {"w": [12, 16, 20, 24, 32], "T": [0, 1, 2, 3, 5, 8, 12, 16]},
            "behavioral_quotient": {"w": [1, 2, 3], "T": [0, 1, 2, 3], "extra_w4_T": [0, 1, 2]},
            "temporal_blocking": {"widths": [1, 2, 3, 4, 6, 8], "taus": [1, 2, 3, 4], "L_rule": "1,2,3,tau,2*tau,3*tau,tau+1 clipped to <=10"},
            "compression": {"w1_w2": "1..6", "T": "0..4", "dyadic_k": "1..10"},
            "cost_tables_k": "0..6",
            "blocking_cost_example": {"rule": 90, "w": 8, "T": 7, "taus": [1, 2, 4, 8]},
        },
        "formula_rank_scan": formula_scan,
        "behavioral_quotient_scan": quotient_scan,
        "temporal_blocking_scan": blocking_scan,
        "compression_scan": compression_scan,
        "own_horizon_product_scan": own_horizon_scan,
        "regimes": regimes,
        "blocking_cost_table": cost_rows,
        "refutations": refs,
        "coordinator_baseline": {
            "lane": "experiments/round9_coord_horizon",
            "grid_reproduced_checks": formula_scan["coordinator_grid_checks"],
            "grid_failures": formula_scan["failures"],
            "piecewise_agreement_failures": formula_scan["coordinator_piecewise_agreement_failures"],
            "verified": (
                not formula_scan["failures"]
                and not formula_scan["coordinator_piecewise_agreement_failures"]
            ),
            "extensions": [
                "unified formula r(w,T)=min(w,(a+c)T+2)",
                "exact temporal-blocking rank invariance theorem and dropped-output counterexample",
                "exact compression iff beta<w criterion and dyadic schedule tables",
                "separated cost vector (state bits/state count/table entries/program bits/interface/clock)",
                "named H1-H4 classification and five explicit refutations",
            ],
        },
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_all(), indent=2, sort_keys=True))
