"""W8-H deterministic stdlib lab tests (pytest)."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import generator  # noqa: E402
import observer  # noqa: E402


def canonical_fabric(edges, sym, e_star):
    preds, _ = generator.adjacency(edges)
    events = [{"id": u, "preds": list(preds[u]), "sym": sym[u]}
              for u in range(generator.N_EVENTS)]
    return {"format": generator.PUBLIC_FABRIC_FORMAT,
            "intervention_id": e_star, "events": events}


def test_universe_exact_construction():
    for tstar in (2, 3, 4):
        seed = f"pytest|t{tstar}"
        base = generator.build_universe(seed, tstar)
        ep, sym, e_star = base["edges"], base["sym"], base["e_star"]
        er = generator.swap_reattach(ep, tstar)
        pp = generator.properties(ep, sym, e_star)
        pr = generator.properties(er, sym, e_star)
        assert pp["continuity"] is True
        assert pr["continuity"] is False
        assert pp["d2"] == generator.T - tstar
        assert pr["d2"] == 0
        assert pp["a2"] == pr["a2"] and pp["a2"] > 0
        assert pp["pre2"] == pr["pre2"] and pp["post2"] == pr["post2"]
        assert pp["sym_hist"] == pr["sym_hist"]
        assert pp["level_sym"] == pr["level_sym"]
        assert pp["edge_type"] == pr["edge_type"]
        assert pp["indeg_vector"] == pr["indeg_vector"]
        assert pp["outdeg_vector"] == pr["outdeg_vector"]
        assert pp["typed_2to2"] != pr["typed_2to2"]
        assert generator.verify_untyped_iso(ep, er, tstar)
        assert len(ep ^ er) == 4
        assert pp["p2_232"] - pr["p2_232"] == 1


def test_value_shuffle_and_random_switches():
    tstar = 3
    seed = "pytest|controls"
    base = generator.build_universe(seed, tstar)
    ep, sym, e_star = base["edges"], base["sym"], base["e_star"]
    pp = generator.properties(ep, sym, e_star)
    # value shuffle preserves symbol, level-symbol and degree census, breaks edge types
    sym_s = generator.value_shuffle_symbols(sym, tstar, seed)
    ps = generator.properties(ep, sym_s, e_star)
    assert ps["sym_hist"] == pp["sym_hist"]
    assert ps["level_sym"] == pp["level_sym"]
    assert ps["indeg_vector"] == pp["indeg_vector"]
    assert ps["outdeg_vector"] == pp["outdeg_vector"]
    assert ps["edge_type"] != pp["edge_type"]
    # random typed switches preserve full radius-1 census exactly
    ei = generator.random_typed_switches(ep, sym, tstar, seed)
    pi = generator.properties(ei, sym, e_star)
    assert pi["n_edges"] == pp["n_edges"]
    assert pi["sym_hist"] == pp["sym_hist"]
    assert pi["level_sym"] == pp["level_sym"]
    assert pi["edge_type"] == pp["edge_type"]
    assert pi["indeg_vector"] == pp["indeg_vector"]
    assert pi["outdeg_vector"] == pp["outdeg_vector"]
    assert pi["level_hist"] == pp["level_hist"]


def test_observer_invariance_and_determinism():
    tstar = 2
    seed = "pytest|observer"
    base = generator.build_universe(seed, tstar)
    fabric = canonical_fabric(base["edges"], base["sym"], base["e_star"])
    f1 = observer.compute_features(fabric)
    # permute event ids, event order and preds order; features must not change
    import random
    rng = random.Random(7)
    n = generator.N_EVENTS
    perm = list(range(n))
    rng.shuffle(perm)
    events = []
    for e in fabric["events"]:
        ps = [perm[p] for p in e["preds"]]
        rng.shuffle(ps)
        events.append({"id": perm[e["id"]], "preds": ps, "sym": e["sym"]})
    rng.shuffle(events)
    fabric2 = {"format": fabric["format"],
               "intervention_id": perm[fabric["intervention_id"]],
               "events": events}
    f2 = observer.compute_features(fabric2)
    assert f1 == f2
    # deterministic
    assert observer.compute_features(fabric) == f1


def test_generator_salt_determinism_and_absence():
    salt1 = "00" * 16
    salt2 = "11" * 16
    pub1, truth1 = generator.generate_split("dev", salt1)
    pub1b, truth1b = generator.generate_split("dev", salt1)
    pub2, truth2 = generator.generate_split("dev", salt2)
    assert json.dumps(pub1, sort_keys=True) == json.dumps(pub1b, sort_keys=True)
    assert truth1 == truth1b
    assert pub1 != pub2
    text1 = json.dumps(pub1)
    assert salt1 not in text1
    # same canonical class multiset across salts
    c1 = sorted(r["class"] for r in truth1["records"].values())
    c2 = sorted(r["class"] for r in truth2["records"].values())
    assert c1 == c2
    assert len(pub1["examples"]) == 4 * generator.SRC_PER_SPLIT["dev"]


def test_full_dev_protocol_verifies(tmp_path):
    outdir = tmp_path / "dev_run"
    r = subprocess.run(
        [sys.executable, "-I", str(HERE / "run_experiment.py"),
         "--split", "dev", "--outdir", str(outdir)],
        capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stderr
    v = subprocess.run(
        [sys.executable, "-I", str(HERE / "independent_verify.py"), str(outdir)],
        capture_output=True, text=True, timeout=600)
    assert v.returncode == 0, v.stderr
    ver = json.loads((outdir / "verification.json").read_text())
    assert ver["ok"] is True
    assert ver["n_failed_checks"] == 0
    assert ver["metric_mismatches"] == []
    ev = json.loads((outdir / "evaluation/evaluation.json").read_text())
    assert ev["commitment_verification"]["ok"] is True
    assert ev["counts"]["pairs"] == generator.SRC_PER_SPLIT["dev"]
    assert ev["construction_checks"]["census_equal_PR"] == generator.SRC_PER_SPLIT["dev"]
    assert ev["construction_checks"]["untyped_isomorphism_PR"] == generator.SRC_PER_SPLIT["dev"]
