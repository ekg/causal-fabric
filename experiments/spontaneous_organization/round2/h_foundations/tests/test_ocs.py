"""Exact regression tests for the OCS toy (Round 2 H1)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import ocs_core as O  # noqa: E402


def test_triangle_enumeration_and_minimal_obstruction():
    counts = O.triangle_counts()
    assert counts["total_relation_triples"] == 3375
    assert counts["compatible"] == 405
    assert counts["globalizable"] == 165
    assert counts["obstructed"] == 240
    assert counts["min_obstructed_total_support"] == 6
    assert counts["min_obstructed_count"] == 4
    assert ["{01,10}", "{01,10}", "{01,10}"] in counts["min_obstructed_examples"]


def test_path_tree_cover_is_trivial():
    counts = O.path_counts()
    assert counts == {
        "total_relation_pairs": 225,
        "compatible": 99,
        "globalizable": 99,
    }


def test_equality_everywhere_and_anticorrelated_obstruction():
    eq = O.triangle_global_realization(O.EQ, O.EQ, O.EQ)
    assert eq == frozenset({(0, 0, 0), (1, 1, 1)})
    assert O.triangle_compatible(O.NEQ, O.NEQ, O.NEQ)
    assert not O.triangle_global_realization(O.NEQ, O.NEQ, O.NEQ)
    # tree-cover restriction of the same local relations globalizes
    path = O.path_global_realization(O.NEQ, O.NEQ)
    assert path == frozenset({(0, 1, 0), (1, 0, 1)})


def test_damage_and_local_indistinguishability():
    eq_damage = O.classify_damage((O.EQ, O.EQ))["counts"]
    assert eq_damage == {"incompatible": 8, "global": 1, "obstructed": 6}
    full_damage = O.classify_damage((O.FULL, O.FULL))["counts"]
    assert full_damage == {"incompatible": 8, "global": 7, "obstructed": 0}
    m_eq = O.single_probe_marginals(O.EQ, O.EQ, O.EQ)
    m_ob = O.single_probe_marginals(O.NEQ, O.EQ, O.EQ)
    assert m_eq == m_ob == {"a": [0, 1], "b": [0, 1], "c": [0, 1]}


def test_gf2_cycle_parity_and_path_exactness():
    table = O.cohomology_table()
    for n in (3, 4, 5, 6):
        entry = table["cycles"][str(n)]
        assert entry["h0_dim"] == 1
        assert entry["h1_dim"] == 1
        assert entry["num_consistent_labelings"] == 1 << (n - 1)
        assert entry["global_modes_when_consistent"] == [2]
        assert entry["consistency_is_even_parity"] is True
    for nodes in (2, 3, 4):
        entry = table["paths"][str(nodes)]
        assert entry["h1_dim"] == 0
        assert entry["num_consistent_labelings"] == entry["total_labelings"]
        assert entry["global_modes_when_consistent"] == [2]


def test_obstruction_persists_under_extension_and_equality_extends():
    nnn = O.triangle_global_realization(O.NEQ, O.NEQ, O.NEQ)
    assert not nnn
    # if a global section existed on an extension, its restriction to abc
    # would be a global section of NNN; no extension can remove obstruction.
    ext = O.extension_witness_equality()
    assert ext["global_realizable"] is True
    assert ext["projections_equal"] == {"ab": True, "bc": True, "ca": True, "cd": True}
    assert ext["nontrivial_coupling"] is True
    crystal = O.crystal_extension_obstruction()
    assert crystal["any_nontrivial_coupling"] is False


def test_sector_graph_connects_viable_and_obstructed():
    entry = O.sector_summary()
    assert entry["candidates"] == 27
    assert entry["compatible"] == 27
    assert entry["globalizable"] == 11
    assert entry["obstructed"] == 16
    assert entry["num_components"] == 1
    assert entry["component_sizes"] == [27]
    assert entry["single_sector_contains_both"] is True
    assert entry["EN_subfamily_global_iff_even_N"] is True


def test_relabeling_invariance():
    from itertools import permutations
    checked = 0
    for Rab in O.ALL_RELATIONS:
        for Rbc in O.ALL_RELATIONS:
            for Rca in O.ALL_RELATIONS:
                if not O.triangle_compatible(Rab, Rbc, Rca):
                    continue
                checked += 1
                S = O.triangle_global_realization(Rab, Rbc, Rca)
                for perm in permutations(range(3)):
                    A, B, C = O.permute_triangle(Rab, Rbc, Rca, perm)
                    assert O.triangle_compatible(A, B, C)
                    S2 = O.triangle_global_realization(A, B, C)
                    assert len(S2) == len(S)
    assert checked == 405
