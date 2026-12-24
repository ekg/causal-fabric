"""Tests for Round-18 audit lane `round18_q2_audit`."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from itertools import combinations, permutations, product
from pathlib import Path

from experiments.round18_q2_audit import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_q2_audit"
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


def _ast_float_or_forbidden(path):
    tree = ast.parse(path.read_text())
    floats = []
    bad_imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (float, complex)):
            floats.append(node.value)
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] in {
                        "numpy", "scipy", "random", "time", "datetime", "math"}:
                    bad_imports.append(a.name)
        if isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if mod.split(".")[0] in {
                    "numpy", "scipy", "random", "time", "datetime", "math"}:
                bad_imports.append(mod)
    return floats, bad_imports


# Independent exact helpers (do not call core for recomputations below).

def _rank(rows):
    if not rows:
        return 0
    M = [[Fraction(x) for x in row] for row in rows]
    m, n = len(M), len(M[0])
    r = 0
    for c in range(n):
        p = None
        for i in range(r, m):
            if M[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(r + 1, m):
            if M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def _det(A):
    n = len(A)
    M = [[Fraction(x) for x in row] for row in A]
    d = Fraction(1)
    for c in range(n):
        p = None
        for i in range(c, n):
            if M[i][c] != 0:
                p = i
                break
        if p is None:
            return Fraction(0)
        if p != c:
            M[c], M[p] = M[p], M[c]
            d = -d
        pv = M[c][c]
        d *= pv
        M[c] = [x / pv for x in M[c]]
        for i in range(c + 1, n):
            if M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[c][j] for j in range(n)]
    assert d.denominator == 1
    return d.numerator


def _mm(A, B):
    return [[sum(A[i][t] * B[t][j] for t in range(len(B)))
             for j in range(len(B[0]))] for i in range(len(A))]


def _tr(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def _kron(A, B):
    nb = len(B)
    return [[A[i // nb][j // nb] * B[i % nb][j % nb]
             for j in range(len(A) * len(B))]
            for i in range(len(A) * len(B))]


def _omega(a, b):
    return -1 if (((a >> 1) & 1) * (b & 1)) % 2 else 1


def _slice_S(c):
    S = [[0] * 4 for _ in range(4)]
    for a in range(4):
        S[a][a ^ c] = _omega(a, a ^ c)
    return S


def _slice_geom(a):
    M = [[0] * 4 for _ in range(4)]
    for b in range(4):
        M[b][a ^ b] = _omega(a, b)
    return M


def _inv(A):
    n = len(A)
    aug = [[Fraction(A[i][j]) for j in range(n)] +
           [Fraction(1 if i == j else 0) for j in range(n)]
           for i in range(n)]
    for c in range(n):
        p = next(i for i in range(c, n) if aug[i][c] != 0)
        aug[c], aug[p] = aug[p], aug[c]
        pv = aug[c][c]
        aug[c] = [x / pv for x in aug[c]]
        for i in range(n):
            if i != c and aug[i][c] != 0:
                f = aug[i][c]
                aug[i] = [aug[i][j] - f * aug[c][j] for j in range(2 * n)]
    return [[aug[i][n + j] for j in range(n)] for i in range(n)]


def _flat_rank(T, dims, mask):
    legs = list(range(len(dims)))
    row_legs = [i for i in legs if (mask >> i) & 1]
    col_legs = [i for i in legs if not ((mask >> i) & 1)]
    rd = 1
    for i in row_legs:
        rd *= dims[i]
    cd = 1
    for i in col_legs:
        cd *= dims[i]
    M = [[0] * cd for _ in range(rd)]
    for idx, tup in enumerate(product(*[range(d) for d in dims])):
        if T[idx] == 0:
            continue
        ri = 0
        for i in row_legs:
            ri = ri * dims[i] + tup[i]
        ci = 0
        for i in col_legs:
            ci = ci * dims[i] + tup[i]
        M[ri][ci] += T[idx]
    return _rank(M)


def test_results_schema_manifest_and_determinism():
    assert RESULTS["lane"] == "round18_q2_audit"
    assert RESULTS["owner"] == "round18-q2-audit"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18Q2AUD-"
    assert RESULTS["command"] == "python3 -m experiments.round18_q2_audit.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_q2_audit.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_q2_audit.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 10
    assert MANIFEST["claim_count"] == 14
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]
    assert rebuilt == data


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
        assert r[0].startswith("R18Q2AUD-")
        assert r[7] == "round18-q2-audit"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    assert "Fraction(" not in json.dumps(RESULTS)
    for rel in [
        "experiments/round18_q2_audit/core.py",
        "experiments/round18_q2_audit/sections.py",
        "experiments/round18_q2_audit/run_all.py",
        "tests/test_round18_q2_audit.py",
    ]:
        floats, bad_imports = _ast_float_or_forbidden(ROOT / rel)
        assert not floats, (rel, floats)
        assert not bad_imports, (rel, bad_imports)
    for rel in [
        "experiments/round18_q2_audit/core.py",
        "experiments/round18_q2_audit/sections.py",
        "experiments/round18_q2_audit/run_all.py",
    ]:
        text = (ROOT / rel).read_text()
        for forbidden in ["experiments.round18_q2_proof",
                          "experiments.round18_q2_adv",
                          "experiments.round18_geometry_compression",
                          "experiments.round17_"]:
            assert ("import " + forbidden) not in text
            assert ("from " + forbidden) not in text


def test_startup_provenance_and_target_reconciliation():
    prim = RESULTS["startup_web_search"]["primary"]
    assert [p["key"] for p in prim] == ["CVZ1709", "WZ2025", "Strassen1987"]
    assert prim[0]["arxiv"] == "arXiv:1709.07851v3"
    assert "Section 1.1" in prim[0]["used"]
    assert prim[1]["doi"] == "10.1090/bull/1880"
    assert "Theorem 4.22" in prim[1]["used"]
    assert prim[2]["doi"] == "10.1515/crll.1987.375-376.406"
    qh = RESULTS["startup_web_search"]["quote_sha256"]
    assert all(len(v) == 64 for v in qh.values())
    for k, quote in RESULTS["startup_web_search"]["quotes"].items():
        assert hashlib.sha256(quote.encode()).hexdigest() == qh[k]

    recon = RESULTS["target_snapshot"]["reconciliation"]
    assert recon["q2_proof_committed_at_audit_base"]
    assert recon["q2_adv_notes_mentions_uncommitted"]
    assert recon["all_three_commit_Q_T_pauli_eq_2"]
    assert recon["reconciled_now"]
    for lane in ("round18_q2_proof", "round18_q2_adv",
                 "round18_geometry_compression"):
        rec = RESULTS["target_snapshot"]["manifest_integrity"][lane]
        assert rec["manifest_results_sha256_matches"]
        assert rec["manifest_results_bytes_matches"]
    committed = RESULTS["target_snapshot"]["committed_data_checks"]
    assert committed["R17K4_claims_mention_Q_T_trivial_eq_2"]
    assert committed["R17K4_claims_mention_Q_T_pauli_in_2_3"]
    assert committed["R17PAULI_claims_mention_9_over_2_4_3"]


def test_structural_box_and_literal_equality_recomputed():
    T = []
    Ttr = []
    for a, b, c, d in product(range(4), repeat=4):
        T.append(_omega(a, b) if (c == (a ^ b) and d == (a ^ b)) else 0)
        Ttr.append(1 if (c == (a ^ b) and d == (a ^ b)) else 0)
    terms = [(tup, T[i]) for i, tup in enumerate(product(range(4), repeat=4))
             if T[i] != 0]
    assert len(terms) == 16
    assert sum(1 for _, c in terms if c == 1) == 12
    assert sum(1 for _, c in terms if c == -1) == 4
    masks = [1, 3, 5, 7, 9, 11, 13]
    assert [_flat_rank(T, (4, 4, 4, 4), m) for m in masks] == [4, 4, 16, 4, 16, 4, 4]
    assert [_flat_rank(Ttr, (4, 4, 4, 4), m) for m in masks] == [4, 4, 16, 4, 16, 4, 4]
    assert [_flat_rank(T, (4, 4, 4, 4), m) for m in (1, 2, 4, 8)] == [4, 4, 4, 4]
    U3 = [1 if len(set(tup)) == 1 else 0
          for tup in product(range(3), repeat=4)]
    assert [_flat_rank(U3, (3, 3, 3, 3), m) for m in (1, 2, 4, 8)] == [3, 3, 3, 3]

    subsets = ([0, 1], [0, 2], [0, 3], [0, 3])
    maps = [{0: 0, 1: 1}, {0: 0, 2: 1}, {0: 0, 3: 1}, {0: 0, 3: 1}]
    inside = []
    for (a, b, c, d), coeff in terms:
        if a in subsets[0] and b in subsets[1] and c in subsets[2] and d in subsets[3]:
            inside.append([a, b, c, d, coeff])
    assert sorted(inside) == [[0, 0, 0, 0, 1], [1, 2, 3, 3, 1]]
    restricted = {}
    for i, tup in enumerate(product(range(4), repeat=4)):
        if T[i] == 0:
            continue
        mapped = []
        alive = True
        for party in range(4):
            if tup[party] in maps[party]:
                mapped.append(maps[party][tup[party]])
            else:
                alive = False
                break
        if alive:
            key = tuple(mapped)
            restricted[key] = restricted.get(key, 0) + T[i]
    assert restricted == {(0, 0, 0, 0): 1, (1, 1, 1, 1): 1}
    assert RESULTS["structural"]["box_lower_bound"]["ok"]

    S = [_slice_S(c) for c in range(4)]
    Wstd = []
    for a in range(2):
        for b in range(2):
            E = [[1 if (i, j) == (a, b) else 0 for j in range(2)]
                 for i in range(2)]
            Wstd.append(_kron([[1, 0], [0, 1]], E))
    assert _rank([[x for row in M for x in row] for M in S + Wstd]) > 4
    assert _rank([[x for row in M for x in row] for M in S]) == 4
    assert _rank([[x for row in _slice_geom(a) for x in row]
                  for a in range(4)]) == 4
    W = [_kron([[1, 0], [0, 1]], [[1, 0], [0, 1]]),
         _kron([[1, 0], [0, 1]], [[0, 1], [1, 0]]),
         _kron([[0, 1], [1, 0]], [[1, 0], [0, -1]]),
         _kron([[0, 1], [1, 0]], [[0, -1], [1, 0]])]
    M2I = [_kron([[1, 0], [0, 1]], [[1, 0], [0, 1]]),
           _kron([[0, 1], [1, 0]], [[1, 0], [0, 1]]),
           _kron([[1, 0], [0, -1]], [[1, 0], [0, 1]]),
           _kron([[0, -1], [1, 0]], [[1, 0], [0, 1]])]
    assert _rank([[x for row in M for x in row] for M in W + M2I]) > 4
    assert not RESULTS["structural"]["literal_raw_basis_equality_tests"][
        "q2_proof_S_space_vs_W_std"]["literal_equality"]


def test_slice_normal_form_and_rank_spectrum_recomputed():
    I = [[1, 0], [0, 1]]
    Z = [[1, 0], [0, -1]]
    X = [[0, 1], [1, 0]]
    ZX = [[0, 1], [-1, 0]]
    Xs = [I, Z, X, ZX]
    for a in range(4):
        for b in range(4):
            assert _mm(Xs[a], Xs[b]) == [
                [_omega(a, b) * x for x in row] for row in Xs[a ^ b]]
    S = [_slice_S(c) for c in range(4)]
    Q0 = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, 1, -1, 0]]
    Q1s = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, -1, 1, 0]]
    assert _det(Q0) == 4 and _det(Q1s) == -4
    for c in range(4):
        assert _mm(_mm(_tr(Q0), S[c]), Q1s) == [
            [2 * x for x in row] for row in _kron(Xs[c], I)]

    M = [_slice_geom(a) for a in range(4)]
    P = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, -1, 1, 0]]
    assert _det(P) == -4
    Pinv = _inv(P)
    rhos = [I, [[1, 0], [0, -1]], [[0, 1], [1, 0]], [[0, -1], [1, 0]]]
    for a in range(4):
        assert [[Fraction(x) for x in row]
                for row in _mm(_mm(Pinv, M[a]), P)] == [
            [Fraction(x) for x in row] for row in _kron(I, rhos[a])]

    CZ = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, -1]]
    W = [_kron(I, I), _kron(I, X), _kron(X, Z), _kron(X, [[0, -1], [1, 0]])]
    assert all(_mm(S[c], CZ) == W[c] for c in range(4))
    K = [[-1, 1, -1, -1], [0, 1, 0, -1], [1, -1, -1, -1], [1, 0, -1, 0]]
    Tb = [_kron(I, I), _kron(X, I), _kron(Z, I),
          _kron([[0, -1], [1, 0]], I)]
    assert _det(K) == 4
    assert all(_mm(K, W[i]) == _mm(Tb[i], K) for i in range(4))

    # Grid rank tallies and symbolic det identity check at integer samples.
    from collections import Counter
    cntS = Counter()
    cntM = Counter()
    for coeffs in product((-1, 0, 1), repeat=4):
        MS = [[sum(coeffs[t] * S[t][i][j] for t in range(4))
               for j in range(4)] for i in range(4)]
        MM = [[sum(coeffs[t] * M[t][i][j] for t in range(4))
               for j in range(4)] for i in range(4)]
        cntS[_rank(MS)] += 1
        cntM[_rank(MM)] += 1
    assert cntS == {0: 1, 2: 32, 4: 48}
    assert cntM == {0: 1, 2: 32, 4: 48}
    assert RESULTS["slice_normal_form"]["rank_spectrum"]["symbolic"]["all_ok"]
    assert RESULTS["slice_normal_form"]["finite_field_rank_distributions"]["all_closed_forms_ok"]


def test_orthogonality_case_and_coset_counts_recomputed():
    vecs2 = [(1, 0), (0, 1), (1, 1)]

    def dot2(a, b):
        return (a[0] * b[0] + a[1] * b[1]) % 2

    tot = off = zero = exc = 0
    for b1, b2, b3, d1, d2, d3 in product(vecs2, repeat=6):
        tot += 1
        bs, ds = [b1, b2, b3], [d1, d2, d3]
        if all(dot2(bs[p], ds[q]) == 0 for p in range(3) for q in range(3)
               if p != q):
            off += 1
            if all(dot2(bs[p], ds[q]) == 0 for p in range(3) for q in range(3)):
                zero += 1
            else:
                exc += 1
    assert (tot, off, zero, exc) == (729, 3, 3, 0)
    assert RESULTS["orthogonality_lemma"]["F2_enumeration"]["ok"]
    assert RESULTS["orthogonality_lemma"]["F3_projective_line_enumeration"]["ok"]

    patterns = [pat for pat in product(range(4), repeat=4)
                if {1, 2, 3} <= set(pat)]
    assert len(patterns) == 60
    assert sum(1 for p in patterns if 0 in p) == 24
    assert sum(1 for p in patterns if 0 not in p) == 36
    assert all(1 in [p.count(q) for q in (1, 2, 3)] for p in patterns)

    E01 = [[0, 1], [0, 0]]
    E10 = [[0, 0], [1, 0]]
    E11 = [[0, 0], [0, 1]]
    assert [_rank(M) for M in (E01, E10, E11)] == [1, 1, 1]
    assert [M[0][0] for M in (E01, E10, E11)] == [0, 0, 0]
    assert _rank([[x for row in M for x in row]
                  for M in (E01, E10, E11)]) == 3

    A0 = [[1, 0], [0, 0]]
    A1 = [[0, 1], [0, 0]]
    A2 = [[0, 0], [1, 0]]
    assert [_rank(M) for M in (A0, A1, A2)] == [1, 1, 1]
    assert _rank([[x for row in M for x in row]
                  for M in (A0, A1, A2)]) == 3
    sumA = [[A0[i][j] + A1[i][j] + A2[i][j] for j in range(2)]
            for i in range(2)]
    assert _det(sumA) == -1 and _rank(sumA) == 2

    ordered = 0
    sizes = {}
    for s0 in range(1, 16):
        for s1 in range(1, 16):
            if s0 & s1:
                continue
            for s2 in range(1, 16):
                if (s0 | s1) & s2:
                    continue
                ordered += 1
                key = tuple(sorted((bin(s0).count("1"), bin(s1).count("1"),
                                    bin(s2).count("1")), reverse=True))
                sizes[key] = sizes.get(key, 0) + 1
    assert ordered == 60
    assert sizes[(1, 1, 1)] == 24 and sizes[(2, 1, 1)] == 36

    coset = RESULTS["case_analysis"]["q2_adv_coset_enumeration"]
    assert coset["configurations"] == 72
    assert coset["all_invertible_coset_count_distribution"] == {"2": 72}
    assert coset["total_all_invertible_cosets"] == 144
    assert coset["all_invertible_positions_equal_singleton_block_indices"]
    assert coset["coset_rule_det_D_plus_lambda_R_linear_in_lambda"]
    assert coset["all_ok"]
    assert core._coset_enumeration()["all_ok"]


def test_gf3_compression_and_negative_control_recomputed():
    g = RESULTS["geometry_compression_gf3"]
    assert g["num_kernel_lines"] == 40
    assert g["classes_checked"] == 1600
    assert g["dim_histogram"] == {"3": 64, "4": 1536}
    assert g["max_diagonal_rank_one_batch_histogram"] == {
        "0": 576, "1": 768, "2": 256}
    assert g["diagonal_3space_count"] == 0
    assert g["all_ok"]
    assert core.compression_gf3_report()["all_ok"]

    neg = RESULTS["rational_negative_control"]
    assert neg["P_rank"] == 3 and neg["Q_rank"] == 3
    assert neg["image_dim"] == 4
    assert neg["left_factor_span_rank"] == 2
    assert neg["right_factor_span_rank"] == 2
    assert neg["three_independent_rank_one_matrices_found"]
    assert not neg["diagonal_3space_present_in_scanned_grid"]
    assert neg["ok"]


def test_verdict_ledger_discrepancies_and_open_ledger():
    ledger = RESULTS["verdict_ledger"]
    assert len(ledger["entries"]) == 19
    assert ledger["counts"] == {"confirmed": 10, "qualified": 4,
                                "refuted": 2, "open": 3}
    assert ledger["all_ok"]
    assert {e["verdict"] for e in ledger["entries"]} == {
        "confirmed", "qualified", "refuted", "open"}
    disc = RESULTS["discrepancy_register"]
    assert len(disc) == 8
    assert [d["id"] for d in disc] == ["AUD-D%02d" % i for i in range(1, 9)]
    assert all(d["finding"].strip() for d in disc)
    assert len(RESULTS["open_and_residual"]["open_problems"]) >= 6
    assert len(RESULTS["open_and_residual"]["residual_risks"]) >= 5
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 10
    assert all(c["ok"] for c in checks)
    assert RESULTS["summary"]["all_checks_passed"] is True
    assert RESULTS["summary"]["failed_checks"] == []
