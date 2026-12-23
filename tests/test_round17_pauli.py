"""Tests for Round-17 Wave-9 lane `round17_pauli`."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_pauli import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_pauli"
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


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round17_pauli"
    assert RESULTS["owner"] == "round17-pauli"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17PAULI-"
    assert RESULTS["command"] == "python3 -m experiments.round17_pauli.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_pauli.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round17_pauli.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["claim_count"] == 19
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 19
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0].startswith("R17PAULI-")
        assert r[7] == "round17-pauli"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    assert "Fraction(" not in json.dumps(RESULTS)
    for rel in ["experiments/round17_pauli/core.py",
                "experiments/round17_pauli/sections.py",
                "experiments/round17_pauli/run_all.py",
                "tests/test_round17_pauli.py"]:
        floats, bad_imports = _ast_float_or_forbidden(ROOT / rel)
        assert not floats, rel
        assert not bad_imports, (rel, bad_imports)
    for rel in ["experiments/round17_pauli/core.py",
                "experiments/round17_pauli/sections.py",
                "experiments/round17_pauli/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round17_pauli/core.py",
                "experiments/round17_pauli/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    # notes record startup response ids and primary source URLs
    notes = (LANE / "notes.md").read_text()
    assert "my0ol1mon1tv61" in notes
    assert "https://arxiv.org/abs/1605.08416" in notes
    assert "https://arxiv.org/abs/1709.07851" in notes
    assert "Definition 1" in notes and "Theorem 1" in notes


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 10
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_tensor_powers_sign_tables_and_cocycle_identity():
    for kind in core.KINDS:
        T1 = core.twisted_tensor(1, kind)
        T2 = core.twisted_tensor(2, kind)
        assert len(T1) == 16 and len(T2) == 256
        assert core.tensor_product(T1, T1, 4, 4) == T2
        assert all((k[0] ^ k[1]) == k[2] == k[3] for k in T2)
    assert sorted(core.twisted_tensor(1, "trivial").values()) == [1] * 16
    assert sorted(core.twisted_tensor(1, "pauli").values()) == [-1] * 4 + [1] * 12
    assert sorted(core.twisted_tensor(2, "trivial").values()) == [1] * 256
    assert sorted(core.twisted_tensor(2, "pauli").values()) == [-1] * 96 + [1] * 160
    s1 = core.sign_table_report(1)
    s2 = core.sign_table_report(2)
    assert s1["count_ones"] == 4 and s2["count_ones"] == 96
    assert s1["matrix"] == [[0, 0, 0, 0], [0, 0, 0, 0],
                            [0, 1, 0, 1], [0, 1, 0, 1]]
    assert len(s2["row_hex"]) == 16 and all(len(h) == 4 for h in s2["row_hex"])
    for n in (1, 2):
        for kind in core.KINDS:
            rep = core.cocycle_identity_report(n, kind)
            assert rep["valid"] and rep["violations"] == 0
    # q_alt coboundary identity exact on all 16 pairs
    for a in range(4):
        for b in range(4):
            f = lambda x: core.bits2(x)[0] * core.bits2(x)[1]
            assert core.phase_bit_1(a, b, "alternating") == (f(a) + f(b) + f(a ^ b)) % 2


def test_gauge_matching_full_support_and_rectangles():
    assert core.gauge_info([(0, 0), (1, 2)], 4, "pauli")["rank"] == 2
    assert core.gauge_info([(0, 0), (1, 2)], 4, "pauli")["q_in_gauge"]
    w = core.search_tricolored(2, 6, cap=2_000_000)["witness"]
    edges = [(t[0], t[1]) for t in w]
    gi = core.gauge_info(edges, 16, "pauli")
    assert gi["rank"] == 6 and gi["q_in_gauge"]
    fg1 = core.full_support_gauge_report(1, "pauli")["gauge"]
    fg2 = core.full_support_gauge_report(2, "pauli")["gauge"]
    assert fg1["rank"] == 8 and not fg1["q_in_gauge"]
    assert fg2["rank"] == 42 and not fg2["q_in_gauge"]
    assert core.full_support_gauge_report(1, "alternating")["gauge"]["q_in_gauge"]
    assert core.full_support_gauge_report(2, "alternating")["gauge"]["q_in_gauge"]
    rect = core.rectangle_gauge_table()
    assert rect["rectangle_count"] == 9
    assert rect["pauli_non_gaugeable_count"] == 1
    bad = rect["pauli_non_gaugeable_records"][0]
    assert bad["d"] == 3 and bad["d_prime"] == 3
    assert bad["pauli_holonomy_mod2"] == 1 and bad["gauge_rank"] == 3
    assert rect["alternating_non_gaugeable_count"] == 0
    assert all(r["alternating_in_gauge"] for r in rect["records"])


def test_n1_exhaustive_n2_capped_search_and_box_certificates():
    n1 = core.n1_exhaustive_box_max()
    assert n1["boxes_enumerated"] == 65536
    assert n1["distinct_matching_sets"] == 64
    assert n1["matchings_by_size"] == {"1": 16, "2": 48}
    assert n1["max_box_diagonal"] == 2
    r6 = core.search_tricolored(2, 6, cap=2_000_000)
    r7 = core.search_tricolored(2, 7, cap=2_000_000)
    assert r6["solutions_normalized"] == 672 and r6["nodes"] == 15470 and not r6["cap_hit"]
    assert r7["solutions_normalized"] == 0 and r7["nodes"] == 15470 and not r7["cap_hit"]
    subs1 = [[0, 1], [0, 2], [0, 3], [0, 3]]
    for kind in ("trivial", "pauli"):
        c1 = core.box_certificate(core.twisted_tensor(1, kind), (4, 4, 4, 4), subs1)
        assert c1["certified"] and c1["r"] == 2
    w = r6["witness"]
    subs2 = [sorted({t[i] for t in w}) for i in range(3)]
    subs2 = [subs2[0], subs2[1], subs2[2], subs2[2]]
    for kind in ("trivial", "pauli"):
        c2 = core.box_certificate(core.twisted_tensor(2, kind), (16, 16, 16, 16), subs2)
        assert c2["certified"] and c2["r"] == 6
        assert c2["scaled_coefficients_all_unit"]
        assert c2["no_extra_inside_terms"]


def test_tri_colored_constant_exact_arithmetic():
    c = core.tri_colored_constant_report()
    assert c["bracket_low"] == "3571652/1000000"
    assert c["bracket_high"] == "3571653/1000000"
    p, q = 3571652, 1000000
    assert 16 * p ** 3 < 729 * q ** 3 < 16 * (p + 1) ** 3
    assert c["strictly_above_sqrt6"] and c["strictly_below_4"]
    assert 729 ** 2 > 216 * 16 ** 2
    assert all(row["root_below_limit_exact"] for row in c["binomial_diagnostic_table"])
    # exact identity checks on the constant
    assert core.binomial(2, 0) == 1 and core.binomial(6, 2) == 15
    assert 15 * 16 < 729
    assert RESULTS["tri_colored_subrank"]["qtilde_intervals"]["identical_intervals"]
    assert not RESULTS["tri_colored_subrank"]["qtilde_intervals"]["exact_Qtilde_claimed"]


def test_profiles_balanced_rank_and_partial_transpose():
    Ttr = core.twisted_tensor(1, "trivial")
    Tpa = core.twisted_tensor(1, "pauli")
    Talt = core.twisted_tensor(1, "alternating")
    for T in (Ttr, Tpa, Talt):
        assert core.cut_profile(T) == [4, 4, 16, 4, 16, 4, 4]
        full = core.full_labelled_cut_report(T, 16)
        assert full["complement_pairs_equal"] and full["all_14_cuts_flat"]
        b = core.balanced_report(T, (4, 4, 4, 4))
        assert b["balanced"] and b["concise"] and b["norm2"] == 16
        assert b["gram_scalars"] == ["4"] * 4
        assert b["normalized_flat_eigenvalues"] == ["1/4"] * 4
        rb = core.tensor_rank_border_report(T)
        assert rb["exact_tensor_rank"] == 16 and rb["border_rank"] == 16
    tr_pt = core.partial_transpose_report(Ttr, (4, 4, 4, 4))
    pa_pt = core.partial_transpose_report(Tpa, (4, 4, 4, 4))
    al_pt = core.partial_transpose_report(Talt, (4, 4, 4, 4))
    for pt in (tr_pt, pa_pt, al_pt):
        assert pt["rho01_rank"] == 4
    assert tr_pt["partial_transposes"]["party0"]["rank"] == 4
    assert tr_pt["partial_transposes"]["party1"]["rank"] == 4
    assert pa_pt["partial_transposes"]["party0"]["rank"] == 16
    assert pa_pt["partial_transposes"]["party1"]["rank"] == 16
    assert al_pt["partial_transposes"]["party0"]["rank"] == 4
    expected = [1, -16, 96, -256, 256] + [0] * 12
    assert tr_pt["partial_transposes"]["party0"]["charpoly_high_to_low"] == expected
    assert al_pt["partial_transposes"]["party0"]["charpoly_high_to_low"] == expected
    assert pa_pt["partial_transposes"]["party0"]["charpoly_high_to_low"] != expected
    assert pa_pt["partial_transposes"]["party0"]["charpoly_integral"]


def test_group_algebras_and_cocycle_classification():
    alt = core.algebra_report("alternating")
    pa = core.algebra_report("pauli")
    assert alt["commutative"] and alt["centre_dimension"] == 4
    assert alt["all_basis_elements_square_to_e0"]
    assert alt["all_characters_verified"] and alt["algebra_type"].startswith("C^4")
    assert len(alt["characters_C4"]) == 4
    assert not pa["commutative"] and pa["centre_dimension"] == 1
    assert pa["pauli_representation"]["all_16_products_verified"]
    assert pa["pauli_representation"]["matrix_basis_rank"] == 4
    assert pa["algebra_type"] == "M_2(C)"
    cc = core.cocycle_classification_report()
    assert cc["normalized_cocycle_count"] == 16
    assert cc["normalized_cocycle_space_rank"] == 4
    assert cc["full_gauge_rank"] == 8
    assert cc["gauge_cocycle_intersection_dim"] == 1
    assert cc["gauge_class_count"] == 8
    assert cc["all_classes_size_2"]
    assert cc["pt_rank_split"] == {"4": 8, "16": 8}
    assert cc["all_classes_constant_pt_rank"]
    assert cc["class_count_pt_rank_4"] == 4 and cc["class_count_pt_rank_16"] == 4
    assert cc["coboundary_count_from_f0_zero"] == 2
    assert cc["q_alt_is_coboundary"] and not cc["q_pauli_is_coboundary"]
    assert cc["trivial_alt_same_class"] and not cc["trivial_pauli_same_class"]
    assert cc["q_alt_in_full_gauge"] and not cc["q_pauli_in_full_gauge"]


def test_fourier_local_monomial_and_spectral_values():
    f = core.fourier_report()
    assert f["H4_squared_is_4I"]
    assert f["tensors"]["trivial"]["support_size"] == 16
    assert f["tensors"]["trivial"]["all_coefficients_16"]
    assert f["tensors"]["trivial"]["equals_16_times_permuted_trivial"]
    assert f["tensors"]["pauli"]["support_size"] == 64
    assert f["tensors"]["pauli"]["coefficient_counts"] == {"8": 48, "-8": 16}
    assert f["support_16_vs_64"]
    m = core.local_monomial_equivalence_report()
    assert m["support_preserving_local_permutation_tuples"] == 96
    assert m["pauli_gaugeable_count"] == 0
    assert m["alternating_gaugeable_count"] == 96
    assert not m["local_monomial_equivalence_trivial_pauli"]
    sp = core.asymptotic_slice_and_spectral_report()
    assert sp["support_marginals_uniform_on_4"]
    assert sp["gauge_point_values"] == [4, 4, 4, 4]
    assert sp["gauge_point_min"] == 4
    assert sp["singleton_quantum_functional_value"] == 4
    assert sp["asymptotic_slice_rank_over_C"] == 4
    # Rtilde = 16 exact via support/flattening squeeze in every power
    assert RESULTS["spectral_price"]["rtilde"].startswith("16 for both")
    assert RESULTS["open_ledger"]["open_ledger"]
    assert RESULTS["open_ledger"]["residual_risks"]


def test_sources_and_open_ledger_preserved():
    src = RESULTS["sources"]["primary"]
    keys = {s["key"] for s in src}
    assert {"KLEINBERG16", "CVZ17", "VZ26", "ALP26", "BCFLN26",
            "COMMITTED_SIBLINGS"} <= keys
    for s in src:
        assert s["url"] and s["version"]
    assert "1605.08416" in json.dumps(src)
    assert "Theorem 1" in json.dumps(src)
    assert len(RESULTS["open_ledger"]["open_ledger"]) >= 6
    assert len(RESULTS["open_ledger"]["residual_risks"]) >= 5
