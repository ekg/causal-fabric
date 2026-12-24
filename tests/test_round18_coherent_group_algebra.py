"""Tests for Round-18 lane `round18_coherent_group_algebra`."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

from experiments.round18_coherent_group_algebra import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_coherent_group_algebra"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def _ast_float_or_forbidden(path: Path):
    tree = ast.parse(path.read_text())
    floats = []
    bad_imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (float, complex)):
            floats.append(node.value)
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] in {"numpy", "scipy", "random", "time", "datetime", "math"}:
                    bad_imports.append(a.name)
        if isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if mod.split(".")[0] in {"numpy", "scipy", "random", "time", "datetime", "math"}:
                bad_imports.append(mod)
    return floats, bad_imports


def _chi(u, a):
    return -1 if bin(u & a).count("1") % 2 else 1


def _tensor(kind, n=1):
    D = 4 ** n
    out = {}
    for A in range(D):
        for B in range(D):
            C = A ^ B
            if kind == "trivial":
                c = 1
            else:
                c = 1
                for j in range(n):
                    aj = (A >> (2 * j)) & 3
                    bj = (B >> (2 * j)) & 3
                    if (((aj >> 1) & 1) * (bj & 1)) & 1:
                        c = -c
            out[(A, B, C, C)] = Fraction(c)
    return out


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round18_coherent_group_algebra"
    assert RESULTS["owner"] == "round18-coherent-group-algebra"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18CGA-"
    assert RESULTS["command"] == "python3 -m experiments.round18_coherent_group_algebra.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_coherent_group_algebra.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_coherent_group_algebra.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 10
    assert MANIFEST["claim_count"] == 14
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]
    assert len(rebuilt) == MANIFEST["results_bytes"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 14
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0].startswith("R18CGA-")
        assert r[7] == "round18-coherent-group-algebra"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced", "conjectural/open", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    assert "Fraction(" not in json.dumps(RESULTS)
    files = [
        "experiments/round18_coherent_group_algebra/__init__.py",
        "experiments/round18_coherent_group_algebra/core.py",
        "experiments/round18_coherent_group_algebra/sections.py",
        "experiments/round18_coherent_group_algebra/run_all.py",
        "tests/test_round18_coherent_group_algebra.py",
    ]
    for rel in files:
        floats, bad_imports = _ast_float_or_forbidden(ROOT / rel)
        assert not floats, rel
        assert not bad_imports, (rel, bad_imports)
    for rel in files[:-1]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round18_coherent_group_algebra/core.py",
                "experiments/round18_coherent_group_algebra/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
        assert "import experiments" not in text
        for line in text.splitlines():
            stripped = line.strip()
            assert not stripped.startswith("from experiments"), stripped
            assert not stripped.startswith("import experiments"), stripped
    notes = (LANE / "notes.md").read_text()
    for token in [
        "my0yjzb53133ep", "my0yjyposar6rk", "my0ykmw0rw4z0v",
        "my0yqdcywftlc4", "https://arxiv.org/abs/1709.07851",
        "https://arxiv.org/html/2002.09472v3", "Theorem 4.22",
        "https://arxiv.org/abs/1605.08416", "4^n - 2",
    ]:
        assert token in notes, token


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 10
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_targets_and_bounds_independent():
    expected = [4, 13, 46, 163, 582, 2076, 7415, 26483]
    got = []
    for n in range(1, 9):
        r = 1
        while not (16 ** n * r ** 3 > 729 ** n):
            r += 1
        got.append(r)
        assert core.target_n(n) == r
        assert RESULTS["checks"][1]["data"]["targets"][n - 1]["target"] == r
    assert got == expected
    # independent exact endpoint checks
    assert 16 * (3571652 ** 3) < 729 * (10 ** 18) < 16 * (3571653 ** 3)
    assert 729 > 16 * 27 and 729 < 16 * 64 and 729 * 729 > 216 * 256
    # new upper bounds and strict quadratic-vs-trivial comparison
    for n in range(1, 9):
        D = 4 ** n
        m = 2 ** n
        quad = (m * (m + 1)) // 2 - 1
        assert quad == 2 ** (n - 1) * (2 ** n + 1) - 1
        assert quad <= D - 2
        assert (2 ** n) <= quad
    # lower bounds from boxes
    assert [core.lower_bound_from_boxes(n) for n in range(1, 9)] == [2, 6, 12, 36, 72, 216, 432, 1296]
    # verdicts: n=1 exact 2; Pauli obstructed 1..5; trivial only 1
    wed = core.verdict_table(8)
    assert wed[0]["trivial_upper"] == 2 and wed[0]["pauli_upper"] == 2
    assert [w["pauli_triggered_by_upper"] for w in wed] == [True, True, True, True, True, False, False, False]
    assert [w["trivial_triggered_by_upper"] for w in wed] == [True] + [False] * 7


def test_support_flattening_and_cut_ranks_independent():
    # dense exact n=1 flattening ranks across all 14 labelled cuts
    T = _tensor("trivial", 1)
    D = 4
    for mask in range(1, 15):
        A = [p for p in range(4) if (mask >> p) & 1]
        B = [p for p in range(4) if not ((mask >> p) & 1)]
        rows = sorted({tuple(k[p] for p in A) for k in T})
        cols = sorted({tuple(k[p] for p in B) for k in T})
        M = [[Fraction(0)] * len(cols) for _ in rows]
        ri = {r: i for i, r in enumerate(rows)}
        ci = {c: i for i, c in enumerate(cols)}
        for k, v in T.items():
            M[ri[tuple(k[p] for p in A)]][ci[tuple(k[p] for p in B)]] += v
        rank = core.rank_fraction(M)
        expect = D * D if (len(A) == 2 and len(B) == 2 and mask not in (3, 12)) else D
        assert rank == expect, (mask, rank, expect)
    # n=1 exact reduced marginal and crossing Gram
    rho0 = [[Fraction(0)] * D for _ in range(D)]
    for k1, v1 in T.items():
        for k2, v2 in T.items():
            if k1[1] == k2[1] and k1[2] == k2[2] and k1[3] == k2[3]:
                rho0[k1[0]][k2[0]] += v1 * v2
    assert rho0 == [[Fraction(D if i == j else 0) for j in range(D)] for i in range(D)]
    # cut {0,2}: rho_{02} is identity 16x16 (weighted permutation flattening)
    rows = sorted({(k[0], k[2]) for k in T})
    cols = sorted({(k[1], k[3]) for k in T})
    assert len(rows) == len(cols) == 16
    M = [[Fraction(0)] * 16 for _ in range(16)]
    ri = {r: i for i, r in enumerate(rows)}
    ci = {c: i for i, c in enumerate(cols)}
    for k, v in T.items():
        M[ri[(k[0], k[2])]][ci[(k[1], k[3])]] += v
    G = [[sum(M[i][t] * M[j][t] for t in range(16)) for j in range(16)] for i in range(16)]
    assert core.rank_fraction(G) == 16
    # weighted permutation => Gram is the 16x16 identity (trace 16 = norm^2)
    assert G == [[Fraction(1 if i == j else 0) for j in range(16)] for i in range(16)]
    assert sum(G[i][i] for i in range(16)) == 16
    # Pauli n=2 box diagonal coefficients
    T2 = _tensor("pauli", 2)
    sel = core.BOX_N2_TRIVIAL
    coeffs = [T2[(sel[0][p], sel[1][p], sel[2][p], sel[3][p])] for p in range(6)]
    assert [int(c) for c in coeffs] == [1, 1, 1, -1, -1, 1]
    for p in range(6):
        assert sel[0][p] ^ sel[1][p] == sel[2][p] == sel[3][p]


def test_fourier_characterization_trivial_n1_independent():
    D = 4
    sel = core.BOX_N1
    r = 2
    F = []
    for i in range(4):
        rows = []
        for p in range(r):
            row = [Fraction(1) if sel[i][p] == a else Fraction(0) for a in range(D)]
            rows.append([sum(row[a] * _chi(u, a) for a in range(D)) for u in range(D)])
        F.append(rows)
    X, Y, Z, W = F
    # (F) identity on all r^4 entries
    for p, q, s, t in product(range(r), repeat=4):
        val = Fraction(0)
        for u in range(D):
            tu = sum(Z[s][v] * W[t][v ^ u] for v in range(D))
            val += X[p][u] * Y[q][u] * tu
        val /= Fraction(D * D)
        assert val == (Fraction(1) if p == q == s == t else Fraction(0))
    # Psi(alpha_st) = 64 delta_st E_ss at n=1 witness
    M_eta = {}
    for eta in range(D):
        M_eta[eta] = [[sum(_chi(eta, u) * X[p][u] * Y[q][u] for u in range(D))
                       for q in range(r)] for p in range(r)]
    tZ = [[sum(_chi(eta, v) * Z[s][v] for v in range(D)) for eta in range(D)] for s in range(r)]
    tW = [[sum(_chi(eta, w) * W[t][w] for w in range(D)) for eta in range(D)] for t in range(r)]
    for s in range(r):
        for t in range(r):
            mat = [[sum(tZ[s][eta] * tW[t][eta] * M_eta[eta][p][q] for eta in range(D))
                    for q in range(r)] for p in range(r)]
            # expected: 64 * delta_{st} * E_{ss}
            want = [[Fraction(64) if (s == t and p == s and q == s) else Fraction(0)
                     for q in range(r)] for p in range(r)]
            assert mat == want, (s, t, mat)


def test_character_support_lemma_and_minor_identity_independent():
    # character support lemma on D=4 with the 8 Gaussian-integer coefficients
    grid = [(1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)]
    D = 4
    for k in (1, 2, 3):
        for subset in product(range(D), repeat=k):
            if len(set(subset)) != k:
                continue
            for coeffs in product(grid, repeat=k):
                supp = 0
                for u in range(D):
                    re = 0
                    im = 0
                    for c, (cr, ci) in zip(subset, coeffs):
                        sgn = _chi(c, u)
                        re += cr * sgn
                        im += ci * sgn
                    if re != 0 or im != 0:
                        supp += 1
                assert supp >= D // 2
    # minor identity on a sample grid at D=4
    a, b, c = 1, 2, 0
    for (u_a, v_a) in [(1, 1), (2, -1)]:
        for (u_b, v_b) in [(1, -1), (-1, 2)]:
            for (mu2, n11, n22, n12, n21) in [(1, 1, 1, 1, 1), (2, 1, 2, 1, 2)]:
                def cmul(x, y):
                    r = {}
                    for k1, x1 in x.items():
                        for k2, y2 in y.items():
                            kk = k1 ^ k2
                            r[kk] = r.get(kk, Fraction(0)) + x1 * y2
                    return {kk: vv for kk, vv in r.items() if vv != 0}

                def cadd(x, y, sy=Fraction(1)):
                    r = dict(x)
                    for kk, vv in y.items():
                        r[kk] = r.get(kk, Fraction(0)) + sy * vv
                    return {kk: vv for kk, vv in r.items() if vv != 0}

                p = {a: Fraction(u_a), b: Fraction(u_b)}
                q = {a: Fraction(v_a), b: Fraction(v_b)}
                F = cmul(cadd(p, q, Fraction(n11)), cadd({c: Fraction(mu2)}, q, Fraction(n22)))
                F = cadd(F, cmul(q, q), -Fraction(n12 * n21))
                assert F.get(a ^ c, Fraction(0)) == Fraction(mu2) * (Fraction(u_a) + Fraction(n11) * Fraction(v_a))
                assert F.get(b ^ c, Fraction(0)) == Fraction(mu2) * (Fraction(u_b) + Fraction(n11) * Fraction(v_b))


def test_pauli_algebra_and_analytic_bias_independent():
    # Pauli products
    I = [[1, 0], [0, 1]]
    X = [[0, 1], [1, 0]]
    Z = [[1, 0], [0, -1]]
    P = []
    for A in range(4):
        M = [[1, 0], [0, 1]]
        if A & 1:
            M = [[M[i][0] * X[0][j] + M[i][1] * X[1][j] for j in range(2)] for i in range(2)]
        if (A >> 1) & 1:
            M = [[M[i][0] * Z[0][j] + M[i][1] * Z[1][j] for j in range(2)] for i in range(2)]
        P.append(M)
    for A in range(4):
        for B in range(4):
            sign = -1 if ((((A >> 1) & 1) * (B & 1)) & 1) else 1
            M = [[sum(P[A][i][k] * P[B][k][j] for k in range(2)) for j in range(2)] for i in range(2)]
            assert M == [[sign * P[A ^ B][i][j] for j in range(2)] for i in range(2)]
    # analytic rank n=1 p=3 trivial bias (independent convolution sum)
    p = 3
    D = 4
    total = Fraction(0)
    for x in product(range(p), repeat=D):
        for y in product(range(p), repeat=D):
            supp = 0
            for c in range(D):
                val = 0
                for a in range(D):
                    val += x[a] * y[a ^ c]
                if val % p:
                    supp += 1
            total += Fraction(1, p ** supp)
    bias = total / Fraction(p ** (2 * D))
    assert bias == Fraction(81649, 531441)
    beta4 = Fraction(1) - Fraction(2 ** 3, 3 ** 3)
    assert bias < beta4 ** D
    # pauli bias p=3 via h-weighted rank sum
    def rank_mod(M, p):
        M = [[x % p for x in row] for row in M]
        r = 0
        m = len(M[0])
        for c in range(m):
            piv = None
            for i in range(r, len(M)):
                if M[i][c] % p:
                    piv = i
                    break
            if piv is None:
                continue
            M[r], M[piv] = M[piv], M[r]
            inv = pow(M[r][c], p - 2, p)
            M[r] = [(x * inv) % p for x in M[r]]
            for i in range(len(M)):
                if i != r and M[i][c] % p:
                    f = M[i][c]
                    M[i] = [(M[i][j] - f * M[r][j]) % p for j in range(m)]
            r += 1
        return r

    tot = Fraction(0)
    for h in product(range(p), repeat=D):
        w = 1
        for hc in h:
            w *= (2 * p - 1) if hc == 0 else (p - 1)
        M = []
        for A in range(D):
            row = []
            for B in range(D):
                alpha = -1 if ((((A >> 1) & 1) * (B & 1)) & 1) else 1
                row.append((alpha * h[A ^ B]) % p)
            M.append(row)
        tot += Fraction(w, p ** rank_mod(M, p))
    bp = tot / Fraction(p ** (2 * D))
    assert bp == Fraction(23803, 177147)
    assert bp < beta4 ** D
