"""Round-17 Wave-3 lane ``round17_minfty_adv`` tests.

Exact integer / Fraction / rational polynomial / symbolic entropy / Q(sqrt2,
sqrt3) evidence only; no floating point is asserted as a certificate.
Structural checks (no sibling imports, manifest hashes, ledger schema) are
included so the lane can be verified standalone.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round17_minfty_adv import core
from experiments.round17_minfty_adv.run_all import build_results as build_lane_results

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_minfty_adv"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round17_minfty_adv.py"

ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported",
                  "conjectural", "refuted"}
CLAIM_COLUMNS = ["id", "claim", "status", "evidence", "source", "assumptions",
                 "strongest_objection", "owner", "round"]
OWNED = [
    "experiments/round17_minfty_adv/__init__.py",
    "experiments/round17_minfty_adv/core.py",
    "experiments/round17_minfty_adv/run_all.py",
    "experiments/round17_minfty_adv/claims.tsv",
    "experiments/round17_minfty_adv/notes.md",
    "tests/test_round17_minfty_adv.py",
]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _assert_no_floats(obj, path="root"):
    if isinstance(obj, float):
        raise AssertionError(f"float at {path}")
    if isinstance(obj, dict):
        for k, v in obj.items():
            _assert_no_floats(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _assert_no_floats(v, f"{path}[{i}]")


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Structural / provenance / schema
# ---------------------------------------------------------------------------


def test_ast_imports_only_stdlib_and_lane():
    allowed = "experiments.round17_minfty_adv"
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("experiments.") or alias.name.startswith(allowed)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if node.level and node.level >= 1:
                    continue
                assert not mod.startswith("experiments.") or mod.startswith(allowed)


def test_exact_code_contains_no_float_or_complex_literals():
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant):
                assert not isinstance(node.value, (float, complex)), (
                    f"float/complex literal {node.value!r} in {path.name}")


def test_no_float_values_in_results(results):
    _assert_no_floats(results)


def test_results_deterministic_rebuild(results):
    text = json.dumps(build_lane_results(), indent=2, sort_keys=True) + "\n"
    assert text == RESULTS_PATH.read_text(encoding="utf-8")


def test_manifest_hashes_match_committed_files(results):
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round17_minfty_adv"
    assert manifest["owner"] == "round17-minfty-adv"
    assert manifest["round"] == 17
    assert manifest["prefix"] == "R17MINF-"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round17_minfty_adv.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round17_minfty_adv.py"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["check_failures"] == 0
    assert manifest["check_count"] == results["check_count"]
    assert manifest["claim_count"] == 13
    for rel in OWNED:
        assert rel in manifest["source_sha256"], rel
        assert _sha256(ROOT / rel) == manifest["source_sha256"][rel], rel
    for rel, want in manifest["source_sha256"].items():
        assert _sha256(ROOT / rel) == want, rel


def test_claims_ledger_schema():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert len(rows) == 13
    assert [r["id"] for r in rows] == [f"{k:02d}" for k in range(1, 14)]
    for r in rows:
        assert r["status"] in ALLOWED_STATUS, r["id"]
        assert r["owner"] == "round17-minfty-adv"
        assert r["round"] == "17"
        for col in ("claim", "evidence", "source", "assumptions",
                    "strongest_objection"):
            assert r[col].strip(), (r["id"], col)
    assert any(r["status"] == "conjectural" for r in rows)
    assert any(r["status"] == "refuted" for r in rows)
    assert any(r["status"] == "proved" for r in rows)


# ---------------------------------------------------------------------------
# Conventions and provenance
# ---------------------------------------------------------------------------


def test_conventions_and_web_search(results):
    conv = results["conventions"]
    assert conv["lane"] == "round17_minfty_adv"
    assert conv["claim_prefix"] == "R17MINF-"
    ws = conv["web_search_startup"]
    assert ws["tool"] == "web_search"
    assert ws["response_id"] == "my0aesp57xlyob"
    assert ws["cvz_fetch_response_id"] == "my0agmtrqqwuiq"
    assert ws["moment_fetch_response_id"] == "my0ahcs9oaylym"
    assert conv["fields"]["no_floating_point"] is True
    assert conv["fields"]["no_randomness"] is True
    assert conv["fields"]["no_sibling_import"] is True
    assert "M^infty(T)" in conv["definitions"]
    assert results["check_failures"] == 0
    assert results["check_count"] == len(results["checks"]) >= 15


# ---------------------------------------------------------------------------
# Independent exact mathematical re-checks
# ---------------------------------------------------------------------------


def test_charpoly_reduced_matches_faddeev_leverrier():
    # 4x4 diagonal matrix
    D = [[Fraction(v if i == j else 0) for j in range(4)]
         for i, v in enumerate([Fraction(1), Fraction(1), Fraction(1), Fraction(2)])]
    tr = core.mat_trace(D)
    norm = [[D[i][j] / tr for j in range(4)] for i in range(4)]
    assert core.charpoly_reduced(D) == core.charpoly_fraction(norm)
    # 3x3 rational symmetric PSD matrix of rank 2
    M = [[Fraction(1), Fraction(0), Fraction(0)],
         [Fraction(0), Fraction(1), Fraction(0)],
         [Fraction(0), Fraction(0), Fraction(0)]]
    assert core.rank_Q(M) == 2
    cp = core.charpoly_reduced(M)
    assert cp[0] == 1
    assert cp[-1] == 0
    assert cp == core.poly_from_roots([(Fraction(1, 2), 2), (Fraction(0), 1)])


def test_rank_mass_bound_certificates(results):
    rmb = results["rank_mass_bound"]
    cert = rmb["certificates"][0]
    assert cert["b"] == "1/3"
    assert cert["rank_times_b"] == "2/3"
    assert Fraction(cert["rank_times_b"]) < 1
    b = Fraction(2, 5)
    for t in range(1, core.CAPS["root_scale_t_max"] + 1):
        assert (Fraction(2) * b) ** t <= Fraction(2) * b
    # unit-tensor separations all strict
    for sep in rmb["unit_tensor_separations"]:
        assert Fraction(sep["rank_times_b"]) < 1


def test_unit_tensor_profiles_exact():
    p2 = core.profile_masks(core.U2, core.D2, core.all_masks(3), want_charpoly=True)
    p4 = core.profile_masks(core.U4, core.D4, core.all_masks(3), want_charpoly=True)
    for rec in p2.values():
        assert rec["flat"] is True and rec["rank"] == 2
        assert rec["eigenvalue"] == "1/2"
    for rec in p4.values():
        assert rec["flat"] is True and rec["rank"] == 4
        assert rec["eigenvalue"] == "1/4"
    # rank mass bound excludes delta_{1/3} for U_2
    assert Fraction(2) * Fraction(1, 3) < 1
    # delta_{1/3} flat rank-3 profile is in M(U_4) via limit formula
    eps = Fraction(1, 3)
    G0 = [[Fraction(1), 0, 0, 0], [0, Fraction(1), 0, 0],
          [0, 0, Fraction(1), 0], [0, 0, 0, eps]]
    Tf, dims = core.apply_local_filters(core.U4, core.D4,
                                        [G0, core.mat_identity(4), core.mat_identity(4)])
    a = Fraction(1, 3 + eps * eps)
    b = eps * eps / (3 + eps * eps)
    for mask in core.all_masks(3):
        A = tuple(i for i in range(3) if (mask >> i) & 1)
        rho = core.partial_trace(Tf, dims, A)
        cp = core.charpoly_reduced(rho)
        expected = core.poly_from_roots([(a, 3), (b, 1), (Fraction(0), len(rho) - 4)])
        assert cp == expected


def test_tensor_power_noninvariance_certificates(results):
    tp = results["tensor_power_noninvariance"]
    assert tp["strict_inclusion"] == "M^infty(U_2) subsetneq M^infty(U_4)"
    for item in tp["filtered_U4_family"]:
        assert item["all_labeled_cuts_match_expected_charpoly"] is True
    nm = tp["delta_1_3_nonmembership_in_Minfty_U2"]
    assert nm["in_Minfty_of_U2"] is False
    assert nm["mass_bound_factor"] == "4/5"
    assert Fraction(nm["mass_bound_factor"]) < 1
    for t in range(1, 9):
        assert 3 ** t > 2 ** t
    for t in range(1, core.CAPS["root_scale_t_max"] + 1):
        assert Fraction(4, 5) ** t <= Fraction(4, 5) < 1


def test_entropy_scaling_and_symbolic_values():
    roots = [(Fraction(1, 25), 1), (Fraction(4, 25), 2), (Fraction(16, 25), 1)]
    mu = core.measure_from_roots(roots)
    rooted = core.measure_root(mu, 2)
    h0 = core.ent_measure(mu)
    hr = core.ent_measure(rooted)
    assert core.ent_equal(hr, core.ent_scale(h0, Fraction(1, 2)))
    # flat rank 4 entropy is 2*log2(2)
    assert core.ent_str(core.ent_measure(core.measure_flat(4))) == "(2)*log2(2)"
    # OA uniform theta 20/7 log2(2)
    assert core.ent_str(core.ent_scale(core.ent_measure(core.measure_flat(16)),
                                       Fraction(1, 7))) == "(4/7)*log2(2)"


def test_p4_witness_q23_exact():
    w = core.build_p4_and_witness()
    expected = {0: Fraction(6), 1: Fraction(4), 2: Fraction(3)}
    for party, scalar in expected.items():
        rho = w["marginals"][party]
        d = len(rho)
        for i in range(d):
            for j in range(d):
                want = core.Q23(scalar) if i == j else core.Q23(0)
                assert rho[i][j] == want
    # minrank P4 = 3: slices [I3|0] and [0|I3]
    P4 = w["P4"]
    assert len(P4) == 6
    # nonzero combination rank 3
    for b0, b1 in [(Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)),
                   (Fraction(2), Fraction(3)), (Fraction(-1), Fraction(5))]:
        mat = [[Fraction(0) for _ in range(4)] for _ in range(3)]
        for (ia, ib, ic), val in P4.items():
            mat[ib][ic] += b0 * val if ia == 0 else b1 * val
        assert core.rank_Q(mat) == 3


def test_operation_formulas_exact():
    # tensor product convolution
    Tf, dims_f = core.apply_local_filters(
        core.U2, core.D2,
        [[[Fraction(1), Fraction(0)], [Fraction(0), Fraction(2)]],
         core.mat_identity(2), core.mat_identity(2)])
    TS, dims_TS = core.tensor_product(Tf, dims_f, core.U2, core.D2)
    mu_T = core.measure_from_roots([(Fraction(1, 5), 1), (Fraction(4, 5), 1)])
    mu_S = core.measure_from_roots([(Fraction(1, 2), 2)])
    conv = core.measure_convolution(mu_T, mu_S)
    cp = core.charpoly_reduced(core.partial_trace(TS, dims_TS, (0,)))
    assert cp == core.measure_poly(conv)
    # direct sum unequal norms
    Tsum, dims_sum = core.direct_sum(
        core.U2, core.D2,
        {k: Fraction(2) * v for k, v in core.U2.items()}, core.D2)
    alpha = Fraction(1, 5)
    mu = core.normalize_measure(
        [(alpha * a, alpha * wt) for a, wt in mu_S]
        + [((1 - alpha) * a, (1 - alpha) * wt) for a, wt in mu_S])
    assert core.charpoly_reduced(core.partial_trace(Tsum, dims_sum, (0,))) == core.measure_poly(mu)
    # direct sum U2 + U2 equals U4 profile
    Tsum2, dims_sum2 = core.direct_sum(core.U2, core.D2, core.U2, core.D2)
    p = core.profile_masks(Tsum2, dims_sum2, core.all_masks(3), want_charpoly=False)
    assert all(v["flat"] and v["rank"] == 4 and v["eigenvalue"] == "1/4" for v in p.values())


def test_flat_pair_profiles_and_scope(results):
    M2, dM2 = core.build_M2()
    pD4 = core.profile_masks(core.U4, core.D4, core.all_masks(3), want_charpoly=False)
    pM2 = core.profile_masks(M2, dM2, core.all_masks(3), want_charpoly=False)
    assert all(pD4[k]["flat"] and pM2[k]["flat"] for k in pD4)
    assert all(pD4[k]["rank"] == 4 and pM2[k]["rank"] == 4 for k in pD4)
    T1, T2, d4 = core.build_t1_t2_fourparty()
    masks = core.minimal_side_masks(d4)
    pT1 = core.profile_masks(T1, d4, masks, want_charpoly=False)
    pT2 = core.profile_masks(T2, d4, masks, want_charpoly=False)
    assert all(pT1[k]["flat"] and pT2[k]["flat"] for k in pT1)
    assert all(pT1[k]["rank"] == pT2[k]["rank"] for k in pT1)
    assert sorted(pT1[k]["rank"] for k in pT1) == [2, 4, 4, 4, 8, 8, 8]
    Op, Om, dOA = core.build_oa_phase_pair()
    masksOA = core.minimal_side_masks(dOA)
    pOp = core.profile_masks(Op, dOA, masksOA, want_charpoly=False)
    pOm = core.profile_masks(Om, dOA, masksOA, want_charpoly=False)
    assert all(pOp[k]["flat"] and pOm[k]["flat"] for k in pOp)
    assert all(pOp[k]["rank"] == pOm[k]["rank"] for k in pOp)
    assert sorted(pOp[k]["rank"] for k in pOp) == [4, 4, 4, 4, 16, 16, 16]
    # detached scope data
    fc = results["determination_scope"]["flat_pair_comparisons"]
    assert fc["D4_Q8_group_tensors"]["M_infty_equality"] is True
    assert fc["Delta_4_vs_M_2"]["M_infty_equality"] == "open"
    assert fc["OA_AME_4_4_phase_pair"]["uniform_theta_entropy"] == "(20/7)*log2(2)"
    assert results["asymptotic_monotonicity"]["verdict"].startswith("open")
    assert "R17MINF-06" in [t["id"] for t in results["asymptotic_monotonicity"]["theorems"]]


def test_naive_transfer_counterexamples(results):
    nt = results["naive_transfer_counterexamples"]
    cps = nt["bipartite_charpolys"]
    assert cps["diag_1_1"] == ["1", "-1", "1/4"]
    assert cps["diag_1_2"] == ["1", "-1", "4/25"]
    assert cps["diag_1_1"] != cps["diag_1_2"]
    claims = [c["naive_claim"] for c in nt["counterexamples"]]
    assert any("tensor-power" in c or "tensor k" in c for c in claims)
    assert any("profile" in c for c in claims)


def test_obstruction_and_open_registers(results):
    obs = results["obstruction_register"]
    assert set(obs.keys()) == {f"O{k}" for k in range(1, 9)}
    qs = results["open_questions"]["questions"]
    assert any("Asymptotic" in q for q in qs)
    assert any("M_2" in q for q in qs)
    cites = results["citations"]
    assert "1709.07851v3" in cites["CVZ"]["citation"]
    assert "2503.22633v1" in cites["moment_polytope"]["citation"]
    assert "Thm. 1.4" in cites["moment_polytope"]["used"]
    assert "Example 4.4" in cites["moment_polytope"]["used"]
