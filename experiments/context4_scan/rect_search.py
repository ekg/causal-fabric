"""Bounded non-frame CA-rectangle search at shapes (2,2) and (1,3).

Coverage:
- exact seven-cut Gram spectra for all 256 rules at both shapes;
- exact conventional descriptor (truth-table weight, affineness, linear part
  rank, relation image size/histogram/entropy/preimage multiset, AGL(3,2)
  representative, simple reflection/bit-flip/dual orbit);
- composite behavior under explicit environments: right-wall closures
  E_g (g in zero,one,id,not) and horizontal neighbor gluing with rules
  {0,51,90,170,204};
- bounded party-local basis-permutation isomorphism audit on curated
  candidate pairs with explicit node/time caps;
- bounded individual-port cut-rank battery (all bipartitions whose smaller
  side has at most 3 ports) on surviving candidates.

No claim that local GL/SLOCC equivalence is decided; the audit reports a
coverage-limited negative when no certified witness survives the declared
checks.  3-tangle is not defined for these four-party party dimensions
((16,16,4,4) and (64,64,2,2)); this is recorded explicitly.
"""

from __future__ import annotations

import math
import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from typing import Dict, List, Sequence, Tuple

from experiments.contextual_tensor import ca_blocks as cb
from experiments.contextual_tensor.exact_linalg import rank_gf2_rows
from experiments.context4_scan import exact as ex

NEIGHBOR_RULES = (0, 51, 90, 170, 204)
CLOSURE_NAMES = tuple(cb.CLOSURE_FNS)
PORT_BATTERY_MIN_SIDE_LIMIT = 3


@lru_cache(maxsize=None)
def rule_agl_rep(rule: int) -> int:
    return cb.rule_agl_representative(rule)


def relation_output_descriptor(rule: int, w: int, h: int) -> dict:
    rel = cb.relation_for_rules([rule] * w, w, h)
    vals = list(rel.values())
    cnt = Counter(vals)
    n = len(vals)
    out_space = 1 << (w + 2 * h)
    hist = tuple(cnt.get(y, 0) for y in range(out_space))
    ent = sum(-(c / n) * math.log2(c / n) for c in cnt.values())
    return {
        "image_size": len(cnt),
        "output_histogram": hist,
        "output_histogram_digest": ex.sha256_json(list(hist)),
        "preimage_multiset": tuple(sorted(cnt.values(), reverse=True)),
        "entropy_bits_decimal": round(ent, 9),
        "bijective": len(cnt) == n,
    }


def conventional_descriptor(rule: int, w: int, h: int) -> dict:
    out = relation_output_descriptor(rule, w, h)
    tmap = cb.transfer_map_gf2(rule, w, h)
    out.update(
        {
            "rule": rule,
            "weight": cb.rule_weight(rule),
            "affine": tmap["affine"],
            "linear": tmap["linear"],
            "linear_part_rank": rank_gf2_rows(tmap["rows"]),
            "agl_rep": rule_agl_rep(rule),
            "simple_orbit_rep": min(ex.simple_orbit(rule)),
            "simple_orbit": sorted(ex.simple_orbit(rule)),
        }
    )
    return out


CONVENTIONAL_FIELDS = (
    "weight",
    "affine",
    "linear",
    "linear_part_rank",
    "agl_rep",
    "image_size",
    "output_histogram_digest",
    "preimage_multiset",
    "bijective",
)


def conventional_signature(desc: dict) -> tuple:
    return tuple(desc[k] for k in CONVENTIONAL_FIELDS)


def closure_behavior(rule: int, w: int, h: int, fn_name: str) -> dict:
    entries = cb.closure_entries(rule, w, h, fn_name)
    sig = tuple(sorted(tuple(sorted(e.items())) for e in entries))
    return {
        "support_size": len(entries),
        "digest": ex.sha256_json([[list(k) + [v] for k, v in e] for e in sig]),
    }


def neighbor_behavior(rule: int, neighbor: int, w: int, h: int) -> dict:
    entries = cb.entries_for_rules([rule] * w + [neighbor], w + 1, h)
    sig = tuple(sorted(tuple(sorted(e.items())) for e in entries))
    return {
        "support_size": len(entries),
        "digest": ex.sha256_json([[list(k) + [v] for k, v in e] for e in sig]),
    }


def shape_spectra_groups(w: int, h: int) -> dict:
    digests = {r: ex.open_spectrum_digest(r, w, h) for r in range(256)}
    ranks = {}
    for r in range(256):
        sp = ex.open_seven_spectra(r, w, h)
        ranks[str(r)] = {
            name: sp[name]["rank"] for name in cb.FOUR_PARTY_CUTS
        }
    groups = ex.collision_groups_from_digests(digests)
    return {
        "w": w,
        "h": h,
        "spectra_digest": digests,
        "spectra_table_sha256": ex.sha256_json(
            {str(r): digests[r] for r in range(256)}
        ),
        "rank_profiles": ranks,
        "collision_groups": groups,
    }


def shape_search(
    w: int,
    h: int,
    *,
    max_frame_pairs: int = 10,
    frame_node_limit: int = 15000,
    frame_time_limit: float = 1.0,
    max_port_pairs: int = 4,
) -> dict:
    t0 = time.time()
    spectra = shape_spectra_groups(w, h)
    groups = spectra["collision_groups"]["groups"]
    conv = {r: conventional_descriptor(r, w, h) for r in range(256)}
    closure = {
        r: {fn: closure_behavior(r, w, h, fn) for fn in CLOSURE_NAMES}
        for r in range(256)
    }
    neighbors = {
        r: {str(nb): neighbor_behavior(r, nb, w, h) for nb in NEIGHBOR_RULES}
        for r in range(256)
    }
    conv_sig = {r: conventional_signature(conv[r]) for r in range(256)}

    stats = Counter()
    candidates = []
    pair_records = []
    for g in groups:
        for i in range(len(g)):
            for j in range(i + 1, len(g)):
                r1, r2 = g[i], g[j]
                stats["pairs_exact_spectrum_collision"] += 1
                closure_diff = [
                    fn for fn in CLOSURE_NAMES if closure[r1][fn]["digest"] != closure[r2][fn]["digest"]
                ]
                neighbor_diff = [
                    str(nb)
                    for nb in NEIGHBOR_RULES
                    if neighbors[r1][str(nb)]["digest"] != neighbors[r2][str(nb)]["digest"]
                ]
                if closure_diff:
                    stats["pairs_closure_behavior_diff"] += 1
                if neighbor_diff:
                    stats["pairs_neighbor_behavior_diff"] += 1
                same_conv = conv_sig[r1] == conv_sig[r2]
                same_orbit = conv[r1]["simple_orbit_rep"] == conv[r2]["simple_orbit_rep"]
                if same_conv:
                    stats["pairs_same_conventional_invariants"] += 1
                    if closure_diff or neighbor_diff:
                        stats["pairs_same_conv_and_composite_diff"] += 1
                if same_conv and (closure_diff or neighbor_diff) and not same_orbit:
                    stats["pairs_same_conv_composite_diff_not_simple_orbit"] += 1
                    candidates.append(
                        {
                            "rules": [r1, r2],
                            "closure_diff": closure_diff,
                            "neighbor_diff": neighbor_diff,
                        }
                    )
                if len(pair_records) < 400:
                    pair_records.append(
                        {
                            "rules": [r1, r2],
                            "same_conventional": same_conv,
                            "same_simple_orbit": same_orbit,
                            "closure_diff": closure_diff,
                            "neighbor_diff": neighbor_diff,
                        }
                    )

    # Bounded frame audit on curated candidate pairs (first max_frame_pairs,
    # sorted deterministically, preferring pairs with both closure and
    # neighbor differences).
    candidates_sorted = sorted(
        candidates,
        key=lambda c: (
            not (c["closure_diff"] and c["neighbor_diff"]),
            c["rules"][0],
            c["rules"][1],
        ),
    )
    audit_pool = candidates_sorted[:max_frame_pairs]
    frame_audit = []
    non_frame_survivors = []
    for cand in audit_pool:
        r1, r2 = cand["rules"]
        res = ex.party_basis_equiv_bounded(
            r1,
            r2,
            w,
            h,
            node_limit=frame_node_limit,
            time_limit=frame_time_limit,
        )
        entry = {
            "rules": [r1, r2],
            "closure_diff": cand["closure_diff"],
            "neighbor_diff": cand["neighbor_diff"],
            "result": res,
        }
        frame_audit.append(entry)
        if res["equivalent"] is not True:
            non_frame_survivors.append(entry)

    # Bounded individual-port cut battery for at most max_port_pairs
    # non-frame survivors.
    port_audit = []
    for entry in non_frame_survivors[:max_port_pairs]:
        r1, r2 = entry["rules"]
        p1 = ex.port_cut_ranks(
            r1, w, h, max_min_side_ports=PORT_BATTERY_MIN_SIDE_LIMIT
        )
        p2 = ex.port_cut_ranks(
            r2, w, h, max_min_side_ports=PORT_BATTERY_MIN_SIDE_LIMIT
        )
        first_diff = next(
            (
                k
                for k, (a, b) in enumerate(zip(p1["ranks"], p2["ranks"]))
                if a != b
            ),
            None,
        )
        first_mask = p1["cut_masks"][first_diff] if first_diff is not None else None
        ports = cb.port_list(w, h)
        side_ports = (
            [[ports[i][0], ports[i][1]] for i in range(len(ports)) if (first_mask >> i) & 1]
            if first_mask is not None
            else None
        )
        rest_ports = (
            [[ports[i][0], ports[i][1]] for i in range(len(ports)) if not ((first_mask >> i) & 1)]
            if first_mask is not None
            else None
        )
        port_audit.append(
            {
                "rules": [r1, r2],
                "covered_bipartitions": p1["covered_bipartitions"],
                "total_bipartitions_up_to_complement": p1[
                    "total_bipartitions_up_to_complement"
                ],
                "max_min_side_ports": PORT_BATTERY_MIN_SIDE_LIMIT,
                "port_rank_vectors_equal": p1["ranks"] == p2["ranks"],
                "r1_digest": p1["digest"],
                "r2_digest": p2["digest"],
                "first_differing_mask_index": first_diff,
                "first_differing_mask": first_mask,
                "first_differing_side_ports": side_ports,
                "first_differing_rest_ports": rest_ports,
                "first_differing_ranks": (
                    [p1["ranks"][first_diff], p2["ranks"][first_diff]]
                    if first_diff is not None
                    else None
                ),
            }
        )

    certified_witnesses = []
    unresolved_candidates = []
    for entry in non_frame_survivors:
        r1, r2 = entry["rules"]
        p_match = next(
            (
                pa
                for pa in port_audit
                if pa["rules"] == [r1, r2] and pa["port_rank_vectors_equal"]
            ),
            None,
        )
        if p_match is None:
            continue  # either port battery not run or it separated the pair
        rec = {
            "rules": [r1, r2],
            "frame_audit": entry["result"],
            "port_audit": p_match,
        }
        if entry["result"]["equivalent"] is False:
            rec["reason"] = (
                "party_local_basis_permutation_exhausted_absent_and_bounded_port_battery_equal"
            )
            certified_witnesses.append(rec)
        else:
            rec["reason"] = (
                "frame_search_cap_hit_and_bounded_port_battery_equal_unresolved"
            )
            unresolved_candidates.append(rec)

    party_dims = [1 << (2 * h), 1 << (2 * h), 1 << w, 1 << w]
    return {
        "shape": [w, h],
        "party_dimensions": party_dims,
        "coverage": {
            "rules": "all 0..255",
            "exact_seven_cut_spectra": "all 256 rules exact Q Gram charpolys",
            "closure_environments": list(CLOSURE_NAMES),
            "neighbor_rules": list(NEIGHBOR_RULES),
            "frame_audit_pairs": len(frame_audit),
            "frame_audit_node_limit": frame_node_limit,
            "frame_audit_time_limit": frame_time_limit,
            "port_battery_limit_min_side_ports": PORT_BATTERY_MIN_SIDE_LIMIT,
            "port_battery_pairs": len(port_audit),
            "three_tangle": (
                "not_applicable: 3-tangle is a 2x2x2 tripartite pure-state "
                "invariant; this four-party rectangle has party dimensions "
                + str(party_dims)
            ),
        },
        "collision_group_stats": {
            "n_distinct_spectra": spectra["collision_groups"]["n_distinct_signatures"],
            "n_collision_groups": spectra["collision_groups"]["n_collision_groups"],
            "n_collision_pairs": spectra["collision_groups"]["n_collision_pairs"],
            "group_size_histogram": spectra["collision_groups"]["group_size_histogram"],
            "largest_group_size": spectra["collision_groups"]["largest_group_size"],
        },
        "pair_stats": dict(sorted(stats.items())),
        "n_candidates_not_simple_orbit": len(candidates),
        "candidates_not_simple_orbit_examples": candidates_sorted[:20],
        "frame_audit": frame_audit,
        "non_frame_survivor_count": len(non_frame_survivors),
        "port_audit": port_audit,
        "certified_witness_candidates": certified_witnesses,
        "unresolved_candidates": unresolved_candidates,
        "spectra_table_sha256": spectra["spectra_table_sha256"],
        "spectra_digests": spectra["spectra_digest"],
        "conventional_descriptors": {
            str(r): {
                k: conv[r][k]
                for k in CONVENTIONAL_FIELDS
            }
            for r in range(256)
        },
        "closure_behavior_digests": {
            str(r): {fn: closure[r][fn]["digest"] for fn in CLOSURE_NAMES}
            for r in range(256)
        },
        "neighbor_behavior_digests": {
            str(r): {nb: neighbors[r][nb]["digest"] for nb in map(str, NEIGHBOR_RULES)}
            for r in range(256)
        },
        "elapsed_seconds": round(time.time() - t0, 2),
    }
