#!/usr/bin/env python3
"""Reproducible frame/wiring tables for Rules 90, 102, 170 and the
nonfactorized-gap search.

Usage:
    python3 experiments/frames/run_frames.py --quick
    python3 experiments/frames/run_frames.py --full

Outputs are written under experiments/frames/results/.
"""

import argparse
import csv
import hashlib
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from experiments.frames.gf2 import (
    AFFINE_RULES,
    dependency_components,
    factorization_class,
    ring_matrix_from_rule,
)
from experiments.frames.frames import (
    enumerate_frames,
    summarize_frames,
    translation_swap_count,
)
from experiments.frames.observer import (
    past_future_entropy,
    profile_entropy_multiset,
    profiles_permutation_equivalent,
    temporal_boundary_profile,
)
from experiments.frames.search import (
    REPRESENTATIVE_RULES,
    analyze_open_rule,
    analyze_ring_rule,
    certified_gaps,
    scan_open_rules,
    scan_ring_rules,
)
from experiments.frames.stabilizer import stabilizer_profile

RESULTS_DIR = os.path.join(HERE, "results")

CSV_COLUMNS = [
    "t", "rule", "r", "s", "g", "e_AB", "e_BC", "e_CA",
    "s_A", "s_B", "s_C", "price_L", "price_U",
    "C_hop", "C_cut", "D_lb", "C_swap",
]


def json_sanitize(obj):
    if isinstance(obj, dict):
        return {str(k): json_sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [json_sanitize(v) for v in obj]
    if isinstance(obj, float):
        return round(obj, 12)
    return obj


def write_json(name, obj):
    os.makedirs(RESULTS_DIR, exist_ok=True)
    path = os.path.join(RESULTS_DIR, name)
    with open(path, "w") as fh:
        json.dump(json_sanitize(obj), fh, indent=2, sort_keys=True)
        fh.write("\n")
    return path


def calibration_tables(t_values):
    rows_out = []
    summaries = {}
    for t in t_values:
        n = 3 * t
        summaries[str(t)] = {}
        for rule in (90, 102, 170):
            F = ring_matrix_from_rule(rule, n, steps=t)
            rows = enumerate_frames(F, t)
            summary = summarize_frames(rows)
            summaries[str(t)][str(rule)] = summary
            for row in rows:
                entry = {"t": t, "rule": rule}
                entry.update(row)
                rows_out.append(entry)
    return rows_out, summaries


def write_calibration_csv(rows):
    os.makedirs(RESULTS_DIR, exist_ok=True)
    path = os.path.join(RESULTS_DIR, "frame_calibration.csv")
    with open(path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row[k] for k in CSV_COLUMNS})
    return path


def charged_comparison(t_values):
    out = {}
    for t in t_values:
        n = 3 * t
        out[str(t)] = {}
        for rule in (90, 102, 170):
            F = ring_matrix_from_rule(rule, n, steps=t)
            rows = enumerate_frames(F, t)
            s = summarize_frames(rows)
            out[str(t)][str(rule)] = {
                "lab": s["lab"],
                "best_price_frame": s["best"],
                "worst_price_frame": s["worst"],
                "min_price_L": s["min_price_L"],
                "min_price_U": s["min_price_U"],
                "max_price_U": s["max_price_U"],
            }
    return out


def observer_access(t_values):
    out = {}
    for t in t_values:
        n = 3 * t
        out[str(t)] = {}
        for rule in (90, 102, 170):
            F = ring_matrix_from_rule(rule, n, steps=t)
            stat = stabilizer_profile(F, t)
            six = temporal_boundary_profile(F, t)
            out[str(t)][str(rule)] = {
                "past_future_entropy": past_future_entropy(F),
                "static_grouping": stat,
                "six_party_entropy_multiset": profile_entropy_multiset(six),
                "six_party_mask7_entropy": six[1 | 2 | 4],
                "six_party_mask6_entropy": six[2 | 4],
            }
    # permutation-equivalence checks between 90 and 102 at selected t
    perm_equiv = {}
    for t in t_values:
        n = 3 * t
        p90 = temporal_boundary_profile(ring_matrix_from_rule(90, n, steps=t), t)
        p102 = temporal_boundary_profile(ring_matrix_from_rule(102, n, steps=t), t)
        eq, perm = profiles_permutation_equivalent(p90, p102)
        perm_equiv[str(t)] = {"equivalent": eq, "permutation": list(perm) if perm else None}
    out["rule90_vs_rule102_permutation_equivalence"] = perm_equiv
    return out


def ring_scan(t_values, rules):
    out = {}
    for t in t_values:
        for rule in rules:
            analysis = analyze_ring_rule(rule, t)
            out.setdefault(str(t), {})[str(rule)] = {
                "components": analysis["components"],
                "factorization": analysis["factorization"],
                "num_frames": analysis["num_frames"],
                "min_price_L": analysis["summary"]["min_price_L"],
                "min_price_U": analysis["summary"]["min_price_U"],
                "max_price_U": analysis["summary"]["max_price_U"],
                "lab": analysis["summary"]["lab"],
                "best": analysis["summary"]["best"],
                "worst": analysis["summary"]["worst"],
            }
    return out


def open_scan(t_values, rules):
    out = {}
    for t in t_values:
        for rule in rules:
            analysis = analyze_open_rule(rule, t)
            out.setdefault(str(t), {})[str(rule)] = {
                "components": analysis["components"],
                "factorization": analysis["factorization"],
                "num_frames": analysis["num_frames"],
                "min_price_L": analysis["summary"]["min_price_L"],
                "min_price_U": analysis["summary"]["min_price_U"],
                "max_price_U": analysis["summary"]["max_price_U"],
                "best": analysis["summary"]["best"],
                "worst": analysis["summary"]["worst"],
            }
    return out


def find_gap_summary(out):
    gaps = {}
    for t_key, per_rule in out.items():
        converted = {}
        for rule_key, data in per_rule.items():
            converted[int(rule_key)] = {
                "summary": data,
                "factorization": data["factorization"],
            }
        gaps[t_key] = certified_gaps(converted, connected_only=True)
    return gaps


def write_manifest(command, paths, elapsed, parameters):
    files = {}
    for path in paths:
        with open(path, "rb") as fh:
            files[os.path.basename(path)] = hashlib.sha256(fh.read()).hexdigest()
    manifest = {
        "command": command,
        "elapsed_seconds": round(elapsed, 3),
        "parameters": parameters,
        "sha256": files,
    }
    write_json("manifest.json", manifest)
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true", help="run the wider search")
    parser.add_argument("--quick", action="store_true", help="run only small calibration tables")
    args = parser.parse_args()
    full = args.full and not args.quick
    start = time.time()

    calibration_t = [1, 2, 4, 8] if not full else [1, 2, 4, 8, 16]
    charged_t = [1, 2, 3, 4, 7, 8, 13]
    observer_t = [1, 2, 3, 4] + ([5] if full else [])
    ring_scan_t = list(range(1, 11)) if not full else list(range(1, 13))
    targeted_t = [13, 14, 15, 16, 17, 18] if full else []
    open_t = [1, 2, 3, 4]

    written = []

    cal_rows, cal_summary = calibration_tables(calibration_t)
    written.append(write_calibration_csv(cal_rows))
    written.append(write_json("frame_calibration_summary.json", cal_summary))

    charged = charged_comparison(charged_t)
    written.append(write_json("charged_comparison.json", charged))

    obs = observer_access(observer_t)
    written.append(write_json("observer_access.json", obs))

    print("== Calibration summary (free zero-cost frames) ==")
    for t in calibration_t:
        for rule in (90, 102, 170):
            s = cal_summary[str(t)][str(rule)]
            lab, best, worst = s["lab"], s["best"], s["worst"]
            print(
                f"t={t:2d} rule={rule:3d} lab=r{lab['r']}s{lab['s']} "
                f"price=[{lab['price_L']},{lab['price_U']:.3f}] "
                f"best=r{best['r']}s{best['s']} g={best['g']} e=({best['e_AB']},{best['e_BC']},{best['e_CA']}) "
                f"price_best=[{best['price_L']},{best['price_U']:.3f}] "
                f"worst=r{worst['r']}s{worst['s']} price_worst_U={worst['price_U']:.3f}"
            )

    ring_out = ring_scan(ring_scan_t, REPRESENTATIVE_RULES)
    if targeted_t:
        for t in targeted_t:
            per = ring_out.setdefault(str(t), {})
            for rule in (60, 90, 102, 150, 170):
                analysis = analyze_ring_rule(rule, t)
                per[str(rule)] = {
                    "components": analysis["components"],
                    "factorization": analysis["factorization"],
                    "num_frames": analysis["num_frames"],
                    "min_price_L": analysis["summary"]["min_price_L"],
                    "min_price_U": analysis["summary"]["min_price_U"],
                    "max_price_U": analysis["summary"]["max_price_U"],
                    "lab": analysis["summary"]["lab"],
                    "best": analysis["summary"]["best"],
                    "worst": analysis["summary"]["worst"],
                }
    gaps = find_gap_summary(ring_out)
    written.append(write_json("ring_rule_scan.json", ring_out))
    written.append(write_json("ring_certified_gaps.json", gaps))

    open_out = open_scan(open_t, REPRESENTATIVE_RULES)
    open_gaps = find_gap_summary(open_out)
    written.append(write_json("open_system_check.json", open_out))
    written.append(write_json("open_certified_gaps.json", open_gaps))

    print("\n== Certified connected gaps in ring scan ==")
    for t_key in sorted(gaps, key=int):
        for gap in gaps[t_key]:
            print(
                f"t={t_key}: rule {gap['cheaper']} cheaper than {gap['expensive']} "
                f"by >= {gap['gap_lower_bound']:.3f} bits "
                f"(U={gap['cheaper_min_U']:.3f} < L={gap['expensive_min_L']:.3f})"
            )
    print("\n== Certified connected gaps in open-chain scan ==")
    for t_key in sorted(open_gaps, key=int):
        for gap in open_gaps[t_key]:
            print(
                f"t={t_key}: rule {gap['cheaper']} cheaper than {gap['expensive']} "
                f"by >= {gap['gap_lower_bound']:.3f} bits "
                f"(U={gap['cheaper_min_U']:.3f} < L={gap['expensive_min_L']:.3f})"
            )

    elapsed = time.time() - start
    manifest = write_manifest(
        " ".join(sys.argv),
        written,
        elapsed,
        {
            "calibration_t": calibration_t,
            "charged_t": charged_t,
            "observer_t": observer_t,
            "ring_scan_t": ring_scan_t,
            "targeted_t": targeted_t,
            "targeted_rules": [60, 90, 102, 150, 170],
            "open_t": open_t,
            "representative_rules": list(REPRESENTATIVE_RULES),
        },
    )
    print(f"\nWrote {len(written)} result files under {RESULTS_DIR}; elapsed={elapsed:.2f}s")
    print("Manifest hashes:", manifest["sha256"])


if __name__ == "__main__":
    main()
