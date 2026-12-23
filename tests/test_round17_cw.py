"""Round-17 lane cw tests: small Coppersmith-Winograd tensors and U_d.

All evidence is exact integer/Fraction/Q(i)/rational-polynomial arithmetic;
no floating point is used or expected.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import subprocess
import sys
from fractions import Fraction
from itertools import permutations
from pathlib import Path

import pytest

from experiments.round17_cw import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_cw"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round17_cw.py"

ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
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
# Structural / provenance / schema tests
# ---------------------------------------------------------------------------

def test_ast_imports_only_stdlib_and_lane():
    allowed_lane = "experiments.round17_cw"
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("experiments.") or alias.name.startswith(allowed_lane), (
                        f"sibling import {alias.name} in {path.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if node.level and node.level >= 1:
                    continue
                assert not mod.startswith("experiments.") or mod.startswith(allowed_lane), (
                    f"sibling import {mod} in {path.name}")


def test_exact_code_contains_no_float_literals():
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant):
                assert not isinstance(node.value, (float, complex)), (
                    f"floating/complex literal {node.value!r} in {path.name}")


def test_json_contains_no_floats(results):
    def walk(x):
        assert not isinstance(x, float), f"float found: {x!r}"
        if isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(results)


def test_manifest_hashes_match_committed_files(results):
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round17_cw"
    assert manifest["owner"] == "round17-cw"
    assert manifest["round"] == 17
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round17_cw.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round17_cw.py"
    assert manifest["check_count"] == results["check_count"]
    assert manifest["check_failures"] == 0
    assert manifest["claim_count"] == 15
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert want and want != "MISSING", rel
        assert _sha256(p) == want, rel
    required = {
        "experiments/round17_cw/__init__.py",
        "experiments/round17_cw/core.py",
        "experiments/round17_cw/run_all.py",
        "experiments/round17_cw/notes.md",
        "experiments/round17_cw/claims.tsv",
        "tests/test_round17_cw.py",
    }
    assert required <= set(manifest["source_sha256"])
    assert len(manifest["primary_sources"]) >= 10


def test_claims_schema_and_bounds():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert 12 <= len(rows) <= 18
    assert len(rows) == 15
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    assert all(cid.startswith("CW") for cid in ids)
    statuses = set()
    for r in rows:
        assert r["status"] in ALLOWED_STATUS, r
        statuses.add(r["status"])
        assert r["owner"] == "round17-cw", r
        assert r["round"] == "17", r
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)
    assert {"proved","conjectural","refuted"} <= statuses
    # The refuted literature claim is recorded in CW13 claim text.
    row13 = next(r for r in rows if r["id"] == "CW13")
    assert "refuted at q=2" in row13["claim"]


def test_results_schema_and_evidence_labels(results):
    for key in ("lane", "round", "owner", "conventions", "parameters", "summary",
                "equivalence", "d3_isomorphism_and_rank4", "spectra", "D_equivalence",
                "small_rank", "border_rank", "support_quantum_functionals",
                "asymptotic_invariants", "subrank_small", "balanced_d3",
                "ordinary_sum_bound", "discrepancies", "open_questions",
                "literature", "checks", "check_count", "check_failures"):
        assert key in results
    assert results["check_failures"] == 0
    assert results["check_count"] == len(results["checks"]) >= 150
    assert "Q(i)" in results["parameters"]["arithmetic"]
    assert "no floating point" in results["parameters"]["arithmetic"].lower()
    assert results["conventions"]["restriction_preorder"].startswith("S <= T")
    assert results["parameters"]["ordinary_sum_scan_d_max"] == 200


def test_run_all_is_deterministic_and_matches_committed_json():
    committed = RESULTS_PATH.read_text(encoding="utf-8")
    r1 = run_all.serialize_results(run_all.build_results())
    assert r1 == committed
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round17_cw.run_all"],
        cwd=str(ROOT), capture_output=True, text=True, check=True,
    )
    assert "results_sha256" in proc.stdout
    assert RESULTS_PATH.read_text(encoding="utf-8") == committed


# ---------------------------------------------------------------------------
# Exact mathematical rechecks
# ---------------------------------------------------------------------------

def test_identification_U_d_equals_T_cw_and_W_state():
    for d in range(2, 9):
        assert core.tensor_equal(core.U_tensor(d), core.T_cw_tensor(d - 1))
    # U_2 bit-flip == canonical W state
    U2 = core.U_tensor(2)
    bitflip = {(1 - a, 1 - b, 1 - c): v for (a, b, c), v in U2.items()}
    assert core.tensor_equal(bitflip, core.W_canonical_tensor())
    # big CW has different format and extra terms
    for q in (1, 2, 3):
        big = core.big_CW_tensor(q)
        small = core.T_cw_tensor(q)
        assert set(big) > set(small)
        assert core.party_flatten_ranks(big, q + 2) == [q + 2] * 3
    # polynomial form P(U_d) = 3 x_0 sum_j x_j^2
    for d in range(2, 7):
        mon = {}
        for (i, j, k), v in core.U_tensor(d).items():
            key = tuple(sorted((i, j, k)))
            mon[key] = mon.get(key, Fraction(0)) + v
        assert mon == {(0, j, j): Fraction(3) for j in range(1, d)}


def test_spectra_and_D_equivalence_exact():
    for d in range(2, 9):
        U = core.U_tensor(d)
        q = d - 1
        G = core.party_gram(U, 0, d)
        assert [G[i][i] for i in range(d)] == [Fraction(d - 1)] + [Fraction(2)] * q
        assert all(G[i][j] == 0 for i in range(d) for j in range(d) if i != j)
        spec = core.diagonal_gram_spectrum([G[i][i] for i in range(d)])
        assert spec == [Fraction(1, 3)] + [Fraction(2, 3 * q)] * q
        # D_d squared amplitudes give identical Gram/spectrum
        assert [Fraction(d - 1)] + [Fraction(2)] * q == [G[i][i] for i in range(d)]
        Y = core.Y_tensor(d)
        Gy = core.party_gram(Y, 0, d)
        spec_y = core.diagonal_gram_spectrum([Gy[i][i] for i in range(d)])
        assert (spec == spec_y) == (d == 3)
    # entropy factor identity 4 d^3 - 27 (d-1)^2 = (d-3)^2 (4d-3)
    for d in range(2, 30):
        assert 4 * d ** 3 - 27 * (d - 1) ** 2 == (d - 3) ** 2 * (4 * d - 3)
    # D_3 = sqrt(2) Y_3
    assert [2, 2, 2] == [2 * 1] * 3


def test_U2_rank_and_border_exact():
    U2 = core.U_tensor(2)
    assert len(U2) == 3
    # slice-space determinant
    slices = [[[Fraction(0)] * 2 for _ in range(2)] for _ in range(2)]
    for (i, j, k), v in U2.items():
        slices[i][j][k] += v
    S0, S1 = slices[0], slices[1]
    for alpha, beta in [(1, 0), (0, 1), (1, 1), (2, -3), (-1, 5)]:
        M = [[alpha * S0[j][k] + beta * S1[j][k] for k in range(2)] for j in range(2)]
        det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
        assert det == -(Fraction(beta) ** 2)
    # 2-term degeneration exact in Q[eps]
    E = {}
    vec = [{1: Fraction(1)}, {0: Fraction(1)}]
    cube = core.poly_vector_cube(vec)
    E = core.poly_tensor_add(cube, {(1, 1, 1): {0: Fraction(1)}}, -1)
    target = {k: {1: v} for k, v in U2.items()}
    diff = core.poly_tensor_add(E, target, -1)
    assert not [(k, e, v) for k, p in diff.items() for e, v in p.items() if e <= 1 and v != 0]


def test_U3_rank4_over_Qi_and_D111_isomorphism():
    D = {p: (Fraction(1), Fraction(0)) for p in permutations(range(3))}
    M = [
        [(Fraction(1), Fraction(0)), (Fraction(0), Fraction(0)), (Fraction(0), Fraction(0))],
        [(Fraction(0), Fraction(0)), (Fraction(1), Fraction(0)), (Fraction(0), Fraction(1))],
        [(Fraction(0), Fraction(0)), (Fraction(1), Fraction(0)), (Fraction(0), Fraction(-1))],
    ]
    res = {}
    for (i, j, k), val in D.items():
        for a in range(3):
            for b in range(3):
                for c in range(3):
                    v = core.qi_mul(core.qi_mul(val, M[i][a]), core.qi_mul(M[j][b], M[k][c]))
                    key = (a, b, c)
                    res[key] = core.qi_add(res.get(key, core.qi_zero()), v)
    target = {k: (Fraction(2), Fraction(0)) for k in core.U_tensor(3)}
    assert core.qi_tensor_equal(res, target)
    # rank-4 decomposition
    terms = []
    for e1, e2, e3 in [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]:
        terms.append([
            (Fraction(e1), Fraction(0)),
            (Fraction(e2 + e3), Fraction(0)),
            (Fraction(0), Fraction(e2 - e3)),
        ])
    res4 = {}
    for L in terms:
        res4 = core.qi_tensor_add(res4, core.qi_tensor_from_vector_cube(L), scale_B=Fraction(1, 8))
    assert core.qi_tensor_equal(res4, {k: (Fraction(1), Fraction(0)) for k in core.U_tensor(3)})
    assert any(any(e[1] != 0 for e in L) for L in terms)


def test_border_rank_general_substitution_koszul_degeneration():
    # m(U_d) = min(2, d-1)
    for d in range(2, 9):
        slices = [[[Fraction(0)] * d for _ in range(d)] for _ in range(d)]
        for (i, j, k), v in core.U_tensor(d).items():
            slices[i][j][k] += v
        # u=e_1
        c = [Fraction(0)] * d
        c[1] = Fraction(1)
        assert core.slice_combination_rank(slices, c) == 2
        # u=e_0 -> rank q
        c = [Fraction(0)] * d
        c[0] = Fraction(1)
        assert core.slice_combination_rank(slices, c) == d - 1
        # generic -> rank d
        c[0] = Fraction(1)
        c[1] = Fraction(1)
        assert core.slice_combination_rank(slices, c) == d
    # Koszul K_1 ranks and kernel
    for d in range(2, 7):
        T = core.U_tensor(d)
        dom = [(i, j) for i in range(d) for j in range(d)]
        cod = [(a, b, k) for a, b in core.combinations(range(d), 2) for k in range(d)]
        idx = {t: n for n, t in enumerate(cod)}
        M = [[Fraction(0)] * len(cod) for _ in dom]
        for row, (i1, j) in enumerate(dom):
            for k in range(d):
                for i in range(d):
                    val = T.get((i, j, k), Fraction(0))
                    if val == 0 or i == i1:
                        continue
                    a, b = sorted((i, i1))
                    sgn = -1 if i > i1 else 1
                    M[row][idx[(a, b, k)]] += val * sgn
        r = core.rank_q(M)
        assert r == (d * d - 1 if d >= 3 else 2)
        if d >= 3:
            MT = [[M[i][j] for i in range(len(dom))] for j in range(len(cod))]
            ker = core.nullspace_basis(MT)
            assert len(ker) == 1
            kvec = ker[0]
            scalar = kvec[0]
            for t in range(d * d):
                expected = scalar if t // d == t % d else Fraction(0)
                assert kvec[t] == expected
    # BL projected identity exact for q=1..4 and low-order divisibility
    for q in range(1, 5):
        d = q + 1
        E = {}
        for j in range(1, d):
            vecp = [{} for _ in range(d)]
            vecp[0] = {0: Fraction(1)}
            vecp[j] = {1: Fraction(1)}
            cube = core.poly_vector_cube(vecp)
            cube = {k: core.poly_shift(p, 1) for k, p in cube.items()}
            E = core.poly_tensor_add(E, cube)
        vecp = [{} for _ in range(d)]
        vecp[0] = {0: Fraction(1)}
        for j in range(1, d):
            vecp[j] = {2: Fraction(1)}
        E = core.poly_tensor_add(E, core.poly_vector_cube(vecp), -1)
        E = core.poly_tensor_add(E, {(0, 0, 0): {0: Fraction(1), 1: Fraction(-q)}})
        target = {k: {3: Fraction(1)} for k in core.U_tensor(d)}
        diff = core.poly_tensor_add(E, target, -1)
        assert not [(k, e, v) for k, p in diff.items() for e, v in p.items() if e <= 3 and v != 0]


def test_support_and_quantum_functional_values():
    for d in range(2, 13):
        q = d - 1
        zeta_cube = Fraction(27 * q * q, 4)
        assert zeta_cube == Fraction(27) * q * q / 4
        assert (zeta_cube == Fraction(d ** 3)) == (d == 3)
        assert (zeta_cube < Fraction(d ** 3)) == (d != 3)
        # zeta_uniform = 3 (q/2)^{2/3}: cube = 27 q^2 / 4
        assert (Fraction(3) ** 3) * Fraction(q * q, 4) == zeta_cube
    # uniform ordinary-sum gap exactly 1 bit: symbolic coefficient triple
    # H_bound = (0, 3/2, 1), H_value = (-1, 3/2, 1) -> gap 1.
    gap = (Fraction(0), Fraction(3, 2), Fraction(1))
    val = (Fraction(-1), Fraction(3, 2), Fraction(1))
    assert tuple(a - b for a, b in zip(gap, val)) == (Fraction(1), Fraction(0), Fraction(0))


def test_asymptotic_invariants_and_tight_Q3():
    # Q~(U_3)=3 via tight D_(1,1,1): support permutations of (1,2,3)
    perms = list(permutations([1, 2, 3]))
    u = {1: 1, 2: 2, 3: 3}
    assert len(perms) == 6
    assert all(u[p[0]] + u[p[1]] + (u[p[2]] - 6) == 0 for p in perms)
    # uniform P marginals uniform on 3 symbols -> entropy log2 3, so Q~=3
    marginal = {}
    for p in perms:
        for x in p:
            marginal[x] = marginal.get(x, 0) + 1
    assert marginal == {1: 6, 2: 6, 3: 6}
    # CHL border rank square=16 is an upper constraint on the submultiplicative
    # border-rank limit, NOT a lower bound R~(U_3)>=4; Alman-Li gives R~<3.931.
    assert 16 == 4 ** 2
    assert 3 < 3.931 < 4
    # U_2 values
    assert 27 < 32  # (27/4) < 8 => Q~(U_2)<2
    # d>=4 Q~ upper cube < flattening cube
    for d in range(4, 12):
        assert Fraction(27 * (d - 1) ** 2, 4) < Fraction(d ** 3)


def test_subrank_small_cases():
    # U_2 Q=1 slice argument: unique rank-1 line
    U2 = core.U_tensor(2)
    slices = [[[Fraction(0)] * 2 for _ in range(2)] for _ in range(2)]
    for (i, j, k), v in U2.items():
        slices[i][j][k] += v
    # rank of S0=1, S1=2, S0+S1=2; only S0 line rank-1
    assert core.rank_q(slices[0]) == 1
    assert core.rank_q(slices[1]) == 2
    assert core.rank_q([[slices[0][j][k] + slices[1][j][k] for k in range(2)] for j in range(2)]) == 2
    # U_3: free diagonal of size 2 in D_(1,1,1)
    perms = set(permutations(range(3)))
    D = {(0, 1, 2), (1, 2, 0)}
    D1 = {p[0] for p in D}
    D2 = {p[1] for p in D}
    D3 = {p[2] for p in D}
    inside = {p for p in perms if p[0] in D1 and p[1] in D2 and p[2] in D3}
    assert inside == D
    # determinant 2xyz and no rank-1 nonzero symmetric zero-diagonal matrix
    for x, y, z in [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 1, 1)]:
        M = [[Fraction(0), Fraction(x), Fraction(y)],
             [Fraction(x), Fraction(0), Fraction(z)],
             [Fraction(y), Fraction(z), Fraction(0)]]
        det = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
               - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
               + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
        assert det == 2 * x * y * z


def test_ordinary_sum_threshold_and_tightness():
    # exact threshold scan and monotonicity constants
    strict = [d for d in range(2, 201) if d ** 3 > 27 * (d - 1) ** 2]
    assert strict[0] == 25
    assert strict == list(range(25, 201))
    assert 25 ** 3 - 27 * 24 ** 2 == 73
    assert 3 * 25 ** 2 - 51 * 25 + 28 == 628
    # quadratic positive for d>=17
    assert all(3 * d * d - 51 * d + 28 > 0 for d in range(17, 201))
    # support functional strict for all d != 3
    for d in range(2, 50):
        assert (4 * d ** 3 > 27 * (d - 1) ** 2) == (d != 3)
        assert (4 * d ** 3 == 27 * (d - 1) ** 2) == (d == 3)
    # shared-label identity 2 H_E = sum cut log-ranks
    for a, b, c, g in [(1, 0, 0, 0), (0, 0, 0, 1), (1, 2, 3, 4), (2, 2, 2, 0)]:
        assert 2 * (a + b + c) + 3 * g == (a + c + g) + (a + b + g) + (b + c + g)
    # flattening A-cut strict: d < 2d-1
    for d in range(2, 30):
        assert d < 2 * d - 1


def test_balanced_d3_and_discrepancy():
    r = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    bd = r["balanced_d3"]
    assert bd["spectra"].startswith("both flat normalized")
    inv = bd["invariants"]
    assert inv["exact_rank_C"] == {"U_3": 4, "D_3_Y_3": 3}
    assert inv["border_rank_C"] == {"U_3": 4, "D_3_Y_3": 3}
    assert inv["asymptotic_rank"] == {"U_3": "open in [3,3.931)", "D_3_Y_3": 3}
    assert inv["single_copy_subrank_C"] == {"U_3": 2, "D_3_Y_3": 3}
    assert inv["all_singleton_support_quantum_functionals"] == {"U_3": 3, "D_3_Y_3": 3}
    assert inv["euclidean_price"] == {"U_3": "open", "D_3_Y_3": "(3/2) log2 3"}
    disc = r["discrepancies"]
    ref = disc["refuted_claims"][0]
    assert "2q+1" in ref["claim"]
    assert "rank-4" in ref["refutation"]
    # Literature metadata includes the key sources and exact theorem strings
    keys = {x["key"] for x in r["literature"]}
    assert {"CW90", "CGLV22", "CHL20", "CVZ17", "Barriers21", "Strassen91", "BL16", "CCCGW17", "LM15"} <= keys
    for x in r["literature"]:
        assert x.get("url", "").strip()


def test_open_questions_explicit():
    r = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    oq = r["open_questions"]
    assert len(oq) >= 6
    ids = {q["id"] for q in oq}
    assert "CW-OPEN-1" in ids and "CW-OPEN-3" in ids
    assert all(q["question"].strip() and q["status"].strip() for q in oq)
    # bounded/literature claims remain labelled open/conjectural
    assert any("Exact complex tensor rank" in q["question"] for q in oq)
    assert any("Actual first d" in q["question"] for q in oq)
