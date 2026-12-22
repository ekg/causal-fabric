"""Exact closed-ring radius-one CA rules, explicit baselines, and compressed predictors.

Calibration rule convention (from ``context.md``):
``f_rule(l, c, h) = (rule >> (4*l + 2*c + h)) & 1`` where
``l = x[i-1]``, ``c = x[i]``, ``h = x[i+1]`` on a closed ring of width ``N``.

Additive rules are represented by Laurent support ``D`` with update
``x'_i = XOR_{d in D} x[(i-d) mod N]``.  The Round-6 convention gives
``p(S) = sum_{d in D} S^d`` and ``x_T[i] = XOR_{d in supp(Q_T)} x_0[(i-d) mod N]``
where ``Q_T(S) = p(S)^T mod (S^N - 1)`` over GF(2).  Frobenius gives
``p(S)^(2^j) = sum_{d in D} S^(d*2^j)``; residues that collide modulo ``N``
cancel under XOR.  The benchmark computes the exact residue support and exact
convolution counters for a single query, then evaluates the resulting SLP
point queries.
"""

from __future__ import annotations

from .slp import SLP, ceil_log2, expansion_ops

STATUS_LABELS = [
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
]

# Rule classification used by the benchmark.  D is the Laurent support for
# additive rules under x'_i = XOR_{d in D} x[(i-d) mod N].
RULE_INFO: dict[int, dict] = {
    0: {"class": "additive_constant_zero", "D": (), "closed_form": "constant_zero"},
    30: {"class": "nonlinear_chaotic", "D": None, "closed_form": None},
    51: {"class": "affine_complement", "D": None, "closed_form": "not_center"},
    60: {"class": "additive", "D": (0, 1), "closed_form": None},
    90: {"class": "additive", "D": (-1, 1), "closed_form": None},
    102: {"class": "additive", "D": (-1, 0), "closed_form": None},
    110: {"class": "nonlinear_universal_candidate", "D": None, "closed_form": None},
    128: {"class": "nonlinear_nilpotent", "D": None, "closed_form": "and_cone"},
    150: {"class": "additive", "D": (-1, 0, 1), "closed_form": None},
    170: {"class": "additive_shift", "D": (-1,), "closed_form": "shift_plus_T"},
    204: {"class": "additive_identity", "D": (0,), "closed_form": "identity"},
    240: {"class": "additive_shift", "D": (1,), "closed_form": "shift_minus_T"},
    255: {"class": "constant_one", "D": None, "closed_form": "constant_one"},
}

BENCHMARK_RULES = sorted(RULE_INFO)
ADDITIVE_RULES = [r for r, info in RULE_INFO.items() if info["D"] is not None]
TRIVIAL_RULES = [51, 0, 170, 204, 240, 128, 255]
NONLINEAR_RULES = [30, 110, 128]


def rule_eval(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def evolve(row: list[int], T: int, rule: int) -> list[int]:
    """Explicit closed-ring evolution for T full-row updates."""
    n = len(row)
    x = list(row)
    for _ in range(T):
        y = [0] * n
        for i in range(n):
            y[i] = rule_eval(rule, x[(i - 1) % n], x[i], x[(i + 1) % n])
        x = y
    return x


def cone_rule_evals(n: int, T: int) -> int:
    """Exact ``sum_{r=0}^{T-1} min(n, 2r+1)`` without looping over T."""
    if T < 0 or n < 1:
        raise ValueError("T >= 0 and n >= 1 required")
    # r_sat = ceil((n-1)/2) = n // 2 is the first remaining radius whose
    # cone width min(n, 2r+1) equals n.
    r_sat = n // 2
    m = min(T, r_sat)
    return m * m + (T - m) * n


def cone_base_queries(n: int, T: int) -> int:
    return min(n, 2 * T + 1)


def cone_layers(
    n: int,
    rule: int,
    T: int,
    target: int,
    query_fn,
) -> tuple[int, dict]:
    """Layer-by-layer causal-cone evaluation around ``target``.

    ``query_fn(pos) -> (bit, visits)`` supplies base-row cells at time 0.
    Rule evaluations and base query counts match
    ``cone_rule_evals(n, T)`` and ``cone_base_queries(n, T)`` exactly.
    """
    if T < 0 or n < 1:
        raise ValueError("T >= 0 and n >= 1 required")
    if not (0 <= target < n):
        raise IndexError("target outside ring")
    r_sat = n // 2
    base_width = min(n, 2 * T + 1)
    counters = {
        "base_queries": 0,
        "base_visits": 0,
        "rule_evals": 0,
        "peak_layer_terms": 0,
        "base_width": base_width,
        "full_ring_updates": 0,
        "window_updates": 0,
        "window_transition_evals": 0,
    }

    def get(pos: int) -> int:
        bit, visits = query_fn(pos)
        counters["base_queries"] += 1
        counters["base_visits"] += visits
        return bit

    if base_width == n:
        # Full-ring layer indexed by absolute residue.
        layer = [get(pos) for pos in range(n)]
        counters["peak_layer_terms"] = len(layer)
        if T == 0:
            return layer[target], counters
        full_updates = max(0, T - r_sat)
        for _ in range(full_updates):
            new = [0] * n
            for p in range(n):
                new[p] = rule_eval(
                    rule,
                    layer[(p - 1) % n],
                    layer[p],
                    layer[(p + 1) % n],
                )
            counters["rule_evals"] += n
            counters["full_ring_updates"] += 1
            counters["peak_layer_terms"] = max(
                counters["peak_layer_terms"], len(layer) + len(new)
            )
            layer = new
        remaining = T - full_updates
        if remaining == 0:
            # Only possible when r_sat == 0 (n == 1); full layer is target.
            return layer[target % n], counters
        # Transition from full ring at remaining to shrinking window at
        # remaining-1.
        r_new = remaining - 1
        new = []
        for j in range(2 * r_new + 1):
            offset = -r_new + j
            pos = (target + offset) % n
            new.append(
                rule_eval(
                    rule,
                    layer[(pos - 1) % n],
                    layer[pos],
                    layer[(pos + 1) % n],
                )
            )
        counters["rule_evals"] += len(new)
        counters["window_transition_evals"] += len(new)
        counters["peak_layer_terms"] = max(
            counters["peak_layer_terms"], len(layer) + len(new)
        )
        layer = new
        for r in range(r_new - 1, -1, -1):
            new = [
                rule_eval(rule, layer[j], layer[j + 1], layer[j + 2])
                for j in range(2 * r + 1)
            ]
            counters["rule_evals"] += len(new)
            counters["window_updates"] += 1
            counters["peak_layer_terms"] = max(
                counters["peak_layer_terms"], len(layer) + len(new)
            )
            layer = new
        return layer[0], counters

    # Strict window shorter than the ring: offsets -T..T around target.
    layer = [get((target + offset) % n) for offset in range(-T, T + 1)]
    counters["peak_layer_terms"] = len(layer)
    for r in range(T - 1, -1, -1):
        new = [
            rule_eval(rule, layer[j], layer[j + 1], layer[j + 2])
            for j in range(2 * r + 1)
        ]
        counters["rule_evals"] += len(new)
        counters["window_updates"] += 1
        counters["peak_layer_terms"] = max(
            counters["peak_layer_terms"], len(layer) + len(new)
        )
        layer = new
    return layer[0], counters


def additive_support_profile(n: int, rule: int, T: int) -> dict:
    """Exact support of ``p(S)^T mod (S^N - 1)`` over GF(2) and counters.

    The returned support is a sorted tuple of residues in ``[0, N)``.  The
    work counters count every factor-residue computation (``factor_ops``),
    every XOR-convolution insertion (``conv_ops``), and the exact peak number
    of simultaneously stored residue entries (``peak_terms``; old support,
    new support and factor set held together).
    """
    info = RULE_INFO[rule]
    D = info["D"]
    if D is None:
        raise ValueError(f"rule {rule} is not additive")
    if T < 0 or n < 1:
        raise ValueError("T >= 0 and n >= 1 required")
    support = {0}
    peak_terms = 1
    factor_ops = 0
    conv_ops = 0
    convolutions = 0
    factors_built = 0
    bit = 0
    t = T
    while t > 0:
        if t & 1:
            factor: set[int] = set()
            for d in D:
                residue = (d * pow(2, bit, n)) % n
                factor_ops += 1
                if residue in factor:
                    factor.remove(residue)
                else:
                    factor.add(residue)
            factors_built += 1
            new: set[int] = set()
            peak_terms = max(peak_terms, len(support) + len(factor))
            for a in support:
                for b in factor:
                    conv_ops += 1
                    c = (a + b) % n
                    if c in new:
                        new.remove(c)
                    else:
                        new.add(c)
                    peak_terms = max(peak_terms, len(support) + len(factor) + len(new))
            convolutions += 1
            support = new
        t >>= 1
        bit += 1
    return {
        "support": tuple(sorted(support)),
        "support_size": len(support),
        "peak_terms": peak_terms,
        "factor_ops": factor_ops,
        "conv_ops": conv_ops,
        "convolutions": convolutions,
        "factors_built": factors_built,
        "popcount_T": bin(T).count("1"),
        "T_bits": T.bit_length(),
    }


def additive_prediction(
    slp: SLP,
    root: int,
    n: int,
    rule: int,
    T: int,
    target: int,
    grammar_bits: int,
    profile: dict | None = None,
) -> dict:
    if profile is None:
        profile = additive_support_profile(n, rule, T)
    value = 0
    visits_list: list[int] = []
    for d in profile["support"]:
        pos = (target - d) % n
        bit, visits = slp.point_query(root, pos)
        value ^= bit
        visits_list.append(visits)
    slp_visits = sum(visits_list)
    pos_bits = max(1, ceil_log2(n))
    time_ops = profile["factor_ops"] + profile["conv_ops"] + slp_visits + 1
    memory_bits = grammar_bits + profile["peak_terms"] * pos_bits
    return {
        "algorithm": "compressed_additive",
        "predicted_bit": value,
        "time_ops": time_ops,
        "memory_bits": memory_bits,
        "support_size": profile["support_size"],
        "support": list(profile["support"]),
        "peak_terms": profile["peak_terms"],
        "factor_ops": profile["factor_ops"],
        "conv_ops": profile["conv_ops"],
        "convolutions": profile["convolutions"],
        "factors_built": profile["factors_built"],
        "popcount_T": profile["popcount_T"],
        "slp_queries": profile["support_size"],
        "slp_visits": slp_visits,
        "max_query_visits": max(visits_list) if visits_list else 0,
        "pos_bits": pos_bits,
    }


def expanded_full_prediction(
    slp: SLP,
    root: int,
    n: int,
    rule: int,
    T: int,
    target: int,
    grammar_bits: int,
) -> dict:
    row = slp.expand(root)
    if len(row) != n:
        raise ValueError("SLP length does not match N")
    final = evolve(row, T, rule)
    peak_rows = 2 * n if T > 0 else n
    return {
        "algorithm": "expanded_full",
        "predicted_bit": final[target],
        "time_ops": expansion_ops(n) + T * n + 1,
        "memory_bits": max(grammar_bits + n, peak_rows),
        "expansions": 1,
        "expansion_ops": expansion_ops(n),
        "rule_evals": T * n,
        "peak_row_terms": peak_rows,
    }


def expanded_cone_prediction(
    slp: SLP,
    root: int,
    n: int,
    rule: int,
    T: int,
    target: int,
    grammar_bits: int,
) -> dict:
    row = slp.expand(root)
    if len(row) != n:
        raise ValueError("SLP length does not match N")

    def get(pos: int) -> tuple[int, int]:
        return row[pos], 1

    value, counters = cone_layers(n, rule, T, target, get)
    base_width = counters["base_width"]
    memory_bits = max(
        grammar_bits + n,  # expansion holds grammar and row
        n + base_width,  # row plus base layer while loading
        counters["peak_layer_terms"],  # two layer buffers
    )
    return {
        "algorithm": "expanded_cone",
        "predicted_bit": value,
        "time_ops": expansion_ops(n) + counters["base_queries"] + counters["rule_evals"] + 1,
        "memory_bits": memory_bits,
        "expansion_ops": expansion_ops(n),
        "base_queries": counters["base_queries"],
        "rule_evals": counters["rule_evals"],
        "peak_layer_terms": counters["peak_layer_terms"],
        "base_width": base_width,
    }


def compressed_cone_prediction(
    slp: SLP,
    root: int,
    n: int,
    rule: int,
    T: int,
    target: int,
    grammar_bits: int,
) -> dict:
    def get(pos: int) -> tuple[int, int]:
        return slp.point_query(root, pos)

    value, counters = cone_layers(n, rule, T, target, get)
    memory_bits = grammar_bits + counters["peak_layer_terms"]
    return {
        "algorithm": "compressed_cone_slp",
        "predicted_bit": value,
        "time_ops": counters["base_visits"] + counters["rule_evals"] + 1,
        "memory_bits": memory_bits,
        "base_queries": counters["base_queries"],
        "base_visits": counters["base_visits"],
        "rule_evals": counters["rule_evals"],
        "peak_layer_terms": counters["peak_layer_terms"],
        "base_width": counters["base_width"],
        "full_ring_updates": counters["full_ring_updates"],
        "window_updates": counters["window_updates"],
    }


def trivial_prediction(
    slp: SLP,
    root: int,
    n: int,
    rule: int,
    T: int,
    target: int,
    grammar_bits: int,
) -> dict | None:
    """Exact closed-form predictor for selected trivial/affine/nilpotent rules."""
    info = RULE_INFO[rule]
    closed = info["closed_form"]
    if closed is None:
        return None
    if closed in ("constant_zero", "constant_one"):
        if T == 0:
            # Horizon 0 is the initial row, not a rule update.
            bit, visits = slp.point_query(root, target)
            return {
                "algorithm": "compressed_trivial",
                "closed_form": closed,
                "predicted_bit": bit,
                "time_ops": visits + 1,
                "memory_bits": grammar_bits,
                "slp_queries": 1,
                "slp_visits": visits,
                "max_query_visits": visits,
            }
        value = 0 if closed == "constant_zero" else 1
        return {
            "algorithm": "compressed_trivial",
            "closed_form": closed,
            "predicted_bit": value,
            "time_ops": 1,
            "memory_bits": grammar_bits,
            "slp_queries": 0,
            "slp_visits": 0,
        }
    if closed in ("not_center", "identity", "shift_plus_T", "shift_minus_T"):
        if closed == "not_center":
            pos = target
        elif closed == "identity":
            pos = target
        elif closed == "shift_plus_T":
            pos = (target + T) % n
        else:
            pos = (target - T) % n
        bit, visits = slp.point_query(root, pos)
        if closed == "not_center":
            value = bit ^ (T & 1)
        else:
            value = bit
        return {
            "algorithm": "compressed_trivial",
            "closed_form": closed,
            "predicted_bit": value,
            "time_ops": visits + 1,
            "memory_bits": grammar_bits,
            "query_position": pos,
            "slp_queries": 1,
            "slp_visits": visits,
            "max_query_visits": visits,
        }
    if closed == "and_cone":
        if T == 0:
            bit, visits = slp.point_query(root, target)
            return {
                "algorithm": "compressed_trivial",
                "closed_form": closed,
                "predicted_bit": bit,
                "time_ops": visits + 1,
                "memory_bits": grammar_bits,
                "slp_queries": 1,
                "slp_visits": visits,
                "max_query_visits": visits,
                "metadata_prep_ops": 0,
                "range_visits": 0,
                "peak_stack": 0,
                "range_parts": 0,
            }
        meta = slp.all_one_metadata(root)
        length = min(n, 2 * T + 1)
        if length >= n:
            # Radius window covers all residues; result is the row's AND.
            value = 1 if meta["all_one"][root] else 0
            range_visits = 0
            peak_stack = 0
            range_parts = 0
        else:
            start = (target - T) % n
            res = slp.range_all_ones_cyclic(root, meta, start, length)
            value = 1 if res["all_one"] else 0
            range_visits = res["visits"]
            peak_stack = res["peak_stack"]
            range_parts = res["range_parts"]
        grammar = slp.grammar_bits(root)
        ref_bits = grammar["ref_bits"]
        length_bits = meta["length_bits"]
        stack_bits = peak_stack * (ref_bits + 2 * length_bits)
        working_bits = meta["metadata_bits"] + stack_bits
        return {
            "algorithm": "compressed_trivial",
            "closed_form": closed,
            "predicted_bit": value,
            "time_ops": meta["prep_ops"] + range_visits + 1,
            "memory_bits": grammar_bits + working_bits,
            "slp_queries": 0,
            "slp_visits": 0,
            "metadata_prep_ops": meta["prep_ops"],
            "metadata_bits": meta["metadata_bits"],
            "range_visits": range_visits,
            "peak_stack": peak_stack,
            "stack_bits": stack_bits,
            "range_parts": range_parts,
            "window_length": length,
        }
    raise ValueError(f"unknown closed form {closed}")
