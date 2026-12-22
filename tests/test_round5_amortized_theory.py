"""Tests for Round 5 lane 1: amortized shared-program realization economics.

Covers exact affine identities, integer threshold classification, relocation
and encoder accounting, the 4-state -> 2-state witness, independent multi-rule
thresholds, exhaustive circuit/BDD finite certificates, structural sharing and
switch windows, space-time/compile thresholds, two-part MDL comparison, and
committed artifact/manifest/claim checks.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest

from experiments.round5_amortized_theory import boolean as B
from experiments.round5_amortized_theory import model as M
from experiments.round5_amortized_theory import run_all as RUN
from experiments.round5_amortized_theory import witnesses as W

LANE_DIR = ROOT / "experiments/round5_amortized_theory"
RESULTS_PATH = LANE_DIR / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
NOTES_PATH = LANE_DIR / "notes.md"


def _frac(rec) -> Fraction:
    if isinstance(rec, dict):
        return Fraction(rec["num"], rec["den"])
    return Fraction(rec)


@pytest.fixture(scope="module")
def results() -> dict:
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def circuit3() -> dict:
    return W.circuit3_table()


@pytest.fixture(scope="module")
def bdd3() -> dict:
    return W.bdd3_table()


# ---------------------------------------------------------------------------
# Model and threshold algebra
# ---------------------------------------------------------------------------

def test_affine_decomposition_identities():
    reps = [
        M.Representation("a", program_bits=6, state_bits=1),
        M.Representation("b", program_bits=8, state_bits=1, table_bits=8),
        M.Representation(
            "c",
            program_bits=4,
            shared_encoder_bits=2,
            state_bits=2,
            copy_config_bits=1,
            copy_encoder_bits=3,
            gates=4,
            compile_ops=Fraction(3),
            runtime_ops=Fraction(2),
        ),
        M.Representation(
            "d",
            program_bits=10,
            state_bits=1,
            table_bits=5,
            runtime_ops=Fraction(1, 3),
            compile_ops=Fraction(5),
        ),
    ]
    for rep in reps:
        for T in (0, 1, 3):
            for w in (Fraction(0), Fraction(1, 2), Fraction(1), Fraction(2)):
                A, Bv = M.affine_components(rep, T, w)
                assert A == rep.program_bits + rep.shared_encoder_bits + w * rep.compile_ops
                assert Bv == (
                    rep.state_bits
                    + rep.table_bits
                    + rep.copy_config_bits
                    + rep.copy_encoder_bits
                    + w * T * rep.runtime_ops
                )
                for n in range(0, 9):
                    c = M.weighted_cost(rep, n, T, w)
                    assert c == A + n * Bv
                    assert c == M.storage_bits(rep, n) + w * M.pure_work_ops(rep, n, T)
                    if n >= 1:
                        assert M.marginal_cost(rep, T, w) == c - M.weighted_cost(
                            rep, n - 1, T, w
                        )
                        assert M.normalized_cost(rep, n, T, w) * n == c
                    vec = M.resource_vector(rep, n, T)
                    assert vec["storage_bits_total"] == M.storage_bits(rep, n)
                    assert vec["pure_work_ops_total"] == M.pure_work_ops(rep, n, T)
                    assert vec["per_copy_state_bits"] == n * rep.state_bits
                    assert (
                        vec["per_copy_transition_output_table_bits"]
                        == n * rep.table_bits
                    )
                    assert vec["offline_program_gates"] == rep.gates
        # fixed-cost share edge cases
        if rep.program_bits + rep.shared_encoder_bits + rep.compile_ops > 0:
            assert M.fixed_cost_share(rep, 1) > M.fixed_cost_share(rep, 10)
    # Normalization invariance at fixed n.
    for a in reps:
        for b in reps:
            for n in range(1, 10):
                ca = M.weighted_cost(a, n, 1, Fraction(1, 2))
                cb = M.weighted_cost(b, n, 1, Fraction(1, 2))
                assert (ca < cb) == (ca / n < cb / n)
                assert (ca == cb) == (ca / n == cb / n)
    # Zero representation has zero fixed-cost share.
    zero = M.Representation("zero")
    assert M.fixed_cost_share(zero, 3) == 1


def test_threshold_summary_matches_brute_force():
    reps = [
        M.Representation("p0s0", program_bits=0, state_bits=0, runtime_ops=Fraction(2)),
        M.Representation("p10s1", program_bits=10, state_bits=1, runtime_ops=Fraction(1)),
        M.Representation(
            "p9s1",
            program_bits=9,
            shared_encoder_bits=0,
            state_bits=1,
            runtime_ops=Fraction(1),
        ),
        M.Representation("p0s5", state_bits=5, runtime_ops=Fraction(1)),
        M.Representation("p8s1", program_bits=8, state_bits=1),
        M.Representation(
            "mixed",
            program_bits=4,
            shared_encoder_bits=2,
            state_bits=2,
            copy_encoder_bits=1,
            compile_ops=Fraction(3),
            runtime_ops=Fraction(2),
        ),
    ]
    for a in reps:
        for b in reps:
            if a.name == b.name:
                continue
            for T in (0, 1, 2):
                for w in (Fraction(0), Fraction(1, 2), Fraction(1)):
                    summary = M.threshold_summary(a, b, T, w)
                    dP = summary["delta_program_bits"]
                    dS = summary["delta_copy_saving_bits"]
                    first_a = None
                    last_a = None
                    first_b = None
                    last_b = None
                    for n in range(1, 81):
                        actual = M.compare_at(a, b, n, T, w)
                        predicted = (
                            "A" if n * dS > dP else ("B" if n * dS < dP else "tie")
                        )
                        assert actual == predicted
                        if actual == "A":
                            first_a = n if first_a is None else first_a
                            last_a = n
                        elif actual == "B":
                            first_b = n if first_b is None else first_b
                            last_b = n
                    if summary["first_strict_a_n"] is not None:
                        assert summary["first_strict_a_n"] == first_a
                    if summary["last_strict_a_n"] is not None:
                        assert summary["last_strict_a_n"] == last_a
                    if summary["first_strict_b_n"] is not None:
                        assert summary["first_strict_b_n"] == first_b
                    if summary["last_strict_b_n"] is not None:
                        assert summary["last_strict_b_n"] == last_b
                    if summary["relation"] in ("A_wins_all_n_ge_1", "tie_all_n"):
                        assert summary["last_strict_a_n"] is None
                    if summary["relation"] in ("B_wins_all_n_ge_1", "tie_all_n"):
                        assert summary["last_strict_b_n"] is None
    # Explicit boundary cases: integer tie, noninteger crossover, finite prefix.
    tie_above = M.threshold_summary(
        M.Representation("A", program_bits=10, state_bits=1),
        M.Representation("B", state_bits=3),
    )
    assert tie_above["crossover_n"] == 5 and tie_above["crossover_integer"]
    assert tie_above["first_strict_a_n"] == 6 and tie_above["last_strict_b_n"] == 4
    nonint = M.threshold_summary(
        M.Representation("A", program_bits=9, state_bits=1),
        M.Representation("B", state_bits=3),
    )
    assert nonint["crossover_n"] == Fraction(9, 2)
    assert not nonint["crossover_integer"]
    assert nonint["first_strict_a_n"] == 5 and nonint["last_strict_b_n"] == 4
    finite_prefix = M.threshold_summary(
        M.Representation("A", program_bits=0, state_bits=5),
        M.Representation("B", program_bits=10, state_bits=1),
    )
    assert finite_prefix["crossover_n"] == Fraction(5, 2)
    assert finite_prefix["relation"] == "A_wins_below_crossover"
    assert finite_prefix["last_strict_a_n"] == 2
    assert finite_prefix["first_strict_b_n"] == 3
    finite_tie = M.threshold_summary(
        M.Representation("A", program_bits=0, state_bits=3),
        M.Representation("B", program_bits=8, state_bits=1),
    )
    assert finite_tie["crossover_n"] == 4 and finite_tie["crossover_integer"]
    assert finite_tie["last_strict_a_n"] == 3
    assert finite_tie["first_strict_b_n"] == 5
    equal_slope = M.threshold_summary(
        M.Representation("A", program_bits=2, state_bits=3),
        M.Representation("B", program_bits=5, state_bits=3),
    )
    assert equal_slope["relation"] == "A_wins_all_n_ge_1"
    equal = M.threshold_summary(
        M.Representation("A", program_bits=2, state_bits=3),
        M.Representation("B", program_bits=2, state_bits=3),
    )
    assert equal["relation"] == "tie_all_n"
    # Pairwise crossings includes the exact rational ties.
    crossings = M.pairwise_crossings(
        [
            M.Representation("A", program_bits=10, state_bits=1),
            M.Representation("B", state_bits=3),
            M.Representation("C", program_bits=9, state_bits=1),
        ]
    )
    xs = {row["n"] for row in crossings}
    assert Fraction(5) in xs and Fraction(9, 2) in xs


def test_lower_envelope_slopes_nonincreasing():
    reps = [
        M.Representation("A", program_bits=0, state_bits=6),
        M.Representation("B", program_bits=10, state_bits=3),
        M.Representation("C", program_bits=20, state_bits=1),
        M.Representation(
            "D",
            program_bits=8,
            shared_encoder_bits=4,
            state_bits=2,
            compile_ops=Fraction(3),
            runtime_ops=Fraction(2),
        ),
    ]
    for T in (0, 1, 2):
        for w in (Fraction(0), Fraction(1, 2)):
            rows = M.argmin_schedule(reps, range(1, 80), T, w)
            slopes = M.lower_envelope_slope_sequence(rows, reps, T, w)
            assert all(slopes[i] >= slopes[i + 1] for i in range(len(slopes) - 1))
            for row in rows:
                direct = min(
                    M.weighted_cost(rep, row["n"], T, w) for rep in reps
                )
                assert row["min_cost"] == direct
                assert row["winners"] == sorted(
                    rep.name
                    for rep in reps
                    if M.weighted_cost(rep, row["n"], T, w) == row["min_cost"]
                )
            runs = M.schedule_switches(rows)
            assert runs[0]["start_n"] == 1 and runs[-1]["end_n"] == 79
            for left, right in zip(runs, runs[1:]):
                assert left["end_n"] + 1 == right["start_n"]
    # A constructed two-way tie: A=10+n, B=0+3n tie at n=5.
    reps_tie = [
        M.Representation("A", program_bits=10, state_bits=1),
        M.Representation("B", state_bits=3),
    ]
    best, winners = M.min_over_schemes(reps_tie, 5)
    assert best == 15 and winners == ["A", "B"]
    best4, winners4 = M.min_over_schemes(reps_tie, 4)
    assert best4 == 12 and winners4 == ["B"]


# ---------------------------------------------------------------------------
# Relocation, identical-table sharing and encoder accounting
# ---------------------------------------------------------------------------

def test_relocation_and_identical_table_identities():
    reps = [
        M.Representation("r1", program_bits=6, state_bits=1),
        M.Representation("r2", program_bits=10, shared_encoder_bits=2, state_bits=3),
    ]
    for rep in reps:
        for x in range(rep.program_bits + 1):
            moved = M.relocate_shared_to_copy(rep, x)
            for n in range(1, 10):
                assert M.storage_bits(moved, n) - M.storage_bits(rep, n) == (
                    n - 1
                ) * x == M.relocation_delta(n, x)
                if n == 1:
                    assert M.storage_bits(moved, 1) == M.storage_bits(rep, 1)
    # Identical tables: shared wins exactly for n >= 2, ties at n=1.
    payload = W.sharing_identical_table_examples()
    assert len(payload["cases"]) == 9
    for case in payload["cases"]:
        T, s = case["T"], case["s"]
        per = M.Representation("per", state_bits=s, table_bits=T)
        shared = M.Representation("shared", program_bits=T, state_bits=s)
        assert M.compare_at(shared, per, 1) == "tie"
        for n in range(2, 6):
            assert M.compare_at(shared, per, n) == "A"
            assert M.storage_bits(per, n) - M.storage_bits(shared, n) == (n - 1) * T
        assert case["threshold"]["first_strict_a_n"] == 2
        per_name = f"per_instance_T{T}_s{s}"
        shared_name = f"shared_T{T}_s{s}"
        assert case["winners_n1_to_n4"][0] == sorted([per_name, shared_name])
        assert all(row == [shared_name] for row in case["winners_n1_to_n4"][1:])
    # Selector-cost variant: sharing wins iff n*(T-c) > P.
    T, c, P = 8, 1, 20
    per = M.Representation("per", table_bits=T)
    shared = M.Representation("shared", program_bits=P, copy_config_bits=c)
    for n in range(1, 12):
        predicted = "A" if n * (T - c) > P else ("tie" if n * (T - c) == P else "B")
        assert M.compare_at(shared, per, n) == predicted
    # Encoder formula: state/table minimization vs full baseline.
    for w_full, Lf, s_min, Lm, P, Esh, e in [
        (2, 20, 1, 6, 0, 4, 0),
        (2, 20, 1, 6, 6, 4, 0),
        (2, 20, 1, 6, 6, 0, 4),
        (2, 20, 1, 6, 6, 4, 4),
    ]:
        full = M.Representation("full", state_bits=w_full, table_bits=Lf)
        mini = M.Representation(
            "mini",
            program_bits=P,
            shared_encoder_bits=Esh,
            state_bits=s_min,
            table_bits=Lm,
            copy_encoder_bits=e,
        )
        delta = (w_full + Lf) - (s_min + e)
        for n in range(1, 20):
            lhs = M.storage_bits(mini, n) < M.storage_bits(full, n)
            rhs = n * delta > P + Esh
            assert lhs == rhs


# ---------------------------------------------------------------------------
# State-machine witness and its exact thresholds
# ---------------------------------------------------------------------------

def test_state_machine_quotient_and_tables():
    w = W.build_state_machine_witness()
    assert w["raw_states"] == 4 and w["min_states"] == 2
    assert w["raw_state_bits"] == 2 and w["min_state_bits"] == 1
    assert w["raw_transition_table_bits"] == 16
    assert w["raw_output_table_bits"] == 4
    assert w["raw_table_bits_total"] == 20
    assert w["raw_per_instance_full_bits"] == 22
    assert w["min_transition_table_bits"] == 4
    assert w["min_output_table_bits"] == 2
    assert w["min_table_bits_total"] == 6
    assert w["min_per_instance_full_bits"] == 7
    assert w["encoder_table_bits"] == 4
    assert w["congruence_checks"] == 8 and w["rollout_checks"] == 124
    assert w["circuits"]["raw_gates"] == 3
    assert w["circuits"]["raw_exact_min_gates"] == 3
    assert w["circuits"]["min_gates"] == 2
    assert w["circuits"]["min_exact_min_gates"] == 2
    # Independent congruence/transition verification from the raw tables.
    class_map = w["class_map"]
    raw_transition = {
        (int(k.split(",")[0]), int(k.split(",")[1])): v
        for k, v in w["raw_transition"].items()
    }
    raw_output = w["raw_output"]
    min_transition = {
        (int(k.split(",")[0]), int(k.split(",")[1])): v
        for k, v in w["min_transition"].items()
    }
    min_output = w["min_output"]
    for q in range(4):
        assert raw_output[q] == min_output[class_map[q]]
        for a in (0, 1):
            assert class_map[raw_transition[(q, a)]] == min_transition[
                (class_map[q], a)
            ]
    assert set(raw_output) == {0, 1}
    # Explicit circuit truth tables match transitions.
    for q in range(4):
        h, l = q >> 1, q & 1
        for a in (0, 1):
            assignment = h + 2 * l + 4 * a
            nq = raw_transition[(q, a)]
            assert (w["circuits"]["raw_output_truth_tables"][0] >> assignment) & 1 == (
                nq >> 1
            ) & 1
            assert (w["circuits"]["raw_output_truth_tables"][1] >> assignment) & 1 == (
                nq & 1
            )
    # Minimal XNOR circuit.
    for s in (0, 1):
        for a in (0, 1):
            assignment = s + 2 * a
            assert (
                w["circuits"]["min_output_truth_tables"][0] >> assignment
            ) & 1 == min_transition[(s, a)]


def test_state_machine_accounting_thresholds():
    acc = W.state_machine_accounting_variants()
    th = acc["thresholds_vs_full_state_on_the_fly"]
    expectations = {
        "min_shared_table_free_wiring_encoder": ("A_wins_above_crossover", 6, 7),
        "min_shared_encoder_no_table": ("A_wins_above_crossover", 4, 5),
        "min_shared_table_shared_encoder": ("A_wins_above_crossover", 10, 11),
        "min_shared_circuit_shared_encoder_cgate3": (
            "A_wins_above_crossover",
            10,
            11,
        ),
    }
    for name, (relation, cross, first) in expectations.items():
        assert th[name]["relation"] == relation
        assert th[name]["crossover_n"] == cross
        assert th[name]["first_strict_a_n"] == first
    assert th["min_shared_table_per_copy_encoder"]["relation"] == "B_wins_all_n_ge_1"
    assert th["per_instance_min_table_with_copy_encoder"]["relation"] == "B_wins_all_n_ge_1"
    assert th["per_instance_min_table"]["relation"] == "B_wins_all_n_ge_1"
    assert th["per_instance_raw_table"]["relation"] == "B_wins_all_n_ge_1"
    # Against the raw per-instance table, the minimized schemes win at n=1.
    raw_th = acc["thresholds_vs_per_instance_raw_table"]
    assert raw_th["per_instance_min_table"]["relation"] == "A_wins_all_n_ge_1"
    assert raw_th["min_shared_table_per_copy_encoder"]["first_strict_a_n"] == 1
    assert raw_th["per_instance_min_table_with_copy_encoder"]["relation"] == "A_wins_all_n_ge_1"
    runs = acc["schedule_storage_runs"]
    assert [(r["start_n"], r["end_n"], r["winners"]) for r in runs] == [
        (1, 9, ["full_state_on_the_fly"]),
        (10, 10, ["full_state_on_the_fly", "min_shared_table_shared_encoder"]),
        (11, 15, ["min_shared_table_shared_encoder"]),
    ]
    # Brute-check key n values against formulas.
    full = M.Representation("full", state_bits=2, runtime_ops=Fraction(3))
    shared = M.Representation(
        "shared",
        program_bits=6,
        shared_encoder_bits=4,
        state_bits=1,
        runtime_ops=Fraction(1),
    )
    for n in range(1, 20):
        assert M.storage_bits(shared, n) == 10 + n
        assert M.storage_bits(full, n) == 2 * n
        expected = "A" if 10 + n < 2 * n else ("tie" if 10 + n == 2 * n else "B")
        assert M.compare_at(shared, full, n) == expected
    # Weighted T=1,w=1: full=5n, shared=10+2n -> first win n=4.
    weighted_runs = acc["weighted_runs"]
    assert [(r["start_n"], r["end_n"], r["winners"]) for r in weighted_runs] == [
        (1, 3, ["full_state_on_the_fly"]),
        (4, 15, ["min_shared_table_shared_encoder"]),
    ]
    for n in range(1, 12):
        cf = M.weighted_cost(full, n, 1, Fraction(1))
        cs = M.weighted_cost(shared, n, 1, Fraction(1))
        assert cf == 5 * n and cs == 10 + 2 * n
        assert (cs < cf) == (n * (1 + 2 * 1 * 1) > 10)


# ---------------------------------------------------------------------------
# Multi-rule and flat-table accounting
# ---------------------------------------------------------------------------

def test_multi_rule_independent_thresholds():
    rec = M.per_rule_independent_choice(3, 8, 16)
    assert rec["winner"] == "A"
    assert rec["cost_baseline"] == 24 and rec["cost_shared"] == 16
    assert rec["threshold"]["crossover_n"] == 2
    assert M.per_rule_independent_choice(2, 8, 16)["winner"] == "tie"
    assert M.per_rule_independent_choice(1, 8, 16)["winner"] == "B"
    payload = W.multi_rule_independent_example()
    assert payload["threshold_value"] == 12
    winners = {
        row["k"]: row["per_rule_winner"] for row in payload["rows_for_divisors_of_n"]
    }
    assert winners == {
        1: "A",
        2: "A",
        3: "A",
        4: "A",
        6: "A",
        8: "A",
        12: "tie",
        24: "B",
    }
    mixed = payload["mixed_example"]
    assert mixed["per_rule_winners"] == ["A", "B", "A", "A"]
    assert mixed["strict_shared_rule_count"] == 3
    assert mixed["total_optimal_cost"] == 56
    # Brute sum of independent minima.
    mults = [3, 1, 8, 12]
    total = 0
    for m in mults:
        total += min(m * 8, 16 + m * 0)
    assert total == mixed["total_optimal_cost"]
    # Changing another rule's multiplicity does not change this rule's winner.
    for m in (5, 7, 20):
        assert M.per_rule_independent_choice(m, 8, 16)["winner"] == "A"
    assert M.multi_rule_independent_optimum([5, 7], [8, 8], [16, 16])[
        "strict_shared_rule_count"
    ] == 2


def test_flat_table_k_switch_accounting():
    payload = W.flat_table_k_switch()
    rows = payload["rows"]
    charged_costs = {row["k"]: row["shared_selector_charged_bits"] for row in rows}
    assert charged_costs == {1: 8, 2: 24, 3: 40, 4: 48, 5: 64, 6: 72, 7: 80, 8: 88}
    assert [row["winner_charged"] for row in rows] == [
        "shared",
        "shared",
        "shared",
        "shared",
        "tie",
        "per_instance",
        "per_instance",
        "per_instance",
    ]
    assert [row["winner_free"] for row in rows] == ["shared"] * 7 + ["tie"]
    for row in rows:
        k = row["k"]
        b = M.ceil_log2(k)
        assert row["selector_bits_per_copy"] == b
        charged = 8 * k + 8 * b
        free = 8 * k
        assert row["shared_selector_charged_bits"] == charged
        assert row["shared_selector_free_bits"] == free
        assert row["per_instance_bits"] == 64
        predicted_charged = (
            "shared" if charged < 64 else ("tie" if charged == 64 else "per_instance")
        )
        assert row["winner_charged"] == predicted_charged
        assert (k + b < 8) == (charged < 64)
    assert "accounting" in payload["classification"]


# ---------------------------------------------------------------------------
# Exact circuit and BDD catalogues
# ---------------------------------------------------------------------------

def test_circuit_minima_exhaustive_certificate(circuit3):
    data = circuit3
    assert len(data["min_gates"]) == 256
    dist = {}
    for g in data["min_gates"].values():
        dist[g] = dist.get(g, 0) + 1
    assert dist == {0: 5, 1: 12, 2: 42, 3: 112, 4: 73, 5: 12}
    meta = data["metadata"]
    assert meta["states_per_depth"] == [1, 12, 138, 1642, 21415, 309402]
    assert meta["functions_reached_per_depth"][-1] == 256
    assert meta["max_gates_searched"] == 5
    assert meta["basis"] == ["NOT", "AND", "OR", "XOR"]
    key = {
        0: 0,
        23: 5,
        27: 4,
        60: 1,
        90: 1,
        92: 3,
        102: 1,
        128: 2,
        150: 2,
        170: 0,
        204: 0,
        232: 4,
        240: 0,
    }
    for r, g in key.items():
        assert data["min_gates"][r] == g
    # 2-variable exact certificate.
    c2 = W.circuit2_table()
    dist2 = {}
    for g in c2["min_gates"].values():
        dist2[g] = dist2.get(g, 0) + 1
    assert dist2 == {0: 4, 1: 5, 2: 7}
    assert c2["min_gates"][B.truth_table_from_gate_expr(2, lambda b: b[0] ^ b[1])] == 1
    assert c2["min_gates"][B.truth_table_from_gate_expr(2, lambda b: 1 ^ b[0] ^ b[1])] == 2
    # Explicit circuits match the catalogue and formulas.
    maj = B.majority_232_circuit()
    assert maj["gates"] == 4
    assert maj["output_truth_tables"][0] == 232
    assert maj["op_counts"] == {"NOT": 0, "AND": 2, "OR": 1, "XOR": 1}
    # Verify majority circuit truth table independently.
    for idx in range(8):
        l, c, h = (idx >> 2) & 1, (idx >> 1) & 1, idx & 1
        expected = int((l & c) | (h & (l ^ c)))
        assert ((maj["output_truth_tables"][0] >> idx) & 1) == expected


def test_bdd_catalogue_and_runtime_statistics(bdd3, results):
    rows = bdd3
    dist = {}
    for r in range(256):
        dist[rows[r]["min_nodes"]] = dist.get(rows[r]["min_nodes"], 0) + 1
    assert dist == {0: 2, 1: 6, 2: 24, 3: 94, 4: 104, 5: 26}
    key = {90: 3, 150: 5, 102: 3, 170: 1, 60: 3, 204: 1, 240: 1, 0: 0, 232: 4, 23: 4}
    for r, nodes in key.items():
        assert rows[r]["min_nodes"] == nodes
    assert rows[232]["best_avg_decisions"] == Fraction(8, 3)
    assert rows[232]["best_max_decisions"] == 3
    assert rows[232]["best_splits"] == 5
    assert rows[90]["best_avg_decisions"] == 2
    assert rows[150]["best_avg_decisions"] == 3
    # ROBDD builder evaluates correctly on all assignments for all 256 rules
    # under each rule's best order, and canonical node sets repeat.
    for r in range(256):
        order = tuple(rows[r]["best_order"])
        stats = B.robdd_stats(r, 3, order)
        assert stats["nodes"] == rows[r]["min_nodes"]
        stats2 = B.robdd_stats(r, 3, order)
        assert stats["node_set"] == stats2["node_set"]
        for assignment in range(8):
            assert B.robdd_eval_root(stats["root"], assignment) == ((r >> assignment) & 1)
        # Reduction: no node has equal low/high children.
        for key_node in stats["node_set"]:
            var, lo, hi = key_node
            assert lo != hi
    # Parity sizes 2n-1 for n=1,2,3 under a fixed order.
    for n_vars in (1, 2, 3):
        parity = B.truth_table_from_gate_expr(
            n_vars, lambda bits: sum(bits) % 2
        )
        stats = B.robdd_stats(parity, n_vars, tuple(range(n_vars)))
        assert stats["nodes"] == 2 * n_vars - 1
    # Results file matches recomputation.
    assert results["bdd_catalogue"]["min_nodes_by_rule"] == [
        rows[r]["min_nodes"] for r in range(256)
    ]
    assert results["bdd_catalogue"]["distribution"] == {
        str(k): v for k, v in dist.items()
    }
    assert results["circuit_minima"]["min_gates_by_rule"] == [
        W.circuit3_table()["min_gates"][r] for r in range(256)
    ]


# ---------------------------------------------------------------------------
# Structural-sharing windows and counterexample
# ---------------------------------------------------------------------------

def _runs(case):
    return [(r["start_n"], r["end_n"], r["winners"]) for r in case["runs"]]


def test_rule90_rule150_shared_bdd_windows():
    payload = W.rule90_rule150_bdd_example()
    assert payload["rules"] == [90, 150]
    assert payload["individual_min_nodes"] == [3, 5]
    assert payload["sum_individual_min_nodes"] == 8
    assert payload["shared_union_nodes"] == 5
    assert payload["saving_nodes"] == 3
    assert payload["best_common_order_names"] == ["c", "h", "l"]
    assert payload["common_order_attains_individual_minima"] is True
    assert payload["rule90_node_set_subset_of_rule150"] is True
    cases = {c["label"]: c for c in payload["cases"]}
    assert _runs(cases["selector_charged_root_free"]) == [
        (1, 2, ["per_instance_table"]),
        (3, 8, ["shared_multiroot_bdd"]),
        (9, 9, ["separate_per_rule_bdd", "shared_multiroot_bdd"]),
        (10, 14, ["separate_per_rule_bdd"]),
    ]
    assert _runs(cases["selector_charged_root_table_charged"]) == [
        (1, 2, ["per_instance_table"]),
        (
            3,
            3,
            [
                "per_instance_table",
                "separate_per_rule_bdd",
                "shared_multiroot_bdd_root_table",
            ],
        ),
        (4, 14, ["separate_per_rule_bdd"]),
    ]
    assert _runs(cases["selector_free_hardwired_root"]) == [
        (1, 1, ["per_instance_table"]),
        (2, 14, ["shared_multiroot_bdd_hardwired_root"]),
    ]
    # Brute check costs and formulas at boundary n.
    table = M.Representation("t", table_bits=8)
    sep = M.Representation("s", program_bits=24)
    shared = M.Representation("m", program_bits=15, copy_config_bits=1)
    for n in range(1, 15):
        assert M.storage_bits(table, n) == 8 * n
        assert M.storage_bits(sep, n) == 24
        assert M.storage_bits(shared, n) == 15 + n
    # Parameterized node width check: c_node=5 gives table n<=3, shared n4..14
    # in the reported range; exact crossing at n=15 tie, separate n>=16.
    payload5 = W.rule90_rule150_bdd_example(c_node=5)
    case5 = next(c for c in payload5["cases"] if c["label"] == "selector_charged_root_free")
    assert _runs(case5) == [
        (1, 3, ["per_instance_table"]),
        (4, 14, ["shared_multiroot_bdd"]),
    ]
    assert payload5["shared_union_nodes"] == 5
    t5 = M.Representation("t", table_bits=8)
    s5 = M.Representation("s", program_bits=40)
    m5 = M.Representation("m", program_bits=25, copy_config_bits=1)
    assert M.compare_at(m5, t5, 15) == "A"
    assert M.compare_at(m5, s5, 15) == "tie"
    assert M.compare_at(m5, s5, 16) == "B"
    assert M.compare_at(m5, t5, 16) == "A"


def test_complement_pair_circuit_windows():
    payload = W.complement_pair_circuit_example()
    assert payload["rules"] == [232, 23]
    assert payload["exact_min_gates"] == {"232": 4, "23": 5}
    assert payload["separate_exact_total_gates"] == 9
    assert payload["universal_explicit_gates"] == 5
    assert payload["gate_saving"] == 4
    assert payload["universal_op_counts"] == {"NOT": 0, "AND": 2, "OR": 1, "XOR": 2}
    assert payload["universal_slices"] == [232, 23]
    assert payload["bdd_observation"] == {
        "individual_min_nodes": [4, 4],
        "sum_individual_min_nodes": 8,
        "best_common_order_union_nodes": 8,
        "note": payload["bdd_observation"]["note"],
    }
    # Independently verify universal circuit on all 16 (r,l,c,h) assignments.
    univ = B.complement_pair_universal_circuit()
    tt = univ["output_truth_tables"][0]
    for r in (0, 1):
        for l in (0, 1):
            for c in (0, 1):
                for h in (0, 1):
                    assignment = r + 2 * l + 4 * c + 8 * h
                    expected = (((l & c) | (h & (l ^ c))) ^ r)
                    assert ((tt >> assignment) & 1) == expected
    cases = {c["label"]: c for c in payload["cases"]}
    assert _runs(cases["selector_charged"]) == [
        (1, 2, ["per_instance_table"]),
        (3, 11, ["universal_circuit_charged_rule_bit"]),
        (12, 12, ["separate_per_rule_circuits", "universal_circuit_charged_rule_bit"]),
        (13, 15, ["separate_per_rule_circuits"]),
    ]
    assert _runs(cases["selector_free"]) == [
        (1, 1, ["per_instance_table"]),
        (2, 15, ["universal_circuit_hardwired_rule_bit"]),
    ]
    # General gate-width condition brute check for another width (bits=2).
    table = M.Representation("t", table_bits=8)
    for c_g in (2, 3, 4):
        sep = M.Representation("s", program_bits=9 * c_g, gates=9)
        univ_rep = M.Representation(
            "u", program_bits=5 * c_g, copy_config_bits=1, gates=5
        )
        for n in range(1, 20):
            assert M.compare_at(univ_rep, sep, n) == (
                "A" if 5 * c_g + n < 9 * c_g else ("tie" if 5 * c_g + n == 9 * c_g else "B")
            )
            assert M.compare_at(univ_rep, table, n) == (
                "A" if 5 * c_g + n < 8 * n else ("tie" if 5 * c_g + n == 8 * n else "B")
            )


def test_affine_family_bdd_and_windows():
    payload = W.affine_family_bdd_example()
    assert payload["family"] == [0, 170, 204, 102, 240, 90, 60, 150]
    assert payload["individual_min_nodes"] == [0, 1, 1, 3, 1, 3, 3, 5]
    assert payload["sum_individual_min_nodes"] == 17
    assert payload["shared_union_nodes"] == 10
    assert payload["best_common_order_names"] == ["h", "c", "l"]
    assert payload["common_order_attains_individual_minima"] is True
    assert payload["root_table_bits_if_charged"] == 32
    assert payload["multiroot_avg_decisions_over_uniform_rules"] == Fraction(3, 2)
    assert payload["multiroot_max_decisions"] == 3
    joint = payload["parameterized_joint_bdd"]
    assert joint["min_nodes"] == 10
    assert joint["best_avg_decisions"] == 5
    assert joint["best_max_decisions"] == 6
    assert joint["best_splits"] == 47
    assert joint["best_order_names"] == ["l", "alpha_l", "c", "alpha_c", "h", "alpha_h"]
    cases = {c["label"]: c for c in payload["cases"]}
    charged_free = _runs(cases["selector_charged_root_free"])
    assert charged_free == [
        (1, 9, ["per_instance_table"]),
        (
            10,
            10,
            [
                "parameterized_single_root_bdd",
                "per_instance_table",
                "shared_multiroot_bdd",
            ],
        ),
        (11, 11, ["parameterized_single_root_bdd", "shared_multiroot_bdd"]),
        (12, 24, ["separate_per_rule_bdd"]),
    ]
    root_charged = _runs(cases["selector_charged_multiroot_root_table_charged"])
    assert root_charged == [
        (1, 9, ["per_instance_table"]),
        (10, 10, ["parameterized_single_root_bdd", "per_instance_table"]),
        (11, 11, ["parameterized_single_root_bdd"]),
        (12, 24, ["separate_per_rule_bdd"]),
    ]
    free = _runs(cases["selector_free_hardwired"])
    assert free == [
        (1, 6, ["per_instance_table"]),
        (
            7,
            24,
            [
                "parameterized_single_root_bdd_hardwired",
                "shared_multiroot_bdd_hardwired",
            ],
        ),
    ]
    # Brute boundary costs.
    table = M.Representation("t", table_bits=8)
    sep = M.Representation("s", program_bits=85)
    shared = M.Representation("m", program_bits=50, copy_config_bits=3)
    param = M.Representation("p", program_bits=50, copy_config_bits=3)
    for n in (9, 10, 11, 12):
        assert M.storage_bits(table, n) == 8 * n
        assert M.storage_bits(sep, n) == 85
        assert M.storage_bits(shared, n) == 50 + 3 * n
        assert M.storage_bits(param, n) == 50 + 3 * n
    assert M.compare_at(shared, table, 10) == "tie"
    assert M.compare_at(shared, sep, 11) == "A"
    assert M.compare_at(shared, sep, 12) == "B"


def test_indicator_family_k_switches():
    payload = W.indicator_family_k_switch()
    assert payload["family"] == [1, 2, 4, 8, 16, 32, 64, 128]
    assert payload["c_node"] == 3
    assert [row["union_nodes"] for row in payload["union_by_k"]] == [
        3,
        4,
        6,
        7,
        10,
        11,
        13,
        14,
    ]
    for row in payload["union_by_k"]:
        k = row["k"]
        assert row["sum_individual_min_nodes"] == 3 * k
        assert row["common_order_attains_individual_minima"] is True
        assert row["union_nodes"] < 3 * k or k == 1
    schedules = {s["selector_charged"]: s for s in payload["schedules"]}
    free = schedules[False]
    assert free["winner_sequence"] == [["table"]] + [["shared"]] * 7
    charged = schedules[True]
    assert charged["winner_sequence"] == [
        ["table"],
        ["shared"],
        ["shared", "table"],
        ["shared"],
        ["table"],
        ["table"],
        ["table"],
        ["table"],
    ]
    for row in charged["rows"]:
        k = row["k"]
        b = M.ceil_log2(k)
        assert row["costs"]["table"] == 8 * k
        assert row["costs"]["separate"] == 9 * k
        assert row["costs"]["shared"] == 3 * payload["union_by_k"][k - 1]["union_nodes"] + k * b
        best = min(row["costs"].values())
        assert row["min_cost"] == best
        assert row["winners"] == sorted(
            name for name, val in row["costs"].items() if val == best
        )
    for row in free["rows"]:
        k = row["k"]
        assert row["costs"]["shared"] == 3 * payload["union_by_k"][k - 1]["union_nodes"]
        assert row["costs"]["shared"] < 8 * k if k >= 2 else row["costs"]["shared"] > 8 * k


def test_order_mismatch_counterexample():
    payload = W.order_mismatch_counterexample()
    assert payload["rules"] == [27, 92]
    assert payload["individual_min_nodes"] == [3, 3]
    assert payload["sum_individual_min_nodes"] == 6
    assert payload["best_union_nodes"] == 7
    assert payload["best_union_order_names"] == ["h", "l", "c"]
    assert payload["common_order_attains_individual_minima"] is False
    assert payload["sizes_under_best_union_order"] == [3, 4]
    assert payload["best_union_nodes"] > payload["sum_individual_min_nodes"]
    # Exhaustive independent recomputation over all six orders.
    best_union = None
    for order in B.all_orders(3):
        union = set()
        for rule in (27, 92):
            stats = B.robdd_stats(rule, 3, order)
            union |= stats["node_set"]
        if best_union is None or len(union) < best_union:
            best_union = len(union)
        # Fixed-order union-subadditivity itself.
        sizes = [B.robdd_stats(rule, 3, order)["nodes"] for rule in (27, 92)]
        assert len(union) <= sum(sizes)
    assert best_union == 7
    assert B.best_robdd_min_nodes(27, 3) + B.best_robdd_min_nodes(92, 3) == 6


# ---------------------------------------------------------------------------
# Space-time / compile / MDL / classification
# ---------------------------------------------------------------------------

def test_runtime_and_compile_thresholds():
    payload = W.runtime_and_compile_examples()
    assert payload["rule"] == 232
    assert payload["truth_table_bits"] == 8
    assert payload["circuit_gates"] == 4
    assert payload["bdd_min_nodes"] == 4
    assert payload["bdd_avg_decisions"] == Fraction(8, 3)
    assert payload["bdd_max_decisions"] == 3
    assert payload["declared_compile_ops"] == {
        "table": 8,
        "circuit": 4,
        "bdd": 13,
        "bdd_splits": 5,
    }
    assert payload["runtime_ops_per_query"] == {
        "table_lookup": 1,
        "circuit_gate_evals": 4,
        "bdd_avg_decisions": Fraction(8, 3),
        "bdd_max_decisions": 3,
    }
    # Exact weighted difference formulas checked with Representation arithmetic.
    table = M.Representation("table", program_bits=8, compile_ops=Fraction(8), runtime_ops=Fraction(1))
    for c_g in (1, 2, 3):
        circuit = M.Representation(
            "circuit",
            program_bits=4 * c_g,
            gates=4,
            compile_ops=Fraction(4),
            runtime_ops=Fraction(4),
        )
        for w in (Fraction(0), Fraction(1, 2), Fraction(1)):
            for T in (0, 1, 2):
                for n in (1, 2, 3):
                    diff = M.weighted_cost(table, n, T, w) - M.weighted_cost(
                        circuit, n, T, w
                    )
                    expected = (8 - 4 * c_g) + w * (4 - 3 * n * T)
                    assert diff == expected
                    assert (diff > 0) == (
                        M.compare_at(circuit, table, n, T, w) == "A"
                    )
    # Specific threshold examples.
    c1 = M.Representation(
        "c1", program_bits=4, compile_ops=Fraction(4), runtime_ops=Fraction(4)
    )
    assert M.compare_at(c1, table, 1, 1, Fraction(1)) == "A"  # nT=1
    assert M.compare_at(c1, table, 2, 1, Fraction(1)) == "A"  # nT=2
    assert M.compare_at(c1, table, 3, 1, Fraction(1)) == "B"  # nT=3
    c2 = M.Representation(
        "c2", program_bits=8, compile_ops=Fraction(4), runtime_ops=Fraction(4)
    )
    assert M.compare_at(c2, table, 1, 1, Fraction(1)) == "A"  # compile saving
    assert M.compare_at(c2, table, 2, 1, Fraction(1)) == "B"
    c3 = M.Representation(
        "c3", program_bits=12, compile_ops=Fraction(4), runtime_ops=Fraction(4)
    )
    for n in (1, 2, 3):
        assert M.compare_at(c3, table, n, 1, Fraction(1)) == "B"
    # BDD formulas.
    for c_n in (1, 2):
        bdd = M.Representation(
            "bdd",
            program_bits=4 * c_n,
            compile_ops=Fraction(13),
            runtime_ops=Fraction(8, 3),
        )
        for w in (Fraction(0), Fraction(1, 2), Fraction(1)):
            for T in (0, 1):
                for n in (1, 2):
                    diff = M.weighted_cost(table, n, T, w) - M.weighted_cost(
                        bdd, n, T, w
                    )
                    expected = (8 - 4 * c_n) + w * (
                        -5 - Fraction(5, 3) * n * T
                    )
                    assert diff == expected
    bdd_half = M.Representation(
        "bdd", program_bits=4, compile_ops=Fraction(13), runtime_ops=Fraction(8, 3)
    )
    assert M.compare_at(bdd_half, table, 1, 1, Fraction(1, 2)) == "A"
    assert M.compare_at(bdd_half, table, 2, 1, Fraction(1, 2)) == "B"
    bdd_w1 = M.Representation(
        "bdd", program_bits=4, compile_ops=Fraction(13), runtime_ops=Fraction(8, 3)
    )
    assert M.compare_at(bdd_w1, table, 1, 1, Fraction(1)) == "B"
    # Pure storage: c_g/c_n < 2 wins, == 2 ties, > 2 loses.
    assert M.storage_bits(
        M.Representation("c1", program_bits=4), 1
    ) < M.storage_bits(table, 1)
    assert M.storage_bits(
        M.Representation("c2", program_bits=8), 1
    ) == M.storage_bits(table, 1)
    assert M.storage_bits(
        M.Representation("c3", program_bits=12), 1
    ) > M.storage_bits(table, 1)


def test_two_part_mdl_correspondence_and_divergence():
    payload = W.mdl_comparison_examples()
    matched = payload["matched_threshold"]
    assert matched["T"] == 8 and matched["s"] == 1
    assert matched["threshold"]["crossover_n"] == 1
    assert matched["threshold"]["crossover_integer"] is True
    assert matched["threshold"]["first_strict_a_n"] == 2
    assert [row["n"] for row in matched["rows_n1_to_n4"]] == [1, 2, 3, 4]
    for row in matched["rows_n1_to_n4"]:
        n = row["n"]
        assert row["shared_mdl"]["sum"] == 8 + n
        assert row["per_instance_mdl"]["sum"] == 9 * n
        assert row["per_instance_mdl"]["sum"] - row["shared_mdl"]["sum"] == 8 * (n - 1)
    # Exact correspondence identities on generic representations.
    for rep in (
        M.Representation("r1", program_bits=6, shared_encoder_bits=2, state_bits=1),
        M.Representation(
            "r2",
            program_bits=4,
            shared_encoder_bits=4,
            state_bits=2,
            table_bits=8,
            copy_config_bits=3,
            copy_encoder_bits=1,
        ),
    ):
        for n in range(1, 8):
            lm, ld = M.mdl_affine_matches_storage(rep, n)
            assert lm == rep.program_bits + rep.shared_encoder_bits
            assert ld == n * (
                rep.state_bits
                + rep.table_bits
                + rep.copy_config_bits
                + rep.copy_encoder_bits
            )
            assert lm + ld == M.storage_bits(rep, n)
            assert M.two_part_mdl_length(lm, ld) == M.storage_bits(rep, n)
            assert M.two_part_mdl_for_copies(
                rep.program_bits + rep.shared_encoder_bits,
                rep.state_bits
                + rep.table_bits
                + rep.copy_config_bits
                + rep.copy_encoder_bits,
                n,
            ) == M.storage_bits(rep, n)
    # Divergence on repeated identical copies.
    div = payload["divergence_identical_copies"]
    assert div["per_copy_state_bits"] == 2
    for row in div["rows"]:
        n = row["n"]
        assert row["mdl_repeat_code_bits"] == 1 + M.ceil_log2(n)
        assert row["realization_state_bits"] == 2 * n
        assert row["difference_realization_minus_repeat"] == 2 * n - (
            1 + M.ceil_log2(n)
        )
    by_n = {row["n"]: row for row in div["rows"]}
    assert by_n[16]["mdl_repeat_code_bits"] == 5
    assert by_n[16]["realization_state_bits"] == 32
    assert by_n[32]["mdl_repeat_code_bits"] == 6
    assert by_n[32]["realization_state_bits"] == 64
    assert len(payload["differences_from_two_part_mdl"]) >= 4


def test_accounting_vs_tradeoff_classification():
    rows = W.accounting_vs_tradeoff_classification()
    assert len(rows) >= 10
    by_example = {row["example"]: row for row in rows}
    accounting_only = [
        "sharing identical table across n copies",
        "flat table over k distinct rules with n=8 copies",
        "MDL repeat code for n identical copies",
    ]
    for name in accounting_only:
        assert by_example[name]["genuine_algorithmic_tradeoff"] is False
        assert "accounting" in by_example[name]["classification"]
    genuine = [
        "4-state raw machine minimized to 2-state quotient",
        "Rule 90 + Rule 150 shared multi-root BDD",
        "Rules 232 + 23 complement pair compiled circuit",
        "affine 8-rule family BDD",
        "indicator family k=1..8 one copy per rule",
        "common-order BDD sharing pair {27,92}",
        "table vs compiled circuit vs BDD for Rule 232",
    ]
    for name in genuine:
        assert by_example[name]["genuine_algorithmic_tradeoff"] is True
    for row in rows:
        assert row["threshold"] and row["reason"]
        assert row["classification"]


# ---------------------------------------------------------------------------
# Committed artifacts, manifest, results reproducibility, claims ledger
# ---------------------------------------------------------------------------

def test_results_manifest_and_statistics_are_reproducible(results):
    # Recompute results in-process (caches make this fast) and compare exactly.
    encoded = RUN.encode(RUN.build_results())
    assert encoded == results
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["results.json"] == hashlib.sha256(RESULTS_PATH.read_bytes()).hexdigest()
    for name, digest in manifest["sources"].items():
        assert hashlib.sha256((LANE_DIR / name).read_bytes()).hexdigest() == digest
    cert = results["model_identity_certificate"]
    assert cert["affine_identity_checks"] == 576
    assert cert["threshold_bruteforce_checks"] == 1440
    assert cert["relocation_checks"] == 192
    assert cert["mdl_identity_checks"] == 24
    assert cert["multi_rule_checks"] == 24
    assert cert["lower_envelope_slope_checks"] == 2
    # Spot-check key committed numbers.
    assert results["state_machine_witness"]["rollout_checks"] == 124
    assert results["flat_table_k_switch"]["thresholds"]["charged"].startswith(
        "shared wins k<=4"
    )
    assert results["order_mismatch_counterexample"]["best_union_nodes"] == 7
    assert results["circuit_minima"]["distribution"] == {
        "0": 5,
        "1": 12,
        "2": 42,
        "3": 112,
        "4": 73,
        "5": 12,
    }


def test_claims_ledger_columns_statuses_and_test_references():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == [
            "id",
            "claim",
            "status",
            "evidence",
            "source",
            "assumptions",
            "strongest_objection",
            "owner",
            "round",
        ]
        rows = list(reader)
    assert len(rows) == 12
    assert len({row["id"] for row in rows}) == 12
    assert all(row["status"] in {"proved", "conjectural", "refuted", "numerically supported", "independently reproduced"} for row in rows)
    assert all(row["owner"] == "lane-1-amortized-theory" for row in rows)
    assert all(row["round"] == "5" for row in rows)
    # Every referenced local test function exists in this module.
    for row in rows:
        evidence = row["evidence"]
        for token in evidence.replace(",", " ").split():
            if "::test_" in token:
                name = token.split("::")[1].strip(".,;")
                assert hasattr(sys.modules[__name__], name), f"missing test {name} from {row['id']}"
    assert NOTES_PATH.exists() and NOTES_PATH.stat().st_size > 5000
    notes = NOTES_PATH.read_text(encoding="utf-8")
    assert "Theorem 2" in notes and "Theorem 3" in notes and "Theorem 4" in notes
