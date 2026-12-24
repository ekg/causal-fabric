"""Deterministic runner for Round-18 wave-4 lane ``round18_moment_asymptotic``.

Run with::

    python3 -m experiments.round18_moment_asymptotic.run_all

Writes ``data/results.json`` and ``manifest.json`` (sorted keys, indent 2,
trailing newline).  No floats, no randomness, no clock, no sibling imports.
"""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import core, sections

LANE = "round18_moment_asymptotic"
OWNER = "round18-moment-asymptotic"
PREFIX = "R18MAS-"
ROUND = 18
HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent


def _sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _sha256_text(s: str) -> str:
    return _sha256_bytes(s.encode("utf-8"))


def _snippet_hashes(src: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for name, data in src.items():
        out[name] = [
            {"snippet": s, "sha256": _sha256_text(s)}
            for s in data.get("verified_ascii_snippets", [])
        ]
    return out


def _hygiene_scan() -> Dict[str, Any]:
    files = {
        "__init__.py": HERE / "__init__.py",
        "core.py": HERE / "core.py",
        "sections.py": HERE / "sections.py",
        "run_all.py": HERE / "run_all.py",
    }
    forbidden = {
        "random", "time", "datetime", "numpy", "scipy", "math", "decimal",
        "os", "sys", "subprocess", "socket", "secrets",
    }
    violations: List[str] = []
    floats: List[str] = []
    siblings: List[str] = []
    for fname, path in files.items():
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    if root in forbidden:
                        violations.append("%s: import %s" % (fname, alias.name))
                    if alias.name.startswith("experiments.round17") or alias.name.startswith(
                        "experiments.round18"
                    ):
                        siblings.append("%s: import %s" % (fname, alias.name))
            elif isinstance(node, ast.ImportFrom):
                if node.module is None:
                    continue
                root = node.module.split(".")[0]
                if root in forbidden:
                    violations.append("%s: from %s import" % (fname, node.module))
                if node.module.startswith("experiments.round17") or node.module.startswith(
                    "experiments.round18"
                ):
                    siblings.append("%s: from %s import" % (fname, node.module))
            elif isinstance(node, ast.Constant):
                if isinstance(node.value, float):
                    floats.append("%s: float literal %r line %d" % (fname, node.value, node.lineno))
    return {
        "files_scanned": sorted(files),
        "forbidden_imports_found": violations,
        "float_literals_found": floats,
        "sibling_imports_found": siblings,
        "passed": not violations and not floats and not siblings,
    }


def _find_floats(obj: Any, path: str = "$") -> List[str]:
    found: List[str] = []
    if type(obj) is float:
        found.append(path)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            found.extend(_find_floats(v, "%s.%s" % (path, k)))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            found.extend(_find_floats(v, "%s[%d]" % (path, i)))
    return found


def _profiles_equal(p1: Dict[str, Any], p2: Dict[str, Any], masks: List[int]) -> bool:
    for m in masks:
        a = p1["cut_spectra"][str(m)]
        b = p2["cut_spectra"][str(m)]
        if a["rank"] != b["rank"] or a["flat"] != b["flat"]:
            return False
        if a["spectrum_kind"] != b["spectrum_kind"]:
            return False
        if a["spectrum_sorted"] != b["spectrum_sorted"]:
            return False
        if a["flat_eigenvalue"] != b["flat_eigenvalue"]:
            return False
    return True


def _matched_ledger(declared: Dict[str, Any]) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []

    def add_pair(name, left, right, status):
        p1 = declared[left]["profile"]
        p2 = declared[right]["profile"]
        n = declared[left]["arity"]
        masks = core.canonical_masks(n)
        matched = _profiles_equal(p1, p2, masks)
        row = {
            "pair": name,
            "arity": n,
            "dims": declared[left]["dims"],
            "B_matched": matched,
            "all_flat": p1["all_flat"] and p2["all_flat"],
            "balanced": p1["balanced"] and p2["balanced"],
            "ranks_left": p1["ranks"],
            "ranks_right": p2["ranks"],
            "M_equality_status": status,
        }
        if p1["all_flat"] and p2["all_flat"]:
            c1 = declared[left].get("cvz_flat", {})
            c2 = declared[right].get("cvz_flat", {})
            row["CVZ_values_left"] = {k: v["bits"] for k, v in c1.items()}
            row["CVZ_values_right"] = {k: v["bits"] for k, v in c2.items()}
            row["CVZ_equal"] = {
                k: c1[k]["bits"] == c2[k]["bits"] for k in c1
            }
        else:
            row["note"] = "non-flat matched profile; separated by uniform CVZ and a rational linear support functional"
            row["separated"] = True
        return row

    rows.append(
        add_pair(
            "Delta_4 / M_2",
            "Delta_4",
            "M_2",
            "open; p_4 separates the moment polytopes conditional on cited 2503.22633v1 Theorem 1.4; universal spectral point separator iff omega > 2",
        )
    )
    rows.append(
        add_pair(
            "Y_3 / U_3_cw2",
            "Y_3",
            "U_3_cw2",
            "open; matched flat [3,3,3]; non-GL (rank 3 vs >=4); no separator found",
        )
    )
    rows.append(
        add_pair(
            "OA_plus / OA_minus",
            "OA_plus",
            "OA_minus",
            "open; matched maximal-rank flat profile; no separator found",
        )
    )
    rows.append(
        add_pair(
            "T_trivial / T_pauli",
            "T_trivial",
            "T_pauli",
            "open; matched flat profile; non-LU/GL (PT rank 4 vs 16); 16-member cocycle family reduces here",
        )
    )
    rows.append(add_pair("D_2 / W_3", "D_2", "W_3", "separated by uniform CVZ (1 vs log2(3)-2/3 bits) and by w=(-1,-1,-1)"))
    return rows


def build_raw() -> Dict[str, Any]:
    declared = core.build_declared_tensors()
    flat_max = core.flat_maximality_certificate(declared)
    nonadd = core.nonadditivity_certificate(declared)
    n2 = core.n2_completeness_certificate()
    d2w3 = core.d2_w3_separation_certificate(declared)
    region = core.region_certificate()
    p4 = core.p4_certificate()
    pt = core.pt_and_rank_certificate(declared)
    y3u3 = core.y3_u3_rank_certificate(declared)
    cocycle = core.cocycle_certificate()
    gl = core.gl_relations_certificate()
    omega = core.omega_certificate()

    primary = json.loads(json.dumps(sections.PRIMARY_SOURCES))
    snip = _snippet_hashes(primary)
    for name in primary:
        primary[name]["verified_ascii_snippet_sha256"] = snip[name]

    raw: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "startup_web_search": ["my0y8qm5shxyk5", "my0y92y33hm6r0"],
        "startup_fetch_content": [
            "my0y8cvdvp67e1",
            "my0y8cn19xd5vk",
            "my0y8crutan7do",
            "my0y8xeycr8smb",
            "my0y8wau6h7mdz",
            "my0y92xjgrcjup",
        ],
        "definitions": json.loads(json.dumps(sections.DEFINITIONS)),
        "parameters": json.loads(json.dumps(sections.DEFINITIONS["caps"])),
        "primary_sources": primary,
        "theorems": json.loads(json.dumps(sections.THEOREMS)),
        "exact_results": {
            "declared_tensors": declared,
            "flat_maximality": flat_max,
            "nonadditivity": nonadd,
            "n2_completeness": n2,
            "d2_w3_separation": d2w3,
            "region_certificate": region,
            "p4_certificate": p4,
            "pt_and_rank": pt,
            "y3_u3_rank": y3u3,
            "cocycle": cocycle,
            "gl_relations": gl,
            "omega": omega,
        },
        "matched_pair_ledger": _matched_ledger(declared),
        "open_problems": json.loads(json.dumps(sections.OPEN_PROBLEMS)),
        "residual_risks": list(sections.RESIDUAL_RISKS),
    }
    return raw


def run_checks(raw: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    def add(cid: str, name: str, passed: bool, summary: str, detail: Any = None) -> None:
        checks.append(
            {
                "id": cid,
                "name": name,
                "passed": bool(passed),
                "summary": summary,
                "detail": detail if detail is not None else {},
            }
        )

    ex = raw["exact_results"]

    # C01 provenance, hygiene and exact-arithmetic contract
    hyg = _hygiene_scan()
    src = raw["primary_sources"]
    hashes_ok = True
    for name, data in src.items():
        for entry in data["verified_ascii_snippet_sha256"]:
            if _sha256_text(entry["snippet"]) != entry["sha256"]:
                hashes_ok = False
        if not data["used_labels"] or not data["caveats"]:
            hashes_ok = False
    passed = (
        hyg["passed"]
        and hashes_ok
        and len(raw["startup_web_search"]) >= 2
        and len(raw["startup_fetch_content"]) >= 4
        and all(d["fetched"] for d in src.values() if d["url"].startswith("https://arxiv"))
        and raw["parameters"]["no_floats"] is True
        and raw["parameters"]["no_sibling_imports"] is True
    )
    add(
        "C01",
        "provenance_hygiene_exact_arithmetic_contract",
        passed,
        "AST hygiene clean (no floats/forbidden/sibling imports); primary source snippets hashed; startup ids recorded",
        {"hygiene": hyg, "sources": sorted(src)},
    )

    # C02 exact arithmetic primitives
    h13 = core.entropy_bits([core.F(1, 3), core.F(2, 3)])
    primitives = {
        "entropy_display": core.log_display(h13),
        "entropy_lt_1bit": core.log_cmp(h13, core.log2_int(2)) < 0,
        "log2_4_eq_2bits": core.log_cmp(core.log2_int(4), core.log2_int(4)) == 0,
        "log2_8_display": core.log_display(core.log2_int(8)),
        "rref_rank_ok": core.rref_rank([[1, 1, 0], [0, 1, 1], [1, 2, 1]]) == 2,
        "det_ok": core.det_exact([[2, 0], [0, 3]]) == 6,
        "flat_gram_ok": core.gram_is_flat(
            [[core.F(2), core.F(0)], [core.F(0), core.F(2)]], 2
        ),
        "nonflat_gram_detected": not core.gram_is_flat(
            [[core.F(3), core.F(0)], [core.F(0), core.F(1)]], 2
        ),
    }
    passed = (
        primitives["entropy_display"] == "log2(3) - 2/3"
        and primitives["entropy_lt_1bit"]
        and primitives["log2_4_eq_2bits"]
        and primitives["log2_8_display"] == "3"
        and primitives["rref_rank_ok"]
        and primitives["det_ok"]
        and primitives["flat_gram_ok"]
        and primitives["nonflat_gram_detected"]
    )
    add("C02", "exact_arithmetic_primitives", passed, "exact Q log lattice, rref, determinant and flatness identity", primitives)

    # C03 matched profiles / flatness / balance / exact CVZ values
    dt = ex["declared_tensors"]
    expected = {
        "Delta_4": ([4, 4, 4], True, True),
        "M_2": ([4, 4, 4], True, True),
        "Y_3": ([3, 3, 3], True, True),
        "U_3_cw2": ([3, 3, 3], True, True),
        "OA_plus": ([4, 16, 16, 4, 16, 4, 4], True, True),
        "OA_minus": ([4, 16, 16, 4, 16, 4, 4], True, True),
        "T_trivial": ([4, 4, 16, 4, 16, 4, 4], True, True),
        "T_pauli": ([4, 4, 16, 4, 16, 4, 4], True, True),
        "T_alternating": ([4, 4, 16, 4, 16, 4, 4], True, True),
        "D_2": ([2, 2, 2], False, False),
        "W_3": ([2, 2, 2], False, False),
        "GHZ_3": ([2, 2, 2], True, True),
    }
    prof_ok = True
    failed_names: List[str] = []
    for name, (ranks, all_flat, balanced) in expected.items():
        p = dt[name]["profile"]
        if p["ranks"] != ranks or p["all_flat"] != all_flat or p["balanced"] != balanced:
            prof_ok = False
            failed_names.append(name)
    d2_spec = dt["D_2"]["profile"]["cut_spectra"]["1"]["spectrum_sorted"]
    w3_spec = dt["W_3"]["profile"]["cut_spectra"]["1"]["spectrum_sorted"]
    matched_pairs_ok = all(
        row["B_matched"]
        for row in raw["matched_pair_ledger"]
        if row["pair"] != "D_2 / W_3"
    ) and all(
        row["B_matched"] for row in raw["matched_pair_ledger"] if row["pair"] == "D_2 / W_3"
    )
    passed = prof_ok and d2_spec == ["2/3", "1/3"] and w3_spec == ["2/3", "1/3"] and matched_pairs_ok
    add(
        "C03",
        "declared_matched_profiles_and_balance",
        passed,
        "all declared profiles, ranks, flatness, balance and pairwise B-matching recomputed exactly",
        {"failed_names": failed_names, "D2_spectrum": d2_spec, "W3_spectrum": w3_spec},
    )

    # C04 flat-maximality theorem certificate
    fm = ex["flat_maximality"]
    cvz = {
        "T_trivial_uniform": dt["T_trivial"]["cvz_flat"]["uniform_all_canonical"]["bits"],
        "T_trivial_singletons": dt["T_trivial"]["cvz_flat"]["uniform_singletons"]["bits"],
        "T_trivial_two_two": dt["T_trivial"]["cvz_flat"]["uniform_two_two"]["bits"],
        "OA_plus_uniform": dt["OA_plus"]["cvz_flat"]["uniform_all_canonical"]["bits"],
        "OA_plus_singletons": dt["OA_plus"]["cvz_flat"]["uniform_singletons"]["bits"],
        "OA_plus_two_two": dt["OA_plus"]["cvz_flat"]["uniform_two_two"]["bits"],
        "Delta_4_uniform": dt["Delta_4"]["cvz_flat"]["uniform_all_canonical"]["bits"],
        "Y_3_uniform": dt["Y_3"]["cvz_flat"]["uniform_all_canonical"]["bits"],
    }
    cvz_expected = {
        "T_trivial_uniform": "18/7",
        "T_trivial_singletons": "2",
        "T_trivial_two_two": "10/3",
        "OA_plus_uniform": "20/7",
        "OA_plus_singletons": "2",
        "OA_plus_two_two": "4",
        "Delta_4_uniform": "2",
        "Y_3_uniform": "log2(3)",
    }
    passed = (
        fm["entropy_leq_log_rank_on_grid"]
        and fm["all_probe_ranks_GL_invariant"]
        and fm["flat_identity_profiles_all_flat"]
        and cvz == cvz_expected
    )
    add(
        "C04",
        "flat_maximality_theorem_certificate",
        passed,
        "entropy <= log_2 rank on exact grids, GL rank invariance on probes, identity flat maximal for all flat tensors; flat CVZ values exact",
        {"flat_maximality": {k: v for k, v in fm.items() if k != "probe_filters"}, "cvz": cvz},
    )

    # C05 orbit-supremum non-additivity
    na = ex["nonadditivity"]
    passed = (
        na["W3_single_cut_bits"] == "1"
        and na["W3_joint_sum_bits"] == "3*log2(3) - 2"
        and na["strict_27_over_4_lt_8"]
        and na["D2_joint_sum_F"] == 8
        and na["D2_joint_equals_product"]
        and na["cube_bracket"]["lower_ok"]
        and na["cube_bracket"]["upper_ok"]
        and na["cube_bracket"]["not_rational_cube"]
        and "27" in na["integer_witness"]
    )
    add("C05", "orbit_supremum_nonadditivity_W3", passed, "W_3: product 8 vs joint orbit-supremum 27/4; 27 < 32 exact", na)

    # C06 n=2 completeness
    n2 = ex["n2_completeness"]
    passed = (
        n2["identity_profile"]["ranks"] == [2]
        and n2["identity_profile"]["sorted_spectrum"] == ["4/5", "1/5"]
        and n2["squared_Schmidt_spectrum"] == ["4/5", "1/5", "0"]
        and n2["flat_point_attained_exactly"]
        and n2["flat_point_value"] == "1/2"
        and n2["additive_multiplicative_consistency"]
        and n2["additive_multiplicative_forces_linear"]
    )
    add("C06", "n2_completeness_certificate", passed, "bipartite matrix rank is the only spectral point; flat majorisation point attained exactly", n2)

    # C07 D_2 / W_3 rational linear separation
    dw = ex["d2_w3_separation"]
    passed = (
        dw["B_matched"]
        and dw["p0_not_in_Delta_W3_cited_WDGC13"]
        and dw["functional_separates"]
        and dw["sup_over_full_box"] == "-3/2"
        and dw["sup_over_W_pyramid"] == "-2"
        and dw["entropy_strict_lt_1_bit"]
        and dw["W3_identity_entropy_bits"] == "log2(3) - 2/3"
    )
    add("C07", "D2_W3_rational_linear_separation", passed, "B-matched D_2/W_3 separated by w=(-1,-1,-1): -3/2 vs -2; p0 in Delta(D_2) not Delta(W_3)", dw)

    # C08 region-level entropy insufficiency
    reg = ex["region_certificate"]
    passed = (
        reg["all_vertices_in_box"]
        and reg["P1_vs_P2_separated_by_e1"]
        and reg["P2_vs_P3_separated_by_e3"]
        and reg["theta_grid_size"] == 28
        and reg["theta_grid_sup_leq_1_bit"]
        and reg["theta_p0_value_equals_1_bit"]
        and reg["sup_entropy_value_bits"] == "1"
    )
    add("C08", "region_entropy_insufficiency", passed, "nested rational regions P1 in P2 in P3: entropy sup 1 bit for all 28 grid weightings; linear support functionals separate", reg)

    # C09 p4 exact moment certificate
    p4 = ex["p4_certificate"]
    passed = (
        p4["normalization_ok"]
        and p4["all_cuts_diagonal"]
        and p4["p4_in_full_moment_polytope"]
        and p4["diagonal_marginals"] == p4["expected_marginals"]
    )
    add("C09", "p4_exact_moment_certificate", passed, "6-term squared-weight tensor weights sum 1 and diagonal Grams (1/2,1/2,0,0),(1/3,1/3,1/3,0),(1/4,1/4,1/4,1/4)", p4)

    # C10 matched-pair invariants (PT ranks, balanced rigidity data, Y3/U3 rank)
    pt = ex["pt_and_rank"]
    yu = ex["y3_u3_rank"]
    passed = (
        pt["pt_rows"]["T_trivial"]["PT_rank_rho01"] == 4
        and pt["pt_rows"]["T_pauli"]["PT_rank_rho01"] == 16
        and pt["pt_rows"]["T_alternating"]["PT_rank_rho01"] == 4
        and pt["T_trivial_PT_rank_after_spectator_filter"] == 16
        and pt["PT_rank_not_GL_invariant"]
        and pt["OA_balanced"]["OA_plus"]
        and pt["OA_balanced"]["OA_minus"]
        and pt["GF4_table_is_field"]
        and yu["rank_Y3_exact"] == 3
        and yu["U3_slice_det_polynomial_ok"]
        and yu["U3_slice_2x2_minors_polynomials_ok"]
        and yu["U3_slice_box"]["rank_one_count"] == 0
        and yu["rank_U3_lower_bound"] == 4
        and yu["not_GL_equivalent"]
    )
    add("C10", "matched_pair_invariants_PT_and_ranks", passed, "PT ranks 4/16/4 and spectator-filter witness 4->16; balanced OA; U_3 slice minors force no rank-one element, rank >= 4", {"pt": pt, "y3_u3": yu})

    # C11 cocycle classification
    coc = ex["cocycle"]
    passed = (
        coc["normalized_cocycle_count"] == 16
        and coc["normalized_cocycle_dim_F2"] == 4
        and coc["normalized_coboundary_count"] == 2
        and coc["normalized_coboundary_dim_F2"] == 1
        and coc["H2_dim_F2"] == 3
        and sorted(coc["alternating_bicharacter_distribution"].values()) == [8, 8]
        and len(coc["alternating_bicharacter_distribution"]) == 2
        and coc["gauge_orbit_sizes"] == [8, 8]
        and coc["gauge_orbit_count"] == 2
        and coc["mu4_gauges_total"] == 64
        and coc["mu4_gauges_normalized_preserving"] == 32
        and coc["all_16_A_cocycles_gauge_to_trivial_or_pauli"]
        and coc["all_16_T_cocycles_gauge_to_trivial_or_pauli"]
    )
    add("C11", "cocycle_classification_F2_squared", passed, "16 normalized cocycles, H^2 dim 3, alternating bicharacter 8/8, two mu_4 gauge orbits of size 8; all 16 A/T tensors gauge to canonical class", coc)

    # C12 exact GL relations
    gl = ex["gl_relations"]
    passed = (
        gl["F_walsh_hadamard_squared_is_4I"]
        and gl["F_det"] == "16"
        and gl["Fourier_maps_A_trivial_to_16_Delta4"]
        and gl["Phi_det"] == "4"
        and gl["P_det"] == "-1"
        and gl["Wedderburn_transpose_maps_A_pauli_to_4_M2"]
        and gl["diagonal_gauge_maps_A_alternating_to_A_trivial"]
        and gl["diagonal_gauge_maps_T_alternating_to_T_trivial"]
    )
    add("C12", "exact_GL_relations", passed, "Walsh-Hadamard, Wedderburn+transpose, diagonal gauges verified as exact integer tensor identities", gl)

    # C13 omega > 2 ledger
    om = ex["omega"]
    passed = (
        om["xi_of_Delta4_all_spectral_points"] == 4
        and om["cmp_2pow_omega_vs_4"]["5/2"] > 0
        and om["cmp_2pow_omega_vs_4"]["3"] > 0
        and om["cmp_2pow_omega_vs_4"]["2"] == 0
        and om["omega_gt_2_implies_2pow_gt_4"]
        and om["omega_eq_2_gives_equality"]
        and len(om["chain"]) == 4
        and len(om["conditional_ingredients"]) >= 4
    )
    add("C13", "omega_equivalence_ledger", passed, "exact 2^omega vs 4 comparisons for omega = 2, 5/2, 3; conditional equivalence chain recorded", om)

    # C14 ledger, theorems, open problems, claims prefix, notes
    claims_path = HERE / "claims.tsv"
    notes_path = HERE / "notes.md"
    claim_rows = 0
    claims_ok = False
    if claims_path.exists():
        lines = [ln for ln in claims_path.read_text().splitlines() if ln.strip()]
        claim_rows = max(0, len(lines) - 1)
        claims_ok = claim_rows > 0 and all(
            ln.split("\t")[0].startswith(PREFIX) for ln in lines[1:]
        )
    notes_ok = notes_path.exists() and notes_path.stat().st_size > 0
    theorem_keys = {"MAS-1", "MAS-2", "MAS-3", "MAS-4", "MAS-5", "MAS-6", "MAS-7"}
    open_ids = {p["id"] for p in raw["open_problems"]}
    ledger_ok = len(raw["matched_pair_ledger"]) == 5 and all(
        row["M_equality_status"] for row in raw["matched_pair_ledger"]
    )
    passed = (
        claims_ok
        and notes_ok
        and theorem_keys.issubset(set(raw["theorems"]))
        and {"OPEN-MAS1", "OPEN-MAS2", "OPEN-MAS3", "OPEN-MAS4", "OPEN-MAS5", "OPEN-MAS6", "OPEN-MAS7", "OPEN-MAS8"}.issubset(open_ids)
        and len(raw["residual_risks"]) >= 8
        and any("No priority or novelty" in x for x in raw["residual_risks"])
        and claim_rows >= 12
        and ledger_ok
    )
    add(
        "C14",
        "ledger_theorems_open_problems_claims_notes",
        passed,
        "theorems MAS-1..MAS-7, open ledger OPEN-MAS1..8, residual risks, matched-pair ledger, claims.tsv prefixed %s, notes.md present" % PREFIX,
        {"claims": claim_rows, "open": len(open_ids), "risks": len(raw["residual_risks"])},
    )

    return checks


def main() -> None:
    raw = build_raw()
    checks = run_checks(raw)
    passed = sum(1 for c in checks if c["passed"])
    failed = [c["id"] for c in checks if not c["passed"]]
    raw["checks"] = checks
    raw["check_summary"] = {
        "total": len(checks),
        "passed": passed,
        "failed": len(failed),
        "failed_ids": failed,
    }

    results_path = HERE / "data" / "results.json"
    results_path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(raw, sort_keys=True, indent=2) + "\n"
    results_path.write_text(payload)
    results_bytes = results_path.read_bytes()
    results_sha = _sha256_bytes(results_bytes)

    owned = [
        HERE / "__init__.py",
        HERE / "core.py",
        HERE / "sections.py",
        HERE / "run_all.py",
        HERE / "notes.md",
        HERE / "claims.tsv",
        REPO_ROOT / "tests" / ("test_%s.py" % LANE),
    ]
    owned_hashes: Dict[str, str] = {}
    for p in owned:
        rel = str(p.relative_to(REPO_ROOT))
        owned_hashes[rel] = _sha256_bytes(p.read_bytes()) if p.exists() else "MISSING"

    claim_count = 0
    claims_path = HERE / "claims.tsv"
    if claims_path.exists():
        lines = [ln for ln in claims_path.read_text().splitlines() if ln.strip()]
        claim_count = max(0, len(lines) - 1)

    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": "python3 -m experiments.%s.run_all" % LANE,
        "test_command": "python3 -m pytest -q tests/test_%s.py" % LANE,
        "results_file": "experiments/%s/data/results.json" % LANE,
        "results_sha256": results_sha,
        "results_bytes": len(results_bytes),
        "check_count": len(checks),
        "claim_count": claim_count,
        "failed_checks": failed,
        "parameters": raw["parameters"],
        "notes": (
            "Round-18 wave-4 moment/asymptotic lane: M(T)=closure B(GL.T) and Delta_T "
            "versus universal spectral points and asymptotic restriction; determination "
            "hierarchy and n=3 rational linear separation, orbit-supremum non-additivity "
            "obstruction (W_3: 27/4 < 8), corrected flat-majorisation-minimum/Schur-concave theorem for all-cuts-flat "
            "tensors, exact matched-pair ledger, F_2^2 noncommutative cocycle GL/gauge "
            "reduction, and the omega>2 equivalence."
        ),
        "owned_source_sha256": owned_hashes,
    }
    manifest_path = HERE / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")

    print("lane=%s checks=%d/%d failed=%s" % (LANE, passed, len(checks), failed))
    print("results_sha256=%s results_bytes=%d" % (results_sha, len(results_bytes)))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
