"""Tests for Round-18 lane `round18_ca_bridge`.

Exact integer/Fraction/GF(2) assertions only; no float certificates.  Checks
schema, manifest, determinism, no-sibling/no-random/no-float imports, model K
declarations and the main exact theorems/certificates.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round18_ca_bridge import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_ca_bridge"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round18_ca_bridge.py"

ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported",
                  "conjectural", "refuted"}
CLAIM_COLUMNS = ["id", "claim", "status", "evidence", "source", "assumptions",
                 "strongest_objection", "owner", "round"]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Structural / provenance / schema
# ---------------------------------------------------------------------------


def test_ast_imports_only_stdlib_and_lane():
    allowed_lane = "experiments.round18_ca_bridge"
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py", LANE_DIR / "sections.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("experiments.") or alias.name.startswith(allowed_lane), (
                        f"sibling import {alias.name} in {path.name}")
                    assert alias.name != "random"
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if node.level and node.level >= 1:
                    # relative import inside the lane (e.g. from . import sections)
                    continue
                assert not mod.startswith("experiments.") or mod.startswith(allowed_lane), (
                    f"sibling from-import {mod} in {path.name}")
                for alias in node.names:
                    assert alias.name != "random"


def test_results_json_has_no_float_literals():
    def walk(node, path=""):
        assert not isinstance(node, float), f"float value at {path}"
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
    walk(json.loads(RESULTS_PATH.read_text(encoding="utf-8")))


def test_manifest_hashes_match_committed_files():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round18_ca_bridge"
    assert manifest["owner"] == "round18-ca-bridge"
    assert manifest["round"] == 18
    assert manifest["prefix"] == "R18CAB-"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == sections.COMMAND
    assert manifest["test_command"] == sections.TEST_COMMAND
    rp = LANE_DIR / manifest["results_file"]
    assert _sha256(rp) == manifest["results_sha256"]
    assert rp.stat().st_size == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), f"missing source {rel}"
        assert _sha256(p) == want, f"hash mismatch {rel}"
    for required in (
        "tests/test_round18_ca_bridge.py",
        "experiments/round18_ca_bridge/__init__.py",
        "experiments/round18_ca_bridge/core.py",
        "experiments/round18_ca_bridge/sections.py",
        "experiments/round18_ca_bridge/run_all.py",
        "experiments/round18_ca_bridge/notes.md",
        "experiments/round18_ca_bridge/claims.tsv",
    ):
        assert required in manifest["source_sha256"]


def test_claims_ledger_schema():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert len(rows) == 12
    assert [r["id"] for r in rows] == [f"{k:02d}" for k in range(1, 13)]
    for r in rows:
        assert r["status"] in ALLOWED_STATUS
        assert r["owner"] == "round18-ca-bridge"
        assert r["round"] == "18"
        assert r["claim"].strip() and r["evidence"].strip()
        assert r["strongest_objection"].strip()


def test_determinism_committed_results_equal_rebuild(results):
    rebuilt = json.dumps(core.build_all(), indent=2, sort_keys=True) + "\n"
    assert rebuilt == RESULTS_PATH.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Model K and exact coordinate formulas
# ---------------------------------------------------------------------------


def test_model_axioms_and_conventions(results):
    conv = results["conventions"]
    assert conv["web_search_startup_response_id"] == "my0ruedlhsbhyo"
    assert conv["fields"]["no_floating_point"] is True
    assert conv["fields"]["no_randomness"] is True
    assert conv["fields"]["no_wall_clock"] is True
    assert conv["fields"]["no_sibling_lane_import"] is True
    assert "f_R(l,c,h)" in conv["eca_rule_convention"]
    axioms = results["model_K"]["axioms"]
    keys = [a["key"] for a in axioms]
    assert keys == [f"K{i}_{suffix}" for i, suffix in [
        (1, "ring"), (2, "layers"), (3, "boundary_tensor"), (4, "classes"),
        (5, "cost_coordinates"), (6, "tensor_level"), (7, "static_profile"),
        (8, "symmetry"), (9, "local_invariance_of_B")]]
    for a in axioms:
        assert a["declaration"].strip()
    cc = results["model_K"]["cost_coordinates"]
    for key in ("tau", "R", "V", "W_R", "W_a", "delta", "X_A", "p",
                "M_stream", "D_1", "W_R_min", "W_a_min", "V_min"):
        assert key in cc and cc[key].strip()
    ex = results["model_K"]["exact_composition_example"]
    assert ex["presentation_A_composed_with_itself"]["additivity"] is True
    assert ex["presentation_A"]["W_R"] == 20
    assert ex["presentation_A_composed_with_itself"]["W_R"] == 40
    assert ex["presentation_A_composed_with_itself"]["X_A_cut_m2"] == 8


def test_exact_cost_formula_helpers():
    assert core.wire_R(5, [1]) == 20
    assert core.wire_R(5, [1, 1]) == 40
    assert core.wire_a(5, [3]) == 20
    assert core.wire_a(5, [3, 3]) == 40
    assert core.comm_reads_contiguous(5, [0, 1, 4], 2) == 2 * 1 * 2
    assert core.comm_reads_contiguous(8, [0, 4], 3) == 6
    assert core.comm_reads_contiguous(8, [0, 4, 4], 3) == 12  # reads counted with multiplicity
    assert core.rho(1 | (1 << 1) | (1 << 4), 5) == 1
    assert core.rho(1 | (1 << 1), 5) == 1
    assert core.pmul(0b11, 0b11, 5) == core.ppow(0b11, 2, 5)


# ---------------------------------------------------------------------------
# R18CAB-02: universal dependence-radius theorem
# ---------------------------------------------------------------------------


def test_dependence_theorem_certificates(results):
    dep = results["dependence_theorem"]
    assert dep["status"] == "proved"
    assert dep["bound_failures_total"] == 0
    assert dep["all_checks_pass"] is True
    c3 = dep["certificates"]["3"]
    c4 = dep["certificates"]["4"]
    assert c3["rule_T_pairs"] == 768 and c3["unique_maps"] == 256
    assert c3["min_depth_histogram"] == {"1": 256}
    assert c3["single_layer_radius_delta_realisations"] == 768
    assert c3["delta_histogram_over_rule_T_pairs"] == {"0": 76, "1": 692}
    assert c4["rule_T_pairs"] == 512 and c4["unique_maps"] == 457
    assert c4["min_depth_histogram"] == {"1": 256, "2": 201}
    assert c4["single_layer_radius_delta_realisations"] == 512
    assert c4["delta_histogram_over_rule_T_pairs"] == {"0": 16, "1": 264, "2": 232}


# ---------------------------------------------------------------------------
# R18CAB-03: additive bridge formulas and reachability
# ---------------------------------------------------------------------------


def test_additive_bridge_and_reachability(results):
    ab = results["additive_bridge"]
    assert ab["status"] == "proved"
    assert ab["all_checks_pass"] is True
    g = ab["gram_flat_certificates"]
    assert g["cuts_checked"] == 280 and g["mismatches"] == 0
    assert ab["contiguous_cut_formula"]["checks"] == 48
    assert ab["contiguous_cut_formula"]["failures"] == 0
    fam = ab["rule150_families"]
    assert fam["5"]["d"] == 3 and fam["7"]["d"] == 7
    assert fam["8"]["d"] == 4 and fam["10"]["d"] == 6
    assert fam["11"]["d"] == 31 and fam["13"]["d"] == 21
    assert fam["5"]["spectrum_certificate"]["cuts_checked"] == 511
    assert fam["7"]["spectrum_certificate"]["cuts_checked"] == 8191
    assert fam["8"]["spectrum_certificate"]["cuts_checked"] == 32767
    for n in ("5", "7", "8", "10", "11", "13"):
        assert fam[n]["all_D1_equal_T"] is True
        assert fam[n]["all_WR_match_formula"] is True
        assert fam[n]["spectrum_certificate"]["lambda_mismatches"] == 0
        assert fam[n]["transfer_identity"] is True
    # reachability semigroup values
    reach = ab["unit_radius_reachability"]
    assert reach["failures"] == 0
    sizes = {int(k): v["semigroup_size"] for k, v in reach["rows"].items()}
    assert sizes[5] == 30 and sizes[6] == 40 and sizes[7] == 98 and sizes[8] == 112
    assert reach["rows"]["6"]["unreachable_units"] == 18
    assert reach["rows"]["8"]["unreachable_units"] == 96
    for v in reach["rows"].values():
        assert v["reversal_closed"] is True
        assert v["unit_inversion_closed"] is True
        assert v["mixed_reachability_duality_pairs"] == 0
        assert v["D_1_identity_is_0"] is True
    # N=5 mask 7 = S * P_150 has unit-radius depth 2
    assert core.min_radius_depth(7, 5)[0] == 2
    assert core.min_radius_depth(1, 5)[0] == 0
    assert core.min_radius_depth(13, 5)[0] == 2


# ---------------------------------------------------------------------------
# R18CAB-04: analytic asymptotic separation
# ---------------------------------------------------------------------------


def test_asymptotic_separation_all_m(results):
    asym = results["asymptotic_separation"]
    assert asym["status"] == "proved"
    assert asym["failures"] == 0
    assert asym["all_checks_pass"] is True
    rows = asym["rows"]
    assert [r["m"] for r in rows] == [3, 4, 5, 6, 7]
    for r in rows:
        assert r["ok"] is True
        assert r["order_ok"] and r["inverse_ok"] and r["inverse_residue_class_formula_ok"]
        assert r["tensors_distinct"] is True
        assert r["rho_P"] == 1
        assert r["rho_P_inverse"] == r["d"] - 1 == r["N"] // 2 - 1
        assert r["all_rho_P_power_T_equal_T"] is True
        c = r["costs"]
        assert c["D_1_A"] == 1 and c["D_1_B"] == r["d"] - 1
        assert c["W_R_min_A"] == 4 * r["N"]
        assert c["W_R_min_B"] == r["N"] ** 2
        assert c["W_ratio_value"] == r["N"] // 4
        assert c["V_times_X_lower_bound_B"] == r["N"] ** 2 * (r["N"] // 2 - 1)
    assert rows[0]["spectrum"]["exhaustive"] is True
    assert rows[0]["spectrum"]["cuts_checked"] == 32767  # canonical pairs of all 65536-2 labelled cuts
    assert rows[0]["spectrum"]["lambda_mismatches"] == 0
    # explicit N=8 check: P^{-1} = U + R_2 (m=3 odd -> j=1 per formula; verify against core)
    n = 8
    P = 1 | (1 << 1) | (1 << (n - 1))
    assert core.poly_order(P, n) == 4
    q = core.inverse_mask(P, n)
    assert q == core.ppow(P, 3, n)
    assert core.rho(q, n) == 3
    assert core.min_radius_depth(q, n)[0] == 3


# ---------------------------------------------------------------------------
# R18CAB-05: fiber census, gaps, closure
# ---------------------------------------------------------------------------


def test_fiber_bridge_census_and_gaps(results):
    fb = results["fiber_bridge"]
    assert fb["status"] == "proved"
    assert fb["all_checks_pass"] is True
    census = fb["census"]
    expected_classes = {2: 4, 3: 8, 4: 16, 5: 27, 6: 58, 7: 107}
    expected_hist = {
        2: {"1": 4}, 3: {"1": 8}, 4: {"1": 16},
        5: {"1": 22, "2": 5}, 6: {"1": 52, "2": 6}, 7: {"1": 86, "2": 21},
    }
    for n, cls in expected_classes.items():
        v = census[str(n)]
        assert v["classes"] == cls
        assert v["class_size_histogram"] == expected_hist[n]
        assert v["all_classes_size_le_2"] is True
        assert v["non_duality_size2_pairs"] == 0
        assert v["all_permutation_fibers_singleton"] is True
        assert v["size2_pairs_mixed_unit_radius_reachability"] == 0
    assert census["5"]["max_gap_rho"] == 1
    assert census["5"]["max_gap_D1"] == 1
    assert census["5"]["max_gap_W_R"] == 10
    assert census["6"]["max_gap_W_R"] == 12
    assert census["6"]["size2_pairs_both_unit_radius_unreachable"] == 6
    assert census["7"]["max_gap_rho"] == 2
    assert census["7"]["max_gap_D1"] == 5
    assert census["7"]["max_gap_W_R"] == 28
    # honest coordinate independence: N=5 pair {11,28} rho equal, D_1 differs
    pairs5 = {tuple(p["members"]): p for p in census["5"]["size2_pairs"]}
    assert pairs5[(11, 28)]["rho"] == [2, 2]
    assert pairs5[(11, 28)]["D_1"] == [4, 3]
    assert pairs5[(13, 19)]["W_R_min"] == [30, 20]
    pairs7 = {tuple(p["members"]): p for p in census["7"]["size2_pairs"]}
    assert pairs7[(67, 91)]["D_1"] == [1, 6]
    assert pairs7[(67, 91)]["delta_W_R"] == 28
    assert pairs7[(14, 110)]["rho"] == [3, 3]
    assert pairs7[(14, 110)]["D_1"] == [3, 8]
    closure = fb["composition_closure"]
    for n in ("3", "5", "7"):
        assert closure[n]["closure_failures"] == 0
        assert closure[n]["rho_subadditivity_failures"] == 0
        assert closure[n]["W_R_subadditivity_failures"] == 0


# ---------------------------------------------------------------------------
# R18CAB-06 / 07: no-gos
# ---------------------------------------------------------------------------


def test_no_go_cut_determined_and_affine_coset(results):
    ng = results["no_go"]
    cd = ng["cut_determined"]
    assert cd["id"] == "R18CAB-06"
    quant = cd["quantitative_pairs"]
    assert len(quant) == 5
    assert quant[0]["N"] == 8 and quant[0]["delta_D1"] == 2
    assert quant[0]["delta_W_R"] == 32
    assert quant[0]["estimator_error_lower_bound_D1"] == "2/2"
    assert quant[-1]["N"] == 128 and quant[-1]["delta_D1"] == 62
    ac = cd["affine_coset"]
    assert ac["spectra_checks"] == 16 * 31
    assert ac["spectra_mismatches"] == 0
    assert ac["all_checks_pass"] is True
    rows = ac["identity_complement_rows"]
    assert [r["N"] for r in rows] == [2, 3, 4, 5, 6, 7, 8]
    for r in rows:
        assert r["B_difference_count"] == 0
        assert r["cost_identity"]["W_R_min"] == 0
        assert r["cost_complement"]["W_R_min"] == 2 * r["N"]
        assert r["delta_W_R"] == 2 * r["N"]
    assert len(ac["affine_rules"]) == 16
    assert len(ac["linear_rules"]) == 8


def test_no_go_unlabeled_transport_frame_depth(results):
    ut = results["no_go"]["unlabeled_transport"]
    assert ut["id"] == "R18CAB-07"
    assert ut["failures"] == 0 and ut["all_checks_pass"] is True
    rows = ut["frame_depth_rows"]
    assert len(rows) == 12
    for r in rows:
        assert r["ok"] is True
        assert r["matrix_identity"] is True
        assert r["unlabeled_multiset_equal"] is True
        assert r["labeled_cuts_differing_count"] > 0
        assert r["rho_and_D1_90"] == r["q"]
        assert r["rho_and_D1_102"] == 2 * r["q"]
        assert r["depth_factor"] == 2
        assert r["depth_factor_exact"] == f"{r['rho_and_D1_102']}/{r['rho_and_D1_90']}"
    # spot values
    n8 = [r for r in rows if r["N"] == 8 and r["k"] == 0][0]
    assert n8["rho_and_D1_90"] == 1 and n8["rho_and_D1_102"] == 2


# ---------------------------------------------------------------------------
# R18CAB-08: reversible bridge
# ---------------------------------------------------------------------------


def test_reversible_bridge(results):
    rb = results["reversible_bridge"]
    assert rb["failures"] == 0 and rb["all_checks_pass"] is True
    for n in ("5", "7", "8"):
        t = rb["tables"][n]
        assert t["all_fibers_singleton"] is True
        assert t["all_D_1_equal_rho"] is True
        for sh in t["shifts"]:
            assert sh["D_1_exact"] == sh["rho"] == min(sh["s"], int(n) - sh["s"])
            if sh["s"] == 0:
                assert sh["D_1_exact"] == 0 and sh["W_R_min"] == 0
            else:
                assert sh["W_R_min"] == 2 * int(n) * (sh["rho"] + 1)
    assert rb["tables"]["5"]["cuts_checked"] == 511
    assert rb["tables"]["7"]["cuts_checked"] == 8191
    assert rb["tables"]["8"]["cuts_checked"] == 32767
    assert rb["tables"]["5"]["distinguishing_cut_witness"] is not None


# ---------------------------------------------------------------------------
# R18CAB-09: partitioned tradeoff
# ---------------------------------------------------------------------------


def test_partitioned_tradeoff(results):
    pt = results["partitioned_tradeoff"]
    assert pt["all_checks_pass"] is True
    f = pt["frobenius_certificates"]
    assert f["checks"] == 32 and f["failures"] == 0
    assert all(r["matrix_frobenius_ok"] and r["tensor_factorization_ok"] for r in f["rows"])
    pres = pt["presentations"]
    assert [(p["N"], p["k"]) for p in pres] == [(6, 1), (10, 1), (12, 1), (12, 2)]
    for p in pres:
        q = p["q"]
        assert p["delta"] == q
        assert p["P2_blocked_partitioned"]["realises_same_tensor"] is True
        assert p["P3_direct_window"]["realises_same_tensor"] is True
        assert p["P2_blocked_partitioned"]["p"] == q
        assert p["P1_connected_unit_radius"]["W_R"] == 4 * p["N"] * q
        assert p["P2_blocked_partitioned"]["W_a"] == 4 * p["N"]
        assert p["P3_direct_window"]["W_R"] == 2 * p["N"] * (q + 1)
        cmin = p["coordinate_wise_minima"]
        assert cmin["D_1"] == q
        assert cmin["V_min"] == p["N"]
        assert cmin["W_R_min"] == 2 * p["N"] * (q + 1)
        assert cmin["W_a_min"] == 4 * p["N"]
    assert pt["W_a_lower_bound_failures"] == 0
    assert len(pt["W_a_lower_bound_checks"]) == 12


# ---------------------------------------------------------------------------
# R18CAB-10: transducer bridge
# ---------------------------------------------------------------------------


def test_transducer_bridge(results):
    tb = results["transducer_bridge"]
    assert tb["all_checks_pass"] is True
    pc = tb["prefix_rank_certificates"]
    assert pc["cuts_checked"] == 15 and pc["failures"] == 0
    fam = tb["rule150_streaming"]
    for n in ("5", "7", "8", "10", "11", "13"):
        recs = fam[n]
        assert len(recs) == 2
        assert recs[0]["M_stream"] == recs[1]["M_stream"]
        assert recs[0]["M_stream"] == 4
    assert fam["5"][0]["max_labelled_leg_cut_lambda_capped"] == 5
    assert fam["7"][0]["max_labelled_leg_cut_lambda_capped"] == 7
    strict = tb["strict_coarsening_fibers_by_N"]
    assert strict["5"] == 25 and strict["7"] == 105
    # shift at N=7: M_stream=2 < max cell cut 6
    rows = results["fiber_bridge"]["census"]["7"]["fiber_streaming_rows"]
    shift_rows = [r for r in rows if r["representative"] == 2]
    assert shift_rows[0]["M_stream"] == 2
    assert shift_rows[0]["max_cell_cut_lambda"] == 6
    assert shift_rows[0]["max_all_leg_cut_lambda"] == 7


# ---------------------------------------------------------------------------
# R18CAB-11: composition theory
# ---------------------------------------------------------------------------


def test_composition_theory(results):
    ct = results["composition_theory"]
    assert ct["all_checks_pass"] is True
    assert ct["composition_law_checks"]["failures"] == 0
    assert ct["composition_law_checks"]["pairs_checked"] == 249
    for k, v in ct["composition_example"].items():
        if k == "N":
            assert v == 5
        else:
            assert v is True
    fams = ct["repeated_execution_families"]
    assert [f["m"] for f in fams] == [3, 4, 5, 6]
    for f in fams:
        assert f["D_1_linear_and_rho_linear"] is True
        assert f["fold_mismatch_exhaustive"] == 0
        for rec in f["rows"]:
            assert rec["D_1"] == rec["T"]
            assert rec["rho"] == rec["T"]
            assert rec["W_R_min"] == 2 * f["N"] * (rec["rho"] + 1)
            assert rec["static_fold_partner_T"] == f["d"] - rec["T"]


# ---------------------------------------------------------------------------
# R18CAB-12: nonlinear scan, register and provenance
# ---------------------------------------------------------------------------


def test_nonlinear_scan(results):
    nl = results["nonlinear_scan"]
    cen = nl["N3_T1_complete_profile_census"]
    assert cen["rules"] == 256 and cen["canonical_cuts"] == 31
    assert cen["classes"] == 72
    assert cen["class_size_histogram"] == {"2": 16, "4": 56}
    assert cen["reproduces_R17CA5_histogram"] is True
    assert cen["matched_pairs_with_differing_causal_coordinates"] == 1
    idc = cen["identity_complement_class"]
    assert idc["rules"] == [204, 51]
    assert idc["W_R_min"] == [0, 6]
    assert idc["D_1"] == [0, 1]
    assert idc["delta"] == [0, 0]
    scans = nl["depth_dependence_scans"]
    assert scans["3"]["unique_maps"] == 256
    assert scans["3"]["min_depth_histogram"] == {"1": 256}
    assert scans["4"]["unique_maps"] == 457
    assert scans["4"]["min_depth_histogram"] == {"1": 256, "2": 201}
    assert scans["3"]["single_layer_radius_delta_realisations"] == 768
    assert scans["4"]["single_layer_radius_delta_realisations"] == 512


def test_obstruction_register_and_provenance(results):
    reg = results["obstruction_register"]
    assert [r["id"] for r in reg["register"]] == [f"O{k}" for k in range(1, 9)]
    kinds = {r["id"]: r["kind"] for r in reg["register"]}
    assert "no-go" in kinds["O1"] and "no-go" in kinds["O2"]
    assert kinds["O4"] == "scope warning" and kinds["O5"] == "scope warning"
    assert kinds["O6"] == "honest gap" and kinds["O7"] == "honest gap"
    assert len(reg["open_questions"]) >= 4
    prov = results["provenance"]
    assert prov["web_search_startup_response_id"] == "my0ruedlhsbhyo"
    assert "my0rvmbik4mqrw" in prov["novelty_search_response_ids"]
    keys = [s["key"] for s in prov["sources"]]
    assert "MOW1984" in keys and "HEDLUND1969" in keys and "KASHYAP2007" in keys
    assert "PIROLI_CIRAC_2020" in keys
    for s in prov["sources"]:
        assert s["url"].startswith("http")
        assert s["response_ids"]
        assert s["caveat"].strip()
    sha = results["provenance_sha256"]
    for rel in ("ROUND18_BRIEF.md", "experiments/round17_ca_level5/notes.md",
                "experiments/round17_ca/notes.md", "experiments/round17_inverse/notes.md",
                "experiments/round17_regular/notes.md", "experiments/round16_ca_lab/notes.md"):
        assert sha[rel] is not None and len(sha[rel]) == 64


def test_all_checks_summary(results):
    cs = results["check_summary"]
    assert cs["all_checks_pass"] is True
    for k, v in cs.items():
        if k == "all_checks_pass":
            continue
        if isinstance(v, bool):
            assert v is True, k
        else:
            assert v == 0, k
    # every theorem id present in the index and statements
    for i in range(1, 13):
        tid = f"R18CAB-{i:02d}"
        assert tid in results["theorem_index"]
        assert tid in results["theorem_statements"]
        if tid == "R18CAB-08":
            assert results["theorem_statements"][tid]["status"] in ("proved", "refuted")
        else:
            assert results["theorem_statements"][tid]["status"] == "proved"
        assert results["theorem_statements"][tid]["statement"].strip()
