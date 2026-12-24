"""Lane-local tests for Round-18 lane ``round18_heterodox5``.

Run only this file:
    python3 -m pytest -q tests/test_round18_heterodox5.py
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

from experiments.round18_heterodox5 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_heterodox5"
RESULTS = LANE_DIR / "data" / "results.json"
MANIFEST = LANE_DIR / "manifest.json"
CLAIMS = LANE_DIR / "claims.tsv"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_results():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def load_manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def _has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_committed_results_and_manifest():
    res = load_results()
    man = load_manifest()
    assert res["lane"] == sections.LANE == "round18_heterodox5"
    assert res["owner"] == sections.OWNER == "round18-heterodox5"
    assert res["prefix"] == sections.PREFIX == "R18HET5-"
    assert res["round"] == 18
    assert res["audited_base"] == sections.AUDITED_BASE == "d82f2b9"
    assert man["results_sha256"] == sha256_file(RESULTS)
    assert man["results_bytes"] == len(RESULTS.read_bytes())
    assert man["check_count"] == res["check_count"] == 16
    assert man["failed_checks"] == res["failed_checks"] == []
    assert all(c["ok"] for c in res["checks"])
    assert len(res["checks"]) == 16
    assert not _has_float(res)
    assert "Fraction(" not in RESULTS.read_text(encoding="utf-8")


def test_manifest_owned_sources_and_target_hashes():
    man = load_manifest()
    for rel in run_all.OWNED_SOURCES:
        p = ROOT / rel
        assert p.exists(), rel
        assert man["owned_source_sha256"][rel] == sha256_file(p), rel
    assert man["claim_count"] == 17
    assert man["audited_target_count"] == len(man["audited_target_sha256"])
    for rel in (
        "ROUND18_BRIEF.md",
        "claims.tsv",
        "report_round18.md",
        "manuscript_round18.md",
        "GOAL_SPEC.md",
        "STATUS.md",
        "experiments/round18_coherent_n6/data/results.json",
        "experiments/round18_moment_asymptotic/claims.tsv",
        "experiments/round18_source_novelty/manifest.json",
        "experiments/round18_manuscript_audit/data/results.json",
        "experiments/round18_spectral_exotic2/core.py",
        "experiments/round18_ca_general/notes.md",
        "experiments/round18_spectral_monotones2/claims.tsv",
        "experiments/round18_mm_rank_sandwich/data/results.json",
        "experiments/round18_mm_decouple/notes.md",
        "experiments/round18_coherent_n2_exact/claims.tsv",
        "experiments/round18_coherent_group_algebra/data/results.json",
    ):
        assert rel in man["audited_target_sha256"], rel


def test_claims_schema_and_statuses():
    with CLAIMS.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    header = rows[0]
    assert header == [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    data = rows[1:]
    assert len(data) == 17
    allowed = {"proved", "independently reproduced", "conjectural",
               "refuted", "open"}
    ids = []
    for row in data:
        assert len(row) == 9
        assert row[0].startswith("R18HET5-")
        ids.append(row[0])
        assert row[2] in allowed, row[2]
        assert row[7] == "round18-heterodox5"
        assert row[8] == "18"
        assert all(cell.strip() for cell in row)
    assert ids == ["R18HET5-%02d" % i for i in range(1, 18)]


def test_static_hygiene_of_lane_modules():
    forbidden = {"numpy", "scipy", "random", "time", "datetime", "sympy"}
    for rel in (
        "experiments/round18_heterodox5/__init__.py",
        "experiments/round18_heterodox5/core.py",
        "experiments/round18_heterodox5/sections.py",
        "experiments/round18_heterodox5/run_all.py",
        "tests/test_round18_heterodox5.py",
    ):
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        imports = []
        full_imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    full_imports.append(alias.name)
                    imports.append(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    full_imports.append(node.module)
                    imports.append(node.module.split(".")[0])
            elif isinstance(node, ast.Constant):
                assert not isinstance(node.value, (float, complex)), rel
        assert not (set(imports) & forbidden), rel
        assert not [m for m in full_imports
                    if m.startswith("experiments.")
                    and not m.startswith("experiments.round18_heterodox5")], rel


def test_manifest_and_root_integrity_check():
    r = core.check_manifests_and_root()
    assert r["ok"], r["problems"][:3]
    assert r["lane_count"] == 39
    assert r["root_claim_total"] == 4557
    assert r["root_round18_claims"] == 547
    assert r["duplicate_root_ids"] == 0
    assert all(v["all_ids_present_in_root"] for v in r["new_lane_prefix_checks"].values())
    assert all(v["sequential"] for v in r["new_lane_prefix_checks"].values())


def test_crossing_sylvester_and_target_obstructions():
    r = core.check_crossing_sylvester()
    assert r["ok"], r["problems"]
    assert [x["r_max"] for x in r["rmax_table"]] == [3, 11, 45, 181, 724, 2896, 11585, 46341]
    assert [x["target"] for x in r["target_table"]] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    assert r["n1_profiles"]["T_trivial"]["profile"] == [4, 4, 16, 4, 16, 4, 4]
    assert r["n1_profiles"]["T_pauli"]["profile"] == [4, 4, 16, 4, 16, 4, 4]
    assert r["obstruction_inequalities"]["n2"]["left"] == 231
    assert r["obstruction_inequalities"]["n3"]["left"] == 4005
    rows = r["verdict_table"]
    assert [x["trivial_status"] for x in rows[:3]] == ["obstructed"] * 3
    assert [x["pauli_status"] for x in rows[:5]] == ["obstructed"] * 5
    assert [x["less"] for x in r["n_over_2_vs_target"]] == [True] * 6 + [False, False]


def test_cga1_certificates():
    r = core.check_cga1_theorem()
    assert r["ok"], r["problems"]
    assert r["fourier_n1"]["trivial_support"] == 16
    assert r["fourier_n1"]["pauli_support"] == 64
    assert r["fourier_n1"]["pauli_coeffs"] == {8: 48, -8: 16}
    assert r["pauli_algebra"]["product_bad"] == 0
    assert r["pauli_algebra"]["cocycle_bad"] == 0
    assert r["structure_tensors"]["S_pauli_swapped_equals_4M2"]
    assert r["support_lemma_grid"]["min_support"] == 2
    assert r["minor_identity"]["failures"] == 0
    assert all(x["leq_D_minus_1"] for x in r["cga1_arithmetic"])


def test_moment_asymptotic_exact():
    r = core.check_moment_asymptotic()
    assert r["ok"], r["problems"]
    assert r["entropy_grid"]["over_3h23"] == 0
    assert r["entropy_grid"]["max_equals_3h23"]
    assert r["entropy_grid"]["max_point"] == [8, 8, 8]
    assert r["nonadditivity"]["strict_27_lt_32"]
    assert r["p4"]["total"] == "1"
    assert r["cocycle_census"]["cocycles"] == 16
    assert r["cocycle_census"]["coboundaries"] == 2
    assert r["cocycle_census"]["bicharacter_counts"] == {1: 8, -1: 8}


def test_mm_rank_sandwich_exact():
    r = core.check_mm_rank_sandwich()
    assert r["ok"], r["problems"]
    assert r["strassen"]["equals_M2_coefficientwise"]
    assert r["M2_tensor_M2_equals_M4"]["kron_equal"]
    assert [x["size"] for x in r["coordinate_matchings"]] == [1, 2, 6, 9, 12, 15]
    assert all(x["ok"] for x in r["coordinate_matchings"])
    assert r["rectangular_table"]["open_count"] == 3
    assert sorted(tuple(sorted(x)) for x in r["rectangular_table"]["open_dims"]) == [(3, 4, 4)] * 3
    assert r["T_G3"]["lower_4_4_contraction_ok"]
    assert r["T_G3"]["crossing_permutation_ok"]
    assert r["T_G3"]["Q_window"] == [4, 7]


def test_spectral_monotones_exact():
    r = core.check_spectral_monotones()
    assert r["ok"], r["problems"]
    assert r["rank_vector_no_go"]["det"] == -5
    assert r["support_only_no_go"]["R_full_support"] == 8
    assert r["support_only_no_go"]["T_image_full_support"] == 8
    assert r["minrank_refutations"]["Td"] == 1
    assert r["minrank_refutations"]["Tx"] == 2
    assert r["T_sk_S_prime"]["profiles_equal"]
    assert r["T_sk_S_prime"]["maxrank_T_sk"] == 2
    assert r["T_sk_S_prime"]["maxrank_S_prime"] == 3
    assert r["T_sk_S_prime"]["skew_blowup_rank6"] == 6


def test_spectral_exotic_no_gos_and_sibling_bug():
    r = core.check_spectral_exotic()
    assert r["ok"], r["problems"]
    assert r["commutator_non_GL_witness"]["unit2"] == 0
    assert r["commutator_non_GL_witness"]["filtered"] == 1
    assert r["koszul_ranks"]["M2"] == {"0": 4, "1": 16, "2": 16, "3": 4}
    assert r["koszul_ranks"]["Delta_4"] == {"0": 4, "1": 12, "2": 12, "3": 4}
    assert r["koszul_ranks"]["T_sk"] == {"0": 3, "1": 9, "2": 3}
    assert r["koszul_ranks"]["S_prime"] == {"0": 3, "1": 8, "2": 3}
    assert r["K1_axiom_failures"]["W3_plus_Tx"] == 12
    bug = r["K1_axiom_failures"]["sibling_kron_bug"]
    assert bug["reported_K1_W3xW3"] == 6
    assert bug["proper_K1_W3xW3"] == 12
    assert bug["proper_WT_profile"] == [2, 4, 4]
    assert bug["proper_phi_K_equals_product"]
    assert bug["K1_multiplicativity_still_fails"]
    assert r["rank_product_nonadditivity"]["square_sum"] == 108
    assert r["matroid"]["basis_count_before"] == 2
    assert r["matroid"]["basis_count_after_shear"] == 5


def test_ca_general_selected_certificates():
    # small n tables and Rule-150 rows; avoids full n<=14 census in tests
    for n in (4, 5, 7, 8, 11, 13, 16, 20, 32):
        P, Q, k, D = core.rule150_masks(n)
        assert core.cyclic_mul(P, Q, n) == 1
        assert D == Q
        assert len(core.cyclic_support(P, n)) == 3
        assert len(core.cyclic_support(Q, n)) == 2 * k + 1
        assert core.rho_circ(P, n) == 1
        assert core.rho_circ(Q, n) == k
        assert core.rho_span(P, n) == 1
        assert core.rho_span(Q, n) == k
    # non-subadditivity witnesses
    assert core.cyclic_mul(2, 25, 7) == 50
    assert core.rho_circ(2, 7) + core.rho_circ(25, 7) < core.rho_circ(50, 7)
    assert core.cyclic_mul(7, 37, 8) == 251
    assert core.rho_span(7, 8) + core.rho_span(37, 8) < core.rho_span(251, 8)
    # n=11 radius-one BFS witness p=7 vs tau=1754 depth 2 vs 31
    n = 11
    units = core.units_cyclic(n)
    P = 1 ^ (1 << 1) ^ (1 << (n - 1))
    gens = [1, 1 << 1, 1 << (n - 1), P]
    depth = {1: 0}
    frontier = [1]
    while frontier:
        nxt = []
        for x in frontier:
            for g in gens:
                y = core.cyclic_mul(x, g, n)
                if y not in depth:
                    depth[y] = depth[x] + 1
                    nxt.append(y)
        frontier = nxt
    assert core.tau_cyclic(7, n) == 1754
    assert depth[7] == 2
    assert depth[1754] == 31
    assert len(units) == 1023


def test_mm_decouple_alt3_and_profiles():
    r = core.check_mm_decouple()
    assert r["ok"], r["problems"]
    for group in ("V4", "V4_pauli", "S3", "D4", "Q8", "Z3", "Z4", "Z2^3", "Z2^3_pauli"):
        prof = r["group_profiles"][group]
        assert prof["ranks"] == [prof["d"]] * 3
        assert prof["flat_grams_scalar_I"]
    alt = r["alt3"]["Alt3"]
    assert alt["profile"]["ranks"] == [3, 3, 3]
    assert alt["slice_skew"]
    assert alt["maxrank"] == 2
    assert not alt["rank_one_element"]
    assert alt["monomial_box_best"] == 2
    assert alt["maximizers"] == 6
    assert alt["five_term_matches"]
    assert alt["Q_exact_2"]


def test_coherent_n2_exact_boxes_and_tables():
    r = core.check_coherent_n2_exact()
    assert r["ok"], r["problems"]
    assert r["targets"] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    assert r["c_squared_bracket"]["c2_gt_12"]
    assert r["c_squared_bracket"]["c2_lt_13"]
    assert r["boxes"]["n1_trivial"]["r"] == 2
    assert r["boxes"]["n2_trivial"]["r"] == 6
    assert r["boxes"]["n2_pauli"]["r"] == 6
    assert r["box2_n2"]["r"] == 6
    assert r["trivial_flattening"]["1"]["crossing_rank_N2"]
    assert r["trivial_flattening"]["2"]["crossing_rank_N2"]
    assert r["N8_saturation_ok"]
    assert [x["obstructed_in_family"] for x in r["diagonal_slice_table"]] == [True] * 6 + [False, False]


def test_sources_and_docs_findings():
    src = core.check_sources_and_novelty()
    assert src["ok"], src["problems"]
    assert src["kleinberg"]["all_ok"]
    assert src["clvw_m2_box"]["boxes_checked"] == 64
    assert src["clvw_m2_box"]["max_matching"] == 2
    docs = core.check_manuscript_docs()
    assert docs["ok"]
    assert docs["actual_counts"]["round18_lane_dirs"] == 39
    assert docs["actual_counts"]["root_claims_total"] == 4557
    assert docs["actual_counts"]["root_round18_claims"] == 547
    assert docs["stale_flags"]["goal_spec_27_lanes"]
    assert docs["stale_flags"]["report_27_lanes"]
    assert docs["stale_flags"]["manuscript_trivial_target_open"]
    assert docs["bibliography"]["ref25_has_christandl_correct"]
    assert docs["bibliography"]["manuscript_audit_christandl_not_author_claim"]
    claim = core.check_claim_supersession()
    assert claim["ok"]
    ids = {x["id"] for x in claim["stale_claims"]}
    assert {"R18CN2E-08", "R18CTN2-07"}.issubset(ids)
    assert claim["R18CN6_statuses_ok"]
    assert claim["historical_negatives_preserved"]


def test_verdict_ledger_and_discrepancy_register():
    r = core.check_verdict_ledger()
    assert r["ok"]
    assert len(r["verdicts"]) == 26
    assert r["verdict_counts"]["confirmed"] >= 10
    assert r["verdict_counts"]["refuted"] >= 1
    assert r["verdict_counts"]["open"] >= 1
    ids = sorted(d["id"] for d in r["discrepancy_register"])
    assert ids == ["D%02d" % i for i in range(1, 16)]
    assert r["discrepancy_counts"]["total"] == 15
    assert r["discrepancy_counts"]["high"] == 1
    assert r["residual_risks"] if "residual_risks" in r else r["open_risks"]
    assert len(r["open_ledger"]) >= 5
