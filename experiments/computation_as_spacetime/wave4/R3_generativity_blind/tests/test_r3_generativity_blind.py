"""DEV-seed tests for R3_generativity_blind (seeds 520xxx; disjoint from held-out 510xxx)."""

import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import generator  # noqa: E402
import observer  # noqa: E402
import evaluator  # noqa: E402


def dev_records(n=3, gadgets=False):
    return generator.generate_all(master_seed_start=520001, n_seeds=n, gadgets=gadgets)


def test_public_record_schema_has_no_metadata():
    recs, truth = dev_records(2, gadgets=True)
    assert len(recs) == len(truth)
    for r in recs:
        assert set(r.keys()) == {"format", "tokens"}
        assert r["format"] == generator.FORMAT
        assert len(r["tokens"]) == 256
        assert all(b in (0, 1) for b in r["tokens"])


def test_observer_source_does_not_import_generator():
    src = open(os.path.join(HERE, "observer.py")).read()
    assert "import generator" not in src
    assert "from generator" not in src


def test_certificate_separates_dev_positives_and_controls():
    recs, truth = dev_records(3, gadgets=False)
    for r, t in zip(recs, truth):
        feat = observer.observe_record(r)
        assert observer.certificate(feat) == t["positive"], t["family"]


def test_predictor_state_grows_no_saturation():
    recs, truth = dev_records(3, gadgets=False)
    for r, t in zip(recs, truth):
        feat = observer.observe_record(r)
        assert feat["state_256"] >= feat["state_128"]
        if t["positive"]:
            assert feat["state_256"] > feat["state_128"]


def test_ideal_vs_learner_divergence_on_tower():
    recs, truth = dev_records(3, gadgets=False)
    for r, t in zip(recs, truth):
        if t["family"] == "NEG-TOWER":
            feat = observer.observe_record(r)
            ideal = evaluator.ideal_g2(t["family"])
            assert ideal["ideal_G2"] == 0
            assert feat["a5_G2"] == 1


def test_noise_ideal_novelty_pass_but_no_learnability():
    ideal = evaluator.ideal_g2("NEG-NOISE")
    assert ideal["ideal_novelty_pass"] is True
    assert ideal["ideal_learn_pass"] is False
    assert ideal["ideal_G2"] == 0


def test_sterile_gadget_not_accepted():
    recs, truth = generator.generate_all(master_seed_start=520001, n_seeds=2, gadgets=True)
    for r, t in zip(recs, truth):
        if t["kind"] == "gadget_only":
            assert observer.certificate(observer.observe_record(r)) is False


def test_deterministic_generation():
    a = generator.record_tokens("POS-ACCUM-XOR", 520001)
    b = generator.record_tokens("POS-ACCUM-XOR", 520001)
    assert a == b
