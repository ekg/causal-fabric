"""Exact affine cost model for shared-program realization.

A representation has a shared (one-time) part and a per-copy part:

    C(n, T, w) = A(T, w) + n * B(T, w)

with

    A(T, w) = program_bits + shared_encoder_bits + w * compile_ops
    B(T, w) = state_bits + table_bits + copy_config_bits + copy_encoder_bits
              + w * T * runtime_ops

where ``n`` is the number of copies, ``T`` is the number of online steps per
copy, and ``w`` is a declared bit-equivalent per-operation weight (``w = 0``
is pure storage).  All arithmetic is exact (integers and ``Fraction``).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from typing import Iterable, Sequence


def ceil_log2(x: int) -> int:
    """Smallest k with 2**k >= x, for integer x >= 1; ceil_log2(1)=0."""
    if x < 1:
        raise ValueError("ceil_log2 requires x >= 1")
    if x == 1:
        return 0
    return (x - 1).bit_length()


def as_fraction(x: int | Fraction | str) -> Fraction:
    return x if isinstance(x, Fraction) else Fraction(x)


@dataclass(frozen=True)
class Representation:
    """One declared implementation scheme and its exact resource parameters.

    Fields
    ------
    program_bits:
        Shared compiled program/table/decision-diagram storage, counted once.
    shared_encoder_bits:
        Shared encoder/interface/root-table storage, counted once.
    state_bits:
        Per-copy persistent state bits.
    table_bits:
        Per-copy transition/output table bits (0 when the table is shared).
    copy_config_bits:
        Per-copy rule/root selector or configuration bits.
    copy_encoder_bits:
        Per-copy encoder/interface bits.
    gates:
        Number of compiled circuit gates (reported separately from bits).
        ``program_bits`` is the declared storage encoding of those gates when
        the representation is a compiled circuit.
    compile_ops:
        One-time offline compile work in declared operations.
    runtime_ops:
        Per-copy per-step online work in declared operations (may be a
        rational average over uniform input assignments).
    """

    name: str
    program_bits: int = 0
    shared_encoder_bits: int = 0
    state_bits: int = 0
    table_bits: int = 0
    copy_config_bits: int = 0
    copy_encoder_bits: int = 0
    gates: int = 0
    compile_ops: Fraction = Fraction(0)
    runtime_ops: Fraction = Fraction(0)

    def __post_init__(self) -> None:
        for field in (
            "program_bits",
            "shared_encoder_bits",
            "state_bits",
            "table_bits",
            "copy_config_bits",
            "copy_encoder_bits",
            "gates",
        ):
            value = getattr(self, field)
            if not isinstance(value, int) or value < 0:
                raise ValueError(f"{field} must be a nonnegative int, got {value!r}")
        for field in ("compile_ops", "runtime_ops"):
            value = as_fraction(getattr(self, field))
            if value < 0:
                raise ValueError(f"{field} must be nonnegative, got {value!r}")
            object.__setattr__(self, field, value)


def storage_bits(rep: Representation, n: int) -> int:
    """Total resident storage bits for n copies (excluding runtime/compile work)."""
    if n < 0:
        raise ValueError("n must be nonnegative")
    shared = rep.program_bits + rep.shared_encoder_bits
    per_copy = (
        rep.state_bits
        + rep.table_bits
        + rep.copy_config_bits
        + rep.copy_encoder_bits
    )
    return shared + n * per_copy


def per_copy_storage_bits(rep: Representation) -> int:
    return (
        rep.state_bits
        + rep.table_bits
        + rep.copy_config_bits
        + rep.copy_encoder_bits
    )


def shared_storage_bits(rep: Representation) -> int:
    return rep.program_bits + rep.shared_encoder_bits


def affine_components(
    rep: Representation,
    T: int = 0,
    op_weight: int | Fraction = Fraction(0),
) -> tuple[Fraction, Fraction]:
    """Return (A, B) such that weighted_cost(n, T, op_weight) = A + n*B."""
    if T < 0:
        raise ValueError("T must be nonnegative")
    w = as_fraction(op_weight)
    if w < 0:
        raise ValueError("op_weight must be nonnegative")
    A = Fraction(shared_storage_bits(rep)) + w * rep.compile_ops
    B = Fraction(per_copy_storage_bits(rep)) + w * T * rep.runtime_ops
    return A, B


def online_ops(rep: Representation, n: int, T: int) -> Fraction:
    """Total online operations for n copies over T steps per copy."""
    if n < 0 or T < 0:
        raise ValueError("n and T must be nonnegative")
    return Fraction(n * T) * rep.runtime_ops


def pure_work_ops(rep: Representation, n: int, T: int) -> Fraction:
    """Total offline+online work in declared operations (no bit weight)."""
    return rep.compile_ops + online_ops(rep, n, T)


def weighted_cost(
    rep: Representation,
    n: int,
    T: int = 0,
    op_weight: int | Fraction = Fraction(0),
) -> Fraction:
    """C(n, T, w) = storage_bits(n) + w*(compile_ops + n*T*runtime_ops)."""
    if n < 0:
        raise ValueError("n must be nonnegative")
    w = as_fraction(op_weight)
    if w < 0:
        raise ValueError("op_weight must be nonnegative")
    return Fraction(storage_bits(rep, n)) + w * pure_work_ops(rep, n, T)


def marginal_cost(
    rep: Representation,
    T: int = 0,
    op_weight: int | Fraction = Fraction(0),
) -> Fraction:
    """Cost of one extra copy: C(n+1)-C(n), independent of n."""
    _, B = affine_components(rep, T, op_weight)
    return B


def normalized_cost(
    rep: Representation,
    n: int,
    T: int = 0,
    op_weight: int | Fraction = Fraction(0),
) -> Fraction:
    """Per-copy normalized cost C(n)/n (n >= 1)."""
    if n < 1:
        raise ValueError("n must be >= 1")
    return weighted_cost(rep, n, T, op_weight) / n


def fixed_cost_share(
    rep: Representation,
    n: int,
    T: int = 0,
    op_weight: int | Fraction = Fraction(0),
) -> Fraction:
    """A / C(n); 1 when C(n)=0."""
    A, _ = affine_components(rep, T, op_weight)
    c = weighted_cost(rep, n, T, op_weight)
    return Fraction(1) if c == 0 else A / c


def compare_at(
    a: Representation,
    b: Representation,
    n: int,
    T: int = 0,
    op_weight: int | Fraction = Fraction(0),
) -> str:
    """Return 'A' if a is strictly cheaper, 'B' if b is, else 'tie'."""
    ca = weighted_cost(a, n, T, op_weight)
    cb = weighted_cost(b, n, T, op_weight)
    if ca < cb:
        return "A"
    if cb < ca:
        return "B"
    return "tie"


def threshold_summary(
    a: Representation,
    b: Representation,
    T: int = 0,
    op_weight: int | Fraction = Fraction(0),
) -> dict:
    """Exact integer-n comparison of two affine schemes A and B.

    Solves C_A(n) < C_B(n) iff n * dS > dP with
    dP = A_A - A_B and dS = B_B - B_A.
    """
    A_a, B_a = affine_components(a, T, op_weight)
    A_b, B_b = affine_components(b, T, op_weight)
    dP = A_a - A_b
    dS = B_b - B_a
    out: dict = {
        "scheme_a": a.name,
        "scheme_b": b.name,
        "delta_program_bits": dP,
        "delta_copy_saving_bits": dS,
        "relation": None,
        "crossover_n": None,
        "crossover_integer": False,
        "first_strict_a_n": None,
        "last_strict_a_n": None,
        "first_strict_b_n": None,
        "last_strict_b_n": None,
    }
    if dS == 0:
        if dP < 0:
            out["relation"] = "A_wins_all_n_ge_1"
            out["first_strict_a_n"] = 1
        elif dP > 0:
            out["relation"] = "B_wins_all_n_ge_1"
            out["first_strict_b_n"] = 1
        else:
            out["relation"] = "tie_all_n"
        return out
    if dS > 0:
        if dP <= 0:
            out["relation"] = "A_wins_all_n_ge_1"
            out["first_strict_a_n"] = 1
            if dP == 0:
                out["crossover_n"] = Fraction(0)
                out["crossover_integer"] = True
            return out
        ratio = dP / dS
        out["crossover_n"] = ratio
        out["crossover_integer"] = ratio.denominator == 1
        first_a = ratio.numerator // ratio.denominator + 1
        out["relation"] = "A_wins_above_crossover"
        out["first_strict_a_n"] = first_a
        last_b = first_a - 1
        if out["crossover_integer"] and ratio >= 1:
            last_b = int(ratio) - 1
        out["last_strict_b_n"] = last_b if last_b >= 1 else None
        return out
    # dS < 0: A has larger per-copy cost, so A can only win on a finite prefix.
    d = -dS
    if dP >= 0:
        out["relation"] = "B_wins_all_n_ge_1"
        out["first_strict_b_n"] = 1
        if dP == 0:
            out["crossover_n"] = Fraction(0)
            out["crossover_integer"] = True
        return out
    ratio = (-dP) / d
    out["crossover_n"] = ratio
    out["crossover_integer"] = ratio.denominator == 1
    out["relation"] = "A_wins_below_crossover"
    # A wins iff n < ratio; largest integer strictly below ratio:
    if ratio.denominator == 1:
        last_a = int(ratio) - 1
        out["first_strict_b_n"] = int(ratio) + 1 if ratio >= 1 else 1
    else:
        last_a = ratio.numerator // ratio.denominator
        out["first_strict_b_n"] = last_a + 1
    out["last_strict_a_n"] = last_a if last_a >= 1 else None
    return out


def min_over_schemes(
    reps: Sequence[Representation],
    n: int,
    T: int = 0,
    op_weight: int | Fraction = Fraction(0),
) -> tuple[Fraction, list[str]]:
    """Exact minimum weighted cost at n and all schemes attaining it."""
    if not reps:
        raise ValueError("nonempty representation list required")
    costs = {rep.name: weighted_cost(rep, n, T, op_weight) for rep in reps}
    best = min(costs.values())
    winners = sorted(name for name, c in costs.items() if c == best)
    return best, winners


def argmin_schedule(
    reps: Sequence[Representation],
    n_values: Iterable[int],
    T: int = 0,
    op_weight: int | Fraction = Fraction(0),
) -> list[dict]:
    """Exact winner(s) for each integer n in n_values."""
    rows = []
    for n in n_values:
        best, winners = min_over_schemes(reps, n, T, op_weight)
        rows.append(
            {
                "n": n,
                "min_cost": best,
                "winners": winners,
                "costs": {
                    rep.name: weighted_cost(rep, n, T, op_weight) for rep in reps
                },
            }
        )
    return rows


def schedule_switches(rows: Sequence[dict]) -> list[dict]:
    """Compress an argmin schedule into runs of constant winner sets."""
    runs: list[dict] = []
    for row in rows:
        key = tuple(row["winners"])
        if not runs or runs[-1]["winners"] != list(key):
            runs.append(
                {
                    "start_n": row["n"],
                    "end_n": row["n"],
                    "winners": list(key),
                    "min_cost": row["min_cost"],
                }
            )
        else:
            runs[-1]["end_n"] = row["n"]
    return runs


def pairwise_crossings(
    reps: Sequence[Representation],
    T: int = 0,
    op_weight: int | Fraction = Fraction(0),
) -> list[dict]:
    """All nonnegative real n where two distinct-slope schemes tie."""
    comps = {rep.name: affine_components(rep, T, op_weight) for rep in reps}
    crossings = []
    n_reps = len(reps)
    for i in range(n_reps):
        for j in range(i + 1, n_reps):
            a = reps[i].name
            b = reps[j].name
            A_a, B_a = comps[a]
            A_b, B_b = comps[b]
            denom = B_a - B_b
            if denom == 0:
                continue
            x = (A_b - A_a) / denom
            if x >= 0:
                crossings.append({"n": x, "a": a, "b": b})
    crossings.sort(key=lambda row: (row["n"], row["a"], row["b"]))
    return crossings


def lower_envelope_slope_sequence(
    rows: Sequence[dict],
    reps: Sequence[Representation],
    T: int = 0,
    op_weight: int | Fraction = Fraction(0),
) -> list[Fraction]:
    """Per-copy slopes of a deterministic tie-broken argmin schedule.

    Ties are broken by choosing the winner with smallest B (then name).
    The resulting slope sequence is nonincreasing in n (lower envelope of
    affine functions is concave).
    """
    comps = {rep.name: affine_components(rep, T, op_weight) for rep in reps}
    slopes = []
    for row in rows:
        winner = min(row["winners"], key=lambda name: (comps[name][1], name))
        slopes.append(comps[winner][1])
    return slopes


def resource_vector(rep: Representation, n: int, T: int = 0) -> dict:
    """Explicit separation of all requested resource components for n copies."""
    return {
        "offline_program_bits": rep.program_bits,
        "offline_program_gates": rep.gates,
        "shared_encoder_bits": rep.shared_encoder_bits,
        "per_copy_state_bits": n * rep.state_bits,
        "per_copy_transition_output_table_bits": n * rep.table_bits,
        "per_copy_config_bits": n * rep.copy_config_bits,
        "per_copy_encoder_bits": n * rep.copy_encoder_bits,
        "compile_ops": rep.compile_ops,
        "online_ops": online_ops(rep, n, T),
        "storage_bits_total": storage_bits(rep, n),
        "pure_work_ops_total": pure_work_ops(rep, n, T),
    }


def per_rule_independent_choice(
    n_r: int,
    per_instance_table_bits: int,
    shared_program_bits: int,
    common_per_copy_bits: int = 0,
) -> dict:
    """Optimal sharing decision for copies of one distinct rule.

    Baseline stores the rule table in each copy; alternative stores it once as
    shared program. Common per-copy bits (state/encoder etc.) cancel but are
    included for explicit totals.

        baseline(n_r) = n_r * (per_instance_table_bits + common_per_copy_bits)
        shared(n_r)   = shared_program_bits + n_r * common_per_copy_bits

    Shared strictly wins iff n_r * per_instance_table_bits > shared_program_bits.
    """
    if n_r < 1:
        raise ValueError("n_r must be >= 1")
    baseline = Representation(
        "per_instance_table",
        table_bits=per_instance_table_bits,
        state_bits=common_per_copy_bits,
    )
    shared = Representation(
        "shared_program",
        program_bits=shared_program_bits,
        state_bits=common_per_copy_bits,
    )
    summary = threshold_summary(shared, baseline)
    winner = compare_at(shared, baseline, n_r)
    return {
        "n_r": n_r,
        "winner": winner,
        "cost_baseline": weighted_cost(baseline, n_r),
        "cost_shared": weighted_cost(shared, n_r),
        "threshold": summary,
    }


def multi_rule_independent_optimum(
    multiplicities: Sequence[int],
    per_instance_table_bits: int | Sequence[int],
    shared_program_bits: int | Sequence[int],
    common_per_copy_bits: int = 0,
) -> dict:
    """Sum of per-rule optimal choices for k independent distinct rules.

    Returns total optimal cost, number of rules for which the shared program
    is strictly chosen (ties counted separately), and per-rule records.
    """
    k = len(multiplicities)
    tables = (
        [per_instance_table_bits] * k
        if isinstance(per_instance_table_bits, int)
        else list(per_instance_table_bits)
    )
    programs = (
        [shared_program_bits] * k
        if isinstance(shared_program_bits, int)
        else list(shared_program_bits)
    )
    if len(tables) != k or len(programs) != k:
        raise ValueError("per-rule parameter sequences must have length k")
    records = []
    total = Fraction(0)
    strict_shared = 0
    ties = 0
    for n_r, table, program in zip(multiplicities, tables, programs):
        rec = per_rule_independent_choice(
            n_r, table, program, common_per_copy_bits
        )
        records.append(rec)
        total += min(rec["cost_baseline"], rec["cost_shared"])
        if rec["winner"] == "A":
            strict_shared += 1
        elif rec["winner"] == "tie":
            ties += 1
    return {
        "total_optimal_cost": total,
        "strict_shared_rule_count": strict_shared,
        "tie_rule_count": ties,
        "per_rule": records,
    }


def relocate_shared_to_copy(rep: Representation, bits: int) -> Representation:
    """Move `bits` of shared program storage to per-copy configuration bits."""
    if bits < 0 or bits > rep.program_bits:
        raise ValueError("bits must be in [0, program_bits]")
    return replace(
        rep,
        program_bits=rep.program_bits - bits,
        copy_config_bits=rep.copy_config_bits + bits,
    )


def relocation_delta(n: int, bits: int) -> int:
    """Storage increase caused by moving `bits` from shared to each copy."""
    if n < 0 or bits < 0:
        raise ValueError("n and bits must be nonnegative")
    return (n - 1) * bits


def two_part_mdl_length(model_bits: int, residual_bits: int) -> int:
    """Two-part MDL description length L(M) + L(D|M), exact fixed length."""
    if model_bits < 0 or residual_bits < 0:
        raise ValueError("lengths must be nonnegative")
    return model_bits + residual_bits


def two_part_mdl_for_copies(
    model_bits: int,
    residual_bits_per_copy: int,
    n: int,
) -> int:
    """Fixed-length two-part code for n independent per-copy residuals."""
    if n < 0:
        raise ValueError("n must be nonnegative")
    return two_part_mdl_length(model_bits, n * residual_bits_per_copy)


def mdl_affine_matches_storage(
    rep: Representation,
    n: int,
) -> tuple[int, int]:
    """Return (L(M), L(D|M)) in the pure-storage MDL correspondence.

    L(M) = shared program + shared encoder bits;
    L(D|M) = n * per-copy residual bits = state+table+config+encoder bits.
    The sum equals storage_bits(rep, n) exactly.
    """
    return shared_storage_bits(rep), n * per_copy_storage_bits(rep)


def rational_str(x: Fraction | int) -> str:
    """Canonical exact string for JSON output."""
    if isinstance(x, Fraction):
        return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
    return str(x)


def rational_record(x: Fraction | int) -> dict:
    """Exact numerator/denominator JSON record."""
    fx = as_fraction(x)
    return {"num": fx.numerator, "den": fx.denominator}
