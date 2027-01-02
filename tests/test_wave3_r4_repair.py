import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "computation_as_spacetime" / "wave3" / "R4_repair"
MOD_PATH = EXP / "r4_repair.py"
RESULTS_PATH = EXP / "results.json"


def load_module():
    spec = importlib.util.spec_from_file_location("r4_repair", MOD_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def load_results():
    return json.loads(RESULTS_PATH.read_text())


# --- independent recomputation of the T8 witness and state-space injectivity ---


def test_t8_printed_erasure_witness_does_not_collapse():
    m = load_module()
    printed_00_11 = m.code_repair(["00", "11"], [frozenset([0])])
    printed_01_10 = m.code_repair(["01", "10"], [frozenset([0])])
    assert printed_00_11["exact_repair_possible_all_masks"] is True
    assert printed_01_10["exact_repair_possible_all_masks"] is True
    corrected = m.code_repair(["00", "10"], [frozenset([0])])
    assert corrected["exact_repair_possible_all_masks"] is False
    coll = corrected["per_mask"]["0"]["collisions"]
    assert coll == [{"record": ["0"], "states": [["0", "0"], ["1", "0"]]}]


def test_repetition_and_parity_repair_radii():
    m = load_module()
    r3 = m.code_repair(["000", "111"], m.all_masks_of_size(3, [0, 1, 2, 3]))
    assert r3["max_uniform_damage_size_exactly_repairable"] == 2
    assert r3["per_mask"]["0,1,2"]["injective"] is False
    r5 = m.code_repair(["00000", "11111"], m.all_masks_of_size(5, [0, 1, 2, 3, 4, 5]))
    assert r5["max_uniform_damage_size_exactly_repairable"] == 4
    par = m.code_repair(["000", "011", "101", "110"], m.all_masks_of_size(3, [0, 1, 2]))
    assert par["max_uniform_damage_size_exactly_repairable"] == 1
    assert par["per_mask"]["0,1"]["injective"] is False


def test_state_space_closure_controls():
    d = load_results()
    assert d["state_space_repair"]["closure_erasure_corrected"]["collapsed_to_single_state"] is True
    assert d["state_space_repair"]["closure_erasure_corrected"]["closure"] == [["0", "0"]]
    c3 = d["state_space_repair"]["closure_repetition_3"]
    assert c3["collapsed_to_single_state"] is False
    assert c3["closure"] == [["0", "0", "0"], ["1", "1", "1"]]
    assert d["state_space_repair"]["t8_witness_audit"]["computed"]["00_delete_bit0_record"] == "0"


# --- replacement lineages and thread graphs ---


def test_relay_chain_threads_and_instantaneous_state_divergence():
    d = load_results()
    la = d["lineage_analyses"]["relay_chain::chain2_rooted"]
    rep = la["replacement"]
    assert rep["n_realizations"] == 15
    assert len(rep["threads"]) == 5
    assert rep["thread_sizes"] == [5, 4, 3, 2, 1]
    assert rep["out_degree_max"] == 4
    assert rep["in_degree_max"] == 4
    assert rep["disagreements"]["same_thread_distinct_support"] == 20
    assert rep["disagreements"]["same_thread_disjoint_interiors"] == 20
    assert rep["threads_equal_overlap_partition"] is False
    # strict forward edges vs literal D4 edges (bidirectional through boundary)
    assert len(rep["replacement_edges"]) == 20
    assert la["replacement_literal"]["n_replacement_edges"] == 40
    assert la["automorphisms"]["automorphism_group_order"] == 1


def test_branch_merge_nonfunctional_and_noninjective():
    d = load_results()
    la = d["lineage_analyses"]["branch_merge::chain2_rooted"]
    rep = la["replacement"]
    assert rep["n_realizations"] == 11
    assert len(rep["threads"]) == 5
    assert rep["thread_sizes"] == [5, 2, 2, 1, 1]
    assert rep["out_degree_max"] == 2
    assert rep["in_degree_max"] == 4
    assert rep["functional_successor"] is False
    assert rep["injective_replacement"] is False
    # the two initial branches are merged into one thread through the common successor f
    big = max(rep["threads"], key=len)
    assert len(big) == 5


def test_fork_overlap_vs_thread():
    d = load_results()
    free = d["lineage_analyses"]["fork_no_successor::chain2_free"]["replacement"]
    assert free["n_realizations"] == 2
    assert len(free["threads"]) == 2
    assert free["disagreements"]["overlap_but_different_thread"] == 1
    rooted = d["lineage_analyses"]["fork_no_successor::chain2_rooted"]["replacement"]
    assert len(rooted["threads"]) == 2
    assert d["lineage_analyses"]["fork_no_successor::chain2_rooted"]["replacement_literal"]["n_threads"] == 1


def test_y_ambiguity_and_merging_sources():
    d = load_results()
    y = d["lineage_analyses"]["y_ambiguous::point_free"]
    assert y["replacement"]["out_degree_max"] == 2
    assert y["automorphisms"]["automorphism_group_order"] == 2
    assert sorted(len(o) for o in y["automorphisms"]["realization_orbits"]) == [1, 2]
    ts = d["lineage_analyses"]["two_sources_one_sink::point_free"]
    assert ts["replacement"]["in_degree_max"] == 2
    assert ts["replacement"]["injective_replacement"] is False
    assert len(ts["replacement"]["threads"]) == 1


def test_two_disjoint_copies_are_same_pattern_different_threads():
    d = load_results()
    la = d["lineage_analyses"]["two_copies::chain2_rooted"]
    rep = la["replacement"]
    assert rep["n_realizations"] == 2
    assert len(rep["threads"]) == 2
    assert rep["disagreements"]["same_pattern_but_different_thread"] == 1
    assert la["automorphisms"]["automorphism_group_order"] == 2
    assert la["automorphisms"]["realization_orbits"] == [[0, 1]]


# --- fabric-level repair: injectivity, closure, impossible and redundant cases ---


def test_redundant_repair_one_arm_vs_two_arm():
    d = load_results()
    one = d["fabric_repair"]["redundant_repair::V_rooted_same_label::one_event"]
    both = d["fabric_repair"]["redundant_repair::V_rooted_same_label::all_nonempty"]
    assert len(d["lineage_analyses"]["redundant_repair::V_rooted_same_label"]["realizations"]) == 4
    assert len(d["lineage_analyses"]["redundant_repair::V_rooted_same_label"]["replacement"]["threads"]) == 2
    assert one["exact_type_repair_identifiable"] is True
    assert both["exact_type_repair_identifiable"] is False
    assert len(both["ambiguous_records"]) == 1
    # both-arm damage leaves the bare boundary, whose record cannot separate L0 from L1
    assert both["ambiguous_records"][0]["occurrences"][0]["damage"] in (["a0", "b0"], ["a1", "b1"])
    # one-arm damage leaves the other arm as a surviving record; exact type repair possible
    r0 = one["per_realization"][0]
    assert all(c["exact_labelled_restoration_exists"] for c in r0["cases"])


def test_repair_reachability_equals_threads_under_single_damage_but_not_catastrophic():
    d = load_results()
    rr = d["repair_reachability"]
    one = rr["redundant_repair::V_rooted_same_label::one_event"]
    both = rr["redundant_repair::V_rooted_same_label::all_nonempty"]
    assert one["reachability"]["components"] == one["threads"] == [[0, 1], [2, 3]]
    assert len(both["reachability"]["components"]) == 1
    assert len(both["threads"]) == 2
    # literal D4 permits boundary-only handover even after a single-arm damage
    assert one["reachability_literal_D4"] == [[0, 1, 2, 3]]


def test_impossible_repair_controls():
    d = load_results()
    term = d["fabric_repair"]["terminal_chain::chain2_rooted::all_nonempty"]
    assert term["per_realization"][0]["cases"][0]["repair_possible"] is False
    assert term["per_realization"][0]["cases"][0]["repair_candidate_count"] == 0
    relay = d["fabric_repair"]["relay_chain::chain2_rooted::all_nonempty"]
    impossible = [r for r in relay["per_realization"]
                  if all(not c["repair_possible"] for c in r["cases"])]
    assert [r["mapping"] for r in impossible] == [{"s": "e4", "t": "e5"}]
    assert len(relay["ambiguous_records"]) == 4
    assert relay["exact_type_repair_identifiable"] is False
    # no case in the relay chain can restore the same labelled type because labels are unique
    assert all(not c["exact_labelled_restoration_exists"]
               for r in relay["per_realization"] for c in r["cases"])


def test_committed_summary_matches_recomputation_of_key_counts():
    m = load_module()
    d = load_results()
    fab = m.build_fabrics()["relay_chain"]
    sch = m.build_schemas()["chain2_rooted"]
    reals = m.enumerate_realizations(fab, sch)
    assert len(reals) == d["summary"]["relay_chain"]["n_realizations"] == 15
    edges = m.replacement_edges(reals, sch, fab, mode="strict_interior")
    assert len(edges) == 20
    comps = m.components(len(reals), edges)
    assert sorted((len(c) for c in comps), reverse=True) == [5, 4, 3, 2, 1]
    # every thread shares one boundary event
    for block in comps:
        bnds = {reals[i].mapping[0] for i in block}
        assert len(bnds) == 1
