"""Generate machine-readable results and tables for lane 8 (Experiment D)."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import resource
import time

from . import coarse_grain as cg
from . import exact_tensor as et
from . import witness_search as ws


ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(__file__).resolve().parent / "data"


def jsonable(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    return obj


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_witness_results():
    groups = ws.group_collisions((0, 1, 2))
    collision_count = sum(1 for members in groups.values() if len(members) > 1)
    min_slocc = ws.minimal_slocc_collision(groups)
    amps_a, amps_b = min_slocc[1], min_slocc[2]
    # The tuple returned is canonical; order it so T1 has zero tangle and T2 nonzero.
    if et.tangle_raw_amplitudes(amps_a) != 0 and et.tangle_raw_amplitudes(amps_b) == 0:
        amps_t1, amps_t2 = amps_b, amps_a
    else:
        amps_t1, amps_t2 = amps_a, amps_b
    equal_weight = ws.equal_weight_support4_classes()
    equal_weight_summary = [
        {
            "summary_ranks": [sig[0][0], sig[1][0], sig[2][0]],
            "summary_norm2": sig[0][1],
            "summary_gram_trace_det": [[sig[p][2], sig[p][3]] for p in range(3)],
            "class_size": len(members),
            "representative": list(members[0]),
        }
        for sig, members in sorted(equal_weight.items(), key=lambda item: (-len(item[1]), item[1][0]))
    ]
    frame = ws.local_frame_witness()
    frame_glue_parity = ws.gluing_comparison(
        frame["amplitudes_T1"], frame["amplitudes_T2"], "parity"
    )
    frame_glue_copy = ws.gluing_comparison(
        frame["amplitudes_T1"], frame["amplitudes_T2"], "copy"
    )
    nonlu_glue_parity = ws.gluing_comparison(amps_t1, amps_t2, "parity")
    nonlu_glue_copy = ws.gluing_comparison(amps_t1, amps_t2, "copy")
    return jsonable(
        {
            "domain_amplitudes": [0, 1, 2],
            "domain_size": 3 ** 8 - 1,
            "summary_classes": len(groups),
            "collision_classes": collision_count,
            "collision_support_profile": ws.collision_support_profile(groups),
            "equal_weight_support4_classes": equal_weight_summary,
            "minimal_slocc_collision": {
                "amplitudes_T1_W_class": list(amps_t1),
                "amplitudes_T2_GHZ_class": list(amps_t2),
                "tangle_raw_T1": et.tangle_raw_amplitudes(amps_t1),
                "tangle_raw_T2": et.tangle_raw_amplitudes(amps_t2),
                "tangle_normalized_T1": et.tangle_normalized_amplitudes(amps_t1),
                "tangle_normalized_T2": et.tangle_normalized_amplitudes(amps_t2),
                "slocc_T1": et.slocc_class3_amplitudes(amps_t1),
                "slocc_T2": et.slocc_class3_amplitudes(amps_t2),
                "summary_T1": ws.summary_table(amps_t1),
                "summary_T2": ws.summary_table(amps_t2),
                "summary_equal": ws.summary_table(amps_t1) == ws.summary_table(amps_t2),
                "glue_parity": nonlu_glue_parity,
                "glue_copy": nonlu_glue_copy,
            },
            "frame_witness": {
                "amplitudes_T1": frame["amplitudes_T1"],
                "amplitudes_T2": frame["amplitudes_T2"],
                "summary_T1": frame["summary_T1"],
                "summary_T2": frame["summary_T2"],
                "local_map_matrices": frame["local_map_matrices"],
                "local_map_scaled_equality": frame["local_map_scaled_equality"],
                "glue_parity": frame_glue_parity,
                "glue_copy": frame_glue_copy,
                "interface_map_correction": ws.interface_map_correction(),
            },
        }
    )


def build_ring_results():
    selected_rules = [0, 30, 45, 54, 60, 90, 102, 105, 110, 150, 165, 170, 184, 195, 204, 240, 255]
    all_results = cg.search_ring_all_rules()
    selected = {
        f"{rule}:{k}": all_results[f"{rule}:{k}"]
        for rule in selected_rules
        for k in (1, 2)
    }
    rule90_quotients = cg.collect_ring_quotients(90, steps=1, observable="parity")
    rule90_parity = [q for q in rule90_quotients if q["classes"] == 2][0]
    rule90_large = None
    for q in rule90_quotients:
        if q["classes"] == 5:
            rule90_large = q
            break
    rule90_examples = {
        "parity_quotient_c2": {
            "partition": rule90_parity["partition"],
            "g_map": rule90_parity["g_map"],
            "h_map": rule90_parity["h_map"],
            "cost": rule90_parity["cost"],
        },
        "sample_c5": {
            "partition": rule90_large["partition"],
            "g_map": rule90_large["g_map"],
            "h_map": rule90_large["h_map"],
            "cost": rule90_large["cost"],
        }
        if rule90_large
        else None,
    }
    return jsonable(
        {
            "domain": {"n": 3, "states": 8, "partitions": len(cg.all_partitions(8))},
            "coverage": {"rules": "0..255", "k": [1, 2], "observables": ["parity", "site0"]},
            "selected": selected,
            "all_rules": all_results,
            "rule90_examples": rule90_examples,
        }
    )


def build_block_results():
    selected_rules = [0, 18, 90, 204, 255, 30, 45, 110]
    all_results = cg.search_block_all_rules()
    selected = {
        str(rule): {variant: all_results[variant][str(rule)] for variant in all_results}
        for rule in selected_rules
    }
    return jsonable(
        {
            "domain": {
                "w": 3,
                "h": 1,
                "internal_states": 8,
                "boundary_pairs": 4,
                "partitions": len(cg.all_partitions(8)),
            },
            "variants": ["traces+final", "traces", "final"],
            "selected": selected,
            "all_rules": all_results,
        }
    )


def build_approximate_results():
    selected = [45, 30, 110, 54, 90]
    reports = {}
    for rule in selected:
        reports[str(rule)] = cg.approximate_observable_report(
            rule, "parity", max_horizon=8
        )
    extra_obs = {
        "45_cell0": cg.approximate_observable_report(45, "site0", max_horizon=8),
        "30_cell0": cg.approximate_observable_report(30, "site0", max_horizon=8),
    }
    # Longer finite-horizon accumulation check for rule 45 parity.
    long_45 = cg.approximate_observable_report(45, "parity", max_horizon=32)
    return jsonable(
        {
            "input_law": "uniform over all 8 configurations of the N=3 ring",
            "error_metric": "count/fraction of states with wrong retained observable; total variation distance of observable distribution",
            "horizon_meaning": "repeated application of reduced map G versus exact F^L",
            "parity_reports": reports,
            "extra_observable_reports": extra_obs,
            "rule45_parity_horizons_1_32": {
                "errors": [row["error_count"] for row in long_45["rows"]],
                "tv_distances": [str(row["tv_distance"]) for row in long_45["rows"]],
            },
        }
    )


def build_summary_markdown(results):
    lines = []
    lines.append("# Lane 8 generated summary tables")
    lines.append("")
    lines.append("All tensor ranks, Gram characteristic polynomials, tangle values, and")
    lines.append("finite-domain coarse-graining checks are exact integer/rational results.")
    lines.append("")
    lines.append("## Calibration graph tensors")
    lines.append("")
    lines.append("| rule | party cut ranks | Gram charpoly (all parties) | g | s_i (bits) |")
    lines.append("|---|---|---|---|---|")
    for rule, row in results["calibration_graph"].items():
        ranks = [sig["rank"] for sig in row["party_cut_summary"]]
        cps = {tuple(sig["gram_charpoly"]) for sig in row["party_cut_summary"]}
        cp_text = "; ".join("[" + ",".join(cp) + "]" for cp in sorted(cps))
        lines.append(f"| {rule} | {ranks} | {cp_text} | {row['g']} | {row['s_bits']} |")
    lines.append("")
    nonlu = results["witness_search"]["minimal_slocc_collision"]
    lines.append("## Minimal non-LU gluing witness (amplitudes in {0,1,2}^8)")
    lines.append("")
    lines.append(f"- T1 amplitudes: `{nonlu['amplitudes_T1_W_class']}` (W class, {nonlu['slocc_T1']})")
    lines.append(f"- T2 amplitudes: `{nonlu['amplitudes_T2_GHZ_class']}` (GHZ class, {nonlu['slocc_T2']})")
    lines.append(f"- T1 tangle normalized: {nonlu['tangle_normalized_T1']}")
    lines.append(f"- T2 tangle normalized: {nonlu['tangle_normalized_T2']}")
    lines.append(f"- Summary equal: {nonlu['summary_equal']}")
    lines.append("")
    lines.append("Party-cut summary (both T1 and T2):")
    lines.append("")
    lines.append("| party | rank | norm2 | Gram charpoly |")
    lines.append("|---|---|---|---|")
    for party, sig in enumerate(nonlu["summary_T1"]):
        lines.append(
            f"| {party} | {sig['rank']} | {sig['norm2']} | {sig['gram_charpoly']} |"
        )
    lines.append("")
    lines.append("Gluing to parity neighbor N(C,D,E) = delta_{C,D xor E}:")
    lines.append("")
    lines.append("| cut | T1 rank | T1 charpoly | T2 rank | T2 charpoly | same |")
    lines.append("|---|---|---|---|---|---|")
    for cut, row in nonlu["glue_parity"].items():
        lines.append(
            f"| {cut} | {row['T1']['rank']} | {row['T1']['gram_charpoly']} | "
            f"{row['T2']['rank']} | {row['T2']['gram_charpoly']} | {row['same']} |"
        )
    lines.append("")
    lines.append("Gluing to copy neighbor N(C,D,E) = delta_{E,C} (control):")
    lines.append("")
    lines.append("| cut | T1 rank | T2 rank | same |")
    lines.append("|---|---|---|---|")
    for cut, row in nonlu["glue_copy"].items():
        lines.append(f"| {cut} | {row['T1']['rank']} | {row['T2']['rank']} | {row['same']} |")
    lines.append("")
    frame = results["witness_search"]["frame_witness"]
    lines.append("## Support-4 local-frame witness")
    lines.append("")
    lines.append(f"- T1 amplitudes: `{frame['amplitudes_T1']}`")
    lines.append(f"- T2 amplitudes: `{frame['amplitudes_T2']}`")
    lines.append(f"- local map scaled equality: {frame['local_map_scaled_equality']}")
    lines.append(
        f"- interface map correction equality: {frame['interface_map_correction']['corrected_composite_equals_local_A_image']}"
    )
    lines.append("")
    lines.append("| composite cut | T1 rank | T1 charpoly | T2 rank | T2 charpoly | same |")
    lines.append("|---|---|---|---|---|---|")
    for cut, row in frame["glue_parity"].items():
        lines.append(
            f"| {cut} | {row['T1']['rank']} | {row['T1']['gram_charpoly']} | "
            f"{row['T2']['rank']} | {row['T2']['gram_charpoly']} | {row['same']} |"
        )
    lines.append("")
    ring = results["ring_exact"]
    lines.append("## Ring exact coarse-graining (N=3, all partitions)")
    lines.append("")
    lines.append("| rule:k | observable | proper exact count | min image c | counts by c | cheaper total | cheaper state bits |")
    lines.append("|---|---|---|---|---|---|---|")
    for key in ["90:1", "90:2", "45:1", "30:1", "110:1", "204:1"]:
        for obs in ["parity", "site0"]:
            row = ring["all_rules"][key][obs]
            lines.append(
                f"| {key} | {obs} | {row['proper_exact_count']} | {row['minimum_image_size']} | "
                f"{row['counts_by_image_size']} | {row['cheaper_total_bits_count']} | "
                f"{row['cheaper_state_bits_count']} |"
            )
    lines.append("")
    lines.append("### Rule 90 cost examples")
    lines.append("")
    for label in ["parity_quotient_c2", "sample_c5"]:
        ex = ring["rule90_examples"].get(label)
        if not ex:
            continue
        cost = ex["cost"]
        lines.append(
            f"- {label}: classes={cost['classes']}, state bits {cost['quotient_state_bits']} vs "
            f"{cost['full_state_bits']}, total table bits {cost['quotient_total_bits']} vs "
            f"{cost['full_table_bits']} (G={cost['g_table_bits']}, P={cost['encoder_p_bits']}, "
            f"h={cost['decoder_h_bits']}), cheaper total={cost['cheaper_total_bits']}"
        )
    lines.append("")
    block = results["block_interface"]
    lines.append("## Open block input-aware quotients (w=3, h=1)")
    lines.append("")
    lines.append("| rule | variant | proper exact count | min image c |")
    lines.append("|---|---|---|---|")
    for rule in ["0", "18", "90", "204", "255", "30", "45", "110"]:
        for variant in block["variants"]:
            row = block["selected"][rule][variant]
            lines.append(
                f"| {rule} | {variant} | {row['proper_exact_count']} | {row['minimum_image_size']} |"
            )
    lines.append("")
    approx = results["approximate"]
    lines.append("## Approximate parity quotient (uniform law over 8 states)")
    lines.append("")
    lines.append("| rule | one-step errors | L=1 | L=2 | L=3 | L=4 | L=5 | L=6 | L=7 | L=8 |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for rule, report in approx["parity_reports"].items():
        errs = [row["error_count"] for row in report["rows"]]
        lines.append(f"| {rule} | {report['one_step_error_count']} | " + " | ".join(map(str, errs)) + " |")
    lines.append("")
    lines.append("| rule | TV L=1 | TV L=2 | TV L=3 | TV L=4 | TV L=5 | TV L=6 | TV L=7 | TV L=8 |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for rule, report in approx["parity_reports"].items():
        tvs = [str(row["tv_distance"]) for row in report["rows"]]
        lines.append(f"| {rule} | " + " | ".join(tvs) + " |")
    return "\n".join(lines) + "\n"


def main():
    start = time.perf_counter()
    results = {
        "parameters": {
            "ring_n": 3,
            "ring_rules": "0..255",
            "ring_k": [1, 2],
            "ring_observables": ["parity", "site0"],
            "ring_partitions_enumerated": len(cg.all_partitions(8)),
            "tensor_amplitude_domain": [0, 1, 2],
            "tensor_states_enumerated": 3 ** 8 - 1,
            "block_w": 3,
            "block_h": 1,
            "block_variants": ["traces+final", "traces", "final"],
            "approximate_input_law": "uniform over all 8 N=3 ring configurations",
        },
        "calibration_graph": ws.calibration_graph_table(),
        "witness_search": build_witness_results(),
        "ring_exact": build_ring_results(),
        "block_interface": build_block_results(),
        "approximate": build_approximate_results(),
    }
    results["files_sha256"] = {
        "seed.py": sha256_file(ROOT / "seed.py"),
        "experiments/composition/exact_tensor.py": sha256_file(
            ROOT / "experiments/composition/exact_tensor.py"
        ),
        "experiments/composition/coarse_grain.py": sha256_file(
            ROOT / "experiments/composition/coarse_grain.py"
        ),
        "experiments/composition/witness_search.py": sha256_file(
            ROOT / "experiments/composition/witness_search.py"
        ),
    }
    results["resource_log"] = {
        "elapsed_seconds": round(time.perf_counter() - start, 3),
        "max_rss_kb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "results.json").write_text(json.dumps(jsonable(results), indent=2, sort_keys=True) + "\n")
    (DATA_DIR / "summary_tables.md").write_text(build_summary_markdown(results))
    print(f"wrote {DATA_DIR / 'results.json'}")
    print(f"wrote {DATA_DIR / 'summary_tables.md'}")
    print(f"elapsed {results['resource_log']['elapsed_seconds']} s")


if __name__ == "__main__":
    main()
