import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "computation_as_spacetime" / "wave2" / "L3_objects_gliders"
MOD_PATH = EXP / "l3_objects_gliders.py"
RESULTS_PATH = EXP / "results.json"


def load_module():
    spec = importlib.util.spec_from_file_location("l3_objects_gliders", MOD_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_results():
    return json.loads(RESULTS_PATH.read_text())


def test_rule110_ether_periods():
    m = load_module()
    eth = m.ether_row(m.N)
    rows = m.simulate(eth, 8)
    # F^7(E) = E and F^3(E) = shift_2(E)
    assert rows[7] == eth
    assert rows[3] == [eth[(x - 2) % m.N] for x in range(m.N)]
    # background past-cone patterns: exactly 14 residues
    assert len(m.background_patterns(rows, 2, t_max=8)) == 14


def test_committed_results_exist_and_are_exact():
    d = load_results()
    assert d["rule"]["wolfram_code"] == 110
    assert d["background"]["ether_word"] == "00010011011111"
    c5 = d["criteria_tests"]["C5_background_relative_defect"]
    assert c5["pure_ether"]["ether"]["count"] == 0
    assert c5["a_glider"]["ether"]["count"] == 240
    assert c5["a_glider"]["uniform_0"]["count"] == 5600
    assert c5["a_glider"]["self"]["count"] == 0
    assert c5["collision"]["ether"]["count"] == 476
    assert c5["random"]["ether"]["count"] == 2355
    assert c5["noise"]["ether"]["count"] == 1615


def test_criteria_disagreement_and_ambiguity():
    d = load_results()
    c1 = d["criteria_tests"]["C1_causal_connectedness"]
    assert c1["a_glider_defect_components_depth2"] == 4
    assert c1["a_glider_defect_component_sizes_depth2"] == [216, 11, 8, 5]
    assert c1["a_glider_defect_components_depth3"] == 1
    assert c1["temporal_windows_causally_connected_depth3"] == 507
    assert c1["temporal_windows_nonempty_depth3"] == 741

    c2 = d["criteria_tests"]["C2_automorphism_orbits"]
    assert c2["pure_ether"]["translation_automorphism_count"] == 210
    assert c2["pure_ether"]["orbit_count"] == 14
    assert c2["a_glider"]["translation_automorphism_count"] == 10
    assert c2["a_glider"]["orbit_count"] == 420
    assert c2["random"]["translation_automorphism_count"] == 1
    assert c2["noise"]["translation_automorphism_count"] == 1

    c3 = d["criteria_tests"]["C3_periodic_causal_motif"]
    assert c3["pure_ether"]["periodic_translation_motif"] == [{"p": 1, "q": 10}]
    assert c3["a_glider"]["periodic_translation_motif"] == [{"p": 3, "q": 2}]
    assert c3["a_glider"]["bounded_localized_motif"] is True
    assert c3["random"]["bounded_localized_motif"] is False

    c4 = d["criteria_tests"]["C4_interface_boundary"]
    assert c4["a_glider_defect_boundary_events"] == 300
    assert c4["a_glider_boundary_components"] == 34
    assert c4["a_glider_boundary_connected"] is False


def test_collision_interaction_and_scalar_failure():
    d = load_results()
    inter = d["interaction"]
    assert inter["annihilation_to_background"] is True
    assert inter["defect_free_from_t"] == 58
    assert inter["n_components_at"]["22"] == 4
    assert inter["n_components_at"]["55"] == 2
    assert inter["n_components_at"]["57"] == 2
    assert inter["n_components_at"]["60"] == 0
    assert inter["full_spacetime_defect_components"] == 5
    # noise/random controls do not present a bounded localized periodic motif
    c3 = d["criteria_tests"]["C3_periodic_causal_motif"]
    assert c3["noise"]["bounded_localized_motif"] is False
    assert c3["collision"]["bounded_localized_motif"] is False
    # scalar proxy table present and witnesses nonempty
    table = d["scalar_proxy_failure"]["table"]
    assert table["random"]["defect_fraction"] > table["a_glider"]["defect_fraction"]
    assert table["pure_ether"]["naive_traveling_wave"] != []
    assert table["a_glider"]["naive_traveling_wave"] != []
    assert len(d["scalar_proxy_failure"]["failure_witnesses"]) >= 4
    assert d["ambiguity"]["collision"]["time_local_components_max"] == 4
    assert d["ambiguity"]["collision"]["time_local_components_min"] == 0


def test_recomputation_matches_committed_key_values():
    m = load_module()
    fresh = m.analyze()
    committed = load_results()
    c5 = fresh["criteria_tests"]["C5_background_relative_defect"]
    assert c5 == committed["criteria_tests"]["C5_background_relative_defect"]
    assert fresh["interaction"]["n_components_at"] == committed["interaction"]["n_components_at"]
    assert fresh["interaction"]["defect_free_from_t"] == committed["interaction"]["defect_free_from_t"]
    assert fresh["scenarios"]["a_glider"]["defect_events"] == committed["scenarios"]["a_glider"]["defect_events"]
    assert fresh["scenarios"]["a_glider"]["final_row_sha256"] == committed["scenarios"]["a_glider"]["final_row_sha256"]
    assert fresh["scenarios"]["collision"]["final_row_sha256"] == committed["scenarios"]["collision"]["final_row_sha256"]


def test_readme_and_note_c5_counts_match_results():
    d = load_results()
    ag = d["criteria_tests"]["C5_background_relative_defect"]["a_glider"]
    readme = (EXP / "README.md").read_text(encoding="utf-8")
    note = (
        ROOT
        / "notes"
        / "computation_as_spacetime"
        / "wave2"
        / "L3_objects_gliders.md"
    ).read_text(encoding="utf-8")
    for text in (readme, note):
        assert f"{ag['uniform_0']['count']} (every event)" in text
        assert str(ag["uniform_1"]["count"]) in text
