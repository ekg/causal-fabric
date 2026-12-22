"""Language state, update operator Phi and iterated closure for lane A2.

Lane ``rule110-closure``.  A language state is

    L = (rule, background, species set S with canonical IDs, alignments,
         reaction table R keyed by (species, alignment/phase, separation,
         horizon) plus declared arity-3 probes, conservation basis C,
         caps, provenance)

One synchronous application of ``Phi`` generates the declared collision domain
from ``S`` at the start of the round, evaluates every key exactly, adds new
persistent products (with certificates) to ``S``, computes alignments for the
new species, recomputes the conservation nullspace over the resolved rows and
records first-discovery provenance.  Repeated applications run to a round fixed
point (``Phi(L) = L`` in the stabilized projection) or the declared round cap.

All results are exact within the declared finite caps; bounded rounds never
establish unbounded hierarchy or asymptotic closure.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from . import collisions, conservation, core

RESOLVED_KINDS = conservation.RESOLVED_KINDS
ALL_OUTCOME_KINDS = RESOLVED_KINDS + ("unresolved", "foreign")


class DomainCapExceeded(ValueError):
    """Raised when the declared collision domain exceeds ``max_keys``."""

    def __init__(self, domain_size: int, max_keys: int):
        super().__init__(
            f"declared collision domain size {domain_size} exceeds max_keys={max_keys}"
        )
        self.domain_size = int(domain_size)
        self.max_keys = int(max_keys)


def reaction_key_str(key: Dict) -> str:
    return core.canonical_json(normalize_reaction_key(key))


def reaction_key_token(key: Dict) -> str:
    return "K" + core.sha256_json(normalize_reaction_key(key))[:16]


def normalize_reaction_key(key: Dict) -> Dict:
    arity = int(key.get("arity", 2))
    if arity == 2:
        al = key["alignment"]
        pair = key["species_pair"]
        return {
            "arity": 2,
            "species_pair": [str(pair[0]), str(pair[1])],
            "alignment": {
                "left": {
                    "phase": int(al["left"]["phase"]),
                    "anchor_residue": int(al["left"]["anchor_residue"]),
                },
                "right": {
                    "phase": int(al["right"]["phase"]),
                    "anchor_residue": int(al["right"]["anchor_residue"]),
                },
            },
            "separation_scale": int(key["separation_scale"]),
            "horizon": int(key["horizon"]),
        }
    if arity == 3:
        return {
            "arity": 3,
            "species": [str(s) for s in key["species"]],
            "alignment": [
                {
                    "phase": int(a["phase"]),
                    "anchor_residue": int(a["anchor_residue"]),
                }
                for a in key["alignment"]
            ],
            "separation_scales": [int(s) for s in key["separation_scales"]],
            "horizon": int(key["horizon"]),
        }
    raise ValueError(f"unsupported reaction arity {arity}")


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


def key_participants(key: Dict) -> List[str]:
    key = normalize_reaction_key(key)
    return (
        list(key["species_pair"])
        if key["arity"] == 2
        else list(key["species"])
    )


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


def _velocity(rep: Dict) -> Fraction:
    return Fraction(int(rep["displacement_d"]), int(rep["temporal_period_q"]))


def _alignment_sort_key(a: Dict) -> Tuple[int, int]:
    return (int(a["phase"]), int(a["anchor_residue"]))


def arity3_probe_policy_keys(state: LanguageState, caps: Dict) -> List[Dict]:
    """Deterministic declared arity-3 probes: distinct-velocity triples, first N.

    Triples are unordered species triples with three distinct reduced
    velocities, ordered internally by decreasing velocity (tie-break canonical
    ID).  Each participant uses its lexicographically first valid alignment;
    consecutive separation scales are declared by
    ``caps["arity3_separation_scales"]``.  At most ``arity3_probes_max``
    probes (sorted by participant ID tuple) are included.
    """
    if caps.get("arity3_probe_policy") != "distinct_velocity_triples_first_n":
        return []
    max_n = int(caps.get("arity3_probes_max", 0))
    if max_n <= 0:
        return []
    scales = [int(s) for s in caps.get("arity3_separation_scales", [0, 0])]
    horizon = int(caps["horizon"])
    ids = sorted(state.species)
    vel = {sid: _velocity(state.species[sid]) for sid in ids}
    aligns = {
        sid: sorted(
            state.alignments.get(sid, [{"phase": 0, "anchor_residue": 0}]),
            key=_alignment_sort_key,
        )[0]
        for sid in ids
    }
    triples: List[Tuple[Tuple[str, ...], List[str]]] = []
    n = len(ids)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                trio = [ids[i], ids[j], ids[k]]
                if len({vel[s] for s in trio}) != 3:
                    continue
                ordered = sorted(trio, key=lambda s: (-vel[s], s))
                triples.append((tuple(sorted(trio)), ordered))
    triples.sort(key=lambda t: t[0])
    keys: List[Dict] = []
    for _id_tuple, ordered in triples[:max_n]:
        keys.append(
            normalize_reaction_key(
                {
                    "arity": 3,
                    "species": ordered,
                    "alignment": [dict(aligns[s]) for s in ordered],
                    "separation_scales": scales,
                    "horizon": horizon,
                }
            )
        )
    return keys


def declared_collision_keys(state: LanguageState, caps: Dict) -> List[Dict]:
    policy = caps.get("pair_domain", "approaching_only")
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
            va = _velocity(state.species[a])
            for b in ids:
                vb = _velocity(state.species[b])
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
        keys.extend(arity3_probe_policy_keys(state, caps))

    unique: Dict[str, Dict] = {}
    for key in keys:
        nk = normalize_reaction_key(key)
        unique[reaction_key_str(nk)] = nk
    ordered = [unique[k] for k in sorted(unique)]
    max_keys = caps.get("max_keys")
    if max_keys is not None and len(ordered) > int(max_keys):
        raise DomainCapExceeded(len(ordered), int(max_keys))
    return ordered


# ---------------------------------------------------------------------------
# Provenance DAG
# ---------------------------------------------------------------------------


def build_provenance_dag(edges: Sequence[Dict]) -> Dict:
    nodes = set()
    dag_edges = []
    for edge in sorted(
        edges, key=lambda e: (e["producer_token"], e["product_species"])
    ):
        ktok = edge["producer_token"]
        pid = edge["product_species"]
        nodes.add(ktok)
        nodes.add(pid)
        for participant in edge.get("participants", []):
            nodes.add(participant)
            dag_edges.append([participant, ktok])
        dag_edges.append([ktok, pid])
    adjacency: Dict[str, List[str]] = {n: [] for n in nodes}
    indeg: Dict[str, int] = {n: 0 for n in nodes}
    for a, b in dag_edges:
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
    return {
        "nodes": sorted(nodes),
        "node_count": len(nodes),
        "edges": dag_edges,
        "edge_count": len(dag_edges),
        "acyclic": visited == len(nodes),
        "dag_sha256": core.sha256_json(
            {"nodes": sorted(nodes), "edges": dag_edges, "acyclic": visited == len(nodes)}
        ),
    }


# ---------------------------------------------------------------------------
# Phi update operator
# ---------------------------------------------------------------------------


def phi(
    state: LanguageState,
    evaluator: Callable[[LanguageState, Dict, Dict], Dict],
    caps: Optional[Dict] = None,
) -> LanguageState:
    caps = dict(state.caps if caps is None else caps)

    # 1. Canonicalize species and merge existing alignments.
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

    old_edges = []
    for e in state.provenance.get("discovery_edges", []):
        prod = e["product_species"]
        old_edges.append(
            {
                "producer_token": e["producer_token"],
                "producer_key": e.get("producer_key"),
                "participants": [id_remap.get(p, p) for p in e.get("participants", [])],
                "product_species": id_remap.get(prod, prod),
                "certificate": e.get("certificate"),
                "outcome_kind": e.get("outcome_kind", "emergent_resolved"),
            }
        )
    origins = {
        id_remap.get(sid, sid): dict(origin)
        for sid, origin in state.provenance.get("species_origins", {}).items()
    }

    bg_map = {bg["canonical_sha256"]: core.canonical_background_dict(bg) for bg in state.backgrounds}
    for rep in canon_species.values():
        bg = rep["background_orbit"]
        bg_map[bg["canonical_sha256"]] = core.canonical_background_dict(bg)
    bg_map = {sha: bg_map[sha] for sha in sorted(bg_map)}

    pre_state = LanguageState(
        rule=int(state.rule),
        backgrounds=[bg_map[s] for s in sorted(bg_map)],
        species=canon_species,
        alignments=alignments,
        reaction_table={},
        conservation_basis={},
        caps=caps,
        provenance={},
    )

    # 2. Evaluate declared keys on the pre-round species set.
    keys = declared_collision_keys(pre_state, caps)
    new_species: Dict[str, Dict] = {}
    reaction_table: Dict[str, Dict] = {}
    edges_by_token: Dict[Tuple[str, str], Dict] = {}
    for e in old_edges:
        edges_by_token[(e["producer_token"], e["product_species"])] = e

    for key in keys:
        kstr = reaction_key_str(key)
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
        emergent_subkind: Optional[str] = None

        if kind == "emergent_resolved":
            if emergent_rep_raw is None:
                raise ValueError("emergent_resolved outcome requires emergent species rep")
            emergent_rep = core.recanonicalize_species(emergent_rep_raw)
            emergent_id = emergent_rep["id"]
            q_prod = int(emergent_rep["temporal_period_q"])
            w_prod = int(emergent_rep["minimal_window_width"])
            q_cap = caps.get("q_max")
            w_cap = caps.get("width_max")
            exceeds = (q_cap is not None and q_prod > int(q_cap)) or (
                w_cap is not None and w_prod > int(w_cap)
            )
            if exceeds:
                kind = "foreign"
                emergent_subkind = "foreign"
                if escape is None:
                    escape = {
                        "type": "persistent_product_exceeds_declared_caps",
                        "emergent_id": emergent_id,
                        "q": q_prod,
                        "d": emergent_rep["displacement_d"],
                        "width": w_prod,
                        "q_cap": q_cap,
                        "width_cap": w_cap,
                        "producer_key": reaction_key_str(key),
                    }
            else:
                if emergent_id in canon_species:
                    emergent_subkind = "known"
                else:
                    emergent_subkind = "new"
                    if emergent_id not in new_species:
                        new_species[emergent_id] = emergent_rep
                        if emergent_id not in origins:
                            origins[emergent_id] = {
                                "kind": "discovered",
                                "round_first_discovered": None,
                                "producer_token": reaction_key_token(key),
                                "producer_key": normalize_reaction_key(key),
                            }
                    token = reaction_key_token(key)
                    edges_by_token[(token, emergent_id)] = {
                        "producer_token": token,
                        "producer_key": normalize_reaction_key(key),
                        "participants": sorted(set(incoming)),
                        "product_species": emergent_id,
                        "certificate": certificate,
                        "outcome_kind": "emergent_resolved",
                    }
        if kind == "foreign" and escape is None:
            escape = {"type": "foreign_outcome", "producer_key": reaction_key_str(key)}

        outgoing_species = sorted(
            set(outgoing_known)
            | (
                {emergent_id}
                if kind == "emergent_resolved" and emergent_id is not None
                else set()
            )
        )
        reaction_table[kstr] = {
            "key": normalize_reaction_key(key),
            "arity": int(key.get("arity", 2)),
            "outcome_kind": kind,
            "outcome_subkind": emergent_subkind,
            "incoming": incoming,
            "outgoing_known": outgoing_known,
            "emergent_id": emergent_id,
            "outgoing_species": outgoing_species,
            "residual": raw.get("residual", {}),
            "certificate": certificate,
            "escape_witness": escape,
        }

    # 3. Final species set, new alignments, conservation nullspace.
    final_species = dict(canon_species)
    final_species.update(new_species)
    final_alignments: Dict[str, List[Dict]] = {
        sid: list(alignments.get(sid, [])) for sid in sorted(alignments)
    }
    align_periods = int(caps.get("alignment_ring_periods", 16))
    align_min_ring = int(caps.get("alignment_min_ring", 160))
    new_alignments: Dict[str, List[Dict]] = {}
    for sid in sorted(new_species):
        bg = new_species[sid]["background_orbit"]
        al = collisions.find_alignments(
            int(state.rule),
            bg,
            new_species[sid],
            align_ring_periods=align_periods,
            align_min_ring=align_min_ring,
        )
        new_alignments[sid] = al
        final_alignments[sid] = al

    basis = conservation.compute_conservation_basis(
        reaction_table, sorted(final_species), caps=caps
    )
    discovery_edges = [edges_by_token[k] for k in sorted(edges_by_token)]
    dag = build_provenance_dag(discovery_edges)
    provenance = {
        "species_origins": {sid: origins[sid] for sid in sorted(origins)},
        "discovery_edges": discovery_edges,
        "dag": dag,
    }
    return LanguageState(
        rule=int(state.rule),
        backgrounds=[bg_map[s] for s in sorted(bg_map)],
        species={sid: final_species[sid] for sid in sorted(final_species)},
        alignments={sid: final_alignments[sid] for sid in sorted(final_alignments)},
        reaction_table={k: reaction_table[k] for k in sorted(reaction_table)},
        conservation_basis=basis,
        caps=caps,
        provenance=provenance,
    )


# ---------------------------------------------------------------------------
# Serialization, projection equality and closure modalities
# ---------------------------------------------------------------------------


def _outcome_projection(entry: Dict) -> Dict:
    return {
        "outcome_kind": entry["outcome_kind"],
        "incoming": list(entry.get("incoming", [])),
        "outgoing_known": list(entry.get("outgoing_known", [])),
        "emergent_id": entry.get("emergent_id"),
        "outgoing_species": list(entry.get("outgoing_species", [])),
        "residual": entry.get("residual", {}),
        "escape_witness": entry.get("escape_witness"),
    }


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
                [{"phase": int(a["phase"]), "anchor_residue": int(a["anchor_residue"])} for a in aligns],
                key=_alignment_sort_key,
            )
            for sid, aligns in sorted(state.alignments.items())
        },
        "reaction_table": {
            k: _outcome_projection(state.reaction_table[k])
            for k in sorted(state.reaction_table)
        },
        "conservation_basis": state.conservation_basis,
        "caps": state.caps,
    }
    if include_provenance:
        out["provenance"] = {
            "species_origins": state.provenance.get("species_origins", {}),
            "discovery_edges": state.provenance.get("discovery_edges", []),
            "dag": state.provenance.get("dag", {}),
        }
    return out


def state_hash(state: LanguageState) -> str:
    return core.sha256_json(state_to_dict(state, include_provenance=True))


def stabilized_projection(state: LanguageState) -> Dict:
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
            sid: core.species_sha256(state.species[sid]) for sid in sorted(state.species)
        },
        "alignments": {
            sid: sorted(
                [{"phase": int(a["phase"]), "anchor_residue": int(a["anchor_residue"])} for a in aligns],
                key=_alignment_sort_key,
            )
            for sid, aligns in sorted(state.alignments.items())
        },
        "reaction_table": {
            k: _outcome_projection(state.reaction_table[k])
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


def outcome_counts(reaction_table: Dict[str, Dict]) -> Dict:
    kinds: Dict[str, int] = {}
    subkinds: Dict[str, int] = {}
    for entry in reaction_table.values():
        kind = entry["outcome_kind"]
        kinds[kind] = kinds.get(kind, 0) + 1
        sub = entry.get("outcome_subkind")
        if sub is not None:
            subkinds[sub] = subkinds.get(sub, 0) + 1
    return {
        "by_kind": {k: kinds[k] for k in sorted(kinds)},
        "emergent_by_subkind": {k: subkinds[k] for k in sorted(subkinds)},
    }


def evaluate_closure_modalities(
    state: LanguageState,
    history: Sequence[Dict],
    termination: str,
    domain_escape_witness: Optional[Dict] = None,
) -> Dict:
    """Evaluate closure modalities within declared finite caps only."""
    caps = state.caps
    species_count = len(state.species)
    vacuous = species_count == 0
    counts = outcome_counts(state.reaction_table)
    by_kind = counts["by_kind"]
    unresolved_count = by_kind.get("unresolved", 0)
    foreign_count = by_kind.get("foreign", 0)
    total = len(state.reaction_table)
    unresolved_fraction = (
        f"{Fraction(unresolved_count, total).numerator}/{Fraction(unresolved_count, total).denominator}"
        if total
        else "0/1"
    )

    escape_witnesses = [
        entry["escape_witness"]
        for k in sorted(state.reaction_table)
        for entry in [state.reaction_table[k]]
        if entry.get("escape_witness") is not None
    ]
    unresolved_all = [
        {
            "key": state.reaction_table[k]["key"],
            "residual": state.reaction_table[k].get("residual", {}),
        }
        for k in sorted(state.reaction_table)
        if state.reaction_table[k]["outcome_kind"] == "unresolved"
    ]
    span_cap = int(caps.get("residual_span_max", 0))
    unresolved_span_over_cap = [
        w for w in unresolved_all if int(w["residual"].get("span_at_T", 0)) > span_cap
    ]
    growing = sorted(
        [
            w
            for w in unresolved_all
            if len(w["residual"].get("last_window_sizes", [])) >= 5
            and int(w["residual"]["last_window_sizes"][-1])
            > int(w["residual"]["last_window_sizes"][0])
        ],
        key=lambda w: (
            -int(w["residual"].get("span_at_T", 0)),
            -int(w["residual"].get("cells_at_T", 0)),
            core.canonical_json(w["key"]),
        ),
    )
    unresolved_summary = {
        "count": len(unresolved_all),
        "span_over_residual_span_max_cap": len(unresolved_span_over_cap),
        "residual_span_max_cap": span_cap,
        "max_cells_at_T": max(
            (int(w["residual"].get("cells_at_T", 0)) for w in unresolved_all),
            default=0,
        ),
        "max_span_at_T": max(
            (int(w["residual"].get("span_at_T", 0)) for w in unresolved_all),
            default=0,
        ),
        "growing_residual_count": len(growing),
        "witness_sample": unresolved_all[:20],
        "growing_residual_witness_sample": growing[:10],
    }
    unresolved_witnesses = unresolved_summary["witness_sample"]
    uncatalogued: List[Dict] = []
    for k in sorted(state.reaction_table):
        entry = state.reaction_table[k]
        for sid in list(entry.get("incoming", [])) + list(entry.get("outgoing_species", [])):
            if sid not in state.species:
                uncatalogued.append({"key": entry["key"], "species": sid})
        if entry.get("emergent_id") is not None and entry["emergent_id"] not in state.species:
            uncatalogued.append({"key": entry["key"], "species": entry["emergent_id"]})

    # Coverage of the declared domain generated from the final species set.
    try:
        expected = declared_collision_keys(state, caps)
        expected_strings = {reaction_key_str(k) for k in expected}
        actual_strings = set(state.reaction_table)
        missing_keys = len(expected_strings - actual_strings)
        coverage_complete = missing_keys == 0
        expected_keys = len(expected_strings)
    except ValueError as exc:
        coverage_complete = False
        missing_keys = -1
        expected_keys = -1
        coverage_note = str(exc)
    else:
        coverage_note = None

    strong_closure = (
        not vacuous
        and coverage_complete
        and not uncatalogued
        and unresolved_count == 0
        and foreign_count == 0
        and not escape_witnesses
        and all(
            entry["outcome_kind"] in RESOLVED_KINDS
            for entry in state.reaction_table.values()
        )
    )
    round_fixed_point = termination == "round_fixed_point"
    weak_closure = bool(round_fixed_point)
    non_closure = bool(escape_witnesses or foreign_count > 0)
    domain_escape = domain_escape_witness is not None
    non_closure = bool(non_closure or domain_escape)

    growth_rounds = []
    for h in history:
        if not h.get("new_species"):
            continue
        widths = [int(sp["width"]) for sp in h["new_species"]]
        growth_rounds.append(
            {
                "round": h["round"],
                "new_species_count": len(h["new_species"]),
                "max_width": max(widths),
                "min_width": min(widths),
                "new_species": [sp["id"] for sp in h["new_species"]],
            }
        )
    streak: List[Dict] = []
    best: List[Dict] = []
    for g in growth_rounds:
        if not streak:
            streak = [g]
        elif g["round"] == streak[-1]["round"] + 1 and g["max_width"] > streak[-1]["max_width"]:
            streak.append(g)
        else:
            streak = [g]
        if len(streak) > len(best):
            best = list(streak)
    hierarchy = len(best) >= 2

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
        "round_fixed_point": round_fixed_point,
        "hierarchy": hierarchy,
        "hierarchy_evidence": {
            "growth_rounds": growth_rounds,
            "increasing_streak": best,
            "strict_width_increase": hierarchy,
            "bounded_evidence_only": True,
            "note": "finite declared rounds; no unbounded hierarchy/exponent claim",
        },
        "non_closure": non_closure,
        "domain_cap_escape": domain_escape,
        "domain_escape_witness": domain_escape_witness,
        "escape_witnesses_count": len(escape_witnesses),
        "escape_witnesses": escape_witnesses,
        "unresolved_witnesses": unresolved_witnesses,
        "unresolved_summary": unresolved_summary,
        "uncatalogued": uncatalogued,
        "species_count": species_count,
        "outcome_counts": by_kind,
        "emergent_by_subkind": counts["emergent_by_subkind"],
        "total_keys": total,
        "unresolved_count": unresolved_count,
        "unresolved_fraction": unresolved_fraction,
        "foreign_count": foreign_count,
        "coverage": {
            "expected_keys": expected_keys,
            "missing_keys": missing_keys,
            "coverage_complete": coverage_complete,
            "note": coverage_note,
        },
        "termination": termination,
        "scope_note": "exact within declared finite caps/horizon/rounds; finite observation does not prove unbounded claims",
    }


def species_round_record(rep: Dict) -> Dict:
    rec = {
        "id": rep["id"],
        "canonical_sha256": rep["sha256"],
        "q": int(rep["temporal_period_q"]),
        "d": int(rep["displacement_d"]),
        "width": int(rep["minimal_window_width"]),
        "cells_max_phase": max(len(sh) for sh in rep["canonical_shape_cycle"]),
        "reduced_velocity": rep["reduced_velocity"],
        "ether_frame": core.velocity_frames(rep),
        "canonical_shape_cycle": rep["canonical_shape_cycle"],
        "canonical_anchor_steps": rep["canonical_anchor_steps"],
    }
    return rec


def iterate_closure(
    initial_state: LanguageState,
    evaluator: Callable[[LanguageState, Dict, Dict], Dict],
    caps: Optional[Dict] = None,
    max_rounds: Optional[int] = None,
) -> Dict:
    caps = dict(initial_state.caps if caps is None else caps)
    if max_rounds is None:
        max_rounds = int(caps.get("max_rounds", 3))
    state = initial_state
    history: List[Dict] = []
    termination = "max_rounds_cap"
    domain_escape_witness: Optional[Dict] = None
    cumulative_entries = 0
    cumulative_arity3 = 0
    cumulative_new_species = 0
    for r in range(1, int(max_rounds) + 1):
        # Pre-check the declared collision domain cap before evaluating a round.
        try:
            declared_collision_keys(state, caps)
        except DomainCapExceeded as exc:
            termination = "domain_cap_escape"
            domain_escape_witness = {
                "type": "declared_collision_domain_exceeds_max_keys",
                "round": r,
                "domain_size": exc.domain_size,
                "max_keys": exc.max_keys,
                "species_before": len(state.species),
            }
            break
        pre_ids = set(state.species)
        pre_probe_keys = arity3_probe_policy_keys(state, caps)
        nxt = phi(state, evaluator, caps=caps)
        new_ids = sorted(set(nxt.species) - pre_ids)
        removed_ids = sorted(pre_ids - set(nxt.species))
        new_info = [species_round_record(nxt.species[sid]) for sid in new_ids]
        for sid in new_ids:
            origin = dict(nxt.provenance.get("species_origins", {}).get(sid, {}))
            origin["round_first_discovered"] = r
            nxt.provenance["species_origins"][sid] = origin
        nxt.provenance["species_origins"] = {
            sid: nxt.provenance["species_origins"][sid]
            for sid in sorted(nxt.provenance["species_origins"])
        }
        counts = outcome_counts(nxt.reaction_table)
        total = len(nxt.reaction_table)
        unresolved = counts["by_kind"].get("unresolved", 0)
        foreign = counts["by_kind"].get("foreign", 0)
        cumulative_entries += total
        cumulative_arity3 += sum(
            1 for k in nxt.reaction_table.values() if int(k.get("arity", 2)) == 3
        )
        cumulative_new_species += len(new_ids)
        field_counts: Dict[str, int] = {}
        for entry in nxt.reaction_table.values():
            sub = entry.get("outcome_subkind")
            if entry["outcome_kind"] == "emergent_resolved":
                tag = "emergent_new" if sub == "new" else "emergent_known"
            else:
                tag = entry["outcome_kind"]
            field_counts[tag] = field_counts.get(tag, 0) + 1
        new_emergents = [
            {
                "id": sid,
                "producer_token": nxt.provenance["species_origins"][sid].get("producer_token"),
                "producer_key": nxt.provenance["species_origins"][sid].get("producer_key"),
            }
            for sid in new_ids
            if nxt.provenance["species_origins"].get(sid, {}).get("kind") == "discovered"
        ]
        new_widths = sorted(int(sp["width"]) for sp in new_info)
        history.append(
            {
                "round": r,
                "species_before": len(state.species),
                "species_after": len(nxt.species),
                "new_species": new_info,
                "removed_species": removed_ids,
                "species_set_after": [
                    {
                        "id": sid,
                        "q": int(nxt.species[sid]["temporal_period_q"]),
                        "d": int(nxt.species[sid]["displacement_d"]),
                        "width": int(nxt.species[sid]["minimal_window_width"]),
                        "reduced_velocity": nxt.species[sid]["reduced_velocity"],
                        "status": "new" if sid in new_ids else "existing",
                    }
                    for sid in sorted(nxt.species)
                ],
                "new_emergent_provenance": new_emergents,
                "new_species_width_stats": {
                    "min": new_widths[0] if new_widths else None,
                    "max": new_widths[-1] if new_widths else None,
                    "widths": new_widths,
                },
                "arity3_probes_declared": len(pre_probe_keys),
                "arity3_probe_keys": pre_probe_keys,
                "arity3_probe_outcomes": [
                    {
                        "key": pk,
                        "outcome_kind": nxt.reaction_table[
                            reaction_key_str(pk)
                        ]["outcome_kind"],
                        "outcome_subkind": nxt.reaction_table[
                            reaction_key_str(pk)
                        ].get("outcome_subkind"),
                        "emergent_id": nxt.reaction_table[
                            reaction_key_str(pk)
                        ].get("emergent_id"),
                    }
                    for pk in pre_probe_keys
                    if reaction_key_str(pk) in nxt.reaction_table
                ],
                "outcome_counts_by_kind": counts["by_kind"],
                "outcome_counts_class": {k: field_counts[k] for k in sorted(field_counts)},
                "emergent_by_subkind": counts["emergent_by_subkind"],
                "total_keys": total,
                "unresolved_count": unresolved,
                "unresolved_fraction": (
                    f"{Fraction(unresolved, total).numerator}/{Fraction(unresolved, total).denominator}"
                    if total
                    else "0/1"
                ),
                "foreign_count": foreign,
                "escape_witnesses": [
                    e.get("escape_witness")
                    for k, e in sorted(nxt.reaction_table.items())
                    if e.get("escape_witness") is not None
                ],
                "conservation": {
                    "equations": nxt.conservation_basis.get("equations"),
                    "rank": nxt.conservation_basis.get("rank"),
                    "nullity": nxt.conservation_basis.get("nullity"),
                    "variables": nxt.conservation_basis.get("variables"),
                    "basis_vectors_integer": nxt.conservation_basis.get(
                        "basis_vectors_integer"
                    ),
                },
                "cumulative_cost": {
                    "collision_keys_evaluated": cumulative_entries,
                    "arity3_probes_evaluated": cumulative_arity3,
                    "new_species_total": cumulative_new_species,
                    "species_set_size": len(nxt.species),
                },
                "state_hash": state_hash(nxt),
                "projection_hash": stabilized_projection_hash(nxt),
                "reaction_table_sha256": core.sha256_json(
                    {
                        k: _outcome_projection(nxt.reaction_table[k])
                        for k in sorted(nxt.reaction_table)
                    }
                ),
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
        history,
        termination,
        domain_escape_witness=domain_escape_witness,
    )
    return {
        "final_state": state,
        "history": history,
        "rounds_run": len(history),
        "termination": termination,
        "domain_escape_witness": domain_escape_witness,
        "status": status,
    }
