"""Tests for Round-24 endogenous causal foundations."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from experiments.round24_foundations import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round24_foundations"

def test_results_manifest_and_checks():
    res = json.loads((LANE / "data" / "results.json").read_text())
    man = json.loads((LANE / "manifest.json").read_text())
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == 6
    assert res["summary"]["checks_passed"] == 6
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == man["results_sha256"]
    assert len(data) == man["results_bytes"]
    for rel, want in man["source_sha256"].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == want

def test_cuts_frontiers_and_relations():
    res = json.loads((LANE / "data" / "results.json").read_text())
    cut = res["checks"]["causal_cut_frontier_exhaustive"]
    assert cut["ok"] and cut["checked_dags"] == 572 and cut["failures"] == []
    assert cut["boundary_sources_not_antichain_witnesses"]
    assert "maximal frontier" in cut["law_note"]
    assert cut["chain_posets_checked"] == [1, 2, 3, 4]
    rel = res["checks"]["relation_distinction_witness"]
    assert rel["ok"]
    r = rel["relations"]
    assert [0, 1] in r["logical_prerequisite"] and [0, 1] in r["actual_functional_dependence"]
    assert [0, 1] not in r["message_transmission"]
    assert [2, 3] in r["message_transmission"] and [2, 3] in r["actual_functional_dependence"]
    assert r["observed_order_adjacent_in_one_extension"] != r["potential_causal_reachability"]
    assert rel["pairwise_distinct_relation_sets"]
    assert r["actual_functional_dependence"] != r["counterfactual_influence"]
    assert [0, 3] in r["actual_functional_dependence"] and [0, 3] not in r["counterfactual_influence"]
    assert [0, 2] in r["counterfactual_influence"] and [0, 2] not in r["actual_functional_dependence"]
    assert len({tuple(map(tuple, v)) for v in r.values()}) == 6

def test_local_pass_residual_refinement_synchronous():
    res = json.loads((LANE / "data" / "results.json").read_text())
    lp = res["checks"]["local_pass_counts_derived_no_clock"]
    assert lp["ok"] and lp["row"]["pass_count"] == {"0": 0, "1": 1, "2": 0, "3": 1}
    rq = res["checks"]["residual_interface_quotient"]
    assert rq["ok"] and rq["residual"]["class_count"] == 2
    ref = res["checks"]["refinement_invariance_and_noninvariance"]
    assert ref["ok"] and all(x["preserves_original_reachability"] for x in ref["rows"])
    assert len({x["new_height"] for x in ref["rows"]}) == 3
    sr = res["checks"]["synchronous_layered_recovery"]
    assert sr["ok"] and sr["strict_layering"] and sr["synchronous_presentation_valid"]
