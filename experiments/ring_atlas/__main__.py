"""Generate the finite ring atlas data and compact manifest.

Usage:
    python3 -m experiments.ring_atlas                 # all datasets
    python3 -m experiments.ring_atlas --mode detailed # curated screened atlas
    python3 -m experiments.ring_atlas --mode enum256  # all 256 rules N=3,6,9
    python3 -m experiments.ring_atlas --mode linear   # packed linear scaling
    python3 -m experiments.ring_atlas --workers 16
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
import gzip
import hashlib
import json
import os
from pathlib import Path
import time

from .atlas import (
    detailed_specs,
    detailed_rule_worker,
    enum_rule_worker,
    linear_rule_worker,
    balanced_sizes,
    linear_scaling_specs,
    run_case,
    run_all256_enumeration,
    run_linear_scaling,
    stable_hash_json,
)
from .matching import (
    classical_key,
    first_differing_finer_cut,
    output_dihedral_map_relation,
    output_dihedral_profile_match,
    party_ranks_key,
    party_spectra_key,
    run_staged_matching,
    stabilizer_key,
)
from .rules import SCREEN_RULES, LINEAR_RULES
from .tensors import finer_port_profile, make_blocks

DATA_DIR = Path(__file__).resolve().parent / "data"
SEED = 20241222


def _sort_detailed(rows):
    return sorted(
        rows,
        key=lambda r: (
            r["N"],
            r["t"],
            tuple(r["blocks"]),
            r["output_offset"],
            r["output_reflection"],
            r["rule"],
        ),
    )


def _sort_enum(rows):
    return sorted(rows, key=lambda r: (r["N"], r["t"], r["rule"]))


def _sort_linear(rows):
    return sorted(
        rows,
        key=lambda r: (
            r["N"],
            r["t"],
            r["output_offset"],
            r["output_reflection"],
            r["rule"],
        ),
    )


def write_jsonl_gz(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = "".join(
        json.dumps(row, separators=(",", ":"), sort_keys=True) + "\n"
        for row in rows
    ).encode("utf-8")
    # Fixed mtime/header makes the compressed bytes reproducible across runs.
    with path.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=9, mtime=0) as fh:
            fh.write(payload)
    return sha256_file(path), path.stat().st_size


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _parallel_map(worker, args_list, workers):
    if workers <= 1 or len(args_list) <= 1:
        return [worker(a) for a in args_list]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(worker, args_list))


def _compact_context_report(rep):
    return {
        "N": rep["N"],
        "t": rep["t"],
        "blocks": rep["blocks"],
        "num_rules": rep["num_rules"],
        "stage1_groups": rep["stage1_groups"],
        "stage2_groups": rep["stage2_groups"],
        "stage3_groups": rep["stage3_groups"],
        "stage1_matching_pairs": rep["stage1_matching_pairs"],
        "stage2_matching_pairs": rep["stage2_matching_pairs"],
        "stage3_matching_pairs": rep["stage3_matching_pairs"],
        "stage2_to_stage3_separation_example": rep["stage2_to_stage3_separation_example"],
        "num_candidate_groups_after_stage3": len(rep["candidate_groups_after_stage3"]),
        "largest_candidate_group_sizes": sorted(
            [g["size"] for g in rep["candidate_groups_after_stage3"]], reverse=True
        )[:10],
        "stage4_separations_examples": rep["stage4_separations"][:8],
        "smallest_stage4_separation": rep["smallest_stage4_separation"],
    }


def _named_pair_analysis(rule1, rule2, n, t):
    sizes = balanced_sizes(n)
    inb, outb = make_blocks(n, sizes, 0, 0)
    r1 = run_case(
        rule1,
        n,
        t,
        sizes,
        compute_finer=True,
        finer_full=(2 * n <= 8),
        max_exact_active=64,
        mpo_max_exact_active=64,
    )
    r2 = run_case(
        rule2,
        n,
        t,
        sizes,
        compute_finer=True,
        finer_full=(2 * n <= 8),
        max_exact_active=64,
        mpo_max_exact_active=64,
    )
    finer_diff = first_differing_finer_cut(r1["finer_ports"], r2["finer_ports"])
    rel = output_dihedral_map_relation(rule1, rule2, n, t)
    frame_match = output_dihedral_profile_match(
        rule1, rule2, n, t, sizes, full_finer=(2 * n <= 8)
    )
    # Find output frames (offset/reflection) where the two rows' stage1-3
    # profiles/classical keys and stabilizer counts agree.
    frame_equiv = []
    key1 = (
        party_ranks_key(r1),
        party_spectra_key(r1),
        tuple(classical_key(r1).items()),
        stabilizer_key(r1),
    )
    for off in range(n):
        for ref in (0, 1):
            rr1 = run_case(
                rule1,
                n,
                t,
                sizes,
                offset=off,
                reflection=ref,
                max_exact_active=64,
                mpo_max_exact_active=64,
            )
            rr2 = run_case(
                rule2,
                n,
                t,
                sizes,
                offset=off,
                reflection=ref,
                max_exact_active=64,
                mpo_max_exact_active=64,
            )
            k1 = (
                party_ranks_key(rr1),
                party_spectra_key(rr1),
                tuple(classical_key(rr1).items()),
                stabilizer_key(rr1),
            )
            k2 = (
                party_ranks_key(rr2),
                party_spectra_key(rr2),
                tuple(classical_key(rr2).items()),
                stabilizer_key(rr2),
            )
            if k1 == k2:
                frame_equiv.append({"offset": off, "reflection": ref})
    return {
        "N": n,
        "t": t,
        "blocks": list(sizes),
        "fixed_lab_frame": {"output_offset": 0, "output_reflection": 0},
        "rule1": int(rule1),
        "rule2": int(rule2),
        "rule1_class": r1["rule_class"],
        "rule2_class": r2["rule_class"],
        "party_ranks_rule1": list(party_ranks_key(r1)),
        "party_ranks_rule2": list(party_ranks_key(r2)),
        "party_spectra_identical": party_spectra_key(r1) == party_spectra_key(r2),
        "party_spectra_rule1": [
            {
                "rank": p["rank"],
                "normalized_squared_spectrum": (
                    p.get("spectrum") or {}
                ).get("normalized_squared_spectrum"),
                "flat": (p.get("spectrum") or {}).get("flat"),
            }
            for p in r1["party_cuts"]
        ],
        "party_spectra_rule2": [
            {
                "rank": p["rank"],
                "normalized_squared_spectrum": (
                    p.get("spectrum") or {}
                ).get("normalized_squared_spectrum"),
                "flat": (p.get("spectrum") or {}).get("flat"),
            }
            for p in r2["party_cuts"]
        ],
        "classical_key_equal": classical_key(r1) == classical_key(r2),
        "classical_rule1": {
            "image_size": r1["classical"]["image_size"],
            "multiplicity_histogram": r1["classical"][
                "preimage_multiplicity_histogram"
            ],
            "output_entropy_bits": r1["classical"]["output_entropy_bits"],
            "output_subset_entropies": r1["classical"][
                "output_subset_entropies"
            ],
            "party_subset_entropies": r1["classical"]["party_subset_entropies"],
        },
        "classical_rule2": {
            "image_size": r2["classical"]["image_size"],
            "multiplicity_histogram": r2["classical"][
                "preimage_multiplicity_histogram"
            ],
            "output_entropy_bits": r2["classical"]["output_entropy_bits"],
            "output_subset_entropies": r2["classical"][
                "output_subset_entropies"
            ],
            "party_subset_entropies": r2["classical"]["party_subset_entropies"],
        },
        "stabilizer_rule1": stabilizer_key(r1),
        "stabilizer_rule2": stabilizer_key(r2),
        "first_additional_separating_statistic": (
            "stabilizer_normal_form_g_e"
            if stabilizer_key(r1) != stabilizer_key(r2)
            else (
                "finer_port_cut_rank"
                if finer_diff is not None
                else "none_found_in_stage4"
            )
        ),
        "finer_port_first_differing_cut": finer_diff,
        "finer_port_num_cuts": r1["finer_ports"]["num_cuts"],
        "finer_port_full_bipartition_enumeration": r1["finer_ports"][
            "full_bipartition_enumeration"
        ],
        "output_dihedral_map_relation": rel,
        "output_dihedral_finer_profile_match": frame_match,
        "output_frame_equivalence_rows": frame_equiv,
        "cost_interval_rule1": r1["cost_interval"],
        "cost_interval_rule2": r2["cost_interval"],
        "mpo_bond_dimensions_rule1": r1["mpo"]["bond_dimensions"],
        "mpo_bond_dimensions_rule2": r2["mpo"]["bond_dimensions"],
    }


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--mode",
        choices=("all", "detailed", "enum256", "linear"),
        default="all",
    )
    ap.add_argument("--workers", type=int, default=min(16, os.cpu_count() or 1))
    args = ap.parse_args(argv)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    timing = {}
    files_meta = {}
    rows_counts = {}

    if args.mode in ("all", "detailed"):
        t0 = time.time()
        results = _parallel_map(
            detailed_rule_worker,
            [(r, SEED) for r in SCREEN_RULES],
            args.workers,
        )
        rows = _sort_detailed([row for part in results for row in part])
        sha, nbytes = write_jsonl_gz(DATA_DIR / "detailed_cases.jsonl.gz", rows)
        timing["detailed"] = round(time.time() - t0, 3)
        files_meta["detailed_cases.jsonl.gz"] = {
            "sha256": sha,
            "bytes": nbytes,
            "rows": len(rows),
        }
        rows_counts["detailed_rows"] = len(rows)
        print(f"detailed: {len(rows)} rows in {timing['detailed']}s", flush=True)

    if args.mode in ("all", "enum256"):
        t0 = time.time()
        ns = (3, 6, 9)
        results = _parallel_map(
            enum_rule_worker,
            [(r, ns, SEED) for r in range(256)],
            args.workers,
        )
        enum_rows = _sort_enum([row for part in results for row in part])
        sha, nbytes = write_jsonl_gz(
            DATA_DIR / "enumeration_256.jsonl.gz", enum_rows
        )
        timing["enum256"] = round(time.time() - t0, 3)
        files_meta["enumeration_256.jsonl.gz"] = {
            "sha256": sha,
            "bytes": nbytes,
            "rows": len(enum_rows),
        }
        rows_counts["enumeration_rows"] = len(enum_rows)
        print(
            f"enum256: {len(enum_rows)} rows in {timing['enum256']}s",
            flush=True,
        )
        t0 = time.time()
        match_rep = run_staged_matching(enum_rows, full_finer_small=True)
        matched = {
            "search_space": {
                "source_file": "enumeration_256.jsonl.gz",
                "N": [3, 6, 9],
                "t": "1..N",
                "blocks": "balanced contiguous three-block partition",
                "output_offset": 0,
                "output_reflection": 0,
                "rules": "all 256 elementary radius-one rules",
            },
            "stage_totals": {
                "stage1_party_ranks_matching_pairs": match_rep[
                    "total_stage1_matching_pairs"
                ],
                "stage2_party_spectra_matching_pairs": match_rep[
                    "total_stage2_matching_pairs"
                ],
                "stage3_classical_statistics_matching_pairs": match_rep[
                    "total_stage3_matching_pairs"
                ],
                "num_contexts": match_rep["num_contexts"],
            },
            "smallest_stage4_separation": match_rep[
                "smallest_stage4_separation"
            ],
            "contexts": [
                _compact_context_report(c) for c in match_rep["contexts"]
            ],
            "named_pairs": {
                "calibration_rule90_rule102_N3_t1": _named_pair_analysis(
                    90, 102, 3, 1
                ),
                "smallest_finer_cut_rule3_rule17_N3_t1": _named_pair_analysis(
                    3, 17, 3, 1
                ),
                "output_dihedral_survivor_candidate_rule11_rule13_N3_t3": _named_pair_analysis(
                    11, 13, 3, 3
                ),
            },
            "negative_and_coverage_notes": [
                "At N=3,t=1 rules 90 and 102 have identical party-cut ranks and flat spectra, identical classical output image/multiplicity/entropy profiles, but differ in stabilizer normal-form counts (g=2 vs g=0,e_AB=e_BC=e_CA=1) and in finer 6-leg cut ranks.",
                "The 90/102 difference is removed by a zero-cost output translation/reflection: F_90 = P_out F_102 and the full 6-leg cut profile matches after the dihedral transform; at matching output frames both rules have identical profiles and stabilizer counts.",
                "Stage-3 classical matching is loose: 4068 pairs over N=3..9 share party spectra and classical profiles, largely from spatial reflection, output complement, output shift, and local symmetry families. Stage-4 finer ports / g-e and frame checks separate many of them; frame-optimized distinctions require the charged wiring model (lane 10), not a zero-cost output relabeling.",
                "Full 256 enumeration is exact for party-cut rational ranks up to active Gram dimension 64 (exact Bareiss) or full-rank modulus witnesses; larger cuts use a large-prime modular rank lower bound and numerical tolerance-swept spectra, labeled per row. MPO bond dimensions are exact where active<=64 or full-rank witness; larger MPO cuts carry modular lower-bound labels.",
                "Full 6-leg bipartition finer-port enumeration is done for N=3 matched-pair analysis. For N=6,9 full matching runs stage-4 stabilizer g/e and frame checks only on representative smallest separations; structured finer cuts are computed on named pairs, not exhaustively for every candidate pair at N>=6.",
                "Rules 11 and 13 at N=3,t=3 match party ranks (4,4,4), identical nonflat party spectra, and classical profiles, but differ in finer 6-leg cut ranks and have no detected output dihedral map relation or output-dihedral-aligned finer profile match. Arbitrary party-local invertible equivalence was not tested; a finer-port difference is not by itself invariant under all party-local invertible maps.",
            ],
        }
        (DATA_DIR / "matched_pairs.json").write_text(
            json.dumps(matched, indent=2, sort_keys=True) + "\n"
        )
        files_meta["matched_pairs.json"] = {
            "sha256": sha256_file(DATA_DIR / "matched_pairs.json"),
            "bytes": (DATA_DIR / "matched_pairs.json").stat().st_size,
            "rows": 1,
        }
        timing["matching"] = round(time.time() - t0, 3)
        print(f"matching: {timing['matching']}s", flush=True)

    if args.mode in ("all", "linear"):
        t0 = time.time()
        specs = linear_scaling_specs()
        results = _parallel_map(
            linear_rule_worker,
            [(r, specs, SEED) for r in LINEAR_RULES],
            args.workers,
        )
        lin_rows = _sort_linear([row for part in results for row in part])
        sha, nbytes = write_jsonl_gz(
            DATA_DIR / "linear_scaling.jsonl.gz", lin_rows
        )
        timing["linear"] = round(time.time() - t0, 3)
        files_meta["linear_scaling.jsonl.gz"] = {
            "sha256": sha,
            "bytes": nbytes,
            "rows": len(lin_rows),
        }
        rows_counts["linear_rows"] = len(lin_rows)
        print(f"linear: {len(lin_rows)} rows in {timing['linear']}s", flush=True)

    # Manifest is rebuilt only for files present on disk.
    existing = {}
    for name in (
        "detailed_cases.jsonl.gz",
        "enumeration_256.jsonl.gz",
        "linear_scaling.jsonl.gz",
        "matched_pairs.json",
    ):
        path = DATA_DIR / name
        if path.exists():
            meta = files_meta.get(name, {})
            existing[name] = {
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
                "rows": meta.get("rows"),
            }
    manifest = {
        "lane": "5_nonlinear_dynamics_ring_atlas",
        "seed": SEED,
        "command": "python3 -m experiments.ring_atlas --workers 16",
        "generated_mode": args.mode,
        "parameters": {
            "rule_convention": "f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1",
            "screen_rules": list(SCREEN_RULES),
            "linear_rules": list(LINEAR_RULES),
            "detailed_spec_count": len(detailed_specs()),
            "enumeration_N": [3, 6, 9],
            "enumeration_t": "1..N",
            "linear_scaling_spec_count": len(linear_scaling_specs()),
            "modular_prime": 2147483647,
            "numerical_spectrum_tolerances": [1e-6, 1e-8, 1e-10],
            "exact_bareiss_active_cap": 64,
            "evidence_labels": {
                "exact_rational_bareiss_integer_gram": "fraction-free integer elimination of the active Gram matrix = rank over Q = rank over C",
                "exact_rational_full_rank_modulus_witness_prime_2147483647": "rank mod prime equals active dimension, certifying exact full rational rank",
                "modular_lower_bound_prime_2147483647": "rank over GF(2147483647); certified lower bound on rational rank and tensor rank, not an exact rational rank",
                "numerical_eigvalsh_tol_sweep": "eigenvalues of integer Gram matrix with tolerance sweep; not a certificate by itself",
                "numerical_from_exact_multiplicities": "entropy evaluated from exact integer multiplicity counts; logarithm numerical",
                "exact_gf2_matroid_rank": "entropy of best linear observations = GF(2) row rank of [I;F]",
                "exact_linear_code_projection_formula": "linear graph tensor flattening rank = 2^(dim proj_U C + dim proj_V C - N)",
            },
        },
        "coverage_limits": [
            "All-256 enumeration covers N=3,6,9, t=1..N, equal contiguous blocks, fixed output frame offset=0/reflection=0.",
            "Curated detailed atlas additionally covers such cases as unequal blocks, output offsets/reflections, N=7,8,10,12, nonpowers, t=2^k+/-1 and pre-wraparound N>3t; nonlinear N>=10 selected cases may carry modular/numerical labels for large active Gram cuts.",
            "Linear/affine scaling uses packed GF(2) polynomial algebra up to N=48 for the 8 linear rules; nonlinear rules are not enumerated above N=12.",
            "No dense 4^N tensor is allocated. Active Gram matrices use observed local basis rows only; memory estimates are logged per case.",
            "A matched pair in party-cut profiles is not a claim of operational inequivalence: zero-cost output translations/reflections collapse the 90/102 calibration pair; a charged nearest-neighbor wiring model is required for an operational separation.",
        ],
        "files": existing,
        "timing_seconds": timing,
        "row_counts": rows_counts,
        "staged_control_order": [
            "party cut ranks",
            "full normalized squared spectra on all three party cuts",
            "classical image/multiplicity/entropy block profiles",
            "stabilizer g/e where justified and finer individual-leg port cuts",
            "output dihedral frame optimization",
        ],
    }
    (DATA_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(f"wrote manifest with {len(existing)} data files", flush=True)


if __name__ == "__main__":
    main()
