"""Deterministic scan for lane 9 (Round 5B): exact small-shape compression data.

Run:
    python3 -m experiments.r5b_incompressibility.run_scan --mode full --workers 32

Writes ``data/results.json`` and ``data/manifest.json`` (SHA-256 hashes).
``--mode quick`` skips the exact N=12 CA shape and the N=9 exhaustive
cross-check (but still computes the N=8/N=9 all-string ILPs), so the committed
data/manifest are produced by ``--mode full --workers 32``.
"""

from __future__ import annotations

import argparse
import json
import math
import platform
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

from . import bounds as B
from . import core as C
from . import obdd as O
from . import slp as S

DATA_DIR = Path(__file__).resolve().parent / "data"

# Fixture declarations (all finite; no asymptotic claim is made from them).
MIN_SLP_SHAPES = ((4, 2), (3, 3), (4, 3))
REPL_PAIR_SHAPES = ((4, 2), (4, 3), (4, 4), (5, 3), (6, 4), (8, 2), (8, 4))
DAG_SHAPES = REPL_PAIR_SHAPES
ROBDD_WIDTHS = (3, 4, 5, 6, 7, 8)
ENTROPY_SHAPES = REPL_PAIR_SHAPES


def shape_name(w: int, h: int) -> str:
    return f"{w}x{h}"


def hist_pairs(counter: Counter) -> List[List[int]]:
    return [[int(k), int(counter[k])] for k in sorted(counter)]


def stats_from_values(values: Sequence[int]) -> Dict[str, object]:
    counter = Counter(int(v) for v in values)
    total = int(sum(values))
    return {
        "min": int(min(values)),
        "max": int(max(values)),
        "sum": total,
        "mean": round(total / len(values), 6),
        "hist": hist_pairs(counter),
    }


def class_summary(per_rule_stats: List[Dict[str, object]], instances: int) -> Dict[str, object]:
    classes = C.rule_classes()
    out = {}
    for name in C.RULE_CLASS_ORDER:
        rules = classes[name]
        total_sum = sum(int(per_rule_stats[r]["sum"]) for r in rules)
        total_instances = len(rules) * instances
        rule_means = [int(per_rule_stats[r]["sum"]) / instances for r in rules]
        out[name] = {
            "rule_count": len(rules),
            "instances": total_instances,
            "sum": total_sum,
            "mean": round(total_sum / total_instances, 6) if total_instances else None,
            "min_rule_mean": round(min(rule_means), 6) if rule_means else None,
            "max_rule_mean": round(max(rule_means), 6) if rule_means else None,
            "max_rule_max": max((int(per_rule_stats[r]["max"]) for r in rules), default=None),
        }
    return out


def top_bottom_rules(per_rule_stats: List[Dict[str, object]], k: int = 12) -> Dict[str, object]:
    ranked = sorted(
        (
            (r, per_rule_stats[r]["mean"], per_rule_stats[r]["min"], per_rule_stats[r]["max"])
            for r in range(256)
        ),
        key=lambda item: (item[1], item[0]),
    )

    def fmt(items):
        return [
            {"rule": int(r), "mean": float(mean), "min": int(mn), "max": int(mx),
             "class": C.rule_class(int(r))}
            for r, mean, mn, mx in items
        ]

    return {
        "lowest_mean": fmt(ranked[:k]),
        "highest_mean": fmt(list(reversed(ranked[-k:]))),
    }


def _diagrams_by_rule(w: int, h: int) -> Dict[int, List[str]]:
    return {rule: C.all_diagrams(rule, w, h) for rule in range(256)}


def _all_binary_strings(n: int) -> List[str]:
    return ["".join(p) for p in product("01", repeat=n)]


def scan_all_strings_exact(
    exhaustive8: Dict[str, int],
    ilp8: Dict[str, int],
    ilp9: Dict[str, int],
    exhaustive9_part: Dict[str, int] | None,
) -> Dict[str, object]:
    if len(exhaustive8) != 256:
        raise RuntimeError(f"N=8 exhaustive enumeration incomplete: {len(exhaustive8)}")
    all8 = _all_binary_strings(8)
    mismatches8 = sum(1 for s in all8 if ilp8[s] != exhaustive8[s])
    if mismatches8:
        raise RuntimeError(f"N=8 ILP/exhaustive mismatches: {mismatches8}")
    dist8 = Counter(ilp8.values())
    result: Dict[str, object] = {
        "N8": {
            "universe": 256,
            "exact_min_distribution": {str(k): int(v) for k, v in sorted(dist8.items())},
            "min": min(ilp8.values()),
            "max": max(ilp8.values()),
            "sum": int(sum(ilp8.values())),
            "mean": round(sum(ilp8.values()) / 256, 6),
            "source": "exhaustive grammar enumeration gmax=6, cross-checked ILP on all 256 strings",
            "exhaustive_vs_ilp_mismatches": mismatches8,
            "ilp_all_certified": True,
        }
    }
    dist9 = Counter(ilp9.values())
    entry9 = {
        "universe": 512,
        "exact_min_distribution": {str(k): int(v) for k, v in sorted(dist9.items())},
        "min": min(ilp9.values()),
        "max": max(ilp9.values()),
        "sum": int(sum(ilp9.values())),
        "mean": round(sum(ilp9.values()) / 512, 6),
        "source": "ILP exact solver on all 512 strings",
        "ilp_all_certified": True,
    }
    if exhaustive9_part is not None:
        mism = sum(1 for s, g in exhaustive9_part.items() if ilp9[s] != g)
        if mism:
            raise RuntimeError(f"N=9 ILP/exhaustive mismatches: {mism}")
        entry9["exhaustive_gmax6_covered"] = len(exhaustive9_part)
        entry9["exhaustive_gmax6_mismatches"] = mism
        entry9["exhaustive_gmax6_note"] = (
            "exhaustive up to 6 rules covers 456/512 strings; remaining 56 require >6 rules"
        )
    result["N9"] = entry9
    for N, dist in ((8, dist8), (9, dist9)):
        rows = []
        cumulative = 0
        for g in range(1, 9):
            cumulative += dist.get(g, 0)
            rows.append(
                {
                    "g": g,
                    "observed_strings_with_min_le_g": cumulative,
                    "observed_exact_min_eq_g": int(dist.get(g, 0)),
                    "syntactic_bound_B_g": B.cumulative_grammars(g),
                    "enum_code_bits": B.enum_code_bits(g),
                }
            )
        result[f"N{N}_counting_comparison"] = {"N": N, "rows": rows}
    return result


def scan_exact_min_shapes(
    workers: int,
    full: bool,
    exhaustive8: Dict[str, int],
    ilp8: Dict[str, int],
    ilp9: Dict[str, int],
) -> Dict[str, object]:
    out: Dict[str, object] = {}
    for w, h in MIN_SLP_SHAPES:
        if (w, h) == (4, 3) and not full:
            continue
        name = shape_name(w, h)
        diagrams = _diagrams_by_rule(w, h)
        unique_strings = sorted({s for ds in diagrams.values() for s in ds})
        if w * h == 8:
            size_map = {s: ilp8[s] for s in unique_strings}
        elif w * h == 9:
            size_map = {s: ilp9[s] for s in unique_strings}
        else:
            size_map = S.solve_slp_batch(unique_strings, workers=workers)
        # Every unique string must have been certified by solve_slp_batch.
        per_rule: List[Dict[str, object]] = []
        global_hist: Counter = Counter()
        all_sizes: List[int] = []
        for rule in range(256):
            vals = [size_map[s] for s in diagrams[rule]]
            per_rule.append(stats_from_values(vals))
            global_hist.update(vals)
            all_sizes.extend(vals)
        entry = {
            "shape": [w, h],
            "N": w * h,
            "diagram_instances": 256 * (1 << w),
            "unique_strings": len(unique_strings),
            "global_hist": hist_pairs(global_hist),
            "min": min(all_sizes),
            "max": max(all_sizes),
            "sum": int(sum(all_sizes)),
            "mean": round(sum(all_sizes) / len(all_sizes), 6),
            "per_rule": per_rule,
            "class_summary": class_summary(per_rule, 1 << w),
            "top_bottom": top_bottom_rules(per_rule),
            "solver": "SciPy/HiGHS exact MILP; every unique-string grammar expanded and verified; zero-gap optimal status checked",
            "ilp_all_certified": True,
        }
        if w * h == 8:
            mism = sum(1 for s in unique_strings if size_map[s] != exhaustive8[s])
            if mism:
                raise RuntimeError(f"CA 4x2 exact SLP mismatch vs exhaustive: {mism}")
            entry["exhaustive_vs_ilp_mismatches"] = mism
        # Exact bit-code cost of the minimal grammar and RePair non-optimality
        # on this finite CA ensemble (computed directly, no extrapolation).
        enum_bits_vals = [B.enum_code_bits(g) for g in all_sizes]
        entry["exact_min_enum_code_bits_min"] = min(enum_bits_vals)
        entry["exact_min_enum_code_bits_max"] = max(enum_bits_vals)
        entry["instances_with_exact_enum_bits_below_N"] = sum(
            1 for bits in enum_bits_vals if bits < w * h
        )
        rp_nonoptimal = 0
        rp_total = 0
        for rule in range(256):
            for s in diagrams[rule]:
                rp_total += 1
                if S.repl_pair_grammar(s).equiv_size > size_map[s]:
                    rp_nonoptimal += 1
        entry["repl_pair_nonoptimal_instances"] = rp_nonoptimal
        entry["repl_pair_instances"] = rp_total
        entry["repl_pair_nonoptimal_fraction"] = round(rp_nonoptimal / rp_total, 6)
        out[name] = entry
    return out


def scan_grammar_and_dag_shapes() -> Dict[str, object]:
    repl_out: Dict[str, object] = {}
    dag_out: Dict[str, object] = {}
    for w, h in REPL_PAIR_SHAPES:
        name = shape_name(w, h)
        N = w * h
        diagrams = _diagrams_by_rule(w, h)
        rp_per_rule: List[Dict[str, object]] = []
        dag_per_rule: List[Dict[str, object]] = []
        rp_global: Counter = Counter()
        dag_global: Counter = Counter()
        rp_no_share = 0
        dag_no_share = 0
        rp_cache: Dict[str, int] = {}
        dag_cache: Dict[str, int] = {}
        unique_strings = set()
        for rule in range(256):
            rp_vals = []
            dag_vals = []
            dag_sharing = 0
            for s in diagrams[rule]:
                unique_strings.add(s)
                if s in rp_cache:
                    rp_equiv = rp_cache[s]
                else:
                    rp = S.repl_pair_grammar(s)
                    if not rp.verified:
                        raise RuntimeError("RePair expansion verification failed")
                    rp_equiv = rp.equiv_size
                    rp_cache[s] = rp_equiv
                rp_vals.append(rp_equiv)
                if rp_equiv == N - 1:
                    rp_no_share += 1
                if s in dag_cache:
                    dag_internal = dag_cache[s]
                    dag_share = dag_internal == (N - 1)
                else:
                    dag = S.dyadic_block_dag(s, w, h)
                    dag_internal = dag.internal_nodes
                    dag_share = dag.no_sharing
                    dag_cache[s] = dag_internal
                dag_vals.append(dag_internal)
                if dag_share:
                    dag_no_share += 1
                    dag_sharing += 1
            rp_global.update(rp_vals)
            dag_global.update(dag_vals)
            rp_stat = stats_from_values(rp_vals)
            dag_stat = stats_from_values(dag_vals)
            dag_stat["no_sharing_instances"] = dag_sharing
            rp_per_rule.append(rp_stat)
            dag_per_rule.append(dag_stat)
        rp_bit_boundary = B.bit_savings_boundary(N)
        rp_bit_compressible_instances = sum(
            count
            for size, count in rp_global.items()
            if B.enum_code_bits(size) < N
        )
        rp_bit_compressible_unique = sum(
            1 for s, size in rp_cache.items() if B.enum_code_bits(size) < N
        )
        repl_out[name] = {
            "shape": [w, h],
            "N": N,
            "diagram_instances": 256 * (1 << w),
            "global_hist": hist_pairs(rp_global),
            "min": min(rp_global),
            "max": max(rp_global),
            "sum": sum(k * v for k, v in rp_global.items()),
            "mean": round(sum(k * v for k, v in rp_global.items()) / (256 * (1 << w)), 6),
            "no_sharing_instances": rp_no_share,
            "unique_strings": len(unique_strings),
            "bit_savings_boundary": rp_bit_boundary,
            "instances_with_repl_pair_enum_bits_below_N": rp_bit_compressible_instances,
            "unique_strings_with_repl_pair_enum_bits_below_N": rp_bit_compressible_unique,
            "per_rule": rp_per_rule,
            "class_summary": class_summary(rp_per_rule, 1 << w),
            "top_bottom": top_bottom_rules(rp_per_rule),
        }
        dag_out[name] = {
            "shape": [w, h],
            "N": N,
            "diagram_instances": 256 * (1 << w),
            "full_internal_nodes": N - 1,
            "global_hist": hist_pairs(dag_global),
            "min": min(dag_global),
            "max": max(dag_global),
            "sum": sum(k * v for k, v in dag_global.items()),
            "mean": round(sum(k * v for k, v in dag_global.items()) / (256 * (1 << w)), 6),
            "no_sharing_instances": dag_no_share,
            "per_rule": dag_per_rule,
            "class_summary": class_summary(dag_per_rule, 1 << w),
            "top_bottom": top_bottom_rules(dag_per_rule),
        }
    return {"repl_pair": repl_out, "dyadic_dag": dag_out}


def scan_robdd(widths: Iterable[int]) -> Dict[str, object]:
    out: Dict[str, object] = {}
    for w in widths:
        per_rule: List[Dict[str, object]] = []
        internal_hist: Counter = Counter()
        bits_hist: Counter = Counter()
        beats = []
        for rule in range(256):
            info = O.shared_robdd(rule, w)
            internal = int(info["internal_nodes"])
            total = int(info["total_nodes"])
            sep = int(info["separate_node_sum"])
            bits = O.dd_encoding_bits(w, internal)
            if bits < O.explicit_table_bits(w):
                beats.append(rule)
            internal_hist[internal] += 1
            bits_hist[bits] += 1
            per_rule.append(
                {
                    "internal_nodes": internal,
                    "total_nodes": total,
                    "separate_node_sum": sep,
                    "dd_encoding_bits": bits,
                }
            )
        classes = C.rule_classes()
        class_summary_w = {}
        for cls_name in C.RULE_CLASS_ORDER:
            rules = classes[cls_name]
            int_vals = [per_rule[r]["internal_nodes"] for r in rules]
            bit_vals = [per_rule[r]["dd_encoding_bits"] for r in rules]
            class_summary_w[cls_name] = {
                "rule_count": len(rules),
                "internal_nodes_min": min(int_vals),
                "internal_nodes_max": max(int_vals),
                "internal_nodes_mean": round(sum(int_vals) / len(rules), 6),
                "dd_bits_min": min(bit_vals),
                "dd_bits_max": max(bit_vals),
                "dd_bits_mean": round(sum(bit_vals) / len(rules), 6),
            }
        out[str(w)] = {
            "width": w,
            "explicit_table_bits": O.explicit_table_bits(w),
            "variable_order": list(range(w)),
            "internal_nodes_hist": {str(k): int(v) for k, v in sorted(internal_hist.items())},
            "internal_nodes_min": min(internal_hist),
            "internal_nodes_max": max(internal_hist),
            "internal_nodes_sum": sum(k * v for k, v in internal_hist.items()),
            "internal_nodes_mean": round(
                sum(k * v for k, v in internal_hist.items()) / 256, 6
            ),
            "dd_encoding_bits_hist": {str(k): int(v) for k, v in sorted(bits_hist.items())},
            "rules_with_dd_bits_below_explicit": len(beats),
            "rules_with_dd_bits_below_explicit_list": beats,
            "class_summary": class_summary_w,
            "per_rule": per_rule,
        }
    return out


def scan_entropy() -> Dict[str, object]:
    out: Dict[str, object] = {}
    for w, h in ENTROPY_SHAPES:
        name = shape_name(w, h)
        per_rule = []
        suffix_hist: Counter = Counter()
        final_hist: Counter = Counter()
        for rule in range(256):
            sizes = C.evolved_image_sizes(rule, w, h)
            if sizes["diagram_image_size"] != (1 << w):
                raise RuntimeError("diagram image size must equal 2^w")
            suffix_hist[sizes["suffix_image_size"]] += 1
            final_hist[sizes["final_image_size"]] += 1
            per_rule.append(
                {
                    "diagram_image_size": int(sizes["diagram_image_size"]),
                    "suffix_image_size": int(sizes["suffix_image_size"]),
                    "final_image_size": int(sizes["final_image_size"]),
                    "suffix_worst_case_bits_lower_bound": B.ceil_log2_int(
                        sizes["suffix_image_size"]
                    ),
                    "final_worst_case_bits_lower_bound": B.ceil_log2_int(
                        sizes["final_image_size"]
                    ),
                    "diagram_worst_case_bits_lower_bound": w,
                }
            )
        out[name] = {
            "shape": [w, h],
            "N": w * h,
            "diagram_instances_per_rule": 1 << w,
            "diagram_image_size_per_rule": 1 << w,
            "diagram_worst_case_bits_lower_bound": w,
            "suffix_image_size_hist": {str(k): int(v) for k, v in sorted(suffix_hist.items())},
            "final_image_size_hist": {str(k): int(v) for k, v in sorted(final_hist.items())},
            "per_rule": per_rule,
        }
    return out


def scan_hardness(
    workers: int,
    exhaustive8: Dict[str, int],
    ilp9: Dict[str, int],
) -> Dict[str, object]:
    # Small all-string RePair-vs-exact gaps.  N<=6 exhaustive enumeration;
    # N=7 ILP; N=8 exhaustive; N=9 ILP.
    maps: Dict[int, Dict[str, int]] = {}
    for n in range(2, 7):
        maps[n] = S.enumerate_min_slp_all_strings(n, n)
        if len(maps[n]) != (1 << n):
            raise RuntimeError(f"exhaustive SLP enumeration incomplete at N={n}")
    maps[7] = S.solve_slp_batch(_all_binary_strings(7), workers=workers)
    maps[8] = exhaustive8
    maps[9] = ilp9

    gaps_by_n: Dict[str, object] = {}
    first_gap = None
    for n in sorted(maps):
        gaps = []
        for s in _all_binary_strings(n):
            exact = maps[n][s]
            rp = S.repl_pair_grammar(s).equiv_size
            if rp > exact:
                gaps.append({"string": s, "exact_min": int(exact), "repl_pair_equiv": int(rp)})
        gaps_by_n[str(n)] = {
            "strings_checked": 1 << n,
            "gap_count": len(gaps),
            "example": gaps[0] if gaps else None,
        }
        if gaps and first_gap is None:
            first_gap = {"N": n, "gap_count": len(gaps), "witnesses": gaps}
    if first_gap is None or first_gap["N"] != 6:
        raise RuntimeError("expected first RePair non-optimality at N=6")
    # Explicit comparison witnesses for the two N=6 first-gap strings.
    witness_details = []
    for w in first_gap["witnesses"]:
        s = w["string"]
        slp_info = S.min_slp_size_with_witness(s)
        rp_info = S.repl_pair_grammar(s)
        witness_details.append(
            {
                "string": s,
                "exact_min_size": int(slp_info["size"]),
                "exact_min_rules": [list(r) for r in slp_info["rules"]],
                "exact_min_grammar_verified": bool(slp_info["verified"]),
                "exact_min_certified_optimal": bool(slp_info["certified_optimal"]),
                "repl_pair_rule_count": int(rp_info.rule_count),
                "repl_pair_final_length": int(rp_info.final_length),
                "repl_pair_equiv_size": int(rp_info.equiv_size),
                "repl_pair_rules": [list(r) for r in rp_info.rules],
                "repl_pair_final_sequence": list(rp_info.final_sequence),
            }
        )
    first_gap["witness_details"] = witness_details
    return {
        "repl_pair_tie_break": "most frequent adjacent ordered pair; ties -> lexicographically smallest ordered symbol-id pair; non-overlapping left-to-right replacement",
        "repl_pair_vs_exact_by_length": gaps_by_n,
        "first_repl_pair_gap": first_gap,
        "first_gap_statement": (
            "Under the declared deterministic RePair tie-break, no binary string of length <=5 "
            "has repl_pair_equiv > exact_min; at length 6 exactly two strings do: "
            "100010 and 101000 (exact_min=4, repl_pair_equiv=5)."
        ),
    }


def build_results(mode: str, workers: int) -> Dict[str, object]:
    full = mode == "full"
    classes = C.rule_classes()
    results: Dict[str, object] = {
        "meta": {
            "lane": "round5b-l9-incompressibility",
            "rule_convention": "f_r(l,c,h)=(r>>(4*l+2*c+h))&1",
            "boundary": "periodic ring",
            "shape": "(w,h) ring width w, h rows t=0..h-1",
            "diagram_string_order": "row-major; row 0 initial state (cell 0..w-1), then time 1..h-1",
            "shape_sets": {
                "min_slp_exact": [list(x) for x in MIN_SLP_SHAPES],
                "repl_pair": [list(x) for x in REPL_PAIR_SHAPES],
                "dyadic_dag": [list(x) for x in DAG_SHAPES],
                "robdd_widths": list(ROBDD_WIDTHS),
                "entropy": [list(x) for x in ENTROPY_SHAPES],
            },
            "rule_classes": {
                name: {"count": len(rules), "rules": rules}
                for name, rules in classes.items()
            },
            "encoding_declarations": {
                "min_slp_size": "number of binary nonterminal rules including root; terminals free; root is last rule",
                "repl_pair_equiv_size": "rule_count + max(0, final_sequence_length - 1); right-comb root conversion to binary SLP",
                "dyadic_dag_internal_nodes": "distinct internal subrectangles in canonical balanced binary split DAG; excludes terminal leaf ids 0/1; unshared full internal nodes = N-1",
                "robdd_internal_nodes": "reduced ordered BDD internal nodes shared across all w output bits under fixed natural order x_0..x_{w-1}",
                "dd_encoding_bits": "internal*(max(1,ceil_log2 w)+2*ceil_log2(2+internal))+w*ceil_log2(2+internal)",
                "explicit_table_bits": "w * 2**w",
                "slp_enum_code_bits": "gamma_bits(g)+ceil_log2(((g+1)!)^2); concrete injective code for g-rule binary SLPs",
            },
            "mode": mode,
        },
        "counting": B.counting_summary(
            Ns=(6, 8, 9, 12, 15, 16, 20, 24, 32),
            shapes=REPL_PAIR_SHAPES,
            gmax=8,
        ),
        "distinct_ring_maps": {
            str(w): C.distinct_ring_maps(w) for w in ROBDD_WIDTHS
        },
    }
    # Compute small-universe exact maps once and reuse across sections.
    exhaustive8 = S.enumerate_min_slp_all_strings(8, 6)
    ilp8 = S.solve_slp_batch(_all_binary_strings(8), workers=workers)
    ilp9 = S.solve_slp_batch(_all_binary_strings(9), workers=workers)
    exhaustive9_part = (
        S.enumerate_min_slp_all_strings(9, 6) if full else None
    )
    results["all_strings_exact_slp"] = scan_all_strings_exact(
        exhaustive8, ilp8, ilp9, exhaustive9_part
    )
    results["exact_min_slp_shapes"] = scan_exact_min_shapes(
        workers=workers, full=full, exhaustive8=exhaustive8, ilp8=ilp8, ilp9=ilp9
    )
    both = scan_grammar_and_dag_shapes()
    results["repl_pair_shapes"] = both["repl_pair"]
    results["dyadic_dag_shapes"] = both["dyadic_dag"]
    results["robdd_widths"] = scan_robdd(ROBDD_WIDTHS)
    results["entropy_bounds"] = scan_entropy()
    results["hardness"] = scan_hardness(
        workers=workers, exhaustive8=exhaustive8, ilp9=ilp9
    )
    return results


def write_outputs(results: Dict[str, object], command: str) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    results_path = DATA_DIR / "results.json"
    results_text = json.dumps(results, sort_keys=True, indent=1) + "\n"
    results_path.write_text(results_text)
    source_hashes = {}
    for name in ("core.py", "bounds.py", "slp.py", "obdd.py", "run_scan.py"):
        source_hashes[name] = C.sha256_file(Path(__file__).resolve().parent / name)
    manifest = {
        "command": command,
        "python": platform.python_version(),
        "parameters": {
            "min_slp_shapes": [list(x) for x in MIN_SLP_SHAPES],
            "repl_pair_shapes": [list(x) for x in REPL_PAIR_SHAPES],
            "dag_shapes": [list(x) for x in DAG_SHAPES],
            "robdd_widths": list(ROBDD_WIDTHS),
            "entropy_shapes": [list(x) for x in ENTROPY_SHAPES],
        },
        "files": {
            "results.json": {
                "bytes": len(results_text.encode("utf-8")),
                "sha256": C.sha256_text(results_text),
            }
        },
        "source_files": source_hashes,
        "deterministic": True,
        "notes": "Results contain no timestamps/timings; multiprocessing order is sorted before aggregation.",
    }
    (DATA_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=1) + "\n"
    )


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["quick", "full"], default="quick")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args(argv)
    command = (
        f"python3 -m experiments.r5b_incompressibility.run_scan "
        f"--mode {args.mode} --workers {args.workers}"
    )
    results = build_results(args.mode, args.workers)
    write_outputs(results, command)
    print(f"wrote {DATA_DIR / 'results.json'} ({args.mode}, workers={args.workers})")


if __name__ == "__main__":
    main()
