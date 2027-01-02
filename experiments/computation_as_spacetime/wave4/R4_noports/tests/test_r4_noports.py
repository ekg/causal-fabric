"""Tests for the Wave-4 R4 blinded reconstruction experiment (no port order)."""

from __future__ import annotations

import hashlib
import json
import random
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


def _sample_cases(seed=98801):
    return [
        ("rule150", generator.generate_ca(150, seed, "single")),
        ("rule204", generator.generate_ca(204, seed, "single")),
        ("rule90", generator.generate_ca(90, seed, "sparse")),
        ("xor3", generator.generate_async("xor3", seed, "two")),
        ("copy_left", generator.generate_constraint("copy_left", seed, "three")),
        ("set1", generator.generate_constraint("const_set1", seed, "single")),
        ("revpairs", generator.generate_reversible_pairs(seed, "single")),
        ("asyncswap", generator.generate_async_swap(seed, "single")),
        ("period2", generator.generate_period2(seed)),
        ("duplication", generator.generate_duplication(seed, depth=4)),
        ("noise", generator.generate_noise(seed, n=40, edge_prob=0.08)),
    ]


def test_public_fabric_only_anonymous_fields_and_no_text_leaks():
    tokens = sorted(set(list(generator.FORBIDDEN_PUBLIC_KEYS) + generator.known_rule_tokens()))
    for name, (public, truth) in _sample_cases():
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
            # unordered anonymous ports: no duplicate predecessor ids
            assert len(set(e["preds"])) == len(e["preds"])
        txt = _public_json(public)
        for tok in tokens:
            assert tok not in txt, (name, tok)


def test_observer_ignores_extra_metadata_and_does_not_import_generator():
    public, _truth = generator.generate_ca(90, 98801, "single")
    base = observer.observe(public)
    augmented = json.loads(json.dumps(public))
    augmented["family"] = "ca"
    augmented["rule"] = "rule_90_xor_sides"
    augmented["ports"] = [0, 1, 2]
    augmented["truth"] = {"effective_arity": 99}
    assert observer.observe(augmented) == base
    src = Path(observer.__file__).read_text()
    for forbidden in ("import generator", "from generator", "generator.", "ground_truth", "truth["):
        assert forbidden not in src


def test_observer_invariant_to_id_event_order_and_preds_order():
    for name, (public, _truth) in _sample_cases(98802):
        base = observer.observe(public)["predictions"]
        n = len(public["events"])
        rng = random.Random(777)
        perm = list(range(n))
        rng.shuffle(perm)
        id_events = [{"id": perm[e["id"]], "label": e["label"],
                      "preds": [perm[p] for p in e["preds"]]} for e in public["events"]]
        id_events.sort(key=lambda e: e["id"])
        id_public = {"format": public["format"], "events": id_events}
        assert observer.observe(id_public)["predictions"] == base, name

        order_events = [dict(e, preds=list(e["preds"])) for e in public["events"]]
        rng.shuffle(order_events)
        assert observer.observe({"format": public["format"], "events": order_events})["predictions"] == base, name

        preds_events = []
        for e in public["events"]:
            ps = list(e["preds"])
            rng.shuffle(ps)
            preds_events.append({"id": e["id"], "label": e["label"], "preds": ps})
        assert observer.observe({"format": public["format"], "events": preds_events})["predictions"] == base, name


def test_deterministic_serialization_and_observer():
    a_pub, a_truth = generator.generate_ca(110, 98803, "two")
    b_pub, b_truth = generator.generate_ca(110, 98803, "two")
    assert a_pub == b_pub
    assert a_truth == b_truth
    assert observer.observe(a_pub) == observer.observe(b_pub)


def test_anonymous_port_arity_boundary_semantics():
    # symmetric rules are representable from the anonymous predecessor multiset
    _p, t150 = generator.generate_ca(150, 98804, "single")
    assert t150["positional_rule"] is False
    assert t150["symmetric_consistent"] is True
    assert t150["symmetric_identifiable"] is True
    pub, _ = generator.generate_ca(150, 98804, "single")
    assert observer.observe(pub)["predictions"]["effective_arity"] == 3

    _p, tx3 = generator.generate_async("xor3", 98804, "sparse")
    assert tx3["positional_rule"] is False
    assert tx3["symmetric_identifiable"] is True
    pub, _ = generator.generate_async("xor3", 98804, "sparse")
    assert observer.observe(pub)["predictions"]["effective_arity"] == 3

    # positional rules cannot be represented as a symmetric function of the multiset
    for name, (pub, truth) in [
        ("rule204", generator.generate_ca(204, 98804, "sparse")),
        ("copy_left", generator.generate_constraint("copy_left", 98804, "single")),
        ("swap_pairs", generator.generate_reversible_pairs(98804, "single")),
    ]:
        assert truth["positional_rule"] is True, name
        assert truth["symmetric_consistent"] is False, name
        assert observer.observe(pub)["predictions"]["effective_arity"] is None, name


def test_control_truths():
    _p, t2 = generator.generate_period2(98805, N=4, layers=10)
    assert t2["arrow"] == "ambiguous" and t2["dimension"] == "0+1"
    _p, du = generator.generate_duplication(98805, depth=4)
    assert du["dimension"] == "branching" and du["effective_arity"] == 1
    _p, no = generator.generate_noise(98805, n=40, edge_prob=0.08)
    assert no["arrow"] == "none" and no["dimension"] == "none" and no["effective_arity"] == 0


def test_dataset_counts_and_held_out_seeds():
    structured = run_experiment.build_structured_spec()
    controls = run_experiment.build_control_spec()
    assert len(structured) == 504
    assert len(controls) == 22
    assert len({i["example_id"] for i in structured + controls}) == 526
    # six orbits x 21 rules x 4 replicates = 504
    orbits = {i["params"]["orbit"] for i in structured}
    assert orbits == {"uniform", "single", "two", "three", "sparse", "alternating"}
    # held-out seeds: nothing in the L5 (91-93xxx) or R2 (96xxx/97xxx) ranges
    for item in structured + controls:
        seed = item["params"]["seed"]
        assert seed >= 98001
        assert not (90000 <= seed < 98000)
    # larger n than R2
    assert run_experiment.CA_N == 16 and run_experiment.CA_T == 8
    assert run_experiment.ASYNC_N == 16 and run_experiment.ASYNC_STEPS == 96
    max_events = max(generator.generate_ca(90, 98806, "single")[1]["n_events"],
                     generator.generate_async_swap(98806, "single")[1]["n_events"])
    assert max_events >= 144


def test_results_integrity_prereg_hash_and_blinding():
    results_path = BASE / "results.json"
    data = json.loads(results_path.read_text())
    prereg_sha = hashlib.sha256((BASE / "PREREGISTRATION.md").read_bytes()).hexdigest()
    assert data["preregistration"]["sha256"] == prereg_sha
    bc = data["blinding_checks"]
    assert bc["forbidden_metadata_violations"] == []
    assert bc["forbidden_text_leaks"] == []
    assert bc["id_permutation_invariance"]["invariance_rate"] == 1.0
    assert bc["event_order_invariance"]["invariance_rate"] == 1.0
    assert bc["preds_order_invariance_main_noports"]["invariance_rate"] == 1.0
    assert bc["label_shuffle_diagnostic"]["effective_arity_accuracy"] <= 0.35
    assert data["dataset_spec"]["n_examples_main_noports"] == 526
    assert data["dataset_spec"]["n_examples_ordered_reference"] == 504
    assert data["comparison"]["n_structured"] == 504
    assert data["comparison"]["object_prediction_agreement"] == 1.0
    # evaluator sanity: totals equal dataset size, targets present
    for key, n in (("metrics_noports_main", 526), ("metrics_ordered_reference", 504)):
        m = data[key]
        assert m["n_examples"] == n
        assert set(m["targets"]) == set(evaluator.TARGETS)
        assert m["targets"]["effective_arity"]["n"] == n
        assert m["localized_core_analysis"]["n"] == 380
    # encoding non-identifiability counts are internally consistent
    enc = data["metrics_noports_main"]["encoding_nonidentifiability"]
    assert enc["n_localized_core"] == 380
    assert (enc["n_symmetric_identifiable"] +
            enc["n_no_consistent_symmetric_function"] <= enc["n_localized_core"])
