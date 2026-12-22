"""run_all for lane `round9-renorm-adv`: independent adversarial replication of
the additive finite-horizon boundary-transducer rank theorem, its dyadic
compose->minimize criterion, temporal-blocking rank invariance and the declared
H1-H4 regime classification.

Deterministic and exact: GF(2) ranks, integer class counts, no sampling, no
floating point.  Writes `data/results.json` and `manifest.json`.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from experiments.round9_renorm_adv import core

BASE = Path(__file__).resolve().parent

COORD_RANK_W = tuple(core.COORD_RANK_GRID_W)
COORD_RANK_T = tuple(core.COORD_RANK_GRID_T)
COORD_COMPOSE_W = core.COORD_COMPOSE_W
COORD_COMPOSE_T = core.COORD_COMPOSE_T

BEHAVIOURAL_GRID = tuple((w, T) for w in (1, 2, 3, 4) for T in (0, 1, 2, 3)) + (
    (5, 0),
    (5, 1),
    (5, 2),
)
EXTENDED_RANK_W = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 16, 20, 24)
EXTENDED_RANK_T = (0, 1, 2, 3, 4, 5, 6, 8, 10, 12)
SENSITIVITY_W = range(1, 7)
SENSITIVITY_T = range(0, 5)
RING_W = range(1, 17)
RING_T = range(0, 11)
REFLECTING_W = range(1, 9)
REFLECTING_T = range(0, 7)
BLOCKING_W = (1, 2, 3, 4, 6, 8)
BLOCKING_TAU = (1, 2, 3, 4)
BLOCKING_L_MAX = 10
PRODUCT_PAIRS = ((1, 1), (1, 2), (2, 1), (2, 2), (1, 3), (3, 1))
PRODUCT_T = (0, 1, 2)
SUBMULT_W = range(1, 7)
SUBMULT_T = range(0, 5)


def _alpha(rule: int) -> int:
    a, _b, c, _e = core.affine_form(rule)
    return core.alpha_of(a, c)


def replicate_rank_theorem() -> Dict[str, object]:
    """Primary declared grid (w=1..10, T=0..8, all 16 affine rules)."""
    rules = core.affine_rules()
    checks = 0
    failures: List[Dict[str, object]] = []
    piecewise_failures: List[Dict[str, object]] = []
    class_assignments: Dict[str, List[int]] = {}
    for rule, (a, b, c, _e) in rules:
        alpha = core.alpha_of(a, c)
        class_assignments.setdefault(core.class_of(alpha), []).append(rule)
        for w in COORD_RANK_W:
            for T in COORD_RANK_T:
                got = core.observability_rank(rule, w, T)
                expected = core.predicted_rank(alpha, w, T)
                checks += 1
                if got != expected:
                    failures.append({"rule": rule, "w": w, "T": T, "rank": got,
                                     "formula": expected})
                if expected != core.predicted_rank_piecewise(a, b, c, w, T):
                    piecewise_failures.append({"rule": rule, "w": w, "T": T})
    return {
        "grid": {"w": list(COORD_RANK_W), "T": list(COORD_RANK_T), "rules": len(rules)},
        "cases": checks,
        "failures": failures,
        "unified_vs_piecewise_failures": piecewise_failures,
        "rules_by_class": {k: sorted(v) for k, v in sorted(class_assignments.items())},
    }


def extended_rank_grid() -> Dict[str, object]:
    """Extension beyond the target grid (w up to 24, T up to 12)."""
    rules = core.affine_rules()
    cases = 0
    failures: List[Dict[str, object]] = []
    for rule, (a, _b, c, _e) in rules:
        alpha = core.alpha_of(a, c)
        for w in EXTENDED_RANK_W:
            for T in EXTENDED_RANK_T:
                cases += 1
                got = core.observability_rank(rule, w, T)
                expected = core.predicted_rank(alpha, w, T)
                if got != expected:
                    failures.append({"rule": rule, "w": w, "T": T, "rank": got,
                                     "formula": expected})
    return {
        "grid": {"w": list(EXTENDED_RANK_W), "T": list(EXTENDED_RANK_T),
                 "rules": len(rules)},
        "cases": cases,
        "failures": failures,
    }


def behavioural_replication() -> Dict[str, object]:
    """Exhaustive output-trace quotient (no linear algebra) vs 2^r."""
    cases = 0
    failures: List[Dict[str, object]] = []
    kernel_failures: List[Dict[str, object]] = []
    for rule, (a, _b, c, _e) in core.affine_rules():
        alpha = core.alpha_of(a, c)
        for w, T in BEHAVIOURAL_GRID:
            cases += 1
            quotient = core.behavioral_quotient(rule, w, T)
            rank = core.observability_rank(rule, w, T)
            if quotient["num_classes"] != 1 << rank or rank != core.predicted_rank(alpha, w, T):
                failures.append({"rule": rule, "w": w, "T": T,
                                 "classes": quotient["num_classes"],
                                 "expected_classes": 1 << core.predicted_rank(alpha, w, T)})
            kernel = core.kernel_quotient(rule, w, T)
            if kernel["classes"] != quotient["classes"]:
                kernel_failures.append({"rule": rule, "w": w, "T": T})
    return {
        "grid": [list(pair) for pair in BEHAVIOURAL_GRID],
        "cases": cases,
        "failures": failures,
        "kernel_partition_failures": kernel_failures,
    }


def difference_lemma_checks() -> Dict[str, object]:
    """Direct rule-table verification that F_R(x,u) ^ F_R(x',u) = A (x ^ x').

    Checks state-difference input/offset cancellation (target Lemma 1) for all
    16 affine rules, w = 1..4, every boundary mode, plus the clamped model.
    """
    report: Dict[str, object] = {"open": {"triples": 0, "failures": 0},
                                 "ring": {"triples": 0, "failures": 0},
                                 "reflecting": {"triples": 0, "failures": 0},
                                 "open_fixed_zero": {"triples": 0, "failures": 0},
                                 "clamped": {"triples": 0, "failures": 0}}
    for rule, _form in core.affine_rules():
        for w in (1, 2, 3, 4):
            rows = 1 << w
            for boundary in ("open", "ring", "reflecting", "open_fixed_zero"):
                inputs = 1 if boundary == "open_fixed_zero" else core.INPUT_ALPHABET
                report[boundary]["triples"] += rows * rows * inputs
                report[boundary]["failures"] += core.verify_difference_lemma(
                    rule, w, boundary
                )
            report["clamped"]["triples"] += rows * rows * core.INPUT_ALPHABET
            report["clamped"]["failures"] += core.verify_difference_lemma_clamped(rule, w)
    return report


def affine_constant_and_centre_independence() -> Dict[str, object]:
    """b and the affine constant e must not affect the quotient rank."""
    cases = 0
    failures: List[Dict[str, object]] = []
    for rule, (a, b, c, e) in core.affine_rules():
        alpha = core.alpha_of(a, c)
        _ = (b, e)
        for w in tuple(COORD_RANK_W)[:6]:
            for T in (0, 1, 2, 3):
                cases += 1
                if core.observability_rank(rule, w, T) != core.predicted_rank(alpha, w, T):
                    failures.append({"rule": rule, "w": w, "T": T})
    return {"cases": cases, "failures": failures}


def unbounded_horizon_replication() -> Dict[str, object]:
    """Target claim ADD-C4: T -> infinity quotient rank equals 1 at w=1,
    min(w,2) for alpha=0, and w otherwise (reproduced by partition refinement)."""
    cases = 0
    failures: List[Dict[str, object]] = []
    for rule, (a, _b, c, _e) in core.affine_rules():
        alpha = core.alpha_of(a, c)
        for w in range(1, 7):
            cases += 1
            quotient = core.full_horizon_quotient(rule, w)
            expected = 1 << core.declared_unbounded_rank(w, alpha)
            if quotient["num_classes"] != expected or not quotient["is_power_of_two"]:
                failures.append({"rule": rule, "w": w,
                                 "classes": quotient["num_classes"],
                                 "expected_classes": expected})
    return {"grid": {"w": [1, 2, 3, 4, 5, 6]}, "cases": cases, "failures": failures}


def compose_minimize_replication() -> Dict[str, object]:
    rules = core.affine_rules()
    cases = 0
    strict_cases = 0
    criterion_failures: List[Dict[str, object]] = []
    submultiplicativity_failures: List[Dict[str, object]] = []
    theorem_failures: List[Dict[str, object]] = []
    sample_strict = None
    sample_equality = None
    boundary_case = None
    for rule, _form in rules:
        for w1 in COORD_COMPOSE_W:
            for w2 in COORD_COMPOSE_W:
                for T in COORD_COMPOSE_T:
                    record = core.compose_minimize(rule, w1, w2, T)
                    cases += 1
                    strict_cases += int(record["strict_compression"])
                    if record["strict_compression"]:
                        if sample_strict is None:
                            sample_strict = record
                    elif sample_equality is None:
                        sample_equality = record
                    if record["strict_compression"] != record["predicate_beta_less_than_w"]:
                        criterion_failures.append(record)
                    if record["predicate_beta_equals_w"] and record["compression_bits"] != 0:
                        criterion_failures.append(record)
                    if not record["submultiplicative"]:
                        submultiplicativity_failures.append(record)
                    if not record["global_matches_theorem"]:
                        theorem_failures.append(record)
                    if boundary_case is None and record["predicate_beta_equals_w"]:
                        boundary_case = record
    witnesses = {}
    for name, (rule, w1, w2, T) in {
        "independent_cells_rule204_T1_2plus2": (204, 2, 2, 1),
        "one_sided_rule102_T2_4plus4": (102, 4, 4, 2),
        "two_sided_rule90_T1_4plus4": (90, 4, 4, 1),
    }.items():
        witnesses[name] = core.compose_minimize(rule, w1, w2, T)
    equality_witnesses = {}
    for name, (rule, w1, w2, T) in {
        "independent_cells_rule204_T0_1plus1": (204, 1, 1, 0),
        "one_sided_rule102_T0_1plus1": (102, 1, 1, 0),
        "two_sided_rule90_T1_2plus2": (90, 2, 2, 1),
    }.items():
        equality_witnesses[name] = core.compose_minimize(rule, w1, w2, T)
    submult_cases = 0
    submult_failures = 0
    for rule, _form in rules:
        for w1 in SUBMULT_W:
            for w2 in SUBMULT_W:
                for T in SUBMULT_T:
                    submult_cases += 1
                    record = core.compose_minimize(rule, w1, w2, T)
                    if not record["submultiplicative"] or not record["global_matches_theorem"]:
                        submult_failures += 1
    return {
        "grid": {"w1_w2": list(COORD_COMPOSE_W), "T": list(COORD_COMPOSE_T),
                 "rules": len(rules)},
        "cases": cases,
        "strict_compression_cases": strict_cases,
        "criterion_failures": criterion_failures[:5],
        "criterion_failure_count": len(criterion_failures),
        "submultiplicativity_failures": submultiplicativity_failures[:5],
        "global_theorem_failures": theorem_failures[:5],
        "sample_strict": sample_strict,
        "sample_equality": sample_equality,
        "beta_equals_w_witness": boundary_case,
        "strict_witnesses": witnesses,
        "equality_witnesses": equality_witnesses,
        "submultiplicativity_grid": {"w1_w2": list(SUBMULT_W), "T": list(SUBMULT_T),
                                     "cases": submult_cases, "failures": submult_failures},
        "own_horizon_fast_jump_witness": core.own_horizon_product(90, 4, 8, 0, 2),
    }


def product_realization_replication() -> Dict[str, object]:
    """Structural (rank-free) compose->minimize replay on small widths."""
    cases = 0
    strict = 0
    well_defined_failures: List[Dict[str, object]] = []
    submult_failures: List[Dict[str, object]] = []
    for rule, _form in core.affine_rules():
        for w1, w2 in PRODUCT_PAIRS:
            for T in PRODUCT_T:
                record = core.product_realization_check(rule, w1, w2, T)
                cases += 1
                strict += int(record["strict_compression"])
                if not record["replacement_invariance"]:
                    well_defined_failures.append(record)
                if not record["submultiplicative"]:
                    submult_failures.append(record)
    return {
        "grid": {"pairs": [list(p) for p in PRODUCT_PAIRS], "T": list(PRODUCT_T)},
        "cases": cases,
        "strict_compression_cases": strict,
        "replacement_invariance_failures": well_defined_failures[:5],
        "replacement_invariance_failure_count": len(well_defined_failures),
        "submultiplicativity_failure_count": len(submult_failures),
    }


def temporal_blocking_replication() -> Dict[str, object]:
    """Theorem 2: full-output tau-blocking preserves the horizon row span."""
    L_values = {
        tau: sorted({v for v in (1, 2, 3, tau, 2 * tau, 3 * tau, tau + 1)
                     if v <= BLOCKING_L_MAX})
        for tau in BLOCKING_TAU
    }
    cases = 0
    rank_failures: List[Dict[str, object]] = []
    span_failures: List[Dict[str, object]] = []
    for rule, _form in core.affine_rules():
        for w in BLOCKING_W:
            for tau in BLOCKING_TAU:
                for L in L_values[tau]:
                    cases += 1
                    blocked = core.blocked_observation_rows(rule, w, tau, L)
                    one_step = core.observation_rows(rule, w, L - 1)
                    if core.gf2_rank(blocked) != core.gf2_rank(one_step):
                        rank_failures.append({"rule": rule, "w": w, "tau": tau, "L": L})
                    if not core.span_equal(blocked, one_step):
                        span_failures.append({"rule": rule, "w": w, "tau": tau, "L": L})
    behavioural_cases = 0
    behavioural_failures: List[Dict[str, object]] = []
    for rule, _form in core.affine_rules():
        for w in (1, 2, 3):
            for tau, blocks in ((1, 1), (1, 2), (1, 3), (2, 1), (2, 2)):
                behavioural_cases += 1
                blocked_q = core.blocked_behavioral_quotient(rule, w, tau, blocks)
                one_step_q = core.behavioral_quotient(rule, w, blocks * tau - 1)
                if blocked_q["classes"] != one_step_q["classes"]:
                    behavioural_failures.append(
                        {"rule": rule, "w": w, "tau": tau, "blocks": blocks}
                    )
    dropped_full = core.gf2_rank(core.blocked_observation_rows(102, 4, 2, 4, keep="full"))
    dropped_edges = core.gf2_rank(
        core.blocked_observation_rows(102, 4, 2, 4, keep="block_edges")
    )
    return {
        "grid": {"w": list(BLOCKING_W), "tau": list(BLOCKING_TAU),
                 "L_by_tau": {str(k): v for k, v in L_values.items()},
                 "L_max": BLOCKING_L_MAX},
        "cases": cases,
        "rank_failures": rank_failures[:5],
        "rank_failure_count": len(rank_failures),
        "span_failures": span_failures[:5],
        "span_failure_count": len(span_failures),
        "behavioural_blocking": {"cases": behavioural_cases,
                                 "failures": behavioural_failures[:5],
                                 "failure_count": len(behavioural_failures)},
        "dropped_intrablock_witness": {
            "rule": 102,
            "w": 4,
            "tau": 2,
            "L": 4,
            "full_output_rank": dropped_full,
            "block_edge_only_rank": dropped_edges,
            "intrablock_output_dropped_strictly": bool(dropped_edges < dropped_full),
        },
        "cost_example_rule90_w8_L8_T7": [
            core.cost_vector(90, 8, 7, tau) for tau in (1, 2, 4, 8)
        ],
    }


def sensitivity_scan(label: str, **kwargs) -> Dict[str, object]:
    """Count cases where an alternative convention breaks the declared formula."""
    total = 0
    mismatches = 0
    witness = None
    for rule, _form in core.affine_rules():
        alpha = _alpha(rule)
        for w in SENSITIVITY_W:
            for T in SENSITIVITY_T:
                total += 1
                got = core.observability_rank(rule, w, T, **kwargs)
                expected = core.predicted_rank(alpha, w, T)
                if got != expected:
                    mismatches += 1
                    if witness is None:
                        witness = {"rule": rule, "w": w, "T": T, "rank": got,
                                   "formula": expected}
    return {"label": label, "cases": total, "mismatches": mismatches, "witness": witness}


def boundary_scan(boundary: str, widths, horizons) -> Dict[str, object]:
    total = 0
    mismatches = 0
    witness = None
    for rule, _form in core.affine_rules():
        alpha = _alpha(rule)
        for w in widths:
            for T in horizons:
                total += 1
                got = core.observability_rank(rule, w, T, boundary=boundary)
                expected = core.predicted_rank(alpha, w, T)
                if got != expected:
                    mismatches += 1
                    if witness is None:
                        witness = {"rule": rule, "w": w, "T": T, "rank": got,
                                   "formula": expected}
    return {"boundary": boundary, "cases": total, "mismatches": mismatches,
            "witness": witness}


def named_witnesses() -> Dict[str, object]:
    """The exact counterexample witnesses declared by the target lanes."""
    specs = {
        "next_edge_rule90_w3_T0": (90, 3, 0, {"output": "next_edge"}),
        "next_edge_rule0_w2_T0": (0, 2, 0, {"output": "next_edge"}),
        "left_only_rule102_w2_T0": (102, 2, 0, {"output": "left_only"}),
        "full_state_rule90_w4_T0": (90, 4, 0, {"output": "full_state"}),
        "clamped_rule90_w4_T1": (90, 4, 1, {"clamped": True}),
    }
    out: Dict[str, object] = {}
    for name, (rule, w, T, kwargs) in specs.items():
        out[name] = {
            "rule": rule,
            "w": w,
            "T": T,
            "convention": kwargs,
            "actual_rank": core.observability_rank(rule, w, T, **kwargs),
            "formula_rank": core.predicted_rank(_alpha(rule), w, T),
        }
    return out


def initial_state_scan() -> Dict[str, object]:
    cases = 0
    differs = 0
    same = 0
    witnesses: List[Dict[str, object]] = []
    for rule, _form in core.affine_rules():
        for w in (1, 2, 3, 4):
            for T in (0, 1, 2):
                cases += 1
                record = core.background_quotient(rule, w, T)
                record["rule"] = rule
                record["w"] = w
                record["T"] = T
                if record["differs_from_all_rows"]:
                    differs += 1
                    if len(witnesses) < 3:
                        witnesses.append(record)
                else:
                    same += 1
    named = core.background_quotient(204, 4, 0)
    return {
        "grid": {"w": [1, 2, 3, 4], "T": [0, 1, 2]},
        "cases": cases,
        "differs_from_all_rows": differs,
        "equals_all_rows": same,
        "sample_witnesses": witnesses,
        "named_witness_rule204_w4_T0": named,
        "reachable_rows_rule204_w4_T0": core.reachable_rows(204, 4, 0, steps=1),
    }


def horizon_convention_note() -> Dict[str, object]:
    """The formula counts T transition steps and T+1 edge readouts; shifting the
    observation window changes the count by alpha per step."""
    w = 8
    rows = []
    for T in (0, 1, 2, 3):
        rows.append(
            {
                "w": w,
                "T_transitions": T,
                "rank_y0_to_yT": core.observability_rank(90, w, T),
                "rank_y0_to_yT_minus_1": (
                    core.observability_rank(90, w, T - 1) if T >= 1 else 0
                ),
                "formula_min_w_2T_plus_2": core.predicted_rank(2, w, T),
            }
        )
    return {
        "rule": 90,
        "alpha": 2,
        "note": "observing y_0..y_T under T boundary inputs gives "
                "r = min(w, alpha*T + 2); dropping the readout y_T gives "
                "min(w, alpha*T). The readout window is part of the declared "
                "interface, not a detail.",
        "rows": rows,
    }


def non_affine_scope_check() -> Dict[str, object]:
    """Scope boundary: the formula is a statement about affine rules only.

    For every one of the 240 nonlinear rules the horizon-T behavioural quotient
    is computed exhaustively from the rule table at w = 1..3, T = 0..1 and its
    class count is compared with the affine closed form 2^{min(w,alpha*T+2)}
    for every alpha in {0,1,2}.  Recorded to show the replica is not a
    coincidence of the affine scan, and to bound the replicated claim.
    """
    affine = {rule for rule, _form in core.affine_rules()}
    points = tuple((w, T) for w in (1, 2, 3) for T in (0, 1))
    non_power_of_two = 0
    matches_some_alpha = 0
    no_alpha_match = 0
    witness_non_power = None
    witness_no_match = None
    for rule in range(256):
        if rule in affine:
            continue
        counts = {}
        for w, T in points:
            counts[(w, T)] = core.behavioral_quotient(rule, w, T)["num_classes"]
        if any(c & (c - 1) for c in counts.values()):
            non_power_of_two += 1
            if witness_non_power is None:
                w, T = next(p for p, c in counts.items() if c & (c - 1))
                witness_non_power = {"rule": rule, "w": w, "T": T,
                                     "classes": counts[(w, T)]}
        matched = False
        for alpha in (0, 1, 2):
            if all(counts[(w, T)] == 1 << core.predicted_rank(alpha, w, T)
                   for w, T in points):
                matched = True
                break
        if matched:
            matches_some_alpha += 1
        else:
            no_alpha_match += 1
            if witness_no_match is None:
                witness_no_match = {
                    "rule": rule,
                    "counts": {f"w{w}_T{T}": counts[(w, T)] for w, T in points},
                }
    return {
        "grid": {"w": [1, 2, 3], "T": [0, 1]},
        "non_affine_rules": 256 - len(affine),
        "class_count_not_power_of_two": non_power_of_two,
        "witness_class_count_not_power_of_two": witness_non_power,
        "matches_some_affine_alpha_on_grid": matches_some_alpha,
        "matches_no_affine_alpha_on_grid": no_alpha_match,
        "witness_no_affine_alpha_match": witness_no_match,
        "note": "bounded exact check: nonlinear quotients can have non-power-of-two "
                "state counts, so the affine closed form is not a nonlinear result",
    }


def build_results() -> Dict[str, object]:
    rank = replicate_rank_theorem()
    return {
        "lane": "round9-renorm-adv",
        "model": (
            "affine radius-one ECA over GF(2); open width-w block, state "
            "x_t in GF(2)^w, boundary input u_t=(u_L,u_R), current-edge output "
            "y_t=(x_{t,0},x_{t,w-1}), all rows initial, horizon observations "
            "y_0..y_T; exact GF(2)/integer arithmetic"
        ),
        "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
        "affine_rules": core.affine_partition(),
        "replication": {
            "rank_grid": rank,
            "extended_rank_grid": extended_rank_grid(),
            "behavioural_quotient": behavioural_replication(),
            "unbounded_horizon": unbounded_horizon_replication(),
            "difference_lemma": difference_lemma_checks(),
            "b_and_e_independence": affine_constant_and_centre_independence(),
        },
        "compose_minimize": compose_minimize_replication(),
        "product_realization": product_realization_replication(),
        "temporal_blocking": temporal_blocking_replication(),
        "regimes": core.regime_tables(),
        "adversarial": {
            "output_conventions": [
                sensitivity_scan("next_edge", output="next_edge"),
                sensitivity_scan("left_only", output="left_only"),
                sensitivity_scan("full_state", output="full_state"),
            ],
            "boundary_models": [
                boundary_scan("open_fixed_zero", SENSITIVITY_W, SENSITIVITY_T),
                boundary_scan("ring", RING_W, RING_T),
                boundary_scan("reflecting", REFLECTING_W, REFLECTING_T),
                sensitivity_scan("clamped_dirichlet", clamped=True),
            ],
            "named_witnesses": named_witnesses(),
            "initial_state_set": initial_state_scan(),
            "horizon_convention": horizon_convention_note(),
            "non_affine_scope": non_affine_scope_check(),
        },
        "target_manifest_verification": core.verify_target_manifests(),
        "coord_horizon_reproduction": core.compare_coord_horizon(),
    }


def main() -> None:
    results = build_results()
    data_dir = BASE / "data"
    data_dir.mkdir(exist_ok=True)
    results_path = data_dir / "results.json"
    results_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    sources = {}
    for rel in (
        "experiments/round9_renorm_adv/__init__.py",
        "experiments/round9_renorm_adv/core.py",
        "experiments/round9_renorm_adv/run_all.py",
        "experiments/round9_renorm_adv/notes.md",
        "experiments/round9_renorm_adv/claims.tsv",
        "tests/test_round9_renorm_adv.py",
    ):
        path = core.ROOT / rel
        if path.exists():
            sources[rel] = core.sha256_of(path)
    manifest = {
        "lane": "round9_renorm_adv",
        "results_file": "data/results.json",
        "results_sha256": core.sha256_of(results_path),
        "source_sha256": sources,
        "command": "python3 -m experiments.round9_renorm_adv.run_all",
        "parameters": {
            "rank_grid": {"w": list(COORD_RANK_W), "T": list(COORD_RANK_T)},
            "extended_rank_grid": {"w": list(EXTENDED_RANK_W), "T": list(EXTENDED_RANK_T)},
            "behavioural_grid": [list(p) for p in BEHAVIOURAL_GRID],
            "compose_grid": {"w1_w2": list(COORD_COMPOSE_W), "T": list(COORD_COMPOSE_T)},
            "product_realization": {"pairs": [list(p) for p in PRODUCT_PAIRS],
                                    "T": list(PRODUCT_T)},
            "submultiplicativity_grid": {"w1_w2": list(SUBMULT_W), "T": list(SUBMULT_T)},
            "temporal_blocking": {"w": list(BLOCKING_W), "tau": list(BLOCKING_TAU),
                                  "L_max": BLOCKING_L_MAX},
            "regimes": {"k_range": [0, core.K_RANGE],
                        "exact_rank_k_range": [0, core.EXACT_RANK_K]},
            "sensitivity_grid": {"w": list(SENSITIVITY_W), "T": list(SENSITIVITY_T)},
            "ring_grid": {"w": list(RING_W), "T": list(RING_T)},
            "reflecting_grid": {"w": list(REFLECTING_W), "T": list(REFLECTING_T)},
        },
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    summary = {
        "rank_cases": results["replication"]["rank_grid"]["cases"],
        "rank_failures": len(results["replication"]["rank_grid"]["failures"]),
        "compose_cases": results["compose_minimize"]["cases"],
        "strict_compression_cases": results["compose_minimize"]["strict_compression_cases"],
        "blocking_cases": results["temporal_blocking"]["cases"],
        "coord_horizon_exact_match": results["coord_horizon_reproduction"].get("exact_match"),
    }
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
