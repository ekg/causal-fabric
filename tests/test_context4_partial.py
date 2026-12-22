"""Exact tests for Round-4 lane 2: partial-observation / don't-care minimization."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest

from experiments.context4_partial.algorithms import (
    bruteforce_min_spec_replacement,
    certify_closed_cover,
    min_closed_cover,
    min_partition_quotient,
    min_quotient_of_region,
    ordinary_mealy_minimization,
)
from experiments.context4_partial.run_all import build_results, jsonable
from experiments.context4_partial.semantics import (
    DC,
    DontCareSpec,
    MealyMachine,
    PartialObservationContext,
    PartialTransitionMachine,
    check_context_replacement,
    check_spec_replacement,
    check_undefined_equivalence,
    compatibility_matrix,
    context_is_empty_observation,
    context_is_full_observation,
    dontcare_to_undefined_abort,
    induced_spec,
    incompatibility_witness,
    undefined_equivalence_classes,
    undefined_to_dontcare_free,
    validate_context,
    validate_spec,
)
from experiments.context4_partial.witnesses import (
    exact_chromatic_number,
    graph_coloring_machine,
    three_state_context,
    three_state_direct_spec,
    three_state_region,
)


@pytest.fixture(scope="module")
def results():
    return build_results()


def test_three_state_witness_cover_strictly_beats_partition_and_region_quotient(results):
    w3 = results["witness_3state"]
    spec = three_state_direct_spec()
    R = three_state_region()
    E = three_state_context()
    assert w3["induced_equals_direct"]
    assert compatibility_matrix(spec)[(0, 1)] is True
    assert compatibility_matrix(spec)[(0, 2)] is True
    assert compatibility_matrix(spec)[(1, 2)] is False
    assert incompatibility_witness(spec, 1, 2) == ("a",)
    assert incompatibility_witness(spec, 0, 1) is None

    # Minimum arbitrary replacement = closed cover = 2 states (1 bit).
    mcc = w3["min_closed_cover"]
    assert mcc["min_states"] == 2 and mcc["min_bits"] == 1
    assert mcc["covers"] == [((0, 1), (0, 2))]
    assert w3["cover_certificate"]["ok"]

    # Explicit replacement machine from the overlapping closed cover.
    rep = w3["direct_replacement"]
    assert rep["ok"] and rep["counterexample"] is None
    assert rep["reachable_states"] == 2 and rep["persistent_bits"] == 1
    assert rep["transition"] == {(0, "a"): 1, (1, "a"): 0}
    assert rep["output"] == {(0, "a"): 0, (1, "a"): 1}
    assert rep["initial"] == (0,)
    assert rep["initial_map"] == {0: 0, 1: 0}

    # Context lift of the same cover to a raw total Mealy replacement.
    crep = w3["context_replacement"]
    assert crep["ok"] and crep["counterexample"] is None
    assert crep["reachable_replacement_states"] == 2
    assert crep["persistent_bits"] == 1
    assert crep["transition"] == {(0, "a"): 1, (1, "a"): 0}
    assert crep["output"] == {(0, "a"): 0, (1, "a"): 1}
    assert crep["initial"] == (0,)
    assert crep["initial_map"] == {0: 0, 1: 0}

    # Independent exhaustive raw-machine check: no 1-state raw replacement.
    bf = w3["bruteforce_context_raw"]
    assert bf["min_states"] == 2 and bf["min_bits"] == 1
    assert bf["examined_by_k"][1] == 3  # three raw output choices, one state
    assert bf["examined_by_k"][2] == 36

    # Every partition quotient of the induced spec needs 3 states (2 bits).
    mpq = w3["min_partition_quotient"]
    assert mpq["min_states"] == 3 and mpq["min_bits"] == 2
    assert mpq["partitions"] == [((0,), (1,), (2,))]
    # All partitions with <=2 blocks fail; there are four of them.
    assert len(mpq["failures_small"]) == 4
    reasons = {f["reason"] for f in mpq["failures_small"]}
    assert reasons == {"incompatible_pair", "transition_splits_block"}
    # Full-interface Mealy congruence quotient of R is also 3 states.
    qr = w3["min_quotient_of_region"]
    assert qr["min_reachable_states"] == 3 and qr["min_bits"] == 2
    assert qr["congruence_count"] == 1  # only the identity congruence
    assert w3["strict_cover_beats_partition"]
    assert w3["strict_cover_beats_region_quotient"]
    assert w3["partition_equals_region_quotient"]

    # Direct brute force agrees with the closed-cover minimum on the spec.
    assert w3["bruteforce_direct"]["min_states"] == 2
    assert w3["bruteforce_direct"]["examined_by_k"] == {1: 2, 2: 16}


def test_exhaustive_small_classes_and_minimality(results):
    ex = results["exhaustive_closed_cover_checks"]
    for key in ("n2_totalT", "n3_totalT", "n2_freeT", "n3_freeT"):
        block = ex[key]
        assert block["cover_bruteforce_min_mismatches"] == 0
        assert block["partition_below_cover_violations"] == 0
        assert block["constructed_replacement_invalid"] == 0
        assert block["no_dc_gaps"] == 0
    assert ex["n2_totalT"]["spec_count"] == 36
    assert ex["n2_totalT"]["strict_cover_beats_partition_gaps"] == 0
    assert ex["n2_freeT"]["spec_count"] == 81
    assert ex["n2_freeT"]["strict_cover_beats_partition_gaps"] == 0
    assert ex["n3_totalT"]["spec_count"] == 729
    assert ex["n3_totalT"]["strict_cover_beats_partition_gaps"] == 6
    assert ex["n3_totalT"]["gap_canonical_forms_under_state_relabeling"] == 1
    assert ex["n3_freeT"]["spec_count"] == 1728
    assert ex["n3_freeT"]["strict_cover_beats_partition_gaps"] == 6
    assert ex["n3_freeT"]["gap_canonical_forms_under_state_relabeling"] == 1
    # The witness is the canonical minimal non-partition gap.
    gap_machines = ex["n3_totalT_gap_machines"]
    assert len(gap_machines) == 6
    assert gap_machines[0]["output"]["(0, 0)"] == "DC"


def test_two_state_contextual_witnesses_are_smallest_raw_state_gaps(results):
    hidden = results["witness_2state_hidden_output"]
    assert hidden["min_closed_cover"]["states"] == 1
    assert hidden["min_closed_cover"]["bits"] == 0
    assert hidden["min_partition_quotient"]["states"] == 1
    assert hidden["min_quotient_of_region"]["states"] == 2
    assert hidden["min_quotient_of_region"]["bits"] == 1
    assert hidden["context_replacement"]["ok"]
    assert hidden["context_replacement"]["reachable_states"] == 1
    assert hidden["bruteforce_raw"]["min_states"] == 1
    assert hidden["bruteforce_raw"]["examined_by_k"][1] == 2

    restricted = results["witness_2state_input_restriction"]
    assert restricted["min_closed_cover"]["states"] == 1
    assert restricted["min_partition_quotient"]["states"] == 1
    assert restricted["min_quotient_of_region"]["states"] == 2
    assert restricted["context_replacement"]["ok"]
    assert restricted["context_replacement"]["reachable_states"] == 1

    # One-state region cannot have a strict quotient-vs-arbitrary gap.
    R1 = MealyMachine(
        name="R1",
        states=(0,),
        inputs=("a",),
        outputs=(0,),
        transition={(0, "a"): 0},
        output={(0, "a"): 0},
        initial=(0,),
    )
    E1 = PartialObservationContext(
        name="E1", allowed_inputs=("a",), observation_map={0: DC}
    )
    spec1 = induced_spec(R1, E1)
    assert min_closed_cover(spec1)["min_states"] == 1
    assert min_quotient_of_region(R1, E1)["min_reachable_states"] == 1


def test_nonunique_minimum_closed_cover_and_nonisomorphic_replacements(results):
    nu = results["nonunique_minimum"]
    assert nu["min_closed_cover"]["states"] == 2
    assert nu["min_closed_cover"]["bits"] == 1
    assert nu["min_closed_cover"]["cover_count"] >= 2
    assert nu["cover_a"]["certificate"]["ok"]
    assert nu["cover_b"]["certificate"]["ok"]
    assert nu["cover_a"]["ok"] and nu["cover_b"]["ok"]
    assert nu["nonisomorphic_minimum_replacements"]
    assert not nu["replacements_isomorphic"]
    # A partition quotient of the same size also exists here: this fixture
    # isolates non-uniqueness, not a cover-vs-partition gap.
    assert nu["min_partition_quotient"]["states"] == 2


def test_missing_transition_undefined_versus_free_dontcare(results):
    u = results["undefined_vs_dontcare"]
    assert u["distinction_holds"]
    mt = u["missing_transition_example"]
    assert mt["undefined_classes"]["class_count"] == 2
    assert mt["undefined_classes"]["persistent_bits"] == 1
    assert mt["undefined_bruteforce"]["min_states"] == 2
    assert mt["undefined_bruteforce"]["examined_by_k"] == {1: 3, 2: 25}
    assert mt["undefined_quotient_check_ok"]
    assert mt["free_dontcare_interpretation_min_states"] == 1
    assert mt["free_dontcare_interpretation_min_bits"] == 0
    assert mt["free_replacement_ok"]
    ok_abort, cex_abort = mt["one_state_abort_conflict"]
    assert ok_abort is False and cex_abort is not None

    mo = u["missing_output_example"]
    assert mo["undefined_state_count"] == 3
    assert mo["undefined_bits"] == 2
    assert mo["free_dontcare_states"] == 2
    assert mo["free_dontcare_bits"] == 1

    # Direct unit check: converting P2 missing transition to free recovery
    # gives a 1-state closed cover; abort semantics remains 2 states.
    p2 = PartialTransitionMachine(
        name="P2_direct",
        states=(0, 1),
        inputs=("a",),
        outputs=(0, 1),
        transition={(0, "a"): 0},
        output={(0, "a"): 0},
        initial=(0, 1),
    )
    free = undefined_to_dontcare_free(p2)
    assert min_closed_cover(free)["min_states"] == 1
    undef = undefined_equivalence_classes(p2)
    assert undef["class_count"] == 2
    qok, qcex = check_undefined_equivalence(
        p2, undef["quotient"], {s: undef["class_of"][s] for s in p2.states}
    )
    assert qok, qcex
    # Interpreting the DC output of the 3-state witness as abort gives 3 states.
    w3 = three_state_direct_spec()
    assert undefined_equivalence_classes(dontcare_to_undefined_abort(w3))["class_count"] == 3
    assert min_closed_cover(w3)["min_states"] == 2


def test_graph_coloring_hardness_reduction_family(results):
    hf = results["hardness_family"]
    assert hf["total_mismatches"] == 0
    assert hf["exhaustive_n_1_to_4"]["graph_count"] == 75
    assert hf["exhaustive_n_1_to_4"]["mismatch_count"] == 0
    assert all(entry["match"] and entry["cover_certificate_ok"] for entry in hf["selected"])

    # Direct checks of small graphs and the reduction's structural formula.
    assert exact_chromatic_number(5, []) == 1
    c5 = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]
    k5 = [(i, j) for i in range(5) for j in range(i + 1, 5)]
    assert exact_chromatic_number(5, c5) == 3
    assert exact_chromatic_number(5, k5) == 5
    m_c5 = graph_coloring_machine(5, c5)
    assert len(m_c5.states) == 7
    assert m_c5.initial == m_c5.states
    mcc = min_closed_cover(m_c5)
    assert mcc["min_states"] == 5  # chi(C5)+2
    cert = certify_closed_cover(m_c5, mcc["covers"][0])
    assert cert["ok"]
    # Anchors P and Q are pairwise incompatible and isolated from vertices.
    comp = compatibility_matrix(m_c5)
    assert comp[(5, 6)] is False
    for x in range(5):
        assert comp[(5, x)] is False
        assert comp[(6, x)] is False
    for u, v in c5:
        assert comp[(u, v)] is False
    assert comp[(0, 2)] is True
    # Dropping an anchor set must fail closed cover validation.
    cover = list(mcc["covers"][0])
    without_anchor = [block for block in cover if 5 not in block]
    assert not certify_closed_cover(m_c5, without_anchor)["ok"]


def test_empty_and_full_sanity_limits(results):
    s = results["sanity_limits"]
    assert s["full_observation"]["region_count"] == 16
    assert s["full_observation"]["failures"] == 0
    assert s["empty_observation"]["region_count"] == 16
    assert s["empty_observation"]["failures"] == 0
    assert s["empty_observation"]["arbitrary_replacement_states"] == 1
    assert s["empty_observation"]["arbitrary_replacement_bits"] == 0
    # Under full-interface congruence, hidden outputs can still leave C_quotR>0.
    assert 2 in s["empty_observation"]["region_quotient_reachable_values"]
    zero = s["zero_interaction"]
    assert zero["induced_inputs"] == ()
    assert zero["min_closed_cover_states"] == 1
    assert zero["min_closed_cover_bits"] == 0
    assert zero["min_partition_quotient_states"] == 1
    assert zero["min_quotient_of_region_reachable_states"] == 1
    assert zero["replacement_ok"]

    # Direct full/empty context flags.
    R = MealyMachine(
        name="R2",
        states=(0, 1),
        inputs=("a",),
        outputs=(0, 1),
        transition={(0, "a"): 1, (1, "a"): 0},
        output={(0, "a"): 0, (1, "a"): 1},
        initial=(0, 1),
    )
    E_full = PartialObservationContext("Ef", ("a",), {0: 0, 1: 1})
    E_empty = PartialObservationContext("Ee", ("a",), {0: DC, 1: DC})
    assert context_is_full_observation(R, E_full)
    assert not context_is_empty_observation(R, E_full)
    assert context_is_empty_observation(R, E_empty)
    assert ordinary_mealy_minimization(R)["state_count"] == 2
    assert min_closed_cover(induced_spec(R, E_full))["min_states"] == 2
    assert min_quotient_of_region(R, E_full)["min_reachable_states"] == 2
    assert min_closed_cover(induced_spec(R, E_empty))["min_states"] == 1
    assert min_quotient_of_region(R, E_empty)["min_reachable_states"] == 2


def test_semantics_validation_fixed_point_and_simulation_witnesses():
    # Two-step incompatibility witness (a free first output, conflict second step).
    spec = DontCareSpec(
        name="two_step_conflict",
        states=(0, 1, 2, 3),
        inputs=("a",),
        outputs=(0, 1),
        transition={(0, "a"): 1, (1, "a"): 1, (2, "a"): 3, (3, "a"): 3},
        output={(0, "a"): DC, (1, "a"): 0, (2, "a"): DC, (3, "a"): 1},
        initial=(0, 2),
    )
    comp = compatibility_matrix(spec)
    assert comp[(0, 2)] is False
    assert incompatibility_witness(spec, 0, 2) == ("a", "a")
    assert incompatibility_witness(spec, 0, 1) is None

    # A free transition imposes no successor compatibility constraint.
    free = DontCareSpec(
        name="free_transition",
        states=(0, 1, 2),
        inputs=("a",),
        outputs=(0, 1),
        transition={(0, "a"): DC, (1, "a"): 1, (2, "a"): 2},
        output={(0, "a"): DC, (1, "a"): 0, (2, "a"): 1},
        initial=(0, 1, 2),
    )
    fcomp = compatibility_matrix(free)
    assert fcomp[(0, 1)] is True
    assert fcomp[(0, 2)] is True
    assert fcomp[(1, 2)] is False

    # Validation rejects malformed specs/contexts.
    bad_spec = DontCareSpec(
        name="bad",
        states=(0,),
        inputs=("a",),
        outputs=(0,),
        transition={(0, "a"): 99},
        output={(0, "a"): 0},
        initial=(0,),
    )
    with pytest.raises(ValueError):
        validate_spec(bad_spec)
    bad_ctx = PartialObservationContext("bad", ("z",), {0: 0})
    R = MealyMachine(
        name="R1",
        states=(0,),
        inputs=("a",),
        outputs=(0,),
        transition={(0, "a"): 0},
        output={(0, "a"): 0},
        initial=(0,),
    )
    with pytest.raises(ValueError):
        validate_context(R, bad_ctx)

    # Simulation check catches a specified output conflict and accepts a DC path.
    spec2 = DontCareSpec(
        name="sim",
        states=(0, 1),
        inputs=("a",),
        outputs=(0, 1),
        transition={(0, "a"): 1, (1, "a"): 1},
        output={(0, "a"): DC, (1, "a"): 0},
        initial=(0,),
    )
    good = MealyMachine(
        name="good",
        states=(0,),
        inputs=("a",),
        outputs=(0, 1),
        transition={(0, "a"): 0},
        output={(0, "a"): 0},
        initial=(0,),
    )
    assert check_spec_replacement(spec2, good, {0: 0}) == (True, None)
    bad = MealyMachine(
        name="bad",
        states=(0,),
        inputs=("a",),
        outputs=(0, 1),
        transition={(0, "a"): 0},
        output={(0, "a"): 1},
        initial=(0,),
    )
    ok, cex = check_spec_replacement(spec2, bad, {0: 0})
    assert ok is False and cex == ("a", "a")


def test_results_json_matches_builder(results):
    path = ROOT / "experiments" / "context4_partial" / "results.json"
    data = json.loads(path.read_text())
    assert data == jsonable(results)
    assert data["witness_3state"]["min_closed_cover"]["min_states"] == 2
    assert data["witness_3state"]["min_partition_quotient"]["min_states"] == 3
    assert data["witness_3state"]["context_replacement"]["ok"] is True
