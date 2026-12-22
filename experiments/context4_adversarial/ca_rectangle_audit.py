"""Independent non-frame CA-rectangle audit at shapes (2,2) and (1,3)."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import product
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .core import (
    FOUR_PARTY_CUTS,
    apply_party_permutations,
    dual_rule,
    entries_for_rule,
    final_label,
    party_basis_support,
    port_cut_rank_for_side_ports,
    rank_key,
    reflect_rule,
    relation_for_rules,
    rule_bit,
    rule_is_affine,
    rule_weight,
    seven_spectra,
    spectrum_key,
    sha256_json,
    trace_label,
)


def spectrum_groups(shape: Tuple[int, int], rules=range(256)):
    w, h = shape
    specs = {}
    for r in rules:
        specs[r] = seven_spectra(r, w, h)
    spec_groups = defaultdict(list)
    rank_groups = defaultdict(list)
    for r, spec in specs.items():
        spec_groups[spectrum_key(spec)].append(r)
        rank_groups[rank_key(spec)].append(r)
    groups = [sorted(v) for v in spec_groups.values()]
    rgroups = [sorted(v) for v in rank_groups.values()]
    return {
        "specs": specs,
        "groups": groups,
        "rank_groups": rgroups,
    }


def compose_perm(a_to_b, b_to_c):
    return [
        [b_to_c[p][a_to_b[p][i]] for i in range(len(a_to_b[p]))]
        for p in range(4)
    ]


def inverse_perm(perm):
    out = []
    for party in perm:
        inv = [None] * len(party)
        for i, j in enumerate(party):
            inv[j] = i
        out.append(inv)
    return out


def audit_all_pairs_local_perm(shape, groups):
    """Certify party-local basis-permutation equivalence for every pair in
    every exact-spectra collision group via a spanning-tree certificate."""
    w, h = shape
    dims = [1 << (2 * h), 1 << (2 * h), 1 << w, 1 << w]
    sups = {r: party_basis_support(r, w, h) for r in range(256)}
    total_pairs = 0
    non_equiv = []
    explicit_maps = {}
    for grp in groups:
        if len(grp) < 2:
            continue
        rep = grp[0]
        to_rep = {rep: [list(range(d)) for d in dims]}
        for r in grp[1:]:
            perms = None
            # direct witness r -> rep
            from .core import party_local_basis_perm_witness

            perms = party_local_basis_perm_witness(sups[r], sups[rep], dims)
            if perms is None:
                # try rep -> r and invert
                back = party_local_basis_perm_witness(sups[rep], sups[r], dims)
                if back is not None:
                    perms = inverse_perm(back)
            if perms is not None:
                to_rep[r] = perms
        # verify all pairs in group via composition/inversion
        for i in range(len(grp)):
            for j in range(i + 1, len(grp)):
                a, b = grp[i], grp[j]
                total_pairs += 1
                if a not in to_rep or b not in to_rep:
                    non_equiv.append((a, b))
                    continue
                # a -> rep -> b
                map_rep_to_b = inverse_perm(to_rep[b])
                perm = compose_perm(to_rep[a], map_rep_to_b)
                if apply_party_permutations(sups[a], perm) != sups[b]:
                    non_equiv.append((a, b))
    return {
        "dims": dims,
        "pairs_checked": total_pairs,
        "non_equiv_pairs": non_equiv[:10],
        "non_equiv_count": len(non_equiv),
        "all_pairs_basis_perm_equiv": len(non_equiv) == 0,
        "group_count": len([g for g in groups if len(g) > 1]),
    }


# ---------------------------------------------------------------------------
# Conventional descriptors and composite behavior for audited pairs
# ---------------------------------------------------------------------------


def image_histogram(rule, w, h):
    rel = relation_for_rules([rule] * w, w, h)
    return Counter(rel.values())


def basic_descriptors(rule, w, h):
    hist = image_histogram(rule, w, h)
    return {
        "weight": rule_weight(rule),
        "affine": rule_is_affine(rule),
        "image_size": len(hist),
        "output_histogram_counts": sorted(hist.values()),
        "output_histogram_sha256": sha256_json(sorted((repr(k), v) for k, v in hist.items())),
    }


CLOSURE_FNS = {
    "zero": lambda x: 0,
    "one": lambda x: 1,
    "id": lambda x: x,
    "not": lambda x: 1 - x,
}


def closure_entries(rule, w, h, fn_name):
    fn = CLOSURE_FNS[fn_name]
    retained = (
        [("I", i) for i in range(w)]
        + [("L", t) for t in range(h)]
        + [("F", i) for i in range(w)]
        + [("LT", t) for t in range(h)]
    )
    out = []
    for vals in entries_for_rule(rule, w, h):
        if all(fn(vals[("RT", t)]) == vals[("R", t)] for t in range(h)):
            out.append(tuple(sorted((p, vals[p]) for p in retained)))
    return tuple(sorted(out))


def neighbor_relation_signature(rule, neighbor, w, h):
    return sha256_json(sorted(relation_for_rules([rule] * w + [neighbor], w + 1, h).items()))


def compare_pair(rule_a, rule_b, w, h, neighbors=(0, 51, 90, 170, 204)):
    from .core import party_local_basis_perm_witness

    dims = [1 << (2 * h), 1 << (2 * h), 1 << w, 1 << w]
    sa = party_basis_support(rule_a, w, h)
    sb = party_basis_support(rule_b, w, h)
    perms = party_local_basis_perm_witness(sa, sb, dims)
    closures = {}
    for fn in CLOSURE_FNS:
        ea = closure_entries(rule_a, w, h, fn)
        eb = closure_entries(rule_b, w, h, fn)
        closures[fn] = {"equal": ea == eb, "diff_entries": len(set(ea) ^ set(eb))}
    neigh = {}
    for n in neighbors:
        siga = neighbor_relation_signature(rule_a, n, w, h)
        sigb = neighbor_relation_signature(rule_b, n, w, h)
        neigh[str(n)] = {"equal": siga == sigb}
    desc_a = basic_descriptors(rule_a, w, h)
    desc_b = basic_descriptors(rule_b, w, h)
    return {
        "rules": [rule_a, rule_b],
        "basis_perm_equiv": perms is not None,
        "basis_perm_witness": perms,
        "basic_descriptors_equal": desc_a == desc_b,
        "basic_descriptors": [desc_a, desc_b],
        "closure_equal": {k: v["equal"] for k, v in closures.items()},
        "neighbor_equal": {k: v["equal"] for k, v in neigh.items()},
    }


def audited_pair_list():
    """Pairs audited by lane 4 (frame audit + its 2x2 candidate examples) plus
    the classic 90/150 pair at (2,2)."""
    p22 = [
        (73, 133),
        (74, 134),
        (88, 148),
        (90, 150),
        (91, 151),
        (94, 109),
        (104, 164),
        (105, 165),
        (107, 167),
        (121, 181),
        (122, 182),
        (146, 161),
    ]
    p13 = [
        (5, 6),
        (5, 9),
        (5, 20),
        (5, 24),
        (5, 65),
        (5, 66),
        (5, 130),
        (5, 144),
        (90, 150),
    ]
    return p22, p13


def port_audit_samples():
    return {
        "2x2:73/133": {
            "side_ports": [("L", 1), ("R", 1), ("F", 0)],
            "expected_ranks": [5, 6],
        },
        "1x3:5/20": {
            "side_ports": [("L", 0), ("R", 0)],
            "expected_ranks": [2, 3],
        },
    }


def run(quick: bool = False) -> dict:
    out = {}
    for shape in ((2, 2), (1, 3)):
        key = f"{shape[0]}x{shape[1]}"
        sg = spectrum_groups(shape)
        groups = sg["groups"]
        pair_total = sum(len(g) * (len(g) - 1) // 2 for g in groups if len(g) > 1)
        rank_pairs = sum(len(g) * (len(g) - 1) // 2 for g in sg["rank_groups"] if len(g) > 1)
        local = audit_all_pairs_local_perm(shape, groups)
        p22, p13 = audited_pair_list()
        pairs = p22 if shape == (2, 2) else p13
        audited = [compare_pair(a, b, shape[0], shape[1]) for a, b in pairs]
        port_checks = {}
        if shape == (2, 2):
            entry = port_audit_samples()["2x2:73/133"]
            ranks = [
                port_cut_rank_for_side_ports(r, 2, 2, entry["side_ports"])
                for r in (73, 133)
            ]
            port_checks["73/133"] = {
                "side_ports": entry["side_ports"],
                "ranks": ranks,
                "matches_lane4": ranks == entry["expected_ranks"],
            }
        else:
            entry = port_audit_samples()["1x3:5/20"]
            ranks = [
                port_cut_rank_for_side_ports(r, 1, 3, entry["side_ports"])
                for r in (5, 20)
            ]
            port_checks["5/20"] = {
                "side_ports": entry["side_ports"],
                "ranks": ranks,
                "matches_lane4": ranks == entry["expected_ranks"],
            }
        out[key] = {
            "n_rules": 256,
            "exact_spectrum_groups": len(groups),
            "exact_spectrum_collision_groups": sum(1 for g in groups if len(g) > 1),
            "exact_spectrum_pairs": pair_total,
            "rank_only_groups": len(sg["rank_groups"]),
            "rank_only_pairs": rank_pairs,
            "group_size_histogram": dict(Counter(len(g) for g in groups if len(g) > 1)),
            "spectra_table_sha256": sha256_json(
                {str(r): spectrum_key(s) for r, s in sg["specs"].items()}
            ),
            "party_local_perm_audit": local,
            "audited_pairs": audited,
            "port_audit_samples": port_checks,
            "three_tangle": (
                "not_applicable: 3-tangle is a 2x2x2 tripartite invariant; "
                f"this four-party tensor has dims {local['dims']}"
            ),
        }
    return out


if __name__ == "__main__":
    import json

    print(json.dumps(run(), indent=1, default=str))
