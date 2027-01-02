"""Deterministic tests for the W11-G blinded round-6 lab (stdlib only)."""

import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import calibrate  # noqa: E402
import evaluator  # noqa: E402
import generator  # noqa: E402
import observer  # noqa: E402


def test_canonical_truth_and_matching():
    for src in range(4):
        worlds = generator.build_canonical("dev", src)
        assert worlds["C"]["truth"] is True
        assert worlds["X"]["truth"] is False
        c_ev, x_ev = worlds["C"]["events"], worlds["X"]["events"]
        assert len(c_ev) == len(x_ev)
        pc, sc = generator.preds_succ(c_ev)
        px, sx = generator.preds_succ(x_ev)
        assert sorted((len(pc[i]), len(sc[i])) for i in range(len(pc))) == \
            sorted((len(px[i]), len(sx[i])) for i in range(len(px)))
        assert generator.symbol_hist(c_ev) == generator.symbol_hist(x_ev)
        assert generator.edge_census(c_ev, len(c_ev)) == \
            generator.edge_census(x_ev, len(x_ev))


def test_wl_blind_and_features():
    salt = "00112233445566778899aabbccddeeff"
    worlds = generator.build_canonical("dev", 0)
    c_ev = [{"id": i, "preds": e["preds"], "sym": e["sym"]}
            for i, e in enumerate(worlds["C"]["events"])]
    x_ev = [{"id": i, "preds": e["preds"], "sym": e["sym"]}
            for i, e in enumerate(worlds["X"]["events"])]
    assert calibrate.wl_distinguishes_events(c_ev, x_ev) is False
    wc = generator.public_example(worlds["C"], salt, "dev", 0)["world"]
    wx = generator.public_example(worlds["X"], salt, "dev", 1)["world"]
    fc = observer.compute_features(wc)
    fx = observer.compute_features(wx)
    for kind in ("C1", "C2", "F"):
        assert fc[kind] == fx[kind]
    assert fc["P_prov"] != fx["P_prov"]
    assert fc["U"] != fx["U"] or fx["diag"]["focus_anc_count"] != fc["diag"]["focus_anc_count"]


def test_feature_invariance_under_ids_and_order():
    salt = "00112233445566778899aabbccddeeff"
    worlds = generator.build_canonical("eval", 3)
    w1 = generator.public_example(worlds["M"], salt, "eval", 1)["world"]
    w2 = generator.public_example(worlds["M"], salt, "eval", 2)["world"]  # same class/source? not same world
    # deterministic re-permutation of w1 ids
    n = len(w1["events"])
    rng = random.Random(7)
    perm = list(range(n))
    rng.shuffle(perm)
    evs = []
    for e in w1["events"]:
        evs.append({"id": perm[e["id"]],
                    "preds": [perm[p] for p in e["preds"]],
                    "sym": e["sym"]})
    rng.shuffle(evs)
    w1p = {"format": w1["format"], "focus_id": perm[w1["focus_id"]],
           "events": evs}
    assert observer.compute_features(w1) == observer.compute_features(w1p)


def test_evaluator_truth_predicate_matches_generator():
    salt = "00112233445566778899aabbccddeeff"
    for src in range(3):
        worlds = generator.build_canonical("dev", src)
        for ci, cls in enumerate(generator.CLASSES):
            w = generator.public_example(worlds[cls], salt, "dev", src * 4 + ci)["world"]
            assert evaluator.truth_predicate(w) == worlds[cls]["truth"]
