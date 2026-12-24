"""Tests for Round-18 Wave-10 lane ``round18_monotone_frontier4``.

Only owned lane modules are imported; no sibling lane is imported or executed.
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round18_monotone_frontier4 import core, run_all, sections


def test_all_checks_pass():
    res = sections.build_all()
    assert res["summary"]["check_count"] == 10
    assert res["summary"]["check_failures"] == 0
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["all_passed"] is True
    json.dumps(res, sort_keys=True)


def test_four_party_rank_basis_and_determinant():
    basis = core.four_party_rank_vector_basis()
    assert basis["names"] == ["unit1", "pair01_2", "pair02_2", "pair03_2",
                              "pair12_2", "pair13_2", "pair23_2"]
    assert basis["determinant"] == "-8"
    assert basis["inverse_exists"] is True
    assert basis["vectors"][0] == [1, 1, 1, 1, 1, 1, 1]
    # exact rank-vector semiring laws checked in-lane
    items = core.four_party_basis_tensors()
    T = items[1]["tensor"]
    S = items[2]["tensor"]
    vT = tuple(items[1]["rank_vector"])
    vS = tuple(items[2]["rank_vector"])
    assert tuple(core.rank_vector(core.direct_sum(T, S))) == core.vec_add(vT, vS)
    assert tuple(core.rank_vector(core.kron(T, S))) == core.vec_mul(vT, vS)


def test_four_party_matched_rank_vectors():
    cat = sections.catalogue_4party()
    rv = {k: core.rank_vector(v) for k, v in cat.items()}
    assert rv["T_trivial"] == rv["T_pauli"] == rv["T_alt"] == [4, 4, 16, 4, 16, 4, 4]
    assert rv["OA_plus"] == rv["OA_minus"] == [4, 16, 16, 4, 16, 4, 4]
    assert rv["K4"] == [4, 4, 16, 4, 4, 4, 4]
    assert rv["<4>_4"] == [4, 4, 4, 4, 4, 4, 4]


def test_rank_candidate_witnesses_exact():
    Tb = core.make_tensor((2, 2, 2, 2),
                          {(0, 0, 0, 0): 1, (1, 1, 0, 1): 1})
    vb = tuple(core.rank_vector(Tb))
    assert vb == (2, 2, 2, 2, 2, 1, 2)
    a = tuple(core.rank_vector(core.tensor_pair_ghz_4(2, 2, 3)))
    assert a == (1, 1, 2, 2, 2, 2, 1)
    assert min(core.vec_add(a, vb)) == 3 > 1 + 1
    u = core.rank_vector(core.tensor_pair_ghz_4(2, 0, 1))
    v = core.rank_vector(core.tensor_pair_ghz_4(2, 0, 2))
    uv = core.vec_mul(u, v)
    assert Fraction(sum(uv), 7) == Fraction(17, 7)
    assert Fraction(sum(u), 7) * Fraction(sum(v), 7) == Fraction(121, 49)


def test_slice_rank_multiplicativity_witness_exact():
    A = core.tensor_Tx()
    B = core.tensor_Ty()
    AB = core.kron(A, B)
    assert min(core.flatten_rank(A, 1 << p) for p in range(3)) == 1
    assert min(core.flatten_rank(B, 1 << p) for p in range(3)) == 1
    assert [core.flatten_rank(AB, 1 << p) for p in range(3)] == [2, 2, 4]
    assert core.is_slice_rank_one(A) and core.is_slice_rank_one(B)
    assert not core.is_slice_rank_one(AB)
    assert core.slice_rank_upper_by_flattening(AB) == 2


def test_slice_rank_exact_values_and_obstructions():
    cat = sections.catalogue_3party()
    # rank-2 obstruction certifies >=3
    for name in ("U3", "T_sk", "S_prime", "Y3", "<3>_3"):
        obs = core.slice_rank_max_2_obstruction(cat[name])
        assert obs["certified_ge_3"] is True, name
    # M2 in {3,4}: >=3 certified, upper 4
    obs = core.slice_rank_max_2_obstruction(cat["M2"])
    assert obs["certified_ge_3"] is True
    assert core.slice_rank_upper_by_flattening(cat["M2"]) == 4
    # exact small values
    assert min(core.flatten_rank(cat["W3"], 1 << p) for p in range(3)) == 2
    assert min(core.flatten_rank(cat["Tx"], 1 << p) for p in range(3)) == 1
    assert core.is_slice_rank_one(cat["Tx"]) and core.is_slice_rank_one(cat["Ty"])


def test_koszul_values_and_monotonicity_witness():
    M2 = core.tensor_MM2()
    Delta4 = core.tensor_Delta4()
    assert [core.koszul_rank(M2, p) for p in range(4)] == [4, 16, 16, 4]
    assert [core.koszul_rank(Delta4, p) for p in range(4)] == [4, 12, 12, 4]
    T2 = core.tensor_unit(2, 3)
    assert core.koszul_rank(T2, 1) == 2
    A = [[1, 1], [1, 1], [0, 0]]
    B = [[1, 0], [0, 1], [0, 0]]
    S = core.apply_local(T2, [A, B, B])
    assert S[0] == (3, 3, 3)
    assert core.koszul_rank(S, 1) == 4
    T1 = core.tensor_unit(1, 3)
    inc = [[1], [0], [0]]
    S1 = core.apply_local(T1, [inc, inc, inc])
    assert core.koszul_rank(T1, 1) == 0
    assert core.koszul_rank(S1, 1) == 2


def test_koszul_four_party_groupings_and_oa_blindness():
    Ttriv = core.tensor_T_trivial()
    Tpauli = core.tensor_T_pauli()
    OAplus = core.tensor_OA(False)
    OAminus = core.tensor_OA(True)
    groupings = sections._all_groupings_4party()
    assert len(groupings) == 12
    oa_p = []
    oa_m = []
    diff = 0
    for g in groupings:
        gp = core.regroup_tensor(OAplus, list(g))
        gm = core.regroup_tensor(OAminus, list(g))
        oa_p.append([core.koszul_rank(gp, p) for p in range(4)])
        oa_m.append([core.koszul_rank(gm, p) for p in range(4)])
        gt = core.regroup_tensor(Ttriv, list(g))
        gpau = core.regroup_tensor(Tpauli, list(g))
        if core.koszul_rank(gt, 1) != core.koszul_rank(gpau, 1):
            diff += 1
    assert oa_p == oa_m
    assert all(row == [4, 16, 24, 16] for row in oa_p)
    assert diff == 2


def test_run_all_writes_deterministic_artifacts():
    lane_dir = Path(run_all.__file__).resolve().parent
    results = run_all.build_results()
    manifest = run_all.write_results_and_manifest(results)
    assert manifest["check_count"] == 10
    assert manifest["claim_count"] >= 9
    blob = (lane_dir / "data" / "results.json").read_bytes()
    import hashlib
    assert manifest["results_sha256"] == hashlib.sha256(blob).hexdigest()
    assert manifest["results_bytes"] == len(blob)
    # deterministic second build
    results2 = run_all.build_results()
    assert results2 == results
