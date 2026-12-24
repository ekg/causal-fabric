"""Tests for Round-18 lane `round18_coherent_construction`."""

from __future__ import annotations

import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_coherent_construction import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_coherent_construction"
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


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round18_coherent_construction"
    assert RESULTS["owner"] == "round18-coherent-construction"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18CCOH-"
    assert RESULTS["command"] == "python3 -m experiments.round18_coherent_construction.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_coherent_construction.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["claim_count"] == 12
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 12
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == "R18CCOH-%02d" % int(r[0].split("-")[1])
        assert r[7] == "round18-coherent-construction"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round18_coherent_construction/core.py",
                "experiments/round18_coherent_construction/sections.py",
                "experiments/round18_coherent_construction/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round18_coherent_construction/core.py",
                "experiments/round18_coherent_construction/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 10
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_tensor_power_support_and_coefficients_recomputed():
    for kind in ("trivial", "pauli"):
        for n in (1, 2):
            T, N = core.tensor_power(kind, n)
            assert N == 4 ** n
            assert len(T) == 16 ** n
            for A in range(N):
                for B in range(N):
                    C = A ^ B
                    key = (A, B, C, C)
                    assert key in T
                    want = Fraction(core.pauli_block_sign(A, B, n)) if kind == "pauli" else Fraction(1)
                    assert T[key] == want
    T, _ = core.tensor_power("pauli", 1)
    assert sum(1 for v in T.values() if v == 1) == 12
    assert sum(1 for v in T.values() if v == -1) == 4
    T, _ = core.tensor_power("pauli", 2)
    assert sum(1 for v in T.values() if v == 1) == 160
    assert sum(1 for v in T.values() if v == -1) == 96


def test_box_certificates_and_n1_maxima_recomputed():
    triv1, _ = core.tensor_power("trivial", 1)
    pauli1, _ = core.tensor_power("pauli", 1)
    triv2, _ = core.tensor_power("trivial", 2)
    pauli2, _ = core.tensor_power("pauli", 2)
    tg1, _ = core.group_tensor(1, "trivial")
    b2 = core.verify_box_restriction(triv1, [[0, 1], [0, 2], [0, 3], [0, 3]])
    assert b2["certified"] and b2["r"] == 2
    assert b2["diagonal_products"] == ["1", "1"]
    subs2 = [[0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
             [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11]]
    b6t = core.verify_box_restriction(triv2, subs2)
    b6p = core.verify_box_restriction(pauli2, subs2)
    assert b6t["certified"] and b6t["r"] == 6
    assert b6p["certified"] and b6p["r"] == 6
    assert sorted(b6p["coefficients"]) == ["-1", "-1", "-1", "1", "1", "1"]
    assert b6p["diagonal_products"] == ["1"] * 6
    assert b6t["diagonal_products"] == ["1"] * 6
    assert core.max_box_exhaustive(triv1, 4)["max_r"] == 2
    assert core.max_box_exhaustive(pauli1, 4)["max_r"] == 2
    assert core.max_box_exhaustive(tg1, 2)["max_r"] == 1


def test_reduction_and_n8_certificate_recomputed():
    triv2, _ = core.tensor_power("trivial", 2)
    subs2 = [[0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
             [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11]]
    red = core.reduction_certificate_from_box(triv2, subs2)
    assert red["verified"] and red["r"] == 6
    n8 = core.n8_character_certificate()
    assert n8["verification"]["equal_unit"] is True
    assert n8["verification"]["nonzero_entry_count"] == 4
    # independent direct verification of exact <4>_4
    N = 8
    p = [3, 5, 6, 7]
    pairs = [(0, 4), (1, 3), (6, 7), (2, 5)]
    lam = {0: Fraction(1, 16), 4: Fraction(1, 16),
           1: Fraction(-1, 16), 3: Fraction(-1, 16),
           6: Fraction(1, 16), 7: Fraction(1, 16),
           2: Fraction(-1, 16), 5: Fraction(1, 16)}
    P = [[Fraction(core.chi(pj, a)) for a in range(N)] for pj in p]
    A3 = [[Fraction(0)] * N for _ in range(4)]
    A4 = [[Fraction(0)] * N for _ in range(4)]
    for j, (c, c2) in enumerate(pairs):
        A3[j][c] = lam[c]
        A3[j][c2] = lam[c2]
        A4[j][c] = Fraction(1)
        A4[j][c2] = Fraction(1)
    T, _ = core.group_tensor(3, "trivial")
    out = {}
    for coord, val in T.items():
        colvec = [
            [P[row][coord[0]] for row in range(4)],
            [P[row][coord[1]] for row in range(4)],
            [A3[row][coord[2]] for row in range(4)],
            [A4[row][coord[3]] for row in range(4)],
        ]
        for idx in itertools.product(range(4), repeat=4):
            v = Fraction(val)
            for q in range(4):
                v *= colvec[q][idx[q]]
                if v == 0:
                    break
            if v != 0:
                out[idx] = out.get(idx, Fraction(0)) + v
    nz = {k: v for k, v in out.items() if v != 0}
    assert nz == {(j, j, j, j): Fraction(1) for j in range(4)}


def test_thresholds_endpoints_and_tightness_recomputed():
    tab = core.exact_threshold_table(8)
    assert [row["threshold_witness_r"] for row in tab] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    assert [row["bound_below_threshold"] for row in tab] == [True] * 6 + [False] * 2
    assert [row["bound_cube_below_monomial_cube"] for row in tab] == [True] * 6 + [False] * 2
    for n in range(1, 7):
        assert 2 ** (10 * n - 3) < 729 ** n
    assert not (2 ** (10 * 7 - 3) < 729 ** 7)
    ep = core.exact_endpoint_identities()
    assert ep["x6_gt_6_cubed"] and ep["x_lt_4"] and ep["x_gt_3"]
    for m in (1, 2):
        t = core.tightness_linear_check(m)
        assert t["no_injective_solution"] is True
        assert t["rank"] + t["nullity"] == t["unknowns"]


def test_caps_and_open_ledger():
    caps = RESULTS["parameters"]["caps"]
    assert caps["full_restriction_dim_max"] == 8
    assert caps["full_restriction_r_max"] == 4
    assert caps["tightness_m_max"] == 2
    assert caps["tensor_support_n_max"] == 3
    assert len(RESULTS["open_ledger"]) >= 6
    assert "OPEN" in RESULTS["ledger"]["coherent_advantage_status"]
    assert RESULTS["ledger"]["n1_exact_values"] == {"T_trivial": 2, "T_pauli": 2}
    assert RESULTS["ledger"]["n2_brackets"] == {"T_trivial": [6, 16], "T_pauli": [6, 12]}
