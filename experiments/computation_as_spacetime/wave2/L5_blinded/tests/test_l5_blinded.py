"""Tests for the L5 blinded experiment (development seeds only for generator tests)."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

import evaluator  # noqa: E402
import generator  # noqa: E402
import observer  # noqa: E402
import run_experiment  # noqa: E402


def _public_json(public):
    return json.dumps(public, sort_keys=True)


def test_public_fabric_only_contains_unlabelled_fields():
    cases = [
        generator.generate_ca(110, 1001, True),
        generator.generate_async("xor_pair", 1001, True),
        generator.generate_constraint("xor_sides", 1001, True),
        generator.generate_period2(1001),
        generator.generate_duplication(1001),
        generator.generate_noise(1001, n=24, edge_prob=0.08),
    ]
    for public, truth in cases:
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
        # no family/rule/ground-truth metadata leaks into serialized text
        txt = _public_json(public)
        for forbidden in (truth["rule"], "effective_arity", "object_present", "dimension", "arrow", "family", "rule", "seed"):
            assert forbidden not in txt


def test_observer_only_uses_public_fabric_fields():
    public, _truth = generator.generate_ca(90, 1001, True)
    base = observer.observe(public)
    augmented = json.loads(json.dumps(public))
    augmented["family"] = "ca"
    augmented["rule"] = "rule_90_xor_sides"
    augmented["truth"] = {"effective_arity": 99}
    assert observer.observe(augmented) == base
    # observer source does not import generator or inspect truth
    src = Path(observer.__file__).read_text()
    assert "import generator" not in src
    assert "from generator" not in src
    assert "generator." not in src
    assert "ground_truth" not in src
    assert "truth[" not in src


def test_generator_is_deterministic():
    for fn, args in (
        (generator.generate_ca, (110, 1234, True)),
        (generator.generate_async, ("maj3", 1234, True)),
        (generator.generate_constraint, ("majority", 1234, True)),
        (generator.generate_period2, (1234,)),
        (generator.generate_duplication, (1234,)),
        (generator.generate_noise, (1234,)),
    ):
        p1, t1 = fn(*args)
        p2, t2 = fn(*args)
        assert p1 == p2
        assert t1 == t2


def test_effective_arity_estimator_on_development_ca_examples():
    expected = {0: 0, 204: 1, 90: 2, 150: 3, 110: 3}
    for rule, arity in expected.items():
        public, truth = generator.generate_ca(rule, 1001, True)
        assert truth["effective_arity"] == arity
        pred = observer.observe(public)["predictions"]["effective_arity"]
        assert pred == arity, (rule, pred, arity)


def test_arrow_ground_truth_on_reversible_and_irreversible_ca():
    _p, t_id = generator.generate_ca(204, 1001, True)
    assert t_id["arrow"] == "ambiguous"  # identity is time-reversible
    _p, t_110 = generator.generate_ca(110, 1001, True)
    assert t_110["arrow"] == "directional"


def test_negative_control_ground_truths():
    _p, tp = generator.generate_period2(1001)
    assert tp["effective_arity"] == 1
    assert tp["object_present"] is False
    assert tp["dimension"] == "0+1"
    assert tp["arrow"] == "ambiguous"
    _p, td = generator.generate_duplication(1001)
    assert td["effective_arity"] == 1
    assert td["object_present"] is False
    assert td["dimension"] == "branching"
    assert td["arrow"] == "ambiguous"
    _p, tn = generator.generate_noise(1001, n=32, edge_prob=0.08)
    assert tn["effective_arity"] == 0
    assert tn["object_present"] is False
    assert tn["dimension"] == "none"
    assert tn["arrow"] == "none"


def test_evaluator_confusion_matrices_and_controls():
    examples = [
        {"example_id": "a", "truth": {"family": "ca", "rule": "r", "effective_arity": 2,
                                       "object_present": True, "dimension": "1+1", "arrow": "directional"}},
        {"example_id": "b", "truth": {"family": "control_noise", "rule": "n", "effective_arity": 0,
                                       "object_present": False, "dimension": "none", "arrow": "none"}},
    ]
    predictions = [
        {"example_id": "a", "predictions": {"effective_arity": 2, "object_present": True,
                                             "dimension": "1+1", "arrow": "directional"}, "features": {}},
        {"example_id": "b", "predictions": {"effective_arity": None, "object_present": False,
                                             "dimension": "none", "arrow": "directional"}, "features": {}},
    ]
    m = evaluator.evaluate(examples, predictions)
    assert m["n_examples"] == 2
    assert m["targets"]["effective_arity"]["accuracy"] == 0.5
    assert m["targets"]["object_present"]["accuracy"] == 1.0
    assert m["negative_controls"]["n"] == 1
    assert m["negative_controls"]["false_directional_calls"] == 1
    # every confusion row total equals number of examples
    for target in ("effective_arity", "object_present", "dimension", "arrow"):
        conf = m["targets"][target]["confusion_truth_rows_pred_cols"]
        row_total = sum(sum(row.values()) for row in conf.values())
        assert row_total == 2, (target, conf)


def test_dataset_spec_matches_preregistration_counts():
    spec = run_experiment.build_spec()
    assert len(spec) == 92
    fams = [item["generator"] for item in spec]
    assert fams.count("ca") == 28
    assert fams.count("async") == 24
    assert fams.count("constraint") == 24
    assert fams.count("period2") == 4
    assert fams.count("duplication") == 4
    assert fams.count("noise") == 8


def test_results_json_exists_and_matches_preregistration():
    results_path = BASE / "results.json"
    assert results_path.exists()
    results = json.loads(results_path.read_text())
    prereg_sha = hashlib.sha256((BASE / "PREREGISTRATION.md").read_bytes()).hexdigest()
    assert results["preregistration"]["sha256"] == prereg_sha
    assert results["metrics"]["n_examples"] == 92
    assert results["blinding_checks"]["forbidden_metadata_violations"] == []
    assert results["dataset_spec"]["n_examples"] == 92
    # confusion row totals equal n for each target
    for target in ("effective_arity", "object_present", "dimension", "arrow"):
        conf = results["metrics"]["targets"][target]["confusion_truth_rows_pred_cols"]
        assert sum(sum(row.values()) for row in conf.values()) == 92
