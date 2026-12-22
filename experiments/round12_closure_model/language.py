"""Integer rational language state, update operator Phi, and closure modalities.

Lane A1 ``round12-closure-model``.  A language state is

    L = (rule, background(s), species set S, reaction table R, conservation
         basis C, caps, provenance DAG)

with every species a canonical representative from ``core.py``.  Reaction
table keys are indexed by ``(species pair, alignment phase/anchor,
separation scale, horizon)`` plus explicitly declared 3-body probes.  One
application of ``Phi`` is synchronous: declared collision keys are generated
from the species set at the start of the application, every key is evaluated
exactly, new persistent products (with certificates) are added to ``S``,
deduplication/minimisation runs, the conservation nullspace is recomputed from
the resolved reaction subtable, and provenance discovery edges are recorded.
Reaction rows involving newly added species enter the declared collision
domain at the next application (``iterate_closure`` performs repeated
applications to a fixed point or declared round cap).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from . import core

RESOLVED_KINDS = (
    "annihilation",
    "resolved_known",
    "non_colliding",
    "emergent_resolved",
)
FAIL_KINDS = ("unresolved", "foreign")
ALL_OUTCOME_KINDS = RESOLVED_KINDS + FAIL_KINDS

DEFAULT_CAPS = {
    "pair_domain": "all_ordered",
    "separation_scales": [0],
    "horizon": 20,
    "max_keys": 10000,
    "q_max": 16,
    "width_max": 32,
    "arity3_probes": [],
}


def _norm_alignment(align: Dict) -> Dict:
    return {
        "phase": int(align["phase"]),
        "anchor_residue": int(align["anchor_residue"]),
    }


def _alignment_sort_key(align: Dict) -> Tuple[int, int]:
    return (int(align["phase"]), int(align["anchor_residue"]))


def make_pair_key(
    left_species: str,
    right_species: str,
    left_phase: int,
    left_anchor_residue: int,
    right_phase: int,
    right_anchor_residue: int,
    separation_scale: int,
    horizon: int,
) -> Dict:
    """Canonical reaction key for a declared ordered species pair."""
    return {
        "arity": 2,
        "species_pair": [str(left_species), str(right_species)],
        "alignment": {
            "left": {
                "phase": int(left_phase),
                "anchor_residue": int(left_anchor_residue),
            },
            "right": {
                "phase": int(right_phase),
                "anchor_residue": int(right_anchor_residue),
            },
        },
        "separation_scale": int(separation_scale),
        "horizon": int(horizon),
    }


def normalize_reaction_key(key: Dict) -> Dict:
    """Return a canonical copy of a reaction key (arity 2 or declared arity 3)."""
    arity = int(key.get("arity", 2))
    if arity == 2:
        al = key["alignment"]
        pair = key["species_pair"]
        return make_pair_key(
            pair[0],
            pair[1],
            al["left"]["phase"],
            al["left"]["anchor_residue"],
            al["right"]["phase"],
            al["right"]["anchor_residue"],
            key["separation_scale"],
            key["horizon"],
        )
    if arity == 3:
        alignment = key.get("alignment", [])
        return {
            "arity": 3,
            "species": [str(s) for s in key["species"]],
            "alignment": [_norm_alignment(a) for a in alignment],
            "separation_scale": int(key.get("separation_scale", 0)),
            "horizon": int(key["horizon"]),
        }
    raise ValueError(f"unsupported reaction arity {arity}")


def reaction_key_string(key: Dict) -> str:
    return core.canonical_json(normalize_reaction_key(key))


def reaction_key_token(key: Dict) -> str:
    """Compact deterministic token for provenance edges."""
    key = normalize_reaction_key(key)
    if key["arity"] == 2:
        al = key["alignment"]
        return (
            f"{key['species_pair'][0]}+{key['species_pair'][1]}"
            f"|L{al['left']['phase']}/{al['left']['anchor_residue']}"
            f"|R{al['right']['phase']}/{al['right']['anchor_residue']}"
            f"|s{key['separation_scale']}|T{key['horizon']}"
        )
    return (
        "+".join(key["species"])
        + "|arity3|s"
        + str(key["separation_scale"])
        + "|T"
        + str(key["horizon"])
    )


def key_participants(key: Dict) -> List[str]:
    key = normalize_reaction_key(key)
    return list(key["species_pair"]) if key["arity"] == 2 else list(key["species"])


@dataclass
class LanguageState:
    rule: int
    backgrounds: List[Dict] = field(default_factory=list)
    species: Dict[str, Dict] = field(default_factory=dict)
    alignments: Dict[str, List[Dict]] = field(default_factory=dict)
    reaction_table: Dict[str, Dict] = field(default_factory=dict)
    conservation_basis: Dict = field(default_factory=dict)
    caps: Dict = field(default_factory=dict)
    provenance: Dict = field(default_factory=dict)

    def copy(self) -> "LanguageState":
        return LanguageState(
            rule=self.rule,
            backgrounds=[dict(bg) for bg in self.backgrounds],
            species={sid: dict(rep) for sid, rep in self.species.items()},
            alignments={
                sid: [dict(a) for a in aligns]
                for sid, aligns in self.alignments.items()
            },
            reaction_table={
                k: json.loads(json.dumps(v)) for k, v in self.reaction_table.items()
            },
            conservation_basis=json.loads(json.dumps(self.conservation_basis)),
            caps=json.loads(json.dumps(self.caps)),
            provenance=json.loads(json.dumps(self.provenance)),
        )


# ---------------------------------------------------------------------------
# Declared collision domain
# ---------------------------------------------------------------------------


def _resolve_velocity(rep: Dict) -> Fraction:
    return Fraction(rep["displacement_d"], rep["temporal_period_q"])


def declared_collision_keys(state: LanguageState, caps: Dict) -> List[Dict]:
    """Generate every declared reaction key within caps, deterministically sorted."""
    caps = caps or state.caps
    policy = caps.get("pair_domain", "all_ordered")
    scales = [int(s) for s in caps.get("separation_scales", [0])]
    horizon = int(caps["horizon"])
    ids = sorted(state.species)
    keys: List[Dict] = []

    if policy == "declared_table_keys":
        keys = [entry["key"] for entry in state.reaction_table.values()]
    elif policy == "all_ordered":
        pairs = [(a, b) for a in ids for b in ids]
    elif policy == "approaching_only":
        pairs = []
        for a in ids:
            va = _resolve_velocity(state.species[a])
            for b in ids:
                vb = _resolve_velocity(state.species[b])
                if va > vb:
                    pairs.append((a, b))
    else:
        raise ValueError(f"unknown pair_domain policy {policy!r}")

    if policy != "declared_table_keys":
        for a, b in pairs:
            aligns_a = sorted(
                state.alignments.get(a, [{"phase": 0, "anchor_residue": 0}]),
                key=_alignment_sort_key,
            )
            aligns_b = sorted(
                state.alignments.get(b, [{"phase": 0, "anchor_residue": 0}]),
                key=_alignment_sort_key,
            )
            for aa in aligns_a:
                for ab in aligns_b:
                    for scale in scales:
                        keys.append(
                            make_pair_key(
                                a,
                                b,
                                aa["phase"],
                                aa["anchor_residue"],
                                ab["phase"],
                                ab["anchor_residue"],
                                scale,
                                horizon,
                            )
                        )
        for probe in caps.get("arity3_probes", []):
            keys.append(normalize_reaction_key(probe))

    # Deduplicate and sort deterministically.
    unique: Dict[str, Dict] = {}
    for key in keys:
        nkey = normalize_reaction_key(key)
        unique[reaction_key_string(nkey)] = nkey
    ordered = [unique[k] for k in sorted(unique)]
    max_keys = caps.get("max_keys")
    if max_keys is not None and len(ordered) > int(max_keys):
        raise ValueError(
            f"declared collision domain size {len(ordered)} exceeds max_keys={max_keys}"
        )
    return ordered


# ---------------------------------------------------------------------------
# Exact rational conservation nullspace
# ---------------------------------------------------------------------------


def _rational_nullspace(rows: Sequence[Sequence[Fraction]], n_vars: int) -> Dict:
    """Exact RREF nullspace of ``A x = 0`` over Q."""
    mat = [[Fraction(x) for x in row] for row in rows]
    for row in mat:
        if len(row) != n_vars:
            raise ValueError("row width must equal n_vars")
    n_rows = len(mat)
    pivot_cols: List[int] = []
    r = 0
    for c in range(n_vars):
        piv = None
        for i in range(r, n_rows):
            if mat[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        mat[r], mat[piv] = mat[piv], mat[r]
        pv = mat[r][c]
        mat[r] = [x / pv for x in mat[r]]
        for i in range(n_rows):
            if i != r and mat[i][c] != 0:
                factor = mat[i][c]
                mat[i] = [
                    a - factor * b for a, b in zip(mat[i], mat[r])
                ]
        pivot_cols.append(c)
        r += 1
    free_cols = [c for c in range(n_vars) if c not in pivot_cols]
    basis: List[List[Fraction]] = []
    for f in free_cols:
        vec = [Fraction(0) for _ in range(n_vars)]
        vec[f] = Fraction(1)
        for i, pcol in enumerate(pivot_cols):
            vec[pcol] = -mat[i][f]
        basis.append(vec)
    # Verify every original row annihilates every basis vector.
    checks = 0
    failures = 0
    for row in rows:
        for vec in basis:
            checks += 1
            if sum(Fraction(a) * b for a, b in zip(row, vec)) != 0:
                failures += 1
    def fmt(fr: Fraction) -> str:
        return f"{fr.numerator}/{fr.denominator}"

    return {
        "rank": len(pivot_cols),
        "nullity": len(free_cols),
        "pivot_variables": list(pivot_cols),
        "free_variables": list(free_cols),
        "basis_vectors": [[fmt(x) for x in vec] for vec in basis],
        "verification": {"checks": checks, "failures": failures},
    }


def compute_conservation_basis(
    reaction_table: Dict[str, Dict],
    species_ids: Sequence[str],
    caps: Optional[Dict] = None,
) -> Dict:
    """Exact rational nullspace of resolved reaction count equations.

    Equations are ``count_out - count_in = 0`` for every resolved entry whose
    outgoing species are all in ``species_ids``.  Unresolved, foreign and
    uncatalogued rows are excluded and counted separately.  No physical
    conservation claim is made beyond the declared reaction table.
    """
    ids = sorted(species_ids)
    idx = {sid: i for i, sid in enumerate(ids)}
    rows: List[List[Fraction]] = []
    excluded_unresolved = 0
    excluded_foreign = 0
    excluded_uncatalogued = 0
    for key_str in sorted(reaction_table):
        entry = reaction_table[key_str]
        kind = entry["outcome_kind"]
        if kind == "unresolved":
            excluded_unresolved += 1
            continue
        if kind in ("foreign",):
            excluded_foreign += 1
            continue
        if kind not in RESOLVED_KINDS:
            raise ValueError(f"unknown outcome_kind {kind!r}")
        outgoing = list(entry.get("outgoing_species", []))
        incoming = list(entry.get("incoming", []))
        if any(sid not in idx for sid in outgoing) or any(
            sid not in idx for sid in incoming
        ):
            excluded_uncatalogued += 1
            continue
        vec = [Fraction(0) for _ in ids]
        for sid in incoming:
            vec[idx[sid]] -= 1
        for sid in outgoing:
            vec[idx[sid]] += 1
        rows.append(vec)

    ns = _rational_nullspace(rows, len(ids))
    integral = all(
        x.endswith("/1") for vec in ns["basis_vectors"] for x in vec
    )
    out = {
        "field": "Q_exact_rational",
        "variables": ids,
        "equations": len(rows),
        "rank": ns["rank"],
        "nullity": ns["nullity"],
        "pivot_variables": ns["pivot_variables"],
        "free_variables": ns["free_variables"],
        "basis_vectors": ns["basis_vectors"],
        "basis_integral": integral,
        "verification": ns["verification"],
        "excluded": {
            "unresolved": excluded_unresolved,
            "foreign": excluded_foreign,
            "uncatalogued": excluded_uncatalogued,
        },
        "scope": "proved relative to the declared resolved reaction subtable only; excluded rows are not tested",
    }
    if integral:
        out["basis_vectors_integer"] = [
            [int(x.split("/")[0]) for x in vec] for vec in ns["basis_vectors"]
        ]
    if caps is not None:
        out["caps_sha256"] = core.sha256_json(caps)
    return out


# ---------------------------------------------------------------------------
# Deduplication / optional minimization
# ---------------------------------------------------------------------------


def decomposable_species(species: Dict[str, Dict]) -> Dict[str, Dict]:
    """Find species that are exact shifted unions of smaller same-kinematics species."""
    removals: Dict[str, Dict] = {}
    ids = sorted(species)
    for sid in ids:
        S = species[sid]
        q = S["temporal_period_q"]
        d = S["displacement_d"]
        steps = S["canonical_anchor_steps"]
        shapes = S["canonical_shape_cycle"]
        width = S["minimal_window_width"]
        witness = None
        for tid in ids:
            T = species[tid]
            if (
                T["temporal_period_q"] != q
                or T["displacement_d"] != d
                or T["canonical_anchor_steps"] != steps
                or T["minimal_window_width"] >= width
            ):
                continue
            for uid in ids:
                U = species[uid]
                if (
                    U["temporal_period_q"] != q
                    or U["displacement_d"] != d
                    or U["canonical_anchor_steps"] != steps
                    or T["minimal_window_width"] + U["minimal_window_width"] > width + 1
                ):
                    continue
                for off_t in range(width):
                    for off_u in range(width):
                        ok = True
                        for r in range(q):
                            ts = {o + off_t for o in T["canonical_shape_cycle"][r]}
                            us = {o + off_u for o in U["canonical_shape_cycle"][r]}
                            ss = set(shapes[r])
                            if ts & us or (ts | us) != ss:
                                ok = False
                                break
                        if ok:
                            witness = {
                                "component_a": tid,
                                "component_b": uid,
                                "offset_a": off_t,
                                "offset_b": off_u,
                            }
                            break
                    if witness:
                        break
                if witness:
                    break
            if witness:
                break
        if witness is not None:
            removals[sid] = witness
    return removals


def minimize_species_set(species: Dict[str, Dict]) -> Tuple[Dict[str, Dict], Dict[str, Dict]]:
    """Iteratively remove decomposable composites (declared optional minimization)."""
    kept = dict(species)
    removed: Dict[str, Dict] = {}
    while True:
        rem = decomposable_species(kept)
        if not rem:
            break
        removed.update(rem)
        for sid in rem:
            kept.pop(sid, None)
    return kept, removed


# ---------------------------------------------------------------------------
# Provenance DAG
# ---------------------------------------------------------------------------


def build_provenance_dag(discovery_edges: Sequence[Dict]) -> Dict:
    """First-discovery provenance DAG: species -> collision key -> product species."""
    nodes = set()
    edges = []
    for edge in sorted(
        discovery_edges,
        key=lambda e: (e["producer_token"], e["product_species"]),
    ):
        ktok = "K:" + edge["producer_token"]
        pid = edge["product_species"]
        nodes.add(ktok)
        nodes.add(pid)
        for participant in edge.get("participants", []):
            nodes.add(participant)
            edges.append([participant, ktok])
        edges.append([ktok, pid])
    # Acyclic check (Kahn topological order).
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
    return {
        "nodes": sorted(nodes),
        "node_count": len(nodes),
        "edges": edges,
        "edge_count": len(edges),
        "acyclic": acyclic,
        "dag_sha256": core.sha256_json(
            {"nodes": sorted(nodes), "edges": edges, "acyclic": acyclic}
        ),
    }


# ---------------------------------------------------------------------------
# Phi update operator
# ---------------------------------------------------------------------------


def _canonicalize_outcome_rep(rep: Dict, state: LanguageState) -> Dict:
    if "canonical_shape_cycle" in rep and "temporal_period_q" in rep:
        return core.recanonicalize_species(rep)
    raise ValueError(
        "evaluator emergent rep must be a canonical species record; "
        "got keys " + ",".join(sorted(rep))
    )


def phi(
    state: LanguageState,
    evaluator: Callable[[LanguageState, Dict, Dict], Dict],
    caps: Optional[Dict] = None,
    retain_products: bool = True,
    minimize: bool = False,
) -> LanguageState:
    """One synchronous application of the closure update operator ``Phi``."""
    caps = dict(state.caps if caps is None else caps)

    # 1. Canonicalize existing species and alignments (deduplicate by canonical ID).
    canon_species: Dict[str, Dict] = {}
    id_remap: Dict[str, str] = {}
    for sid in sorted(state.species):
        rep = core.recanonicalize_species(state.species[sid])
        canon_species[rep["id"]] = rep
        id_remap[sid] = rep["id"]
    alignments: Dict[str, List[Dict]] = {}
    for sid, aligns in state.alignments.items():
        nid = id_remap.get(sid, sid)
        merged = {
            (int(a["phase"]), int(a["anchor_residue"]))
            for a in list(alignments.get(nid, [])) + list(aligns)
        }
        alignments[nid] = [
            {"phase": ph, "anchor_residue": ar} for ph, ar in sorted(merged)
        ]

    # Remap provenance to canonical IDs.
    old_edges = []
    for e in state.provenance.get("discovery_edges", []):
        prod = e["product_species"]
        old_edges.append(
            {
                "producer_token": e["producer_token"],
                "producer_key": e.get("producer_key"),
                "participants": [
                    id_remap.get(p, p) for p in e.get("participants", [])
                ],
                "product_species": id_remap.get(prod, prod),
                "certificate": e.get("certificate"),
                "outcome_kind": e.get("outcome_kind", "emergent_resolved"),
            }
        )
    old_origins = {
        id_remap.get(sid, sid): origin
        for sid, origin in state.provenance.get("species_origins", {}).items()
    }
    bg_map = {
        bg["canonical_sha256"]: {
            "rule": int(bg["rule"]),
            "p": int(bg["p"]),
            "L": int(bg["L"]),
            "canonical_words": list(bg["canonical_words"]),
            "pure_shift": bool(bg["pure_shift"]),
            "shift_s": bg.get("shift_s"),
            "canonical_sha256": bg["canonical_sha256"],
        }
        for bg in state.backgrounds
    }
    for rep in canon_species.values():
        sha = rep["background_orbit"]["canonical_sha256"]
        if sha not in bg_map:
            bg_map[sha] = {
                "rule": int(rep["background_orbit"]["rule"]),
                "p": int(rep["background_orbit"]["p"]),
                "L": int(rep["background_orbit"]["L"]),
                "canonical_words": list(rep["background_orbit"]["canonical_words"]),
                "pure_shift": bool(rep["background_orbit"]["pure_shift"]),
                "shift_s": rep["background_orbit"].get("shift_s"),
                "canonical_sha256": sha,
            }
    bg_map = {sha: bg_map[sha] for sha in sorted(bg_map)}

    pre_state = LanguageState(
        rule=int(state.rule),
        backgrounds=[bg_map[s] for s in sorted(bg_map)],
        species=canon_species,
        alignments=alignments,
        reaction_table=(
            state.reaction_table
            if caps.get("pair_domain") == "declared_table_keys"
            else {}
        ),
        conservation_basis={},
        caps=caps,
        provenance={},
    )

    # 2. Evaluate every declared key on the pre-round species set.
    keys = declared_collision_keys(pre_state, caps)
    new_species: Dict[str, Dict] = {}
    new_alignments: Dict[str, List[Dict]] = {}
    reaction_table: Dict[str, Dict] = {}
    edges_by_token: Dict[Tuple[str, str], Dict] = {}
    for e in old_edges:
        edges_by_token[(e["producer_token"], e["product_species"])] = e
    origins = dict(old_origins)

    for key in keys:
        kstr = reaction_key_string(key)
        raw = evaluator(pre_state, key, caps)
        kind = raw.get("outcome_kind")
        if kind not in ALL_OUTCOME_KINDS:
            raise ValueError(f"unknown outcome_kind {kind!r} for key {kstr}")
        incoming = key_participants(key)
        outgoing_known = sorted(str(s) for s in raw.get("outgoing_known", []))
        emergent_rep_raw = raw.get("emergent")
        certificate = raw.get("certificate")
        escape = raw.get("escape_witness")
        emergent_id: Optional[str] = None
        emergent_rep: Optional[Dict] = None
        emergent_kind: Optional[str] = None

        if kind == "emergent_resolved":
            if emergent_rep_raw is None:
                raise ValueError("emergent_resolved outcome requires emergent species rep")
            emergent_rep = _canonicalize_outcome_rep(emergent_rep_raw, state)
            emergent_id = emergent_rep["id"]
            q_prod = emergent_rep["temporal_period_q"]
            w_prod = emergent_rep["minimal_window_width"]
            q_cap = caps.get("q_max")
            w_cap = caps.get("width_max")
            exceeds = (q_cap is not None and q_prod > int(q_cap)) or (
                w_cap is not None and w_prod > int(w_cap)
            )
            if exceeds:
                kind = "foreign"
                escape = {
                    "type": "persistent_product_exceeds_declared_caps",
                    "emergent_id": emergent_id,
                    "q": q_prod,
                    "d": emergent_rep["displacement_d"],
                    "width": w_prod,
                    "q_cap": q_cap,
                    "width_cap": w_cap,
                    "producer_key": reaction_key_token(key),
                }
                emergent_kind = "foreign"
            else:
                if emergent_id in canon_species:
                    emergent_kind = "known"
                else:
                    emergent_kind = "new"
                    if emergent_id not in new_species:
                        new_species[emergent_id] = emergent_rep
                        raw_aligns = raw.get("alignments") or raw.get(
                            "emergent_alignments"
                        )
                        if raw_aligns:
                            new_alignments[emergent_id] = sorted(
                                [_norm_alignment(a) for a in raw_aligns],
                                key=_alignment_sort_key,
                            )
                        if emergent_id not in origins:
                            origins[emergent_id] = {
                                "kind": "discovered",
                                "producer_token": reaction_key_token(key),
                            }
                    token = reaction_key_token(key)
                    edge = {
                        "producer_token": token,
                        "producer_key": normalize_reaction_key(key),
                        "participants": sorted(set(incoming)),
                        "product_species": emergent_id,
                        "certificate": certificate,
                        "outcome_kind": "emergent_resolved",
                    }
                    edges_by_token[(token, emergent_id)] = edge

        if kind == "foreign" and escape is None:
            escape = {"type": "foreign_outcome", "producer_key": reaction_key_token(key)}

        outgoing_species = sorted(
            set(outgoing_known)
            | (
                {emergent_id}
                if kind == "emergent_resolved" and emergent_id is not None
                else set()
            )
        )
        entry = {
            "key": normalize_reaction_key(key),
            "arity": int(key.get("arity", 2)),
            "outcome_kind": kind,
            "outcome_subkind": emergent_kind,
            "incoming": incoming,
            "outgoing_known": outgoing_known,
            "emergent_id": emergent_id,
            "outgoing_species": outgoing_species,
            "residual": raw.get("residual", {}),
            "certificate": certificate,
            "escape_witness": escape,
        }
        reaction_table[kstr] = entry

    # 3. Assemble species set, optional minimization, conservation nullspace.
    final_species = dict(canon_species)
    final_species.update(new_species)
    final_alignments: Dict[str, List[Dict]] = {}
    for sid in sorted(set(alignments) | set(new_alignments)):
        merged = {
            (int(a["phase"]), int(a["anchor_residue"]))
            for a in list(alignments.get(sid, []))
            + list(new_alignments.get(sid, []))
        }
        if merged:
            final_alignments[sid] = [
                {"phase": ph, "anchor_residue": ar} for ph, ar in sorted(merged)
            ]
    minimization_removed: Dict[str, Dict] = {}
    if minimize:
        final_species, minimization_removed = minimize_species_set(final_species)
        for sid in minimization_removed:
            final_alignments.pop(sid, None)

    conservation = compute_conservation_basis(
        reaction_table, sorted(final_species), caps=caps
    )
    discovery_edges = [edges_by_token[k] for k in sorted(edges_by_token)]
    dag = build_provenance_dag(discovery_edges)
    provenance = {
        "species_origins": {sid: origins[sid] for sid in sorted(origins)},
        "discovery_edges": discovery_edges,
        "minimization_removed": minimization_removed,
        "dag": dag,
    }
    return LanguageState(
        rule=int(state.rule),
        backgrounds=[bg_map[s] for s in sorted(bg_map)],
        species={sid: final_species[sid] for sid in sorted(final_species)},
        alignments={sid: final_alignments[sid] for sid in sorted(final_alignments)},
        reaction_table={k: reaction_table[k] for k in sorted(reaction_table)},
        conservation_basis=conservation,
        caps=caps,
        provenance=provenance,
    )


# ---------------------------------------------------------------------------
# State serialization, projection equality, and closure modalities
# ---------------------------------------------------------------------------


def _outcome_projection(entry: Dict, include_subkind: bool = True) -> Dict:
    out = {
        "outcome_kind": entry["outcome_kind"],
        "incoming": list(entry.get("incoming", [])),
        "outgoing_known": list(entry.get("outgoing_known", [])),
        "emergent_id": entry.get("emergent_id"),
        "outgoing_species": list(entry.get("outgoing_species", [])),
        "residual": entry.get("residual", {}),
        "escape_witness": entry.get("escape_witness"),
    }
    if include_subkind:
        out["outcome_subkind"] = entry.get("outcome_subkind")
    return out


def state_to_dict(state: LanguageState, include_provenance: bool = True) -> Dict:
    out = {
        "rule": int(state.rule),
        "backgrounds": [
            {
                "p": bg["p"],
                "L": bg["L"],
                "canonical_words": list(bg["canonical_words"]),
                "pure_shift": bg["pure_shift"],
                "shift_s": bg.get("shift_s"),
                "canonical_sha256": bg["canonical_sha256"],
            }
            for bg in sorted(state.backgrounds, key=lambda b: b["canonical_sha256"])
        ],
        "species": {
            sid: {
                "canonical_sha256": core.species_sha256(state.species[sid]),
                "rep": core.species_canonical_payload(state.species[sid]),
            }
            for sid in sorted(state.species)
        },
        "alignments": {
            sid: sorted(
                [_norm_alignment(a) for a in aligns], key=_alignment_sort_key
            )
            for sid, aligns in sorted(state.alignments.items())
        },
        "reaction_table": {
            k: _outcome_projection(state.reaction_table[k]) for k in sorted(state.reaction_table)
        },
        "conservation_basis": state.conservation_basis,
        "caps": state.caps,
    }
    if include_provenance:
        out["provenance"] = {
            "species_origins": state.provenance.get("species_origins", {}),
            "discovery_edges": state.provenance.get("discovery_edges", []),
            "minimization_removed": state.provenance.get("minimization_removed", {}),
            "dag": state.provenance.get("dag", {}),
        }
    return out


def state_hash(state: LanguageState) -> str:
    return core.sha256_json(state_to_dict(state, include_provenance=True))


def stabilized_projection(state: LanguageState) -> Dict:
    """Projection used for round fixed-point equality (ignores new/known relabeling)."""
    return {
        "rule": int(state.rule),
        "backgrounds": [
            {
                "p": bg["p"],
                "L": bg["L"],
                "canonical_words": list(bg["canonical_words"]),
                "pure_shift": bg["pure_shift"],
                "shift_s": bg.get("shift_s"),
                "canonical_sha256": bg["canonical_sha256"],
            }
            for bg in sorted(state.backgrounds, key=lambda b: b["canonical_sha256"])
        ],
        "species": {
            sid: core.species_sha256(state.species[sid])
            for sid in sorted(state.species)
        },
        "alignments": {
            sid: sorted(
                [_norm_alignment(a) for a in aligns], key=_alignment_sort_key
            )
            for sid, aligns in sorted(state.alignments.items())
        },
        "reaction_table": {
            k: _outcome_projection(state.reaction_table[k], include_subkind=False)
            for k in sorted(state.reaction_table)
        },
        "conservation_basis": {
            "variables": state.conservation_basis.get("variables", []),
            "equations": state.conservation_basis.get("equations", 0),
            "rank": state.conservation_basis.get("rank", 0),
            "nullity": state.conservation_basis.get("nullity", 0),
            "basis_vectors": state.conservation_basis.get("basis_vectors", []),
        },
        "caps": state.caps,
    }


def stabilized_projection_hash(state: LanguageState) -> str:
    return core.sha256_json(stabilized_projection(state))


def evaluate_closure_modalities(
    state: LanguageState,
    next_state: Optional[LanguageState] = None,
    history: Optional[Sequence[Dict]] = None,
    round_fixed_point: Optional[bool] = None,
    max_declared_rounds_reached: bool = False,
) -> Dict:
    """Evaluate exact closure modalities within declared caps.

    Flags are independent; ``primary`` uses precedence
    vacuous > non_closure > hierarchy > strong_closure > weak_closure >
    undetermined_within_caps.  Finite rounds never support an unbounded claim.
    """
    caps = state.caps
    species_count = len(state.species)
    vacuous = species_count == 0

    outcome_counts: Dict[str, int] = {}
    escape_witnesses: List[Dict] = []
    uncatalogued: List[Dict] = []
    all_outcomes_in_species = True
    for kstr in sorted(state.reaction_table):
        entry = state.reaction_table[kstr]
        kind = entry["outcome_kind"]
        outcome_counts[kind] = outcome_counts.get(kind, 0) + 1
        if entry.get("escape_witness") is not None:
            escape_witnesses.append(entry["escape_witness"])
        for sid in list(entry.get("incoming", [])) + list(
            entry.get("outgoing_species", [])
        ):
            if sid not in state.species:
                all_outcomes_in_species = False
                uncatalogued.append(
                    {"key": entry["key"], "species": sid, "outcome_kind": kind}
                )
        if entry.get("emergent_id") is not None and entry["emergent_id"] not in state.species:
            all_outcomes_in_species = False
            uncatalogued.append(
                {
                    "key": entry["key"],
                    "species": entry["emergent_id"],
                    "outcome_kind": kind,
                }
            )

    unresolved_count = outcome_counts.get("unresolved", 0)
    foreign_count = outcome_counts.get("foreign", 0)

    expected_keys = None
    coverage_complete = True
    missing_keys = 0
    if caps.get("pair_domain") != "declared_table_keys":
        expected = declared_collision_keys(state, caps)
        expected_strings = {reaction_key_string(k) for k in expected}
        actual_strings = set(state.reaction_table)
        missing = sorted(expected_strings - actual_strings)
        extra = sorted(actual_strings - expected_strings)
        missing_keys = len(missing)
        coverage_complete = not missing
        expected_keys = len(expected_strings)
    else:
        expected_keys = len(state.reaction_table)

    strong_closure = (
        not vacuous
        and coverage_complete
        and all_outcomes_in_species
        and unresolved_count == 0
        and foreign_count == 0
        and not escape_witnesses
        and not uncatalogued
        and all(
            entry["outcome_kind"] in RESOLVED_KINDS
            for entry in state.reaction_table.values()
        )
    )

    if round_fixed_point is None:
        if next_state is not None:
            round_fixed_point = core.canonical_json(
                stabilized_projection(state)
            ) == core.canonical_json(stabilized_projection(next_state))
        else:
            round_fixed_point = False
    weak_closure = bool(round_fixed_point)

    hierarchy = False
    hierarchy_evidence: Optional[Dict] = None
    if history:
        growth_rounds = []
        for h in history:
            new_sp = h.get("new_species", [])
            if not new_sp:
                continue
            widths = [int(sp["width"]) for sp in new_sp]
            cells = [int(sp["cells"]) for sp in new_sp]
            growth_rounds.append(
                {
                    "round": h["round"],
                    "new_species_count": len(new_sp),
                    "max_width": max(widths),
                    "min_width": min(widths),
                    "max_defect_cells": max(cells),
                    "new_species": [sp["id"] for sp in new_sp],
                }
            )
        streak: List[Dict] = []
        best_streak: List[Dict] = []
        for g in growth_rounds:
            if not streak:
                streak = [g]
            elif g["round"] == streak[-1]["round"] + 1 and g["max_width"] > streak[-1]["max_width"]:
                streak.append(g)
            else:
                streak = [g]
            if len(streak) > len(best_streak):
                best_streak = list(streak)
        hierarchy = len(best_streak) >= 2
        hierarchy_evidence = {
            "growth_rounds": growth_rounds,
            "increasing_streak": best_streak,
            "strict_width_increase": hierarchy,
            "bounded_evidence_only": True,
            "note": "finite declared rounds; no unbounded hierarchy/exponent claim",
        }

    non_closure = bool(escape_witnesses or foreign_count > 0)
    if vacuous:
        primary = "vacuous"
    elif non_closure:
        primary = "non_closure"
    elif hierarchy:
        primary = "hierarchy"
    elif strong_closure:
        primary = "strong_closure"
    elif weak_closure:
        primary = "weak_closure"
    else:
        primary = "undetermined_within_caps"

    return {
        "primary": primary,
        "vacuous": vacuous,
        "strong_closure": strong_closure,
        "weak_closure": weak_closure,
        "round_fixed_point": bool(round_fixed_point),
        "hierarchy": hierarchy,
        "hierarchy_evidence": hierarchy_evidence,
        "non_closure": non_closure,
        "escape_witnesses": escape_witnesses,
        "uncatalogued": uncatalogued,
        "species_count": species_count,
        "outcome_counts": {k: outcome_counts[k] for k in sorted(outcome_counts)},
        "unresolved_count": unresolved_count,
        "foreign_count": foreign_count,
        "coverage": {
            "expected_keys": expected_keys,
            "missing_keys": missing_keys,
            "coverage_complete": coverage_complete,
        },
        "max_declared_rounds_reached": bool(max_declared_rounds_reached),
        "scope_note": "exact within declared finite caps/horizon; finite observation does not prove unbounded claims",
    }


def iterate_closure(
    initial_state: LanguageState,
    evaluator: Callable[[LanguageState, Dict, Dict], Dict],
    caps: Optional[Dict] = None,
    max_rounds: int = 8,
    retain_products: bool = True,
    minimize: bool = False,
) -> Dict:
    """Repeatedly apply ``Phi`` to a round fixed point or declared round cap."""
    caps = dict(initial_state.caps if caps is None else caps)
    state = initial_state
    history: List[Dict] = []
    termination = "max_rounds_cap"
    for r in range(1, int(max_rounds) + 1):
        nxt = phi(
            state,
            evaluator,
            caps=caps,
            retain_products=retain_products,
            minimize=minimize,
        )
        new_ids = sorted(set(nxt.species) - set(state.species))
        removed_ids = sorted(set(state.species) - set(nxt.species))
        new_info = []
        for sid in new_ids:
            rep = nxt.species[sid]
            new_info.append(
                {
                    "id": sid,
                    "q": rep["temporal_period_q"],
                    "d": rep["displacement_d"],
                    "width": rep["minimal_window_width"],
                    "cells": max(
                        len(sh) for sh in rep["canonical_shape_cycle"]
                    ),
                    "reduced_velocity": rep["reduced_velocity"],
                }
            )
        outcome_counts: Dict[str, int] = {}
        for entry in nxt.reaction_table.values():
            kind = entry["outcome_kind"]
            outcome_counts[kind] = outcome_counts.get(kind, 0) + 1
        history.append(
            {
                "round": r,
                "species_before": len(state.species),
                "species_after": len(nxt.species),
                "new_species": new_info,
                "removed_species": removed_ids,
                "outcome_counts": {k: outcome_counts[k] for k in sorted(outcome_counts)},
                "unresolved_count": outcome_counts.get("unresolved", 0),
                "foreign_count": outcome_counts.get("foreign", 0),
                "conservation_rank": nxt.conservation_basis.get("rank"),
                "conservation_nullity": nxt.conservation_basis.get("nullity"),
                "state_hash": state_hash(nxt),
                "projection_hash": stabilized_projection_hash(nxt),
            }
        )
        fixed = core.canonical_json(stabilized_projection(state)) == core.canonical_json(
            stabilized_projection(nxt)
        )
        state = nxt
        if fixed:
            termination = "round_fixed_point"
            break
    status = evaluate_closure_modalities(
        state,
        next_state=None,
        history=history,
        round_fixed_point=(termination == "round_fixed_point"),
        max_declared_rounds_reached=(termination == "max_rounds_cap"),
    )
    return {
        "final_state": state,
        "history": history,
        "rounds_run": len(history),
        "termination": termination,
        "status": status,
    }
