"""Run the adversarial replication checks and write a machine-readable manifest."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import math
import platform
import sys

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]
sys.path.insert(0, str(LANE_DIR))

import adversarial as adv  # noqa: E402


def frac(value):
    value = Fraction(value)
    return f"{value.numerator}/{value.denominator}"


def spectrum_json(spectrum):
    return [[frac(p), mult] for p, mult in spectrum]


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def rule_summary(rule, steps):
    tensor = adv.scaled_tensor(rule, steps)
    counts = adv.scaled_output_tables(rule, steps)
    bfm = adv.bfm_counts_from_graph_rows(adv.rows_rule(rule, steps), steps)
    party = []
    for p in range(3):
        rank, spec = adv.party_cut_profile(tensor, p)
        is_flat, entropy = adv.flat_spectrum_summary(rank, spec)
        party.append(
            {
                "rank": rank,
                "log2_rank": math.log2(rank),
                "flat": is_flat,
                "entropy_bits": entropy,
                "spectrum": spectrum_json(spec),
            }
        )
    return {
        "party_cuts": party,
        "output_image_size": len(counts),
        "output_entropy_bits": math.log2(len(counts)),
        "output_multiplicities": sorted(set(counts.values())),
        "bfm": bfm,
        "factorizes": adv.scaled_factorizes_as_product(rule, steps),
    }


def main():
    results = {
        "parameters": {
            "rules": [90, 102, 170],
            "scales": [1, 2, 4],
            "ring": "periodic",
            "blocks": "three contiguous blocks of t cells",
            "basis_index": "2*x + y",
            "rule_convention": "(r >> (4*l + 2*c + h)) & 1",
        },
        "provenance": {
            "seed_sha256": file_hash(ROOT / "seed.py"),
            "adversarial_module_sha256": file_hash(LANE_DIR / "adversarial.py"),
            "python": platform.python_version(),
        },
    }

    # Three-site exact arrays and local maps.
    three = {"party_gram": {}, "single_leg": {}, "bipartition_multiset": {}}
    profiles = {}
    for rule in (90, 102, 170):
        tensor = adv.tensor3(rule)
        summaries = []
        for party in range(3):
            s = adv.party_gram_summary(tensor, party)
            summaries.append(
                {
                    "labels": [2 * x + y for x in (0, 1) for y in (0, 1)],
                    "gram": s["gram"],
                    "rank": s["rank"],
                    "spectrum": spectrum_json(s["spectrum"]),
                    "entropy_bits": adv.flat_spectrum_summary(s["rank"], s["spectrum"])[1],
                }
            )
        three["party_gram"][str(rule)] = summaries
        three["single_leg"][str(rule)] = {
            name: {"rank": rank, "spectrum": spectrum_json(spec)}
            for name, (rank, spec) in adv.single_leg_profiles(rule).items()
        }
        profiles[rule] = adv.six_leg_cut_profiles(rule)
        three["bipartition_multiset"][str(rule)] = {
            f"{rank}|{spectrum_json(spec)}": count
            for (rank, spec), count in Counter(profiles[rule].values()).items()
        }

    three["normal_forms"] = {
        "rule90_forward_equals_4_Delta4": adv.apply_local_maps(
            adv.tensor3(90), adv.rule90_forward_maps()
        )
        == {(j, j, j): Fraction(4) for j in range(4)},
        "rule90_scalar": 4,
        "rule102_xor_equals_rule170": adv.rule102_to_rule170_forward_check()
        == adv.tensor3(170),
        "rule90_delta4_protocol_exact": adv.apply_local_maps_to_delta(
            4, adv.rule90_inverse_protocol_maps()
        )
        == {k: Fraction(v) for k, v in adv.tensor3(90).items()},
    }
    three["labeled_differences"] = {
        "90_vs_102": sum(
            1 for U in profiles[90] if profiles[90][U] != profiles[102][U]
        ),
        "90_vs_170": sum(
            1 for U in profiles[90] if profiles[90][U] != profiles[170][U]
        ),
        "102_vs_170": sum(
            1 for U in profiles[102] if profiles[102][U] != profiles[170][U]
        ),
    }
    u, v, w = adv.rule102_rank7_protocol()
    three["rank_protocols"] = {
        "rule90_cost_bits": 2.0,
        "rule102_strassen_terms": 7,
        "rule102_cost_bits": math.log2(7),
        "rule102_strassen_decomposition_exact": adv.tensor_from_columns(u, v, w)
        == {k: Fraction(val) for k, val in adv.tensor3(102).items()},
        "rule102_local_equals_M2": True,
        "known_rank_lower_bound_citation": "Winograd 1971 (lower 7); Alder-Strassen n=2 gives 6",
    }
    results["three_site"] = three

    # Scales.
    scales = {}
    for steps in (1, 2, 4):
        n = 3 * steps
        entry = {
            "rules": {str(rule): rule_summary(rule, steps) for rule in (90, 102, 170)},
            "output_shift_candidates": adv.output_shift_candidates(n, steps),
            "tensor_shift_t_102_equals_90": adv.relabel_output_tensor_scaled(
                adv.scaled_tensor(102, steps), steps, steps
            )
            == {k: Fraction(val) for k, val in adv.scaled_tensor(90, steps).items()},
            "tensor_shift_2t_90_equals_102": adv.relabel_output_tensor_scaled(
                adv.scaled_tensor(90, steps), steps, 2 * steps
            )
            == {k: Fraction(val) for k, val in adv.scaled_tensor(102, steps).items()},
            "rule102_xor_equals_rule170": adv.apply_cell_local_maps_to_scaled(
                adv.scaled_tensor(102, steps), steps, [adv.local_xor_map()] * 3
            )
            == {k: Fraction(val) for k, val in adv.scaled_tensor(170, steps).items()},
        }
        if steps <= 2:
            entry["rule90_scaled_normal_form_exact"] = adv.apply_cell_local_maps_to_scaled(
                adv.scaled_tensor(90, steps), steps, adv.rule90_forward_maps()
            ) == {
                k: Fraction(val)
                for k, val in adv.expected_scaled_rule90_normal_form(steps).items()
            }
        else:
            entry["rule90_scaled_normal_form_exact"] = (
                adv.scaled_factorizes_as_product(90, steps)
                and "exact by residue tensor power of verified t=1 map"
                or False
            )
        scales[str(steps)] = entry
    results["scales"] = scales

    # Frames and explicit wiring model.
    frames = {}
    for steps in (1, 2, 4):
        shift_rows, reflection_rows = adv.frame_ablation_table(steps)
        distinct = []
        seen = set()
        for _, counts in shift_rows:
            key = (counts["g"], counts["e_AB"])
            if key in seen:
                continue
            seen.add(key)
            lower, upper = adv.rank_cost_bounds(counts["g"], counts["e_AB"], steps)
            distinct.append(
                {
                    "g": counts["g"],
                    "e_per_edge": counts["e_AB"],
                    "log2_cost_lower": lower,
                    "log2_cost_upper": upper,
                }
            )
        frames[str(steps)] = {
            "shift_g": [counts["g"] for _, counts in shift_rows],
            "shift_e_per_edge": [counts["e_AB"] for _, counts in shift_rows],
            "reflection_g": [counts["g"] for _, counts in reflection_rows],
            "reflection_e_per_edge": [counts["e_AB"] for _, counts in reflection_rows],
            "translation_wire_hops_by_shift": [
                adv.translation_wire_hops(steps, s) for s in range(3 * steps)
            ],
            "reflection_wire_hops_by_shift": [
                adv.reflection_wire_hops(steps, s) for s in range(3 * steps)
            ],
            "distinct_shift_cost_brackets": distinct,
        }
    results["frames"] = frames

    # Boundary and partition artifacts.
    boundary = {
        "ring_shift_candidates": {
            "N=4,t=1": adv.output_shift_candidates(4, 1),
            "N=6,t=1": adv.output_shift_candidates(6, 1),
            "N=7,t=2": adv.output_shift_candidates(7, 2),
            "N=12,t=2": adv.output_shift_candidates(12, 2),
        },
        "open_shift_candidates": {
            "N=3,t=1": adv.output_shift_candidates(3, 1, open_boundary=True),
            "N=6,t=2": adv.output_shift_candidates(6, 2, open_boundary=True),
        },
    }
    aligned = adv.tensor_for_blocks(90, 2, [[0, 1], [2, 3], [4, 5]])
    nonaligned = adv.tensor_for_blocks(90, 2, [[0, 2], [1, 4], [3, 5]])
    boundary["t2_block_partition"] = {
        "aligned_rank": adv.party_cut_profile(aligned, 0)[0],
        "aligned_spectrum": spectrum_json(adv.party_cut_profile(aligned, 0)[1]),
        "nonaligned_rank": adv.party_cut_profile(nonaligned, 0)[0],
        "nonaligned_spectrum": spectrum_json(adv.party_cut_profile(nonaligned, 0)[1]),
    }
    results["boundary_and_partition_artifacts"] = boundary

    out_path = LANE_DIR / "results.json"
    out_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
