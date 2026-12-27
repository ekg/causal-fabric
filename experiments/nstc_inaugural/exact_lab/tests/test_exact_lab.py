"""Tests for the NSTC inaugural exact_lab (exact enumeration + verifier + mutations)."""

from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path

import pytest

LANE_DIR = Path(__file__).resolve().parents[1]
if str(LANE_DIR) not in sys.path:
    sys.path.insert(0, str(LANE_DIR))

import core  # noqa: E402
import run_all  # noqa: E402
import verifier  # noqa: E402


# ---------------------------------------------------------------------------
# Fixtures and helpers
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def payload() -> dict:
    return json.loads((LANE_DIR / "data" / "results.json").read_text())


@pytest.fixture(scope="session")
def verified(payload: dict) -> dict:
    return verifier.verify_results(payload)


def _row(payload: dict, n: int, k: int) -> dict:
    return next(
        r
        for r in payload["experiments"]["identifiability_census"]["rows"]
        if r["n"] == n and r["k"] == k
    )


def _witness(payload: dict, name: str) -> dict:
    return payload["experiments"]["identifiability_census"]["witnesses"][name]


def _mutated(payload: dict, mutator) -> dict:
    clone = copy.deepcopy(payload)
    mutator(clone)
    return clone


# ---------------------------------------------------------------------------
# Result validity, reproducibility, schema
# ---------------------------------------------------------------------------


def test_valid_results_and_manifest(payload: dict, verified: dict) -> None:
    assert payload["ok"] is True
    assert payload["verifier"]["ok"] is True
    assert verified["ok"] is True
    assert verified["errors"] == []

    blob = (LANE_DIR / "data" / "results.json").read_bytes()
    manifest = json.loads((LANE_DIR / "manifest.json").read_text())
    assert manifest["results_sha256"] == hashlib.sha256(blob).hexdigest()
    assert manifest["results_bytes"] == len(blob)
    assert manifest["verifier_ok"] is True
    for name, sha in manifest["source_sha256"].items():
        path = LANE_DIR / name
        assert path.exists(), name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha, name

    # Exact JSON must contain no floats anywhere (central claim convention).
    def walk(obj, path="root"):
        assert not isinstance(obj, float), f"float at {path}"
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, f"{path}[{i}]")

    walk(payload)


def test_builder_reproduces_stored_results(payload: dict) -> None:
    fresh = core.build_results()
    stored_core = {
        k: v for k, v in payload.items() if k not in ("ok", "verifier")
    }
    assert fresh == stored_core
    assert run_all.canonical_json(fresh) == run_all.canonical_json(stored_core)


# ---------------------------------------------------------------------------
# Exact reference counts and definition cross-checks
# ---------------------------------------------------------------------------


def test_known_enumerations_and_counts(payload: dict) -> None:
    # OEIS A000112 unlabelled poset counts for n = 1..5.
    assert [len(core.enumerate_poset_classes(n)) for n in (1, 2, 3, 4, 5)] == [
        1,
        2,
        5,
        16,
        63,
    ]
    # Cubic-time collapse k=1: one language {a^n} per n.
    for n in (1, 2, 3, 4, 5):
        assert len(core.enumerate_language_classes(n, 1)) == 1

    assert len(core.enumerate_language_classes(3, 2)) == 14
    assert len(core.enumerate_language_classes(4, 2)) == 44
    assert len(core.enumerate_language_classes(5, 2)) == 154
    assert len(core.enumerate_language_classes(3, 3)) == 58
    assert len(core.enumerate_language_classes(4, 3)) == 339
    assert len(core.enumerate_language_classes(5, 3)) == 2382

    totals = payload["experiments"]["identifiability_census"]["global_totals"]
    assert totals["language_classes_all_rows"] == 3018
    assert totals["proper_language_classes_all_rows"] == 2366

    row52 = _row(payload, 5, 2)
    assert row52["world_classes"] == 1490
    assert row52["proper_language_classes"] == 152
    tick = row52["properties"]["tick_layered"]
    assert (
        tick["varying"],
        tick["forced_true"],
        tick["forced_false"],
        tick["pinned"],
    ) == (98, 16, 40, 56)

    unique = payload["experiments"]["unique_label_recovery"]["rows"]
    assert [r["world_classes"] for r in unique] == [1, 3, 19, 219, 4231]
    assert all(r["all_realization_classes_singleton"] for r in unique)
    assert all(r["recovery_ok"] == r["recovery_checks"] for r in unique)


def test_core_properties_match_independent_bruteforce() -> None:
    for n in (1, 2, 3, 4, 5):
        for rel in core.enumerate_poset_classes(n):
            pairs = core.relation_pairs(n, rel)
            mine = core.poset_properties(n, rel)
            theirs = verifier.brute_properties(n, pairs)
            assert mine == theirs, (n, pairs, mine, theirs)
            # Direct ordered-partition weak-order search agrees with the
            # incomparability-transitivity formulation.
            assert verifier.prop_tick_direct(n, pairs) == core.poset_tick_layered(
                n, rel
            )


def test_language_bitmask_and_order_recovery() -> None:
    for n in (1, 2, 3, 4):
        for k in (1, 2, 3):
            for idx in range(min(k**n, 25)):
                word = core.index_to_word(idx, n, k)
                assert core.word_to_index(word, k) == idx

    # Chain 0<1<2 with distinct labels 0,1,2 has singleton log language "abc".
    chain = core.World(
        n=3,
        k=3,
        relations=core.encode_relation_pairs(3, [(0, 1), (0, 2), (1, 2)]),
        labels=(0, 1, 2),
    )
    mask = core.language_mask(chain)
    assert core.language_strings(mask, 3, 3) == ["abc"]
    assert core.recover_order_from_injective_language(
        core.language_words(mask, 3, 3), 3
    ) == ((0, 1), (0, 2), (1, 2))

    # Antichain on two distinct labels yields both orders; no forced precedence.
    anti = core.World(n=2, k=2, relations=0, labels=(0, 1))
    amask = core.language_mask(anti)
    assert core.language_strings(amask, 2, 2) == ["ab", "ba"]
    assert core.recover_order_from_injective_language(
        core.language_words(amask, 2, 2), 2
    ) == ()

    # Unlabelled-word bitmask iterates exactly the set bits.
    assert core.language_word_count(mask) == 1
    assert core.language_mask(chain) == 1 << core.word_to_index((0, 1, 2), 3)


# ---------------------------------------------------------------------------
# Certificate semantics
# ---------------------------------------------------------------------------


def test_witness_certificates_semantics(payload: dict) -> None:
    w = payload["experiments"]["identifiability_census"]["witnesses"]
    expected_keys = {
        "height_ambiguous_proper",
        "width_ambiguous_proper",
        "serial_ambiguous_proper",
        "tick_layered_ambiguous_proper",
        "tick_layered_forced_false_proper",
        "tick_layered_forced_false_binary",
        "tick_layered_pinned_true_proper",
        "equigraded_ambiguous_proper",
        "equigraded_forced_false_proper",
        "ranked_ambiguous_proper",
        "ranked_forced_false_proper",
        "height_pinned_width_ambiguous_proper",
        "dependence_gap_injective_chain",
    }
    assert set(w) == expected_keys

    assert w["height_ambiguous_proper"]["language"] == ["aab"]
    assert w["height_ambiguous_proper"]["all_values"] == [2, 3]
    assert w["width_ambiguous_proper"]["all_values"] == [1, 2]
    assert w["serial_ambiguous_proper"]["all_values"] == [False, True]

    # One 2-tick clocked realization and one non-clockable realization.
    amb = w["tick_layered_ambiguous_proper"]
    assert amb["language"] == ["aab", "aba"]
    assert amb["all_values"] == [False, True]
    assert {
        tuple(tuple(pair) for pair in ww["relations"]) for ww in amb["witness_worlds"]
    } == {
        ((0, 1),),
        ((0, 1), (0, 2)),
    }

    # Distinct labels force a non-tick-layered world; coarse binary labels too.
    ff = w["tick_layered_forced_false_proper"]
    assert ff["language"] == ["abc", "acb", "bac"]
    assert ff["all_values"] == [False]
    assert ff["realization_count"] == 1
    ffb = w["tick_layered_forced_false_binary"]
    assert ffb["language"] == ["abab", "abba", "baba"]
    assert ffb["all_values"] == [False]
    assert ffb["realization_count"] == 1

    # Same language pins existence of a 2-tick clock while height/seriality vary.
    pt = w["tick_layered_pinned_true_proper"]
    assert pt["language"] == ["aab"]
    assert pt["all_values"] == [True]
    assert {ww["properties"]["height"] for ww in pt["witness_worlds"]} == {2, 3}

    # Positive partial identifiability: height pinned to 2, width 2 or 3.
    pin = w["height_pinned_width_ambiguous_proper"]
    assert pin["language"] == ["aabb", "abab", "abba", "baab", "baba"]
    assert pin["height_values"] == [2]
    assert pin["width_values"] == [2, 3]
    assert len(pin["witness_worlds"]) == 4

    # Rankedness is weaker than equigradedness; witness distinguishes them.
    assert w["ranked_ambiguous_proper"]["all_values"] == [False, True]
    assert w["ranked_forced_false_proper"]["all_values"] == [False]
    assert w["equigraded_ambiguous_proper"]["language"] == ["aab", "aba"]
    assert w["equigraded_forced_false_proper"]["all_values"] == [False]

    # Trace dependence misses mediated comparability in the unique chain 0<1<2.
    gap = w["dependence_gap_injective_chain"]
    assert gap["language"] == ["abc"]
    assert gap["independence_pairs"] == [[0, 2]]
    assert gap["language_dependence_pairs"] == [[0, 1], [1, 2]]
    assert gap["event_comparable_type_pairs"] == [[0, 1], [0, 2], [1, 2]]


def test_dependence_audit_and_silent_extension(payload: dict) -> None:
    dep = payload["experiments"]["dependence_audit"]
    assert len(dep["rows"]) == 15
    assert dep["total_trace_closure_violations"] == 0
    assert dep["total_event_comparability_not_in_dependence"] == 1947
    assert dep["total_dependence_not_in_event_comparability"] == 0

    sil = payload["experiments"]["silent_extension"]
    assert sil["base_language"] == ["ab"]
    chain = sil["chain_prelude"]
    assert chain["languages_all_equal_base"] is True
    assert chain["heights"] == [2, 3, 4, 5, 6]
    assert chain["widths"] == [1, 1, 1, 1, 1]
    anti = sil["antichain_extension"]
    assert anti["languages_all_equal_base"] is True
    assert anti["heights"] == [2, 2, 2, 2, 2]
    assert anti["widths"] == [1, 2, 3, 4, 5]
    assert anti["tick_layered"] == [True, False, False, False, False]


# ---------------------------------------------------------------------------
# Direct handcrafted verifier rejection tests
# ---------------------------------------------------------------------------


def test_verifier_rejects_handcrafted_bad_world_records() -> None:
    valid = {
        "n": 3,
        "k": 2,
        "labels": [0, 0, 1],
        "relations": [[0, 1], [0, 2]],
        "properties": {
            "height": 2,
            "width": 2,
            "serial": False,
            "tick_layered": True,
            "equigraded": True,
            "ranked": True,
        },
        "language": ["aab", "aba"],
        "language_hex": format(
            (1 << core.word_to_index((0, 0, 1), 2))
            | (1 << core.word_to_index((0, 1, 0), 2)),
            "x",
        ),
    }
    errs, parsed = verifier.verify_world_record(valid)
    assert errs == [] and parsed is not None

    bad = copy.deepcopy(valid)
    bad["relations"] = [[0, 1], [1, 2]]
    errs, _ = verifier.verify_world_record(bad)
    assert any("nontransitive" in e for e in errs)

    bad = copy.deepcopy(valid)
    bad["relations"] = [[0, 1], [1, 0]]
    errs, _ = verifier.verify_world_record(bad)
    assert any("asymmetric" in e for e in errs)

    bad = copy.deepcopy(valid)
    bad["language"] = ["aaa"]
    errs, _ = verifier.verify_world_record(bad)
    assert any("language mismatch" in e for e in errs)

    bad = copy.deepcopy(valid)
    bad["properties"]["height"] = 3
    errs, _ = verifier.verify_world_record(bad)
    assert any("property mismatch height" in e for e in errs)

    bad = copy.deepcopy(valid)
    bad["labels"] = [0, 2, 1]
    errs, _ = verifier.verify_world_record(bad)
    assert any("label outside" in e for e in errs)


# ---------------------------------------------------------------------------
# Adversarial mutations of the certificate payload
# ---------------------------------------------------------------------------


def _mut_float(p):
    _row(p, 1, 1)["world_classes"] = 1.5


def _mut_census_count(p):
    _row(p, 3, 2)["language_classes"] += 1


def _mut_property_varying(p):
    _row(p, 5, 2)["properties"]["tick_layered"]["varying"] += 1


def _mut_class_table(p):
    _row(p, 3, 2)["class_table"][0]["realization_count"] += 1


def _mut_witness_relations(p):
    w = _witness(p, "height_ambiguous_proper")
    # Drop (0,2) from the chain [(0,1),(0,2),(1,2)] => non-transitive relation.
    w["witness_worlds"][1]["relations"] = [[0, 1], [1, 2]]


def _mut_witness_all_values(p):
    _witness(p, "serial_ambiguous_proper")["all_values"] = [False]


def _mut_witness_language(p):
    _witness(p, "tick_layered_forced_false_binary")["language"][0] = "abaa"


def _mut_witness_claim(p):
    _witness(p, "height_ambiguous_proper")["claim"] = "forced_false"


def _mut_witness_all_realizations(p):
    _witness(p, "tick_layered_forced_false_proper")["witness_worlds"] = []


def _mut_witness_dependence(p):
    gap = _witness(p, "dependence_gap_injective_chain")
    gap["event_comparable_type_pairs"] = [[0, 1], [1, 2]]


def _mut_unique_flag(p):
    rows = p["experiments"]["unique_label_recovery"]["rows"]
    rows[-1]["world_classes"] += 1


def _mut_silent_property(p):
    row = p["experiments"]["silent_extension"]["chain_prelude"]["rows"][2]
    row["properties_including_silent"]["height"] = 99


def _mut_aggregate(p):
    p["experiments"]["identifiability_census"]["global_aggregate"]["ranked"][
        "varying"
    ] += 1


def _mut_dependence_summary(p):
    p["experiments"]["dependence_audit"]["total_world_records_checked"] += 1


def _mut_ok_false(p):
    p["ok"] = False


MUTATIONS = [
    ("float_injection", _mut_float, ["no_floats"]),
    ("census_count_tamper", _mut_census_count, ["census.language_classes"]),
    ("property_varying_tamper", _mut_property_varying, ["census.property."]),
    ("class_table_tamper", _mut_class_table, ["census.class_table"]),
    ("witness_relation_tamper", _mut_witness_relations, ["witness.world"]),
    ("witness_all_values_tamper", _mut_witness_all_values, ["witness.all_values"]),
    ("witness_language_tamper", _mut_witness_language, ["witness."]),
    ("witness_claim_swap", _mut_witness_claim, ["witness."]),
    ("witness_all_realizations_tamper", _mut_witness_all_realizations, ["witness.all_realizations"]),
    ("witness_dependence_tamper", _mut_witness_dependence, ["witness.dep_event"]),
    ("unique_flag_tamper", _mut_unique_flag, ["unique.world_classes"]),
    ("silent_property_tamper", _mut_silent_property, ["silent.property"]),
    ("aggregate_tamper", _mut_aggregate, ["aggregate.counts"]),
    ("dependence_summary_tamper", _mut_dependence_summary, ["dependence.total_worlds"]),
    ("ok_flag_false", _mut_ok_false, ["ok_flag"]),
]


@pytest.mark.parametrize(
    "case_id,mutator,expected_prefixes",
    MUTATIONS,
    ids=[m[0] for m in MUTATIONS],
)
def test_adversarial_mutations_rejected(payload, verified, case_id, mutator, expected_prefixes) -> None:
    # Ensure the valid baseline is accepted before testing the corruption.
    assert verified["ok"] is True
    mutated = _mutated(payload, mutator)
    report = verifier.verify_results(mutated)
    assert report["ok"] is False, f"{case_id} mutation was not rejected"
    assert any(
        err.startswith(prefix)
        for err in report["errors"]
        for prefix in expected_prefixes
    ), f"{case_id}: expected {expected_prefixes}, got {report['errors'][:10]}"
