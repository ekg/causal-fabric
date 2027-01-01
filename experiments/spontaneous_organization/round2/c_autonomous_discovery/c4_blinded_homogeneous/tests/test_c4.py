"""Fast contract tests for C4 Round-2 blinded discovery (functional validation only)."""
from __future__ import annotations

from fractions import Fraction
import itertools
import json
from pathlib import Path
import random
import sys

import pytest

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import world as W
import observer as O


def model(n, topology, rule, ic="one_active", anchor=0):
    K = W.training_rule_table()[rule] if rule in W.training_rule_table() else W.heldout_rule_table()[rule]
    edges = W.topology_edges(n, topology)
    x0 = 0 if ic == "allzero" else (1 << anchor)
    return W.WorldModel(n, edges, x0, K)


def test_all_kernels_valid_and_swap_equivariant():
    train = W.training_rule_table()
    held = W.heldout_rule_table()
    for name, K in list(train.items()) + [(k, v) for k, v in held.items() if not k.startswith("_")]:
        W.validate_kernel(K)
        assert sum(sum(row.values(), Fraction(0)) for row in K.values()) == 4


def test_random_structural_reproducible_and_excluded():
    a = W.heldout_rule_table(seed=20270101)
    b = W.heldout_rule_table(seed=20270101)
    assert W.kernel_signature(a["random_structural_a"]) == W.kernel_signature(b["random_structural_a"])
    assert W.kernel_signature(a["random_structural_b"]) == W.kernel_signature(b["random_structural_b"])
    assert W.kernel_signature(a["random_structural_a"]) != W.kernel_signature(a["random_structural_b"])
    excluded = {W.kernel_signature(K) for K in W.training_rule_table().values()}
    excluded.add(W.kernel_signature(a["split"]))
    assert W.kernel_signature(a["random_structural_a"]) not in excluded
    assert W.kernel_signature(a["random_structural_b"]) not in excluded


def test_topologies():
    assert len(W.topology_edges(5, "cycle")) == 5
    assert len(W.topology_edges(5, "complete")) == 10
    assert len(W.topology_edges(5, "path")) == 4
    assert len(W.topology_edges(5, "star")) == 4
    assert len(W.topology_edges(6, "grid2x3")) == 7
    assert len(W.topology_edges(6, "K33")) == 9
    with pytest.raises(ValueError):
        W.topology_edges(5, "grid2x3")
    with pytest.raises(ValueError):
        W.topology_edges(5, "K33")


def test_truth_static_swap_voter_split():
    # static identity from one active -> frozen mixed singleton
    a = W.analyze_world(model(4, "path", "stay", "one_active"))
    assert a["truth"]["FROZEN"] is True
    assert a["truth"]["DYN"] is False
    assert a["truth"]["PN"] is True
    assert a["truth"]["CORE"] is True
    assert a["truth"]["ACTIVE"] is True
    # all0 from allzero -> death
    b = W.analyze_world(model(4, "path", "all0", "allzero"))
    assert not any(b["truth"].values())
    # swap one active -> dynamic single-particle recurrent class
    c = W.analyze_world(model(4, "path", "swap", "one_active"))
    assert c["truth"]["DYN"] is True
    assert c["truth"]["PN"] is True
    assert c["truth"]["FROZEN"] is False
    assert c["truth"]["CORE"] is False
    assert any(C["size"] == 4 and C["all_mixed"] for C in c["terminal_sccs"])
    # voter one active on complete4 -> absorbing consensus classes
    d = W.analyze_world(model(4, "complete", "voter", "one_active"))
    assert d["truth"]["DYN"] is False
    assert d["truth"]["PN"] is False
    assert d["truth"]["ACTIVE"] is True
    assert all(C["size"] == 1 for C in d["terminal_sccs"])
    # split allzero on star4 -> frozen alternating colouring (static mixed state)
    e = W.analyze_world(model(4, "star", "split", "allzero"))
    assert e["truth"]["DYN"] is False
    assert e["truth"]["FROZEN"] is True
    assert e["truth"]["PN"] is True
    assert e["truth"]["GEN_UNIFORM"] is True
    # split allzero on odd cycle5 -> dynamic non-consensus class (wandering defect)
    e2 = W.analyze_world(model(5, "cycle", "split", "allzero"))
    assert e2["truth"]["DYN"] is True
    assert e2["truth"]["PN"] is True


def test_public_partial_observation_exact_and_no_labels():
    m = model(4, "cycle", "copy1", "one_active")
    obs = W.partial_observation(m, 1)
    assert obs["initial_state"] == 1
    assert obs["observed_states"]
    rows = {s: acts for s, acts in obs["rows"]}
    # deterministic outcomes must match model
    for s, acts in rows.items():
        assert len(acts) == obs["action_count"]
        for enc, true_row in zip(acts, m.outcomes(s)):
            dec = W.decode_outcomes(enc)
            # deterministic copy1 from states; compare support/values
            assert set(dec.keys()) == set(true_row.keys())
            for k, v in true_row.items():
                assert dec[k] == v
    assert "truth" not in obs and "rule_name" not in obs and "topology" not in obs


def test_features_permutation_invariant():
    rng = random.Random(7)
    spec = W.make_public_spec(4, "cycle", "split", "one_active", 0, rng)
    m = W.WorldModel(spec["n"], spec["edges_by_action"], spec["initial_state"], spec["kernel"])
    obs = W.partial_observation(m, 2)
    f1 = W.public_features(obs)
    f2 = O.features(obs)
    assert f1 == f2
    # apply a site permutation and action permutation to public observation: features invariant
    n = obs["n"]
    perm = [2, 0, 3, 1]
    ap = list(range(obs["action_count"]))
    ap = ap[2:] + ap[:2]
    # build transformed obs
    def rel(mask):
        out = 0
        for old in range(n):
            if (mask >> old) & 1:
                out |= 1 << perm[old]
        return out
    def reenc(enc):
        if isinstance(enc, int):
            return rel(enc)
        return [[rel(t), p] for t, p in enc]
    obs2 = dict(obs)
    obs2["initial_state"] = rel(obs["initial_state"])
    obs2["observed_states"] = sorted(rel(x) for x in obs["observed_states"])
    obs2["frontier_states"] = sorted(rel(x) for x in obs["frontier_states"])
    rows2 = []
    for s, acts in obs["rows"]:
        racts = [reenc(acts[a]) for a in ap]
        rows2.append([rel(s), racts])
    obs2["rows"] = rows2
    f3 = W.public_features(obs2)
    assert f1 == f3


def test_canonical_key_invariance_site_and_action_permutation():
    rng = random.Random(11)
    spec = W.make_public_spec(4, "path", "split", "allzero", 0, rng)
    model = W.WorldModel(spec["n"], spec["edges_by_action"], spec["initial_state"], spec["kernel"])
    obs = W.partial_observation(model, 2)
    k1 = W.canonical_key_digest(obs)
    # permute sites and actions
    n = obs["n"]
    perm = [3, 1, 0, 2]
    ap = [2, 0, 1, 3] if obs["action_count"] == 4 else list(reversed(range(obs["action_count"])))
    def rel(mask):
        out = 0
        for old in range(n):
            if (mask >> old) & 1:
                out |= 1 << perm[old]
        return out
    def reenc(enc):
        if isinstance(enc, int):
            return rel(enc)
        return [[rel(t), p] for t, p in enc]
    obs2 = dict(obs)
    obs2["initial_state"] = rel(obs["initial_state"])
    obs2["observed_states"] = sorted(rel(x) for x in obs["observed_states"])
    obs2["frontier_states"] = sorted(rel(x) for x in obs["frontier_states"])
    obs2["rows"] = [[rel(s), [reenc(acts[a]) for a in ap]] for s, acts in obs["rows"]]
    k2 = W.canonical_key_digest(obs2)
    assert k1 == k2


def test_observer_tree_contract():
    X = [[0.0], [1.0], [2.0], [3.0], [4.0], [5.0]]
    y = [False, False, False, True, True, True]
    tree = O.fit_tree(X, y, max_depth=2)
    assert tree["leaf"] is False
    assert O.predict_tree(tree, [1.0])[0] is False
    assert O.predict_tree(tree, [4.0])[0] is True
    # tie leaf abstains
    tree2 = O.fit_tree([[0.0], [1.0]], [False, True], max_depth=0)
    pr, conf = O.predict_tree(tree2, [0.0])
    assert pr is None and abs(conf - 0.5) < 1e-12


def test_generated_public_contract_if_present():
    pub = HERE / "data" / "public" / "L2"
    if not (pub / "train.json").exists():
        pytest.skip("generated data not present")
    tr = json.loads((pub / "train.json").read_text())
    qr = json.loads((pub / "queries.json").read_text())
    nl = json.loads((pub / "nulls.json").read_text())
    assert len(tr["worlds"]) == 108
    assert len(qr["worlds"]) == 216
    assert len(nl["worlds"]) == 432
    assert tr["horizon"] == qr["horizon"] == nl["horizon"] == 2
    for w in tr["worlds"]:
        assert set(w["labels"].keys()) == set(W.TARGET_NAMES)
        assert "rule_name" not in w["world"] and "topology" not in w["world"]
    for w in qr["worlds"] + nl["worlds"]:
        assert "labels" not in w
        assert "rule_name" not in w["world"] and "topology" not in w["world"]
        assert not any('"truth"' in json.dumps(w) for _ in [0])
    # labels booleans
    for w in tr["worlds"]:
        for t, v in w["labels"].items():
            assert isinstance(v, bool)
