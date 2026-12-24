"""Deterministic runner for Round-18 Wave-12 lane ``round18_spectral_support2``.

Run with::

    python3 -m experiments.round18_spectral_support2.run_all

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

LANE = "round18_spectral_support2"
OWNER = "round18-spectral-support2"
PREFIX = "R18SSP2-"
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


def _primary_sources() -> Dict[str, Any]:
    primary = json.loads(json.dumps(sections.PRIMARY_SOURCES))
    snip = _snippet_hashes(primary)
    for name in primary:
        primary[name]["verified_ascii_snippet_sha256"] = snip[name]
    return primary


def _pair_row(profiles, a, b, status, note, evidence):
    eq = core.pair_profile_equality(profiles, a, b)
    return {
        "pair": [a, b],
        "arity": len(profiles[a]["dims"]),
        "dims": profiles[a]["dims"],
        "ranks_left": profiles[a]["ranks"],
        "ranks_right": profiles[b]["ranks"],
        "B_matched": eq["ranks_equal"] and eq["cut_signatures_equal"],
        "balanced": eq["balanced_both"],
        "all_flat": eq["all_flat_both"],
        "concise": eq["concise_both"],
        "status": status,
        "note": note,
        "evidence": evidence,
    }


def _build_ledger(profiles, certs) -> List[Dict[str, Any]]:
    rows = []
    rows.append(_pair_row(
        profiles, "T_trivial", "T_pauli",
        "open_M_equality; torus_blind; flat_quantum_values_equal; no_spectral_separator_in_lane",
        "4-party balanced all-cuts-flat matched pair; phase-equivalent; 16-filter torus grid 0 differences; all lower/upper flat quantum functionals equal",
        ["phase_equivalent:true", "torus_grid_diffs:0", "flat_eval_equal:true"],
    ))
    rows.append(_pair_row(
        profiles, "OA_plus", "OA_minus",
        "open_M_equality; torus_blind; flat_quantum_values_equal; no_spectral_separator_in_lane",
        "4-party AME(4,4) phase pair; phase-equivalent; 16-filter torus grid 0 differences; all flat quantum functionals equal",
        ["phase_equivalent:true", "torus_grid_diffs:0", "flat_eval_equal:true"],
    ))
    mm = certs["slice_separation"]["m0_m1"]
    tw = certs["torus_region"]
    rows.append(_pair_row(
        profiles, "m0", "m1",
        "separated_by_GL_invariant_dual_slice_maxrank_and_diagonal_filter_witness; non_GL; single_copy_restriction_incomparable; spectral_asymptotic_open",
        "4-party function-lift matched non-flat pair (2|2 rank 12); exact dual slice-space maxrank(W^perp) 3 vs 2 on cut (0,3|1,2); explicit rational diagonal filter separates party-0 spectra; not a universal spectral-point separation",
        ["dual_maxrank_m0:%s" % mm["maxrank_Wperp_m0"]["lower_bound"],
         "dual_maxrank_m1:%s" % mm["maxrank_Wperp_m1"]["lower_bound"],
         "diagonal_filter_witness:diag(1,2,4,8) on party 3",
         "concise:true"],
    ))
    tss = certs["slice_separation"]["T_sk_S_prime"]
    rows.append(_pair_row(
        profiles, "T_sk", "S_prime",
        "separated_by_GL_invariant_slice_maxrank; non_GL; single_copy_restriction_incomparable; spectral_open",
        "3-party balanced all-cuts-flat matched [3,3,3]; slice-space maxrank 2 (skew) vs 3; not a universal spectral-point separation because maxrank fails multiplicativity",
        ["maxrank_T_sk:%s" % tss["maxrank_T_sk"]["lower_bound"],
         "maxrank_S_prime:%s" % tss["maxrank_S_prime"]["lower_bound"],
         "concise:true"],
    ))
    rows.append(_pair_row(
        profiles, "Y_3", "U_3_cw2",
        "open_M_equality; flat_quantum_values_equal; no_in_lane_separator",
        "3-party balanced all-cuts-flat matched [3,3,3]; all flat quantum/support values log_2 3; no in-lane separation",
        ["flat_eval_equal:true"],
    ))
    p4 = certs["p4_certificate"]
    rows.append(_pair_row(
        profiles, "Delta_4", "M_2",
        "conditional_moment_polytope_separation_via_p4_and_cited_Thm1.4; spectral_separation_iff_omega>2_open",
        "3-party matched flat [4,4,4]; exact p_4 in full moment polytope; p_4 notin Delta(M_2) cited conditional; rational polytope separation yields non-constructive rational support functional; no omega>2 claim",
        ["p4_in_full_polytope:true", "p4_notin_Delta_M2_cited:true",
         "marginal_rank_profile:(2,3,4)"],
    ))
    ga = certs["group_algebra"]
    rows.append(_pair_row(
        profiles, "A_F2^2_triv", "A_F2^2_pauli",
        "conditional_M_separation_via_GL_equivalence_to_Delta4_M2_and_cited_Thm1.4; flat_values_equal",
        "exact Fourier/Wedderburn GL relations map A_F2^2_triv to 16 Delta_4 and A_F2^2_pauli (with transpose) to 4 M_2; flat quantum values equal 2 bits",
        ["fourier_maps_to_16_Delta4:true",
         "wedderburn_transpose_maps_to_4_M2:true",
         "flat_eval_equal:true"],
    ))
    rows.append(_pair_row(
        profiles, "A_F2^3_triv", "A_F2^3_k1",
        "open; flat_quantum_values_equal; no_in_lane_separator",
        "3-party group-algebra matched flat [8,8,8]; flat values 3 bits; no in-lane spectral/support separator",
        ["flat_eval_equal:true"],
    ))
    rows.append(_pair_row(
        profiles, "A_D4_triv", "A_Q8_triv",
        "open; flat_quantum_values_equal; LU_equivalence_cited_from_committed_R17REG07",
        "3-party group-algebra matched flat [8,8,8]; flat values 3 bits; commutative/algebraic invariants equal in-lane; LU equivalence carried from committed sibling text",
        ["flat_eval_equal:true"],
    ))
    rows.append(_pair_row(
        profiles, "A_F2^4_k1", "A_F2^4_k2",
        "open; flat_quantum_values_equal; no_spectral_separator_in_lane",
        "3-party group-algebra matched flat [16,16,16]; flat values 4 bits; committed sibling slice-determinant separation is not a spectral separator",
        ["flat_eval_equal:true"],
    ))
    rows.append(_pair_row(
        profiles, "T_F2^3_triv", "T_F2^3_k1",
        "open; flat_quantum_values_equal; no_in_lane_separator",
        "4-party duplicated-output group-algebra matched flat [8,8,64,8,64,8,8]; uniform flat value 27/7 bits",
        ["flat_eval_equal:true"],
    ))
    rows.append(_pair_row(
        profiles, "A_F2^2_triv", "A_C4_triv",
        "open; flat_quantum_values_equal; no_in_lane_separator",
        "3-party twisted group-algebra matched flat [4,4,4]; C_4 trivial vs F_2^2 trivial; flat values 2 bits",
        ["flat_eval_equal:true"],
    ))
    rows.append({
        "pair": ["D_2", "W_3"],
        "arity": 3,
        "dims": [2, 2, 2],
        "ranks_left": [2, 2, 2],
        "ranks_right": [2, 2, 2],
        "B_matched": True,
        "balanced": False,
        "all_flat": False,
        "concise": True,
        "status": "separated_by_exact_universal_spectral_point_and_support_functional_and_purity_orbit_supremum",
        "note": "B-matched non-flat pair with common profile {(2/3,1/3)^3}; uniform CVZ E_theta 1 vs log_2 3 - 2/3 bits; Lambda_w -3/2 vs -2; purity-sum G -3/2 vs -5/3",
        "evidence": ["uniform_E_theta_gap:27<32", "Lambda_w:(-3/2,-2)", "G:(-3/2,-5/3)"],
    })
    return rows


def _determinism_digest() -> str:
    cat = core.build_catalogue()
    selected = {}
    for name in ("m0", "m1", "T_trivial", "T_sk", "A_F2^3_triv", "T_D4_triv"):
        selected[name] = core.profile_report(cat[name])
    # include a filtered profile witness
    filt = [[core.ONE] * 4, [core.ONE] * 4, [core.ONE] * 4,
            [core.F(1), core.F(2), core.F(4), core.F(8)]]
    selected["m0_filtered_party3"] = core.profile_report(
        core.apply_diagonal_filters(cat["m0"], filt))
    blob = core.jsonable({
        "profiles": selected,
        "support": core.support_orbit_d2_w3_certificate(),
        "p4": core.p4_certificate(),
        "candidate": core.candidate_invariant_audit(),
    })
    return _sha256_text(json.dumps(blob, sort_keys=True))


def build_raw() -> Dict[str, Any]:
    catalogue = core.build_catalogue()
    profiles = {name: core.profile_report(t) for name, t in catalogue.items()}
    flat_eval = core.flat_evaluation_certificate(profiles)
    support = core.support_orbit_d2_w3_certificate()
    torus = core.torus_region_certificate(catalogue)
    two_corner = core.two_corner_certificate(profiles, catalogue)
    candidate = core.candidate_invariant_audit()
    slice_sep = core.slice_separation_certificate(catalogue, profiles)
    group = core.group_algebra_certificate(catalogue, profiles)
    p4 = core.p4_certificate()
    certs = {
        "slice_separation": slice_sep,
        "torus_region": torus,
        "p4_certificate": p4,
        "group_algebra": group,
    }
    ledger = _build_ledger(profiles, certs)
    raw: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "startup_web_search": ["my10o9hvtzyv24"],
        "startup_fetch_content": ["my10oceea28a13", "my10oeuxtn0r0y", "my10si9txtqnmr"],
        "definitions": json.loads(json.dumps(sections.DEFINITIONS)),
        "parameters": json.loads(json.dumps(sections.DEFINITIONS["caps"])),
        "primary_sources": _primary_sources(),
        "theorems": json.loads(json.dumps(sections.THEOREMS)),
        "exact_results": {
            "catalogue_profiles": profiles,
            "flat_evaluation": flat_eval,
            "support_orbit_d2_w3": support,
            "torus_region": torus,
            "two_corner": two_corner,
            "candidate_invariant_audit": candidate,
            "slice_separation": slice_sep,
            "group_algebra": group,
            "p4_certificate": p4,
        },
        "matched_pair_ledger": ledger,
        "open_problems": json.loads(json.dumps(sections.OPEN_PROBLEMS)),
        "residual_risks": list(sections.RESIDUAL_RISKS),
        "determinism_digest": _determinism_digest(),
    }
    return raw


def run_checks(raw: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    def add(cid, name, passed, summary, detail=None):
        checks.append({
            "id": cid,
            "name": name,
            "passed": bool(passed),
            "summary": summary,
            "detail": detail if detail is not None else {},
        })

    ex = raw["exact_results"]
    profiles = ex["catalogue_profiles"]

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
    caps_ok = all(raw["parameters"].get(k) == v for k, v in core.CAPS.items())
    fetched_ok = sum(1 for d in src.values() if d["fetched"]) >= 6
    passed = (
        hyg["passed"] and hashes_ok and caps_ok and fetched_ok
        and len(raw["startup_web_search"]) >= 1
        and len(raw["startup_fetch_content"]) >= 2
        and raw["parameters"]["no_floats"] is True
        and raw["parameters"]["no_sibling_imports"] is True
        and raw["parameters"]["no_randomness"] is True
        and raw["parameters"]["no_clock"] is True
    )
    add("C01", "provenance_hygiene_exact_arithmetic_contract", passed,
        "AST hygiene clean (no floats/forbidden/sibling imports); primary snippets hashed; caps and startup response ids recorded",
        {"hygiene": hyg, "sources": sorted(src), "caps_ok": caps_ok,
         "fetched_sources": sum(1 for d in src.values() if d["fetched"])})

    # C02 exact primitives
    zeta = core.Cyc3(0, 1)
    c3 = core.Cyc3(0, 1)
    prim = {
        "rank_ok": core.rank_q([[1, 1, 0], [0, 1, 1], [1, 2, 1]]) == 2,
        "det_ok": core.det_q([[2, 0], [0, 3]]) == core.F(6),
        "charpoly_2x2": [str(x) for x in core.charpoly_q([[2, 0], [0, 3]])] == ["1", "-5", "6"],
        "log_entropy_display": core.log_display(
            core.entropy_bits([core.F(1, 3), core.F(2, 3)])) == "log2(3) - 2/3",
        "log_entropy_lt_1bit": core.log_cmp(
            core.entropy_bits([core.F(1, 3), core.F(2, 3)]), core.LogExpr(1)) < 0,
        "log_27_lt_32": core.log_cmp(core.log2_int(27), core.log2_int(32)) < 0,
        "log4_eq_2": core.log2_int(4) == core.LogExpr(2),
        "cyc_defining_relation": (zeta * zeta) == core.Cyc3(-1, -1),
        "cyc_zeta3_is_one": core.cyc3_pow(c3, 3) == core.Cyc3(1, 0),
        "cyc_norm_one": zeta.norm() == 1,
        "phase_equiv_T_true": core.phase_equivalent(
            core.cocycle_4party("trivial"), core.cocycle_4party("pauli")),
        "phase_equiv_m0m1_false": not core.phase_equivalent(
            core.m0_tensor(), core.m1_tensor()),
        "shear_support_8": len(core.apply_local_maps(
            core.delta_tensor(2, 3),
            [[[1, 1], [0, 1]]] * 3)[1]) == 8,
        "p4_certificate_ok": core.p4_certificate()["p4_in_full_moment_polytope"],
    }
    add("C02", "exact_arithmetic_primitives", all(prim.values()),
        "exact Q rank/det/charpoly, Q[log_2 p] lattice, Q(zeta_3) pair field, tensor ops and phase equivalence verified",
        prim)

    # C03 catalogue profiles
    expected_fixed = {
        "Delta_4": [4, 4, 4], "M_2": [4, 4, 4], "Y_3": [3, 3, 3],
        "U_3_cw2": [3, 3, 3], "T_sk": [3, 3, 3], "S_prime": [3, 3, 3],
        "W_3": [2, 2, 2], "GHZ_3": [2, 2, 2],
        "T_trivial": [4, 4, 16, 4, 16, 4, 4],
        "T_pauli": [4, 4, 16, 4, 16, 4, 4],
        "T_alternating": [4, 4, 16, 4, 16, 4, 4],
        "OA_plus": [4, 16, 16, 4, 16, 4, 4],
        "OA_minus": [4, 16, 16, 4, 16, 4, 4],
        "m0": [4, 12, 12, 4, 12, 4, 4],
        "m1": [4, 12, 12, 4, 12, 4, 4],
        "K_4": [4, 4, 16, 4, 4, 4, 4],
    }
    failed_ranks = []
    for name, pr in profiles.items():
        if name in expected_fixed:
            exp = expected_fixed[name]
        elif name.startswith("A_"):
            d = pr["dims"][0]
            exp = [d, d, d]
        elif name.startswith("T_"):
            d = pr["dims"][0]
            exp = [d, d, d * d, d, d * d, d, d]
        else:
            exp = None
        if exp is not None and pr["ranks"] != exp:
            failed_ranks.append(name)
    nonflat = sorted(k for k, v in profiles.items() if not v["all_flat"])
    unbalanced = sorted(k for k, v in profiles.items() if not v["balanced"])
    not_concise = sorted(k for k, v in profiles.items() if not v["concise"])
    not_connected = sorted(k for k, v in profiles.items() if not v["connected"])
    # m0/m1 charpoly factorization
    m0_roots_ok = all(
        core._m_spectrum_roots(profiles["m0"]["cuts"][str(m)]) is not None
        for m in (3, 5)
    ) and core._m_spectrum_roots(profiles["m1"]["cuts"]["3"]) is not None
    # matched profile checks
    matched_pairs = [
        ("T_trivial", "T_pauli"), ("OA_plus", "OA_minus"), ("m0", "m1"),
        ("T_sk", "S_prime"), ("Y_3", "U_3_cw2"), ("Delta_4", "M_2"),
        ("A_F2^2_triv", "A_F2^2_pauli"), ("A_F2^3_triv", "A_F2^3_k1"),
        ("A_D4_triv", "A_Q8_triv"), ("A_F2^4_k1", "A_F2^4_k2"),
        ("T_F2^3_triv", "T_F2^3_k1"), ("A_F2^2_triv", "A_C4_triv"),
    ]
    matched_ok = True
    for a, b in matched_pairs:
        eq = core.pair_profile_equality(profiles, a, b)
        matched_ok = matched_ok and eq["ranks_equal"] and eq["cut_signatures_equal"]
    passed = (
        len(profiles) == 33 and not failed_ranks and matched_ok
        and nonflat == ["W_3", "m0", "m1"]
        and unbalanced == ["W_3"]
        and not not_concise and not not_connected
        and m0_roots_ok
    )
    add("C03", "catalogue_profiles_and_matched_chain", passed,
        "exact ranks/flatness/balance/concision/connectedness for 33 tensors; matched profiles for 12 pairs; m0/m1 charpoly factorization certified",
        {"tensor_count": len(profiles), "failed_ranks": failed_ranks,
         "nonflat": nonflat, "unbalanced": unbalanced,
         "not_concise": not_concise, "matched_ok": matched_ok,
         "m0_roots_ok": m0_roots_ok})

    # C04 flat evaluation
    fe = ex["flat_evaluation"]
    rows = {r["tensor"]: r for r in fe["rows"]}
    def disp(le):
        return core.log_display(le)
    flat_checks = {
        "lower_proved": fe["lower_flat_evaluation_proved_elementary"] is True,
        "upper_cited_str": isinstance(fe["upper_laminar_equality_cited"], str),
        "T_trivial_uniform": disp(rows["T_trivial"]["uniform_all_M_theta"]) == "18/7",
        "T_trivial_sing": disp(rows["T_trivial"]["uniform_singletons_M_theta"]) == "2",
        "T_trivial_pairs": disp(rows["T_trivial"]["uniform_pairs_M_theta"]) == "10/3",
        "OA_plus_uniform": disp(rows["OA_plus"]["uniform_all_M_theta"]) == "20/7",
        "OA_plus_pairs": disp(rows["OA_plus"]["uniform_pairs_M_theta"]) == "4",
        "Delta_4_uniform": disp(rows["Delta_4"]["uniform_all_M_theta"]) == "2",
        "Y_3_uniform": disp(rows["Y_3"]["uniform_all_M_theta"]) == "log2(3)",
        "A_F2^3_triv_uniform": disp(rows["A_F2^3_triv"]["uniform_all_M_theta"]) == "3",
        "A_F2^4_triv_uniform": disp(rows["A_F2^4_triv"]["uniform_all_M_theta"]) == "4",
        "T_F2^3_triv_uniform": disp(rows["T_F2^3_triv"]["uniform_all_M_theta"]) == "27/7",
        "T_F2^3_triv_pairs": disp(rows["T_F2^3_triv"]["uniform_pairs_M_theta"]) == "5",
        "all_flat_rows_equal": all(
            rows[n]["all_theta_identity_value_matches_M"] is True
            for n in rows if profiles[n]["all_flat"]
        ),
        "m0_nonflat": rows["m0"]["all_flat"] is False,
        "m1_nonflat": rows["m1"]["all_flat"] is False,
        "m0_singletons": disp(rows["m0"]["uniform_singletons_M_theta"]) == "2",
        "m0_pair_delta_M": disp(rows["m0"]["theta_table"]["delta_3"]["M_theta"]) == "log2(3) + 2",
        "m0_pair_delta_Hid": disp(rows["m0"]["theta_table"]["delta_3"]["identity_H_theta"]) == "7/2",
        "m0_pair_lt": rows["m0"]["theta_table"]["delta_3"]["identity_lt_M"] is True,
        "m0_uniform_M": disp(rows["m0"]["uniform_all_M_theta"]) == "3/7*log2(3) + 2",
        "m0_uniform_Hid": disp(rows["m0"]["theta_table"]["uniform_all"]["identity_H_theta"]) == "37/14",
        "m0_uniform_lt": rows["m0"]["theta_table"]["uniform_all"]["identity_lt_M"] is True,
        "m1_same_as_m0": rows["m1"]["uniform_all_M_theta"] == rows["m0"]["uniform_all_M_theta"],
    }
    add("C04", "flat_evaluation_lower_exact_and_nonflat_brackets", all(flat_checks.values()),
        "E_theta=R_theta=M^theta flat values exact for all theta on all-cuts-flat tensors; m0/m1 singleton exact and pair-cut brackets 7/2 <= log2(3)+2; upper laminar cited",
        flat_checks)

    # C05 support / orbit D2/W3
    so = ex["support_orbit_d2_w3"]
    sr = so["support_rows"]
    pur = so["purity_orbit_supremum"]
    sup_checks = {
        "B_matched": so["B_matched"] is True,
        "cube_vertices_8": len(so["cube_lambda_vertices"]) == 8,
        "pyramid_vertices_7": len(so["w_pyramid_lambda_vertices"]) == 7,
        "neg_sum_separated": sr["neg_sum_lambda"]["separated"] is True,
        "neg_sum_D2_minus_3_2": sr["neg_sum_lambda"]["D2_value"] == core.F(-3, 2),
        "neg_sum_W3_minus_2": sr["neg_sum_lambda"]["W3_value"] == core.F(-2),
        "constant_blind": sr["constant_blind"]["separated"] is False,
        "uniform_D2": disp(so["uniform_E_theta_D2"]) == "1",
        "uniform_W3": disp(so["uniform_E_theta_W3"]) == "log2(3) - 2/3",
        "uniform_gap": so["uniform_E_theta_gap_positive"] is True,
        "singleton_blind": so["singleton_blind"] is True,
        "flat_lambda_in_W3_false": so["flat_lambda_in_W3"] is False,
        "purity_D2": pur["G_D2"] == core.F(-3, 2),
        "purity_W3": pur["G_W3"] == core.F(-5, 3),
        "purity_sep": pur["strict_separation_D2_gt_W3"] is True,
        "purity_grid_D2": pur["D2_grid_matches"] is True,
        "purity_grid_W3": pur["W3_grid_matches"] is True,
    }
    add("C05", "support_functionals_and_orbit_suprema_D2_W3", all(sup_checks.values()),
        "exact rational vertex polytopes; Lambda_w -3/2 vs -2; uniform CVZ E_theta 1 vs log2(3)-2/3; purity-sum G -3/2 vs -5/3; B-matched",
        sup_checks)

    # C06 torus region
    tr = ex["torus_region"]
    phase = {tuple(r["pair"]): r["phase_equivalent"] for r in tr["phase_equivalence_rows"]}
    grid_ok = all(
        r["profile_differences"] == 0 and r["unresolved"] == 0
        for r in tr["grid_checks_n4"]
    )
    w = tr["m0_m1_explicit_witness"]
    torus_checks = {
        "phase_T": phase[("T_trivial", "T_pauli")] is True,
        "phase_OA": phase[("OA_plus", "OA_minus")] is True,
        "phase_m0m1_false": phase[("m0", "m1")] is False,
        "supports_differ": tr["m0_m1_supports_differ"] is True,
        "all_isolation_true": all(tr["block_phase_isolation"].values()),
        "grid_ok": grid_ok,
        "grid_size_16": tr["grid_size"] == 16,
        "witness_diffs": w["profile_differences"] is True,
        "witness_spectra_differ": w["party0_spectra_differ"] is True,
        "witness_spec_m0": w["party0_mask1_spec_m0"] == ["29/68", "97/340", "73/340", "5/68"],
        "witness_spec_m1": w["party0_mask1_spec_m1"] == ["133/340", "133/340", "37/340", "37/340"],
        "at_least_2_filter_diffs": sum(
            1 for r in tr["m0_m1_filter_rows"] if r["party0_spectra_differ"]) >= 2,
    }
    add("C06", "torus_phase_blindness_and_m0_m1_diagonal_witness", all(torus_checks.values()),
        "phase-equivalent pairs torus-blind (16-filter grid 0 diffs); m0/m1 not phase-equivalent and explicit rational diagonal filter separates exact party-0 spectra",
        torus_checks)

    # C07 two-corner no-go
    tc = ex["two_corner"]
    corner_by = {r["tensor"]: r for r in tc["pure_corner_approach_rows"]}
    corner_checks = {
        "major_ok": tc["all_spectra_majorize_flat"] is True,
        "spectra_checked": tc["spectra_checked"] >= 100,
        "corner_bounds": tc["all_corner_bounds_hold"] is True,
        "corner_rows_12": len(tc["pure_corner_approach_rows"]) == 12,
        "T_trivial_lb": corner_by["T_trivial"]["lambda_max_lower_bound"] == core.F(256, 259),
        "T_trivial_bound_ok": corner_by["T_trivial"]["bound_holds"] is True,
        "m0_lb": corner_by["m0"]["lambda_max_lower_bound"] == core.F(256, 259),
        "W3_bound_ok": corner_by["W_3"]["bound_holds"] is True,
    }
    add("C07", "majorization_and_pure_corner_orbit_closure_no_go", all(corner_checks.values()),
        "all declared spectra majorize flat; pure-corner exact diagonal-filter lower bounds hold; Schur-monotone orbit-suprema blind on matched rank pairs",
        corner_checks)

    # C08 candidate invariant audit
    ca = ex["candidate_invariant_audit"]
    cby = {r["candidate"]: r for r in ca["candidate_rows"]}
    cand_checks = {
        "basis_det_minus5": ca["basis_determinant"] == -5,
        "one_hot_only": ca["rank_vector_classification_no_go"]["one_hot_only"] is True,
        "basis_det_nonzero": ca["rank_vector_classification_no_go"]["basis_det_nonzero"] is True,
        "laws_ok": all(ca["semiring_laws_on_witnesses"].values()),
        "u_v_w": (ca["witness_rank_vectors"]["u_000_101"] == [2, 2, 1]
                  and ca["witness_rank_vectors"]["v_000_110"] == [2, 1, 2]
                  and ca["witness_rank_vectors"]["w_000_011"] == [1, 2, 2]),
        "mean_fail": (cby["arithmetic_mean"]["verdict"] == "refuted_not_spectral"
                      and cby["arithmetic_mean"]["witness"]["mean_uv"] == "8/3"
                      and cby["arithmetic_mean"]["witness"]["mean_u_times_mean_v"] == "25/9"),
        "sumsq_fail": (cby["mean_sum_of_squares"]["witness"]["normalization_lt2"] == "4"
                       and cby["mean_sum_of_squares"]["witness"]["add_uv"] == "34/3"),
        "geom_fail": (cby["geometric_mean"]["witness"]["G_uv_cubed"] == 36
                      and cby["geometric_mean"]["witness"]["RHS_cubed"] == 32
                      and cby["geometric_mean"]["witness"]["strictly_superadditive"] is True),
        "max_fail": (cby["max_cut_rank"]["witness"]["max_xy"] == 6
                     and cby["max_cut_rank"]["witness"]["max_x_times_max_y"] == 9
                     and cby["max_cut_rank"]["witness"]["max_x_plus_y"] == 5
                     and cby["max_cut_rank"]["witness"]["max_x_plus_max_y"] == 6),
        "min_fail": (cby["min_cut_rank"]["witness"]["min_uw"] == 2
                     and cby["min_cut_rank"]["witness"]["min_u_times_min_w"] == 1
                     and cby["min_cut_rank"]["witness"]["min_u_plus_w"] == 3
                     and cby["min_cut_rank"]["witness"]["min_u_plus_min_w"] == 2),
        "mtheta_holder": (cby["rank_product_M_theta"]["witness"]["strict_superadditive"] is True
                          and cby["rank_product_M_theta"]["witness"]["Mtheta_uv_squared"] == 12),
        "mtheta_mult": cby["rank_product_M_theta"]["multiplicativity_exact_product_ok"] is True,
        "mtheta_point_mass_add": cby["rank_product_M_theta"]["point_mass_additivity_ok"] is True,
        "support_size_fail": (cby["support_size"]["witness"]["gl_failure"] is True
                              and cby["support_size"]["witness"]["monotone_failure"] is True
                              and cby["support_size"]["witness"]["gl_shear_lt2_support"] == 8),
        "gauge_passes": cby["single_cut_rank_gauge"]["verdict"] == "class_K_gauge_point_passes_all",
    }
    add("C08", "candidate_invariant_audit_and_rank_vector_no_go", all(cand_checks.values()),
        "rank-vector classification det -5 one-hot; exact axiom failures for mean/sumsq/geom/max/min/M^theta/support-size; all rank-vector functions blind on matched rank vectors",
        cand_checks)

    # C09 slice separation
    ss = ex["slice_separation"]
    tsk = ss["T_sk_S_prime"]
    mm = ss["m0_m1"]
    slice_checks = {
        "tsk_profiles_equal": tsk["profiles_equal"] is True,
        "tsk_maxrank_2_3": (tsk["maxrank_T_sk"]["lower_bound"] == 2
                            and tsk["maxrank_S_prime"]["lower_bound"] == 3),
        "tsk_exact": tsk["maxrank_T_sk"]["exact"] and tsk["maxrank_S_prime"]["exact"],
        "tsk_separated": tsk["separated_by_maxrank"] is True,
        "tsk_skew": tsk["T_sk_slice_skew"] is True,
        "tsk_concise": tsk["both_concise"] is True,
        "m0m1_profiles_equal": mm["profiles_equal"] is True,
        "m0m1_dim_W_12": mm["dim_W_m0"] == 12 and mm["dim_W_m1"] == 12,
        "m0m1_dim_Wperp_4": mm["dim_Wperp_m0"] == 4 and mm["dim_Wperp_m1"] == 4,
        "m0m1_dual_3_2": (mm["maxrank_Wperp_m0"]["lower_bound"] == 3
                          and mm["maxrank_Wperp_m1"]["lower_bound"] == 2),
        "m0m1_exact": mm["both_exact"] is True,
        "m0m1_separated": mm["separated_by_dual_maxrank"] is True,
        "m0m1_concise": mm["both_concise"] is True,
        "rigidity_status": "proved" in ss["full_rank_singleton_rigidity"]["status"],
    }
    add("C09", "exact_GL_invariant_separations_tsk_sprime_and_m0_m1", all(slice_checks.values()),
        "slice maxrank T_sk/S_prime 2 vs 3; dual slice maxrank(W^perp) m0/m1 3 vs 2 exact; full-rank singleton rigidity makes both pairs non-GL and single-copy incomparable",
        slice_checks)

    # C10 group algebra
    ga = ex["group_algebra"]
    grp_checks = {
        "F_sq_4I": ga["walsh_hadamard"]["F_squared_is_4I"] is True,
        "detF_16": ga["walsh_hadamard"]["det_F"] == 16,
        "fourier_ok": ga["walsh_hadamard"]["Fourier_maps_A_trivial_to_16_Delta4"] is True,
        "detPhi_4": ga["wedderburn"]["det_Phi"] == 4,
        "detP_minus1": ga["wedderburn"]["det_P"] == -1,
        "wed_ok": ga["wedderburn"]["Wedderburn_transpose_maps_A_pauli_to_4_M2"] is True,
        "gauge_ok": ga["diagonal_sign_gauge_maps_A_alt_to_A_triv"] is True,
        "cyc_flat": ga["cyclotomic_z3sq"]["all_flat_balanced"] is True,
        "cyc_ranks": ga["cyclotomic_z3sq"]["profile_ranks"] == [9, 9, 9],
        "group_pairs_ok": all(
            r["profiles_equal"] and r["flat_quantum_values_equal_for_all_theta"]
            for r in ga["group_pair_blindness"]),
    }
    add("C10", "group_algebra_GL_relations_and_flat_blindness", all(grp_checks.values()),
        "exact Fourier 16 Delta_4, Wedderburn+transpose 4 M_2, sign gauge; Q(zeta_3) Z_3^2 nondeg Gram 9I_9; equal-profile group pairs flat-value blind",
        grp_checks)

    # C11 p4
    p4 = ex["p4_certificate"]
    p4_checks = {
        "norm": p4["normalization_ok"] is True,
        "unique": p4["all_rest_fibres_unique"] is True,
        "marginals": p4["marginals_match"] is True,
        "marginal_strings": [[core.frac_str(x) for x in m] for m in p4["diagonal_marginals"]] == [
            ["1/2", "1/2", "0", "0"], ["1/3", "1/3", "1/3", "0"],
            ["1/4", "1/4", "1/4", "1/4"]],
        "in_full": p4["p4_in_full_moment_polytope"] is True,
        "cited_thm": "Theorem 1.4" in p4["p4_notin_Delta_M2_cited"],
    }
    add("C11", "p4_exact_moment_certificate_and_conditional_separation", all(p4_checks.values()),
        "exact 6-term squared-weight p4: weights sum 1, unique rest fibres, marginals (1/2,1/2,0,0),(1/3,1/3,1/3,0),(1/4)^4; non-membership in Delta(M_2) cited Theorem 1.4",
        p4_checks)

    # C12 matched pair ledger
    ledger = raw["matched_pair_ledger"]
    lmap = {tuple(r["pair"]): r for r in ledger}
    ledger_checks = {
        "count_13": len(ledger) == 13,
        "all_B_matched": all(r["B_matched"] is True for r in ledger),
        "T_open": "open" in lmap[("T_trivial", "T_pauli")]["status"],
        "OA_open": "open" in lmap[("OA_plus", "OA_minus")]["status"],
        "m0m1_sep": "separated" in lmap[("m0", "m1")]["status"],
        "tsk_sep": "separated" in lmap[("T_sk", "S_prime")]["status"],
        "D2W3_sep": "separated" in lmap[("D_2", "W_3")]["status"],
        "Delta4_cond": "conditional" in lmap[("Delta_4", "M_2")]["status"],
        "Y3U3_open": "open" in lmap[("Y_3", "U_3_cw2")]["status"],
        "A_F2_cond": "conditional" in lmap[("A_F2^2_triv", "A_F2^2_pauli")]["status"],
    }
    add("C12", "matched_pair_ledger_statuses", all(ledger_checks.values()),
        "13 matched pairs recorded with honest separation/conditional/open statuses",
        ledger_checks)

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
    theorem_keys = {"SSP2-%d" % i for i in range(1, 10)}
    open_ids = {p["id"] for p in raw["open_problems"]}
    c13 = {
        "claims_ok": claims_ok,
        "claim_rows_ge_10": claim_rows >= 10,
        "notes_ok": notes_ok,
        "theorem_keys": theorem_keys.issubset(set(raw["theorems"])),
        "open_ids": {"OPEN-SSP2-%d" % i for i in range(1, 11)}.issubset(open_ids),
        "risks_ge_10": len(raw["residual_risks"]) >= 10,
        "no_priority_risk": any("No priority or novelty" in x for x in raw["residual_risks"]),
        "no_omega_claim_def": "no unproved omega>2" in raw["definitions"]["no_omega_claim"],
    }
    add("C13", "theorems_open_problems_claims_notes_risks", all(c13.values()),
        "theorems SSP2-1..9, open OPEN-SSP2-1..10, residual risks, claims.tsv prefixed %s, notes.md present" % PREFIX,
        {"claims": claim_rows, "open": len(open_ids),
         "risks": len(raw["residual_risks"]), **c13})

    # C14 determinism and no-float serialization
    digest = _determinism_digest()
    payload_obj = core.jsonable(raw)
    floats = _find_floats(payload_obj)
    c14 = {
        "digest_matches": digest == raw["determinism_digest"],
        "no_floats_in_payload": len(floats) == 0,
        "digest_hex_len": len(digest) == 64,
    }
    add("C14", "determinism_digest_and_no_float_payload", all(c14.values()),
        "recomputed exact digest matches; serialized payload contains no float values",
        c14)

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
    payload_obj = core.jsonable(raw)
    payload = json.dumps(payload_obj, sort_keys=True, indent=2) + "\n"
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
        "theorem_count": len(raw["theorems"]),
        "open_problem_count": len(raw["open_problems"]),
        "failed_checks": failed,
        "parameters": raw["parameters"],
        "notes": (
            "Round-18 Wave-12 spectral-support lane: exact matched catalogue and "
            "complete labelled profiles (33 tensors, group-algebra families, m0/m1 "
            "charpoly factorization); elementary lower flat-evaluation theorem "
            "E_theta=R_theta=M^theta with m0/m1 brackets; exact WDGC13-polytope "
            "support functionals, quantum functional and purity-sum orbit-supremum "
            "separating D_2/W_3; torus phase-blindness and m0/m1 diagonal-filter "
            "witness; majorization/pure-corner no-go; candidate rank-vector "
            "invariant no-gos; exact GL-invariant slice maxrank separations of "
            "T_sk/S_prime (2 vs 3) and m0/m1 dual slice maxrank (3 vs 2); exact "
            "Fourier/Wedderburn group-algebra relations, p_4 moment certificate and "
            "conditional Delta_4/M_2 separation; no new universal spectral point and "
            "no omega>2 claim."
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
