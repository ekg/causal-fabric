"""Run lane-4 h>=2 response-matched scan and bounded non-frame rectangle search."""

from __future__ import annotations

import json
import time
from pathlib import Path

from experiments.contextual_ca import atlas as ca_atlas
from experiments.contextual_tensor import ca_blocks as cb
from experiments.context4_scan import exact as ex
from experiments.context4_scan import h2_scan
from experiments.context4_scan import rect_search

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DATA_DIR = HERE / "data"
LANE2_DATA = REPO / "experiments" / "contextual_ca" / "data"

SELECTED_H3_OPEN_RULES = (
    0, 1, 5, 6, 18, 22, 26, 30, 33, 37, 45, 57, 71, 75, 90, 91, 102,
    108, 123, 135, 150, 151, 170, 183, 204, 255,
)


def _strip_collision_result(res: dict) -> dict:
    out = {k: v for k, v in res.items() if k not in ("costs", "responses_summary")}
    out["cost_table_sha256"] = ex.sha256_json(
        {c: {str(r): res["costs"][c][r] for r in sorted(res["costs"][c])} for c in res["costs"]}
    )
    return out


def _strip_structural_result(res: dict) -> dict:
    return {
        "w": res["w"],
        "h": res["h"],
        "contexts": res["contexts"],
        "cost_table_sha256": ex.sha256_json(
            {c: {str(r): res["costs"][c][r] for r in sorted(res["costs"][c])} for c in res["costs"]}
        ),
    }


def _lane2_comparison_h2() -> dict:
    """Recompute lane-2 h=2 JSON tables and compare exact fields."""
    open_json = json.loads((LANE2_DATA / "all256_w2h2_ring_scan.json").read_text())
    ring_json = json.loads((LANE2_DATA / "all256_closed_ring.json").read_text())
    mismatches = []
    checked = 0
    for aname, table in open_json["sections"]["alphabets_default_trace_final"].items():
        alpha = tuple(int(x) for x in aname.replace("alpha_", "").split("_"))
        for r in range(256):
            c = h2_scan.open_cost(r, 2, 2, alpha, verify=True)
            e = table[str(r)]
            checked += 1
            if (c["pb"], c["mcc"], c["cc"], c["method"], c["opt"]) != (
                e["pb"], e["mcc"], e["cc"], e["method"], e["opt"]
            ):
                mismatches.append({"section": aname, "rule": r})
    emb_table = open_json["sections"]["periodic_homogeneous_ring_N3_all"]
    for r in range(256):
        c = h2_scan.embedded_ring_cost(r, 2, 2, 3, verify=True)
        e = emb_table[str(r)]
        checked += 1
        if (c["pb"], c["mcc"], c["cc"], c["method"], c["opt"]) != (
            e["pb"], e["mcc"], e["cc"], e["method"], e["opt"]
        ):
            mismatches.append({"section": "periodic_homogeneous_ring_N3_all", "rule": r})
    for oname, table in ring_json["sections"]["N3_h2"].items():
        tm, fm = ca_atlas.RING_OBS_MODES[oname]
        for r in range(256):
            c = h2_scan.closed_ring_cost(r, 3, 2, tm, fm, verify=True)
            e = table[str(r)]
            checked += 1
            if (c["pb"], c["mcc"], c["cc"], c["method"], c["opt"]) != (
                e["pb"], e["mcc"], e["cc"], e["method"], e["opt"]
            ):
                mismatches.append({"section": f"closed_N3_h2:{oname}", "rule": r})
    return {
        "checked_entries": checked,
        "mismatches": len(mismatches),
        "first_mismatches": mismatches[:10],
    }


def _goal_a_level(w: int, h: int, *, include_obs_restrictions: bool) -> dict:
    t0 = time.time()
    # Open-block cut collision groups.
    if h == 2:
        open_rules = list(range(256))
    else:
        open_rules = list(SELECTED_H3_OPEN_RULES)
    open_digests = {r: ex.open_spectrum_digest(r, w, h) for r in open_rules}
    open_groups_doc = ex.collision_groups_from_digests(open_digests, open_rules)

    # Ring spacetime graph tensor cut collision groups.
    ring_digests = {r: ex.ring_spacetime_digest(r, 3, h) for r in range(256)}
    ring_groups_doc = ex.collision_groups_from_digests(ring_digests, list(range(256)))

    open_ctx = h2_scan.open_context_catalog(
        w, h, include_obs_restrictions=include_obs_restrictions
    )
    ring_ctx = h2_scan.ring_context_catalog(3, h)

    # Collision-pair scans.
    open_coll = _strip_collision_result(
        h2_scan.scan_collision_pairs_against_contexts(
            open_groups_doc["groups"], open_ctx, w, h, verify=True
        )
    )
    ring_coll = _strip_collision_result(
        h2_scan.scan_collision_pairs_against_contexts(
            ring_groups_doc["groups"], ring_ctx, w, h, verify=True
        )
    )

    # All-pairs response-equality structural check.
    open_struct = _strip_structural_result(
        h2_scan.structural_response_check_all_pairs(open_ctx, w, h, verify=True)
    )
    ring_struct = _strip_structural_result(
        h2_scan.structural_response_check_all_pairs(ring_ctx, w, h, verify=True)
    )

    open_struct_mismatch = sum(
        c["response_histogram_equal_cost_mismatch_classes"] for c in open_struct["contexts"]
    )
    ring_struct_mismatch = sum(
        c["response_histogram_equal_cost_mismatch_classes"] for c in ring_struct["contexts"]
    )
    open_pred_mismatch = sum(
        c["predicted_class_count_mismatches"] for c in open_struct["contexts"]
    )
    ring_pred_mismatch = sum(
        c["predicted_class_count_mismatches"] for c in ring_struct["contexts"]
    )
    return {
        "w": w,
        "h": h,
        "coverage": {
            "open_rules_for_cut_groups": open_rules,
            "open_rules_count": len(open_rules),
            "open_cut_collision_groups": open_groups_doc,
            "ring_N3_rules": "all 0..255",
            "ring_cut_collision_groups": ring_groups_doc,
            "open_contexts": [c["name"] for c in open_ctx],
            "ring_contexts": [c["name"] for c in ring_ctx],
            "open_spectra_table_sha256": ex.sha256_json(
                {str(r): open_digests[r] for r in open_rules}
            ),
            "ring_spectra_table_sha256": ex.sha256_json(
                {str(r): ring_digests[r] for r in range(256)}
            ),
        },
        "open_collision_scan": open_coll,
        "ring_collision_scan": ring_coll,
        "open_structural_check": open_struct,
        "ring_structural_check": ring_struct,
        "summary": {
            "open_response_histogram_equal_cost_mismatch_classes": open_struct_mismatch,
            "ring_response_histogram_equal_cost_mismatch_classes": ring_struct_mismatch,
            "open_predicted_class_count_mismatches": open_pred_mismatch,
            "ring_predicted_class_count_mismatches": ring_pred_mismatch,
            "open_pairs_with_any_cost_diff": open_coll["pair_stats"].get(
                "pairs_with_any_cost_diff", 0
            ),
            "open_pairs_cost_diff_with_equal_response_histogram": open_coll[
                "response_matched_but_cost_diff_count"
            ],
            "ring_pairs_with_any_cost_diff": ring_coll["pair_stats"].get(
                "pairs_with_any_cost_diff", 0
            ),
            "ring_pairs_cost_diff_with_equal_response_histogram": ring_coll[
                "response_matched_but_cost_diff_count"
            ],
        },
        "elapsed_seconds": round(time.time() - t0, 2),
    }


def _source_hashes() -> dict:
    files = [
        HERE / "exact.py",
        HERE / "h2_scan.py",
        HERE / "rect_search.py",
        HERE / "run_checks.py",
        LANE2_DATA / "all256_w2h2_ring_scan.json",
        LANE2_DATA / "all256_closed_ring.json",
        LANE2_DATA / "cut_spectra_w2h1.json",
        LANE2_DATA / "ring_n3_graph_spectra.json",
    ]
    return {str(p.relative_to(REPO)): ex.sha256_file(p) for p in files if p.exists()}


def build_results() -> dict:
    t0 = time.time()
    goal_a_h2 = _goal_a_level(2, 2, include_obs_restrictions=True)
    goal_a_h3 = _goal_a_level(2, 3, include_obs_restrictions=False)
    goal_b_22 = rect_search.shape_search(
        2,
        2,
        max_frame_pairs=6,
        frame_node_limit=10000,
        frame_time_limit=0.5,
        max_port_pairs=4,
    )
    goal_b_13 = rect_search.shape_search(
        1,
        3,
        max_frame_pairs=8,
        frame_node_limit=10000,
        frame_time_limit=0.5,
        max_port_pairs=4,
    )
    # Explicit exact spectra certificate for a named pair at each shape.
    pair_certs = {}
    for (w, h, r1, r2) in [(2, 2, 90, 150), (1, 3, 5, 6), (1, 3, 90, 150)]:
        pair_certs[f"{w}x{h}:{r1}/{r2}"] = {
            "rule_a_spectra": ex.open_seven_spectra(r1, w, h),
            "rule_b_spectra": ex.open_seven_spectra(r2, w, h),
            "spectra_equal": ex.open_spectrum_digest(r1, w, h)
            == ex.open_spectrum_digest(r2, w, h),
        }
    results = {
        "lane": "round4-l4-h2-nonframe-ca",
        "notation": {
            "open_rectangle_party_basis": (
                "left_wall=(L,LT) basis L|(LT<<h); right_wall=(R,RT) "
                "basis R|(RT<<h); bottom=I; top=F"
            ),
            "ring_spacetime_tensor": (
                "N=3 ring horizon h trajectory tensor; cell party basis "
                "x_i^0 | x_i^1<<1 | ... | x_i^h<<h; local dimension 2^(h+1)"
            ),
            "response_matching": (
                "full initial-state-indexed response function histogram under "
                "the declared context observation; open responses map every "
                "allowed boundary input stream to the complete observed output "
                "sequence, closed-ring responses are observed output sequences, "
                "embedded-ring responses include boundary inputs and block "
                "trace/final outputs indexed by all 2^N global initial states"
            ),
            "port_cut_battery": (
                "individual boundary-port bipartitions whose smaller side has "
                "at most 3 ports; coverage count recorded per shape"
            ),
            "three_tangle": (
                "not defined for four-party CA rectangle tensors at these "
                "party dimensions; recorded as not applicable"
            ),
        },
        "goal_a_h2": goal_a_h2,
        "goal_a_targeted_h3": goal_a_h3,
        "goal_b_2x2": goal_b_22,
        "goal_b_1x3": goal_b_13,
        "goal_b_pair_spectra_certificates": pair_certs,
        "lane2_h2_reproduction": _lane2_comparison_h2(),
        "source_sha256": _source_hashes(),
        "elapsed_seconds_total": round(time.time() - t0, 2),
    }
    return results


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    results = build_results()
    path = DATA_DIR / "results.json"
    path.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n")
    # Compact console summary.
    print(f"wrote {path}")
    print("lane2 h2 reproduction:", results["lane2_h2_reproduction"])
    for key in ("goal_a_h2", "goal_a_targeted_h3"):
        g = results[key]
        print(key, "summary:", g["summary"], "elapsed", g["elapsed_seconds"])
    for key in ("goal_b_2x2", "goal_b_1x3"):
        g = results[key]
        print(
            key,
            "collision:",
            g["collision_group_stats"],
            "pair_stats:",
            g["pair_stats"],
            "certified:",
            len(g["certified_witness_candidates"]),
            "unresolved:",
            len(g["unresolved_candidates"]),
            "elapsed:",
            g["elapsed_seconds"],
        )


if __name__ == "__main__":
    main()
