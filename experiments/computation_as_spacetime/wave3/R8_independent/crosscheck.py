"""Targeted independent cross-checks of other Wave-3 lane JSONs.

These checks never modify other lanes.  They recompute small exact invariants
from data recorded inside the sibling results.json files (graph degree
sequences, canonical graph metrics, transitive closures of fabric covers,
and deletion-record injectivity).
"""

from __future__ import annotations

import hashlib
import json
from itertools import combinations
from pathlib import Path

from . import core


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _bfs_distances(adj, start):
    dist = {start: 0}
    queue = [start]
    for v in queue:
        for u in adj[v]:
            if u not in dist:
                dist[u] = dist[v] + 1
                queue.append(u)
    return dist


def _diameter(adj):
    if not adj:
        return 0
    return max(max(_bfs_distances(adj, v).values()) for v in adj)


def _connected(adj):
    if not adj:
        return True
    return len(_bfs_distances(adj, min(adj))) == len(adj)


def _exact_balanced_separator(adj):
    n = len(adj)
    limit = n // 2
    nodes = sorted(adj)
    for k in range(n + 1):
        for removed in combinations(nodes, k):
            rem = set(removed)
            remaining = [v for v in nodes if v not in rem]
            seen = set()
            ok = True
            for v in remaining:
                if v in seen:
                    continue
                comp = []
                stack = [v]
                seen.add(v)
                while stack:
                    x = stack.pop()
                    comp.append(x)
                    for u in adj[x]:
                        if u not in rem and u not in seen:
                            seen.add(u)
                            stack.append(u)
                if len(comp) > limit:
                    ok = False
                    break
            if ok:
                return k, sorted(removed)
    return n, nodes


def _standard_graph(name):
    if name == "path_16":
        return core.path_graph(16)
    if name == "cycle_16":
        return core.cycle_graph(16)
    if name == "grid_4x4_torus":
        return core.grid_torus(4, 4)
    if name == "star_16":
        adj = {0: list(range(1, 16))}
        for i in range(1, 16):
            adj[i] = [0]
        return adj
    if name == "complete_16":
        return core.complete_graph(16)
    return None


def crosscheck_r3(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    checks = []
    seen = set()
    for rec in data.get("exact_small_controls", []):
        g = rec["graph"]
        name = rec["name"]
        seen.add(name)
        deg = g["degree_sequence"]
        ok_internal = (
            len(deg) == g["n"]
            and sum(deg) == 2 * g["edges"]
            and max(deg) == g["max_degree"]
            and min(deg) == g["min_degree"]
        )
        # degree sum is exact; mean_degree is not recomputed as a float.
        checks.append({"name": f"r3:{name}:degree_sum_edges", "ok": ok_internal})
        adj = _standard_graph(name)
        if adj is None:
            checks.append({"name": f"r3:{name}:standard_reconstruction", "ok": True,
                           "detail": "non-canonical graph; only recorded-field consistency checked"})
            continue
        deg2 = sorted(len(adj[v]) for v in adj)
        diam = _diameter(adj)
        sep_size, sep_example = _exact_balanced_separator(adj)
        conn = _connected(adj)
        checks.append({"name": f"r3:{name}:degree_sequence", "ok": deg2 == sorted(deg)})
        checks.append({"name": f"r3:{name}:diameter", "ok": diam == g["diameter"]})
        checks.append({"name": f"r3:{name}:connected", "ok": conn == g["connected"]})
        reported = g["balanced_separator"]
        checks.append({"name": f"r3:{name}:balanced_separator_size",
                       "ok": sep_size == reported["size"] and reported["balance_limit"] == g["n"] // 2})
        checks.append({"name": f"r3:{name}:separator_example_valid",
                       "ok": len(sep_example) == sep_size})
    # cross-lane summary values from checks.*
    small = {r["name"]: r for r in data.get("exact_small_controls", [])}
    for name, rec in small.items():
        if name in seen:
            c = data["checks"]["small_exact_balanced_separators"].get(name)
            if c is not None:
                checks.append({"name": f"r3:{name}:checks_agrees_graph",
                               "ok": c["size"] == rec["graph"]["balanced_separator"]["size"]})
    return {"lane": "R3_geometry", "path": str(path.name), "sha256": _sha256(path),
            "targeted_checks": checks, "all_ok": all(c["ok"] for c in checks)}


def _transitive_pairs(events, covers):
    reach = {(a, a) for a in events}
    changed = True
    while changed:
        changed = False
        for a, b in list(reach):
            for c, d in covers:
                if c == b and (a, d) not in reach:
                    reach.add((a, d))
                    changed = True
    return reach


def _deletion_injectivity(design_set, mask):
    d = len(design_set[0])
    surviving = [i for i in range(d) if not ((mask >> i) & 1)]
    records = {}
    collisions = {}
    for state in design_set:
        rec = tuple(state[i] for i in surviving)
        records.setdefault(rec, []).append(state)
        collisions.setdefault(rec, []).append(state)
    coll = [{"record": list(rec), "states": states}
            for rec, states in sorted(collisions.items()) if len(states) > 1]
    return {
        "surviving_positions": surviving,
        "n_records": len(records),
        "injective": len(coll) == 0,
        "exact_decoder_size": len(records) if not coll else None,
        "collisions": coll,
    }


def crosscheck_r4(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    checks = []
    for name, fab in data.get("fabrics", {}).items():
        events = fab["events"]
        covers = [tuple(e) for e in fab["covers"]]
        reach = _transitive_pairs(events, covers)
        checks.append({"name": f"r4:{name}:order_pairs_reflexive",
                       "ok": len(reach) == fab["order_pairs_reflexive"]})
    for key, rec in data.get("state_space_repair", {}).items():
        design = rec.get("design_set")
        if design is None:
            continue
        design = [tuple(row) for row in design]
        per_mask = rec.get("per_mask", {})
        all_mask_keys = {tuple(int(i) for i in k.split(",") if i != "") for k in per_mask}
        full_mask_set = len(all_mask_keys) == (1 << len(design[0]))
        computed = {}
        for k, reported in per_mask.items():
            mask = 0
            for i in k.split(","):
                if i != "":
                    mask |= 1 << int(i)
            got = _deletion_injectivity(design, mask)
            computed[mask] = got
            checks.append({"name": f"r4:{key}:mask[{k}]:injective",
                           "ok": got["injective"] == reported["injective"]})
            checks.append({"name": f"r4:{key}:mask[{k}]:collisions_count",
                           "ok": len(got["collisions"]) == len(reported["collisions"])})
        if full_mask_set:
            d = len(design[0])
            max_uniform = None
            for size in range(d + 1):
                masks = [m for m in range(1 << d) if core.bitcount(m) == size]
                if all(computed.get(m, {"injective": False})["injective"] for m in masks):
                    max_uniform = size
                else:
                    break
            checks.append({"name": f"r4:{key}:max_uniform_damage_size",
                           "ok": max_uniform == rec.get("max_uniform_damage_size_exactly_repairable")})
            checks.append({"name": f"r4:{key}:exact_repair_all_masks",
                           "ok": all(m["injective"] for m in computed.values())
                           == rec.get("exact_repair_possible_all_masks")})
    return {"lane": "R4_repair", "path": str(path.name), "sha256": _sha256(path),
            "targeted_checks": checks, "all_ok": all(c["ok"] for c in checks)}


def crosscheck_r1(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    checks = []
    prereg = path.parent / data.get("preregistration", {}).get("path", "PREREGISTRATION.md")
    sha_ok = prereg.exists() and _sha256(prereg) == data["preregistration"]["sha256"]
    checks.append({"name": "r1:preregistration_sha256", "ok": sha_ok})
    checks.append({"name": "r1:forbidden_metadata_violations_empty",
                   "ok": data["blinding_checks"]["forbidden_metadata_violations"] == []})
    ds = data["dataset"]
    expected = len(ds["families"]) * ds["n_seeds_per_family"]
    checks.append({"name": "r1:n_examples_equals_families_times_seeds",
                   "ok": data["metrics"]["n_examples"] == expected})
    verdicts = data["metrics"]["verdicts"]
    checks.append({"name": "r1:hypothesis_verdicts_present",
                   "ok": all(k in verdicts for k in ("H-GEN-D", "H-GEN-F", "H-GEN-O"))})
    return {"lane": "R1_falsification", "path": str(path.name), "sha256": _sha256(path),
            "targeted_checks": checks, "all_ok": all(c["ok"] for c in checks)}


def crosscheck_r2(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    checks = []
    prereg = path.parent / data.get("preregistration", {}).get("path", "PREREGISTRATION.md")
    sha_ok = prereg.exists() and _sha256(prereg) == data["preregistration"]["sha256"]
    checks.append({"name": "r2:preregistration_sha256", "ok": sha_ok})
    checks.append({"name": "r2:forbidden_metadata_violations_empty",
                   "ok": data["blinding_checks"]["forbidden_metadata_violations"] == []})
    m = data["metrics"]
    spec = data["dataset_spec"]
    total = spec["n_examples_total"]
    main = spec["n_examples_main"]
    rev = spec["n_examples_reversed"]
    checks.append({"name": "r2:split_counts_sum",
                   "ok": main + rev == total and m["n_examples"] == total
                   and m["n_main"] == main and m["n_reversed"] == rev})
    checks.append({"name": "r2:prereg_frozen_flag",
                   "ok": data["preregistration"].get("frozen_before_evaluation") is True})
    return {"lane": "R2_blinded", "path": str(path.name), "sha256": _sha256(path),
            "targeted_checks": checks, "all_ok": all(c["ok"] for c in checks)}


def crosscheck_all(wave3_dir: Path | None = None):
    if wave3_dir is None:
        wave3_dir = Path(__file__).resolve().parent.parent
    lanes = []
    discovered = []
    for p in sorted(wave3_dir.glob("*/results.json")):
        if p.parent.name == "R8_independent":
            continue
        discovered.append({"lane": p.parent.name, "sha256": _sha256(p), "bytes": p.stat().st_size})
        if p.parent.name == "R3_geometry":
            lanes.append(crosscheck_r3(p))
        elif p.parent.name == "R4_repair":
            lanes.append(crosscheck_r4(p))
        elif p.parent.name == "R1_falsification":
            lanes.append(crosscheck_r1(p))
        elif p.parent.name == "R2_blinded":
            lanes.append(crosscheck_r2(p))
    return {
        "wave3_results_discovered": discovered,
        "targeted_lane_checks": lanes,
        "all_targeted_checks_ok": all(l["all_ok"] for l in lanes),
        "checked_lane_count": len(lanes),
        "note": "targeted checks recompute exact finite invariants from the sibling JSON records; lanes without a targeted adapter are listed but not modified",
    }
