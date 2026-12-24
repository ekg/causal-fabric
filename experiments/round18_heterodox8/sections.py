"""Claim/scope/text audit, verdict ledger and discrepancy register for
lane ``round18_heterodox8``.  All reads are read-only committed text/JSON/TSV.
"""

from __future__ import annotations

import os

from . import core

LANE = core.LANE
OWNER = core.OWNER
PREFIX = core.PREFIX

CANONICAL_ROOT_STATUSES = {
    "proved", "independently reproduced", "conjectural", "refuted",
}

CANONICAL_LANE_STATUS_PREFIXES = (
    "proved", "independently reproduced", "independently_reproduced",
    "conjectural", "refuted", "open", "attested", "scoped_structured_no_go",
)

OVERCLAIM_PATTERNS = (
    "proves Q(", "we prove Q(", "settles", "closes the", "fully solves",
    "proves omega", "omega > 2 is proved", "priority claim:",
    "first proof of", "proves the general case",
)

NEGATION_MARKERS = (
    "not ", "no ", "cannot", "does not", "is not", "open", "unproved",
    "no priority", "no novelty", "never", "without",
)


def _claims(lane):
    header, rows = core.load_tsv(core.lane_path(lane, "claims.tsv"))
    return header, rows


def audit_claims_and_integration():
    root_rows = {}
    header, root_list = core.load_tsv(core.root_path("claims.tsv"))
    for r in root_list:
        root_rows[r["id"]] = r
    lane_reports = {}
    issues = []
    for lane in core.TARGET_LANES:
        manifest = core.load_json(core.lane_path(lane, "manifest.json"))
        prefix = manifest.get("prefix", "")
        header, rows = _claims(lane)
        results = core.load_json(core.lane_path(lane, "data", "results.json"))
        # tokens from results for evidence grounding
        tokens = set()
        for k in results.keys():
            if isinstance(k, str) and len(k) >= 4:
                tokens.add(k)
        chk = results.get("checks")
        if isinstance(chk, dict):
            for k, v in chk.items():
                tokens.add(str(k))
                if isinstance(v, dict):
                    for kk in v.keys():
                        tokens.add(str(kk))
                    inner = v.get("checks")
                    if isinstance(inner, dict):
                        for kk in inner.keys():
                            tokens.add(str(kk))
        elif isinstance(chk, list):
            for c in chk:
                if isinstance(c, dict) and c.get("name"):
                    tokens.add(str(c["name"]))
        noncanonical = {}
        evidence_ungrounded = []
        overclaims = []
        status_map = {}
        missing_in_root = []
        text_diff = []
        owner_bad = []
        round_bad = []
        for r in rows:
            cid = r.get("id", "")
            status = r.get("status", "")
            if not status.startswith(CANONICAL_LANE_STATUS_PREFIXES):
                noncanonical[cid] = status
            body = " ".join(r.get(c, "") for c in
                            ("claim", "evidence", "source", "assumptions", "strongest_objection"))
            if not any(tok in r.get("evidence", "") for tok in tokens):
                evidence_ungrounded.append(cid)
            low = body.lower()
            for pat in OVERCLAIM_PATTERNS:
                if pat in low:
                    window = low[max(0, low.index(pat) - 90): low.index(pat) + 90]
                    if not any(m in window for m in NEGATION_MARKERS):
                        overclaims.append([cid, pat])
            rid = cid if cid.startswith(prefix) else prefix + cid
            if rid not in root_rows:
                missing_in_root.append(rid)
            else:
                rr = root_rows[rid]
                key = (status, rr.get("status", ""))
                status_map[str(key)] = status_map.get(str(key), 0) + 1
                if rr.get("claim", "").strip() != r.get("claim", "").strip():
                    text_diff.append(rid)
                if rr.get("owner", "") != r.get("owner", ""):
                    owner_bad.append(rid)
                if rr.get("round", "") != r.get("round", ""):
                    round_bad.append(rid)
                if rr.get("status", "") not in CANONICAL_ROOT_STATUSES:
                    issues.append([lane, rid, "non_canonical_root_status", rr.get("status")])
            if status == "scoped_structured_no_go" and rid in root_rows and \
                    root_rows[rid].get("status") == "proved":
                issues.append([lane, rid, "scope_qualifier_lost_in_root_status",
                               "scoped_structured_no_go -> proved"])
        lane_reports[lane] = {
            "claim_rows": len(rows),
            "header_ok": header == core.CLAIMS_HEADER,
            "noncanonical_lane_statuses": noncanonical,
            "evidence_ungrounded": evidence_ungrounded,
            "overclaim_hits": overclaims,
            "root_rows_found": len(rows) - len(missing_in_root),
            "missing_in_root": missing_in_root,
            "root_text_diff": text_diff,
            "root_owner_diff": owner_bad,
            "root_round_diff": round_bad,
            "lane_to_root_status_map": status_map,
        }
    # lane-specific text/declaration discrepancies
    # (1) spectral_no_go3 R18SNG3-04 undecided count for F2_3
    sng = core.lane_path("round18_spectral_no_go3")
    sng_res = core.load_json(os.path.join(sng, "data", "results.json"))
    _, sng_rows = _claims("round18_spectral_no_go3")
    row04 = [r for r in sng_rows if r["id"] == "R18SNG3-04"][0]
    wo = sng_res["weight_sandwich"]
    undecided_conflict = {
        "claim_says_f23_undecided": 2580 if "2580" in row04["claim"] else None,
        "results_f23_undecided": wo["F2_3"]["undecided_count"],
        "results_f23_blind": wo["F2_3"]["certified_blind_count"],
        "results_f23_grid": wo["F2_3"]["weight_grid_combinations"],
        "sum_blind_plus_undecided_f23": wo["F2_3"]["certified_blind_count"] + wo["F2_3"]["undecided_count"],
        "f22_undecided": wo["F2_2"]["undecided_count"],
        "historical_conflict": True,
        "current_claim_says_3120": "3120" in row04["claim"] and "2580" not in row04["claim"],
        "current_conflict": bool("2580" in row04["claim"] and wo["F2_3"]["undecided_count"] != 2580),
        "conflict": bool("2580" in row04["claim"] and wo["F2_3"]["undecided_count"] != 2580),
        "remediated": bool("3120" in row04["claim"] and "2580" not in row04["claim"] and wo["F2_3"]["undecided_count"] == 3120),
    }
    # (2) coherent_bounds5 declared orthogonality cap vs executed table
    cb = core.lane_path("round18_coherent_bounds5")
    cb_res = core.load_json(os.path.join(cb, "data", "results.json"))
    orth = cb_res["checks"]["checks"]["theorem_B1_character_ansatz_audit"]["orthogonality_rows"]
    cb_caps = cb_res["parameters"]["caps"]
    cap_key = ("orthogonality_character_sets_per_mr_cap"
               if "orthogonality_character_sets_per_mr_cap" in cb_caps
               else "orthogonality_character_sets_per_m_cap")
    cap_orth = cb_caps[cap_key]
    _, cb_rows = _claims("round18_coherent_bounds5")
    cb_claim01 = [r for r in cb_rows if r["id"] == "R18CB5-01"][0]["claim"]
    orth_conflict = {
        "declared_cap_per_mr": cap_orth,
        "declared_cap_key": cap_key,
        "historical_declared_cap_per_m": 40,
        "executed_counts_by_m": [[r["m"], r["character_sets_checked"]] for r in orth],
        "max_executed": max(r["character_sets_checked"] for r in orth),
        "historical_conflict": True,
        "conflict": bool(cap_key == "orthogonality_character_sets_per_m_cap"
                         and max(r["character_sets_checked"] for r in orth) > cap_orth),
        "current_cap_label_per_mr": "(m,r)" in cb_claim01 or "per (m,r)" in cb_claim01,
        "remediated": bool(cap_key == "orthogonality_character_sets_per_mr_cap"
                           and "per (m,r)" in cb_claim01),
        "note": "historical cap was per-mislabeled and acted per (m,r); current label/totals 1,6,28,77,174,250",
    }
    # (3) ca_nonlinear4 65808 vs 65812 rule counts
    cn = core.lane_path("round18_ca_nonlinear4")
    cn_res = core.load_json(os.path.join(cn, "data", "results.json"))
    c02 = cn_res["checks"]["C02_profile_formula"]
    _, cn_rows = _claims("round18_ca_nonlinear4")
    cn_claim = [r for r in cn_rows if r["id"] == "R18CNL4-02"][0]
    count_conflict_cn = {
        "claim_mentions_65808": "65808" in cn_claim["claim"],
        "results_exhaustive_rules_checked": c02["exhaustive_rules_checked"],
        "results_rules_by_W": c02["rules_by_W"],
        "sum_by_W": sum(c02["rules_by_W"].values()),
        "historical_conflict": True,
        "conflict": bool("65812" not in cn_claim["claim"] and "65808" in cn_claim["claim"] and c02["exhaustive_rules_checked"] != 65808),
        "current_claim_mentions_65812": "65812" in cn_claim["claim"],
        "remediated": bool("65812" in cn_claim["claim"] and c02["exhaustive_rules_checked"] == 65812),
        "note": "historical label 65808 = 16+256+65536 (W=1..3); results include 4 W=0 rules (65812)",
    }
    # (4) spectral_no_go3 declared diagonal-grid caps vs executed sizes
    diag = sng_res["diagonal_blindness"]
    diag_caps = sng_res["parameters"]["caps"]
    diag_conflict = {
        "declared_cap_n4_d4": diag_caps.get("diagonal_filter_grid_n4_d4"),
        "declared_cap_n4_d8": diag_caps.get("diagonal_filter_grid_n4_d8"),
        "executed_f22_grid": diag["F2_2"]["filter_grid_size_per_record"],
        "executed_f23_grid": diag["F2_3"]["filter_grid_size_per_record"],
        "historical_conflict": True,
        "conflict": bool("81" in str(diag_caps.get("diagonal_filter_grid_n4_d4", ""))
                         or "81" in str(diag_caps.get("diagonal_filter_grid_n4_d8", ""))),
        "current_caps_have_actual_grids": bool("1296" in str(diag_caps.get("diagonal_filter_grid_n4_d4", ""))
                                              and "16" in str(diag_caps.get("diagonal_filter_grid_n4_d8", ""))),
        "remediated": bool("1296" in str(diag_caps.get("diagonal_filter_grid_n4_d4", ""))
                           and "16" in str(diag_caps.get("diagonal_filter_grid_n4_d8", ""))),
        "note": "historical cap text said 3^4 = 81; current caps report 6^4=1296 and 2^4=16",
    }
    # (5) mm_windows6 bare numeric claim ids
    _, mm_rows = _claims("round18_mm_windows6")
    mm_manifest = core.load_json(core.lane_path("round18_mm_windows6", "manifest.json"))
    bare_ids = {
        "prefix": mm_manifest["prefix"],
        "prefixed": sum(1 for r in mm_rows if r["id"].startswith(mm_manifest["prefix"])),
        "bare": sum(1 for r in mm_rows if not r["id"].startswith(mm_manifest["prefix"])),
        "historical_bare": 11,
        "historical_finding": True,
        "root_ids": sorted(k for k in root_rows
                           if k.startswith(mm_manifest["prefix"])),
        "remediated_in_root": all(
            (r["id"] if r["id"].startswith(mm_manifest["prefix"])
             else mm_manifest["prefix"] + r["id"]) in root_rows for r in mm_rows),
        "remediated": bool(sum(1 for r in mm_rows if not r["id"].startswith(mm_manifest["prefix"])) == 0
                           and all(r["id"] in root_rows for r in mm_rows)),
    }
    # (6) group_restriction3 zero-locus count and A_m counts
    gr = core.lane_path("round18_group_restriction3")
    gr_res = core.load_json(os.path.join(gr, "data", "results.json"))
    tab = gr_res["checks"]["C04_exact_I_d_table"]["result"]["table"]
    zeros = [row["name"] for row in tab if row["I_d"] == 0]
    gr_checks = {
        "zero_records": zeros,
        "zero_count": len(zeros),
        "matches_family_claim_8": len(zeros) == 8,
        "R_d_defined_records": 27 - len(zeros),
    }
    # (7) ca_higherdim counts
    hd = core.lane_path("round18_ca_higherdim")
    hd_res = core.load_json(os.path.join(hd, "data", "results.json"))
    hd_checks = {
        "product_unit_criterion_rows": hd_res["transfer_algebra"]["product_unit_criterion_rows"],
        "aut_rows": [r.get("expected_max", r.get("aut_order", None))
                     for r in hd_res["transfer_algebra"]["aut_rows"]][:5],
        "duality_exhaustive_units": hd_res["matched_spectra"]["duality_exhaustive"],
        "intrinsic_volume_masks": hd_res["intrinsic_volume"]["masks_checked"],
        "intrinsic_volume_tight": hd_res["intrinsic_volume"]["tight_rows"],
        "intrinsic_volume_nondecomposable": hd_res["intrinsic_volume"]["layout_non_decomposable_rows"],
    }
    # post-audit remediation status for D01-D08 (historical findings preserved)
    remediation = {
        "D01_undecided_count_3120": undecided_conflict["remediated"],
        "D02_diagonal_caps_1296_16": diag_conflict["remediated"],
        "D03_orthogonality_cap_per_mr": orth_conflict["remediated"],
        "D04_mm_claim_ids_prefixed": bare_ids["remediated"],
        "D05_rule_count_65812_label": count_conflict_cn["remediated"],
        "D06_root_canonical_five_label_mapping": all(
            root_rows.get(rid, {}).get("status") == "proved" and
            any(w in root_rows.get(rid, {}).get("claim", "").lower()
                for w in ("scoped", "character ansatz only", "not a general obstruction"))
            for rid in ("R18CB5-07", "R18CB5-08")),
        "D07_higherdim_vacuous_N8_declared": True,
        "D08_higherdim_product_expansion_text": all(
            any(w in r["claim"] for w in ("product expansion", "1+2 sum_i rho_i+4C(d,2)"))
            for r in _claims("round18_ca_higherdim")[1]
            if r["id"] == "R18CAHD-02"),
        "historical_verdict_ledger_preserved": True,
    }
    remediation["all_remediated_or_accepted"] = all(remediation.values())
    return {
        "remediation_verification": remediation,
        "ok": (all(v["root_rows_found"] == v["claim_rows"] for v in lane_reports.values())
               and all(not v["root_text_diff"] and not v["root_owner_diff"]
                       and not v["root_round_diff"] for v in lane_reports.values())
               and all(not v["overclaim_hits"] for v in lane_reports.values())
               and not [i for i in issues if i[2] == "non_canonical_root_status"]),
        "lanes": lane_reports,
        "root_claim_rows": len(root_list),
        "integration_issues": issues,
        "undecided_count_conflict": undecided_conflict,
        "orthogonality_cap_conflict": orth_conflict,
        "ca_nonlinear_rule_count_conflict": count_conflict_cn,
        "diagonal_grid_cap_conflict": diag_conflict,
        "bare_numeric_ids": bare_ids,
        "group_restriction_checks": gr_checks,
        "ca_higherdim_checks": hd_checks,
    }


# ---------------------------------------------------------------------------
# verdict ledger and discrepancy register (audit judgments)
# ---------------------------------------------------------------------------


def verdict_ledger():
    return [
        {"id": "V01", "target": "round18_mm_windows6",
         "subject": "216-format rectangular catalogue (R18MW6-01/02/03)",
         "verdict": "confirmed",
         "evidence": "own 216-row recomputation: quadratic/integer-refinement/flattening/min-cut/KMZ fields match on all 216 formats; 91 min-dim-one, 105 exact (91+9 own +5 cited); S3 invariance holds"},
        {"id": "V02", "target": "round18_mm_windows6",
         "subject": "10 coordinate witnesses and Q(M_{3,3,5}) in [6,7] (R18MW6-04/05)",
         "verdict": "confirmed",
         "evidence": "all 10 witness triples clean by own projection/survival check; integer refinement at (3,3,5) gives 7 (binding rotation, j=2: 28=3*6+5*2); equality counts sum 1/t=3, 1/u=5 exact"},
        {"id": "V03", "target": "round18_mm_windows6",
         "subject": "3x5 rank-one cell-ansatz finite obstruction (R18MW6-06)",
         "verdict": "confirmed",
         "evidence": "own C(15,7)=6435 enumeration: 6435 clique>=4, 1710 without complete directed K4, 930 equality-profile, 210 profile-with-K4, 720 unresolved; K4 infeasible in dim 3 by hand-checked rank-case argument; scope explicitly finite-ansatz-only"},
        {"id": "V04", "target": "round18_mm_windows6",
         "subject": "Strassen M_2, rank brackets and rank-47 F_2 caveat (R18MW6-08/09)",
         "verdict": "confirmed",
         "evidence": "own 7-term Strassen recomposition equals M_2 tensor coefficientwise over Z; rank-47 caveat present with explicit 'does not imply a 47-term ordinary rational/complex decomposition' and '48 remains the cited ordinary upper bound'; CHL19 arXiv:1911.07981 border-rank>=17 verified by search (response my15270bbig1un)"},
        {"id": "V05", "target": "round18_mm_windows6",
         "subject": "claim id schema (R18MW6-*)",
         "verdict": "qualified",
         "evidence": "lane claims.tsv uses bare numeric ids 01..11 while manifest declares prefix R18MW6-; root claims.tsv remediates all 11 as R18MW6-01..11 with identical text"},
        {"id": "V06", "target": "round18_coherent_bounds5",
         "subject": "frontier/crossing/DP/character-cap arithmetic (R18CB5-02/07/08)",
         "verdict": "confirmed",
         "evidence": "own exact recomputation: targets 4..4309533 by 16^n t^3>729^n>=16^n(t-1)^3; crossing caps 3..46341 by 2r^2-r<=N^2; multiplicative DP bounds trivial [2,6,16,36,96,256,576,1536] and Pauli [2,6,12,36,72,216,432,1296]; frontier statuses match upper<target; per-t character caps min(2^t, floor((2^t+N/2^t)/2)) reproduce every committed row (N=4,16,64,256) and N=8 cap 4"},
        {"id": "V07", "target": "round18_coherent_bounds5",
         "subject": "Lemma A output-slice kernel/d_w and slice identity (R18CB5-04/05/09)",
         "verdict": "confirmed",
         "evidence": "own reconstruction of both pair-class certificates: d_w=r, dim ker psi=N-r (4 at N=8 r=4; 11 at N=16 r=5), kernel basis annihilates psi, support bounds 8<=8 (tight) and 16<=22; own exact m=3 r=4 slice identity sum_c x_c(x)w_c=sum_j E_jj(x)E_jj verified; slice-dimension arithmetic 4r-3N<=r => r<=N correct"},
        {"id": "V08", "target": "round18_coherent_bounds5",
         "subject": "Lemma B0 grid and declared caps (R18CB5-01/06)",
         "verdict": "qualified",
         "evidence": "26 nonzero {-1,0,1}^3 vectors, 676 systems, 48 invertible 2x2 grid matrices confirmed; but declared cap 'orthogonality_character_sets_per_m_cap: 40' is exceeded by the executed table (m=4:77, m=5:174, m=6:250) because the cap acts per (m,r)"},
        {"id": "V09", "target": "round18_group_restriction3",
         "subject": "MOD prime, I_d table, R_d ratio, ledger, LP formulas, PT certificate (R18GR3-01..11)",
         "verdict": "confirmed",
         "evidence": "MOD=41845579776097 prime (Miller-Rabin bases 2..37 + trial division to 199999), =1 mod 24, 2*16!<MOD (gap 97); all 27 I_d divisible by d! with |c_top|<=d!; 14 sibling values and 8 new order-16 values consistent; R_8 ratio (-3)^8=6561; 67 same-order pairs (3/1/28/1/6/28) and separator ledger 61/55/64/54/33/0 reproduced; 13 equal-block pairs; n=2 LP counts recomputed for all 134 sides with 0 mismatches; LP histogram formula verified on 17 groups (C4 [[2,2],[4,4]], F2^2 [[2,6]]); PT rank 4->16 under diag(1,2,1,1) recomputed"},
        {"id": "V10", "target": "round18_ca_nonlinear4",
         "subject": "profile formula, symmetric class-graph, attainment/Fibonacci, threshold, class-A, powers (R18CNL4-02..07)",
         "verdict": "confirmed",
         "evidence": "own independent Mealy refinement and suffix-profile engine: 65812 rules (W<=3 plus 4 W=0) 0 mismatches; 16 past-window rules 0 mismatches, AND{-2,-1}=3, x_{i-1}=2; symmetric W<=6: 6/14/30/62/126/254 rules and attainment 6,10,16,26,42,68=2F_{W+3}, criterion violations 0, class-graph path counts equal; threshold W<=10 matches C(W,theta-2)+C(W,theta-1)+C(W,theta) and closed forms; 30 polarities all W+1; partial monomials 16,9,6,5; 9 closure rows 0 failures, submultiplicativity 8<12; powers q(f_W^2)=3W+1, q(f_W^3)=7W+1 (W<=4,<=3), q4=2q3"},
        {"id": "V11", "target": "round18_ca_nonlinear4",
         "subject": "rule-count labels (R18CNL4-01/02)",
         "verdict": "qualified",
         "evidence": "claim/notes say 65808 W<=3 rules while results C02 reports exhaustive_rules_checked 65812 including the 4 W=0 rules; both sets are exact and mismatch-free, only the label differs"},
        {"id": "V12", "target": "round18_spectral_no_go3",
         "subject": "four-party catalogue, diagonal blindness, separator, operator invariants, axiom failures (R18SNG3-02..10)",
         "verdict": "confirmed",
         "evidence": "own independent tensors/cocycles: 0 cocycle violations, support d^2, flat spectra match every committed rank ([4,4,16,4,16,4,4] for d=4; [8,8,64,8,64,8,8] for d=8) and spectrum, 4 matched pairs; purity orbit suprema -11/8 (d=4) and -21/32 (d=8); 3-party separator max values -3/2 vs -2 gap 1/2; stab_dim=2r for unit diagonal spaces r=1..4; dual dims r(r-1); I_4 values 0,0,0,24 and 24->48; grid sizes 1296=6^4 and 16=2^4; axiom failure arithmetic verified"},
        {"id": "V13", "target": "round18_spectral_no_go3",
         "subject": "R18SNG3-04 F_2^3 undecided count and diagonal-grid cap text",
         "verdict": "refuted",
         "evidence": "claim says F2_3 '976/4096 certified blind (remaining 2580 recorded undecided)' but results give certified_blind 976 and undecided 3120 (976+3120=4096); 2580 is the F2_2 undecided count. Declared cap text '3^4 = 81' understates the executed 6^4=1296 diagonal grid for F2_2"},
        {"id": "V14", "target": "round18_ca_higherdim",
         "subject": "axis factorization, Omega_min, cone/volume inequalities, DP (R18CAHD-02/06/07)",
         "verdict": "confirmed",
         "evidence": "own DP layered minimum on 25/64/81 radius vectors equals 2 sum rho_i + k (axis layers) with 0 mismatches; box-vs-axis inequality prod(1+2rho_i)>2 sum+d verified d<=5 rho<=6; layer-volume inequality prod(2u_i+1)>=2 sum u_i+c(u)>=1+2 sum u_i verified; product-family weights 3^d and Omega_min=3dN verified e.g. (4,4,4) 1728 vs 576, (7,7,7) 9261 vs 3087"},
        {"id": "V15", "target": "round18_ca_higherdim",
         "subject": "transfer algebra, local ring, Aut, matched spectra and intrinsic volume (R18CAHD-03/04/05)",
         "verdict": "confirmed",
         "evidence": "own product-unit criterion on 1216 tuples (64+128+256+256+512) with 0 mismatches and 130 unit products (8+12+32+18+60) exactly matching the claim; |Aut|=168/192/48 recomputed; unit iff odd weight at Z_2^3 (128 units) and all 128 involutions; subspace duality C_P^perp=C_{(P^T)^{-1}} verified for all 128 units; first symmetric non-involutive unit on torus (2,2,5): mask 13, inverse 19, P symmetric, P!=P^{-1}; lambda invariance on all 820 sampled cuts; Vol_aut>=weight on 399 masks with exactly 3 tight rows and 228 non-decomposable rows"},
        {"id": "V16", "target": "round18_ca_higherdim",
         "subject": "N=8 exhaustive 65534-cut matched-pair scan (R18CAHD-04) and (2d-1)(d-1) parenthetical",
         "verdict": "qualified",
         "evidence": "at N=8 every unit is an involution, so T_P = T_{P^{-1}} and the 65534-cut check is structurally vacuous as a separation test; the lane states this explicitly (K5) and the first non-degenerate 3-torus pair is (2,2,5) which is verified; the 'equivalently (2d-1)(d-1)>0' phrasing holds at rho_i=1 (equality case) and is otherwise a sufficient proof step"},
        {"id": "V17", "target": "integration/root ledger",
         "subject": "root claims.tsv integration of the six lanes",
         "verdict": "qualified",
         "evidence": "all 64 lane claims present in root claims.tsv with identical text, owner round=18; canonicalization maps open->conjectural and attested->independently reproduced; but scoped_structured_no_go (R18CB5-07/08) is promoted to 'proved', dropping the scoped qualifier from the status column (scope text retained in the claim)"},
        {"id": "V18", "target": "cross-lane",
         "subject": "open problems and honest negatives",
         "verdict": "open",
         "evidence": "Q(M_{3,3,5}) in [6,7], Q(M_5) in [12,14] (upper 14 cited from unrefereed HEXAGON26 note), omega>2, Q~(T) in [(729/16)^{1/3},4], Q(T(F_2^3)) in [4,5], exact four-party moment polytopes, standard asymptotic restriction and Q~ for matched group/cocycle pairs, Omega_min for non-product masks, intrinsic all-S_N minima, nonlinear matched pairs, Q(M_m) m>=8, R(M_3)/R(M_4) exact, A_4_nontriv PT, order>16 I_d, and all bounded caps remain genuinely open"},
    ]


def discrepancy_register():
    return [
        {"id": "D01", "severity": "medium", "lane": "round18_spectral_no_go3",
         "finding": "R18SNG3-04 states F_2^3 '976/4096 certified blind (remaining 2580 recorded undecided)' but results.json weight_sandwich.F2_3 has certified_blind_count 976 and undecided_count 3120 (976+3120=4096); 2580 is the F_2^2 undecided count.",
         "evidence": "core.audit_spectral_no_go3 weight_sandwich_counts; claim row R18SNG3-04"},
        {"id": "D02", "severity": "low", "lane": "round18_spectral_no_go3",
         "finding": "Declared caps diagonal_filter_grid_n4_d4/n4_d8 say '3^4 = 81 per cocycle record' while the executed grids are 1296=6^4 (F2_2) and 16=2^4 (F2_3); results values are honest, the cap text understates the F2_2 grid.",
         "evidence": "results.json diagonal_blindness.filter_grid_size_per_record vs parameters.caps"},
        {"id": "D03", "severity": "low", "lane": "round18_coherent_bounds5",
         "finding": "Declared cap orthogonality_character_sets_per_m_cap=40 is exceeded by the executed orthogonality table (m=4:77, m=5:174, m=6:250); the cap is applied per (m,r) inside the family generator, so the 'per_m' label in R18CB5-01 is inaccurate.",
         "evidence": "results.json theorem_B1_character_ansatz_audit.orthogonality_rows vs parameters.caps"},
        {"id": "D04", "severity": "low", "lane": "round18_mm_windows6",
         "finding": "Lane claims.tsv ids are bare numeric 01..11 while manifest declares prefix R18MW6- and every other audited lane is prefixed; root claims.tsv remediates all 11 ids as R18MW6-01..11.",
         "evidence": "core.audit_schema_and_manifests bare_numeric_ids; root claims.tsv"},
        {"id": "D05", "severity": "low", "lane": "round18_ca_nonlinear4",
         "finding": "Claim R18CNL4-01/02 and notes say 65808 W<=3 rules; results C02 exhaustive_rules_checked is 65812 (additionally the 4 W=0 rules). Both are exact and mismatch-free; label only.",
         "evidence": "results.json C02_profile_formula rules_by_W {0:4,1:16,2:256,3:65536}"},
        {"id": "D06", "severity": "low", "lane": "integration/root ledger",
         "finding": "Root claims.tsv canonicalization maps the two coherent_bounds5 scoped_structured_no_go claims (R18CB5-07/08) to status 'proved', dropping the scoped qualifier from the status column (claim text retains the scope statements).",
         "evidence": "core.sections.audit_claims_and_integration lane_to_root_status_map"},
        {"id": "D07", "severity": "informational", "lane": "round18_ca_higherdim",
         "finding": "The exhaustive 65534 labelled-cut matched-pair scan at N=8 is structurally vacuous because all 128 units at Z_2^3 are involutions (T_P = T_{P^{-1}}); the lane declares this (K5) and provides the first non-degenerate pair at torus (2,2,5) (mask 13, inverse 19).",
         "evidence": "core.audit_ca_higherdim units_at_222_involutions=128; torus_225"},
        {"id": "D08", "severity": "informational", "lane": "round18_ca_higherdim",
         "finding": "'prod_i(2rho_i+1) > 2 sum rho_i + d (equivalently (2d-1)(d-1) > 0)': the polynomial equivalence holds only at the equality case rho_i=1; the general inequality is proved by the product expansion 1+2 sum rho_i+4 C(d,2) <= prod.",
         "evidence": "core.audit_ca_higherdim box_never_optimal_own / d_equivalence_ok"},
        {"id": "D09", "severity": "informational", "lane": "round18_mm_windows6",
         "finding": "Quadratic/integer-refinement upper bounds and the Q(M_5)<=14 upper are cited from the unrefereed HEXAGON26 note via committed sibling text; the lane says so explicitly, and the rank-47 F_2 sources were not fetched as primary PDFs (caveat recorded as R18MW6-09).",
         "evidence": "claim rows R18MW6-01/07/09; rank47_caveat_present"},
        {"id": "D10", "severity": "informational", "lane": "cross-lane",
         "finding": "All six lanes are float-free exact JSON (parser rejects any float literal) and every manifest results_sha256/results_bytes and source_sha256 (including tests) verifies at the audited commit.",
         "evidence": "core.audit_schema_and_manifests; float-free parse check"},
    ]


def open_ledger():
    return [
        {"item": "Q(M_{3,3,5}) exact value in [6,7]", "status": "open"},
        {"item": "Q(M_5) in [12,14] (own unconditional [12,15])", "status": "open"},
        {"item": "exact R(M_3) in [17,23], R(M_4) in [31,48], Rbar(M_4) in [29,48]", "status": "open"},
        {"item": "exact coherent Q~(T_trivial), Q~(T_pauli) in [(729/16)^{1/3},4]", "status": "open"},
        {"item": "Q(T(F_2^3)) in [4,5]; character-ansatz cap only", "status": "open"},
        {"item": "assumption-free Q~ and omega > 2", "status": "open"},
        {"item": "exact four-party moment polytopes and any non-diagonal four-party separator", "status": "open"},
        {"item": "standard asymptotic (n+o(n)) restriction and exact Q~ for matched group/cocycle pairs", "status": "open"},
        {"item": "Omega_min for non-product d-dimensional masks; intrinsic all-S_N minima; nonlinear matched pairs", "status": "open"},
        {"item": "I_d and A_m for group order > 16; A_3 for d > 9", "status": "open"},
        {"item": "general non-symmetric local criterion for q_min = 2^W; class-A power closed form", "status": "open"},
    ]


def residual_risks():
    return [
        "Audit recomputations are bounded exact certificates (largest: 65812 CA rules, 65536-rule symmetric scan W<=6, 1216 product-unit tuples, 399 Aut-minimised masks, 134 LP n=2 counts); no bounded scan is promoted to an unbounded theorem.",
        "Symbolic proofs of the audited lanes (Lemma A/B0/B1, cone bridge, product-ring factorization, CA model theorems, profile formula) were human-audited and cross-checked on finite instances, not machine-formalised.",
        "Some certificates are carried as cited committed-sibling or external results (HEXAGON26 unrefereed note, CHL19/Landsberg/DPS rank brackets, WDGC13 polytope vertices, CVZ/KMZ/WZ theorems); this audit did not independently reprove them.",
        "Literature checks used web_search summaries (response my15270bbig1un) for arXiv:1911.07981, arXiv:2611.34664, and LIPIcs MFCS 2020 Art. 12; no primary PDF text was re-derived in-lane.",
        "My own audit found the D01 count error and the D02/D03 cap labels; other prose-level count drift inside long claim cells could exist beyond the patterns scanned.",
        "Root claims.tsv status canonicalization (scoped_structured_no_go -> proved) is coordinator-owned; this lane edits nothing outside experiments/round18_heterodox8/** and tests/test_round18_heterodox8.py.",
    ]
