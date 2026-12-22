"""Generate machine-readable Round-2 adversarial verification results."""

from hashlib import sha256
from pathlib import Path
import json
import platform
import sys

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]
sys.path.insert(0, str(LANE_DIR))

import round2 as r2  # noqa: E402


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    results = {
        "provenance": {
            "round2_module_sha256": file_hash(LANE_DIR / "round2.py"),
            "seed_sha256": file_hash(ROOT / "seed.py"),
            "python": platform.python_version(),
            "branch_note": "lane-9 retained worktree; main read-only during verification",
        },
        "lane6_rules_1_vs_50_w2_h1": {
            "rule1": r2.lane6_profile(1),
            "rule50": r2.lane6_profile(50),
            "unique_seven_cut_rank_multiset": {
                "rule1": sorted(r2.lane6_profile(1)["ranks"][k] for k in (
                    "left_wall", "right_wall", "bottom", "top",
                    "left_wall+right_wall", "left_wall+bottom", "left_wall+top"
                )),
                "rule50": sorted(r2.lane6_profile(50)["ranks"][k] for k in (
                    "left_wall", "right_wall", "bottom", "top",
                    "left_wall+right_wall", "left_wall+bottom", "left_wall+top"
                )),
            },
        },
        "lane7": {
            "rule15_vs_rule30": {
                str(rule): {
                    "passive": r2.passive_sensor_search(rule),
                    "individual_min": r2.individual_observation_min(rule),
                    "static_party_cuts": r2.nonlinear_party_cut_profiles(rule),
                    "affine_coeffs": r2.affine_coeffs(rule),
                    "homogeneous_linear_coeffs": r2.homogeneous_linear_coeffs(rule),
                    "support_is_affine_coset": r2.support_is_affine(
                        r2.nonlinear_graph_entries(rule), 6
                    ),
                    "transition_table": [
                        r2.apply_rule_ring(rule, 3, x) for x in range(8)
                    ],
                    "image_size": len(
                        {r2.apply_rule_ring(rule, 3, x) for x in range(8)}
                    ),
                }
                for rule in (15, 30)
            },
            "rule15_affine_stabilizer_profile": r2.rule15_stabilizer_profile(),
            "dim6_greedy_strict": {
                k: v for k, v in r2.dim6_greedy_witness_check().items()
                if k != "traces"
            },
        },
        "lane8": {
            "T1_amps": [0, 0, 1, 1, 1, 1, 0, 2],
            "T2_amps": [0, 1, 1, 0, 1, 0, 2, 1],
            "T1_summary": r2.party_summary3(r2.tensor_from_amps3((0, 0, 1, 1, 1, 1, 0, 2))),
            "T2_summary": r2.party_summary3(r2.tensor_from_amps3((0, 1, 1, 0, 1, 0, 2, 1))),
            "tangle": {
                "T1_raw": r2.tangle_raw((0, 0, 1, 1, 1, 1, 0, 2)),
                "T2_raw": r2.tangle_raw((0, 1, 1, 0, 1, 0, 2, 1)),
                "T1_normalized": str(r2.tangle_normalized((0, 0, 1, 1, 1, 1, 0, 2))),
                "T2_normalized": str(r2.tangle_normalized((0, 1, 1, 0, 1, 0, 2, 1))),
            },
            "parity_neighbor": {
                k: {kk: vv for kk, vv in v.items() if kk != "same"}
                for k, v in r2.lane8_gluing_comparison("parity").items()
            },
            "parity_same": {
                k: v["same"] for k, v in r2.lane8_gluing_comparison("parity").items()
            },
            "copy_same": {
                k: v["same"] for k, v in r2.lane8_gluing_comparison("copy").items()
            },
            "small_frame_witness": r2.lane8_small_frame_witness_check(),
        },
        "lane10": {
            "rule90_frames": r2.lane10_frame_table(90, 3),
            "rule102_frames": r2.lane10_frame_table(102, 3),
            "rule90_min_price": r2.min_price_summary(r2.lane10_frame_table(90, 3)),
            "rule102_min_price": r2.min_price_summary(r2.lane10_frame_table(102, 3)),
            "components": {
                "90": r2.dependency_components(r2.ring_matrix(90, 9, 3)),
                "102": r2.dependency_components(r2.ring_matrix(102, 9, 3)),
            },
            "conventional_invariants": {
                "rules": {
                    k: {kk: vv for kk, vv in v.items() if kk != "six_register_profile"}
                    for k, v in r2.conventional_lane10_invariants()["rules"].items()
                },
                "six_register_profile_differences": r2.conventional_lane10_invariants()[
                    "six_register_profile_differences"
                ],
                "permutations_mapping_90_to_102": r2.conventional_lane10_invariants()[
                    "permutations_mapping_90_to_102"
                ],
            },
            "port_rebundling_scan": {
                name: {rule: v[rule] for rule in ("90", "102")}
                for name, v in r2.lane10_port_rebundling_scan().items()
            },
        },
    }
    out = LANE_DIR / "round2_results.json"
    out.write_text(
        json.dumps(results, indent=2, sort_keys=True, default=str) + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
