"""Independent adversarial replication of the Round-9 additive finite-horizon
boundary-transducer rank theorem and its declared corollaries.

Owned by lane `round9-renorm-adv`.  No code is imported from the target lanes:
microscopic dynamics come from the 8-bit rule table, GF(2) rank from a bitmask
XOR basis, behavioural equivalence from exhaustive output-trace enumeration
over all rows and all boundary input words, and compose/minimize plus temporal
blocking from explicit operator powers.

Declared model (target convention, re-implemented here):
  f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1
  open block of width w >= 1, state x_t in GF(2)^w (bit i = cell i),
  boundary input u_t = (u_L, u_R) with x_{t,-1} = u_L and x_{t,w} = u_R,
  current-edge output y_t = (x_{t,0}, x_{t,w-1}) (one effective bit at w = 1),
  all rows initial, horizon T observes y_0..y_T under input words of length T.
All arithmetic is exact GF(2) / integer.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[2]
TARGET_LANES = (
    "round9_coord_horizon",
    "round9_renorm_additive",
    "round9_renorm_horizon",
    "round9_renorm_compose",
)
INPUT_ALPHABET = 4  # open-port boundary symbols (u_L, u_R) in {0,1}^2


# ---------------------------------------------------------------- rule tables

def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def affine_form(rule: int) -> Optional[Tuple[int, int, int, int]]:
    """Return (a, b, c, e) with f(l, c, h) = e ^ (a & l) ^ (b & c) ^ (c & h),
    or None if the rule table is not affine over GF(2)."""
    e = rule_bit(rule, 0, 0, 0)
    a = rule_bit(rule, 1, 0, 0) ^ e
    b = rule_bit(rule, 0, 1, 0) ^ e
    c = rule_bit(rule, 0, 0, 1) ^ e
    for l in (0, 1):
        for m in (0, 1):
            for h in (0, 1):
                if rule_bit(rule, l, m, h) != (e ^ (a & l) ^ (b & m) ^ (c & h)):
                    return None
    return (a, b, c, e)


def affine_rules() -> List[Tuple[int, Tuple[int, int, int, int]]]:
    out = []
    for rule in range(256):
        form = affine_form(rule)
        if form is not None:
            out.append((rule, form))
    return out


def alpha_of(a: int, c: int) -> int:
    """Coupling count alpha = a + c as an ordinary integer in {0, 1, 2}."""
    return a + c


def class_of(alpha: int) -> str:
    return ("independent_cells", "one_sided", "two_sided")[alpha]


def affine_partition() -> Dict[str, object]:
    classes: Dict[str, List[int]] = {}
    for rule, (a, _b, c, _e) in affine_rules():
        classes.setdefault(class_of(alpha_of(a, c)), []).append(rule)
    return {
        "count": len(affine_rules()),
        "rules_by_class": {k: sorted(v) for k, v in sorted(classes.items())},
        "class_counts": {k: len(v) for k, v in sorted(classes.items())},
    }


# ------------------------------------------------------- microscopic dynamics

def step_row(
    rule: int,
    bits: int,
    w: int,
    u_left: int = 0,
    u_right: int = 0,
    boundary: str = "open",
) -> int:
    """One microscopic step on a width-w row held as a bitmask (bit i = cell i).

    boundary:
      "open"             ghost cells carry the declared boundary inputs
      "open_fixed_zero"  ghost cells are pinned to zero (no input stream)
      "ring"             x_{t,-1}=x_{t,w-1}, x_{t,w}=x_{t,0}
      "reflecting"       x_{t,-1}=x_{t,0}, x_{t,w}=x_{t,w-1}
    """
    out = 0
    for i in range(w):
        center = (bits >> i) & 1
        if boundary == "open":
            left = u_left if i == 0 else (bits >> (i - 1)) & 1
            right = u_right if i == w - 1 else (bits >> (i + 1)) & 1
        elif boundary == "open_fixed_zero":
            left = 0 if i == 0 else (bits >> (i - 1)) & 1
            right = 0 if i == w - 1 else (bits >> (i + 1)) & 1
        elif boundary == "ring":
            left = (bits >> ((i - 1) % w)) & 1
            right = (bits >> ((i + 1) % w)) & 1
        elif boundary == "reflecting":
            left = (bits >> (0 if i == 0 else i - 1)) & 1
            right = (bits >> (w - 1 if i == w - 1 else i + 1)) & 1
        else:
            raise ValueError(f"unknown boundary {boundary!r}")
        out |= rule_bit(rule, left, center, right) << i
    return out


def clamp(bits: int, w: int) -> int:
    """Pin the two boundary state coordinates to zero (clamped Dirichlet).
    At w = 1 the single cell is both boundary coordinates, so it is pinned to
    zero as well."""
    if w == 1:
        return 0
    mask = ((1 << w) - 1) ^ (1 << 0) ^ (1 << (w - 1))
    return bits & mask


def difference_operator(
    rule: int,
    w: int,
    boundary: str = "open",
    clamped: bool = False,
) -> List[int]:
    """Row-bitmask matrix of the linear difference map d_{t+1} = A d_t.

    Derived by simulating the rule table with zero boundary inputs:
    A e_j = F_R(e_j) ^ F_R(0).  Row i of the returned list is row i of A, so
    that row_times_matrix(v, A, w) is the row vector v^T A.
    """
    base = step_row(rule, 0, w, 0, 0, boundary)
    cols = []
    for j in range(w):
        cols.append(step_row(rule, 1 << j, w, 0, 0, boundary) ^ base)
    rows = [0] * w
    for i in range(w):
        row = 0
        for j in range(w):
            if (cols[j] >> i) & 1:
                row |= 1 << j
        rows[i] = row
    if clamped:
        rows[0] = 0
        rows[w - 1] = 0
    return rows


def parity(x: int) -> int:
    return bin(x).count("1") & 1


def row_times_matrix(v: int, rows: Sequence[int], w: int) -> int:
    out = 0
    for i in range(w):
        if (v >> i) & 1:
            out ^= rows[i]
    return out


def matrix_times_col(rows: Sequence[int], v: int, w: int) -> int:
    out = 0
    for i in range(w):
        if parity(rows[i] & v):
            out |= 1 << i
    return out


def verify_difference_lemma(rule: int, w: int, boundary: str = "open") -> int:
    """Check F_R(x,u) ^ F_R(x',u) = A (x ^ x') for every pair of rows and every
    boundary symbol: the input feedthrough and affine constant cancel in state
    differences (target Lemma 1), tested directly on the rule table.

    Returns the number of checked (x, x', u) triples that failed.
    """
    A = difference_operator(rule, w, boundary)
    failures = 0
    rows = range(1 << w)
    inputs = [(0, 0)] if boundary == "open_fixed_zero" else [
        (s & 1, (s >> 1) & 1) for s in range(INPUT_ALPHABET)
    ]
    for u_l, u_r in inputs:
        images = [step_row(rule, x, w, u_l, u_r, boundary) for x in rows]
        if boundary == "ring" or boundary == "reflecting":
            images = [step_row(rule, x, w, 0, 0, boundary) for x in rows]
        for x in rows:
            for y in rows:
                if (images[x] ^ images[y]) != matrix_times_col(A, x ^ y, w):
                    failures += 1
    return failures


def verify_difference_lemma_clamped(rule: int, w: int) -> int:
    """Same check for the clamped-Dirichlet model (open update, then pin the
    two boundary state coordinates to zero)."""
    A = difference_operator(rule, w, "open", clamped=True)
    failures = 0
    rows = range(1 << w)
    for s in range(INPUT_ALPHABET):
        u_l, u_r = s & 1, (s >> 1) & 1
        images = [clamp(step_row(rule, x, w, u_l, u_r, "open"), w) for x in rows]
        for x in rows:
            for y in rows:
                if (images[x] ^ images[y]) != matrix_times_col(A, x ^ y, w):
                    failures += 1
    return failures


# ------------------------------------------------------------------ GF(2) rank

def gf2_rank(rows: Sequence[int]) -> int:
    """Exact rank of a list of bitmask rows over GF(2) via an XOR basis kept in
    descending leading-bit order."""
    basis: List[int] = []
    for row in rows:
        cur = row
        for b in basis:
            cur = min(cur, cur ^ b)
        if cur:
            basis.append(cur)
            basis.sort(reverse=True)
    return len(basis)


def span_equal(rows_a: Sequence[int], rows_b: Sequence[int]) -> bool:
    ra, rb = gf2_rank(rows_a), gf2_rank(rows_b)
    rab = gf2_rank(list(rows_a) + list(rows_b))
    return rab == ra == rb


# --------------------------------------------------------- observation readout

def output_rows(w: int, output: str = "current_pair") -> List[int]:
    """Row bitmasks of the declared readout map C."""
    if output == "current_pair":
        return sorted({1 << 0, 1 << (w - 1)})
    if output == "left_only":
        return [1]
    if output == "next_edge":
        return sorted({1 << 0, 1 << (w - 1)})
    if output == "full_state":
        return [1 << i for i in range(w)]
    raise ValueError(f"unknown output convention {output!r}")


def observation_rows(
    rule: int,
    w: int,
    T: int,
    boundary: str = "open",
    output: str = "current_pair",
    clamped: bool = False,
) -> List[int]:
    """Stacked state-dependent observation rows C A^t for the observed times.

    current_pair / left_only / full_state observe y_t = C x_t for t = 0..T;
    next_edge observes y_t = C x_{t+1} for t = 0..T, i.e. rows C A^1..C A^{T+1}.
    """
    if w < 1 or T < 0:
        raise ValueError("w >= 1 and T >= 0 required")
    A = difference_operator(rule, w, boundary, clamped)
    first, last = (1, T + 1) if output == "next_edge" else (0, T)
    collected: List[int] = []
    cur = output_rows(w, output)
    for t in range(last + 1):
        if t >= first:
            collected.extend(cur)
        if t < last:
            cur = [row_times_matrix(v, A, w) for v in cur]
    return collected


def observability_rank(
    rule: int,
    w: int,
    T: int,
    boundary: str = "open",
    output: str = "current_pair",
    clamped: bool = False,
) -> int:
    return gf2_rank(observation_rows(rule, w, T, boundary, output, clamped))


def predicted_rank(alpha: int, w: int, T: int) -> int:
    """Target Theorem 1 in unified form: r(w,T) = min(w, alpha*T + 2)."""
    return min(w, alpha * T + 2)


def predicted_rank_piecewise(a: int, _b: int, c: int, w: int, T: int) -> int:
    """Target Theorem 1 in the declared piecewise form (w = 1 handled apart)."""
    if a == 0 and c == 0:
        return 1 if w == 1 else min(w, 2)
    if a != c:
        return min(w, T + 2)
    return min(w, 2 * T + 2)


# ------------------------------------------- exhaustive behavioural quotient

def input_words(length: int) -> List[Tuple[int, ...]]:
    words: List[Tuple[int, ...]] = [()]
    for _ in range(length):
        words = [word + (s,) for word in words for s in range(INPUT_ALPHABET)]
    return words


def output_read(bits: int, w: int, output: str) -> Tuple[int, ...]:
    if output in ("current_pair", "next_edge"):
        return ((bits >> 0) & 1, (bits >> (w - 1)) & 1)
    if output == "left_only":
        return ((bits >> 0) & 1,)
    if output == "full_state":
        return tuple((bits >> i) & 1 for i in range(w))
    raise ValueError(f"unknown output convention {output!r}")


def output_trace(
    rule: int,
    w: int,
    x0: int,
    word: Sequence[int],
    output: str = "current_pair",
    boundary: str = "open",
    clamped: bool = False,
) -> Tuple[Tuple[int, ...], ...]:
    """Exact output sequence from initial row x0 under a boundary input word.

    For the current-edge conventions the trace is y_0..y_L with L = len(word);
    for "next_edge" each step is read after the update, so the trace holds one
    reading per symbol of the word.
    """
    x = x0
    trace: List[Tuple[int, ...]] = []
    if output != "next_edge":
        trace.append(output_read(x, w, output))
    for s in word:
        x = step_row(rule, x, w, s & 1, (s >> 1) & 1, boundary)
        if clamped:
            x = clamp(x, w)
        trace.append(output_read(x, w, output))
    return tuple(trace)


def behavioral_quotient(
    rule: int,
    w: int,
    T: int,
    output: str = "current_pair",
    boundary: str = "open",
    clamped: bool = False,
    alphabet: int = INPUT_ALPHABET,
) -> Dict[str, object]:
    """Exhaustive Mealy / Myhill-Nerode horizon-T quotient on all 2^w rows.

    Two rows are equivalent iff every boundary input word produces the same
    output trace y_0..y_T.  No linear algebra is used here: the partition is
    computed from the raw rule table.
    """
    word_length = T + 1 if output == "next_edge" else T
    words = input_words(word_length) if alphabet == INPUT_ALPHABET else [()]
    signatures: Dict[Tuple, List[int]] = {}
    for x0 in range(1 << w):
        sig = tuple(
            output_trace(rule, w, x0, word, output, boundary, clamped)
            for word in words
        )
        signatures.setdefault(sig, []).append(x0)
    classes = sorted(sorted(members) for members in signatures.values())
    return {
        "num_classes": len(classes),
        "classes": classes,
        "signatures": signatures,
    }


def kernel_quotient(
    rule: int,
    w: int,
    T: int,
    output: str = "current_pair",
    boundary: str = "open",
    clamped: bool = False,
) -> Dict[str, object]:
    """The same partition computed by the linear coset route: x ~ x' iff every
    stacked observation row annihilates x ^ x'."""
    rows = observation_rows(rule, w, T, boundary, output, clamped)
    signatures: Dict[Tuple[int, ...], List[int]] = {}
    for x in range(1 << w):
        sig = tuple(parity(row & x) for row in rows)
        signatures.setdefault(sig, []).append(x)
    classes = sorted(sorted(members) for members in signatures.values())
    return {"num_classes": len(classes), "classes": classes, "num_rows": len(rows)}


def reachable_rows(
    rule: int,
    w: int,
    initial: int = 0,
    steps: int = 1,
    boundary: str = "open",
) -> List[int]:
    """Rows reachable from a single background row under all input words."""
    frontier = {initial}
    seen = {initial}
    for _ in range(steps):
        nxt = set()
        for x in frontier:
            for s in range(INPUT_ALPHABET):
                y = step_row(rule, x, w, s & 1, (s >> 1) & 1, boundary)
                if y not in seen:
                    seen.add(y)
                    nxt.add(y)
        frontier = nxt
    return sorted(seen)


# ----------------------------------------------------- compose -> minimize

def compose_minimize(rule: int, w1: int, w2: int, T: int) -> Dict[str, object]:
    """Product of the two locally minimized horizon-T quotients vs the globally
    minimized composite block (width w1 + w2), computed from exact ranks."""
    a, _b, c, _e = affine_form(rule)
    alpha = alpha_of(a, c)
    r1 = observability_rank(rule, w1, T)
    r2 = observability_rank(rule, w2, T)
    r_global = observability_rank(rule, w1 + w2, T)
    q1, q2, q_global = 1 << r1, 1 << r2, 1 << r_global
    beta = alpha * T + 2
    return {
        "rule": rule,
        "alpha": alpha,
        "w1": w1,
        "w2": w2,
        "T": T,
        "beta": beta,
        "local_ranks": [r1, r2],
        "local_state_bits": r1 + r2,
        "global_state_bits": r_global,
        "local_product_states": q1 * q2,
        "global_states": q_global,
        "compression_bits": r1 + r2 - r_global,
        "strict_compression": bool(q1 * q2 > q_global),
        "predicate_beta_less_than_w": bool(beta < w1 + w2),
        "predicate_beta_equals_w": bool(beta == w1 + w2),
        "submultiplicative": bool(q_global <= q1 * q2),
        "global_matches_theorem": bool(r_global == predicted_rank(alpha, w1 + w2, T)),
    }


def product_realization_check(rule: int, w1: int, w2: int, T: int) -> Dict[str, object]:
    """Structural compose->minimize check on small widths, without ranks.

    Replays the exhaustive horizon-T quotient of the composite block against the
    pair of local quotient classes of its two half-blocks.  Replacement
    invariance holds iff the composite trace signature is a function of the
    local class pair; submultiplicativity and strict compression then follow
    from exact class counts.
    """
    left = behavioral_quotient(rule, w1, T)
    right = behavioral_quotient(rule, w2, T)
    whole = behavioral_quotient(rule, w1 + w2, T)
    class_left = {}
    for idx, members in enumerate(left["classes"]):
        for x in members:
            class_left[x] = idx
    class_right = {}
    for idx, members in enumerate(right["classes"]):
        for x in members:
            class_right[x] = idx
    class_whole = {}
    for idx, members in enumerate(whole["classes"]):
        for x in members:
            class_whole[x] = idx
    pair_to_whole: Dict[Tuple[int, int], set] = {}
    for x in range(1 << (w1 + w2)):
        x_left = x & ((1 << w1) - 1)
        x_right = x >> w1
        key = (class_left[x_left], class_right[x_right])
        pair_to_whole.setdefault(key, set()).add(class_whole[x])
    well_defined = all(len(v) == 1 for v in pair_to_whole.values())
    local_product = left["num_classes"] * right["num_classes"]
    return {
        "rule": rule,
        "w1": w1,
        "w2": w2,
        "T": T,
        "local_classes": [left["num_classes"], right["num_classes"]],
        "local_product_states": local_product,
        "used_product_pairs": len(pair_to_whole),
        "global_classes": whole["num_classes"],
        "replacement_invariance": well_defined,
        "submultiplicative": bool(whole["num_classes"] <= local_product),
        "strict_compression": bool(local_product > whole["num_classes"]),
    }


def own_horizon_product(rule: int, w_prev: int, w: int, T_prev: int, T: int) -> Dict[str, object]:
    """Dyadic jump where children were minimized at their own horizon T_prev."""
    r_child = observability_rank(rule, w_prev, T_prev)
    product_bits = 2 * r_child
    r_global = observability_rank(rule, w, T)
    return {
        "rule": rule,
        "w_prev": w_prev,
        "w": w,
        "T_prev": T_prev,
        "T": T,
        "child_rank": r_child,
        "own_horizon_product_bits": product_bits,
        "global_bits": r_global,
        "sufficient": bool(product_bits >= r_global),
    }


# ---------------------------------------------------------- temporal blocking

def matrix_power_rows(rows: Sequence[int], k: int, w: int) -> List[int]:
    """Rows of A^k (repeated row-vector propagation from the identity basis)."""
    power = [1 << i for i in range(w)]
    for _ in range(k):
        power = [row_times_matrix(v, rows, w) for v in power]
    return power


def blocked_observation_rows(
    rule: int,
    w: int,
    tau: int,
    L: int,
    boundary: str = "open",
    output: str = "current_pair",
    keep: str = "full",
) -> List[int]:
    """Observation rows of the tau-blocked transducer with block state
    X_j = x_{j*tau} and block operator A_tau = A^tau.

    keep="full" retains every intra-block output (Theorem 2 setting);
    keep="block_edges" retains only the first output of each block.
    The window 0..L-1 is partitioned into consecutive blocks of length
    min(tau, L - j*tau); the last block is truncated when tau does not divide L.
    """
    A = difference_operator(rule, w, boundary)
    A_tau = matrix_power_rows(A, tau, w)
    C = output_rows(w, output)
    rows: List[int] = []
    A_tau_j = [1 << i for i in range(w)]  # identity = A_tau^0
    j = 0
    start = 0
    while start < L:
        block_len = min(tau, L - start)
        cur = C
        limit = block_len if keep == "full" else 1
        for r in range(limit):
            for v in cur:
                rows.append(row_times_matrix(v, A_tau_j, w))
            if r + 1 < limit:
                cur = [row_times_matrix(v, A, w) for v in cur]
        A_tau_j = [row_times_matrix(v, A_tau, w) for v in A_tau_j]
        j += 1
        start += tau
    return rows


def full_horizon_quotient(
    rule: int,
    w: int,
    boundary: str = "open",
    output: str = "current_pair",
) -> Dict[str, object]:
    """Unbounded-horizon behavioural quotient by partition refinement on the
    explicit 2^w-state transducer built from the rule table."""
    n = 1 << w
    delta = [
        [step_row(rule, x, w, s & 1, (s >> 1) & 1, boundary)
         for s in range(INPUT_ALPHABET)]
        for x in range(n)
    ]
    readout = [output_read(x, w, output) for x in range(n)]
    buckets: Dict[Tuple[int, ...], set] = {}
    for x in range(n):
        buckets.setdefault(readout[x], set()).add(x)
    classes = [sorted(v) for v in buckets.values()]
    rounds = 0
    while True:
        index = {}
        for ci, members in enumerate(classes):
            for x in members:
                index[x] = ci
        refined: Dict[Tuple, set] = {}
        for x in range(n):
            sig = (index[x],) + tuple(index[delta[x][s]] for s in range(INPUT_ALPHABET))
            refined.setdefault(sig, set()).add(x)
        new_classes = [sorted(v) for v in refined.values()]
        rounds += 1
        if len(new_classes) == len(classes):
            break
        classes = new_classes
    return {
        "num_classes": len(classes),
        "classes": sorted(classes),
        "refinement_rounds": rounds,
        "is_power_of_two": len(classes) & (len(classes) - 1) == 0,
    }


def declared_unbounded_rank(w: int, alpha: int) -> int:
    """Declared T -> infinity limit of the rank formula."""
    if w == 1:
        return 1
    if alpha == 0:
        return min(w, 2)
    return w


def background_quotient(
    rule: int,
    w: int,
    T: int,
    initial: int = 0,
    boundary: str = "open",
) -> Dict[str, object]:
    """Horizon-T quotient restricted to the rows reachable within T steps from
    a single fixed background row, compared with the all-rows quotient."""
    reach = reachable_rows(rule, w, initial, steps=T, boundary=boundary)
    words = input_words(T)
    signatures: Dict[Tuple, List[int]] = {}
    for x0 in reach:
        sig = tuple(output_trace(rule, w, x0, word, "current_pair", boundary) for word in words)
        signatures.setdefault(sig, []).append(x0)
    all_rows = behavioral_quotient(rule, w, T, boundary=boundary)
    a, _b, c, _e = affine_form(rule)
    return {
        "reachable_rows": len(reach),
        "background_classes": len(signatures),
        "all_rows_classes": all_rows["num_classes"],
        "formula_classes": 1 << predicted_rank(alpha_of(a, c), w, T),
        "differs_from_all_rows": bool(len(signatures) != all_rows["num_classes"]),
    }


def blocked_behavioral_quotient(
    rule: int,
    w: int,
    tau: int,
    blocks: int,
    output: str = "current_pair",
    boundary: str = "open",
) -> Dict[str, object]:
    """Exhaustive quotient of the tau-blocked transducer, simulated directly on
    the rule table: state X_j = x_{j*tau}, block input word of length tau per
    block, full block output word retained (Theorem 2 setting).

    With `blocks` blocks the observed window is t = 0..blocks*tau-1, i.e. the
    one-step horizon T = blocks*tau - 1.  No linear algebra is used.
    """
    length = blocks * tau
    words = input_words(length)
    signatures: Dict[Tuple, List[int]] = {}
    for x0 in range(1 << w):
        sig = tuple(
            output_trace(rule, w, x0, word, output, boundary)[:length]
            for word in words
        )
        signatures.setdefault(sig, []).append(x0)
    classes = sorted(sorted(members) for members in signatures.values())
    return {"num_classes": len(classes), "classes": classes}


# ------------------------------------------------------------------- regimes

def horizon_schedules() -> Dict[str, object]:
    """Declared dyadic schedules: w_k = 2^k with horizon T_k."""
    return {
        "constant_1": lambda k: 1,
        "log_k": lambda k: k,
        "linear_w": lambda k: 1 << k,
    }


SCHEDULE_NAMES = ("constant_1", "log_k", "linear_w")
K_RANGE = 10  # k = 0..10 (w = 1..1024)
EXACT_RANK_K = 6  # exact GF(2) ranks are computed for k = 0..6 (w <= 64)

REPRESENTATIVE_RULES = {"independent_cells": 204, "one_sided": 102, "two_sided": 90}


def eventual_constant_start(seq: Sequence[int]) -> Optional[int]:
    for m in range(len(seq)):
        if all(v == seq[m] for v in seq[m:]):
            return m
    return None


def classify_tail(seq: Sequence[int], k0: int = 0) -> Dict[str, object]:
    """Exact growth classification of an integer sequence sampled at w_k = 2^k,
    where seq[i] is the value at k = k0 + i.

    Predicates are exact integer identities on the supplied sequence, checked in
    order: constant, equals w, exponential in w, affine in k = log2(w),
    polynomial in w.
    """
    n = len(seq)
    if n == 0:
        return {"label": "empty"}
    if all(v == seq[0] for v in seq):
        return {"label": "constant", "value": seq[0]}
    ws = [1 << (k0 + i) for i in range(n)]
    if all(seq[i] == ws[i] for i in range(n)):
        return {"label": "linear_in_w"}
    if all(seq[i] == 1 << ws[i] for i in range(n)):
        return {"label": "exponential_in_w"}
    if n >= 3:
        slope = seq[-1] - seq[-2]
        offset = seq[-1] - slope * (k0 + n - 1)
        if slope > 0 and all(seq[i] == slope * (k0 + i) + offset for i in range(n)):
            return {"label": "affine_in_log2_w", "slope": slope, "offset": offset}
    for degree in (1, 2, 3):
        unit = ws[-1] ** degree
        if seq[-1] % unit == 0:
            const = seq[-1] // unit
            if const > 0 and all(seq[i] == const * ws[i] ** degree for i in range(n)):
                return {
                    "label": "polynomial_in_w",
                    "degree": degree,
                    "constant": const,
                }
    return {"label": "unclassified", "sequence": list(seq)}


def classify_growth(seq: Sequence[int], onset: int = 3) -> Dict[str, object]:
    """Classify the whole sampled sequence (k = 0..) and its tail from a
    declared onset index."""
    return {
        "sequence": list(seq),
        "eventually_constant_from_k": eventual_constant_start(seq),
        "tail_onset_k": onset,
        "tail_classification": classify_tail(seq[onset:], onset),
        "full_classification": classify_tail(seq, 0),
    }


def unit_labels(growth: Dict[str, object]) -> Dict[str, str]:
    """Map exact growth facts onto the brief's H1-H4 labels per cost unit.

    The mapping is deliberately unit-typed: 'H4' is claimed only for state
    counts that grow as 2^{Theta(w)}, never for state bits (which are <= w).
    """
    tail = growth["tail_classification"]
    label = tail["label"]
    if label == "constant":
        return {"unit_label": "H1", "note": "eventually constant (saturates)"}
    if label == "affine_in_log2_w":
        return {
            "unit_label": "H2",
            "note": "Theta(log w) growth with exact slope/offset "
            f"{tail['slope']}*k+{tail['offset']}",
        }
    if label == "linear_in_w":
        return {"unit_label": "H3", "note": "equals w exactly"}
    if label == "exponential_in_w":
        return {
            "unit_label": "H4",
            "note": "doubly exponential in k: value = 2^{w}",
        }
    if label == "polynomial_in_w":
        return {
            "unit_label": "polynomial_in_w",
            "note": f"{tail['constant']}*w^{tail['degree']} (neither H1 nor H2-as-count)",
        }
    return {"unit_label": "unclassified", "note": "no exact closed form matched"}


def regime_tables() -> Dict[str, object]:
    """Dyadic rank/count sequences per alpha class and schedule with separated
    cost units and the declared closed forms checked exactly."""
    schedules = horizon_schedules()
    tables: Dict[str, object] = {}
    closed_form_failures: List[Dict[str, object]] = []
    exact_rank_failures: List[Dict[str, object]] = []
    for class_name, rule in sorted(REPRESENTATIVE_RULES.items()):
        a, _b, c, _e = affine_form(rule)
        alpha = alpha_of(a, c)
        for schedule_name in SCHEDULE_NAMES:
            T_of_k = schedules[schedule_name]
            rank_seq: List[int] = []
            state_count: List[int] = []
            table_entries: List[int] = []
            for k in range(K_RANGE + 1):
                w, T = 1 << k, T_of_k(k)
                r = predicted_rank(alpha, w, T)
                rank_seq.append(r)
                state_count.append(1 << r)
                table_entries.append(INPUT_ALPHABET * (1 << r))
                if k <= EXACT_RANK_K:
                    got = observability_rank(rule, w, T)
                    if got != r:
                        exact_rank_failures.append(
                            {"rule": rule, "class": class_name, "schedule": schedule_name,
                             "k": k, "w": w, "T": T, "exact_rank": got, "formula": r}
                        )
                declared = _declared_closed_form(class_name, schedule_name, k)
                if declared is not None and declared != r:
                    closed_form_failures.append(
                        {"class": class_name, "schedule": schedule_name, "k": k,
                         "declared": declared, "formula": r}
                    )
            growth_bits = classify_growth(rank_seq)
            growth_counts = classify_growth(state_count)
            growth_entries = classify_growth(table_entries)
            tables[f"{class_name}|{schedule_name}"] = {
                "rule": rule,
                "alpha": alpha,
                "w_k": [1 << k for k in range(K_RANGE + 1)],
                "T_k": [T_of_k(k) for k in range(K_RANGE + 1)],
                "state_bits": rank_seq,
                "state_count": state_count,
                "table_entries": table_entries,
                "state_bits_growth": growth_bits,
                "state_count_growth": growth_counts,
                "table_entries_growth": growth_entries,
                "labels": {
                    "state_bits": unit_labels(growth_bits),
                    "state_count": unit_labels(growth_counts),
                    "table_entries": unit_labels(growth_entries),
                },
                "normalized_state_bits_per_cell": [
                    f"{rank_seq[k]}/{1 << k}" for k in range(K_RANGE + 1)
                ],
            }
    return {
        "k_range": [0, K_RANGE],
        "exact_rank_k_range": [0, EXACT_RANK_K],
        "tables": tables,
        "closed_form_failures": closed_form_failures,
        "exact_rank_failures": exact_rank_failures,
    }


def _declared_closed_form(class_name: str, schedule_name: str, k: int) -> Optional[int]:
    """The closed forms declared by the target lanes (notes sections 4-5)."""
    w = 1 << k
    alpha = {"independent_cells": 0, "one_sided": 1, "two_sided": 2}[class_name]
    if alpha == 0:
        return min(w, 2)
    if schedule_name == "constant_1":
        return min(w, alpha + 2)
    if schedule_name == "log_k":
        return min(w, alpha * k + 2)
    return w  # schedule linear_w with alpha >= 1


def cost_vector(rule: int, w: int, T: int, tau: int = 1) -> Dict[str, object]:
    """Separated cost tuple with declared encodings (never one scalar)."""
    r = observability_rank(rule, w, T)
    states = 1 << r
    block_symbols = INPUT_ALPHABET ** tau
    entries = states * block_symbols
    return {
        "w": w,
        "T": T,
        "tau": tau,
        "state_bits": r,
        "state_count": states,
        "table_entries": entries,
        "program_bits_declared_table": entries * max(1, r),
        "input_port_bits_per_step": 2,
        "output_port_bits_per_step_nominal": 2,
        "output_bits_effective_per_step": 1 if w == 1 else 2,
        "interface_bits_per_block": 4 * tau,
        "clock_bits_stationary": 0,
        "clock_bits_explicit_phase_counter": 0 if tau == 1 else (tau - 1).bit_length(),
        "microsteps_per_block": tau,
    }


# ------------------------------------------------------------- hash plumbing

def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_target_manifests() -> Dict[str, object]:
    """Recompute the SHA-256 bindings recorded by the target lanes."""
    report: Dict[str, object] = {}
    for lane in TARGET_LANES:
        base = ROOT / "experiments" / lane
        manifest_path = base / "manifest.json"
        if not manifest_path.exists():
            report[lane] = {"status": "manifest_missing"}
            continue
        manifest = json.loads(manifest_path.read_text())
        results_rel = manifest.get("results_file", "data/results.json")
        results_path = base / results_rel
        results_sha = sha256_of(results_path) if results_path.exists() else None
        mismatches: List[str] = []
        missing: List[str] = []
        for rel, expected in sorted(manifest.get("source_sha256", {}).items()):
            path = ROOT / rel
            if not path.exists():
                missing.append(rel)
                continue
            if sha256_of(path) != expected:
                mismatches.append(rel)
        report[lane] = {
            "results_file": results_rel,
            "results_sha256_expected": manifest.get("results_sha256"),
            "results_sha256_recomputed": results_sha,
            "results_hash_match": results_sha == manifest.get("results_sha256"),
            "source_files_checked": len(manifest.get("source_sha256", {})),
            "source_mismatches": mismatches,
            "source_missing": missing,
        }
    return report


# ------------------------------- re-run of the coordinator lane's run_all

COORD_RANK_GRID_W = range(1, 11)
COORD_RANK_GRID_T = range(0, 9)
COORD_COMPOSE_W = (1, 2, 4, 8)
COORD_COMPOSE_T = (0, 1, 2, 4, 8)


def rerun_coord_horizon_semantics() -> Dict[str, object]:
    """Recompute, in this lane's own code, every count reported by
    experiments/round9_coord_horizon/data/results.json and compare."""
    rules = affine_rules()
    rank_checks = 0
    rank_failures: List[Dict[str, object]] = []
    piecewise_failures: List[Dict[str, object]] = []
    for rule, (a, b, c, _e) in rules:
        alpha = alpha_of(a, c)
        for w in COORD_RANK_GRID_W:
            for T in COORD_RANK_GRID_T:
                got = observability_rank(rule, w, T)
                exp = predicted_rank(alpha, w, T)
                exp_piecewise = predicted_rank_piecewise(a, b, c, w, T)
                rank_checks += 1
                if got != exp:
                    rank_failures.append(
                        {"rule": rule, "w": w, "T": T, "rank": got, "formula": exp}
                    )
                if exp != exp_piecewise:
                    piecewise_failures.append(
                        {"rule": rule, "w": w, "T": T, "unified": exp,
                         "piecewise": exp_piecewise}
                    )

    compose_cases = 0
    strict_cases = 0
    criterion_failures: List[Dict[str, object]] = []
    submultiplicativity_failures: List[Dict[str, object]] = []
    sample_strict = None
    sample_equality = None
    for rule, (a, b, c, _e) in rules:
        alpha = alpha_of(a, c)
        for w1 in COORD_COMPOSE_W:
            for w2 in COORD_COMPOSE_W:
                for T in COORD_COMPOSE_T:
                    record = compose_minimize(rule, w1, w2, T)
                    compose_cases += 1
                    strict_cases += int(record["strict_compression"])
                    if record["strict_compression"]:
                        if sample_strict is None:
                            sample_strict = record
                    elif sample_equality is None:
                        sample_equality = record
                    if record["strict_compression"] != record["predicate_beta_less_than_w"]:
                        criterion_failures.append(record)
                    if not record["submultiplicative"] or not record["global_matches_theorem"]:
                        submultiplicativity_failures.append(record)
    return {
        "rank_grid": {
            "cases": rank_checks,
            "failures": rank_failures,
            "unified_vs_piecewise_failures": piecewise_failures,
        },
        "composition": {
            "cases": compose_cases,
            "strict_compression_cases": strict_cases,
            "criterion_failures": criterion_failures[:5],
            "criterion_failure_count": len(criterion_failures),
            "submultiplicativity_failures": submultiplicativity_failures[:5],
            "submultiplicativity_failure_count": len(submultiplicativity_failures),
            "sample_strict": sample_strict,
            "sample_equality": sample_equality,
        },
    }


def coord_horizon_regime_recompute() -> Dict[str, object]:
    """Recompute the coordinator's regime_witnesses() tables from scratch."""
    rule = 150
    a, _b, c, _e = affine_form(rule)
    alpha = alpha_of(a, c)
    h1 = [
        {
            "w": 1 << k,
            "T": 4,
            "rank": predicted_rank(alpha, 1 << k, 4),
            "state_bits": predicted_rank(alpha, 1 << k, 4),
            "states": 1 << predicted_rank(alpha, 1 << k, 4),
        }
        for k in range(0, 6)
    ]
    h2 = []
    for k in range(1, 9):
        w = 1 << k
        T = max(0, (k - 2) // 2)
        r = predicted_rank(alpha, w, T)
        h2.append({"w": w, "T": T, "rank": r, "log2_w": k})
    h3 = [
        {
            "w": 1 << k,
            "T": 1 << k,
            "rank": predicted_rank(alpha, 1 << k, 1 << k),
            "state_bits": predicted_rank(alpha, 1 << k, 1 << k),
        }
        for k in range(1, 6)
    ]
    h4 = [
        {
            "w": 1 << k,
            "T": 1 << k,
            "states": 1 << predicted_rank(alpha, 1 << k, 1 << k),
            "state_bits": predicted_rank(alpha, 1 << k, 1 << k),
        }
        for k in range(1, 5)
    ]
    return {"rule": rule, "alpha": alpha, "H1_constant": h1, "H2_log": h2,
            "H3_boundary": h3, "H4_rapid": h4}


def compare_coord_horizon() -> Dict[str, object]:
    """Recompute the coordinator lane's numbers and compare with its committed
    results.json."""
    committed_path = ROOT / "experiments" / "round9_coord_horizon" / "data" / "results.json"
    recomputed = rerun_coord_horizon_semantics()
    regimes = coord_horizon_regime_recompute()
    report: Dict[str, object] = {
        "recomputed": recomputed,
        "regime_tables_recomputed": regimes,
        "committed_path": str(committed_path.relative_to(ROOT)),
    }
    if not committed_path.exists():
        report["status"] = "committed_results_missing"
        return report
    committed = json.loads(committed_path.read_text())
    comparisons = {
        "affine_rules_count": (len(affine_rules()), committed.get("affine_rules_count")),
        "rank_checks": (recomputed["rank_grid"]["cases"], committed.get("rank_checks")),
        "rank_failures": (len(recomputed["rank_grid"]["failures"]),
                          len(committed.get("rank_failures", []))),
        "composition_cases": (recomputed["composition"]["cases"],
                              committed.get("composition_cases")),
        "strict_compression_cases": (
            recomputed["composition"]["strict_compression_cases"],
            committed.get("strict_compression_cases"),
        ),
    }
    mismatches = {
        key: {"recomputed": got, "committed": exp}
        for key, (got, exp) in comparisons.items()
        if got != exp
    }
    committed_regimes = committed.get("regimes", {})
    regime_field_mismatches: List[str] = []
    for key in ("rule", "alpha", "H1_constant", "H2_log", "H3_boundary", "H4_rapid"):
        if committed_regimes.get(key) != regimes.get(key):
            regime_field_mismatches.append(key)
    report.update(
        {
            "status": "compared",
            "committed_counts": {
                "affine_rules_count": committed.get("affine_rules_count"),
                "rank_checks": committed.get("rank_checks"),
                "rank_failures": len(committed.get("rank_failures", [])),
                "composition_cases": committed.get("composition_cases"),
                "strict_compression_cases": committed.get("strict_compression_cases"),
            },
            "recomputed_counts": {
                "affine_rules_count": len(affine_rules()),
                "rank_checks": recomputed["rank_grid"]["cases"],
                "rank_failures": len(recomputed["rank_grid"]["failures"]),
                "composition_cases": recomputed["composition"]["cases"],
                "strict_compression_cases": recomputed["composition"]["strict_compression_cases"],
            },
            "count_mismatches": mismatches,
            "regime_field_mismatches": regime_field_mismatches,
            "exact_match": not mismatches and not regime_field_mismatches,
        }
    )
    return report
