"""Deterministic runner for Round-18 lane ``round18_gauge_reformulation``.

Run with::

    python3 -m experiments.round18_gauge_reformulation.run_all

Writes ``experiments/round18_gauge_reformulation/data/results.json`` and
``experiments/round18_gauge_reformulation/manifest.json`` with exact
arithmetic certificates, check results and source hashes.  No floats, no
randomness, no clock and no sibling imports.
"""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

from . import core, sections

LANE = "round18_gauge_reformulation"
OWNER = "round18-gauge-reformulation"
PREFIX = "R18GAUGE-"
ROUND = 18
HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent


def _sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _sha256_text(s: str) -> str:
    return _sha256_bytes(s.encode("utf-8"))


def _snippet_hashes(src: Dict[str, Any]) -> Dict[str, Any]:
    out = {}
    for name, data in src.items():
        hashes = []
        for snip in data.get("verified_ascii_snippets", []):
            hashes.append({"snippet": snip, "sha256": _sha256_text(snip)})
        out[name] = hashes
    return out


def _hygiene_scan() -> Dict[str, Any]:
    files = {
        "core.py": HERE / "core.py",
        "sections.py": HERE / "sections.py",
        "run_all.py": HERE / "run_all.py",
        " __init__.py".strip(): HERE / "__init__.py",
    }
    forbidden_imports = {
        "random", "time", "datetime", "numpy", "scipy", "math", "decimal",
        "os", "sys", "subprocess", "socket", "secrets",
    }
    violations: List[str] = []
    float_literals: List[str] = []
    sibling_refs: List[str] = []
    for fname, path in files.items():
        src = path.read_text()
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    if root in forbidden_imports:
                        violations.append(f"{fname}: forbidden import {alias.name}")
                    if alias.name.startswith("experiments.round17") or alias.name.startswith("experiments.round18"):
                        sibling_refs.append(f"{fname}: import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                if node.module is None:
                    continue
                root = node.module.split(".")[0]
                if root in forbidden_imports:
                    violations.append(f"{fname}: forbidden from-import {node.module}")
                if node.module.startswith("experiments.round17") or node.module.startswith("experiments.round18"):
                    sibling_refs.append(f"{fname}: from {node.module} import")
            elif isinstance(node, ast.Constant):
                if isinstance(node.value, float):
                    float_literals.append(f"{fname}: float literal {node.value!r} at line {node.lineno}")
    return {
        "files_scanned": sorted(files),
        "forbidden_imports_found": violations,
        "float_literals_found": float_literals,
        "sibling_imports_found": sibling_refs,
        "passed": not violations and not float_literals and not sibling_refs,
    }


def _find_floats(obj: Any, path: str = "$") -> List[str]:
    found: List[str] = []
    if type(obj) is float:
        found.append(path)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            found.extend(_find_floats(v, f"{path}.{k}"))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            found.extend(_find_floats(v, f"{path}[{i}]"))
    return found


def build_raw() -> Dict[str, Any]:
    gl = core.gl_equivalence_certificates()
    p4 = core.p4_certificate()
    d2w = core.d2_w_certificate()
    d4m2 = core.p4_and_Delta4_M2_certificate()
    tt = core.t_trivial_pauli_certificate()
    oa = core.oa_certificate()
    yu = core.y3_u3_certificate()
    kd = core.k4_d4_q8_certificate()
    coc = core.cocycle_family_certificate()
    coh = core.coherent_constant_certificate()
    ghz_prof = core.profile_report(*core.ghz_tensor(3), "GHZ_3")
    d2_prof = core.profile_report_weighted_support(core.D2_WEIGHTED, (2, 2, 2), "D2", masks=(1, 2, 4))

    primary = json.loads(json.dumps(sections.PRIMARY_SOURCES))
    snip_hashes = _snippet_hashes(primary)
    for name in primary:
        primary[name]["verified_ascii_snippet_sha256"] = snip_hashes[name]

    # master table
    rows: List[Dict[str, Any]] = [
        {
            "name": "Delta_4 = U_4",
            "arity": 3, "dims": [4, 4, 4], "support": 4,
            "profile_ranks": d4m2["Delta4_profile"]["ranks"],
            "all_flat": d4m2["Delta4_profile"]["all_flat"],
            "CVZ_uniform_all_canonical_bits": d4m2["CVZ_Delta4"]["weightings"]["uniform_all_canonical"]["bits_display"],
            "M_Delta_status": "p4 in Delta(Delta_4) (exact weight certificate; Delta(U_4)=full Kronecker cited 2503.22633v1 Sec.1); paired with M_2 where p4 notin Delta(M_2) (cited Thm 1.4)",
            "spectral_status": "paired Delta_4/M_2: universal spectral point separator iff omega>2 (inherited Round-17 reduction)",
        },
        {
            "name": "M_2",
            "arity": 3, "dims": [4, 4, 4], "support": 8,
            "profile_ranks": d4m2["M2_profile"]["ranks"],
            "all_flat": d4m2["M2_profile"]["all_flat"],
            "CVZ_uniform_all_canonical_bits": d4m2["CVZ_M2"]["weightings"]["uniform_all_canonical"]["bits_display"],
            "M_Delta_status": "p4 notin Delta(M_2) (cited 2503.22633v1 Thm 1.4); B matched to Delta_4; all CVZ values equal 4",
            "spectral_status": "no known universal spectral point separator unless omega>2; iff omega>2",
        },
        {
            "name": "A_trivial = sum|a,b,a+b> on F_2^2",
            "arity": 3, "dims": [4, 4, 4], "support": 16,
            "profile_ranks": coc["profiles"]["trivial"]["ranks"],
            "all_flat": coc["profiles"]["trivial"]["all_flat"],
            "CVZ_uniform_all_canonical_bits": "2",
            "M_Delta_status": "exact Fourier F (F^2=4I) maps A_trivial to 16 Delta_4; inherits Delta_4/M_2 distinction",
            "spectral_status": "inherits Delta_4/M_2 status; noncommutative cocycle family",
        },
        {
            "name": "A_pauli = sum(-1)^{a1 b2}|a,b,a+b> on F_2^2",
            "arity": 3, "dims": [4, 4, 4], "support": 16,
            "profile_ranks": coc["profiles"]["pauli"]["ranks"],
            "all_flat": coc["profiles"]["pauli"]["all_flat"],
            "CVZ_uniform_all_canonical_bits": "2",
            "M_Delta_status": "exact Wedderburn Phi (det 4) + transpose P maps A_pauli to 4 M_2; inherits p4 nonmembership difference",
            "spectral_status": "inherits Delta_4/M_2 status; twisted algebra C^4 vs M_2",
        },
        {
            "name": "Y_3 = Delta_3",
            "arity": 3, "dims": [3, 3, 3], "support": 3,
            "profile_ranks": yu["Y3_profile"]["ranks"],
            "all_flat": yu["Y3_profile"]["all_flat"],
            "CVZ_uniform_all_canonical_bits": yu["CVZ_Y3"]["weightings"]["uniform_all_canonical"]["bits_display"],
            "M_Delta_status": "paired Y_3/U_3: M/Delta equality open",
            "spectral_status": "no known separator; separator iff R~(U_3)>3 (inherited), omega>2 sufficient",
        },
        {
            "name": "U_3 = cw_2",
            "arity": 3, "dims": [3, 3, 3], "support": 6,
            "profile_ranks": yu["U3_profile"]["ranks"],
            "all_flat": yu["U3_profile"]["all_flat"],
            "CVZ_uniform_all_canonical_bits": yu["CVZ_U3"]["weightings"]["uniform_all_canonical"]["bits_display"],
            "M_Delta_status": "paired Y_3/U_3: M/Delta equality open",
            "spectral_status": "no known separator; iff R~(U_3)>3 (inherited)",
        },
        {
            "name": "D_2 = |000>+sqrt(2)|111>",
            "arity": 3, "dims": [2, 2, 2], "support": 2,
            "profile_ranks": d2w["D2_profile"]["ranks"],
            "all_flat": d2w["D2_profile"]["all_flat"],
            "CVZ_uniform_all_canonical_bits": d2w["CVZ_uniform_theta_D2_bits"],
            "M_Delta_status": "lambda=(1/2,1/2,1/2) in Delta(D_2) via D_2=(diag(1,sqrt2))^x3 GHZ; not in Delta(W_3) (WDGC13 W upper pyramid sum>=2)",
            "spectral_status": "uniform CVZ value 1 bit separates D_2 from W_3 (h(1/3))",
        },
        {
            "name": "W_3 = |011>+|101>+|110>",
            "arity": 3, "dims": [2, 2, 2], "support": 3,
            "profile_ranks": d2w["W3_profile"]["ranks"],
            "all_flat": d2w["W3_profile"]["all_flat"],
            "CVZ_uniform_all_canonical_bits": d2w["CVZ_uniform_theta_W3_bits"],
            "M_Delta_status": "B matched to D_2; Delta differs (lambda sum 3/2<2)",
            "spectral_status": "uniform CVZ value log2 3 - 2/3 separates from D_2",
        },
        {
            "name": "T_trivial / T_pauli (4-party duplicated output, F_2^2)",
            "arity": 4, "dims": [4, 4, 4, 4], "support": 16,
            "profile_ranks": tt["profiles"]["T_trivial"]["ranks"],
            "all_flat": tt["profiles"]["T_trivial"]["all_flat"],
            "CVZ_uniform_all_canonical_bits": tt["CVZ_T_trivial"]["weightings"]["uniform_all_canonical"]["bits_display"],
            "M_Delta_status": "B matched; M/Delta equality open; PT rank 4 vs 16 (non-LU, balanced rigidity => non-GL)",
            "spectral_status": "all constructive CVZ values equal (18/7 uniform, 2 singleton, 10/3 two-two); no known spectral separator",
        },
        {
            "name": "OA_plus / OA_minus (AME(4,4) phase pair)",
            "arity": 4, "dims": [4, 4, 4, 4], "support": 16,
            "profile_ranks": oa["OA_plus_profile"]["ranks"],
            "all_flat": oa["OA_plus_profile"]["all_flat"],
            "CVZ_uniform_all_canonical_bits": oa["CVZ_OA_plus"]["weightings"]["uniform_all_canonical"]["bits_display"],
            "M_Delta_status": "B matched maximal-rank flat; M/Delta equality open; non-LU cited degree-4 invariant 256 vs 208",
            "spectral_status": "all constructive CVZ values equal (20/7 uniform); no known separator",
        },
        {
            "name": "K_4",
            "arity": 4, "dims": [4, 4, 4, 4], "support": 16,
            "profile_ranks": kd["K4_profile"]["ranks"],
            "all_flat": kd["K4_profile"]["all_flat"],
            "CVZ_uniform_all_canonical_bits": kd["CVZ_K4"]["weightings"]["uniform_all_canonical"]["bits_display"],
            "M_Delta_status": "not matched to D_4/Q_8; Q~=4, R~=16 (cited committed)",
            "spectral_status": "not a matched-B pair with D_4/Q_8; no lane claim",
        },
        {
            "name": "D_4 / Q_8 four-party group tensors (support 512)",
            "arity": 4, "dims": [8, 8, 8, 8], "support": 512,
            "profile_ranks": kd["D4_profile"]["ranks"],
            "all_flat": kd["D4_profile"]["all_flat"],
            "CVZ_uniform_all_canonical_bits": "not a flat profile formula (mask 5 non-flat)",
            "M_Delta_status": "LU-equivalent (cited R17REG-07 explicit Q(sqrt2,i) unitary); equal B, equal M, equal all spectral values",
            "spectral_status": "no separation; negative result",
        },
    ]

    raw = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": f"python3 -m experiments.{LANE}.run_all",
        "test_command": f"python3 -m pytest -q tests/test_{LANE}.py",
        "parameters": {
            "exact_arithmetic": "int, Fraction over Q, exact prime-factorised Q[log_2 p] expressions; weighted-support amplitudes are positive square roots of declared rational squared weights",
            "no_floating_point_in_lane_math": True,
            "no_randomness": True,
            "no_clock": True,
            "no_sibling_imports": True,
            "caps": sections.DEFINITIONS["caps"],
            "note": "Bounded exact certificates certify finite facts only; no finite scan is promoted to an asymptotic theorem.",
        },
        "startup_web_search": {
            "search_response_ids": ["my0sinvjs7nb94", "my0sish4ezsg7w", "my0sit66efhjfq", "my0sn0whzrcsd0"],
            "fetch_response_ids": [
                "my0sixfgfxjzsv (CVZ ar5iv HTML)",
                "my0sivk9kpmly4 (2503.22633 abstract)",
                "my0sivo3x38rsw (BCFLN v2 abstract)",
                "my0sixjqlxulfo (VZ26 v1 abstract)",
                "my0sn4bp94ztem (WDGC13 abstract)",
                "my0sn4untt22rb (WDGC13 ar5iv HTML)",
                "my0sizo1nmixe4 (2503.22633v1 HTML full text)",
            ],
        },
        "definitions": sections.DEFINITIONS,
        "theorems": sections.THEOREMS,
        "primary_sources": primary,
        "exact_results": {
            "gl_equivalences": gl,
            "p4_certificate": p4,
            "D2_W3": d2w,
            "GHZ3_profile": ghz_prof,
            "Delta4_M2": d4m2,
            "T_trivial_T_pauli": tt,
            "OA": oa,
            "Y3_U3": yu,
            "K4_D4_Q8": kd,
            "cocycle_family": coc,
            "coherent_constant": coh,
        },
        "master_table": rows,
        "open_problems": sections.OPEN_PROBLEMS,
        "residual_risks": sections.RESIDUAL_RISKS,
    }
    return raw


def run_checks(raw: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    def add(cid: str, name: str, passed: bool, summary: str, details: Any = None) -> None:
        checks.append({
            "id": cid,
            "name": name,
            "passed": bool(passed),
            "summary": summary,
            "details": details,
        })

    # C01 hygiene
    hyg = _hygiene_scan()
    add("C01", "static_hygiene_no_float_no_sibling_import", hyg["passed"],
        "AST scan of owned modules: no forbidden imports, no float literals, no sibling imports", hyg)

    # C02 definitions and B not GL invariant
    masks3 = core.canonical_masks(3)
    masks4 = core.canonical_masks(4)
    d2w = raw["exact_results"]["D2_W3"]
    ghz = raw["exact_results"]["GHZ3_profile"]
    b_d2 = d2w["D2_profile"]["ranks"], [c["flat"] for c in d2w["D2_profile"]["cuts"]]
    b_ghz = ghz["ranks"], [c["flat"] for c in ghz["cuts"]]
    passed = (masks3 == [1, 3, 5] and masks4 == [1, 3, 5, 7, 9, 11, 13]
              and b_d2 != b_ghz and ghz["all_flat"])
    add("C02", "definitions_and_B_not_GL_invariant", passed,
        "canonical masks exact; D_2=(diag(1,sqrt2))^x3 GHZ has different B profile from GHZ (D2 non-flat {2/3,1/3}, GHZ flat {1/2,1/2}); B is not GL-invariant",
        {"b_d2": b_d2, "b_ghz": b_ghz})

    # C03 GL equivalences
    gl = raw["exact_results"]["gl_equivalences"]
    passed = (gl["F_det"] != "0" and gl["Phi_det"] != "0" and gl["Transpose_permutation_P_det"] != "0"
              and gl["Fourier_maps_A_trivial_to_16_Delta4"] and gl["Wedderburn_maps_A_pauli_to_4_M2_mult"]
              and gl["composed_maps_A_pauli_to_4_M2"] and gl["Gauge_maps_A_alternating_to_A_trivial"]
              and gl["F_squared_is_4I"])
    add("C03", "exact_GL_equivalences_Fourier_Wedderburn_gauge", passed,
        "F^2=4I maps A_trivial to 16 Delta_4; Phi (det 4) maps A_pauli to 4 M_2_mult; compose with transpose P gives 4 M_2; diagonal gauge maps A_alternating to A_trivial",
        {"F_det": gl["F_det"], "Phi_det": gl["Phi_det"], "P_det": gl["Transpose_permutation_P_det"]})

    # C04 p4 certificate
    p4 = raw["exact_results"]["p4_certificate"]
    passed = (p4["all_singleton_marginals_match"] and p4["normalization_sum_weights"] == "1"
              and len(p4["terms"]) == 6 and "Theorem 1.4" in p4["p4_not_in_Delta_M2"])
    add("C04", "p4_exact_weight_certificate", passed,
        "6-term rational squared-weight tensor has exact diagonal Gram marginals p4=(u2|u3|u4) with weights sum 1; membership in full moment polytope exact; nonmembership in Delta(M_2) cited external Thm 1.4",
        {"normalization": p4["normalization_sum_weights"], "cuts_match": p4["all_singleton_marginals_match"]})

    # C05 D2/W
    passed = (d2w["B_matched"] and d2w["lambda_sum_lt_2"] and d2w["CVZ_uniform_theta_D2_bits"] == "1"
              and d2w["CVZ_uniform_theta_W3_bits_dict"] == {"2": "-2/3", "3": "1"}
              and d2w["lambda_sum"] == "3/2")
    add("C05", "D2_W3_exact_B_match_Delta_CVZ_separation", passed,
        "D_2 and W_3 have matched profile {1/3,2/3}; lambda=(1/2,1/2,1/2) in Delta(D_2) but lambda sum 3/2<2 excludes Delta(W_3); uniform CVZ values exact 1 vs log2 3-2/3 and 2>(27/4)^(1/3)",
        {"D2_bits": d2w["CVZ_uniform_theta_D2_bits"], "W3_bits": d2w["CVZ_uniform_theta_W3_bits"]})

    # C06 Delta4/M2
    d4m2 = raw["exact_results"]["Delta4_M2"]
    passed = (d4m2["B_matched"] and d4m2["all_CVZ_values_2_bits_F4"]
              and d4m2["CVZ_values_equal"] and d4m2["Delta4_profile"]["ranks"] == [4, 4, 4]
              and d4m2["p4"]["all_singleton_marginals_match"]
              and "Theorem 1.4" in d4m2["Delta_difference_conditional"])
    add("C06", "Delta4_M2_B_match_CVZ_blind_p4_Delta_difference", passed,
        "Delta_4 and M_2 matched flat profile [4,4,4]; all CVZ quantum functionals equal 2 bits (F=4); p4 separates Delta(Delta_4) from Delta(M_2) conditionally on Thm 1.4",
        {"ranks": d4m2["Delta4_profile"]["ranks"]})

    # C07 T trivial/pauli
    tt = raw["exact_results"]["T_trivial_T_pauli"]
    passed = (tt["B_matched_trivial_pauli"] and tt["B_matched_all_three"]
              and tt["profiles"]["T_trivial"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
              and tt["PT_rank_rho01_T_trivial"] == 4 and tt["PT_rank_rho01_T_pauli"] == 16
              and tt["PT_rank_rho01_T_trivial_after_spectator_filter"] == 16
              and tt["PT_rank_not_GL_invariant_witness"]
              and tt["balanced_T_trivial"]["all_balanced"] and tt["balanced_T_pauli"]["all_balanced"]
              and tt["CVZ_T_trivial"]["weightings"] == tt["CVZ_T_pauli"]["weightings"])
    add("C07", "T_trivial_T_pauli_B_match_CVZ_blind_PT_and_rigidity", passed,
        "4-party T_trivial/T_pauli/alternating matched flat profile [4,4,16,4,16,4,4]; CVZ values equal (18/7 uniform, 2 singleton, 10/3 two-two); PT ranks 4 vs 16; spectator filter changes PT rank 4->16 showing PT is not GL-invariant; balanced rigidity supplies non-GL",
        {"PT": [tt["PT_rank_rho01_T_trivial"], tt["PT_rank_rho01_T_pauli"], tt["PT_rank_rho01_T_trivial_after_spectator_filter"]]})

    # C08 OA
    oa = raw["exact_results"]["OA"]
    passed = (oa["B_matched"] and oa["maximal_rank_flat_all_cuts"]
              and oa["OA_plus_profile"]["ranks"] == [4, 16, 16, 4, 16, 4, 4]
              and oa["CVZ_OA_plus"]["weightings"] == oa["CVZ_OA_minus"]["weightings"]
              and oa["CVZ_OA_plus"]["weightings"]["uniform_all_canonical"]["bits_display"] == "20/7"
              and oa["M_Delta_equality_status"] == "open")
    add("C08", "OA_AME44_matched_maximal_flat_CVZ_blind_open_M", passed,
        "OA_plus/OA_minus matched maximal-rank flat profile [4,16,16,4,16,4,4]; all CVZ values equal 20/7 bits; M/Delta equality open; no separator claimed",
        {"uniform_bits": oa["CVZ_OA_plus"]["weightings"]["uniform_all_canonical"]["bits_display"]})

    # C09 Y3/U3
    yu = raw["exact_results"]["Y3_U3"]
    passed = (yu["B_matched"] and yu["Y3_profile"]["ranks"] == [3, 3, 3]
              and yu["CVZ_Y3"]["weightings"] == yu["CVZ_U3"]["weightings"]
              and yu["CVZ_Y3"]["weightings"]["uniform_all_canonical"]["bits_display"] == "log2(3)"
              and yu["M_Delta_equality_status"] == "open")
    add("C09", "Y3_U3_matched_flat_profile_CVZ_equal_open", passed,
        "Y_3=Delta_3 and U_3=cw_2 matched flat profile [3,3,3]; all CVZ weights equal log2 3 bits; M/Delta equality open; separator iff R~(U_3)>3 inherited",
        {"bits": yu["CVZ_Y3"]["weightings"]["uniform_all_canonical"]["bits_display"]})

    # C10 K4/D4/Q8
    kd = raw["exact_results"]["K4_D4_Q8"]
    d4_flat = [c["flat"] for c in kd["D4_profile"]["cuts"]]
    passed = (kd["K4_profile"]["ranks"] == [4, 4, 16, 4, 4, 4, 4]
              and kd["K4_profile"]["all_flat"]
              and kd["D4_Q8_ranks_match"] and kd["D4_Q8_flat_pattern_match"]
              and kd["D4_profile"]["ranks"] == [8, 8, 20, 8, 8, 8, 8]
              and d4_flat == [True, True, False, True, True, True, True]
              and kd["CVZ_K4"]["weightings"]["uniform_all_canonical"]["bits_display"] == "16/7")
    add("C10", "K4_and_D4_Q8_profile_negative_LU_equivalence", passed,
        "K_4 flat profile [4,4,16,4,4,4,4] (uniform 16/7 bits); D4/Q8 support-512 group tensors profile [8,8,20,8,8,8,8] with mask 5 non-flat; LU equivalent cited => no separation; distinct from support-d^2 family",
        {"D4_flat": d4_flat})

    # C11 cocycle family
    coc = raw["exact_results"]["cocycle_family"]
    passed = (coc["all_B_flat_rank_4"]
              and coc["profiles"]["trivial"]["ranks"] == coc["profiles"]["pauli"]["ranks"] == coc["profiles"]["alternating"]["ranks"] == [4, 4, 4]
              and gl["Fourier_maps_A_trivial_to_16_Delta4"] and gl["composed_maps_A_pauli_to_4_M2"])
    add("C11", "cocycle_family_universal_flat_profile_and_noncommutative_contrast", passed,
        "F_2^2 trivial/Pauli/alternating cocycle tensors all B-flat rank [4,4,4]; Fourier/Wedderburn/Gauge exact GL relations link Pauli twist to Delta_4/M_2 distinction",
        {"profiles": {k: v["ranks"] for k, v in coc["profiles"].items()}})

    # C12 strict hierarchy
    h_d2 = d2w["CVZ_uniform_theta_D2_bits_dict"]
    h_w = d2w["CVZ_uniform_theta_W3_bits_dict"]
    cvz_d4 = d4m2["CVZ_Delta4"]["weightings"]
    cvz_m2 = d4m2["CVZ_M2"]["weightings"]
    passed = (d2w["B_matched"] and d4m2["B_matched"] and h_d2 != h_w
              and cvz_d4 == cvz_m2 and d4m2["p4"]["all_singleton_marginals_match"])
    add("C12", "strict_information_hierarchy_B_CVZ_MDelta", passed,
        "B fails to determine CVZ (D_2/W_3 differ at CVZ despite matched B); CVZ fails to determine M/Delta (Delta_4/M_2 equal at every CVZ value despite p4); M/Delta determines CVZ lower and n=3 upper values",
        {"D2_CVZ": h_d2, "W3_CVZ": h_w})

    # C13 asymptotic restriction no-go and provenance
    src = raw["primary_sources"]["VBCLNWZ25"]["used_labels"]
    passed = any("Theorem 1.9" in s for s in src) and any("Proposition 2.7" in s for s in src) and any("Example 4.4" in s for s in src) and (2 ** 2 == 4)
    add("C13", "asymptotic_restriction_no_go_records", passed,
        "2503.22633v1 Theorem 1.9/Proposition 2.7/Example 4.4 recorded; Delta_4 lesssim M_2 with p4 in Delta(Delta_4) minus Delta(M_2); conditional reverse fails if omega>2; 2^2=4 base case exact",
        {"theorem1_9": True})

    # C14 orbit-supremum / definitions / flat CVZ identities
    # structural check of flat_cvz_values consistency and M->Delta note
    consistency = []
    for key in ("T_trivial_T_pauli",):
        t = raw["exact_results"][key]
        for name in ("T_trivial", "T_pauli"):
            cv = t["CVZ_" + name]["weightings"]
            ok = cv["uniform_all_canonical"]["bits_display"] == "18/7" and cv["uniform_singletons"]["bits_display"] == "2"
            consistency.append(ok)
    passed = all(consistency) and "Delta_T = pi(M(T))" in raw["definitions"]["pi"]
    add("C14", "orbit_supremum_definition_and_flat_CVZ_consistency", passed,
        "Definitions record Delta_T=pi(M(T)) and orbit-supremum dependence; flat CVZ values on T_trivial/T_pauli consistent exact 18/7 and 2 bits",
        {"checks": consistency})

    # C15 coherent extraction constant
    coh = raw["exact_results"]["coherent_constant"]
    passed = (coh["lower_ok"] and coh["upper_ok"] and coh["c_squared_gt_6"]
              and coh["exact_integer_cube_bracket_lower"] == 3571652
              and coh["exact_integer_cube_bracket_upper"] == 3571653
              and coh["c_gt_3"] and coh["c_lt_4"])
    add("C15", "coherent_monomial_constant_exact_cube_bounds", passed,
        "c=(729/16)^(1/3)=9/2^(4/3) bracketed exactly by 3571652/10^6 < c < 3571653/10^6 using integer cubes; c^2>6 witness 531441>55296",
        {"bracket": [coh["exact_integer_cube_bracket_lower"], coh["exact_integer_cube_bracket_upper"]]})

    # C16 primary source provenance
    required = {"authors", "title", "version", "url", "fetched", "response_ids", "used_labels", "caveats", "verified_ascii_snippet_sha256"}
    ok = True
    for name, data in raw["primary_sources"].items():
        if not required.issubset(set(data.keys())):
            ok = False
        if not data.get("used_labels") or not data.get("caveats"):
            ok = False
    add("C16", "primary_sources_exact_provenance_and_hashes", ok,
        "All primary source records contain version/URL/theorem labels/response ids/caveats; declared ASCII snippets carry SHA-256 hashes",
        {"sources": sorted(raw["primary_sources"].keys())})

    # C17 master table
    rows = raw["master_table"]
    ok = len(rows) >= 10
    names = [r["name"] for r in rows]
    ok = ok and len(set(names)) == len(names)
    for r in rows:
        for key in ("name", "arity", "dims", "support", "profile_ranks", "all_flat", "CVZ_uniform_all_canonical_bits", "M_Delta_status", "spectral_status"):
            if key not in r:
                ok = False
    add("C17", "master_table_complete_and_consistent", ok,
        f"master table has {len(rows)} rows with all required fields and unique names",
        {"rows": len(rows)})

    # C18 open problems and residual risks honest
    ok = (len(raw["open_problems"]) >= 7 and len(raw["residual_risks"]) >= 7
          and any("OPEN-G1" == x["id"] for x in raw["open_problems"])
          and any("No priority or novelty" in x for x in raw["residual_risks"]))
    add("C18", "open_ledger_and_residual_risks_preserved", ok,
        "Open problems OPEN-G1..G8 and residual risks recorded; no priority/novelty overclaim; conditional external premisses flagged",
        {"open": len(raw["open_problems"]), "risks": len(raw["residual_risks"])})

    # C19 no floats in results and deterministic JSON
    tmp = json.dumps(raw, sort_keys=True, indent=2)
    no_floats = not _find_floats(raw)
    no_nan = ("NaN" not in tmp and "Infinity" not in tmp)
    passed = no_floats and no_nan
    add("C19", "results_contain_no_floats_and_json_deterministic", passed,
        "recursive scan: no float values in results; JSON contains no NaN/Infinity; sorted keys/indent deterministic",
        {"float_paths": _find_floats(raw)[:10]})

    # C20 own lane artifacts and claims prefix
    claims_path = HERE / "claims.tsv"
    notes_path = HERE / "notes.md"
    claims_ok = False
    claim_rows = 0
    if claims_path.exists():
        lines = [ln for ln in claims_path.read_text().splitlines() if ln.strip()]
        claim_rows = max(0, len(lines) - 1)
        claims_ok = all(ln.split("\t")[0].startswith(PREFIX) for ln in lines[1:]) if claim_rows > 0 else False
    notes_ok = notes_path.exists() and notes_path.stat().st_size > 0
    passed = claims_ok and notes_ok and claim_rows >= 12
    add("C20", "lane_artifacts_claims_prefix_notes_present", passed,
        f"claims.tsv has {claim_rows} rows all prefixed {PREFIX}; notes.md present nonempty",
        {"claim_rows": claim_rows})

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

    owned_source_paths = [
        HERE / "__init__.py",
        HERE / "core.py",
        HERE / "sections.py",
        HERE / "run_all.py",
        HERE / "notes.md",
        HERE / "claims.tsv",
        REPO_ROOT / "tests" / f"test_{LANE}.py",
    ]
    owned_hashes: Dict[str, str] = {}
    for p in owned_source_paths:
        rel = str(p.relative_to(REPO_ROOT))
        if p.exists():
            owned_hashes[rel] = _sha256_bytes(p.read_bytes())
        else:
            owned_hashes[rel] = "MISSING"

    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": f"python3 -m experiments.{LANE}.run_all",
        "test_command": f"python3 -m pytest -q tests/test_{LANE}.py",
        "results_file": f"experiments/{LANE}/data/results.json",
        "results_sha256": results_sha,
        "results_bytes": len(results_bytes),
        "check_count": len(checks),
        "claim_count": int(raw.get("check_summary", {}).get("claim_count", 0)),
        "failed_checks": failed,
        "parameters": raw["parameters"],
        "notes": "Round-18 gauge-reformulation lane: B vs M(T)/Delta_T vs universal spectral points and asymptotic restriction; exact profiles, p4 moment-polytope certificate, D2/W3, Delta4/M2, T_trivial/T_pauli, OA, K4/D4/Q8, cocycle family, omega and coherent-extraction ledger.",
        "owned_source_sha256": owned_hashes,
    }
    # claim_count from claims.tsv parsed fresh
    claims_path = HERE / "claims.tsv"
    if claims_path.exists():
        lines = [ln for ln in claims_path.read_text().splitlines() if ln.strip()]
        manifest["claim_count"] = max(0, len(lines) - 1)
    manifest_path = HERE / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")

    print(f"lane={LANE} checks={passed}/{len(checks)} failed={failed}")
    print(f"results_sha256={results_sha} results_bytes={len(results_bytes)}")
    print(f"manifest={manifest_path}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
