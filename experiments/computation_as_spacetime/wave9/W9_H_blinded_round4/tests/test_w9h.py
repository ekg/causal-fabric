"""W9-H deterministic stdlib lab tests (pytest)."""

from __future__ import annotations

import hashlib
import json
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import generator  # noqa: E402
import observer  # noqa: E402


def canonical_fabric(edges, sym, focus):
    preds, _ = generator.adjacency(edges)
    events = [{"id": u, "preds": list(preds[u]), "sym": sym[u]}
              for u in range(generator.N_EVENTS)]
    return {"format": generator.PUBLIC_FABRIC_FORMAT,
            "focus_id": focus, "events": events}


def test_universe_exact_construction():
    for tstar in (3, 4, 5):
        seed = f"pytest|t{tstar}"
        base = generator.build_universe(seed, tstar)
        ej, sym, focus = base["edges"], base["sym"], base["focus"]
        decay = base["decay_level"]
        eq = generator.swap_pair(ej, tstar)
        pj = generator.properties(ej, sym, tstar)
        pq = generator.properties(eq, sym, tstar)
        assert pj["joint"] is True
        assert pq["joint"] is False
        assert pj["persist"] is True and pq["persist"] is True
        assert sorted(pj["indeg_vector"]) == sorted(pq["indeg_vector"])
        assert sorted(pj["outdeg_vector"]) == sorted(pq["outdeg_vector"])
        assert pj["sym_hist"] == pq["sym_hist"]
        assert pj["level_sym"] == pq["level_sym"]
        assert pj["edge_type"] == pq["edge_type"]
        assert generator.verify_untyped_iso(ej, eq, tstar, decay)
        assert pj["p2_census"] == pq["p2_census"]
        assert pj["star_census"] == pq["star_census"]
        wj = generator.typed_walk_census(ej, sym)
        wq = generator.typed_walk_census(eq, sym)
        assert all(wj[L] == wq[L] for L in range(10))
        assert generator.wl_shared_distinguish(ej, eq, sym) is not None
        a_prev = generator.anchor_depth_hist(ej, sym, tstar, tstar - 1)
        a_prev_q = generator.anchor_depth_hist(eq, sym, tstar, tstar - 1)
        assert a_prev == a_prev_q
        a_cur = generator.anchor_depth_hist(ej, sym, tstar, tstar)
        a_cur_q = generator.anchor_depth_hist(eq, sym, tstar, tstar)
        assert a_cur != a_cur_q
        assert len(ej ^ eq) == 4
        # S shuffle: census preserved except edge types
        sym_s = generator.value_shuffle_symbols(ej, sym, tstar, seed)
        ps = generator.properties(ej, sym_s, tstar)
        assert ps["sym_hist"] == pj["sym_hist"]
        assert ps["level_sym"] == pj["level_sym"]
        assert sorted(ps["indeg_vector"]) == sorted(pj["indeg_vector"])
        assert ps["edge_type"] != pj["edge_type"]
        # I switch: full radius-1 and walk census preserved
        ei = generator.random_typed_switches(ej, sym, tstar, seed)
        pi = generator.properties(ei, sym, tstar)
        for key in ("sym_hist", "level_sym", "edge_type", "n_edges"):
            assert pi[key] == pj[key]
        assert sorted(pi["indeg_vector"]) == sorted(pj["indeg_vector"])
        assert pi["p2_census"] == pj["p2_census"]
        assert pi["star_census"] == pj["star_census"]
        wi = generator.typed_walk_census(ei, sym)
        assert all(wi[L] == wj[L] for L in range(10))


def test_observer_invariance_and_determinism():
    tstar = 4
    base = generator.build_universe("pytest|observer", tstar)
    fabric = canonical_fabric(base["edges"], base["sym"], base["focus"])
    f1 = observer.compute_features(fabric)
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
               "focus_id": perm[fabric["focus_id"]], "events": events}
    f2 = observer.compute_features(fabric2)
    assert f1 == f2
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
    c1 = sorted(r["class"] for r in truth1["records"].values())
    c2 = sorted(r["class"] for r in truth2["records"].values())
    assert c1 == c2
    assert len(pub1["examples"]) == 4 * generator.SRC_PER_SPLIT["dev"]


def test_prereg_frozen_hashes_include_verifier():
    prereg = (HERE / "PREREGISTRATION.md").read_text()
    b = "<!-- W9H_FROZEN_HASHES_BEGIN -->"
    e = "<!-- W9H_FROZEN_HASHES_END -->"
    blob = prereg[prereg.index(b) + len(b):prereg.index(e)].strip()
    data = json.loads(blob)
    assert data["format"] == "w9h_frozen_hashes_v1"
    verifier_sha = hashlib.sha256(
        (HERE / "independent_verify.py").read_bytes()).hexdigest()
    assert data["files"]["independent_verify.py"] == verifier_sha
    for name in ("generator.py", "observer.py", "calibrate.py", "evaluator.py",
                 "run_experiment.py", "audit_blinding.py",
                 "frozen_calibration.json"):
        actual = hashlib.sha256((HERE / name).read_bytes()).hexdigest()
        assert data["files"][name] == actual


def test_full_dev_protocol_verifies(tmp_path):
    outdir = tmp_path / "dev_run"
    r = subprocess.run(
        [sys.executable, "-I", str(HERE / "run_experiment.py"),
         "--split", "dev", "--outdir", str(outdir),
         "--salt-hex", "00112233445566778899aabbccddeeff"],
        capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stderr
    v = subprocess.run(
        [sys.executable, "-I", str(HERE / "independent_verify.py"), str(outdir)],
        capture_output=True, text=True, timeout=900)
    assert v.returncode == 0, v.stderr
    ver = json.loads((outdir / "verification.json").read_text())
    assert ver["ok"] is True
    assert ver["n_failed_checks"] == 0
    assert ver["metric_mismatches"] == []
    ev = json.loads((outdir / "evaluation/evaluation.json").read_text())
    assert ev["commitment_verification"]["ok"] is True
    assert ev["counts"]["pairs"] == generator.SRC_PER_SPLIT["dev"]
    n = generator.SRC_PER_SPLIT["dev"]
    assert ev["construction_checks"]["full_walk_equal_JQ"] == n
    assert ev["construction_checks"]["untyped_isomorphism_JQ"] == n
    assert ev["construction_checks"]["wl_distinguishes_JQ"] == n
    assert ev["prereg_all_checked_pass"] is True
