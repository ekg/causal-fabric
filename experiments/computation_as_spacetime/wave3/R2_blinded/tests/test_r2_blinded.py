"""Tests for the Wave-3 R2 blinded reconstruction experiment (development seeds only)."""

from __future__ import annotations

import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

import evaluator  # noqa: E402
import generator  # noqa: E402
import observer  # noqa: E402
import run_experiment  # noqa: E402


def _public_json(public):
    return json.dumps(public, sort_keys=True)


def _sample_cases(seed=88001):
    return [
        generator.generate_ca(110, seed, "single"),
        generator.generate_ca(90, seed, "sparse"),
        generator.generate_async("xor_pair", seed, "two"),
        generator.generate_constraint("xor_sides", seed, "single"),
        generator.generate_reversible_pairs(seed, "single"),
        generator.generate_async_swap(seed, "single"),
        generator.generate_reversed_presentation(90, seed, "single"),
        generator.generate_period2(seed),
        generator.generate_duplication(seed, depth=4),
        generator.generate_noise(seed, n=32, edge_prob=0.08),
    ]


def test_public_fabric_only_unlabelled_fields_and_no_text_leaks():
    tokens = sorted(set(list(generator.FORBIDDEN_PUBLIC_KEYS) + generator.known_rule_tokens()))
    for public, truth in _sample_cases():
        assert not generator.contains_forbidden_public_metadata(public)
        assert set(public.keys()) == {"format", "events"}
        assert public["format"] == generator.PUBLIC_FORMAT
        ids = [e["id"] for e in public["events"]]
        assert sorted(ids) == list(range(len(ids)))
        for e in public["events"]:
            assert set(e.keys()) == {"id", "label", "preds"}
            assert e["label"] in (0, 1)
            assert all(isinstance(p, int) and 0 <= p < len(ids) for p in e["preds"])
            assert e["id"] not in e["preds"]
        txt = _public_json(public)
        for tok in tokens:
            assert tok not in txt, (truth["rule"], tok)


def test_observer_only_uses_public_fields_and_ignores_metadata():
    public, _truth = generator.generate_ca(90, 88001, "single")
    base = observer.observe(public)
    augmented = json.loads(json.dumps(public))
    augmented["family"] = "ca"
    augmented["rule"] = "rule_90_xor_sides"
    augmented["truth"] = {"effective_arity": 99}
    assert observer.observe(augmented) == base
    src = Path(observer.__file__).read_text()
    for forbidden in ("import generator", "from generator", "generator.", "ground_truth", "truth["):
        assert forbidden not in src


def test_observer_invariant_to_id_permutation_and_event_order():
    for public, _truth in _sample_cases(88002)[:7]:
        base = observer.observe(public)["predictions"]
        n = len(public["events"])
        rng = random.Random(777)
        perm = list(range(n))
        rng.shuffle(perm)
        events = [{"id": perm[e["id"]], "label": e["label"],
                   "preds": [perm[p] for p in e["preds"]]} for e in public["events"]]
        events.sort(key=lambda e: e["id"])
        permuted = {"format": public["format"], "events": events}
        assert observer.observe(permuted)["predictions"] == base
        events2 = [dict(e, preds=list(e["preds"])) for e in public["events"]]
        rng.shuffle(events2)
        reordered = {"format": public["format"], "events": events2}
        assert observer.observe(reordered)["predictions"] == base


def test_generator_deterministic():
    for fn, args in (
        (generator.generate_ca, (110, 1234, "sparse")),
        (generator.generate_async, ("maj3", 1234, "single")),
        (generator.generate_constraint, ("majority", 1234, "two")),
        (generator.generate_reversible_pairs, (1234, "single")),
        (generator.generate_async_swap, (1234, "two")),
        (generator.generate_reversed_presentation, (90, 1234, "single")),
        (generator.generate_period2, (1234,)),
        (generator.generate_duplication, (1234,)),
        (generator.generate_noise, (1234,)),
    ):
        p1, t1 = fn(*args)
        p2, t2 = fn(*args)
        assert p1 == p2
        assert t1 == t2


def test_ground_truth_arity_and_consistency_sanity():
    expected = {0: 0, 204: 1, 170: 1, 90: 2, 60: 2, 150: 3, 110: 3}
    for rule, arity in expected.items():
        _p, truth = generator.generate_ca(rule, 88001, "single")
        assert truth["effective_arity"] == arity
        assert truth["orbit_consistency"]["consistent_rule_arities"]
        assert arity in truth["orbit_consistency"]["consistent_rule_arities"]
    # uniform orbit is under-determined for a non-constant rule
    _p, tuni = generator.generate_ca(110, 88001, "uniform")
    assert len(tuni["orbit_consistency"]["consistent_rule_arities"]) > 1
    assert tuni["orbit_identifiable"] is False
    # reversible pair swap and async swap have arity 1 and dimension 1+1
    for fn in (generator.generate_reversible_pairs, generator.generate_async_swap):
        _p, t = fn(88001, "single")
        assert t["effective_arity"] == 1
        assert t["dimension"] == "1+1"
        assert t["arrow"] in evaluator.ARROW_LABELS
    _p, tr = generator.generate_reversed_presentation(110, 88001, "single")
    assert tr["family"] == "reversed_presentation"
    assert tr["arrow"] in evaluator.ARROW_LABELS
    assert tr["original_arrow"] in evaluator.ARROW_LABELS


def test_negative_control_ground_truths_and_boundaries():
    _p, tp = generator.generate_period2(88001)
    assert tp["effective_arity"] == 1 and tp["dimension"] == "0+1"
    assert tp["arrow"] == "ambiguous" and tp["object_present"] is False
    _p, td = generator.generate_duplication(88001, depth=4)
    assert td["effective_arity"] == 1 and td["dimension"] == "branching"
    assert td["arrow"] == "ambiguous" and td["object_present"] is False
    _p, tn = generator.generate_noise(88001, n=32, edge_prob=0.08)
    assert tn["effective_arity"] == 0 and tn["dimension"] == "none"
    assert tn["arrow"] == "none" and tn["object_present"] is False


def test_evaluator_totals_localized_split_and_guessing_baselines():
    examples, predictions = [], []
    for i, (fam, loc, orb, ar, obj, dim, arrow, par) in enumerate([
        ("ca", True, "single", 2, True, "1+1", "directional", 2),
        ("ca", False, "uniform", 2, False, "1+1", "ambiguous", 0),
        ("control_noise", False, "control", 0, False, "none", "none", None),
        ("reversed_presentation", True, "single", None, False, "none", "reversed", "none"),
    ]):
        examples.append({"example_id": f"x{i}", "truth": {
            "family": fam, "rule": "r", "orbit": orb, "localized": loc,
            "effective_arity": ar, "object_present": obj, "dimension": dim, "arrow": arrow,
            "orbit_identifiable": loc and orb == "single",
            "orbit_consistency": {"consistent_rule_arities": [ar] if ar is not None else []},
            "replicate": 0,
        }})
        predictions.append({"example_id": f"x{i}", "features": {},
                            "predictions": {"effective_arity": par, "object_present": obj,
                                            "dimension": dim, "arrow": arrow},
                            "original_arrow_prediction": "directional"})
    m = evaluator.evaluate(examples, predictions, guessing_B=50)
    assert m["n_main"] == 3 and m["n_reversed"] == 1
    for target in evaluator.TARGETS:
        conf = m["targets"][target]["confusion_truth_rows_pred_cols"]
        assert sum(sum(row.values()) for row in conf.values()) == 3
    loc = m["localized_orbit_analysis"]
    assert loc["n"] == 1
    assert loc["identifiability_split"]["orbit_identifiable"]["n"] == 1
    assert loc["identifiability_split"]["underdetermined"]["n"] == 0
    assert m["reversed_presentation"]["arrow"]["accuracy"] == 1.0
    assert m["reversed_presentation"]["prediction_invariance_rate"] == 0.0
    b = m["random_guessing_baselines"]["overall_main"]["effective_arity"]
    assert b["n"] == 3 and "majority_class_accuracy" in b
    assert "label_prior_permutation_p_one_sided" in b


def test_dataset_spec_counts_and_held_out_seeds():
    spec = run_experiment.build_spec()
    assert len(spec) == 384
    counts = Counter(i["generator"] for i in spec)
    assert counts == {"ca": 112, "async": 96, "constraint": 96,
                      "ca_reversible": 16, "async_swap": 16, "reversed": 28,
                      "period2": 4, "duplication": 4, "noise": 12}, counts
    assert sum(1 for i in spec if i["block"] == "reversed") == 28
    assert sum(1 for i in spec if i["block"] != "reversed") == 356
    # no evaluation seed overlaps the Wave-2 L5 seed lists
    l5 = {91001, 91002, 93001, 93002, 93003, 93004, 93011, 93012, 93013, 93014,
          *range(92001, 92009)}
    for item in spec:
        assert item["params"]["seed"] not in l5
    # structured seeds include four replicate masters and three localized orbits
    core = [i for i in spec if i["block"] == "core"]
    assert len(core) == 304
    assert len({i["params"]["seed"] for i in core}) == 304


def test_results_json_matches_preregistration_and_integrity():
    results_path = BASE / "results.json"
    assert results_path.exists()
    results = json.loads(results_path.read_text())
    prereg_sha = hashlib.sha256((BASE / "PREREGISTRATION.md").read_bytes()).hexdigest()
    assert results["preregistration"]["sha256"] == prereg_sha
    assert results["dataset_spec"]["n_examples_total"] == 384
    assert results["dataset_spec"]["n_examples_main"] == 356
    assert results["dataset_spec"]["n_examples_reversed"] == 28
    bc = results["blinding_checks"]
    assert bc["forbidden_metadata_violations"] == []
    assert bc["forbidden_text_leaks"] == []
    assert bc["id_permutation_invariance"]["invariance_rate"] == 1.0
    assert bc["event_order_invariance"]["invariance_rate"] == 1.0
    assert bc["label_shuffle_diagnostic"]["n"] == 228
    # primary row totals
    for target in evaluator.TARGETS:
        conf = results["metrics"]["targets"][target]["confusion_truth_rows_pred_cols"]
        assert sum(sum(row.values()) for row in conf.values()) == 356
    # localized primary total and preregistered split
    loc = results["metrics"]["localized_orbit_analysis"]
    assert loc["n"] == 228
    assert loc["identifiability_split"]["orbit_identifiable"]["n"] == 112
    assert loc["identifiability_split"]["underdetermined"]["n"] == 116
    assert results["metrics"]["reversed_presentation"]["n"] == 28
    assert "legacy_l5_audit" in results and results["legacy_l5_audit"]["available"]
    assert results["legacy_l5_audit"]["preregistered_effective_arity_accuracy_overall"] == 0.4674
    assert "exploratory" in results["legacy_l5_audit"]["post_hoc_status"]
    assert "post_hoc_diagnostics" in results
