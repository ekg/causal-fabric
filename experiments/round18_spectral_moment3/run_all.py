"""Deterministic runner for Round-18 Wave-7 lane ``round18_spectral_moment3``.

Run with::

    python3 -m experiments.round18_spectral_moment3.run_all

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

LANE = "round18_spectral_moment3"
OWNER = "round18-spectral-moment3"
PREFIX = "R18SM3-"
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


def _build_tensor_registry() -> Dict[str, Any]:
    return {
        "Delta_4": core.delta_tensor(4),
        "M_2": core.mm2_tensor(),
        "Y_3": core.delta_tensor(3),
        "U_3_cw2": core.u3_cw2_tensor(),
        "OA_plus": core.oa_tensor(False),
        "OA_minus": core.oa_tensor(True),
        "T_trivial": core.twisted_4party("trivial"),
        "T_pauli": core.twisted_4party("pauli"),
        "T_alternating": core.twisted_4party("alternating"),
        "W_3": core.w3_tensor(),
        "GHZ_3": core.ghz_tensor(3),
        "unit_2": core.unit_tensor(2),
        "A_trivial": core.cocycle_3party("trivial"),
        "A_pauli": core.cocycle_3party("pauli"),
        "A_alternating": core.cocycle_3party("alternating"),
    }


def _matched_ledger(declared: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
    rows = []

    def add(pair: List[str], status: str, note: str) -> None:
        a, b = pair
        pa = declared[a]["profile"]
        pb = declared[b]["profile"]
        rows.append({
            "pair": pair,
            "arity": len(declared[a]["dims"]),
            "dims": declared[a]["dims"],
            "ranks_left": pa["ranks"],
            "ranks_right": pb["ranks"],
            "B_matched": pa["ranks"] == pb["ranks"] and pa["all_flat"] and pb["all_flat"],
            "balanced": pa["balanced"] and pb["balanced"],
            "M_equality_status": status,
            "note": note,
        })

    add(["T_trivial", "T_pauli"],
        "open",
        "four-party balanced all-cuts-flat matched pair; torus-blind (SM3-2), corner/Schur blind (SM3-3), single-cut blind (SM3-4); exact non-diagonal shear charpoly witness but no for-all bound")
    add(["OA_plus", "OA_minus"],
        "open",
        "four-party AME(4,4) phase pair; same obstructions; exact non-diagonal shear charpoly witness but no for-all bound")
    add(["A_trivial", "A_pauli"],
        "conditional separation via p4 and cited 2503.22633v1 Theorem 1.4",
        "three-party F_2^2 cocycle family; GL-equivalent to Delta_4 and M_2 respectively, so M(A_trivial)=M(Delta_4) and M(A_pauli)=M(M_2); p_4 in Delta(Delta_4) minus Delta(M_2) is conditional on Theorem 1.4")
    add(["Delta_4", "M_2"],
        "conditional separation via p4 and cited 2503.22633v1 Theorem 1.4",
        "three-party matched flat [4,4,4]; p_4 certificate exact in-lane, non-membership cited")
    rows.append({
        "pair": ["D_2", "W_3"],
        "arity": 3,
        "dims": [2, 2, 2],
        "ranks_left": [2, 2, 2],
        "ranks_right": [2, 2, 2],
        "B_matched": True,
        "balanced": False,
        "M_equality_status": "separated by exact purity-sum orbit-infimum and by CVZ/rational support functional",
        "note": "B-matched non-flat pair with common profile {(2/3,1/3)^3}; G(D_2)=-3/2 > -5/3=G(W_3); uniform CVZ 1 vs log2(3)-2/3 bits",
    })
    return rows


def build_raw() -> Dict[str, Any]:
    declared = core.build_declared_tensors()
    profiles = {k: v["profile"] for k, v in declared.items()}
    tensors = _build_tensor_registry()

    torus = core.torus_blindness_certificate(declared, tensors)
    two_corner = core.two_corner_certificate(profiles, tensors)
    single_cut = core.single_cut_catalogue(profiles, tensors)
    purity = core.purity_orbit_infimum_certificate()
    torus_entropy = core.torus_entropy_certificate(profiles)
    asymptotic = core.asymptotic_cone_certificate(profiles, tensors)
    cocycle = core.cocycle_family_audit()
    gl = core.gl_relations_certificate()
    p4 = core.p4_certificate()
    nondiag = core.non_diagonal_witness(tensors)

    primary = json.loads(json.dumps(sections.PRIMARY_SOURCES))
    snip = _snippet_hashes(primary)
    for name in primary:
        primary[name]["verified_ascii_snippet_sha256"] = snip[name]

    raw: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "startup_web_search": ["my0z5b8967hb0b", "my0z5demvt9fc3", "my0z5ndlcgth49"],
        "startup_fetch_content": ["my0z5gkuwnvj4r", "my0z5hi1xyqzxc", "my0z5ncevi17xu"],
        "definitions": json.loads(json.dumps(sections.DEFINITIONS)),
        "parameters": json.loads(json.dumps(sections.DEFINITIONS["caps"])),
        "primary_sources": primary,
        "theorems": json.loads(json.dumps(sections.THEOREMS)),
        "exact_results": {
            "declared_tensors": declared,
            "torus_blindness": torus,
            "two_corner": two_corner,
            "single_cut_catalogue": single_cut,
            "purity_orbit_infimum": purity,
            "torus_entropy": torus_entropy,
            "asymptotic_cone": asymptotic,
            "cocycle_family": cocycle,
            "gl_relations": gl,
            "p4_certificate": p4,
            "non_diagonal_witness": nondiag,
        },
        "matched_pair_ledger": _matched_ledger(declared),
        "open_problems": json.loads(json.dumps(sections.OPEN_PROBLEMS)),
        "residual_risks": list(sections.RESIDUAL_RISKS),
    }
    return raw


def run_checks(raw: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    def add(cid: str, name: str, passed: bool, summary: str, detail: Any = None) -> None:
        checks.append({
            "id": cid,
            "name": name,
            "passed": bool(passed),
            "summary": summary,
            "detail": detail if detail is not None else {},
        })

    ex = raw["exact_results"]
    declared = ex["declared_tensors"]

    # C01 provenance, hygiene, exact contract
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
        and len(raw["startup_fetch_content"]) >= 2
        and all(d["fetched"] for d in src.values())
        and raw["parameters"]["no_floats"] is True
        and raw["parameters"]["no_sibling_imports"] is True
    )
    add("C01", "provenance_hygiene_exact_arithmetic_contract", passed,
        "AST hygiene clean (no floats/forbidden/sibling imports); primary source snippets hashed; startup ids recorded",
        {"hygiene": hyg, "sources": sorted(src)})

    # C02 exact primitives
    h13 = core.entropy_bits([core.F(1, 3), core.F(2, 3)])
    prim = {
        "rref_rank_ok": core.rref_rank([[1, 1, 0], [0, 1, 1], [1, 2, 1]]) == 2,
        "det_ok": core.det_exact([[2, 0], [0, 3]]) == core.F(6),
        "charpoly_2x2": [str(x) for x in core.charpoly_fraction([[2, 0], [0, 3]])] == ["1", "-5", "6"],
        "entropy_h13_display": core.log_display(h13) == "log2(3) - 2/3",
        "entropy_h13_lt_1bit": core.log_cmp(h13, core.log2_int(2)) < 0,
        "log_27_lt_32": core.log_cmp(core.log2_int(27), core.log2_int(32)) < 0,
        "phase_equiv_positive": core.tensors_phase_equivalent(
            {"a": core.F(1), "b": core.F(-1)}, {"a": core.F(-1), "b": core.F(1)}),
        "phase_equiv_negative": not core.tensors_phase_equivalent(
            {"a": core.F(1)}, {"a": core.F(2)}),
        "renyi_flat2_1bit": core.log_display(core.renyi_bits([core.F(1, 2), core.F(1, 2)], 1)) == "1",
        "purity_exact": core.purity_sum([core.F(2, 3), core.F(1, 3)]) == core.F(5, 9),
    }
    passed = all(prim.values())
    add("C02", "exact_arithmetic_primitives", passed,
        "exact Q log lattice, rref, determinant, charpoly, phase-equivalence, purity and Renyi primitives verified",
        prim)

    # C03 declared profiles and flat CVZ values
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
        "A_trivial": ([4, 4, 4], True, True),
        "A_pauli": ([4, 4, 4], True, True),
        "A_alternating": ([4, 4, 4], True, True),
        "W_3": ([2, 2, 2], False, False),
        "GHZ_3": ([2, 2, 2], True, True),
        "unit_2": ([2, 2, 2], True, True),
    }
    failed_names = []
    for name, (ranks, fl, bal) in expected.items():
        d = declared[name]
        if d["ranks"] != ranks or d["all_flat"] != fl or d["balanced"] != bal:
            failed_names.append(name)
    cvz = {
        "T_trivial_uniform": declared["T_trivial"]["cvz_flat"]["uniform_all_canonical"]["display"],
        "T_trivial_singletons": declared["T_trivial"]["cvz_flat"]["uniform_singletons"]["display"],
        "T_trivial_two_two": declared["T_trivial"]["cvz_flat"]["uniform_two_two"]["display"],
        "T_pauli_uniform": declared["T_pauli"]["cvz_flat"]["uniform_all_canonical"]["display"],
        "T_alternating_two_two": declared["T_alternating"]["cvz_flat"]["uniform_two_two"]["display"],
        "OA_plus_uniform": declared["OA_plus"]["cvz_flat"]["uniform_all_canonical"]["display"],
        "OA_plus_singletons": declared["OA_plus"]["cvz_flat"]["uniform_singletons"]["display"],
        "OA_plus_two_two": declared["OA_plus"]["cvz_flat"]["uniform_two_two"]["display"],
        "OA_minus_uniform": declared["OA_minus"]["cvz_flat"]["uniform_all_canonical"]["display"],
        "Delta_4_uniform": declared["Delta_4"]["cvz_flat"]["uniform_all_canonical"]["display"],
        "Y_3_uniform": declared["Y_3"]["cvz_flat"]["uniform_all_canonical"]["display"],
        "A_trivial_uniform": declared["A_trivial"]["cvz_flat"]["uniform_all_canonical"]["display"],
    }
    cvz_expected = {
        "T_trivial_uniform": "18/7",
        "T_trivial_singletons": "2",
        "T_trivial_two_two": "10/3",
        "T_pauli_uniform": "18/7",
        "T_alternating_two_two": "10/3",
        "OA_plus_uniform": "20/7",
        "OA_plus_singletons": "2",
        "OA_plus_two_two": "4",
        "OA_minus_uniform": "20/7",
        "Delta_4_uniform": "2",
        "Y_3_uniform": "log2(3)",
        "A_trivial_uniform": "2",
    }
    matched_pairs = [
        ("T_trivial", "T_pauli"),
        ("OA_plus", "OA_minus"),
        ("A_trivial", "A_pauli"),
        ("Delta_4", "M_2"),
    ]
    matched_ok = True
    for a, b in matched_pairs:
        if declared[a]["ranks"] != declared[b]["ranks"]:
            matched_ok = False
        for m, da in declared[a]["profile"]["cuts"].items():
            db = declared[b]["profile"]["cuts"][m]
            if da["spectrum_sorted"] != db["spectrum_sorted"]:
                matched_ok = False
    passed = (not failed_names) and cvz == cvz_expected and matched_ok
    add("C03", "declared_profiles_flat_cvz_and_matched_pairs", passed,
        "all declared profiles, ranks, flatness, balance, exact flat CVZ values and matched-profile equality recomputed exactly",
        {"failed_names": failed_names, "cvz": cvz, "matched_ok": matched_ok})

    # C04 phase-blind torus theorem
    tb = ex["torus_blindness"]
    grid_ok = all(
        r["profile_differences"] == 0 and r["unresolved_filters"] == 0
        for r in tb["grid_checks_n4"]
    )
    spot_ok = all(r["profile_differences"] == 0 for r in tb["cocycle_spot_checks_n3"])
    block_ok = all(tb["block_phase_isolation"].values())
    passed = (
        tb["all_phase_equivalent"]
        and block_ok
        and grid_ok
        and spot_ok
        and tb["grid_size_n4"] == 256
    )
    add("C04", "phase_blind_diagonal_torus_theorem", passed,
        "structural rank-one-block phase isolation holds for T/OA/cocycle tensors; 256-filter n=4 grid and 16-filter n=3 cocycle spot check show 0 profile differences and 0 unresolved",
        {"block": tb["block_phase_isolation"], "grid": tb["grid_checks_n4"], "spot": tb["cocycle_spot_checks_n3"]})

    # C05 two-corner no-go
    tc = ex["two_corner"]
    rows_pure_ok = all(r["bound_holds"] for r in tc["pure_corner_approach"])
    passed = (
        tc["all_spectra_majorize_flat"]
        and tc["all_pure_majorizes_spectra"]
        and tc["all_corner_bounds_hold"]
        and rows_pure_ok
        and len(tc["pure_corner_approach"]) == 5
    )
    add("C05", "two_corner_orbit_supremum_no_go", passed,
        "all declared spectra majorize flat and are majorized by pure; explicit diagonal-filter pure-corner bounds hold exactly; Schur-concave and Schur-convex orbit-suprema are blind on matched flat pairs",
        {"flat_majorization_ok": tc["all_spectra_majorize_flat"],
         "pure_majorization_ok": tc["all_pure_majorizes_spectra"],
         "corners": tc["pure_corner_approach"]})

    # C06 single-cut orbit-supremum catalogue
    sc = ex["single_cut_catalogue"]
    by_name = {row["tensor"]: row for row in sc["rows"]}
    t_row = by_name["T_trivial"]
    w_row = by_name["W_3"]
    d_row = by_name["Delta_4"]
    checks_c06 = {
        "row_count": len(sc["rows"]) == 15,
        "T_ranks": t_row["ranks"] == [4, 4, 16, 4, 16, 4, 4],
        "T_mask3_log2rank": t_row["cuts"][1]["log2_rank"]["display"] == "2",
        "T_mask5_log2rank": t_row["cuts"][2]["log2_rank"]["display"] == "4",
        "W_ranks": w_row["ranks"] == [2, 2, 2],
        "W_log2rank": w_row["cuts"][0]["log2_rank"]["display"] == "1",
        "W_renyi1": w_row["cuts"][0]["renyi_identity"]["1"]["display"] == "log2(3) - 2/3",
        "D_renyi1": d_row["cuts"][0]["renyi_identity"]["1"]["display"] == "2",
        "T_power_inf_k2_mask1": t_row["cuts"][0]["power_sum_inf_k2"] == "1/4",
        "T_power_sup": t_row["cuts"][0]["power_sum_sup_k2"] == "1",
    }
    # matched pairs have equal full single-cut tables
    tp = by_name["T_pauli"]
    tv = {k: v for k, v in t_row.items() if k != "tensor"}
    pv = {k: v for k, v in tp.items() if k != "tensor"}
    checks_c06["matched_T_pauli_tables_equal"] = (tv == pv)
    passed = all(checks_c06.values())
    add("C06", "single_cut_orbit_supremum_catalogue", passed,
        "exact per-cut rank, log2 rank, Renyi alpha in {0,1,2,3,inf}, power-sum inf/sup and matched-table equality recomputed",
        checks_c06)

    # C07 purity-sum orbit-infimum separator D2/W3
    po = ex["purity_orbit_infimum"]
    passed = (
        po["B_matched_D2_W3"]
        and po["GHZ_sum_p2"] == "3/2"
        and po["D2_inf_sum_p2"] == "3/2"
        and po["W3_inf_sum_p2"] == "5/3"
        and po["W3_grid_min"] == "5/3"
        and po["D2_grid_min"] == "3/2"
        and po["orbit_supremum_values"]["strict_separation"] is True
        and po["matches_D2_flat_3_over_2"]
        and po["matches_W3_5_over_3"]
        and po["D2_to_GHZ_exponent_identity"]["maps_GHZ_squared_weights_to_D2_ratio_2"]
    )
    add("C07", "purity_sum_orbit_infimum_separator_D2_W3", passed,
        "G(D_2)=-3/2 > -5/3=G(W_3) exact rational; B-matched; Jensen/convexity certificate and exact grid minima",
        po)

    # C08 torus entropy region
    te = ex["torus_entropy"]
    table = {r["tensor"]: r for r in te["all_cuts_flat_diagonal_sup_table"]}
    passed = (
        te["W3_all_weight_triples_realisable"]
        and te["W3_diagonal_sum_entropy_sup"]["display"] == "3*log2(3) - 2"
        and te["D2_diagonal_sum_entropy_sup"]["display"] == "3"
        and te["W3_sup_cmp_3"] < 0
        and te["D2_sup_gt_W3_sup_cmp"] > 0
        and table["T_trivial"]["sum_log2_ranks"]["display"] == "18"
        and table["T_pauli"]["sum_log2_ranks"]["display"] == "18"
        and table["OA_plus"]["sum_log2_ranks"]["display"] == "20"
        and table["OA_minus"]["sum_log2_ranks"]["display"] == "20"
        and table["A_trivial"]["sum_log2_ranks"]["display"] == "6"
    )
    add("C08", "torus_diagonal_entropy_orbit_suprema", passed,
        "W_3 diagonal supremum 3log2(3)-2 bits < 3; D_2 exactly 3 bits; all-cuts-flat diagonal supremum = sum log2 ranks (T 18, OA 20, A 6)",
        {"W3": te["W3_diagonal_sum_entropy_sup"], "D2": te["D2_diagonal_sum_entropy_sup"],
         "table": te["all_cuts_flat_diagonal_sup_table"]})

    # C09 asymptotic entropy cone
    ac = ex["asymptotic_cone"]
    passed = (
        ac["E_subset_C_symbolic"]
        and ac["restriction_monotonicity_symbolic"]
        and ac["asymptotic_restriction_monotonicity_symbolic"]
        and ac["all_product_checks_ok"]
        and ac["restriction_example"]["box_inclusion"]
        and ac["restriction_example"]["S_ranks"] == [1, 1, 1]
        and ac["W3_single_copy_sup_lt_box_sum"] < 0
        and ac["h_star_in_C_W3"] == "open"
        and len(ac["boxes"]) == 15
    )
    add("C09", "asymptotic_entropy_cone_and_monotonicity", passed,
        "box bounds, E subset C, restriction/asymptotic-restriction monotonicity recorded; grouped W_3^{x2} rank 4 and entropy 2h verified exactly; h* in C(W_3) open",
        ac)

    # C10 cocycle and group algebra audit
    cf = ex["cocycle_family"]
    gl = ex["gl_relations"]
    enum = cf["enumeration"]
    orbs = cf["orbits"]
    passed = (
        enum["count"] == 16
        and enum["assignments_scanned"] == 512
        and enum["free_bit_count"] == 9
        and enum["xor_closed"]
        and enum["coboundary_count"] == 2
        and enum["H2_dim_F2"] == 3
        and enum["alternating_sizes"] == [8, 8]
        and enum["alternating_distinct_values"] == 2
        and cf["mu4_gauges"]["mu4_total"] == 64
        and cf["mu4_gauges"]["normalized_preserving_count"] == 32
        and orbs["orbit_sizes"] == [8, 8]
        and orbs["orbit_count"] == 2
        and orbs["all_cocycles_map_to_trivial_or_pauli"]
        and orbs["map_counts"] == {"trivial": 8, "pauli": 8}
        and cf["all_A_profiles_equal"]
        and cf["all_T_profiles_equal"]
        and cf["all_16_A_flat_balanced"]
        and cf["all_16_T_flat_balanced"]
        and cf["A_profiles_signature"][0]["ranks"] == [4, 4, 4]
        and cf["T_profiles_signature"][0]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
        and gl["F_walsh_hadamard_squared_is_4I"]
        and gl["F_det"] == "16"
        and gl["Fourier_maps_A_trivial_to_16_Delta4"]
        and gl["Phi_det"] == "4"
        and gl["P_det"] == "-1"
        and gl["Wedderburn_transpose_maps_A_pauli_to_4_M2"]
        and gl["diagonal_gauge_maps_A_alternating_to_A_trivial"]
    )
    add("C10", "F2_squared_cocycle_gauge_orbits_and_GL_relations", passed,
        "16 cocycles, dim H^2=3, two mu_4 orbits of size 8, all 16 map to trivial/Pauli (8/8); flat profiles for all A/T; exact Fourier/Wedderburn/gauge identities",
        {"enumeration": enum, "orbits": {k: v for k, v in orbs.items() if k not in ("trivial_cocycle", "pauli_cocycle")},
         "mu4": cf["mu4_gauges"], "gl_flags": {k: v for k, v in gl.items() if k not in ("F4", "Phi")}})

    # C11 p4 certificate and conditional n=3 separation
    p4 = ex["p4_certificate"]
    passed = (
        p4["normalization_ok"]
        and p4["all_rest_fibres_unique"]
        and p4["marginals_match"]
        and p4["p4_in_full_moment_polytope"]
        and p4["diagonal_marginals"] == p4["expected_marginals"]
        and "2503.22633v1 Theorem 1.4" in p4["p4_notin_Delta_M2_cited"]
    )
    add("C11", "p4_exact_moment_certificate_and_conditional_separation", passed,
        "exact 6-term squared-weight p_4 tensor: weights sum 1, unique rest-fibres, diagonal marginals match; p4 in Delta(Delta_4); non-membership in Delta(M_2) cited Theorem 1.4 -> conditional M(A_trivial)!=M(A_pauli)",
        p4)

    # C12 non-diagonal witness and matched-pair obstruction ledger
    nd = ex["non_diagonal_witness"]
    ledger = raw["matched_pair_ledger"]
    statuses = {tuple(r["pair"]): r["M_equality_status"] for r in ledger}
    passed = (
        nd["all_shear_charpolys_differ"]
        and nd["hadamard_gram_diff_spectrum_equal"]
        and len(nd["shear_charpoly_rows"]) == 2
        and statuses[("T_trivial", "T_pauli")] == "open"
        and statuses[("OA_plus", "OA_minus")] == "open"
        and statuses[("A_trivial", "A_pauli")].startswith("conditional")
        and statuses[("D_2", "W_3")].startswith("separated")
    )
    add("C12", "non_diagonal_witness_and_matched_pair_obstruction_ledger", passed,
        "exact shear^{x4} charpolys differ for both 4-party pairs; H_4 party-0 Gram difference with equal flat spectrum; M-equality statuses recorded honestly as open for T pair and OA pair",
        {"shear": nd["shear_charpoly_rows"], "hadamard": nd["hadamard_basis_rows"],
         "ledger_statuses": {str(k): v for k, v in statuses.items()}})

    # C13 theorems, open problems, claims, notes, risks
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
    theorem_keys = {"SM3-%d" % i for i in range(1, 10)}
    open_ids = {p["id"] for p in raw["open_problems"]}
    passed = (
        claims_ok
        and notes_ok
        and theorem_keys.issubset(set(raw["theorems"]))
        and {"OPEN-SM3-%d" % i for i in range(1, 9)}.issubset(open_ids)
        and len(raw["residual_risks"]) >= 8
        and any("No priority or novelty" in x for x in raw["residual_risks"])
        and claim_rows >= 10
        and len(raw["matched_pair_ledger"]) == 5
        and all(r["M_equality_status"] for r in raw["matched_pair_ledger"])
    )
    add("C13", "theorems_open_problems_claims_notes_risks", passed,
        "theorems SM3-1..SM3-9, open ledger OPEN-SM3-1..8, residual risks, matched-pair ledger, claims.tsv prefixed %s, notes.md present" % PREFIX,
        {"claims": claim_rows, "open": len(open_ids), "risks": len(raw["residual_risks"])})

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
            "Round-18 wave-7 spectral-moment lane: phase-blind diagonal/torus orbit-supremum "
            "theorem, two-corner (flat/pure) Schur no-go for orbit-suprema, exact single-cut "
            "Renyi/power-sum catalogue, exact purity-sum orbit-infimum separating B-matched "
            "D_2/W_3 (-3/2 vs -5/3), exact torus diagonal entropy orbit-suprema, asymptotic "
            "entropy cone monotonicity under asymptotic restriction, F_2^2 cocycle/mu_4 gauge "
            "orbits and exact GL relations, exact p_4 moment certificate, and non-diagonal "
            "shear charpoly witnesses; M(T_trivial)=M(T_pauli) and M(OA+)=M(OA-) remain open."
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
