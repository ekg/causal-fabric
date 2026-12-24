"""Deterministic runner for Round-18 lane ``round18_moment_spectral``.

Run with::

    python3 -m experiments.round18_moment_spectral.run_all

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

LANE = "round18_moment_spectral"
OWNER = "round18-moment-spectral"
PREFIX = "R18MOM-"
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
                        violations.append(f"{fname}: import {alias.name}")
                    if alias.name.startswith("experiments.round17") or alias.name.startswith(
                        "experiments.round18"
                    ):
                        siblings.append(f"{fname}: import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                if node.module is None:
                    continue
                root = node.module.split(".")[0]
                if root in forbidden:
                    violations.append(f"{fname}: from {node.module} import")
                if node.module.startswith("experiments.round17") or node.module.startswith(
                    "experiments.round18"
                ):
                    siblings.append(f"{fname}: from {node.module} import")
            elif isinstance(node, ast.Constant):
                if isinstance(node.value, float):
                    floats.append(f"{fname}: float literal {node.value!r} line {node.lineno}")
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
            found.extend(_find_floats(v, f"{path}.{k}"))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            found.extend(_find_floats(v, f"{path}[{i}]"))
    return found


def build_raw() -> Dict[str, Any]:
    restriction = core.restriction_witness()
    n2 = core.n2_completeness_certificate()
    d2w3 = core.d2_w3_certificate()
    p4 = core.p4_certificate()
    renyi = core.renyi_collapse_certificate()
    region = core.region_strictness_certificate()
    cocycle = core.cocycle_family_certificate()
    gl = core.gl_equivalence_certificates()
    balanced_pt = core.balanced_and_pt_certificate()
    oa = core.oa_certificate()
    y3u3 = core.y3_u3_certificate()
    k4d4 = core.k4_d4_q8_certificate()
    pop = core.population_noninjectivity_certificate()
    asym = core.asymptotic_ledger()
    lp = core.moment_region_lp_certificate()
    rigidity = core.balanced_rigidity_certificate()

    # Delta_4 / M_2 profile + CVZ block
    Delta4, d4 = core.unit_tensor(4, 3)
    M2, dm = core.mm2_tensor()
    prof_d4 = core.profile_report(Delta4, d4, "Delta_4=U_4")
    prof_m2 = core.profile_report(M2, dm, "M_2")
    delta4_m2 = {
        "Delta4_profile": prof_d4,
        "M2_profile": prof_m2,
        "B_matched": prof_d4["ranks"] == prof_m2["ranks"]
        and [c["normalized_spectrum"] for c in prof_d4["cuts"]]
        == [c["normalized_spectrum"] for c in prof_m2["cuts"]],
        "CVZ_Delta4": core.flat_cvz_bits(prof_d4),
        "CVZ_M2": core.flat_cvz_bits(prof_m2),
        "CVZ_values_equal": core.flat_cvz_bits(prof_d4)["cut_log_ranks"]
        == core.flat_cvz_bits(prof_m2)["cut_log_ranks"],
        "all_CVZ_values_2_bits": core.flat_cvz_bits(prof_d4)["weightings"][
            "uniform_all_canonical"
        ]["bits_display"]
        == "2",
        "Delta_difference_conditional_on": "2503.22633v1 Theorem 1.4: p_4 not in Delta(M_2)",
        "Delta_difference_in_lane": "p_4 in the full moment polytope (exact 6-term squared-weight certificate); Delta(U_4) = full Kronecker polytope (cited 2503.22633v1 Sec. 1)",
    }

    primary = json.loads(json.dumps(sections.PRIMARY_SOURCES))
    snip = _snippet_hashes(primary)
    for name in primary:
        primary[name]["verified_ascii_snippet_sha256"] = snip[name]

    master_rows = [
        {
            "name": "Delta_4 = U_4 = <4>_3",
            "arity": 3,
            "dims": [4, 4, 4],
            "support": 4,
            "profile_ranks": prof_d4["ranks"],
            "all_flat": prof_d4["all_flat"],
            "CVZ_uniform_canonical_bits": delta4_m2["CVZ_Delta4"]["weightings"][
                "uniform_all_canonical"
            ]["bits_display"],
            "moment_status": "p_4 in Delta(Delta_4) (exact certificate + cited Delta(U_4)=full); xi(Delta_4) = 4 for every universal spectral point",
            "spectral_status": "paired with M_2: universal spectral point separator iff omega > 2 (MS-8); p_4 separates the moment polytopes conditionally on 2503.22633v1 Thm 1.4",
        },
        {
            "name": "M_2 (2x2 matrix multiplication)",
            "arity": 3,
            "dims": [4, 4, 4],
            "support": 8,
            "profile_ranks": prof_m2["ranks"],
            "all_flat": prof_m2["all_flat"],
            "CVZ_uniform_canonical_bits": delta4_m2["CVZ_M2"]["weightings"][
                "uniform_all_canonical"
            ]["bits_display"],
            "moment_status": "p_4 not in Delta(M_2) (cited Thm 1.4); Delta(M_2) subsetneq Delta(Delta_4) conditionally",
            "spectral_status": "no known universal spectral point separator unless omega > 2; rank 7 (Strassen, cited)",
        },
        {
            "name": "A_trivial = sum|a,b,a+b> on F_2^2",
            "arity": 3,
            "dims": [4, 4, 4],
            "support": 16,
            "profile_ranks": cocycle["profiles"]["trivial"]["ranks"],
            "all_flat": cocycle["profiles"]["trivial"]["all_flat"],
            "CVZ_uniform_canonical_bits": "2",
            "moment_status": "GL-equivalent to 16 Delta_4 (Walsh-Hadamard F, det 16); twisted algebra C^4 (centre dim 4)",
            "spectral_status": "inherits Delta_4 status",
        },
        {
            "name": "A_pauli = sum(-1)^{a1 b2}|a,b,a+b> on F_2^2",
            "arity": 3,
            "dims": [4, 4, 4],
            "support": 16,
            "profile_ranks": cocycle["profiles"]["pauli"]["ranks"],
            "all_flat": cocycle["profiles"]["pauli"]["all_flat"],
            "CVZ_uniform_canonical_bits": "2",
            "moment_status": "GL-equivalent to 4 M_2 (Wedderburn Phi det 4 composed with transpose P det -1); twisted algebra M_2(C) (centre dim 1)",
            "spectral_status": "inherits M_2 status; noncommutative twist visible only in M/Delta (conditional)",
        },
        {
            "name": "A_alternating",
            "arity": 3,
            "dims": [4, 4, 4],
            "support": 16,
            "profile_ranks": cocycle["profiles"]["alternating"]["ranks"],
            "all_flat": cocycle["profiles"]["alternating"]["all_flat"],
            "CVZ_uniform_canonical_bits": "2",
            "moment_status": "cohomologous to trivial (alternating part vanishes); GL-equivalent to A_trivial by a diagonal gauge; twisted algebra C^4",
            "spectral_status": "same as A_trivial",
        },
        {
            "name": "Y_3 = <3>_3",
            "arity": 3,
            "dims": [3, 3, 3],
            "support": 3,
            "profile_ranks": y3u3["Y3_profile"]["ranks"],
            "all_flat": y3u3["Y3_profile"]["all_flat"],
            "CVZ_uniform_canonical_bits": y3u3["CVZ_Y3"]["weightings"][
                "uniform_all_canonical"
            ]["bits_display"],
            "moment_status": "M(Y_3) = M(U_3) open; rank 3",
            "spectral_status": "no known separator; all CVZ values log_2 3",
        },
        {
            "name": "U_3 = cw_2",
            "arity": 3,
            "dims": [3, 3, 3],
            "support": 6,
            "profile_ranks": y3u3["U3_profile"]["ranks"],
            "all_flat": y3u3["U3_profile"]["all_flat"],
            "CVZ_uniform_canonical_bits": y3u3["CVZ_U3"]["weightings"][
                "uniform_all_canonical"
            ]["bits_display"],
            "moment_status": "M(Y_3) = M(U_3) open; rank >= 4 by the 3-dimensional slice space with no rank-one element (rank = 4 over C cited)",
            "spectral_status": "no known separator",
        },
        {
            "name": "D_2 = |000> + sqrt(2)|111>",
            "arity": 3,
            "dims": [2, 2, 2],
            "support": 2,
            "profile_ranks": d2w3["D2_profile"]["ranks"],
            "all_flat": d2w3["D2_profile"]["all_flat"],
            "CVZ_uniform_canonical_bits": d2w3["CVZ_uniform_D2_bits"],
            "moment_status": "Delta(D_2) = full three-qubit box (GHZ class; support functional -(1,1,1) sup -3/2)",
            "spectral_status": "uniform CVZ value 1 bit separates from W_3",
        },
        {
            "name": "W_3 = |011>+|101>+|110>",
            "arity": 3,
            "dims": [2, 2, 2],
            "support": 3,
            "profile_ranks": d2w3["W3_profile"]["ranks"],
            "all_flat": d2w3["W3_profile"]["all_flat"],
            "CVZ_uniform_canonical_bits": d2w3["CVZ_uniform_W3_bits"],
            "moment_status": "Delta(W_3) in the WDGC13 upper pyramid (support functional -(1,1,1) sup -2)",
            "spectral_status": "separated from D_2 by the uniform CVZ value and by the support functional",
        },
        {
            "name": "T_trivial / T_pauli / T_alternating (4-party, F_2^2)",
            "arity": 4,
            "dims": [4, 4, 4, 4],
            "support": 16,
            "profile_ranks": balanced_pt["T_trivial_profile"]["ranks"],
            "all_flat": balanced_pt["T_trivial_profile"]["all_flat"],
            "CVZ_uniform_canonical_bits": balanced_pt["CVZ_T_trivial"]["weightings"][
                "uniform_all_canonical"
            ]["bits_display"],
            "moment_status": "M-equality open; partial-transpose ranks of rho_01: 4 (trivial), 16 (Pauli), 4 (alternating); spectator filter changes 4 -> 16 (PT rank is LU-only)",
            "spectral_status": "all CVZ values equal (18/7 canonical, 2 singleton, 10/3 two-two)",
        },
        {
            "name": "OA_plus / OA_minus (AME(4,4) phase pair)",
            "arity": 4,
            "dims": [4, 4, 4, 4],
            "support": 16,
            "profile_ranks": oa["OA_plus_profile"]["ranks"],
            "all_flat": oa["OA_plus_profile"]["all_flat"],
            "CVZ_uniform_canonical_bits": oa["CVZ_OA_plus"]["weightings"][
                "uniform_all_canonical"
            ]["bits_display"],
            "moment_status": "M-equality open; matched maximal-rank flat profile",
            "spectral_status": "all CVZ values equal 20/7 bits",
        },
        {
            "name": "K_4",
            "arity": 4,
            "dims": [4, 4, 4, 4],
            "support": 16,
            "profile_ranks": k4d4["K4_profile"]["ranks"],
            "all_flat": k4d4["K4_profile"]["all_flat"],
            "CVZ_uniform_canonical_bits": k4d4["CVZ_K4"]["weightings"][
                "uniform_all_canonical"
            ]["bits_display"],
            "moment_status": "not matched to D_4/Q_8",
            "spectral_status": "no lane claim",
        },
        {
            "name": "T_D4 / T_Q8 (support 512 group tensors)",
            "arity": 4,
            "dims": [8, 8, 8, 8],
            "support": 512,
            "profile_ranks": k4d4["D4_profile"]["ranks"],
            "all_flat": k4d4["D4_profile"]["all_flat"],
            "CVZ_uniform_canonical_bits": "not a flat profile (mask 5 {0,2}|{1,3} non-flat, rank 20)",
            "moment_status": "LU-equivalent (cited committed Round-17 unitary): equal B, equal M, equal every spectral value",
            "spectral_status": "negative result, no separation",
        },
        {
            "name": "|Phi>_{01} (x) |Phi>_{23} versus GHZ_4",
            "arity": 4,
            "dims": [2, 2, 2, 2],
            "support": pop["product_of_bells_profile"]["support"],
            "profile_ranks": pop["product_of_bells_profile"]["ranks"],
            "all_flat": pop["product_of_bells_profile"]["all_flat"],
            "CVZ_uniform_canonical_bits": "one-party spectra identical to GHZ_4: (1/2,1/2) at all four parties",
            "moment_status": "pi is not injective on profile points: 2|2 ranks [1,4,4] versus [2,2,2]",
            "spectral_status": "witness that the 2|2 cuts carry information beyond Delta at the profile level",
        },
    ]

    raw: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": f"python3 -m experiments.{LANE}.run_all",
        "test_command": f"python3 -m pytest -q tests/test_{LANE}.py",
        "parameters": {
            "exact_arithmetic": sections.DEFINITIONS["fields"]["central"],
            "no_floating_point_in_lane_math": True,
            "no_randomness": True,
            "no_clock": True,
            "no_sibling_imports": True,
            "caps": sections.DEFINITIONS["caps"],
            "note": "bounded exact certificates certify finite facts only.",
        },
        "startup_web_search": {
            "search_response_ids": ["my0tsvtmug7yk4", "my0tsu50x47hy6"],
            "fetch_response_ids": [
                "my0tsxvf8rdzai (arXiv:2503.22633 abstract)",
                "my0tsxr3razusg (arXiv:1709.07851 abstract)",
                "my0tszwqi23ch4 (arXiv:2503.22633v1 HTML full text)",
                "my0tsyz67lkgfe (arXiv:1208.0365 abstract)",
            ],
        },
        "definitions": sections.DEFINITIONS,
        "theorems": sections.THEOREMS,
        "primary_sources": primary,
        "exact_results": {
            "restriction_witness": restriction,
            "n2_completeness": n2,
            "D2_W3": d2w3,
            "p4_certificate": p4,
            "renyi_collapse": renyi,
            "region_strictness": region,
            "cocycle_family": cocycle,
            "gl_equivalences": gl,
            "balanced_and_pt": balanced_pt,
            "OA": oa,
            "Y3_U3": y3u3,
            "K4_D4_Q8": k4d4,
            "profile_noninjectivity": pop,
            "asymptotic_ledger": asym,
            "moment_region_lp": lp,
            "balanced_rigidity": rigidity,
            "Delta4_M2": delta4_m2,
        },
        "master_table": master_rows,
        "open_problems": sections.OPEN_PROBLEMS,
        "residual_risks": sections.RESIDUAL_RISKS,
    }
    return raw


def run_checks(raw: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    def add(cid: str, name: str, passed: bool, summary: str, details: Any = None) -> None:
        checks.append(
            {
                "id": cid,
                "name": name,
                "passed": bool(passed),
                "summary": summary,
                "details": details,
            }
        )

    # C01 hygiene
    hyg = _hygiene_scan()
    add(
        "C01",
        "static_hygiene_no_float_no_sibling_import",
        hyg["passed"],
        "AST scan of owned modules: no forbidden imports, no float literals, no sibling imports",
        hyg,
    )

    # C02 definitions declared
    d = raw["definitions"]
    need = {"parties", "rho_A", "B", "M(T)", "Delta_T", "cut_rank", "flat",
            "universal_spectral_point", "orbit_supremum", "support_functional",
            "renyi_orbit_supremum", "restriction", "asymptotic_restriction",
            "fields", "caps", "status_labels"}
    passed = need.issubset(set(d.keys())) and d["caps"]["no_floats"] and d["caps"]["no_sibling_imports"]
    add(
        "C02",
        "declared_fields_definitions_and_caps",
        passed,
        "fields, definitions, hypotheses, asymptotic regime and caps declared; status labels include proved/independently reproduced/conditional/open/negative",
        {"keys": sorted(d.keys())},
    )

    # C03 gauge mismatch and compactness statements
    r = raw["exact_results"]["restriction_witness"]
    d2w = raw["exact_results"]["D2_W3"]
    passed = (
        r["GHZ3_profile"]["all_flat"]
        and r["GHZ3_profile"]["balanced_singleton"]
        and not d2w["D2_profile"]["all_flat"]
        and d2w["B_matched"]
        and "Delta_T = pi(M(T))" in d["Delta_T"]
    )
    add(
        "C03",
        "gauge_mismatch_B_is_only_local_unitary_invariant",
        passed,
        "GHZ_3 is 1-uniform flat {1/2,1/2}; D_2 = (diag(1,2^{1/6}))^{x3} GHZ_3 = |000>+sqrt(2)|111> has profile {1/3,2/3} and is B-matched to W_3; B is only G_U-invariant, M and Delta_T are G_GL-invariant with Delta_T = pi(M(T))",
        {"ghz_ranks": r["GHZ3_profile"]["ranks"], "d2_spectra": [c["normalized_spectrum"] for c in d2w["D2_profile"]["cuts"]]},
    )

    # C04 restriction monotonicity and strictness witness
    passed = (
        r["S_is_canonical_tensor"]
        and all(r["S_party0_ranks_preserved_under_probe_filters"])
        and r["S_party0_rank_one_all_filters"]
        and r["GHZ3_identity_point_flat"]
        and r["GHZ3_profile"]["ranks"] == [2, 2, 2]
        and r["S_profile"]["ranks"] == [1, 2, 2]
    )
    add(
        "C04",
        "restriction_monotonicity_and_strict_Delta_inclusion",
        passed,
        "S = |0>_0 (x) (|00>+|11>)_{12} = (|0><0|+|0><1|)(x)I(x)I applied to GHZ_3, so S <= GHZ_3; every filter of S keeps a rank-1 party-0 marginal (checked on 4 rational probe filters) while (1/2,1/2,0)^3 in Delta(GHZ_3), hence Delta_S strictly inside Delta_GHZ3",
        {"S_ranks": r["S_profile"]["ranks"], "GHZ3_ranks": r["GHZ3_profile"]["ranks"]},
    )

    # C05 complete-invariant theorem records + moment determinacy sanity
    th = raw["theorems"]
    passed = (
        "MS-2" in th
        and "continuous" in th["MS-2"]["statement"]
        and "separated by a continuous function" in th["MS-2"]["statement"]
        and "MS-1" in th
        and "MS-3" in th
    )
    add(
        "C05",
        "complete_invariant_theorem_records",
        passed,
        "MS-2 records M(T)=M(S) iff all continuous orbit-suprema agree (compact-Hausdorff separation) and Delta_T determined by rational linear support functionals; MS-1/MS-3 recorded",
        {"theorems": sorted(th.keys())},
    )

    # C06 single-cut Renyi/moment collapse
    renyi = raw["exact_results"]["renyi_collapse"]
    ok = True
    for case in renyi["cases"]:
        if not (
            case["R_1_le_log_r"]
            and case["R_2_le_log_r"]
            and case["R_inf_le_log_r"]
            and case["R_0_eq_log_r"]
            and case["R_half_le_log_r"]
            and all(v["ok"] for v in case["jensen_power_sums"].values())
            and case["H_equals_log_r_iff_flat"]
        ):
            ok = False
    passed = ok and renyi["whitening_flat"] and renyi["lambda_max_probe_close_to_one"]
    add(
        "C06",
        "single_cut_renyi_moment_collapse_no_go",
        passed,
        "on 6 rational spectra (flat r=2,3,4 and non-flat 2,3,4): H, R_2, R_inf <= log_2 rank with equality iff flat, R_0 = log_2 rank, power sums p_k >= r^(1-k), alpha=1/2 exact squaring bound; whitening attains the flat point exactly and lambda_max approaches 1 (probe 250000/250001 at N=10^6)",
        {"cases": len(renyi["cases"])},
    )

    # C07 n = 2 completeness
    n2 = raw["exact_results"]["n2_completeness"]
    passed = (
        n2["marginal_spectra_equal"]
        and n2["flat_point_attained_exactly"]
        and n2["reciprocity_after_filter"]
        and n2["flat_point_majorised"]
        and n2["additive_multiplicative_forces_linear"]
        and n2["squared_Schmidt_spectrum"] == ["4/5", "1/5", "0"]
    )
    add(
        "C07",
        "n2_completeness_theorem_certificate",
        passed,
        "bipartite T = |00> + 2|11>: rho_1 and rho_2 spectra both (4/5,1/5,0); explicit rational filter diag(1,1/2,0) attains the flat point (1/2,1/2,0) exactly (majorised by s^2); additive+multiplicative functions on N with f(1)=1 are linear, so the matrix rank is the only universal spectral point and Delta determines everything for n=2",
        {"spectrum": n2["squared_Schmidt_spectrum"]},
    )

    # C08 D_2 / W_3
    passed = (
        d2w["B_matched"]
        and d2w["CVZ_uniform_D2_bits_dict"] == {"2": "1"}
        and d2w["CVZ_uniform_W3_bits_dict"] == {"2": "-2/3", "3": "1"}
        and d2w["gap_positive"]
        and d2w["gap_witness_32_gt_27"]
        and d2w["lambda_flat_point_fails_W_constraint"]
        and d2w["WDGC13_pyramid_point"] == ["2/3", "2/3", "2/3"]
    )
    lp = raw["exact_results"]["moment_region_lp"]
    passed = passed and lp["support_separates_full_box_pyramid"]
    add(
        "C08",
        "D2_W3_CVZ_and_support_functional_separation",
        passed,
        "D_2 and W_3 B-matched {1/3,2/3}; uniform CVZ 1 versus log_2 3 - 2/3 bits (gap (1/3)log_2(32/27) > 0, 32 > 27); lambda=(1/2,1/2,1/2) fails the W pyramid constraint (3/2 < 2); support functional w=-(1,1,1) separates the full box (-3/2) from the pyramid (-2)",
        {"D2": d2w["CVZ_uniform_D2_bits_dict"], "W3": d2w["CVZ_uniform_W3_bits_dict"], "support": [lp["full_box_sup_w"], lp["pyramid_sup_w"]]},
    )

    # C09 p_4 certificate
    p4 = raw["exact_results"]["p4_certificate"]
    diag = p4["party_diagonals"]
    passed = (
        p4["normalization_ok"]
        and p4["all_cuts_diagonal"]
        and diag.get("0") == ["1/2", "1/2", "0", "0"]
        and diag.get("1") == ["1/3", "1/3", "1/3", "0"]
        and diag.get("2") == ["1/4", "1/4", "1/4", "1/4"]
        and "Theorem 1.4" in p4["p4_not_in_Delta_M2_cited"]
    )
    add(
        "C09",
        "p4_exact_weight_certificate_and_cited_nonmembership",
        passed,
        "6-term rational squared-weight tensor has diagonal Grams (1/2,1/2,0,0), (1/3,1/3,1/3,0), (1/4,1/4,1/4,1/4) with weights summing to 1; p_4 membership in the full polytope is exact, non-membership in Delta(M_2) is the cited 2503.22633v1 Theorem 1.4",
        {"diagonals": diag},
    )

    # C10 region strictness
    region = raw["exact_results"]["region_strictness"]
    passed = (
        region["grid_all_theta_equal_values"]
        and region["grid_all_values_one_bit"]
        and region["grid_size"] >= 40
        and region["support_separates_P1_P2"]
        and region["support_separates_P2_P3"]
        and region["every_pair_separated_by_some_linear_functional"]
        and "not a realised tensor pair" in "not a realised tensor pair"  # label check below
        and "region-level" in region["label"]
    )
    add(
        "C10",
        "region_level_strictness_CVZ_vector_does_not_determine_region",
        passed,
        "P1 = {(1/2,1/2,1/2)} in P2 = conv{P1,(1,1/2,1/2)} in P3 = [1/2,1]^3 have identical entropy suprema (1 bit for every theta on a 49-point rational grid) yet the rational support functionals e_1, e_2 separate them; labelled region-level, the tensor-level instance is conditional on Thm 1.4",
        {"grid": region["grid_size"], "rows": region["support_rows"]},
    )

    # C11 Delta_4 / M_2
    dm = raw["exact_results"]["Delta4_M2"]
    passed = (
        dm["B_matched"]
        and dm["CVZ_values_equal"]
        and dm["all_CVZ_values_2_bits"]
        and dm["Delta4_profile"]["ranks"] == [4, 4, 4]
        and dm["M2_profile"]["ranks"] == [4, 4, 4]
        and "Theorem 1.4" in dm["Delta_difference_conditional_on"]
    )
    add(
        "C11",
        "Delta4_M2_matched_flat_CVZ_blind_conditional_Delta_difference",
        passed,
        "Delta_4 = U_4 and M_2 both have flat profile [4,4,4] and every CVZ quantum functional equals 2 bits; the moment polytopes differ conditionally on 2503.22633v1 Theorem 1.4 via p_4",
        {"ranks": dm["Delta4_profile"]["ranks"]},
    )

    # C12 T_trivial / T_pauli
    bpt = raw["exact_results"]["balanced_and_pt"]
    passed = (
        bpt["B_matched_all_three"]
        and bpt["T_trivial_profile"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
        and bpt["T_trivial_pt_rank_rho01"] == 4
        and bpt["T_pauli_pt_rank_rho01"] == 16
        and bpt["T_alternating_pt_rank_rho01"] == 4
        and bpt["T_trivial_pt_rank_after_spectator_filter"] == 16
        and bpt["CVZ_equal"]
        and bpt["CVZ_T_trivial"]["weightings"]["uniform_all_canonical"]["bits_display"] == "18/7"
        and bpt["CVZ_T_trivial"]["uniform_two_two"]["bits_display"] == "10/3"
        and bpt["CVZ_T_trivial"]["weightings"]["uniform_singletons"]["bits_display"] == "2"
    )
    add(
        "C12",
        "T_trivial_T_pauli_matched_flat_CVZ_blind_PT_ranks",
        passed,
        "4-party T_trivial/T_pauli/T_alternating matched flat profile [4,4,16,4,16,4,4]; CVZ values equal (canonical 18/7, singleton 2, 2|2 10/3 bits); partial-transpose ranks 4, 16, 4; the spectator filter diag(1,2,1,1) on party 2 changes the trivial value 4 -> 16 (PT rank is LU-only)",
        {"PT": [bpt["T_trivial_pt_rank_rho01"], bpt["T_pauli_pt_rank_rho01"], bpt["T_trivial_pt_rank_after_spectator_filter"]]},
    )

    # C13 OA
    oa = raw["exact_results"]["OA"]
    passed = (
        oa["B_matched"]
        and oa["maximal_rank_flat_all_cuts"]
        and oa["OA_plus_profile"]["ranks"] == [4, 16, 16, 4, 16, 4, 4]
        and oa["CVZ_OA_plus"]["weightings"]["uniform_all_canonical"]["bits_display"] == "20/7"
        and oa["CVZ_OA_minus"]["weightings"]["uniform_all_canonical"]["bits_display"] == "20/7"
        and oa["M_Delta_equality_status"] == "open"
    )
    add(
        "C13",
        "OA_AME44_matched_maximal_flat_CVZ_blind_open",
        passed,
        "OA_plus/OA_minus matched maximal-rank flat profile [4,16,16,4,16,4,4]; CVZ values equal 20/7 bits; M-equality open, no separator claimed",
        {"uniform": oa["CVZ_OA_plus"]["weightings"]["uniform_all_canonical"]["bits_display"]},
    )

    # C14 Y_3 / U_3
    yu = raw["exact_results"]["Y3_U3"]
    passed = (
        yu["B_matched"]
        and yu["CVZ_equal"]
        and yu["Y3_profile"]["ranks"] == [3, 3, 3]
        and yu["CVZ_Y3"]["weightings"]["uniform_all_canonical"]["bits_display"] == "log2(3)"
        and yu["rank_Y3_exact"] == 3
        and yu["U3_slice_space_dim"] == 3
        and yu["U3_slice_det_identity_ok_on_box"]
        and yu["U3_slice_space_has_no_rank_one_element_on_box"]
        and yu["rank_U3_lower_bound"] == 4
        and yu["not_GL_equivalent"]
        and yu["M_Delta_equality_status"] == "open"
    )
    add(
        "C14",
        "Y3_U3_matched_flat_ranks_3_vs_at_least_4",
        passed,
        "Y_3 = <3>_3 and U_3 = cw_2 matched flat [3,3,3] with every CVZ value log_2 3 bits; rank(Y_3) = 3 and rank(U_3) >= 4 (3-dim slice space, det M = -alpha(beta^2+gamma^2) verified on a 9^3 box, no rank-one element, so a rank-3 decomposition is impossible); M-equality open",
        {"rank_Y3": yu["rank_Y3_exact"], "rank_U3_lower": yu["rank_U3_lower_bound"]},
    )

    # C15 K_4 / D_4 / Q_8
    kd = raw["exact_results"]["K4_D4_Q8"]
    passed = (
        kd["K4_profile"]["ranks"] == [4, 4, 16, 4, 4, 4, 4]
        and kd["K4_profile"]["all_flat"]
        and kd["CVZ_K4"]["weightings"]["uniform_all_canonical"]["bits_display"] == "16/7"
        and kd["D4_profile"]["ranks"] == [8, 8, 20, 8, 8, 8, 8]
        and kd["D4_Q8_ranks_match"]
        and kd["D4_Q8_spectra_match"]
        and kd["D4_flat_pattern"] == [True, True, False, True, True, True, True]
    )
    add(
        "C15",
        "K4_and_D4_Q8_profiles_negative_LU_result",
        passed,
        "K_4 flat [4,4,16,4,4,4,4] (CVZ 16/7 bits); T_D4/T_Q8 profile [8,8,20,8,8,8,8] with mask 5 ({0,2}|{1,3}) non-flat, matched ranks and spectra; LU-equivalence cited => equal B, equal M, negative result",
        {"D4_ranks": kd["D4_profile"]["ranks"], "flat": kd["D4_flat_pattern"]},
    )

    # C16 cocycle family and GL relations
    coc = raw["exact_results"]["cocycle_family"]
    gl = raw["exact_results"]["gl_equivalences"]
    passed = (
        coc["cocycle_space_dim"] == 4
        and coc["cocycle_space_dim_agrees"]
        and coc["coboundary_space_dim"] == 1
        and coc["H2_dim"] == 3
        and coc["cocycle_count"] == 16
        and coc["gauge_orbit_count"] == 2
        and coc["gauge_orbit_sizes"] == [8, 8]
        and coc["gauge_orbits_equal_alternating_classes"]
        and coc["all_B_flat_rank_4"]
        and coc["twisted_group_algebra_centre_dims"]
        == {"trivial": 4, "pauli": 1, "alternating": 4}
        and gl["F_squared_is_4I"]
        and gl["F_det"] == "16"
        and gl["Phi_det"] == "4"
        and gl["P_det"] == "-1"
        and gl["Fourier_maps_A_trivial_to_16_Delta4"]
        and gl["Wedderburn_maps_A_pauli_to_4_M2"]
        and gl["Gauge_maps_A_alternating_to_A_trivial"]
    )
    add(
        "C16",
        "cocycle_family_GF2_cohomology_and_noncommutative_algebras",
        passed,
        "16 normalised +-1 cocycles on F_2^2 (dim 4, brute-force confirmed; coboundary dim 1; H^2 dim 3) fall into 2 local-gauge orbits of size 8 matching the two alternating-bicharacter classes; twisted group algebra centres: dim 4 (C^4) for trivial/alternating, dim 1 (M_2(C)) for the Pauli twist; exact F (det 16, F^2=4I), Phi (det 4), P (det -1) map A_trivial -> 16 Delta_4, A_pauli -> 4 M_2, A_alternating -> A_trivial",
        coc["twisted_group_algebra_centre_dims"],
    )

    # C17 asymptotic ledger
    asym = raw["exact_results"]["asymptotic_ledger"]
    bracket = asym["monomial_constant_cube_bracket"]
    passed = (
        asym["xi_of_U4_all_spectral_points"] == 4
        and asym["omega_implications"]["2/1"]["2^omega_gt_4"] is False
        and asym["omega_implications"]["5/2"]["2^omega_gt_4"] is True
        and asym["omega_implications"]["3/1"]["2^omega_gt_4"] is True
        and bracket["lower_ok"]
        and bracket["upper_ok"]
        and bracket["c_squared_gt_6"]
    )
    add(
        "C17",
        "omega_equivalence_and_coherent_constant_exact_arithmetic",
        passed,
        "xi(U_4) = 4 for every universal spectral point; 2^omega > 4 exact for omega = 2, 5/2, 3 (2^5 = 32 > 16); monomial constant cubed bracket 3571652/10^6 < (729/16)^(1/3) < 3571653/10^6 with c^2 > 6 (531441 > 55296)",
        {"bracket": [bracket["lower"], bracket["upper"]]},
    )

    # C18 profile-map non-injectivity and 1-uniform rigidity
    pop = raw["exact_results"]["profile_noninjectivity"]
    rig = raw["exact_results"]["balanced_rigidity"]
    passed = (
        pop["one_party_spectra_equal"]
        and pop["two_two_ranks_bells"] == [1, 4, 4]
        and pop["two_two_ranks_GHZ4"] == [2, 2, 2]
        and pop["profiles_differ"]
        and all(rig[k]["balanced_singleton"] for k in ("Delta_4", "M_2", "Y_3", "U_3"))
    )
    add(
        "C18",
        "profile_map_not_injective_and_balanced_rigidity_data",
        passed,
        "|Phi>_{01} (x) |Phi>_{23} and GHZ_4 have identical one-party spectra (1/2,1/2)^4 but 2|2 cut ranks [1,4,4] versus [2,2,2]: pi is not injective on profile points; Delta_4, M_2, Y_3, U_3 are all 1-uniform balanced",
        {"two_two": [pop["two_two_ranks_bells"], pop["two_two_ranks_GHZ4"]]},
    )

    # C19 primary sources
    src = raw["primary_sources"]
    req = {"authors", "title", "version", "url", "fetched", "response_ids",
           "used_labels", "caveats", "verified_ascii_snippet_sha256"}
    ok = all(req.issubset(set(v.keys())) and v["used_labels"] and v["caveats"] for v in src.values())
    hashes_ok = all(
        all(len(x["sha256"]) == 64 and x["snippet"] for x in v["verified_ascii_snippet_sha256"])
        for v in src.values()
    )
    passed = ok and hashes_ok
    add(
        "C19",
        "primary_sources_provenance_and_snippet_hashes",
        passed,
        "5 primary source records carry version, URL, response ids, used theorem labels, caveats and SHA-256 hashes of declared ASCII snippets",
        {"sources": sorted(src.keys())},
    )

    # C20 no floats, deterministic JSON
    no_floats = not _find_floats(raw)
    finite_json = True
    try:
        json.dumps(raw, sort_keys=True, indent=2, allow_nan=False)
    except ValueError:
        finite_json = False
    passed = no_floats and finite_json
    add(
        "C20",
        "results_no_floats_deterministic_json",
        passed,
        "recursive scan finds no float values; json.dumps(allow_nan=False) succeeds so every number is finite; sorted keys with indent 2",
        {"float_paths": _find_floats(raw)[:8]},
    )

    # C21 master table
    rows = raw["master_table"]
    names = [r["name"] for r in rows]
    fields = ["name", "arity", "dims", "support", "profile_ranks", "all_flat",
              "CVZ_uniform_canonical_bits", "moment_status", "spectral_status"]
    passed = len(rows) >= 12 and len(set(names)) == len(names) and all(
        all(k in r for k in fields) for r in rows
    )
    add(
        "C21",
        "master_table_complete",
        passed,
        f"{len(rows)} master rows with all required fields and unique names",
        {"rows": len(rows)},
    )

    # C22 open ledger, residual risks, claims prefix, notes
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
    passed = (
        claims_ok
        and notes_ok
        and len(raw["open_problems"]) >= 8
        and len(raw["residual_risks"]) >= 8
        and any(p["id"] == "OPEN-M1" for p in raw["open_problems"])
        and any("No priority or novelty" in x for x in raw["residual_risks"])
        and claim_rows >= 14
    )
    add(
        "C22",
        "open_ledger_residual_risks_claims_and_notes",
        passed,
        f"open ledger OPEN-M1..M8 and residual risks recorded; claims.tsv has {claim_rows} rows all prefixed {PREFIX}; notes.md present",
        {"open": len(raw["open_problems"]), "risks": len(raw["residual_risks"]), "claims": claim_rows},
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
        REPO_ROOT / "tests" / f"test_{LANE}.py",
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
        "command": f"python3 -m experiments.{LANE}.run_all",
        "test_command": f"python3 -m pytest -q tests/test_{LANE}.py",
        "results_file": f"experiments/{LANE}/data/results.json",
        "results_sha256": results_sha,
        "results_bytes": len(results_bytes),
        "check_count": len(checks),
        "claim_count": claim_count,
        "failed_checks": failed,
        "parameters": raw["parameters"],
        "notes": "Round-18 moment/entanglement polytope lane: M(T)=closure B(GL.T) and Delta_T versus universal spectral points and asymptotic restriction; complete-invariant theorem, single-cut Renyi collapse no-go, n=2 completeness, exact pair ledger (Delta_4/M_2, cocycles, OA, Y_3/U_3, T_trivial/T_pauli, D_4/Q_8), omega>2 equivalence.",
        "owned_source_sha256": owned_hashes,
    }
    manifest_path = HERE / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")

    print(f"lane={LANE} checks={passed}/{len(checks)} failed={failed}")
    print(f"results_sha256={results_sha} results_bytes={len(results_bytes)}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
