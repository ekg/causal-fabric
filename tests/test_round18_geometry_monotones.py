"""Tests for Round-18 lane `geometry_monotones`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

from experiments.round18_geometry_monotones import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_geometry_monotones"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())

CHECK_NAMES = [
    "sources_and_status",
    "slice_algebra_catalog",
    "bipartite_blindness",
    "polynomial_identities",
    "tensor_power_theorem",
    "gl_failure_and_type_nogo",
    "candidate_monotone_axioms",
    "separation_and_nogo_ledger",
    "open_ledger_and_negative_findings",
]


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round18_geometry_monotones"
    assert RESULTS["owner"] == "round18-geometry-monotones"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18GEOM-"
    assert RESULTS["command"] == "python3 -m experiments.round18_geometry_monotones.run_all"
    assert RESULTS["test_command"] == (
        "python3 -m pytest -q tests/test_round18_geometry_monotones.py")
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 9
    assert MANIFEST["claim_count"] == 12
    assert MANIFEST["prefix"] == "R18GEOM-"
    assert MANIFEST["round"] == 18
    assert "R18GEOM-" in MANIFEST["notes"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 12
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == f"{int(r[0]):02d}"
        assert r[7] == "round18-geometry-monotones"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "open", "conjectural",
                        "refuted"}
        assert all(cell.strip() for cell in r)
    assert [r[0] for r in rows[1:]] == [f"{i:02d}" for i in range(1, 13)]


def test_hygiene_no_float_no_rng_no_sibling_import():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round18_geometry_monotones/core.py",
                "experiments/round18_geometry_monotones/sections.py",
                "experiments/round18_geometry_monotones/run_all.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
        assert "** 0.5" not in text
    for rel in ["experiments/round18_geometry_monotones/core.py",
                "experiments/round18_geometry_monotones/sections.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
        assert "import experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_checks_and_summary():
    assert RESULTS["summary"]["check_count"] == 9
    assert RESULTS["summary"]["check_failures"] == 0
    assert RESULTS["summary"]["failed_checks"] == []
    assert RESULTS["summary"]["ok"] is True
    names = [c["name"] for c in RESULTS["checks"]]
    assert names == CHECK_NAMES
    for c in RESULTS["checks"]:
        assert c["ok"] is True, c["name"]
    caps = RESULTS["parameters"]["caps"]
    assert caps["catalogue_four_party_tensors"] == 7
    assert caps["s4_witness_tuple_cap"] == 4096
    assert RESULTS["parameters"]["no_floating_point"] is True
    assert RESULTS["parameters"]["no_sibling_imports"] is True


def test_results_content_spot_checks():
    by_name = {c["name"]: c["data"] for c in RESULTS["checks"]}

    cat = by_name["slice_algebra_catalog"]["four_party_primary_scheme"]
    assert cat["T_trivial"]["dim_algebra"] == 4 and cat["T_trivial"]["center_dim"] == 4
    assert cat["T_trivial"]["pi_degree"] == 1 and cat["T_trivial"]["block_degrees"] == [1, 1, 1, 1]
    assert cat["T_pauli"]["dim_algebra"] == 16 and cat["T_pauli"]["center_dim"] == 1
    assert cat["T_pauli"]["pi_degree"] == 4 and cat["T_pauli"]["block_degrees"] == [4]
    assert cat["T_pauli"]["commutator_dim"] == 15 and cat["T_pauli"]["generation_degree"] == 2
    assert cat["OA_plus"]["dim_algebra"] == 16 and cat["OA_minus"]["dim_algebra"] == 16
    assert cat["OA_minus"]["generation_degree"] == 1
    assert cat["OA_minus"]["exact_word_span_dims_m1_to_m3"] == [16, 16, 16]
    assert cat["K4"]["dim_algebra"] == 16 and cat["K4"]["generation_degree"] == 2
    assert cat["<4>_4"]["dim_algebra"] == 4 and cat["<4>_4"]["generation_degree"] == 1
    three = by_name["slice_algebra_catalog"]["three_party"]
    assert three["MM2(0,2|1)"]["dim_algebra"] == 4 and three["MM2(0,2|1)"]["pi_degree"] == 2
    assert three["MM2(0,1|2)"]["dim_algebra"] == 16
    assert three["T_x(0,1|2)"]["semisimple"] is False
    assert three["T_x(0,1|2)"]["trace_form_rank"] == 1
    assert three["T_x(0,1|2)"]["double_commutant_dim"] == 4
    norm = by_name["slice_algebra_catalog"]["unit_normalization_local_dim_4"]
    assert [(r["r"], r["dim_algebra"], r["center_dim"]) for r in norm] == [
        (1, 1, 1), (2, 2, 2), (3, 3, 3)]
    full12 = by_name["slice_algebra_catalog"]["slicing_all_12_ordered_row_col"]
    assert full12["T_trivial"]["(0,1)"]["dim_algebra"] == 4
    assert full12["T_trivial"]["(2,3)"]["dim_algebra"] == 4
    assert full12["T_pauli"]["(0,1)"]["dim_algebra"] == 16
    assert full12["T_pauli"]["(2,3)"]["dim_algebra"] == 4

    bb = by_name["bipartite_blindness"]
    assert bb["isospectral_group"] == ["T_alt", "T_pauli", "T_trivial"]
    assert bb["profiles"]["OA_plus"]["ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert bb["profiles"]["OA_minus"]["ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert bb["profiles"]["T_pauli"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert bb["profiles"]["K4"]["ranks"] == [4, 4, 16, 4, 4, 4, 4]
    assert bb["profiles"]["K4"]["charpolys"] != bb["profiles"]["T_trivial"]["charpolys"]
    assert bb["pt_gram_rank_leg0"]["OA_minus"] == 16
    assert bb["pt_gram_rank_leg0"]["T_pauli"] == 16

    poly = by_name["polynomial_identities"]
    assert poly["T_trivial_s2"]["identity_holds"] is True
    assert poly["T_trivial_s2"]["checked"] == 16
    assert poly["T_trivial_s4"]["identity_holds"] is True
    assert poly["T_trivial_s4"]["checked"] == 256
    assert poly["MM2_0_2_M2_s2"]["identity_holds"] is False
    assert poly["MM2_0_2_M2_s4"]["identity_holds"] is True
    assert poly["MM2_0_2_M2_s4"]["checked"] == 256
    assert poly["T_pauli_s4_M4_witness"]["found"] is True
    assert poly["T_pauli_s4_M4_witness"]["tuple_names"] == ["E01", "E12", "E23", "E30"]
    assert poly["T_pauli_s4_M4_witness"]["s4_diagonal"] == ["1", "-1", "1", "-1"]
    assert all(poly["T_pauli_witness_units_in_algebra"].values())
    assert poly["double_commutant_instances"]["<2>_4"]["double_commutant_dim"] == 3

    tp = by_name["tensor_power_theorem"]
    assert tp["lemma_hypotheses"]["T_pauli"]["m_star"] == 2
    assert tp["lemma_hypotheses"]["OA_minus"]["m_star"] == 1
    assert tp["direct_n2"]["T_trivial_x2"]["dim_algebra"] == 16
    assert tp["direct_n2"]["T_trivial_x2"]["center_dim"] == 16
    assert tp["direct_n2"]["<4>_4_x2_equals_<16>_4"] is True
    assert tp["direct_n2"]["T_pauli_x2_slice_span_dim"] == 16
    assert tp["all_n_invariants"]["T_pauli"]["log2_dim_algebra_per_copy"] == 4
    assert tp["all_n_invariants"]["T_trivial"]["log2_dim_algebra_per_copy"] == 2

    gl = by_name["gl_failure_and_type_nogo"]
    assert gl["invertible_local_maps"]["U1"]["det"] == "-13"
    assert gl["invertible_local_maps"]["U2"]["det"] == "1"
    assert gl["action_table"]["<4>_4"]["id"]["dim_algebra"] == 4
    assert gl["action_table"]["<4>_4"]["U2_all"]["dim_algebra"] == 16
    assert gl["action_table"]["T_trivial"]["id"]["pt_rank_leg0"] == 4
    assert gl["action_table"]["T_trivial"]["U2_all"]["pt_rank_leg0"] == 16
    assert gl["type_classes"]["C4_type"] == ["<4>_4", "T_alt", "T_trivial"]
    assert gl["type_classes"]["M4_type"] == ["K4", "OA_minus", "OA_plus", "T_pauli"]
    assert gl["U2_image_of_unit4_type"]["dim_algebra"] == 16

    cand = by_name["candidate_monotone_axioms"]
    assert cand["multiplicativity_witness"]["dim_algebra_A0"] == 1
    assert cand["multiplicativity_witness"]["dim_algebra_B0"] == 2
    assert cand["multiplicativity_witness"]["dim_algebra_product"] == 1
    assert cand["multiplicativity_witness"]["dimA_multiplicativity_fails"] is True
    assert cand["multiplicativity_witness"]["dimZ_multiplicativity_fails"] is True
    assert cand["monotonicity_witness"]["dim_algebra_T"] == 3
    assert cand["monotonicity_witness"]["dim_algebra_S"] == 4
    assert cand["monotonicity_witness"]["restriction_reproduced_exactly"] is True
    assert cand["additivity_certificates"]["dim_algebra_u2_u3_u5"] == [2, 3, 5]
    assert cand["additivity_certificates"]["MM2_plus_MM2_pi"] == 2
    assert cand["commutator_multiplicativity_witness"]["product_commutator"] == 30
    assert cand["nu_additivity_witness"]["nu_additivity_fails"] is True
    assert cand["center_monotonicity_tiny_scan"]["violations"] > 0
    assert cand["candidates"]["dim_span_cut_rank"]["spectral_point"] is True
    assert cand["candidates"]["dim_algebra"]["spectral_point"] is False
    assert cand["pt_rank_on_units"] == {"1": 1, "2": 2, "3": 3, "4": 4}

    sep = by_name["separation_and_nogo_ledger"]
    assert len(sep["no_go_ledger"]) == 6
    assert "T_trivial__T_pauli" in sep["separated_by_slice_algebra"]
    assert "OA_plus__OA_minus" not in sep["separated_by_slice_algebra"]
    assert "T_pauli__OA_minus" in sep["separated_by_slice_algebra"]
    assert "T_trivial__T_pauli" in sep["separated_by_gl_invariants"]
    assert "T_trivial__T_alt" in sep["isospectral_pairs_blind_by_computed_gl_invariants"]
    assert sep["catalogue_summary"]["T_pauli"]["stabilizer_derived_dim"] == 3
    assert sep["catalogue_summary"]["T_trivial"]["stabilizer_derived_dim"] == 0
    assert sep["catalogue_summary"]["OA_minus"]["stabilizer_dim"] == 3

    led = by_name["open_ledger_and_negative_findings"]
    assert len(led["ledger"]) == 6
    assert all(item["status"] == "open" for item in led["ledger"])
    assert len(led["negative_findings"]) >= 6


def test_core_exact_helpers():
    assert core.block_degrees(16, 1) == [4]
    assert core.block_degrees(8, 2) == [2, 2]
    assert core.block_degrees(4, 4) == [1, 1, 1, 1]
    assert core.block_degrees(9, 2) is None
    assert core.charpoly([[F(2), F(0)], [F(0), F(3)]]) == [F(1), F(-5), F(6)]
    assert [str(x) for x in core.charpoly([[F(1), F(1)], [F(0), F(1)]])] == ["1", "-2", "1"]


def test_independent_recomputation_slice_algebra():
    gens, d = core.primary_slices(core.tensor_T_trivial())
    A = core.SliceAlgebra(gens, d)
    assert A.dim == 4 and A.center_dim() == 4 and A.commutator_dim() == 0
    assert A.semisimple() is True and A.pi_degree() == 1
    assert A.contains_identity() is True and A.double_commutant_dim() == 4
    gens_p, d_p = core.primary_slices(core.tensor_T_pauli())
    Ap = core.SliceAlgebra(gens_p, d_p)
    assert Ap.dim == 16 and Ap.center_dim() == 1 and Ap.commutator_dim() == 15
    assert Ap.semisimple() is True and Ap.pi_degree() == 4
    assert Ap.commutant_dim() == 1 and Ap.double_commutant_dim() == 16
    assert core.exact_word_spans(gens_p, d_p, 3) == [4, 16, 16]
    # OA_minus needs degree 3
    gens_o, d_o = core.primary_slices(core.tensor_OA(minus=True))
    assert core.exact_word_spans(gens_o, d_o, 3) == [16, 16, 16]
    assert core.SliceAlgebra(gens_o, d_o).dim == 16
    # MM2 slicing (0,2|1) is M_2
    gens_m, d_m, _e = core.slice_matrices(core.tensor_MM2(), 0, 2, (1,))
    Am = core.SliceAlgebra(gens_m, d_m)
    assert Am.dim == 4 and Am.center_dim() == 1 and Am.pi_degree() == 2
    # T_x nonsemisimple
    gens_tx, d_tx = core.primary_slices(core.tensor_Tx())
    Ax = core.SliceAlgebra(gens_tx, d_tx)
    assert Ax.dim == 2 and Ax.semisimple() is False
    assert Ax.trace_form_rank() == 1 and Ax.center_dim() == 0
    assert Ax.commutant_dim() == 1 and Ax.double_commutant_dim() == 4


def test_independent_recomputation_identities_and_gl():
    gens, d = core.primary_slices(core.tensor_T_trivial())
    r2 = core.standard_identity_holds(gens, d, 2)
    assert r2["identity_holds"] is True and r2["checked"] == 16 and r2["complete_scan"]
    gens_m, d_m, _e = core.slice_matrices(core.tensor_MM2(), 0, 2, (1,))
    r4 = core.standard_identity_holds(gens_m, d_m, 4)
    assert r4["identity_holds"] is True and r4["checked"] == 256 and r4["complete_scan"]
    r2m = core.standard_identity_holds(gens_m, d_m, 2)
    assert r2m["identity_holds"] is False
    w = core.s4_nonzero_witness_M4(cap=512)
    assert w["found"] is True and w["tuple_names"] == ["E01", "E12", "E23", "E30"]
    assert w["s4_diagonal"] == ["1", "-1", "1", "-1"]
    # GL non-invariance of dim A and PT rank on explicit invertible maps
    U2 = [[F(1), F(0), F(0), F(0)], [F(1), F(1), F(0), F(0)],
          [F(0), F(1), F(1), F(0)], [F(0), F(0), F(1), F(1)]]
    assert core.det_fraction(U2) == F(1)
    u4 = core.tensor_unit(4, 4, 4)
    gens_u, d_u = core.primary_slices(u4)
    assert core.SliceAlgebra(gens_u, d_u).dim == 4
    S = core.gl_act(u4, [U2, U2, U2, U2])
    gens_s, d_s = core.primary_slices(S)
    assert core.SliceAlgebra(gens_s, d_s).dim == 16
    T_t = core.tensor_T_trivial()
    assert core.pt_gram_rank_4(T_t, 0) == 4
    T_t2 = core.gl_act(T_t, [U2, U2, U2, U2])
    assert core.pt_gram_rank_4(T_t2, 0) == 16
    # unit normalization
    for r in (1, 2, 3):
        g, dd = core.primary_slices(core.tensor_unit(r, 4, 4))
        assert core.SliceAlgebra(g, dd).dim == r


def test_independent_recomputation_witnesses_and_blindness():
    # multiplicativity witness
    A0, B0 = core.tensor_mult_witnesses()
    gA, dA = core.primary_slices(A0)
    gB, dB = core.primary_slices(B0)
    P = core.kron(A0, B0)
    gP, dP = core.primary_slices(P)
    d_alg = [core.SliceAlgebra(gA, dA).dim, core.SliceAlgebra(gB, dB).dim,
             core.SliceAlgebra(gP, dP).dim]
    assert d_alg == [1, 2, 1]
    # monotonicity witness
    T, S, maps = core.tensor_monotone_witness()
    assert core.gl_act(T, maps)[1] == S[1]
    gT, dT = core.primary_slices(T)
    gS, dS = core.primary_slices(S)
    assert core.SliceAlgebra(gT, dT).dim == 3
    assert core.SliceAlgebra(gS, dS).dim == 4
    assert core.SliceAlgebra(gT, dT).commutator_dim() == 1
    assert core.SliceAlgebra(gS, dS).commutator_dim() == 3
    # bipartite blindness: identical charpolys on all seven masks
    Tp = core.tensor_T_pauli()
    cp_t = [c["charpoly"] for c in core.cut_profile_4(core.tensor_T_trivial())]
    cp_p = [c["charpoly"] for c in core.cut_profile_4(Tp)]
    assert cp_t == cp_p
    ranks = [c["rank"] for c in core.cut_profile_4(Tp)]
    assert ranks == [4, 4, 16, 4, 16, 4, 4]
    # stabilizer derived dimensions separate T_pauli from T_trivial
    st_t = core.stabilizer_invariants_4(core.tensor_T_trivial())
    st_p = core.stabilizer_invariants_4(Tp)
    assert st_t["dim"] == 9 and st_p["dim"] == 9
    assert st_t["derived_dim"] == 0 and st_p["derived_dim"] == 3
    # <4>_4 tensor square equals <16>_4 on the support
    u4sq = core.kron(core.tensor_unit(4, 4, 4), core.tensor_unit(4, 4, 4))
    assert u4sq[1] == core.tensor_unit(16, 4, 16)[1]
    assert run_all.PREFIX == "R18GEOM-"
    assert run_all.LANE == "round18_geometry_monotones"
    assert run_all.claim_count() == 12
