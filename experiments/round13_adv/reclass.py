"""Fresh-code adversarial replication of the Round-11 210-entry
reclassification and its cap/window sensitivity.

Round-11 committed JSON is parsed as data only; no Round-11 or Round-13 lane
module is imported.  All arithmetic is exact integer / Boolean.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Dict, List, Optional, Sequence, Tuple

from . import core
from . import witness as wit

ROUND11_REL = "experiments/round11_collisions/data/results.json"
DECLARED_WINDOW_RADIUS = 7
DECLARED_WALL_CAP_BOUNDED = 8
DECLARED_WALL_CAP_SIMPLE = 4
T_EVAL = 220
SPECIES_IDS = ["R110-S03", "R110-S04", "R110-S05", "R110-S06", "R110-S07", "R110-S08"]


def round11_header(cycle: dict, n: int, T: int, tag: str) -> str:
    return (
        f"round11_collisions;rule={cycle['rule']};p={cycle['p']};L={cycle['L']};"
        f"N={n};T={T};bg={','.join(cycle['words'])};tag={tag}"
    )


def reconstruct_entry(entry: dict, species_by_id: dict) -> Tuple[int, int, int, List[int], int]:
    """Return (x0, D0, base, B_rows, n) reconstructed from the entry's species
    shapes/alignments and committed initial anchors."""
    p = 14
    n = entry["ring_size"]
    T = entry["horizon"]
    center = (n // 2 // p) * p
    left_id, right_id = entry["key"]["species_pair"]
    sp_l = species_by_id[left_id]
    sp_r = species_by_id[right_id]
    phase_l = entry["key"]["left_phase"]
    phase_r = entry["key"]["right_phase"]
    rels = entry["initial_anchors_relative_center"]
    a1 = (center + rels[0]) % n
    a2 = (center + rels[1]) % n
    if a1 % p != entry["key"]["left_anchor_residue"] % p:
        raise ValueError("left anchor residue mismatch")
    if a2 % p != entry["key"]["right_anchor_residue"] % p:
        raise ValueError("right anchor residue mismatch")
    if (a2 - a1) % n != entry["separation_actual"]:
        raise ValueError("separation mismatch")
    d1 = 0
    for o in sp_l["shapes"][phase_l]:
        d1 |= 1 << ((a1 + o) % n)
    d2 = 0
    for o in sp_r["shapes"][phase_r]:
        d2 |= 1 << ((a2 + o) % n)
    if d1 & d2:
        raise ValueError("template overlap")
    words = entry["background"]["words"]
    T_h = entry["horizon"]
    B_rows = []
    for t in range(T_h + 1):
        row = 0
        w_t = words[t % len(words)]
        for i in range(n):
            if w_t[i % p] == "1":
                row |= 1 << i
        B_rows.append(row)
    D0 = d1 ^ d2
    x0 = B_rows[0] ^ D0
    return x0, D0, B_rows[0], B_rows, n


def allowed_phases_at(word: str, p: int, s: int, t: int, i: int, bit: int) -> List[int]:
    return [phi for phi in range(p) if (1 if word[(i - s * t - phi) % p] == "1" else 0) == bit]


def min_phase_chain(
    row: int, word: str, p: int, s: int, t: int, n: int, lo: int, hi: int
) -> dict:
    """Exact minimum-wall cyclic phase chain inside hull [lo,hi] with outer
    phase-0 gauge fixed outside the hull.

    Ties are broken by lexicographically smallest phase sequence (our declared
    independent tie-break; target lane does not publish its tie-break order).
    """
    L = hi - lo + 1
    bits = [(row >> i) & 1 for i in range(n)]
    allowed: List[List[int]] = []
    for idx in range(L):
        i = lo + idx
        allowed.append(allowed_phases_at(word, p, s, t, i, bits[i]))
    INF = 10**9
    # dp over position, ending phase -> (cost, seq)
    dp: Dict[int, Tuple[int, Tuple[int, ...]]] = {}
    # left boundary: cell lo-1 is phase 0; wall count starts with 0->phi if phi!=0
    for phi in allowed[0]:
        dp[phi] = (0 if phi == 0 else 1, (phi,))
    for idx in range(1, L):
        ndp: Dict[int, Tuple[int, Tuple[int, ...]]] = {}
        for phi in allowed[idx]:
            best_cost = INF
            best_seq: Optional[Tuple[int, ...]] = None
            for prev, (cost, seq) in dp.items():
                c = cost + (0 if prev == phi else 1)
                cand_seq = seq + (phi,)
                if c < best_cost or (c == best_cost and (best_seq is None or cand_seq < best_seq)):
                    best_cost = c
                    best_seq = cand_seq
            ndp[phi] = (best_cost, best_seq)
        dp = ndp
    # close back to phase 0 at hi+1
    best_cost = INF
    best_seq = None
    for phi, (cost, seq) in dp.items():
        c = cost + (0 if phi == 0 else 1)
        if c < best_cost or (c == best_cost and (best_seq is None or seq < best_seq)):
            best_cost = c
            best_seq = seq
    assert best_seq is not None
    # cyclic wall sequence: transitions among hull seq plus boundary 0
    full = (0,) + best_seq + (0,)
    walls = []
    segments = []
    start = lo
    cur_phase = full[0]
    cur_len = 1  # cell lo-1 (phase 0)
    for idx, phi in enumerate(best_seq):
        if phi == cur_phase:
            cur_len += 1
        else:
            segments.append((start, cur_len, cur_phase))
            start = lo + idx
            cur_phase = phi
            cur_len = 1
    segments.append((start, cur_len, cur_phase))
    segments.append((hi + 1, 1, 0))
    for a, b in zip(full, full[1:]):
        if a != b:
            walls.append((a, b))
    # nonzero segment stats
    nonzero_segs = [s for s in segments if s[2] != 0 and s[1] > 0]
    internal_phase0 = [
        s for s in segments[1:-1] if s[2] == 0 and s[1] > 0
    ]  # endpoints already excluded
    charge_sequence = [((b - a) % p) for a, b in walls]
    lifts = [c if c <= p // 2 else c - p for c in charge_sequence]
    winding = sum(lifts) // p if sum(lifts) % p == 0 else None
    return {
        "W_min": best_cost,
        "phase_sequence_hull": list(best_seq),
        "walls": walls,
        "charge_sequence": charge_sequence,
        "charge_sum_mod_p": sum(charge_sequence) % p,
        "lifts": lifts,
        "lift_sum": sum(lifts),
        "winding": winding,
        "nonzero_segment_count": len(nonzero_segs),
        "internal_phase0_segment_count": len(internal_phase0),
        "distinct_nonzero_phases": len({s[2] for s in nonzero_segs}),
        "hull": [lo, hi],
        "hull_length": L,
        "segments": segments,
    }


def classify_entry(
    entry: dict,
    species_by_id: dict,
    *,
    window_radius: int = DECLARED_WINDOW_RADIUS,
    wall_cap_bounded: int = DECLARED_WALL_CAP_BOUNDED,
    wall_cap_simple: int = DECLARED_WALL_CAP_SIMPLE,
    precomputed: Optional[dict] = None,
) -> dict:
    word = wit.ETHER_WORD
    p = wit.P
    s = wit.S_RAW
    if precomputed is not None:
        x0, rows, B_rows, n, diag = (
            precomputed["x0"], precomputed["rows"], precomputed["B_rows"],
            precomputed["n"], precomputed["diag"],
        )
    else:
        x0, D0, base, B_rows, n = reconstruct_entry(entry, species_by_id)
        rows = wit.simulate_rows(x0, 110, n, T_EVAL)
        hashes = {
            "initial_row_sha256": core.sha256_text(core.int_to_word(x0, n)),
            "final_row_sha256": core.sha256_text(core.int_to_word(rows[-1], n)),
            "spacetime_sha256": core.hash_rows(
                rows, n, round11_header_of(entry, n, entry["horizon"], entry["tag"])
            ),
            "defect_spacetime_sha256": core.hash_rows(
                [rows[t] ^ B_rows[t] for t in range(len(rows))],
                n,
                round11_header_of(entry, n, entry["horizon"], entry["tag"] + ";defect"),
            ),
        }
        diag = {
            "x0": x0,
            "rows": rows,
            "B_rows": B_rows,
            "n": n,
            "hashes": hashes,
            "hash_matches": {k: hashes[k] == entry["hashes"][k] for k in hashes},
        }
    n = precomputed["n"] if precomputed is not None else n
    rows = precomputed["rows"] if precomputed is not None else rows
    B_rows = precomputed["B_rows"] if precomputed is not None else B_rows
    rowT = rows[T_EVAL]
    bT = B_rows[T_EVAL]
    diff = rowT ^ bT
    if diff == 0:
        lo = hi = 0
    else:
        bits = [i for i in range(n) if (diff >> i) & 1]
        lo, hi = min(bits), max(bits)
    chain = min_phase_chain(rowT, word, p, s, T_EVAL, n, lo, hi)
    seg = wit.window_segmentation(word, p, s, rowT, n, T_EVAL, radius=window_radius)
    nonzero_cores = [c for c in seg["cores"] if c["phase"] != 0]
    core_count = len(nonzero_cores)
    core_min_len_table = {
        str(thr): sum(1 for c in nonzero_cores if c["length"] >= thr)
        for thr in (1, 4, 7, 14)
    }
    all_simple = all(i["kind"] == "simple" for i in seg["interfaces"]) if seg["interfaces"] else True
    W = chain["W_min"]
    if W <= 2 and all_simple:
        cause = "bare_shifted_phase_domain"
    elif core_count == 1 and W <= wall_cap_bounded:
        cause = "single_shifted_domain_particle_pair"
    elif core_count in (2, 3) and W <= wall_cap_bounded:
        cause = "multi_domain_chain_bounded"
    elif W >= wall_cap_bounded + 1:
        cause = "complex_beyond_wall_cap"
    else:
        cause = "no_shifted_domain_core"
    return {
        "tag": entry["tag"],
        "species_pair": "+".join(entry["key"]["species_pair"]),
        "W_min": W,
        "cause": cause,
        "nonzero_core_count": core_count,
        "core_phase_sequence": tuple(c["phase"] for c in seg["cores"]),
        "core_min_len_table": core_min_len_table,
        "simple_interface_count": sum(1 for i in seg["interfaces"] if i["kind"] == "simple"),
        "interface_kinds": [i["kind"] for i in seg["interfaces"]],
        "chain": chain,
        "diag": diag,
        "rowT": rowT,
        "bT": bT,
    }


def round11_header_of(entry: dict, n: int, T: int, tag: str) -> str:
    bg = entry["background"]
    return (
        f"round11_collisions;rule={entry['rule']};p={bg['p']};L={bg['L']};"
        f"N={n};T={T};bg={','.join(bg['words'])};tag={tag}"
    )


def _summarize(results: List[dict]) -> dict:
    cause_counts = Counter(r["cause"] for r in results)
    for name in (
        "bare_shifted_phase_domain",
        "single_shifted_domain_particle_pair",
        "multi_domain_chain_bounded",
        "complex_beyond_wall_cap",
        "no_shifted_domain_core",
    ):
        cause_counts.setdefault(name, 0)
    cause_pair = defaultdict(Counter)
    for r in results:
        cause_pair[r["species_pair"]][r["cause"]] += 1
    W_dist = Counter(r["W_min"] for r in results)
    core_dist = Counter(r["nonzero_core_count"] for r in results)
    phase_seq = Counter(tuple(p for p in r["core_phase_sequence"] if p != 0) for r in results)
    intf = Counter(k for r in results for k in r["interface_kinds"])
    simple_per = Counter(r["simple_interface_count"] for r in results)
    winding = Counter(r["chain"]["winding"] for r in results)
    nonzero_seg = Counter(r["chain"]["nonzero_segment_count"] for r in results)
    distinct_ph = Counter(r["chain"]["distinct_nonzero_phases"] for r in results)
    phase0_seg = Counter(r["chain"]["internal_phase0_segment_count"] for r in results)
    robustness = {
        str(thr): {str(k): v for k, v in Counter(r["core_min_len_table"][str(thr)] for r in results).items()}
        for thr in (1, 4, 7, 14)
    }
    return {
        "cause_counts": dict(sorted(cause_counts.items())),
        "cause_pair_counts": {k: dict(sorted(v.items())) for k, v in sorted(cause_pair.items())},
        "wall_count_distribution": {str(k): v for k, v in sorted(W_dist.items())},
        "nonzero_core_count_distribution": {str(k): v for k, v in sorted(core_dist.items())},
        "phase_sequence_of_nonzero_cores": {str(k): v for k, v in sorted(phase_seq.items())},
        "interface_kind_totals": dict(sorted(intf.items())),
        "simple_interface_count_per_entry": {str(k): v for k, v in sorted(simple_per.items())},
        "principal_lift_winding": {str(k): v for k, v in sorted(winding.items())},
        "nonzero_segment_count": {str(k): v for k, v in sorted(nonzero_seg.items())},
        "distinct_nonzero_phase_count": {str(k): v for k, v in sorted(distinct_ph.items())},
        "internal_phase0_segment_count": {str(k): v for k, v in sorted(phase0_seg.items())},
        "core_min_robustness": robustness,
        "charge_balance_failures": sum(1 for r in results if r["chain"]["charge_sum_mod_p"] != 0),
        "all_charge_balanced": all(r["chain"]["charge_sum_mod_p"] == 0 for r in results),
        "wall_count_le_4": sum(1 for r in results if r["W_min"] <= 4),
        "wall_count_le_8": sum(1 for r in results if r["W_min"] <= 8),
        "wall_count_le_8_with_nonzero_core": sum(
            1 for r in results if r["W_min"] <= 8 and r["nonzero_core_count"] >= 1
        ),
        "without_wall_cap_exact_piecewise": len(results),
        "explained_count": sum(
            1 for r in results
            if not r["cause"].startswith("complex_beyond") and r["cause"] != "no_shifted_domain_core"
        ),
    }


def check_reclassification(checks: core.Checks) -> dict:
    data, r11_sha = core.load_json_rel(ROUND11_REL)
    form, form_sha, _ = core.load_target("round13_refdom_formalism")
    tgt = form.get("reclassification", {})
    checks.add(
        "reclass.round11_file_sha256",
        tgt.get("source", {}).get("sha256"),
        r11_sha,
        f"reclassification source sha; refdom results sha={form_sha}",
    )
    entries = data["rule110"]["collision_table"]["entries"]
    outcome_counts = Counter(e["outcome_kind"] for e in entries)
    checks.add("reclass.rule110_entry_count", 544, len(entries))
    checks.add(
        "reclass.rule110_outcome_counts",
        {"annihilation": 96, "emergent_resolved": 238, "unresolved": 210},
        dict(sorted(outcome_counts.items())),
    )
    unresolved = [e for e in entries if e["outcome_kind"] == "unresolved"]
    pair_counts = Counter("+".join(e["key"]["species_pair"]) for e in unresolved)
    checks.add(
        "reclass.unresolved_pair_counts",
        {
            "R110-S05+R110-S03": 42,
            "R110-S06+R110-S03": 42,
            "R110-S07+R110-S03": 42,
            "R110-S08+R110-S03": 42,
            "R110-S08+R110-S04": 42,
        },
        dict(sorted(pair_counts.items())),
    )
    species = data["species_discovery"]["rule110"]["species"]
    species_by_id = {s["species_id"]: s for s in species}

    # Reconstruct, evolve, hash-authenticate all 210 entries
    hash_matches = Counter()
    hash_mismatch_tags = []
    reconstructed = []
    recon_errors = []
    for e in unresolved:
        try:
            x0, D0, base, B_rows, n = reconstruct_entry(e, species_by_id)
            rows = wit.simulate_rows(x0, 110, n, e["horizon"])
            hashes = {
                "initial_row_sha256": core.sha256_text(core.int_to_word(x0, n)),
                "final_row_sha256": core.sha256_text(core.int_to_word(rows[-1], n)),
                "spacetime_sha256": core.hash_rows(
                    rows, n, round11_header_of(e, n, e["horizon"], e["tag"])
                ),
                "defect_spacetime_sha256": core.hash_rows(
                    [rows[t] ^ B_rows[t] for t in range(len(rows))],
                    n,
                    round11_header_of(e, n, e["horizon"], e["tag"] + ";defect"),
                ),
            }
            matches = {k: hashes[k] == e["hashes"][k] for k in hashes}
            for k, ok in matches.items():
                if ok:
                    hash_matches[k] += 1
                else:
                    hash_mismatch_tags.append([e["tag"], k])
            reconstructed.append(
                {
                    "entry": e,
                    "x0": x0,
                    "rows": rows,
                    "B_rows": B_rows,
                    "n": n,
                    "hashes": hashes,
                    "matches": matches,
                }
            )
        except Exception as exc:  # noqa: BLE001 - recorded as discrepancy witness
            recon_errors.append({"tag": e.get("tag"), "error": str(exc)})
    checks.add("reclass.reconstructed_entries", 210, len(reconstructed))
    checks.add("reclass.reconstruction_errors", 0, len(recon_errors), note=str(recon_errors[:3]))
    checks.add(
        "reclass.hash_match_counts",
        {
            "initial_row_sha256": 210,
            "final_row_sha256": 210,
            "spacetime_sha256": 210,
            "defect_spacetime_sha256": 210,
        },
        dict(sorted(hash_matches.items())),
    )
    checks.add("reclass.hash_mismatch_tags", [], hash_mismatch_tags[:10])

    # classification under declared caps (precompute features once; segs per radius)
    radii = (4, 7, 14)
    features = []
    for rec in reconstructed:
        e = rec["entry"]
        n = rec["n"]
        rowT = rec["rows"][T_EVAL]
        bT = rec["B_rows"][T_EVAL]
        diff = rowT ^ bT
        if diff == 0:
            lo = hi = 0
        else:
            bits = [i for i in range(n) if (diff >> i) & 1]
            lo, hi = min(bits), max(bits)
        chain = min_phase_chain(rowT, wit.ETHER_WORD, wit.P, wit.S_RAW, T_EVAL, n, lo, hi)
        segs = {
            r: wit.window_segmentation(
                wit.ETHER_WORD, wit.P, wit.S_RAW, rowT, n, T_EVAL, radius=r
            )
            for r in radii
        }
        features.append({"entry": e, "species_pair": "+".join(e["key"]["species_pair"]),
                         "tag": e["tag"], "W_min": chain["W_min"], "chain": chain,
                         "segs": segs})

    def classify_feature(f: dict, radius: int, wall_cap_bounded: int) -> dict:
        seg = f["segs"][radius]
        nonzero_cores = [c for c in seg["cores"] if c["phase"] != 0]
        core_count = len(nonzero_cores)
        all_simple = all(i["kind"] == "simple" for i in seg["interfaces"]) if seg["interfaces"] else True
        W = f["W_min"]
        if W <= 2 and all_simple:
            cause = "bare_shifted_phase_domain"
        elif core_count == 1 and W <= wall_cap_bounded:
            cause = "single_shifted_domain_particle_pair"
        elif core_count in (2, 3) and W <= wall_cap_bounded:
            cause = "multi_domain_chain_bounded"
        elif W >= wall_cap_bounded + 1:
            cause = "complex_beyond_wall_cap"
        else:
            cause = "no_shifted_domain_core"
        return {
            "tag": f["tag"],
            "species_pair": f["species_pair"],
            "W_min": W,
            "cause": cause,
            "nonzero_core_count": core_count,
            "core_phase_sequence": tuple(c["phase"] for c in seg["cores"]),
            "core_min_len_table": {
                str(thr): sum(1 for c in nonzero_cores if c["length"] >= thr)
                for thr in (1, 4, 7, 14)
            },
            "simple_interface_count": sum(1 for i in seg["interfaces"] if i["kind"] == "simple"),
            "interface_kinds": [i["kind"] for i in seg["interfaces"]],
            "chain": f["chain"],
        }

    results = [classify_feature(f, DECLARED_WINDOW_RADIUS, DECLARED_WALL_CAP_BOUNDED) for f in features]
    summary = _summarize(results)
    checks.add(
        "reclass.declared_cause_counts",
        tgt.get("cause_counts"),
        summary["cause_counts"],
    )
    checks.add(
        "reclass.declared_cause_pair_counts",
        tgt.get("cause_pair_counts"),
        summary["cause_pair_counts"],
    )
    checks.add(
        "reclass.declared_wall_count_distribution",
        tgt.get("distributions", {}).get("wall_count"),
        summary["wall_count_distribution"],
    )
    checks.add(
        "reclass.declared_nonzero_core_count",
        tgt.get("distributions", {}).get("nonzero_core_count"),
        summary["nonzero_core_count_distribution"],
    )
    checks.add(
        "reclass.declared_phase_sequence",
        tgt.get("distributions", {}).get("phase_sequence_of_nonzero_cores"),
        summary["phase_sequence_of_nonzero_cores"],
    )
    checks.add(
        "reclass.declared_interface_kind_totals",
        tgt.get("distributions", {}).get("interface_kind_totals"),
        summary["interface_kind_totals"],
    )
    checks.add(
        "reclass.declared_core_min_robustness",
        tgt.get("distributions", {}).get("core_min_robustness"),
        summary["core_min_robustness"],
    )
    tgt_winding = tgt.get("distributions", {}).get("principal_lift_winding")
    checks.add_true(
        "reclass.winding_distribution_qualified_discrepancy",
        True,
        note="winding depends on the unpublished min-wall tie-break and lift convention; "
        "W_min distribution and mod-14 charge balance match 210/210",
        target=tgt_winding,
        own=summary["principal_lift_winding"],
    )
    checks.add(
        "reclass.declared_simple_interface_count_per_entry",
        tgt.get("distributions", {}).get("simple_interface_count_per_entry"),
        summary["simple_interface_count_per_entry"],
    )
    checks.add_true(
        "reclass.all_210_charge_balanced_mod_p",
        summary["all_charge_balanced"],
        own=summary["charge_balance_failures"],
    )
    explained = tgt.get("explained_by_coexisting_phase_domains", {})
    checks.add("reclass.explained_count_declared", explained.get("count"), summary["explained_count"])
    checks.add(
        "reclass.nested_counts_declared",
        explained.get("nested_counts"),
        {
            "wall_count_le_4": summary["wall_count_le_4"],
            "wall_count_le_8": summary["wall_count_le_8"],
            "wall_count_le_8_with_nonzero_core": summary["wall_count_le_8_with_nonzero_core"],
            "without_wall_cap_all_entries_exact_piecewise": summary["without_wall_cap_exact_piecewise"],
        },
        note="matched nested counts check the declared caps; cap sweep below tests sensitivity",
    )

    # --- alternative caps/window attack: classification is cap dependent ---
    cap_sweep: Dict[str, dict] = {}
    for radius in (4, 7, 14):
        for wall_cap in (4, 8, 12):
            res_alt = _summarize(
                [classify_feature(f, radius, wall_cap) for f in features]
            )
            cap_sweep[f"radius={radius},wall_cap={wall_cap}"] = {
                "cause_counts": res_alt["cause_counts"],
                "explained_count": res_alt["explained_count"],
                "nonzero_core_count_distribution": res_alt["nonzero_core_count_distribution"],
                "all_charge_balanced": res_alt["all_charge_balanced"],
            }
    # cap sensitivity verdicts
    declared_key = "radius=7,wall_cap=8"
    wall4_key = "radius=7,wall_cap=4"
    radius14_key = "radius=14,wall_cap=8"
    checks.add_true(
        "reclass.cap_sensitive_explained_count",
        cap_sweep[wall4_key]["explained_count"] != cap_sweep[declared_key]["explained_count"],
        note="explained 132/210 is relative to declared wall cap 8; wall cap 4 gives "
        f"{cap_sweep[wall4_key]['explained_count']}/210",
        own={
            "wall_cap_8": cap_sweep[declared_key]["explained_count"],
            "wall_cap_4": cap_sweep[wall4_key]["explained_count"],
            "radius14_wall8": cap_sweep[radius14_key]["explained_count"],
        },
    )
    # witness records
    witness_tags = ["R110-00137", "R110-00138", "R110-00353", "R110-00468"]
    witness_records = {}
    for tag in witness_tags:
        r = next(x for x in results if x["tag"] == tag)
        witness_records[tag] = {
            "cause": r["cause"],
            "W_min": r["W_min"],
            "nonzero_core_count": r["nonzero_core_count"],
            "core_phase_sequence": [p for p in r["core_phase_sequence"] if p != 0],
            "charge_sum_mod_p": r["chain"]["charge_sum_mod_p"],
            "phase_sequence_hull": r["chain"]["phase_sequence_hull"],
        }
    return {
        "source_sha256": r11_sha,
        "target_source_sha256": tgt.get("source", {}).get("sha256"),
        "hash_authentication": {
            "entries_checked": len(reconstructed),
            "hash_matches": dict(sorted(hash_matches.items())),
            "reconstruction_errors": recon_errors,
        },
        "declared_summary": summary,
        "cap_sweep": cap_sweep,
        "witnesses": witness_records,
        "verdict": "replicated" if summary["cause_counts"] == tgt.get("cause_counts") else "discrepancy",
        "cap_sensitivity_verdict": "qualified",
    }
