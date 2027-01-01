"""Pytest checks for the B2 necessary-geometry exact probe."""
from __future__ import annotations

import b2_core


def analysis(name: str):
    return b2_core.world_analysis(name)


def test_known_structural_metrics():
    path = analysis("path8")
    assert path["diameter"] == 7
    assert path["vertex_connectivity"] == 1
    assert path["balanced_boundaries"]["min_vertex_boundary"] == 1
    assert path["balanced_boundaries"]["min_edge_boundary"] == 1

    cycle = analysis("cycle8")
    assert cycle["diameter"] == 4
    assert cycle["vertex_connectivity"] == 2
    assert cycle["balanced_boundaries"]["min_vertex_boundary"] == 2

    star = analysis("star8")
    assert star["diameter"] == 2
    assert star["vertex_connectivity"] == 1
    assert star["balanced_boundaries"]["min_vertex_boundary"] == 1
    assert star["balanced_boundaries"]["min_edge_boundary"] == 4

    complete = analysis("complete8")
    assert complete["diameter"] == 1
    assert complete["vertex_connectivity"] == 7
    assert complete["balanced_boundaries"]["min_vertex_boundary"] == 4
    assert complete["balanced_boundaries"]["min_edge_boundary"] == 16


def test_menger_all_nonadjacent_pairs():
    for name in b2_core.WORLD_NAMES:
        w = analysis(name)
        assert w["menger"]["all_menger_equal"], name
        for p in w["menger"]["nonadjacent_pairs"]:
            assert p["separator"] == p["disjoint_paths"], (name, p)
        seps = [p["separator"] for p in w["menger"]["nonadjacent_pairs"]]
        if seps:
            assert min(seps) == w["menger"]["min_separator_over_nonadjacent_pairs"]


def test_degree_diameter_connectivity_counterexamples():
    star = analysis("star8")
    wagner = analysis("wagner_M8")
    cube = analysis("cube_Q3")
    complete = analysis("complete8")
    # Same diameter, different redundancy.
    assert star["diameter"] == wagner["diameter"] == 2
    assert star["vertex_connectivity"] == 1
    assert wagner["vertex_connectivity"] == 3
    # Same degree sequence and connectivity, different diameter.
    assert cube["degree_sequence"] == wagner["degree_sequence"]
    assert cube["vertex_connectivity"] == wagner["vertex_connectivity"] == 3
    assert cube["diameter"] == 3 and wagner["diameter"] == 2
    # Extreme diameter/connectivity pair.
    assert complete["diameter"] == 1 and complete["vertex_connectivity"] == 7


def test_horizon_equals_shortest_path_distance_and_moore_bound():
    for name in b2_core.WORLD_NAMES:
        w = analysis(name)
        assert w["horizon"]["all_pairs_equal_shortest_path_distance"], name
        assert w["horizon"]["equals_diameter"], name
        assert w["moore_holds"], name
        assert w["n"] <= w["moore_bound"]


def test_writable_damage_is_topology_invariant_in_base_family():
    for name in b2_core.WORLD_NAMES:
        nd = analysis(name)["nucleus_writable_damage"]
        assert nd["min_unrecoverable_damage_size"] == 3, name
        assert nd["every_recoverable_cost_equals_damage_size"], name
        assert nd["unrecoverable_exactly_scaffold_supersets"], name
        # size 3: exactly the all-three-scaffold set is unrecoverable
        s3 = nd["by_damage_size"]["3"]
        assert s3["total"] == 10 and s3["unrecoverable"] == 1
        # size 5: all organized sites damaged is unrecoverable
        s5 = nd["by_damage_size"]["5"]
        assert s5["total"] == 1 and s5["unrecoverable"] == 1


def test_ordered_vs_low_diameter_do_not_order_by_one_scalar():
    cycle = analysis("cycle8")
    grid = analysis("grid2x4")
    # Same diameter and vertex connectivity, different degree structure.
    assert cycle["diameter"] == grid["diameter"] == 4
    assert cycle["vertex_connectivity"] == grid["vertex_connectivity"] == 2
    assert cycle["degree_sequence"] != grid["degree_sequence"]
    # Star has the smallest boundary but also smallest connectivity; complete
    # has largest connectivity and largest balanced boundary.
    star = analysis("star8")
    complete = analysis("complete8")
    assert star["balanced_boundaries"]["min_vertex_boundary"] == 1
    assert complete["balanced_boundaries"]["min_edge_boundary"] == 16
    assert star["vertex_connectivity"] == 1
    assert complete["vertex_connectivity"] == 7
