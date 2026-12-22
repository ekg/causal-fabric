"""Staged control matching and frame-relation checks on atlas rows."""

import functools
import math
from collections import defaultdict

import numpy as np

from .rules import evolve_tables
from .tensors import finer_port_profile, make_blocks

SUBSET_LABELS = ("A", "B", "C", "AB", "AC", "BC", "ABC")


def _spectrum_rounded(prof, digits=7):
    spec = prof.get("spectrum") or {}
    vals = spec.get("normalized_squared_spectrum")
    if vals is not None:
        return tuple(round(float(v), digits) for v in vals)
    if prof.get("flat_exact_normalized_squared_spectrum"):
        return ("flat_exact", int(prof["rank"]), prof.get("exact_squared_value"))
    return tuple()


def party_ranks_key(row):
    return tuple(int(p["rank"]) for p in row["party_cuts"])


def party_spectra_key(row):
    return tuple(
        (int(p["rank"]), _spectrum_rounded(p)) for p in row["party_cuts"]
    )


def _rounded_map(d, digits=7):
    return tuple((k, round(float(d[k]), digits)) for k in SUBSET_LABELS if k in d)


def classical_key(row):
    c = row["classical"]
    hist = tuple(sorted((int(k), int(v)) for k, v in c["preimage_multiplicity_histogram"].items()))
    return {
        "image_size": int(c["image_size"]),
        "multiplicity_histogram": hist,
        "preimage_min": int(c["preimage_min"]),
        "preimage_max": int(c["preimage_max"]),
        "output_entropy": round(float(c["output_entropy_bits"]), 7),
        "output_subset_entropies": _rounded_map(c["output_subset_entropies"]),
        "output_subset_support_sizes": tuple(
            int(c["output_subset_support_sizes"][k]) for k in SUBSET_LABELS
        ),
        "party_subset_entropies": _rounded_map(c["party_subset_entropies"]),
        "party_subset_support_sizes": tuple(
            int(c["party_subset_support_sizes"][k]) for k in SUBSET_LABELS
        ),
        "single_site_output_entropies": tuple(
            round(float(v), 7) for v in c["single_site_output_entropies"]
        ),
        "single_site_output_support_sizes": tuple(
            int(v) for v in c["single_site_output_support_sizes"]
        ),
        "single_site_xy_entropies": tuple(
            round(float(v), 7) for v in c["single_site_xy_entropies"]
        ),
        "single_site_xy_support_sizes": tuple(
            int(v) for v in c["single_site_xy_support_sizes"]
        ),
        "output_interval_entropies": tuple(
            round(float(v), 7) for v in c["output_interval_entropies"]
        ),
        "output_interval_support_sizes": tuple(
            int(v) for v in c["output_interval_support_sizes"]
        ),
    }


def stabilizer_key(row):
    s = row["stabilizer"]
    if not s.get("defined"):
        return None
    return (
        int(s["g"]),
        int(s["e_AB"]),
        int(s["e_BC"]),
        int(s["e_CA"]),
    )


def _pairs(n):
    return n * (n - 1) // 2


def _context_key(row):
    return (
        int(row["N"]),
        int(row["t"]),
        tuple(row["blocks"]),
        int(row["output_offset"]),
        int(row["output_reflection"]),
    )


def _first_classical_difference(row1, row2):
    k1 = classical_key(row1)
    k2 = classical_key(row2)
    for key in k1:
        if k1[key] != k2[key]:
            return {
                "field": key,
                "rule1": k1[key],
                "rule2": k2[key],
            }
    return None


@functools.lru_cache(maxsize=4096)
def _evolve_ys_cached(rule, n, t):
    return evolve_tables(int(rule), int(n), int(t))[int(t)]


def transform_output_bits_array(ys, n, shift, reflection):
    """Permute output bit i <- old bit (shift + reflection*i mod n)."""
    ys = np.asarray(ys, dtype=np.int64)
    out = np.zeros_like(ys)
    for j in range(n):
        src = (shift + reflection * j) % n
        out |= ((ys >> src) & 1) << j
    return out


def transform_output_bits_single(y, n, shift, reflection):
    out = 0
    for j in range(n):
        src = (shift + reflection * j) % n
        out |= ((y >> src) & 1) << j
    return out


def output_dihedral_map_relation(rule1, rule2, n, t):
    """Find (shift, reflection) with F_rule1(x) = P F_rule2(x) for all x."""
    ys1 = _evolve_ys_cached(rule1, n, t)
    ys2 = _evolve_ys_cached(rule2, n, t)
    for shift in range(n):
        for orientation in (1, -1):
            transformed = transform_output_bits_array(ys2, n, shift, orientation)
            if np.array_equal(ys1, transformed):
                return {
                    "found": True,
                    "shift": int(shift),
                    "orientation": int(orientation),
                    "is_reflection": bool(orientation == -1),
                    "transform": "new_bit_i = old_bit_{(shift + orientation*i) mod N}",
                    "relation": "F_rule1(x) = P_out F_rule2(x) for every input x",
                }
    return {"found": False, "shift": None, "orientation": None, "is_reflection": None}


def output_dihedral_profile_match(rule1, rule2, n, t, blocks, full_finer=None):
    """Check whether some output dihedral transform aligns all stage-4 profiles."""
    sizes = tuple(blocks)
    ys1 = _evolve_ys_cached(rule1, n, t)
    ys2 = _evolve_ys_cached(rule2, n, t)
    inb, outb = make_blocks(n, sizes, 0, 0)
    full = (2 * n <= 8) if full_finer is None else bool(full_finer)
    p1 = finer_port_profile(
        ys1, n, inb, outb, affine=False, full=full, exact=True
    )
    p2_base = finer_port_profile(
        ys2, n, inb, outb, affine=False, full=full, exact=True
    )
    seen = []
    for shift in range(n):
        for orientation in (1, -1):
            transformed = transform_output_bits_array(ys2, n, shift, orientation)
            p2 = finer_port_profile(
                transformed, n, inb, outb, affine=False, full=full, exact=True
            )
            if p1["profile_hash_payload"] == p2["profile_hash_payload"]:
                return {
                    "matched": True,
                    "shift": int(shift),
                    "orientation": int(orientation),
                    "is_reflection": bool(orientation == -1),
                    "num_cuts_compared": p1["num_cuts"],
                }
            seen.append((shift, orientation))
    return {
        "matched": False,
        "shift": None,
        "orientation": None,
        "is_reflection": None,
        "num_cuts_compared": p1["num_cuts"],
        "frames_tested": len(seen),
    }


def first_differing_finer_cut(profile1, profile2):
    by1 = {c["mask"]: c for c in profile1["cuts"]}
    by2 = {c["mask"]: c for c in profile2["cuts"]}
    common = sorted(set(by1) & set(by2), key=lambda x: int(x, 16))
    for mask in common:
        if by1[mask]["rank"] != by2[mask]["rank"]:
            mask_int = int(mask, 16)
            return {
                "mask": mask,
                "rank1": int(by1[mask]["rank"]),
                "rank2": int(by2[mask]["rank"]),
                "legs": _leg_names(mask_int, profile1),
            }
    return None


def _leg_names(mask_int, profile):
    # infer N from max leg index in any cut? use profile stored if present
    n = profile.get("N")
    if n is None:
        # fallback: decode bits; caller can read mask
        bits = [i for i in range(60) if (mask_int >> i) & 1]
        return [f"leg{i}" for i in bits]
    return [
        ("x" if bit < n else "y") + str(bit if bit < n else bit - n)
        for bit in range(2 * n)
        if (mask_int >> bit) & 1
    ]


def analyze_candidate_context(rows_context, full_finer=False):
    """Stage 1-4 analysis for one fixed context (equal blocks, fixed frame)."""
    rows_context = sorted(rows_context, key=lambda r: int(r["rule"]))
    n = int(rows_context[0]["N"])
    t = int(rows_context[0]["t"])
    sizes = tuple(rows_context[0]["blocks"])
    by_rule = {int(r["rule"]): r for r in rows_context}

    # Stage 1: party cut ranks
    s1 = defaultdict(list)
    for r in rows_context:
        s1[party_ranks_key(r)].append(int(r["rule"]))
    # Stage 2: party spectra
    s2 = defaultdict(list)
    for r in rows_context:
        s2[(party_ranks_key(r), party_spectra_key(r))].append(int(r["rule"]))
    # Stage 3: classical statistics
    s3 = defaultdict(list)
    for r in rows_context:
        s3[(party_ranks_key(r), party_spectra_key(r), tuple(classical_key(r).items()))].append(
            int(r["rule"])
        )

    stage1_pairs = sum(_pairs(len(v)) for v in s1.values())
    stage2_pairs = sum(_pairs(len(v)) for v in s2.values())
    stage3_pairs = sum(_pairs(len(v)) for v in s3.values())

    # Representative stage2 -> stage3 separation
    stage2_sep = None
    for key, rules in sorted(s2.items(), key=lambda kv: (-len(kv[1]), kv[1])):
        if len(rules) < 2:
            continue
        classical_groups = defaultdict(list)
        for r in rules:
            classical_groups[tuple(classical_key(by_rule[r]).items())].append(r)
        if len(classical_groups) > 1:
            # pick two rules from different classical groups
            gs = sorted(classical_groups.values(), key=lambda x: x[0])
            r1, r2 = gs[0][0], gs[1][0]
            stage2_sep = {
                "rule1": r1,
                "rule2": r2,
                "first_differing_classical_field": _first_classical_difference(
                    by_rule[r1], by_rule[r2]
                ),
            }
            break

    # Candidate groups after stage 3; analyze stage-4 statistics.
    candidate_groups = []
    stage4_separations = []
    for key, rules in sorted(s3.items(), key=lambda kv: (-len(kv[1]), kv[1])):
        if len(rules) < 2:
            continue
        candidate_groups.append({"rules": rules, "size": len(rules)})
        # Stabilizer normal-form counts (when defined).
        ge_groups = defaultdict(list)
        for r in rules:
            ge_groups[stabilizer_key(by_rule[r])].append(r)
        if len(ge_groups) > 1:
            keys = sorted(ge_groups, key=lambda x: (x is None, x))
            for a in range(len(keys)):
                for b in range(a + 1, len(keys)):
                    if keys[a] is None and keys[b] is None:
                        continue
                    if keys[a] != keys[b]:
                        r1 = ge_groups[keys[a]][0]
                        r2 = ge_groups[keys[b]][0]
                        stage4_separations.append(
                            {
                                "type": "stabilizer_normal_form_g_e",
                                "rule1": r1,
                                "rule2": r2,
                                "g_e_rule1": keys[a],
                                "g_e_rule2": keys[b],
                            }
                        )
                        break
                if stage4_separations:
                    break
        else:
            # If all affine or all nonlinear, compare finer ports for pairs in
            # the smallest candidate groups only (and full enumeration when
            # requested for small N).
            if (len(rules) <= 6 and n <= 6) or full_finer:
                inb, outb = make_blocks(n, sizes, 0, 0)
                yss = {}
                profs = {}
                for r in rules:
                    ys = _evolve_ys_cached(r, n, t)
                    yss[r] = ys
                    profs[r] = finer_port_profile(
                        ys, n, inb, outb, affine=False, full=full_finer, exact=True
                    )
                    profs[r]["N"] = n
                for i in range(len(rules)):
                    for j in range(i + 1, len(rules)):
                        r1, r2 = rules[i], rules[j]
                        diff = first_differing_finer_cut(profs[r1], profs[r2])
                        if diff is not None:
                            stage4_separations.append(
                                {
                                    "type": "finer_port_cut_rank",
                                    "rule1": r1,
                                    "rule2": r2,
                                    "first_differing_cut": diff,
                                }
                            )
                            break
                    if len(stage4_separations) >= 6:
                        break

    # Smallest stage-4 separation and frame relation for candidates.  The
    # output-dihedral frame check is the expensive part; compute it only for
    # the first few lexicographically smallest separations in this context and
    # retain basic stage-4 records for the rest.
    ordered_seps = sorted(
        stage4_separations,
        key=lambda d: (
            int(by_rule[d["rule1"]]["N"]),
            int(by_rule[d["rule1"]]["t"]),
            d["rule1"],
            d["rule2"],
        ),
    )
    enriched = []
    for idx, sep in enumerate(ordered_seps):
        r1, r2 = sep["rule1"], sep["rule2"]
        item = dict(sep)
        if idx < 3:
            rel = output_dihedral_map_relation(r1, r2, n, t)
            frame_match = None
            if 2 * n <= 8 or rel["found"]:
                frame_match = output_dihedral_profile_match(
                    r1, r2, n, t, sizes, full_finer=(2 * n <= 8)
                )
            item["output_dihedral_map_relation"] = rel
            item["output_dihedral_finer_profile_match"] = frame_match
            item["row1_summary"] = _row_pair_summary(by_rule[r1])
            item["row2_summary"] = _row_pair_summary(by_rule[r2])
        enriched.append(item)
    stage4_separations = enriched
    smallest = None
    if ordered_seps:
        sep = ordered_seps[0]
        item = enriched[0]
        r1, r2 = sep["rule1"], sep["rule2"]
        smallest = {
            "N": n,
            "t": t,
            "blocks": list(sizes),
            "rule1": r1,
            "rule2": r2,
            "separating_statistic": sep["type"],
            "details": item,
        }
    return {
        "N": n,
        "t": t,
        "blocks": list(sizes),
        "num_rules": len(rows_context),
        "stage1_groups": len(s1),
        "stage2_groups": len(s2),
        "stage3_groups": len(s3),
        "stage1_matching_pairs": stage1_pairs,
        "stage2_matching_pairs": stage2_pairs,
        "stage3_matching_pairs": stage3_pairs,
        "stage2_to_stage3_separation_example": stage2_sep,
        "candidate_groups_after_stage3": candidate_groups,
        "stage4_separations": stage4_separations,
        "smallest_stage4_separation": smallest,
    }


def _row_pair_summary(row):
    return {
        "rule": int(row["rule"]),
        "rule_class": row["rule_class"],
        "party_ranks": [int(p["rank"]) for p in row["party_cuts"]],
        "party_flat": [
            bool((p.get("spectrum") or {}).get("flat")) for p in row["party_cuts"]
        ],
        "image_size": int(row["classical"]["image_size"]),
        "output_entropy_bits": float(row["classical"]["output_entropy_bits"]),
        "stabilizer": {
            k: row["stabilizer"].get(k)
            for k in ("defined", "g", "e_AB", "e_BC", "e_CA")
        },
        "cost_interval": {
            k: row["cost_interval"].get(k)
            for k in ("lower", "upper", "exact", "upper_evidence")
        },
    }


def run_staged_matching(rows, full_finer_small=True):
    """Run staged matching over all contexts present in rows."""
    contexts = defaultdict(list)
    for row in rows:
        contexts[_context_key(row)].append(row)
    context_reports = []
    for key in sorted(contexts):
        n, t, sizes, off, ref = key
        # Stage-4/finer analysis uses fixed laboratory frame equal blocks.
        report = analyze_candidate_context(
            contexts[key],
            full_finer=(full_finer_small and 2 * n <= 8),
        )
        context_reports.append(report)

    best = None
    for rep in context_reports:
        cand = rep.get("smallest_stage4_separation")
        if cand is None:
            continue
        if best is None or (
            cand["N"],
            cand["t"],
            cand["rule1"],
            cand["rule2"],
        ) < (best["N"], best["t"], best["rule1"], best["rule2"]):
            best = cand
    total_stage3_pairs = sum(r["stage3_matching_pairs"] for r in context_reports)
    total_stage2_pairs = sum(r["stage2_matching_pairs"] for r in context_reports)
    total_stage1_pairs = sum(r["stage1_matching_pairs"] for r in context_reports)
    return {
        "num_contexts": len(context_reports),
        "total_stage1_matching_pairs": int(total_stage1_pairs),
        "total_stage2_matching_pairs": int(total_stage2_pairs),
        "total_stage3_matching_pairs": int(total_stage3_pairs),
        "smallest_stage4_separation": best,
        "contexts": context_reports,
    }
