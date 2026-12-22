"""Exact primitives for Round-12 lane B4 (hierarchy-growth).

All arithmetic is exact integer / boolean / rational arithmetic; hashes are
SHA-256 over deterministic ASCII serializations.  No floating point, no
wall-clock or unordered-iteration dependence.

The lane consumes committed Stage-A/Round-11 data as data (file SHA-256 is
recorded in ``data/results.json``) and reuses the canonical species
representatives from lane A1 (``experiments.round12_closure_model``) as the
shared species namespace.  Every new object in this lane -- composition DAGs,
composite decomposition checks, window-state metrics, cap/equivalence
sensitivity and re-ID counterexamples -- is implemented here.

Conventions follow ``context.md`` / ``ROUND12_BRIEF.md``:

* ECA rule ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``.
* Ring cell ``i`` is bit ``i``; ``shift_s(w)[i] = w[(i - s) mod p]``.
* Background orbit and species representatives are those of lane A1:
  ``(rule, background orbit, q, d, canonical shape cycle, anchor-step cycle,
  minimal periodic window width, readout)``.
* A *composition provenance edge* is a first-discovery or decomposition
  relation ``participants -> product`` recorded inside a declared closure
  round; *hierarchical depth* is the length of a longest composition chain
  measured in composition layers (roots have depth 0).
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.round12_closure_model import (
    collision as cm_collision,
    core as cm_core,
    language as cm_language,
    reconcile as cm_reconcile,
)

LANE = "round12-hierarchy"
ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent

OWNED_SOURCE_FILES = [
    "experiments/round12_hierarchy/__init__.py",
    "experiments/round12_hierarchy/core.py",
    "experiments/round12_hierarchy/closure_rounds.py",
    "experiments/round12_hierarchy/analysis.py",
    "experiments/round12_hierarchy/run_all.py",
    "experiments/round12_hierarchy/notes.md",
    "experiments/round12_hierarchy/claims.tsv",
    "tests/test_round12_hierarchy.py",
]

INPUT_FILES = [
    "experiments/round12_closure_model/data/results.json",
    "experiments/round12_closure_model/manifest.json",
    "experiments/round12_bench/data/results.json",
    "experiments/round12_bench/manifest.json",
    "experiments/round11_collisions/data/results.json",
    "experiments/round11_rule110_catalog/data/results.json",
    "experiments/round11_conserved/data/results.json",
]


# ---------------------------------------------------------------------------
# Hashing and committed-data loading
# ---------------------------------------------------------------------------


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_json(obj) -> str:
    return sha256_text(canonical_json(obj))


def input_provenance() -> Dict:
    """SHA-256 and byte size of every committed input file read by this lane."""
    out: Dict[str, Dict] = {}
    for rel in INPUT_FILES:
        path = ROOT / rel
        if not path.exists():
            raise FileNotFoundError(f"required committed input missing: {rel}")
        out[rel] = {"sha256": sha256_file(path), "bytes": path.stat().st_size}
    return out


def load_committed_json(rel: str) -> Dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def lcm(a: int, b: int) -> int:
    return a * b // gcd(a, b)


# ---------------------------------------------------------------------------
# Species helpers
# ---------------------------------------------------------------------------


def background_sha(rep: Dict) -> str:
    return rep["background_orbit"]["canonical_sha256"]


def same_kinematics(S: Dict, T: Dict) -> bool:
    """Same rule, background orbit, temporal period, displacement and steps.

    Rule and background equality are required: without them a width-1 Rule-184
    particle pair would falsely ``decompose`` a width-2 Rule-54 particle that
    happens to share ``(q, d, steps, width)``.
    """
    return (
        int(S["rule"]) == int(T["rule"])
        and background_sha(S) == background_sha(T)
        and int(S["temporal_period_q"]) == int(T["temporal_period_q"])
        and int(S["displacement_d"]) == int(T["displacement_d"])
        and list(S["canonical_anchor_steps"]) == list(T["canonical_anchor_steps"])
    )


def defect_cells_by_phase(rep: Dict) -> List[int]:
    return [len(sh) for sh in rep["canonical_shape_cycle"]]


def refined_velocity(rep: Dict) -> str:
    return f"{Fraction(rep['displacement_d'], rep['temporal_period_q']).numerator}/" \
           f"{Fraction(rep['displacement_d'], rep['temporal_period_q']).denominator}"


# ---------------------------------------------------------------------------
# Composite detection: exact shifted-union decompositions
# ---------------------------------------------------------------------------


def exact_pair_decomposition(S: Dict, T: Dict, U: Dict) -> Optional[Dict]:
    """Exact shifted-union check of two strictly smaller same-kinematics species.

    Requires, for every phase ``r``, disjoint sets
    ``(T_r + off_t) & (U_r + off_u) == empty`` whose union equals ``S_r``,
    with one common integer offset pair for the whole cycle.
    """
    if not (same_kinematics(S, T) and same_kinematics(S, U)):
        return None
    width = int(S["minimal_window_width"])
    if int(T["minimal_window_width"]) >= width or int(U["minimal_window_width"]) >= width:
        return None
    q = int(S["temporal_period_q"])
    shapes = [set(int(o) for o in sh) for sh in S["canonical_shape_cycle"]]
    tshapes = [set(int(o) for o in sh) for sh in T["canonical_shape_cycle"]]
    ushapes = [set(int(o) for o in sh) for sh in U["canonical_shape_cycle"]]
    for off_t in range(width):
        for off_u in range(width):
            ok = True
            for r in range(q):
                ts = {o + off_t for o in tshapes[r]}
                us = {o + off_u for o in ushapes[r]}
                if ts & us or (ts | us) != shapes[r]:
                    ok = False
                    break
            if ok:
                return {
                    "component_a_width": int(T["minimal_window_width"]),
                    "component_b_width": int(U["minimal_window_width"]),
                    "offset_a": off_t,
                    "offset_b": off_u,
                }
    return None


def decomposable_scan(species: Dict[str, Dict]) -> Dict[str, Dict]:
    """Pairwise same-kinematics shifted-union decompositions (own code).

    Unlike lane A1's ``language.decomposable_species`` this scan also requires
    equal rule and background orbit, and does not apply a sum-of-widths
    prefilter.
    """
    removals: Dict[str, Dict] = {}
    ids = sorted(species)
    for sid in ids:
        S = species[sid]
        width = int(S["minimal_window_width"])
        comps = [
            tid
            for tid in ids
            if tid != sid
            and same_kinematics(S, species[tid])
            and int(species[tid]["minimal_window_width"]) < width
        ]
        witness: Optional[Dict] = None
        for i, tid in enumerate(comps):
            for uid in comps[i:]:
                w = exact_pair_decomposition(S, species[tid], species[uid])
                if w is not None:
                    witness = {
                        "component_a": tid,
                        "component_b": uid,
                        **w,
                    }
                    break
            if witness is not None:
                break
        if witness is not None:
            removals[sid] = witness
    return removals


def multi_component_decomposition(
    species: Dict[str, Dict],
    sid: str,
    max_components: int = 8,
    max_nodes: int = 20000,
) -> Dict:
    """Exact disjoint union of k >= 2 shifted smaller same-kinematics components.

    Catches clusters that are unions of more than two copies of a primitive
    component (e.g. Rule-54 width-26 movers as multiple width-2 solitons),
    which a pairwise-only scan misses.  Exact within declared search caps.
    """
    S = species[sid]
    q = int(S["temporal_period_q"])
    width = int(S["minimal_window_width"])
    target = tuple(frozenset(int(o) for o in sh) for sh in S["canonical_shape_cycle"])
    comps = [
        tid
        for tid in sorted(species)
        if tid != sid
        and same_kinematics(S, species[tid])
        and int(species[tid]["minimal_window_width"]) < width
    ]
    placements: List[Tuple[str, int, Tuple[frozenset, ...]]] = []
    for tid in comps:
        T = species[tid]
        base = tuple(frozenset(int(o) for o in sh) for sh in T["canonical_shape_cycle"])
        for off in range(width):
            shifted = tuple(frozenset(o + off for o in sh) for sh in base)
            if all(shifted[r] <= target[r] for r in range(q)):
                placements.append((tid, off, shifted))

    nodes = {"count": 0, "truncated": False}
    memo: Dict[str, Optional[List[Dict]]] = {}

    def remaining_key(rem: Tuple[frozenset, ...]) -> str:
        return canonical_json([sorted(s) for s in rem])

    def solve(
        rem: Tuple[frozenset, ...], depth: int, chosen: List[Dict]
    ) -> Optional[List[Dict]]:
        if all(not s for s in rem):
            return list(chosen) if len(chosen) >= 2 else None
        if depth >= max_components:
            return None
        key = remaining_key(rem)
        if key in memo:
            return memo[key]
        nodes["count"] += 1
        if nodes["count"] > max_nodes:
            nodes["truncated"] = True
            return None
        # Prefer larger components first to keep depth small and deterministic.
        order = sorted(
            placements,
            key=lambda p: (-int(species[p[0]]["minimal_window_width"]), p[0], p[1]),
        )
        for tid, off, shifted in order:
            if not all(shifted[r] <= rem[r] for r in range(q)):
                continue
            rem2 = tuple(rem[r] - shifted[r] for r in range(q))
            found = solve(rem2, depth + 1, chosen + [{"species": tid, "offset": off}])
            if found is not None:
                memo[key] = found
                return found
        memo[key] = None
        return None

    found = solve(target, 0, [])
    return {
        "decomposable": found is not None,
        "components": found or [],
        "component_count": len(found) if found else 0,
        "search_nodes": nodes["count"],
        "search_truncated": nodes["truncated"],
        "max_components": max_components,
        "max_nodes": max_nodes,
    }


# ---------------------------------------------------------------------------
# Exact window-word cycle state count
# ---------------------------------------------------------------------------


def window_word_cycle(rep: Dict) -> Dict:
    """Exact window-word state cycle under the declared anchor-normalized window.

    Window convention: at phase ``r`` the window is ``[a_r, a_r + w - 1]``
    where ``a_r`` is the species anchor (shape offset 0) and
    ``w = minimal_window_width``; the anchor advances by
    ``canonical_anchor_steps[r]`` each step and starts at residue 0 relative to
    the canonical background orbit.  The combined temporal period is
    ``q * p / gcd(p, (d - s*q) mod p)`` for pure-shift backgrounds and
    ``lcm(q, L)`` for block-shift backgrounds.  The returned word count and
    period match the committed Round-11 catalogue for all 12 catalogue species;
    the literal words differ from the catalogue only by the declared window
    anchor offset (window-anchor metadata is per-species placement, not part of
    the canonical species payload).
    """
    bg = rep["background_orbit"]
    p = int(bg["p"])
    L = int(bg["L"])
    words = list(bg["canonical_words"])
    pure = bool(bg["pure_shift"])
    s = bg.get("shift_s")
    q = int(rep["temporal_period_q"])
    d = int(rep["displacement_d"])
    steps = [int(x) for x in rep["canonical_anchor_steps"]]
    shapes = [set(int(o) for o in sh) for sh in rep["canonical_shape_cycle"]]
    w = int(rep["minimal_window_width"])
    if pure and s is not None:
        residue = (d - int(s) * q) % p
        combined = q * (p // gcd(p, residue))
    else:
        combined = lcm(q, L)
    seq: List[str] = []
    anchor = 0
    for t in range(2 * combined):
        r = t % q
        bgw = words[t % L]
        shape = shapes[r]
        chars = []
        for o in range(w):
            bit = int(bgw[(anchor + o) % p]) ^ (1 if o in shape else 0)
            chars.append("1" if bit else "0")
        seq.append("".join(chars))
        anchor = (anchor + steps[r]) % p
    period = combined
    for cand in range(1, combined + 1):
        if combined % cand == 0 and all(seq[i] == seq[i % cand] for i in range(2 * combined)):
            period = cand
            break
    cycle = seq[:period]
    return {
        "window_width": w,
        "window_word_period": period,
        "distinct_window_words": len(set(cycle)),
        "combined_temporal_period": combined,
        "window_words_sha256": sha256_json(cycle),
        "window_words_cycle": cycle,
    }


def species_metrics(rep: Dict, transducer: Optional[Dict] = None) -> Dict:
    """Exact growth metrics of one canonical species representative."""
    w = int(rep["minimal_window_width"])
    q = int(rep["temporal_period_q"])
    cells = defect_cells_by_phase(rep)
    ww = window_word_cycle(rep)
    out = {
        "rule": int(rep["rule"]),
        "temporal_period_q": q,
        "displacement_d": int(rep["displacement_d"]),
        "reduced_velocity": refined_velocity(rep),
        "minimal_window_width": w,
        "defect_span": w,
        "defect_cells_by_phase": cells,
        "defect_cells_min": min(cells),
        "defect_cells_max": max(cells),
        "defect_cells_total_over_cycle": sum(cells),
        "defect_cells_mean_numerator": sum(cells),
        "defect_cells_mean_denominator": q,
        "window_width": w,
        "window_word_states": ww["distinct_window_words"],
        "window_word_period": ww["window_word_period"],
        "combined_temporal_period": ww["combined_temporal_period"],
        "window_words_sha256": ww["window_words_sha256"],
        "full_window_state_space": str(q * (1 << w)),
    }
    if transducer is not None:
        out["boundary_transducer"] = transducer
    return out


# ---------------------------------------------------------------------------
# Provenance / composition DAG
# ---------------------------------------------------------------------------


def build_composition_dag(
    species_round: Dict[str, int],
    events: Sequence[Dict],
) -> Dict:
    """Certify a provenance/composition DAG across closure rounds.

    ``species_round`` maps species IDs to discovery round (roots = 0).
    Each event has ``event_id``, ``kind``, ``round``, ``participants`` and an
    optional ``product`` (species ID or symbolic token).  Event nodes are
    ``K:<event_id>``; edges are participant -> event -> product.  Species
    depth counts composition layers: roots have depth 0, a product has depth
    ``1 + max(parent depth)`` over all producer events.
    """
    nodes = set(species_round)
    edges: List[List[str]] = []
    species_parents: Dict[str, List[str]] = {sid: [] for sid in species_round}
    species_events: Dict[str, List[str]] = {sid: [] for sid in species_round}
    for ev in sorted(events, key=lambda e: e["event_id"]):
        enode = "K:" + ev["event_id"]
        nodes.add(enode)
        participants = sorted(set(str(p) for p in ev.get("participants", [])))
        if len(participants) != len(ev.get("participants", [])):
            raise ValueError(f"duplicate participant in event {ev['event_id']}")
        for p in participants:
            nodes.add(p)
            edges.append([p, enode])
        product = ev.get("product")
        if product is not None:
            nodes.add(str(product))
            edges.append([enode, str(product)])
            if str(product) in species_parents:
                species_parents[str(product)].extend(participants)
                species_events[str(product)].append(ev["event_id"])

    # Exact cycle check on the bipartite graph (Kahn).
    adjacency: Dict[str, List[str]] = {n: [] for n in nodes}
    indeg: Dict[str, int] = {n: 0 for n in nodes}
    for a, b in edges:
        adjacency[a].append(b)
        indeg[b] += 1
    queue = sorted(n for n in nodes if indeg[n] == 0)
    visited = 0
    while queue:
        node = queue.pop(0)
        visited += 1
        for nxt in sorted(adjacency[node]):
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
                queue.sort()
    acyclic = visited == len(nodes)

    # First-discovery parent sets and depths (deterministic iterative fixpoint).
    depth: Dict[str, int] = {sid: 0 for sid in species_round}
    parents_first: Dict[str, List[str]] = {}
    for sid in sorted(species_round):
        uniq = sorted(set(species_parents[sid]))
        if uniq:
            parents_first[sid] = uniq
    changed = True
    iterations = 0
    while changed:
        changed = False
        iterations += 1
        if iterations > len(species_round) + 2:
            raise RuntimeError("composition depth fixpoint failed (cycle)")
        for sid, pars in parents_first.items():
            d_new = 1 + max(depth[p] for p in pars)
            if d_new != depth[sid]:
                depth[sid] = d_new
                changed = True
    roots = sorted(sid for sid in species_round if sid not in parents_first)
    producers = sorted({str(ev["product"]) for ev in events if ev.get("product") is not None})
    leaves = sorted(sid for sid in species_round if sid not in producers)
    by_round: Dict[str, List[str]] = {}
    for sid, r in sorted(species_round.items(), key=lambda kv: (kv[1], kv[0])):
        by_round.setdefault(str(r), []).append(sid)
    edge_list = sorted(edges)
    return {
        "species_nodes": sorted(species_round),
        "species_node_count": len(species_round),
        "event_node_count": len([n for n in nodes if n.startswith("K:")]),
        "node_count": len(nodes),
        "edge_count": len(edge_list),
        "edges": edge_list,
        "acyclic": acyclic,
        "roots": roots,
        "root_count": len(roots),
        "leaves": leaves,
        "max_depth": max(depth.values()) if depth else 0,
        "depth_by_species": {sid: depth[sid] for sid in sorted(depth)},
        "species_by_round": by_round,
        "parents_first_discovery": parents_first,
        "species_discovery_round": {sid: int(r) for sid, r in sorted(species_round.items())},
        "dag_sha256": sha256_json(
            {"species_round": sorted(species_round.items()), "edges": edge_list, "acyclic": acyclic}
        ),
    }


# ---------------------------------------------------------------------------
# Equivalence sensitivity helpers
# ---------------------------------------------------------------------------


def coarse_classes(species: Dict[str, Dict], fields: Sequence[str]) -> Dict:
    groups: Dict[str, List[str]] = {}
    for sid in sorted(species):
        rep = species[sid]
        if fields == ("q", "d"):
            key = (int(rep["temporal_period_q"]), int(rep["displacement_d"]))
        elif fields == ("q", "d", "width"):
            key = (
                int(rep["temporal_period_q"]),
                int(rep["displacement_d"]),
                int(rep["minimal_window_width"]),
            )
        elif fields == ("q", "d", "width", "cells"):
            key = (
                int(rep["temporal_period_q"]),
                int(rep["displacement_d"]),
                int(rep["minimal_window_width"]),
                max(len(sh) for sh in rep["canonical_shape_cycle"]),
            )
        else:
            raise ValueError(f"unsupported coarse fields {fields}")
        groups.setdefault(canonical_json(key), []).append(sid)
    merged = {
        k: v for k, v in sorted(groups.items()) if len(v) > 1
    }
    return {
        "fields": list(fields),
        "species_count": len(species),
        "class_count": len(groups),
        "merged_class_count": len(merged),
        "species_collapsed": len(species) - len(groups),
        "merged_classes": merged,
    }


def reflected_rule(rule: int) -> int:
    return cm_core.reflected_rule(rule)


def canonical_id_under_reflection(rep: Dict) -> Dict:
    out = cm_core.canonicalize_species(
        rule=int(rep["rule"]),
        background=rep["background_orbit"],
        q=int(rep["temporal_period_q"]),
        d=int(rep["displacement_d"]),
        shapes=rep["canonical_shape_cycle"],
        steps=rep["canonical_anchor_steps"],
        allow_reflection=True,
    )
    return {"id": out["id"], "displacement_d": out["displacement_d"],
            "minimal_window_width": out["minimal_window_width"]}


def period_doubling_alias_id(rep: Dict) -> Dict:
    """Canonicalize a 2x temporally repeated presentation of the same cycle."""
    q = int(rep["temporal_period_q"])
    shapes = [list(sh) for sh in rep["canonical_shape_cycle"]] * 2
    steps = [int(x) for x in rep["canonical_anchor_steps"]] * 2
    d = 2 * int(rep["displacement_d"])
    out = cm_core.canonicalize_species(
        rule=int(rep["rule"]),
        background=rep["background_orbit"],
        q=2 * q,
        d=d,
        shapes=shapes,
        steps=steps,
        allow_reflection=bool(rep.get("reflection_symmetry_allowed", False)),
    )
    return {
        "presented_q": 2 * q,
        "presented_d": d,
        "canonical_id": out["id"],
        "canonical_q": out["temporal_period_q"],
        "canonical_d": out["displacement_d"],
        "same_as_canonical": out["id"] == rep.get("id", out["id"]),
    }


def phase_rotation_alias_id(rep: Dict) -> Dict:
    """Canonicalize a cyclic temporal rotation of the same shape/step cycle."""
    q = int(rep["temporal_period_q"])
    shapes = [list(sh) for sh in rep["canonical_shape_cycle"]]
    steps = [int(x) for x in rep["canonical_anchor_steps"]]
    r = 1 % q
    out = cm_core.canonicalize_species(
        rule=int(rep["rule"]),
        background=rep["background_orbit"],
        q=q,
        d=int(rep["displacement_d"]),
        shapes=shapes[r:] + shapes[:r],
        steps=steps[r:] + steps[:r],
        allow_reflection=bool(rep.get("reflection_symmetry_allowed", False)),
    )
    return {
        "rotated_by": r,
        "canonical_id": out["id"],
        "same_as_canonical": out["id"] == rep.get("id", out["id"]),
    }
