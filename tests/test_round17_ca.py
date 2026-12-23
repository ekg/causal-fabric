"""Round-17 lane `ca` tests.

Exact integer / GF(2) / rational evidence only; no floating point is asserted as
a certificate.  Bounded finite screens are tested as scoped finite statements.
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

from experiments.round17_ca import core

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_ca"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round17_ca.py"

ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported",
                  "conjectural", "refuted"}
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
# Structural / provenance / schema
# ---------------------------------------------------------------------------


def test_ast_imports_only_stdlib_and_lane():
    allowed_lane = "experiments.round17_ca"
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("experiments.") or alias.name.startswith(allowed_lane), (
                        f"sibling import {alias.name} in {path.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert not mod.startswith("experiments.") or mod.startswith(allowed_lane), (
                    f"sibling from-import {mod} in {path.name}")
                for alias in node.names:
                    assert alias.name != "random", f"randomness import in {path.name}"


def test_no_float_literals_in_core_results(results):
    """Central claims are exact: scanning for float-typed JSON values is cheap."""
    def walk(node, path=""):
        if isinstance(node, float):
            raise AssertionError(f"float value at {path}")
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
    walk(results)


def test_manifest_hashes_match_committed_files():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round17_ca"
    assert manifest["owner"] == "round17-ca"
    assert manifest["round"] == 17
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round17_ca.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round17_ca.py"
    rp = LANE_DIR / manifest["results_file"]
    assert _sha256(rp) == manifest["results_sha256"]
    assert rp.stat().st_size == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), f"missing source {rel}"
        assert _sha256(p) == want, f"hash mismatch {rel}"
    assert "tests/test_round17_ca.py" in manifest["source_sha256"]
    assert "experiments/round17_ca/core.py" in manifest["source_sha256"]
    assert "experiments/round17_ca/notes.md" in manifest["source_sha256"]
    assert "experiments/round17_ca/claims.tsv" in manifest["source_sha256"]


def test_claims_ledger_schema():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert len(rows) == 16
    ids = [r["id"] for r in rows]
    assert ids == [f"{k:02d}" for k in range(1, 17)]
    for r in rows:
        assert r["status"] in ALLOWED_STATUS
        assert r["owner"] == "round17-ca"
        assert r["round"] == "17"
        assert r["claim"].strip() and r["evidence"].strip()
        assert r["strongest_objection"].strip()


def test_conventions_declare_fields_and_quantifiers(results):
    conv = results["conventions"]
    assert conv["rule_convention"] == "f_R(l,c,h) = (R >> (4*l+2*c+h)) & 1"
    assert "Q" in conv["amplitude_field"] and "GF(2)" in conv["amplitude_field"]
    assert conv["connectivity"].startswith("lambda(A) = r(A) + r(A^c) - r(E)")
    assert "Round-16" in conv["geometric_price"] and "conditional" in conv["geometric_price"]


# ---------------------------------------------------------------------------
# R17CA-01 / 02: spectral determinacy and matroid connectivity
# ---------------------------------------------------------------------------


def test_spectral_determinacy_certificates(results):
    sd = results["spectral_determinacy"]
    assert sd["all_checks_pass"] is True
    assert sd["cuts_checked"] == 3248
    assert sd["mismatches_rank_Q_vs_formula"] == 0
    assert sd["mismatches_gram_flat_identity"] == 0
    assert sd["mismatches_rank_GF2"] == 0
    assert sd["mismatches_matroid_connectivity_identity"] == 0
    assert sd["charpoly_mismatches"] == 0
    assert sd["charpoly_exact_spectrum_checks"] == 1216
    # cuts beyond the Round-16 scan range |A|<=N
    assert sd["cuts_with_absA_gt_N"] == 1136
    assert sd["cuts_with_absA_gt_N_mismatches"] == 0


def test_flat_spectrum_identity_small_case_direct():
    """Direct recomputation: rule 90 on the 3-ring, depth 1, one cut."""
    P = core.ring_transfer_matrix(90, 3, 1)
    entries = core.ring_spacetime_tensor(90, 3, 1)
    A = [0, 1, 2]  # x-legs only
    M = core.flatten_matrix(entries, 6, A, pad=True)
    G = core.gram(M)
    ok, c = core.is_flat_gram(G)
    lam = core.lambda_formula(P, 3, [0, 1, 2], [])
    assert ok and c == 1 << (3 - lam)
    assert core.rank_Q(M) == 1 << lam
    spec = core.normalized_spectrum_from_gram(G, 1 << 3)
    assert spec == [Fraction(1, 1 << lam)] * (1 << lam) + [Fraction(0)] * (8 - (1 << lam))
    assert core.entropy_bits_flat(lam) == lam


def test_connectivity_equals_matroid_rank_identity_direct():
    """lambda(A) = r(A)+r(A^c)-r(E) for every cut of rule 150 at N=4."""
    n = 4
    P = core.ring_transfer_matrix(150, n, 1)
    G = core.generator_matrix(P, n)
    r = core.matroid_rank_profile(G, 2 * n)
    lam_prof = core.connectivity_from_rank(r, 2 * n)
    for A in core.all_nontrivial_cuts(2 * n):
        I = [j for j in range(n) if (A >> j) & 1]
        J = [i for i in range(n) if (A >> (n + i)) & 1]
        assert lam_prof[A] == core.lambda_formula(P, n, I, J)


def test_cut_size_gt_N_formula_direct():
    """A cut with |A| > N must still satisfy the transfer formula (Round-16 only tested |A|<=N)."""
    n = 3
    P = core.ring_transfer_matrix(90, n, 1)
    entries = core.ring_spacetime_tensor(90, n, 1)
    A = [0, 1, 2, 3]  # x0,x1,x2,y0 -> |A| = 4 > N = 3
    I, J = [0, 1, 2], [0]
    lam = core.lambda_formula(P, n, I, J)
    M = core.flatten_matrix(entries, 2 * n, A, pad=True)
    assert core.rank_Q(M) == 1 << lam
    assert core.rank_gf2_matrix(M) == 1 << lam


# ---------------------------------------------------------------------------
# R17CA-03: affine rules equal their linear parts' spectra
# ---------------------------------------------------------------------------


def test_affine_equals_linear_spectra(results):
    s = results["affine_equals_linear_spectra"]
    assert s["all_checks_pass"] is True
    assert s["n_affine_rules"] == 16
    assert s["mismatches"] == 0
    assert set(s["affine_rules"]) == set(range(0, 256, 1)) - set(
        r for r in range(256) if not core.is_affine(r))
    # every affine rule's linear part is one of the eight linear rules
    for r in s["affine_rules"]:
        assert core.linear_part_rule(r) in core.LINEAR_RULES


def test_affine_spectrum_direct():
    """Rule 51 (affine complement of identity) has rule 204's spectra, not its tensor."""
    n = 3
    e_aff = core.ring_spacetime_tensor(51, n, 1)
    e_lin = core.ring_spacetime_tensor(204, n, 1)
    assert e_aff != e_lin  # different supports
    for A in core.half_cuts(2 * n):
        pos = [k for k in range(2 * n) if (A >> k) & 1]
        Ma = core.flatten_matrix(e_aff, 2 * n, pos, pad=False)
        Ml = core.flatten_matrix(e_lin, 2 * n, pos, pad=False)
        assert core.rank_Q(Ma) == core.rank_Q(Ml)
        assert core.charpoly_int(core.gram(Ma)) == core.charpoly_int(core.gram(Ml))


# ---------------------------------------------------------------------------
# R17CA-04: code duality
# ---------------------------------------------------------------------------


def test_duality_isospectral_certificates(results):
    s = results["duality_isospectral"]
    assert s["all_checks_pass"] is True
    assert s["subspace_mismatches"] == 0
    table = {r["n"]: r for r in s["subspace_duality"]}
    assert table[2]["subspace_count"] == 35
    assert table[3]["subspace_count"] == 1395
    assert s["subspace_cut_checks"] == 490 + 86490
    assert s["graph_code_mismatches"] == 0
    assert s["graph_code_invertible_checked"] == 174
    # rule 150 dual rule: never a shift or reflection of P, larger support
    for e in s["rule150_dual_rule_table"]:
        if not e.get("invertible", False):
            continue
        assert e["dual_identity_PtQ_eq_I"] is True
        assert e["lambda_profiles_equal"] is True
        assert e["Q_is_cyclic_shift_of_P"] is False
        assert e["Q_is_reflection_of_P"] is False
        assert max(e["Q_row_support_sizes"]) >= 3
        assert e["P_row_support_sizes"] if "P_row_support_sizes" in e else True


def test_duality_direct_small_instance():
    """Graph code duality C_P^perp = C_{(P^T)^{-1}} verified by orthogonality."""
    n = 3
    P = [0b011, 0b110, 0b100]
    Q = core.pinverse_gf2(core.ptranspose_gf2(P, n), n)
    assert Q is not None
    assert core.pmul_gf2(core.ptranspose_gf2(P, n), Q, n) == [1 << i for i in range(n)]
    # every codeword of C_P is orthogonal (GF(2)) to every codeword of C_Q
    for u in core.graph_code(P, n):
        for v in core.graph_code(Q, n):
            assert bin(u & v).count("1") % 2 == 0
    assert core.lambda_profile_formula(P, n, core.all_nontrivial_cuts(2 * n)) == \
        core.lambda_profile_formula(Q, n, core.all_nontrivial_cuts(2 * n))


# ---------------------------------------------------------------------------
# R17CA-05: rule-150 spectral periodicity
# ---------------------------------------------------------------------------


def test_rule150_periodicity(results):
    s = results["rule150_periodicity"]
    assert s["all_checks_pass"] is True
    table = {e["N"]: e for e in s["table"]}
    assert table[5]["order_d"] == 3
    assert table[7]["order_d"] == 7
    assert table[8]["order_d"] == 4
    assert table[10]["order_d"] == 6
    assert table[11]["order_d"] == 31
    assert table[13]["order_d"] == 21
    for N, e in table.items():
        assert e["invertible"] is True
        for pair in e["pairs"]:
            assert pair["lambda_profiles_equal"] is True
            if not pair.get("trivial_self_pair", False):
                assert pair["genuine_distinct_tensors"] is True


def test_rule150_period_direct_small():
    """N=5: P_150^2 equals the depth-1 tensor of the depth-2 rule; profiles match."""
    n = 5
    P = core.ring_transfer_matrix(150, n, 1)
    assert core.matrix_order_gf2(P, n) == 3
    P1 = core.transfer_matrix_pow(P, n, 1)
    P2 = core.transfer_matrix_pow(P, n, 2)
    assert P1 != P2
    cuts = core.all_nontrivial_cuts(2 * n)
    assert core.lambda_profile_formula(P1, n, cuts) == core.lambda_profile_formula(P2, n, cuts)


# ---------------------------------------------------------------------------
# R17CA-06: minimal radius-one depth
# ---------------------------------------------------------------------------


def test_minimal_depth_certificates(results):
    s = results["minimal_depth"]
    assert s["all_checks_pass"] is True
    rows = {(r["N"], r["T"]): r for r in s["rows"]}
    assert set(rows) == {(5, 1), (5, 2), (7, 1), (7, 2), (8, 1)}
    for (n, T), r in rows.items():
        assert r["target_min_radius1_depth"] == T
        assert r["partner_min_radius1_depth"] == r["order_d"] - T
        assert r["checks_pass"] is True
        assert r["matched_complete_spectra"] is True
    # the declared separation witness
    assert rows[(7, 1)]["partner_min_radius1_depth"] == 6
    assert rows[(7, 1)]["depth_ratio_partner_over_target"] == "6/1"


def test_minimal_depth_direct():
    """Rule 150 depth 1 at N=7 is not realizable by any radius-one rule at depth 1."""
    n = 7
    target = core.ring_spacetime_tensor(150, n, 1)
    for rule in range(256):
        assert core.ring_spacetime_tensor(rule, n, 1) != target or rule in (150, 105)
    assert core.ring_spacetime_tensor(150, n, 6) == core.ring_spacetime_tensor(105, n, 6)


# ---------------------------------------------------------------------------
# R17CA-07: Frobenius decimation
# ---------------------------------------------------------------------------


def test_decimation_certificates(results):
    s = results["frobenius_decimation"]
    assert s["all_checks_pass"] is True
    assert len(s["rows"]) == 32
    for r in s["rows"]:
        assert r["transfer_decouples_by_residue_class"] is True
        assert r["tensor_factorises_over_blocks"] is True
        assert r["lambda_additive_over_blocks"] is True
        assert r["spacetime_volume_deep"] == r["N"] * r["block"]
        assert r["spacetime_volume_blocked"] == r["N"]
        assert r["causal_patches_blocked"] == r["block"]
        assert r["causal_patches_deep"] == 1


def test_decimation_direct():
    """Rule 90 depth 2 on the 6-ring factorises into two depth-1 3-ring tensors."""
    n, k = 6, 1
    block, m = 2, 3
    T = core.ring_spacetime_tensor(90, n, 2)
    for xmask in range(1 << n):
        x = tuple((xmask >> j) & 1 for j in range(n))
        y = [0] * n
        for a in range(block):
            xa = tuple(x[(a + block * b) % n] for b in range(m))
            ya = core.evolve_ring_t(xa, 90, 1)
            for b in range(m):
                y[(a + block * b) % n] = ya[b]
        assert T[x + tuple(y)] == 1


# ---------------------------------------------------------------------------
# R17CA-08: frame/depth tradeoff
# ---------------------------------------------------------------------------


def test_frame_tradeoff_certificates(results):
    s = results["frame_depth_tradeoff"]
    assert s["all_checks_pass"] is True
    assert len(s["rows"]) == 15
    for r in s["rows"]:
        assert r["matrix_identity"] is True
        assert r["tensor_identity_with_shifted_y_labels"] is True
        assert r["unlabeled_lambda_multisets_equal"] is True
        assert r["spacetime_volume_rule102"] == 2 * r["spacetime_volume_rule90"]
        assert r["depth_rule102"] == 2 * r["depth_rule90"]
        assert r["output_port_displacement"] == r["depth_rule90"] % r["N"]
    assert sum(1 for r in s["rows"] if r["labeled_lambda_profiles_equal"]) == 3


def test_frame_tradeoff_direct():
    """P_90^{2^k} = S^{2^k} P_102^{2^{k+1}} at N=5, k=1."""
    n, k = 5, 1
    P90 = core.ring_transfer_matrix(90, n, 1)
    P102 = core.ring_transfer_matrix(102, n, 1)
    d = 1 << k
    A = core.transfer_matrix_pow(P90, n, d)
    B = core.transfer_matrix_pow(P102, n, 2 * d)
    assert A == [B[(i - d) % n] for i in range(n)]
    TA = core.ring_spacetime_tensor(90, n, d)
    TB = core.ring_spacetime_tensor(102, n, 2 * d)
    for key, amp in TA.items():
        x, y = key[:n], key[n:]
        yshift = tuple(y[(j + d) % n] for j in range(n))
        assert TB[x + yshift] == amp


# ---------------------------------------------------------------------------
# R17CA-09: reversible rules / EPR products / exact prices
# ---------------------------------------------------------------------------


def test_reversible_epr_certificates(results):
    s = results["reversible_epr_prices"]
    assert s["all_checks_pass"] is True
    assert len(s["rows"]) == 54
    for r in s["rows"]:
        assert r["is_permutation_matrix"] is True
        assert r["lambda_equals_split_pair_count"] is True
        assert r["entropy_profile_equals_lambda_bits"] is True
        assert Fraction(r["euclidean_price_exact"]).denominator == 1
    table = s["price_table_N5"]
    assert table["rule204_N5_T1"]["price"] == "5"
    assert table["rule170_N5_T1"]["price"] == "13"
    assert table["rule240_N5_T1"]["price"] == "19"
    assert table["rule170_N5_T2"]["price"] == "23"
    assert table["rule240_N5_T2"]["price"] == "25"


def test_epr_price_direct():
    """Exact rational Euclidean price of the rule-204 reversible product at N=3."""
    n = 3
    positions = core.collinear_positions(n)
    P = core.ring_transfer_matrix(204, n, 1)
    pairing = []
    for j in range(n):
        row = 0
        for i in range(n):
            if (P[i] >> j) & 1:
                row |= 1 << i
        pairing.append(row.bit_length() - 1)
    assert pairing == [0, 1, 2]
    pairs = [(f"x{j}", f"y{pairing[j]}") for j in range(n)]
    assert core.euclidean_price_epr_product(positions, pairs) == Fraction(n, 1)


# ---------------------------------------------------------------------------
# R17CA-10 / 11: bounded classifications
# ---------------------------------------------------------------------------


def test_lambda_classification(results):
    s = results["lambda_classification"]
    assert s["all_checks_pass"] is True
    b2, b3 = s["by_n"]["2"], s["by_n"]["3"]
    assert b2["graph_codes"] == 16 and b2["lambda_classes"] == 14
    assert b2["class_size_histogram"] == {"1": 12, "2": 2}
    assert b3["graph_codes"] == 512 and b3["lambda_classes"] == 413
    assert b3["class_size_histogram"] == {"1": 314, "2": 99}
    assert b2["max_class_size"] <= 2 and b3["max_class_size"] <= 2
    kinds = b3["pair_kinds"]
    assert kinds["duality_Q_eq_inv(P^T)"] == 81
    assert kinds.get("other", 0) == 12
    assert len(b3["non_duality_pairs"]) == 18


def test_all_rule_census(results):
    s = results["all_rule_census"]
    rows = {(r["N"], r["T"]): r for r in s["rows"]}
    r31 = rows[(3, 1)]
    assert r31["classes"] == 72
    assert r31["class_size_histogram"] == {"2": 16, "4": 56}
    assert r31["complement_closed_classes"] == 72
    assert r31["reflection_closed_classes"] == 24
    assert r31["nonlinear_size2_classes"] == [
        [23, 232], [24, 231], [36, 219], [43, 212],
        [66, 189], [77, 178], [113, 142], [126, 129],
    ]
    # each linear rule shares its class with its affine complement
    lin = r31["linear_rule_classes"]
    for rule in core.LINEAR_RULES:
        members = lin[str(rule)]
        assert members == sorted([rule, rule ^ 255])


# ---------------------------------------------------------------------------
# R17CA-12 / 13 / 14: field separation, port regrouping, output complement
# ---------------------------------------------------------------------------


def test_field_separation_witnesses(results):
    s = results["field_separation"]
    assert s["all_checks_pass"] is True
    w1 = s["witness_rule110_causal_cone_T2"]
    assert (w1["rank_GF2"], w1["rank_Q"]) == (4, 5)
    assert w1["gram_is_flat"] is False
    assert w1["matrix_shape"] == [8, 8]
    w2 = s["witness_rule22_ring_N4_T2"]
    assert (w2["rank_GF2"], w2["rank_Q"]) == (8, 9)
    assert w2["gram_is_flat"] is False
    assert w2["matrix_shape"] == [16, 16]


def test_port_regrouping(results):
    s = results["port_regrouping"]
    assert s["all_checks_pass"] is True
    assert s["party_profiles_equal_90_102"] is True
    assert s["leg_profiles_differ_90_102"] is True
    table = s["table"]
    assert table["90"]["party_lambda_profile"] == [2, 2, 2, 2, 2, 2]
    assert table["102"]["party_lambda_profile"] == [2, 2, 2, 2, 2, 2]
    assert table["204"]["party_lambda_profile"] == [0, 0, 0, 0, 0, 0]
    assert table["90"]["leg_mixed_cut_x0x1y0_lambda"] == 3
    assert table["102"]["leg_mixed_cut_x0x1y0_lambda"] == 2
    assert table["170"]["leg_mixed_cut_x0x1y0_lambda"] == 1


def test_output_complement(results):
    s = results["output_complement"]
    assert s["all_checks_pass"] is True
    for r in s["rows"]:
        assert r["rule_pairs_checked"] == 256
        assert r["mismatches"] == 0
    assert [r["N"] for r in s["rows"]] == [2, 3, 4, 5]


def test_output_complement_direct():
    """Depth-1 support of R xor 255 is the y-translated support of R."""
    n = 4
    for rule in (22, 110, 30):
        e1 = core.ring_spacetime_tensor(rule, n, 1)
        e2 = core.ring_spacetime_tensor(rule ^ 255, n, 1)
        shifted = {}
        for key, amp in e1.items():
            x, y = key[:n], tuple(1 - v for v in key[n:])
            shifted[x + y] = shifted.get(x + y, 0) + amp
        assert shifted == e2


def test_obstruction_register(results):
    reg = results["obstruction_register"]["register"]
    ids = [r["id"] for r in reg]
    assert ids == [f"O{k}" for k in range(1, 8)]
    kinds = {r["id"]: r["kind"] for r in reg}
    assert kinds["O2"] == "proved obstruction"
    assert kinds["O3"] == "honest gap"
    assert kinds["O6"] == "conditional dependency"
    for r in reg:
        assert r["content"].strip()


def test_provenance_hashes_present(results):
    prov = results["provenance_sha256"]
    assert prov["ROUND17_BRIEF.md"]
    assert prov["report_round16.md"]
    assert len([v for v in prov.values() if v]) >= 4
