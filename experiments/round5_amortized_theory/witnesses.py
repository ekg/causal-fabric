"""Exact small witnesses, representation switches, and accounting comparisons.

Every numeric value is exact integer or Fraction.  See notes.md for proofs
and interpretation; the functions here are the executable certificates used by
run_all.py and the test suite.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Sequence

from .boolean import (
    RULE_VAR_NAMES,
    _robdd_roots,
    best_robdd,
    best_robdd_min_nodes,
    circuit_record,
    complement_pair_universal_circuit,
    exact_min_gate_counts,
    exact_min_gates_multi,
    majority_232_circuit,
    minimal_transition_circuit,
    raw_4state_transition_circuit,
    robdd_stats,
    rule_form,
    shared_multiroot_robdd,
    xnor_2var_circuit,
)
from .model import (
    Representation,
    affine_components,
    argmin_schedule,
    ceil_log2,
    compare_at,
    min_over_schemes,
    multi_rule_independent_optimum,
    pairwise_crossings,
    per_rule_independent_choice,
    pure_work_ops,
    relocation_delta,
    relocate_shared_to_copy,
    schedule_switches,
    storage_bits,
    threshold_summary,
    two_part_mdl_for_copies,
    two_part_mdl_length,
    weighted_cost,
)

# ---------------------------------------------------------------------------
# Elementary-rule cached exact tables
# ---------------------------------------------------------------------------

_CIRCUIT3_CACHE: dict | None = None
_CIRCUIT2_CACHE: dict | None = None
_BDD3_CACHE: dict | None = None


def circuit3_table() -> dict:
    global _CIRCUIT3_CACHE
    if _CIRCUIT3_CACHE is None:
        _CIRCUIT3_CACHE = exact_min_gate_counts(3, max_gates=5)
    return _CIRCUIT3_CACHE


def circuit2_table() -> dict:
    global _CIRCUIT2_CACHE
    if _CIRCUIT2_CACHE is None:
        _CIRCUIT2_CACHE = exact_min_gate_counts(2, max_gates=3)
    return _CIRCUIT2_CACHE


def bdd3_table() -> dict:
    global _BDD3_CACHE
    if _BDD3_CACHE is None:
        data = {}
        for r in range(256):
            b = best_robdd(r, 3)
            data[r] = {
                "min_nodes": b["min_nodes"],
                "best_order": list(b["best_order"]),
                "best_order_names": [RULE_VAR_NAMES[j] for j in b["best_order"]],
                "best_avg_decisions": b["best_avg_decisions"],
                "best_max_decisions": b["best_max_decisions"],
                "best_splits": b["best_splits"],
            }
        _BDD3_CACHE = data
    return _BDD3_CACHE


# ---------------------------------------------------------------------------
# 1. Identical-table sharing identity and minimal threshold
# ---------------------------------------------------------------------------

def sharing_identical_table_examples() -> dict:
    """Sharing an identical table of T bits vs storing it in each copy.

    With common per-copy state s omitted (or present in both):
      per-instance table: n*(T+s)
      shared table:       T + n*s
    Difference = (n-1)*T, so the shared table strictly wins iff n >= 2 for
    every T > 0, independent of T and s.  This is pure accounting.
    """
    cases = []
    for T in (1, 8, 64):
        for s in (0, 1, 3):
            per_instance = Representation(
                f"per_instance_T{T}_s{s}", state_bits=s, table_bits=T
            )
            shared = Representation(
                f"shared_T{T}_s{s}", program_bits=T, state_bits=s
            )
            summary = threshold_summary(shared, per_instance)
            rows = argmin_schedule([shared, per_instance], range(1, 5))
            cases.append(
                {
                    "T": T,
                    "s": s,
                    "threshold": summary,
                    "winners_n1_to_n4": [row["winners"] for row in rows],
                    "costs_n1_to_n4": [
                        (row["n"], row["min_cost"], row["costs"]) for row in rows
                    ],
                }
            )
    return {
        "identity": "C_shared(n)-C_per_instance(n) = (n-1)*T",
        "threshold": "shared strictly wins iff n >= 2 for any T>0",
        "cases": cases,
    }


# ---------------------------------------------------------------------------
# 2. Four-state raw -> two-state minimal machine witness
# ---------------------------------------------------------------------------

def build_state_machine_witness() -> dict:
    """Raw 4-state machine with 2 equivalence classes and exact quotient.

    States q in {0,1,2,3} encoded by 2 bits (high, low).  Input a in {0,1}
    one bit.  Moore output = high bit.  Transitions:
      a=0: q -> q XOR 2  (toggle high)
      a=1: q -> q XOR 1  (toggle low)
    Class map is high bit.  The quotient has state s = high bit with
      s_next = s XOR (1-a) = s XNOR a,
      output = s.
    All raw states in a class have identical output and transitions descend
    to the same quotient transition, so the quotient simulates the raw
    machine exactly from every initial state.
    """
    raw_transition = {}
    for q in range(4):
        for a in (0, 1):
            raw_transition[(q, a)] = q ^ (2 if a == 0 else 1)
    raw_output = {q: (q >> 1) & 1 for q in range(4)}
    class_map = {q: (q >> 1) & 1 for q in range(4)}
    min_transition = {(s, a): s ^ (1 - a) for s in (0, 1) for a in (0, 1)}
    min_output = {s: s for s in (0, 1)}

    congruence_checks = 0
    for q in range(4):
        assert raw_output[q] == min_output[class_map[q]]
        for a in (0, 1):
            nq = raw_transition[(q, a)]
            assert class_map[nq] == min_transition[(class_map[q], a)]
            congruence_checks += 1

    # Explicit output-trace rollout check from all initial raw states, all
    # input words of length 0..4.
    rollout_checks = 0
    for q0 in range(4):
        for length in range(5):
            for word in range(1 << length):
                raw_q = q0
                min_s = class_map[q0]
                raw_trace = []
                min_trace = []
                for t in range(length):
                    a = (word >> t) & 1
                    raw_trace.append(raw_output[raw_q])
                    min_trace.append(min_output[min_s])
                    raw_q = raw_transition[(raw_q, a)]
                    min_s = min_transition[(min_s, a)]
                assert raw_trace == min_trace
                rollout_checks += 1

    # Exact minimality: both outputs occur, so no 1-state machine can realize
    # the behavior; the 2-state quotient is therefore exact minimum.
    assert set(raw_output.values()) == {0, 1}

    raw_trans_bits = 4 * 2 * ceil_log2(4)  # states * inputs * state bits
    raw_out_bits = 4 * ceil_log2(2)
    min_trans_bits = 2 * 2 * ceil_log2(2)
    min_out_bits = 2 * ceil_log2(2)
    encoder_bits = 4 * ceil_log2(2)  # 4 raw states -> 1-bit class table

    raw_circuit = raw_4state_transition_circuit()
    min_circuit = minimal_transition_circuit()
    # Check the circuits compute the table transitions:
    # variables (h,l,a) indexed (0,1,2), assignment index = h+2l+4a.
    for q in range(4):
        h, l = (q >> 1) & 1, q & 1
        for a in (0, 1):
            assignment = h + 2 * l + 4 * a
            nq = raw_transition[(q, a)]
            assert (raw_circuit["output_truth_tables"][0] >> assignment) & 1 == (nq >> 1) & 1
            assert (raw_circuit["output_truth_tables"][1] >> assignment) & 1 == nq & 1
    # Minimal transition circuit variables (q,a) indexed (0,1): q+2a.
    for s in (0, 1):
        for a in (0, 1):
            assignment = s + 2 * a
            assert (min_circuit["output_truth_tables"][0] >> assignment) & 1 == min_transition[(s, a)]
    # Exact gate minima:
    #  - minimal transition is 2-variable XNOR: exact min 2 gates;
    #  - raw joint two-output transition: exact min 3 gates.
    min_exact = circuit2_table()["min_gates"][min_circuit["output_truth_tables"][0]]
    multi = exact_min_gates_multi(
        3,
        [[raw_circuit["output_truth_tables"][0], raw_circuit["output_truth_tables"][1]]],
        max_gates=3,
    )
    raw_exact = multi["results"][0]
    assert min_exact == 2
    assert raw_exact == raw_circuit["gates"] == 3

    return {
        "raw_states": 4,
        "raw_state_bits": 2,
        "min_states": 2,
        "min_state_bits": 1,
        "inputs": 2,
        "input_bits": 1,
        "raw_output_bits": 1,
        "raw_transition_table_bits": raw_trans_bits,
        "raw_output_table_bits": raw_out_bits,
        "raw_table_bits_total": raw_trans_bits + raw_out_bits,
        "raw_per_instance_full_bits": 2 + raw_trans_bits + raw_out_bits,
        "min_transition_table_bits": min_trans_bits,
        "min_output_table_bits": min_out_bits,
        "min_table_bits_total": min_trans_bits + min_out_bits,
        "min_per_instance_full_bits": 1 + min_trans_bits + min_out_bits,
        "encoder_table_bits": encoder_bits,
        "class_map": [class_map[q] for q in range(4)],
        "raw_transition": {
            f"{q},{a}": raw_transition[(q, a)] for q in range(4) for a in (0, 1)
        },
        "raw_output": [raw_output[q] for q in range(4)],
        "min_transition": {
            f"{s},{a}": min_transition[(s, a)] for s in (0, 1) for a in (0, 1)
        },
        "min_output": [min_output[s] for s in (0, 1)],
        "congruence_checks": congruence_checks,
        "rollout_checks": rollout_checks,
        "minimality_certificate": "both output values occur -> >=2 states; quotient has 2",
        "circuits": {
            "raw_gates": raw_circuit["gates"],
            "raw_exact_min_gates": raw_exact,
            "raw_op_counts": raw_circuit["op_counts"],
            "min_gates": min_circuit["gates"],
            "min_exact_min_gates": min_exact,
            "min_op_counts": min_circuit["op_counts"],
            "raw_output_truth_tables": raw_circuit["output_truth_tables"],
            "min_output_truth_tables": min_circuit["output_truth_tables"],
        },
    }


def state_machine_accounting_variants() -> dict:
    """Exact cost variants and thresholds for the 4-state witness.

    Common shared local-rule/harness costs that are identical across variants
    are excluded; every listed cost is an explicit storage/table/encoder term.
    """
    raw_per_instance = Representation(
        "per_instance_raw_table",
        state_bits=2,
        table_bits=20,
    )
    min_per_instance = Representation(
        "per_instance_min_table",
        state_bits=1,
        table_bits=6,
    )
    full_on_the_fly = Representation(
        "full_state_on_the_fly",
        state_bits=2,
        runtime_ops=Fraction(3),
    )
    min_shared_table_free_encoder = Representation(
        "min_shared_table_free_wiring_encoder",
        program_bits=6,
        state_bits=1,
        runtime_ops=Fraction(1),
    )
    min_shared_encoder_only = Representation(
        "min_shared_encoder_no_table",
        shared_encoder_bits=4,
        state_bits=1,
        runtime_ops=Fraction(2),
    )
    min_shared_table_shared_encoder = Representation(
        "min_shared_table_shared_encoder",
        program_bits=6,
        shared_encoder_bits=4,
        state_bits=1,
        runtime_ops=Fraction(1),
    )
    min_shared_table_copy_encoder = Representation(
        "min_shared_table_per_copy_encoder",
        program_bits=6,
        state_bits=1,
        copy_encoder_bits=4,
        runtime_ops=Fraction(1),
    )
    min_per_instance_with_copy_encoder = Representation(
        "per_instance_min_table_with_copy_encoder",
        state_bits=1,
        table_bits=6,
        copy_encoder_bits=4,
    )
    min_shared_circuit_shared_encoder = Representation(
        "min_shared_circuit_shared_encoder_cgate3",
        program_bits=6,  # 2 gates * 3 bits/gate
        shared_encoder_bits=4,
        state_bits=1,
        gates=2,
        compile_ops=Fraction(2),
        runtime_ops=Fraction(2),
    )

    variants = [
        raw_per_instance,
        min_per_instance,
        full_on_the_fly,
        min_shared_table_free_encoder,
        min_shared_encoder_only,
        min_shared_table_shared_encoder,
        min_shared_table_copy_encoder,
        min_per_instance_with_copy_encoder,
        min_shared_circuit_shared_encoder,
    ]

    threshold_vs_full = {}
    threshold_vs_raw = {}
    for v in variants:
        threshold_vs_full[v.name] = threshold_summary(v, full_on_the_fly)
        threshold_vs_raw[v.name] = threshold_summary(v, raw_per_instance)

    # Selected schedule: full-state on-the-fly vs shared minimized program vs
    # per-instance tables.
    schedule_reps = [
        raw_per_instance,
        min_per_instance,
        full_on_the_fly,
        min_shared_table_shared_encoder,
    ]
    rows = argmin_schedule(schedule_reps, range(1, 16))
    runs = schedule_switches(rows)

    # Full accounting with weighted runtime example: op weight 1 bit/op.
    rows_weighted = argmin_schedule(
        schedule_reps, range(1, 16), T=1, op_weight=Fraction(1)
    )

    return {
        "variants": [
            {
                "name": v.name,
                "program_bits": v.program_bits,
                "shared_encoder_bits": v.shared_encoder_bits,
                "state_bits": v.state_bits,
                "table_bits": v.table_bits,
                "copy_encoder_bits": v.copy_encoder_bits,
                "gates": v.gates,
                "runtime_ops": v.runtime_ops,
                "storage_formula": f"{v.program_bits + v.shared_encoder_bits} + n*({v.state_bits + v.table_bits + v.copy_config_bits + v.copy_encoder_bits})",
            }
            for v in variants
        ],
        "thresholds_vs_full_state_on_the_fly": threshold_vs_full,
        "thresholds_vs_per_instance_raw_table": threshold_vs_raw,
        "schedule_storage_one_to_fifteen": [
            {"n": row["n"], "winners": row["winners"], "min_cost": row["min_cost"]}
            for row in rows
        ],
        "schedule_storage_runs": runs,
        "schedule_weighted_w1_T1": [
            {"n": row["n"], "winners": row["winners"], "min_cost": row["min_cost"]}
            for row in rows_weighted
        ],
        "weighted_runs": schedule_switches(rows_weighted),
    }


# ---------------------------------------------------------------------------
# 3. Flat-table sharing across k distinct rules (accounting k-switch)
# ---------------------------------------------------------------------------

def flat_table_k_switch() -> dict:
    """n=8 copies of 3-input Boolean rules; T=8-bit truth tables.

    Shared flattened table: program 8*k bits plus per-copy rule selector
    ceil(log2 k) bits.  Per-instance tables: 8*n bits.  Common per-copy state
    bits cancel and are omitted.  Selector-free variant is reported too.
    """
    n = 8
    T = 8
    rows = []
    for k in range(1, 9):
        selector = ceil_log2(k)
        per_instance = T * n
        shared_charged = T * k + n * selector
        shared_free = T * k
        rows.append(
            {
                "k": k,
                "selector_bits_per_copy": selector,
                "per_instance_bits": per_instance,
                "shared_selector_charged_bits": shared_charged,
                "shared_selector_free_bits": shared_free,
                "winner_charged": (
                    "shared"
                    if shared_charged < per_instance
                    else ("tie" if shared_charged == per_instance else "per_instance")
                ),
                "winner_free": (
                    "shared"
                    if shared_free < per_instance
                    else ("tie" if shared_free == per_instance else "per_instance")
                ),
            }
        )
    return {
        "n": n,
        "T": T,
        "condition_charged": "T*k + n*ceil_log2(k) < T*n",
        "condition_free": "T*k < T*n  (iff k < n)",
        "rows": rows,
        "thresholds": {
            "charged": "shared wins k<=4, tie k=5, per-instance wins k>=6",
            "free": "shared wins k<=7, tie k=8",
        },
        "classification": "accounting: deduplication of identical rule tables plus selector metadata",
    }


# ---------------------------------------------------------------------------
# 4. Structural sharing across rules: BDD and circuit examples
# ---------------------------------------------------------------------------

def _bdd_nodes_at_order(tt: int, order: Sequence[int]):
    return _robdd_roots(tt, 3, tuple(order))


def rule90_rule150_bdd_example(c_node: int = 3) -> dict:
    """Pair {Rule 90, Rule 150}: individual sum 8 nodes, shared union 5."""
    b90 = best_robdd(90, 3)
    b150 = best_robdd(150, 3)
    sh = shared_multiroot_robdd([90, 150], 3)
    _, nodes90, _ = _bdd_nodes_at_order(90, sh["order"])
    _, nodes150, _ = _bdd_nodes_at_order(150, sh["order"])
    rule90_subset_rule150 = nodes90 <= nodes150
    root_table_bits = 2 * ceil_log2(sh["union_nodes"] + 2)
    table_rep = Representation("per_instance_table", table_bits=8)
    separate_rep = Representation(
        "separate_per_rule_bdd",
        program_bits=c_node * sh["sum_individual_min_nodes"],
    )
    shared_rep = Representation(
        "shared_multiroot_bdd",
        program_bits=c_node * sh["union_nodes"],
        copy_config_bits=1,  # one rule-selector bit per copy
    )
    shared_root_charged_rep = Representation(
        "shared_multiroot_bdd_root_table",
        program_bits=c_node * sh["union_nodes"],
        shared_encoder_bits=root_table_bits,
        copy_config_bits=1,
    )
    shared_free_rep = Representation(
        "shared_multiroot_bdd_hardwired_root",
        program_bits=c_node * sh["union_nodes"],
        copy_config_bits=0,
    )

    def run_case(reps, label):
        rows = argmin_schedule(reps, range(1, 15))
        return {
            "label": label,
            "scheme_costs_formula": {
                r.name: {
                    "program": r.program_bits + r.shared_encoder_bits,
                    "per_copy": r.copy_config_bits
                    + r.table_bits
                    + r.state_bits,
                }
                for r in reps
            },
            "rows_n1_to_n14": [
                {
                    "n": row["n"],
                    "winners": row["winners"],
                    "min_cost": row["min_cost"],
                    "costs": row["costs"],
                }
                for row in rows
            ],
            "runs": schedule_switches(rows),
            "thresholds": {
                reps[i].name + "_vs_" + reps[j].name: threshold_summary(
                    reps[i], reps[j]
                )
                for i in range(len(reps))
                for j in range(i + 1, len(reps))
            },
        }

    return {
        "rules": [90, 150],
        "rules_forms": {str(90): rule_form(90), str(150): rule_form(150)},
        "individual_min_nodes": sh["individual_min_nodes"],
        "sum_individual_min_nodes": sh["sum_individual_min_nodes"],
        "best_common_order": list(sh["order"]),
        "best_common_order_names": [RULE_VAR_NAMES[j] for j in sh["order"]],
        "shared_union_nodes": sh["union_nodes"],
        "common_order_attains_individual_minima": sh[
            "common_order_attains_individual_minima"
        ],
        "saving_nodes": sh["sum_individual_min_nodes"] - sh["union_nodes"],
        "rule90_node_set_subset_of_rule150": rule90_subset_rule150,
        "root_table_bits_if_charged": root_table_bits,
        "node_width": c_node,
        "cases": [
            run_case(
                [table_rep, shared_rep, separate_rep],
                "selector_charged_root_free",
            ),
            run_case(
                [table_rep, shared_root_charged_rep, separate_rep],
                "selector_charged_root_table_charged",
            ),
            run_case(
                [table_rep, shared_free_rep, separate_rep],
                "selector_free_hardwired_root",
            ),
        ],
    }


def complement_pair_circuit_example(bits_per_gate: int = 3) -> dict:
    """Rules 232 (majority) and 23 (its complement): exact separate minima 9
    gates, explicit universal 5-gate circuit."""
    c3 = circuit3_table()
    maj = majority_232_circuit()
    univ = complement_pair_universal_circuit()
    g232 = c3["min_gates"][232]
    g23 = c3["min_gates"][23]
    assert maj["gates"] == g232 == 4
    assert g23 == 5
    assert univ["gates"] == 5
    # Verify universal circuit outputs rule 232 for r=0, rule 23 for r=1.
    tt = univ["output_truth_tables"][0]
    slices = []
    for r in (0, 1):
        vals = []
        for idx in range(8):
            l = (idx >> 2) & 1
            c = (idx >> 1) & 1
            h = idx & 1
            assignment = r + 2 * l + 4 * c + 8 * h
            vals.append((tt >> assignment) & 1)
        slices.append(sum(v << idx for idx, v in enumerate(vals)))
    assert slices == [232, 23]

    bdd_sh = shared_multiroot_robdd([232, 23], 3)
    table_rep = Representation("per_instance_table", table_bits=8)
    separate_rep = Representation(
        "separate_per_rule_circuits",
        program_bits=(g232 + g23) * bits_per_gate,
        gates=g232 + g23,
    )
    universal_charged_rep = Representation(
        "universal_circuit_charged_rule_bit",
        program_bits=univ["gates"] * bits_per_gate,
        copy_config_bits=1,
        gates=univ["gates"],
    )
    universal_free_rep = Representation(
        "universal_circuit_hardwired_rule_bit",
        program_bits=univ["gates"] * bits_per_gate,
        gates=univ["gates"],
    )

    def run_case(reps, label):
        rows = argmin_schedule(reps, range(1, 16))
        return {
            "label": label,
            "rows_n1_to_n15": [
                {
                    "n": row["n"],
                    "winners": row["winners"],
                    "min_cost": row["min_cost"],
                    "costs": row["costs"],
                }
                for row in rows
            ],
            "runs": schedule_switches(rows),
            "thresholds": {
                reps[i].name + "_vs_" + reps[j].name: threshold_summary(
                    reps[i], reps[j]
                )
                for i in range(len(reps))
                for j in range(i + 1, len(reps))
            },
        }

    return {
        "rules": [232, 23],
        "rule_forms": {str(232): rule_form(232), str(23): rule_form(23)},
        "exact_min_gates": {str(232): g232, str(23): g23},
        "separate_exact_total_gates": g232 + g23,
        "majority_explicit_gates": maj["gates"],
        "majority_op_counts": maj["op_counts"],
        "universal_explicit_gates": univ["gates"],
        "universal_op_counts": univ["op_counts"],
        "universal_slices": slices,
        "gate_saving": (g232 + g23) - univ["gates"],
        "bdd_observation": {
            "individual_min_nodes": bdd_sh["individual_min_nodes"],
            "sum_individual_min_nodes": bdd_sh["sum_individual_min_nodes"],
            "best_common_order_union_nodes": bdd_sh["union_nodes"],
            "note": (
                "Ordinary ROBDD nodes carry terminal-labelled children; complement "
                "functions have disjoint node sets (union 8 = sum 8). Sharing "
                "complements would require complemented edges, outside this model; "
                "circuits provide the structural sharing here."
            ),
        },
        "bits_per_gate": bits_per_gate,
        "cases": [
            run_case(
                [table_rep, universal_charged_rep, separate_rep],
                "selector_charged",
            ),
            run_case(
                [table_rep, universal_free_rep, separate_rep],
                "selector_free",
            ),
        ],
    }


def affine_family_bdd_example(c_node: int = 5) -> dict:
    """Affine homogeneous rules on 3 variables: 8 rules, sum 17 nodes, union 10.

    Also computes the single-root parameterized BDD over rule bits + inputs
    (exact min over all 720 variable orders): 10 nodes, average 5 decisions.
    """
    family = [0, 170, 204, 102, 240, 90, 60, 150]
    sh = shared_multiroot_robdd(family, 3)
    # Average/worst runtime of the multi-root table under the best union order,
    # with uniform rule and uniform input assignments.
    per_rule_runtime = []
    for tt in family:
        st = robdd_stats(tt, 3, sh["order"])
        per_rule_runtime.append(
            {
                "rule": tt,
                "nodes": st["nodes"],
                "avg_decisions": st["avg_decisions"],
                "max_decisions": st["max_decisions"],
            }
        )
    avg_over_rules = sum((r["avg_decisions"] for r in per_rule_runtime), Fraction(0)) / len(family)
    max_over_rules = max(r["max_decisions"] for r in per_rule_runtime)

    # Parameterized joint function F(alpha_l, alpha_c, alpha_h, l, c, h)
    # Variables: j=0 l, j=1 c, j=2 h, j=3 alpha_l, j=4 alpha_c, j=5 alpha_h.
    n = 6
    joint_tt = 0
    for i in range(1 << n):
        l = (i >> 0) & 1
        c = (i >> 1) & 1
        h = (i >> 2) & 1
        al = (i >> 3) & 1
        ac = (i >> 4) & 1
        ah = (i >> 5) & 1
        joint_tt |= ((al & l) ^ (ac & c) ^ (ah & h)) << i
    joint = best_robdd(joint_tt, n)

    root_table_bits = 8 * ceil_log2(sh["union_nodes"] + 2)
    table_rep = Representation("per_instance_table", table_bits=8)
    separate_rep = Representation(
        "separate_per_rule_bdd",
        program_bits=c_node * sh["sum_individual_min_nodes"],
    )
    shared_rep = Representation(
        "shared_multiroot_bdd",
        program_bits=c_node * sh["union_nodes"],
        copy_config_bits=3,
    )
    shared_root_charged_rep = Representation(
        "shared_multiroot_bdd_root_table",
        program_bits=c_node * sh["union_nodes"],
        shared_encoder_bits=root_table_bits,
        copy_config_bits=3,
    )
    parameterized_rep = Representation(
        "parameterized_single_root_bdd",
        program_bits=c_node * joint["min_nodes"],
        copy_config_bits=3,
    )
    parameterized_free_rep = Representation(
        "parameterized_single_root_bdd_hardwired",
        program_bits=c_node * joint["min_nodes"],
    )
    shared_free_rep = Representation(
        "shared_multiroot_bdd_hardwired",
        program_bits=c_node * sh["union_nodes"],
    )

    def run_case(reps, label):
        rows = argmin_schedule(reps, range(1, 25))
        return {
            "label": label,
            "rows_n1_to_n24": [
                {
                    "n": row["n"],
                    "winners": row["winners"],
                    "min_cost": row["min_cost"],
                    "costs": row["costs"],
                }
                for row in rows
            ],
            "runs": schedule_switches(rows),
        }

    return {
        "family": family,
        "family_forms": {str(r): rule_form(r) for r in family},
        "individual_min_nodes": sh["individual_min_nodes"],
        "sum_individual_min_nodes": sh["sum_individual_min_nodes"],
        "best_common_order": list(sh["order"]),
        "best_common_order_names": [RULE_VAR_NAMES[j] for j in sh["order"]],
        "shared_union_nodes": sh["union_nodes"],
        "common_order_attains_individual_minima": sh[
            "common_order_attains_individual_minima"
        ],
        "per_rule_runtime_under_best_union_order": [
            {
                "rule": r["rule"],
                "nodes": r["nodes"],
                "avg_decisions": r["avg_decisions"],
                "max_decisions": r["max_decisions"],
            }
            for r in per_rule_runtime
        ],
        "multiroot_avg_decisions_over_uniform_rules": avg_over_rules,
        "multiroot_max_decisions": max_over_rules,
        "root_table_bits_if_charged": root_table_bits,
        "parameterized_joint_bdd": {
            "min_nodes": joint["min_nodes"],
            "best_order": list(joint["best_order"]),
            "variable_names": ["l", "c", "h", "alpha_l", "alpha_c", "alpha_h"],
            "best_order_names": [
                ["l", "c", "h", "alpha_l", "alpha_c", "alpha_h"][j]
                for j in joint["best_order"]
            ],
            "best_avg_decisions": joint["best_avg_decisions"],
            "best_max_decisions": joint["best_max_decisions"],
            "best_splits": joint["best_splits"],
        },
        "node_width": c_node,
        "cases": [
            run_case(
                [table_rep, shared_rep, separate_rep, parameterized_rep],
                "selector_charged_root_free",
            ),
            run_case(
                [table_rep, shared_root_charged_rep, separate_rep, parameterized_rep],
                "selector_charged_multiroot_root_table_charged",
            ),
            run_case(
                [table_rep, shared_free_rep, separate_rep, parameterized_free_rep],
                "selector_free_hardwired",
            ),
        ],
    }


def indicator_family_k_switch(c_node: int = 3) -> dict:
    """Prefix families of single-minterm indicator rules {2^0,...,2^{k-1}}.

    k distinct rules, one copy per rule (n=k).  Individual OBDD sizes are all 3
    nodes; best common-order union sizes are 3,4,6,7,10,11,13,14 for k=1..8.
    """
    family = [1 << j for j in range(8)]
    union_by_k = []
    for k in range(1, 9):
        sh = shared_multiroot_robdd(family[:k], 3)
        union_by_k.append(
            {
                "k": k,
                "sum_individual_min_nodes": sh["sum_individual_min_nodes"],
                "union_nodes": sh["union_nodes"],
                "order": list(sh["order"]),
                "order_names": [RULE_VAR_NAMES[j] for j in sh["order"]],
                "common_order_attains_individual_minima": sh[
                    "common_order_attains_individual_minima"
                ],
            }
        )

    schedules = []
    for selector_charged in (False, True):
        rows = []
        for k in range(1, 9):
            data = union_by_k[k - 1]
            n = k
            table = 8 * n
            separate = c_node * data["sum_individual_min_nodes"]
            selector_bits = n * ceil_log2(k) if selector_charged else 0
            # Root pointers are assumed free wiring in this table; the affine
            # example reports exact root-pointer sensitivity separately.
            shared = c_node * data["union_nodes"] + selector_bits
            costs = {"table": table, "separate": separate, "shared": shared}
            best = min(costs.values())
            winners = sorted(name for name, val in costs.items() if val == best)
            rows.append(
                {
                    "k": k,
                    "n": n,
                    "selector_charged": selector_charged,
                    "costs": costs,
                    "min_cost": best,
                    "winners": winners,
                }
            )
        schedules.append(
            {
                "selector_charged": selector_charged,
                "rows": rows,
                "winner_sequence": [row["winners"] for row in rows],
            }
        )
    return {
        "family": family,
        "c_node": c_node,
        "union_by_k": union_by_k,
        "schedules": schedules,
        "classification": "genuine structural BDD node sharing; optimal range depends on selector accounting",
    }


def order_mismatch_counterexample() -> dict:
    """Pair {Rule 27, Rule 92}: individual minima sum 6, best common union 7.

    A shared node table must use one common variable order; optimizing each
    rule's own order can be strictly cheaper than any common-order union.
    This refutes the naive claim U(F) <= sum_f N(f) in general.
    """
    pair = [27, 92]
    sh = shared_multiroot_robdd(pair, 3)
    return {
        "rules": pair,
        "individual_min_nodes": sh["individual_min_nodes"],
        "sum_individual_min_nodes": sh["sum_individual_min_nodes"],
        "best_union_nodes": sh["union_nodes"],
        "best_union_order": list(sh["order"]),
        "best_union_order_names": [RULE_VAR_NAMES[j] for j in sh["order"]],
        "common_order_attains_individual_minima": sh[
            "common_order_attains_individual_minima"
        ],
        "sizes_under_best_union_order": sh["sizes_under_order"],
        "counterexample": "best common-order union 7 > sum of individually optimal node counts 6",
    }


# ---------------------------------------------------------------------------
# 5. Runtime / compile-work / space-time tradeoffs
# ---------------------------------------------------------------------------

def runtime_and_compile_examples() -> dict:
    """Rule 232: table vs exact 4-gate circuit vs exact 4-node BDD."""
    c3 = circuit3_table()
    b232 = best_robdd(232, 3)
    maj = majority_232_circuit()
    assert c3["min_gates"][232] == 4 == maj["gates"]
    assert b232["min_nodes"] == 4
    # Declared compiler work (one deterministic compiler per representation):
    #  - truth table: evaluate all 8 rule entries -> 8 ops
    #  - gate circuit: emit 4 gates -> 4 ops
    #  - BDD: evaluate 8 entries + Shannon split nodes (splits) -> 8 + splits
    table_compile = 8
    circuit_compile = maj["gates"]
    bdd_compile = 8 + b232["best_splits"]

    return {
        "rule": 232,
        "form": rule_form(232),
        "truth_table_bits": 8,
        "circuit_gates": maj["gates"],
        "circuit_op_counts": maj["op_counts"],
        "bdd_min_nodes": b232["min_nodes"],
        "bdd_best_order": list(b232["best_order"]),
        "bdd_best_order_names": [RULE_VAR_NAMES[j] for j in b232["best_order"]],
        "bdd_avg_decisions": b232["best_avg_decisions"],
        "bdd_max_decisions": b232["best_max_decisions"],
        "declared_compile_ops": {
            "table": table_compile,
            "circuit": circuit_compile,
            "bdd": bdd_compile,
            "bdd_splits": b232["best_splits"],
        },
        "runtime_ops_per_query": {
            "table_lookup": 1,
            "circuit_gate_evals": maj["gates"],
            "bdd_avg_decisions": b232["best_avg_decisions"],
            "bdd_max_decisions": b232["best_max_decisions"],
        },
        "space_time_logic": {
            "cost_form": "C_X(n,T,w) = program_bits_X + w*compile_ops_X + n*(state_common + w*T*runtime_ops_X)",
            "table_vs_circuit": {
                "program_bits": {"table": 8, "circuit": maj["gates"] * 1},
                "note": "circuit program bits = gates * declared bits_per_gate",
                "difference_signed_table_minus_circuit_for_cgate": (
                    "(8 - 4*c_gate) + w*((8-4) + n*T*(1-4))"
                ),
            },
            "bdd_vs_table": {
                "program_bits": {"table": 8, "bdd": b232["min_nodes"] * 1},
                "difference_signed_table_minus_bdd_for_cnode": (
                    "(8 - 4*c_node) + w*((8 - bdd_compile) + n*T*(1 - 8/3))"
                ),
            },
        },
    }


# ---------------------------------------------------------------------------
# 6. Two-part MDL comparison
# ---------------------------------------------------------------------------

def mdl_comparison_examples() -> dict:
    """Matched threshold and divergence examples for two-part MDL."""
    # Matched threshold: table per instance vs shared table with common state s.
    T, s = 8, 1
    per_instance = Representation("mdl_per_instance", state_bits=s, table_bits=T)
    shared = Representation("mdl_shared", program_bits=T, state_bits=s)
    matched_summary = threshold_summary(shared, per_instance)
    matched_rows = []
    for n in range(1, 5):
        L_model_shared, L_data_shared = T, n * s
        L_model_inst, L_data_inst = 0, n * (s + T)
        assert two_part_mdl_length(L_model_shared, L_data_shared) == storage_bits(shared, n)
        assert two_part_mdl_length(L_model_inst, L_data_inst) == storage_bits(per_instance, n)
        matched_rows.append(
            {
                "n": n,
                "shared_mdl": {
                    "L_model": L_model_shared,
                    "L_data_given_model": L_data_shared,
                    "sum": L_model_shared + L_data_shared,
                },
                "per_instance_mdl": {
                    "L_model": L_model_inst,
                    "L_data_given_model": L_data_inst,
                    "sum": L_model_inst + L_data_inst,
                },
            }
        )

    # Divergence: n identical copies.  A two-part MDL code with a repeat model
    # can describe n identical finite objects by one copy plus a copy count,
    # while realization still provisions n independent persistent state copies
    # whenever copies evolve under independent inputs.
    per_copy_state = 2
    repeat_model_overhead = 1
    divergence_rows = []
    for n in (1, 2, 4, 8, 16, 32):
        repeat_code = repeat_model_overhead + ceil_log2(n)
        realization_state_bits = n * per_copy_state
        divergence_rows.append(
            {
                "n": n,
                "mdl_repeat_code_bits": repeat_code,
                "realization_state_bits": realization_state_bits,
                "difference_realization_minus_repeat": realization_state_bits
                - repeat_code,
            }
        )

    return {
        "matched_threshold": {
            "T": T,
            "s": s,
            "threshold": matched_summary,
            "rows_n1_to_n4": matched_rows,
            "identity": "storage_bits(rep,n) = L(M) + L(D|M) when per-copy residual bits = per_copy_storage_bits(rep)",
        },
        "divergence_identical_copies": {
            "per_copy_state_bits": per_copy_state,
            "repeat_model_overhead": repeat_model_overhead,
            "rows": divergence_rows,
            "explanation": (
                "MDL describes a repeated data ensemble with O(log n) repetition "
                "metadata; realization must still hold independent state per copy "
                "when inputs are independent. The two quantities differ by "
                "n*s - (c + ceil(log2 n))."
            ),
        },
        "differences_from_two_part_mdl": [
            "MDL optimizes prefix-code description length over a model class; the realization model fixes encodings and charges exact bits/gates.",
            "Per-copy runtime and offline compile work are not MDL description lengths; our weighted model adds w*(compile_ops+n*T*runtime_ops) as an explicitly separate resource coordinate.",
            "Repeated identical copies compress in MDL data description but not in independently evolving per-copy state.",
            "Encoder/interface/root-table bits are design-time overheads with shared-vs-per-copy placement; MDL only has a single model-length budget.",
        ],
    }


# ---------------------------------------------------------------------------
# 7. Classification summary: accounting change vs genuine tradeoff
# ---------------------------------------------------------------------------

def accounting_vs_tradeoff_classification() -> list[dict]:
    return [
        {
            "example": "sharing identical table across n copies",
            "threshold": "n >= 2 for every T > 0",
            "classification": "accounting-deduplication",
            "genuine_algorithmic_tradeoff": False,
            "reason": "Same fixed table counted once vs n times; difference (n-1)*T is pure placement/deduplication.",
        },
        {
            "example": "flat table over k distinct rules with n=8 copies",
            "threshold": "shared iff k*8 + 8*ceil(log2 k) < 64; charged: k<=4 win, k=5 tie, k>=6 lose",
            "classification": "accounting-deduplication + metadata",
            "genuine_algorithmic_tradeoff": False,
            "reason": "No compression of distinct tables; savings are duplicate-rule deduplication offset by selector bits.",
        },
        {
            "example": "4-state raw machine minimized to 2-state quotient",
            "threshold": "genuine state bits 2->1 and table 20->6; vs full-state on-the-fly threshold n=11 with shared table+encoder, n=7 with free encoder, n=5 with encoder only; never with per-copy encoder",
            "classification": "genuine state/table reduction, accounting-dependent crossover",
            "genuine_algorithmic_tradeoff": True,
            "reason": "2-state quotient is exact minimum (both outputs occur); whether the saving pays for finite n depends on shared vs per-copy encoder/interface accounting.",
        },
        {
            "example": "Rule 90 + Rule 150 shared multi-root BDD",
            "threshold": "union 5 nodes vs separate sum 8; schedule depends on node width, selector and root-table accounting",
            "classification": "genuine structural sharing + accounting-dependent winning window",
            "genuine_algorithmic_tradeoff": True,
            "reason": "Common-order node set is strict subset union (5 < 8); selector bits and root pointers can create/reverse finite-n windows.",
        },
        {
            "example": "Rules 232 + 23 complement pair compiled circuit",
            "threshold": "exact separate minima 4+5=9 gates vs explicit universal 5 gates; with 3 bits/gate and charged selector: table n<=2, universal n=3..11, tie n=12, separate n>=13",
            "classification": "genuine structural sharing + accounting-dependent winning window",
            "genuine_algorithmic_tradeoff": True,
            "reason": "Exact minimum separate gate count 9 exceeds explicit universal 5; per-copy selector accounting creates the reversal at large n.",
        },
        {
            "example": "affine 8-rule family BDD",
            "threshold": "sum 17 nodes vs union 10 nodes; parameterized single-root BDD also 10 nodes; runtime 3/2 vs 5 avg decisions",
            "classification": "genuine structural sharing + runtime/root-table accounting",
            "genuine_algorithmic_tradeoff": True,
            "reason": "Node union strictly smaller than sum; whether multi-root or parameterized form wins depends on root tables, selector bits, and whether rule bits are dynamic or hardwired.",
        },
        {
            "example": "indicator family k=1..8 one copy per rule",
            "threshold": "union nodes 14 vs sum 24 at k=8; hardwired selector: table at k=1, shared for k>=2; charged selector: shared at k=2,4, table tie k=3, table for k>=5",
            "classification": "genuine structural sharing + nonmonotone selector accounting",
            "genuine_algorithmic_tradeoff": True,
            "reason": "Common-order union shares subgraphs; charged selector bits jump at powers of two and can make the optimal representation switch nonmonotonically with k.",
        },
        {
            "example": "common-order BDD sharing pair {27,92}",
            "threshold": "individual min sum 6 < best common-order union 7",
            "classification": "genuine representation-constraint tradeoff",
            "genuine_algorithmic_tradeoff": True,
            "reason": "Each function's best variable order differs; forcing one shared order can increase total node count relative to separate optimal programs.",
        },
        {
            "example": "table vs compiled circuit vs BDD for Rule 232",
            "threshold": "depends on bits/node and bits/gate, op_weight w, and total copy-steps n*T; compile work and runtime can offset storage savings",
            "classification": "genuine space-time and encoding-width tradeoff",
            "genuine_algorithmic_tradeoff": True,
            "reason": "Smaller program storage trades against gate decisions/lookups and compile ops; node/gate encoding widths are accounting parameters that change breakpoints.",
        },
        {
            "example": "MDL repeat code for n identical copies",
            "threshold": "MDL repeat residual c+ceil(log2 n) vs realization n*s state bits",
            "classification": "accounting-scope difference",
            "genuine_algorithmic_tradeoff": False,
            "reason": "Description length of a data ensemble is not per-copy physical state when copies evolve independently.",
        },
    ]


# ---------------------------------------------------------------------------
# 8. Independent per-rule threshold theorem example
# ---------------------------------------------------------------------------

def multi_rule_independent_example() -> dict:
    """Uniform distinct-rule threshold: n=24 copies, T=8, P=16.

    If k distinct rules each have m=n/k copies, then for each rule the shared
    program cost P+n_r*S beats per-instance tables n_r*(S+T) iff n_r*T>P,
    i.e. (n/k)*T > P or k < n*T/P.  With n=24, T=8, P=16: k < 12; tie at
    k=12; per-instance wins for k>12.  Also reports a mixed multiplicity case.
    """
    n, T, P = 24, 8, 16
    rows = []
    for k in range(1, 25):
        if n % k:
            continue
        m = n // k
        rec = per_rule_independent_choice(m, T, P)
        total = k * min(rec["cost_baseline"], rec["cost_shared"])
        rows.append(
            {
                "k": k,
                "copies_per_rule": m,
                "per_rule_winner": rec["winner"],
                "per_rule_baseline": rec["cost_baseline"],
                "per_rule_shared": rec["cost_shared"],
                "total_optimal_bits": total,
                "all_rules_shared": rec["winner"] == "A",
                "tie": rec["winner"] == "tie",
            }
        )
    mixed = multi_rule_independent_optimum(
        [3, 1, 8, 12], [8, 8, 8, 8], [16, 16, 16, 16]
    )
    return {
        "n": n,
        "T": T,
        "P": P,
        "threshold_condition": "per rule shared iff (n_r*T) > P; for n/k copies each iff k < n*T/P",
        "threshold_value": Fraction(n * T, P),
        "rows_for_divisors_of_n": rows,
        "mixed_example": {
            "multiplicities": [3, 1, 8, 12],
            "per_rule_winners": [r["winner"] for r in mixed["per_rule"]],
            "strict_shared_rule_count": mixed["strict_shared_rule_count"],
            "tie_rule_count": mixed["tie_rule_count"],
            "total_optimal_cost": mixed["total_optimal_cost"],
        },
    }
