"""Tests for Round-18 lane `round18_q2_proof`."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

from experiments.round18_q2_proof import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_q2_proof"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _has_float(obj) -> bool:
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


# Independent exact helpers (do not call core for the recomputations below).

def _rank(rows):
    if not rows:
        return 0
    m, n = len(rows), len(rows[0])
    M = [[Fraction(x) for x in row] for row in rows]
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
        piv = M[r][c]
        M[r] = [x / piv for x in M[r]]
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
        piv = M[c][c]
        d *= piv
        M[c] = [x / piv for x in M[c]]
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


def _slice(c):
    S = [[0] * 4 for _ in range(4)]
    for a in range(4):
        S[a][a ^ c] = _omega(a, a ^ c)
    return S


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round18_q2_proof"
    assert RESULTS["owner"] == "round18-q2-proof"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18Q2P-"
    assert RESULTS["command"] == "python3 -m experiments.round18_q2_proof.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_q2_proof.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_q2_proof.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["claim_count"] == 11
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 11
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0].startswith("R18Q2P-")
        assert r[7] == "round18-q2-proof"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    assert "Fraction(" not in json.dumps(RESULTS)
    for rel in [
        "experiments/round18_q2_proof/core.py",
        "experiments/round18_q2_proof/sections.py",
        "experiments/round18_q2_proof/run_all.py",
        "tests/test_round18_q2_proof.py",
    ]:
        floats, bad_imports = _ast_float_or_forbidden(ROOT / rel)
        assert not floats, (rel, floats)
        assert not bad_imports, (rel, bad_imports)
    for rel in [
        "experiments/round18_q2_proof/core.py",
        "experiments/round18_q2_proof/sections.py",
        "experiments/round18_q2_proof/run_all.py",
    ]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments.round17" not in text
        assert "import experiments.round17" not in text


def test_structural_and_rank3_lemma_recomputed():
    # Recompute support/coefficients/flattening ranks independently.
    pauli = []
    for a, b, c, d in product(range(4), repeat=4):
        pauli.append(_omega(a, b) if (c == (a ^ b) and d == (a ^ b)) else 0)
    terms = []
    for idx, tup in enumerate(product(range(4), repeat=4)):
        if pauli[idx] != 0:
            terms.append((tup, pauli[idx]))
    assert len(terms) == 16
    plus = sum(1 for _, c in terms if c == 1)
    minus = sum(1 for _, c in terms if c == -1)
    assert plus == 12 and minus == 4
    assert RESULTS["structural"]["support_size_pauli"] == 16
    assert RESULTS["structural"]["pauli_coefficient_counts"] == {"1": 12, "-1": 4}

    def flat_rank(dense, dims, mask):
        row_legs = [i for i in range(4) if (mask >> i) & 1]
        col_legs = [i for i in range(4) if not ((mask >> i) & 1)]
        rd = 1
        for i in row_legs:
            rd *= dims[i]
        cd = 1
        for i in col_legs:
            cd *= dims[i]
        M = [[0] * cd for _ in range(rd)]
        for idx, tup in enumerate(product(*[range(d) for d in dims])):
            if dense[idx] == 0:
                continue
            ri = 0
            for i in row_legs:
                ri = ri * dims[i] + tup[i]
            ci = 0
            for i in col_legs:
                ci = ci * dims[i] + tup[i]
            M[ri][ci] += dense[idx]
        return _rank(M)

    for m in (1, 3, 5, 7, 9, 11, 13):
        assert flat_rank(pauli, (4, 4, 4, 4), m) == RESULTS["structural"][
            "pauli_canonical_flattening_ranks_masks_1_3_5_7_9_11_13"][str(m)]
    unit3 = [1 if a == b == c == d else 0
             for a, b, c, d in product(range(3), repeat=4)]
    assert [flat_rank(unit3, (3, 3, 3, 3), m) for m in (1, 2, 4, 8)] == [3, 3, 3, 3]
    assert [flat_rank(pauli, (4, 4, 4, 4), m) for m in (1, 2, 4, 8)] == [4, 4, 4, 4]
    assert RESULTS["structural"]["rank3_map_lemma"]["hypothesis_verified"]


def test_wedderburn_and_slice_normal_form_recomputed():
    I = [[1, 0], [0, 1]]
    Z = [[1, 0], [0, -1]]
    X = [[0, 1], [1, 0]]
    ZX = [[0, 1], [-1, 0]]
    Xs = [I, Z, X, ZX]
    for a in range(4):
        for b in range(4):
            lhs = _mm(Xs[a], Xs[b])
            rhs = [[_omega(a, b) * x for x in row] for row in Xs[a ^ b]]
            assert lhs == rhs
    assert _rank([[x for row in M for x in row] for M in Xs]) == 4
    viol = 0
    for a, b, c in product(range(4), repeat=3):
        if _omega(a, b) * _omega(a ^ b, c) != _omega(b, c) * _omega(a, b ^ c):
            viol += 1
    assert viol == 0
    Bmat = [[Xs[a][i // 2][i % 2] for a in range(4)] for i in range(4)]
    assert _det(Bmat) == 4

    Ss = [_slice(c) for c in range(4)]
    assert _rank([[x for row in S for x in row] for S in Ss]) == 4
    assert all(abs(_det(S)) == 1 for S in Ss)

    Q0 = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, 1, -1, 0]]
    Q1s = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, -1, 1, 0]]
    assert _det(Q0) == 4 and _det(Q1s) == -4
    for c in range(4):
        lhs = _mm(_mm(_tr(Q0), Ss[c]), Q1s)
        rhs = [[2 * x for x in row] for row in _kron(Xs[c], I)]
        assert lhs == rhs
    basis = []
    for p in range(2):
        for q in range(2):
            E = [[1 if (i, j) == (p, q) else 0 for j in range(2)] for i in range(2)]
            basis.append(_kron(E, I))
    assert _rank([[x for row in M for x in row] for M in basis]) == 4
    assert _rank([[x for row in M for x in row] for M in (basis + [_kron(Xc, I) for Xc in Xs])]) == 4
    assert RESULTS["slice_space"]["identity_Q0T_S_c_Q1scaled_equals_2_Xc_tensor_I2"]


def test_case_A_and_case_B_certificates_recomputed():
    # Case A label patterns.
    total = 0
    with_zero = 0
    without_zero = 0
    all_unique = True
    for z in product(range(4), repeat=4):
        if not ({1, 2, 3} <= set(z)):
            continue
        total += 1
        counts = [z.count(p) for p in (1, 2, 3)]
        if 1 not in counts:
            all_unique = False
        if 0 in z:
            with_zero += 1
        else:
            without_zero += 1
    assert (total, with_zero, without_zero, all_unique) == (60, 24, 36, True)
    assert RESULTS["case_A"]["valid_label_patterns_with_all_three_labels"] == 60
    assert RESULTS["case_A"]["every_valid_pattern_has_a_singleton_label"]

    # Sylvester example compression ranks with coordinate projections.
    A0 = [row[:] for row in [[1 if i == j else 0 for j in range(4)] for i in range(4)][:3]]
    A1 = A0
    ranks = [_rank(_mm(_mm(A0, _slice(c)), _tr(A1))) for c in range(4)]
    assert ranks == [3, 2, 2, 2]
    assert min(ranks) >= 2

    # Case B F2 orthogonality sanity check.
    vecs = [(1, 0), (0, 1), (1, 1)]

    def dot(a, b):
        return (a[0] * b[0] + a[1] * b[1]) % 2

    tot = 0
    offdiag = 0
    allzero = 0
    exceptions = 0
    for b1, b2, b3, d1, d2, d3 in product(vecs, repeat=6):
        tot += 1
        bs, ds = [b1, b2, b3], [d1, d2, d3]
        if all(dot(bs[p], ds[q]) == 0 for p in range(3) for q in range(3) if p != q):
            offdiag += 1
            if all(dot(bs[p], ds[q]) == 0 for p in range(3) for q in range(3)):
                allzero += 1
            else:
                exceptions += 1
    assert (tot, offdiag, allzero, exceptions) == (729, 3, 3, 0)
    f2 = RESULTS["case_B"]["orthogonality_lemma"]["F2_sanity_check"]
    assert f2["assignments_enumerated"] == 729
    assert f2["exceptions"] == 0

    # Rank-one spanning counterexample and nilpotent trace caveat.
    E01 = [[0, 1], [0, 0]]
    E10 = [[0, 0], [1, 0]]
    E11 = [[0, 0], [0, 1]]
    E00 = [[1, 0], [0, 0]]
    assert [_rank(M) for M in (E01, E10, E11)] == [1, 1, 1]
    assert [M[0][0] for M in (E01, E10, E11)] == [0, 0, 0]
    assert _rank([[x for row in M for x in row] for M in (E01, E10, E11)]) == 3
    assert (E00[0][0] + E00[1][1], E01[0][0] + E01[1][1]) == (1, 0)


def test_box_and_theorem_comparison_recomputed():
    A, B, C, D = [0, 1], [0, 2], [0, 3], [0, 3]
    inside = []
    for a in A:
        for b in B:
            for c in C:
                for d in D:
                    if c == (a ^ b) and d == (a ^ b):
                        inside.append((a, b, c, d, _omega(a, b)))
    inside.sort()
    assert inside == [(0, 0, 0, 0, 1), (1, 2, 3, 3, 1)]
    assert all(c == 1 for *_, c in inside)
    assert RESULTS["box_lower_bound"]["inside_support_terms_a_b_c_d_coeff"] == [
        [0, 0, 0, 0, 1], [1, 2, 3, 3, 1]
    ]
    assert RESULTS["box_lower_bound"]["matching"]
    assert RESULTS["box_lower_bound"]["restricted_equals_unit_tensor_2"]

    assert RESULTS["theorem"]["exact_value"] == 2
    assert RESULTS["theorem"]["verdict"] == "proved"
    assert RESULTS["theorem"]["upper_bound"]["proved"]
    assert RESULTS["theorem"]["lower_bound"]["proved"]
    comp = RESULTS["comparison"]
    assert comp["new_Q_T_pauli"] == 2
    assert comp["strict_improvement_over_committed_interval"]
    assert comp["compatible_with_committed_interval"]
    assert 9 ** 3 == 729 and 27 * 16 == 432 and 729 > 432
    assert comp["exact_cube_certificate_qtilde_above_3"]["strict_inequality"]


def test_proposed_audit_and_sources_and_all_checks():
    audit = RESULTS["proposed_case_B_audit"]
    assert len(audit["valid_parts"]) >= 3
    assert len(audit["gaps_and_caveats"]) >= 2
    assert audit["verdict_on_sketch"]
    cex = RESULTS["case_B"]["literal_rank_one_spanning_counterexample"]
    assert cex["all_rank_one"] and cex["all_annihilate_top_left_coefficient"]
    assert cex["span_dimension"] == 3 and cex["span_equals_top_left_zero_subspace"]
    nil = RESULTS["case_B"]["nilpotent_rank_one_normalization_caveat"]
    assert (nil["E00_trace"], nil["E01_trace"]) == (1, 0)

    prim = RESULTS["sources"]["primary"][0]
    assert prim["key"] == "CVZ1709"
    assert prim["arxiv"] == "arXiv:1709.07851v3"
    assert "1709.07851" in prim["url"]
    assert "Section 1.1" in prim["used"]
    assert prim["response_ids"] == ["my0rzcf39j4r3w", "my0rzo1cgu5ld1"]
    assert len(prim["pdf_text_sha256"]) == 64
    assert RESULTS["sources"]["failed_fetches"][0]["status"] == "failed_dns"
    assert len(RESULTS["open_ledger"]["open_problems"]) >= 5
    assert len(RESULTS["open_ledger"]["residual_risks"]) >= 5

    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 10
    assert all(c["ok"] for c in checks)
    assert RESULTS["summary"]["all_checks_passed"] is True
    assert RESULTS["summary"]["failed_checks"] == []
