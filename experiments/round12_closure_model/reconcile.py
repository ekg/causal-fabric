"""Round-11 committed-data reconciliation and real-data language construction.

Canonicalizes every Round-11 species record whose shape/step/background data is
committed, assigns closure-model canonical IDs, and produces an explicit
mapping table reconciling the cross-lane ID mismatch between the Round-11
Rule-110 catalogue and collision catalogue.  Also builds the real-data
Round-11 Rule-110 language state and a committed-table collision evaluator
used by the reference implementation's exact checks.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from . import collision, core, language

ROOT = Path(__file__).resolve().parents[2]

CATALOG_PATH = "experiments/round11_rule110_catalog/data/results.json"
COLLISIONS_PATH = "experiments/round11_collisions/data/results.json"
CONSERVED_PATH = "experiments/round11_conserved/data/results.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_committed_json(rel_path: str) -> Tuple[Dict, Dict]:
    path = ROOT / rel_path
    data = json.loads(path.read_text(encoding="utf-8"))
    meta = {
        "path": rel_path,
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
    }
    return data, meta


def catalog_entry_anchor_steps(entry: Dict) -> Tuple[List[int], List[int]]:
    """Recover absolute anchors and anchor steps from catalogue phase records."""
    q = int(entry["q"])
    d = int(entry["d"])
    offsets = [int(x) for x in entry["window_offsets_by_phase"]]
    if len(offsets) != q:
        raise ValueError("window_offsets_by_phase length must equal q")
    states = {int(st["phase"]): st for st in entry["object_phase_states"]}
    if len(states) != q:
        raise ValueError("object_phase_states must cover each phase 0..q-1")
    mins = [
        min(int(o) for o in states[r]["defect_offsets_in_window"]) for r in range(q)
    ]
    anchors = [offsets[r] + mins[r] for r in range(q)]
    steps = [anchors[r + 1] - anchors[r] for r in range(q - 1)]
    steps.append(anchors[0] + d - anchors[q - 1])
    if sum(steps) != d:
        raise ValueError("derived anchor steps do not sum to displacement d")
    return steps, anchors


def _shapes_cyclic_match(
    canonical_shapes: Sequence[Sequence[int]], committed_shapes: Sequence[Sequence[int]]
) -> bool:
    a = [tuple(int(o) for o in sh) for sh in canonical_shapes]
    b = [tuple(int(o) for o in sh) for sh in committed_shapes]
    q = len(a)
    if q != len(b):
        return False
    return any(a[r:] + a[:r] == b for r in range(q))


def _new_record(rep: Dict) -> Dict:
    return {
        "rep": rep,
        "labels": {},
        "alignments": [],
        "checks": {
            "shapes_cyclic_match": True,
            "width_match": True,
            "steps_sum_d": True,
        },
        "committed_widths": [],
    }


def reconcile_round11() -> Dict:
    """Canonicalize Round-11 species and build the cross-lane mapping table."""
    catalog, catalog_meta = load_committed_json(CATALOG_PATH)
    collisions, collisions_meta = load_committed_json(COLLISIONS_PATH)
    conserved, conserved_meta = load_committed_json(CONSERVED_PATH)

    records: Dict[str, Dict] = {}

    def add_record(
        rep: Dict,
        label_key: str,
        label_value: str,
        committed_shapes: Sequence[Sequence[int]],
        committed_width: int,
        alignments: Optional[Sequence[Dict]] = None,
    ) -> None:
        sha = rep["sha256"]
        if sha not in records:
            records[sha] = _new_record(rep)
        rec = records[sha]
        rec["labels"].setdefault(label_key, []).append(label_value)
        rec["checks"]["shapes_cyclic_match"] = (
            rec["checks"]["shapes_cyclic_match"]
            and _shapes_cyclic_match(
                rep["canonical_shape_cycle"], committed_shapes
            )
        )
        rec["checks"]["width_match"] = (
            rec["checks"]["width_match"]
            and int(rep["minimal_window_width"]) == int(committed_width)
        )
        rec["checks"]["steps_sum_d"] = rec["checks"]["steps_sum_d"] and (
            sum(rep["canonical_anchor_steps"]) == rep["displacement_d"]
        )
        rec["committed_widths"].append(int(committed_width))
        if alignments:
            existing = {
                (int(a["phase"]), int(a["anchor_residue"]))
                for a in rec["alignments"]
            }
            for a in alignments:
                key = (int(a["phase"]), int(a["anchor_residue"]))
                if key not in existing:
                    rec["alignments"].append(
                        {"phase": key[0], "anchor_residue": key[1]}
                    )
                    existing.add(key)

    # ---- Rule-110 background orbit: catalog pure-shift vs collision cycle ----
    bg110_collision = core.canonicalize_background_orbit(
        110, collisions["background_discovery"]["rule110"]["selected_cycle"]["words"]
    )
    catalog_entries = catalog["catalogue"]
    bg110_catalog = core.canonicalize_background_from_pure_shift(
        110,
        catalog_entries[0]["background"]["word"],
        int(catalog_entries[0]["background"]["s"]),
    )
    background_checks = {
        "rule110_catalog_vs_collision_equal": bg110_catalog["canonical_sha256"]
        == bg110_collision["canonical_sha256"],
        "rule110_p": bg110_collision["p"],
        "rule110_L": bg110_collision["L"],
        "rule110_pure_shift": bg110_collision["pure_shift"],
        "rule110_shift_s": bg110_collision["shift_s"],
    }

    # ---- Rule-110 catalogue species ----
    catalog_local_to_sha: Dict[str, str] = {}
    for entry in catalog_entries:
        q = int(entry["q"])
        d = int(entry["d"])
        steps, anchors = catalog_entry_anchor_steps(entry)
        shapes = [tuple(int(o) for o in sh) for sh in entry["canonical_shape_cycle"]]
        rep = core.canonicalize_species(
            rule=110,
            background=bg110_catalog,
            q=q,
            d=d,
            shapes=shapes,
            steps=steps,
            readout="defect_support_cycle",
        )
        add_record(
            rep,
            "catalog_rule110",
            entry["id"],
            shapes,
            int(entry["min_window_width_periodic"]),
        )
        catalog_local_to_sha[entry["id"]] = rep["sha256"]

    # ---- Rule-110 collision species (discovered table + wide species) ----
    coll110_species = collisions["species_discovery"]["rule110"]["species"]
    for sp in coll110_species:
        rep = core.canonicalize_species(
            rule=110,
            background=bg110_collision,
            q=int(sp["q"]),
            d=int(sp["e"]),
            shapes=[tuple(int(o) for o in sh) for sh in sp["shapes"]],
            steps=[int(x) for x in sp["steps"]],
            readout="defect_support_cycle",
        )
        add_record(
            rep,
            "collision_rule110_species",
            sp["species_id"],
            sp["canonical_shape_cycle"],
            int(sp["defect_width"]),
            alignments=sp.get("alignments"),
        )

    # ---- Rule-110 collision emergent species ----
    for sp in collisions["rule110"]["collision_table"]["emergent_species"]:
        rep = core.canonicalize_species(
            rule=110,
            background=bg110_collision,
            q=int(sp["q"]),
            d=int(sp["e"]),
            shapes=[tuple(int(o) for o in sh) for sh in sp["shapes"]],
            steps=[int(x) for x in sp["steps"]],
            readout="defect_support_cycle",
        )
        add_record(
            rep,
            "collision_rule110_emergent",
            sp["species_id"],
            sp["shapes"],
            int(sp["defect_width"]),
            alignments=sp.get("alignments"),
        )

    # ---- Rule-54 species ----
    bg54 = core.canonicalize_background_orbit(
        54, collisions["background_discovery"]["rule54"]["selected_cycle"]["words"]
    )
    for sp in collisions["species_discovery"]["rule54"]["species"]:
        rep = core.canonicalize_species(
            rule=54,
            background=bg54,
            q=int(sp["q"]),
            d=int(sp["e"]),
            shapes=[tuple(int(o) for o in sh) for sh in sp["shapes"]],
            steps=[int(x) for x in sp["steps"]],
            readout="defect_support_cycle",
        )
        add_record(
            rep,
            "collision_rule54_species",
            sp["species_id"],
            sp["canonical_shape_cycle"],
            int(sp["defect_width"]),
            alignments=sp.get("alignments"),
        )

    # ---- Rule-184 alternating and zero-background species ----
    bg184_alt = core.canonicalize_background_orbit(
        184,
        collisions["background_discovery"]["rule184_alternating"]["selected_cycle"][
            "words"
        ],
    )
    for sp in collisions["species_discovery"]["rule184_alternating"]["species"]:
        rep = core.canonicalize_species(
            rule=184,
            background=bg184_alt,
            q=int(sp["q"]),
            d=int(sp["e"]),
            shapes=[tuple(int(o) for o in sh) for sh in sp["shapes"]],
            steps=[int(x) for x in sp["steps"]],
            readout="defect_support_cycle",
        )
        add_record(
            rep,
            "collision_rule184_alternating_species",
            sp["species_id"],
            sp["canonical_shape_cycle"],
            int(sp["defect_width"]),
            alignments=sp.get("alignments"),
        )
    bg184_zero = core.canonicalize_background_orbit(
        184,
        collisions["background_discovery"]["rule184_zero"]["selected_cycle"]["words"],
    )
    for sp in collisions["species_discovery"]["rule184_zero"]["species"]:
        rep = core.canonicalize_species(
            rule=184,
            background=bg184_zero,
            q=int(sp["q"]),
            d=int(sp["e"]),
            shapes=[tuple(int(o) for o in sh) for sh in sp["shapes"]],
            steps=[int(x) for x in sp["steps"]],
            readout="defect_support_cycle",
        )
        add_record(
            rep,
            "collision_rule184_zero_species",
            sp["species_id"],
            sp["canonical_shape_cycle"],
            int(sp["defect_width"]),
            alignments=sp.get("alignments"),
        )

    # ---- Global collision-free canonical-ID registry ----
    registry = core.assign_id_registry(
        [records[sha]["rep"] for sha in sorted(records)], min_prefix=12
    )
    sha_to_id = registry["id_by_sha256"]
    species_by_id: Dict[str, Dict] = {}
    alignments_by_id: Dict[str, List[Dict]] = {}
    for sha in sorted(records):
        rec = records[sha]
        cid = sha_to_id[sha]
        rep = dict(rec["rep"])
        rep["id"] = cid
        species_by_id[cid] = rep
        if rec["alignments"]:
            alignments_by_id[cid] = sorted(
                rec["alignments"], key=lambda a: (a["phase"], a["anchor_residue"])
            )

    mapping_table: List[Dict] = []
    catalog_to_canonical: Dict[str, str] = {}
    collision_to_canonical: Dict[str, str] = {}
    canonical_to_round11: Dict[str, Dict] = {}
    for sha in sorted(
        records,
        key=lambda s: (
            records[s]["rep"]["rule"],
            records[s]["rep"]["temporal_period_q"],
            records[s]["rep"]["displacement_d"],
            s,
        ),
    ):
        rec = records[sha]
        cid = sha_to_id[sha]
        labels = {
            k: sorted(v) for k, v in sorted(rec["labels"].items())
        }
        for v in labels.get("catalog_rule110", []):
            catalog_to_canonical[v] = cid
        for k, vals in labels.items():
            if k.startswith("collision_"):
                for v in vals:
                    collision_to_canonical[v] = cid
        canonical_to_round11[cid] = labels
        rep = records[sha]["rep"]
        catalog_ids = labels.get("catalog_rule110", [])
        collision_ids = sorted(
            v
            for k, vals in labels.items()
            if k.startswith("collision_")
            for v in vals
        )
        mapping_table.append(
            {
                "canonical_id": cid,
                "canonical_sha256": sha,
                "rule": rep["rule"],
                "temporal_period_q": rep["temporal_period_q"],
                "displacement_d": rep["displacement_d"],
                "reduced_velocity": rep["reduced_velocity"],
                "minimal_window_width": rep["minimal_window_width"],
                "background_orbit_sha256": rep["background_orbit"][
                    "canonical_sha256"
                ],
                "round11_catalog_ids": catalog_ids,
                "round11_collision_ids": collision_ids,
                "round11_labels": labels,
                "round11_catalog_id": catalog_ids[0] if catalog_ids else None,
                "round11_collision_id": collision_ids[0] if collision_ids else None,
                "checks": rec["checks"],
                "committed_widths": sorted(set(rec["committed_widths"])),
            }
        )

    # ---- Explicit mismatch witnesses ----
    cat_s01_sha = catalog_local_to_sha["S01"]
    coll_s05_sha = None
    coll_q4_sha = None
    coll_q30_sha = None
    for sp in coll110_species:
        if sp["species_id"] == "R110-S05":
            coll_s05_sha = core.canonicalize_species(
                rule=110,
                background=bg110_collision,
                q=int(sp["q"]),
                d=int(sp["e"]),
                shapes=[tuple(int(o) for o in sh) for sh in sp["shapes"]],
                steps=[int(x) for x in sp["steps"]],
            )["sha256"]
        if sp["species_id"] == "R110-S01":
            rep = core.canonicalize_species(
                rule=110,
                background=bg110_collision,
                q=int(sp["q"]),
                d=int(sp["e"]),
                shapes=[tuple(int(o) for o in sh) for sh in sp["shapes"]],
                steps=[int(x) for x in sp["steps"]],
            )
            coll_q4_sha = rep["sha256"]
        if sp["species_id"] == "R110-S02":
            rep = core.canonicalize_species(
                rule=110,
                background=bg110_collision,
                q=int(sp["q"]),
                d=int(sp["e"]),
                shapes=[tuple(int(o) for o in sh) for sh in sp["shapes"]],
                steps=[int(x) for x in sp["steps"]],
            )
            coll_q30_sha = rep["sha256"]

    cat_s01_cid = sha_to_id[cat_s01_sha]
    coll_s05_cid = collision_to_canonical["R110-S05"]
    q4_cid = sha_to_id[coll_q4_sha]
    q30_cid = sha_to_id[coll_q30_sha]
    catalog_canonical_set = set(catalog_to_canonical.values())
    catalog_only = sorted(
        cid
        for cid, labels in canonical_to_round11.items()
        if labels.get("catalog_rule110") and not any(
            k.startswith("collision_") for k in labels
        )
    )
    collision_only = sorted(
        cid
        for cid, labels in canonical_to_round11.items()
        if any(k.startswith("collision_") for k in labels)
        and not labels.get("catalog_rule110")
    )
    mismatch_witnesses = {
        "catalog_S01_equals_collision_R110_S05": {
            "catalog_id": "S01",
            "collision_id": "R110-S05",
            "catalog_canonical_id": cat_s01_cid,
            "collision_canonical_id": coll_s05_cid,
            "equal": cat_s01_cid == coll_s05_cid,
        },
        "q4_e_minus2_species_absent_from_catalog": {
            "collision_id": "R110-S01",
            "canonical_id": q4_cid,
            "temporal_period_q": 4,
            "displacement_d": -2,
            "minimal_window_width": species_by_id[q4_cid][
                "minimal_window_width"
            ],
            "round11_catalog_id": None,
            "absent_from_catalog": q4_cid not in catalog_canonical_set,
        },
        "q30_e_minus8_species_absent_from_catalog": {
            "collision_id": "R110-S02",
            "canonical_id": q30_cid,
            "temporal_period_q": 30,
            "displacement_d": -8,
            "minimal_window_width": species_by_id[q30_cid][
                "minimal_window_width"
            ],
            "round11_catalog_id": None,
            "absent_from_catalog": q30_cid not in catalog_canonical_set,
        },
        "catalog_only_canonical_ids": catalog_only,
        "collision_only_canonical_ids": collision_only,
    }

    all_shape_ok = all(
        rec["checks"]["shapes_cyclic_match"] for rec in records.values()
    )
    all_width_ok = all(rec["checks"]["width_match"] for rec in records.values())
    all_steps_ok = all(rec["checks"]["steps_sum_d"] for rec in records.values())
    catalog_unique = len(set(catalog_to_canonical.values())) == len(
        catalog_to_canonical
    )
    collision_unique = len(set(collision_to_canonical.values())) == len(
        collision_to_canonical
    )
    checks = {
        "background_rule110_equal": background_checks[
            "rule110_catalog_vs_collision_equal"
        ],
        "shapes_cyclic_match_all": all_shape_ok,
        "width_match_all": all_width_ok,
        "steps_sum_d_all": all_steps_ok,
        "catalog_mapping_injective": catalog_unique,
        "collision_mapping_injective": collision_unique,
        "registry_min_prefix": registry["min_prefix"],
        "registry_prefix_length": registry["prefix_length"],
        "registry_collision_free": len(set(sha_to_id.values())) == len(sha_to_id),
        "catalog_s01_equals_collision_s05": mismatch_witnesses[
            "catalog_S01_equals_collision_R110_S05"
        ]["equal"],
        "q4_e_minus2_absent_from_catalog": mismatch_witnesses[
            "q4_e_minus2_species_absent_from_catalog"
        ]["absent_from_catalog"],
        "failures": sum(
            1
            for ok in (
                background_checks["rule110_catalog_vs_collision_equal"],
                all_shape_ok,
                all_width_ok,
                all_steps_ok,
                catalog_unique,
                collision_unique,
                len(set(sha_to_id.values())) == len(sha_to_id),
                mismatch_witnesses["catalog_S01_equals_collision_R110_S05"]["equal"],
                mismatch_witnesses["q4_e_minus2_species_absent_from_catalog"][
                    "absent_from_catalog"
                ],
            )
            if not ok
        ),
    }

    public = {
        "source_files": {
            CATALOG_PATH: catalog_meta,
            COLLISIONS_PATH: collisions_meta,
            CONSERVED_PATH: conserved_meta,
        },
        "background_checks": background_checks,
        "backgrounds": {
            "rule110_ether": bg110_collision,
            "rule54_background": bg54,
            "rule184_alternating": bg184_alt,
            "rule184_zero": bg184_zero,
        },
        "registry": {
            "min_prefix": registry["min_prefix"],
            "prefix_length": registry["prefix_length"],
            "species_count": registry["species_count"],
            "collisions_at_min_prefix": registry["collisions_at_min_prefix"],
            "collisions_resolved": registry["collisions_resolved"],
            "registry_sha256": registry["registry_sha256"],
            "id_by_sha256": sha_to_id,
        },
        "mapping_table": mapping_table,
        "catalog_to_canonical": {
            k: catalog_to_canonical[k] for k in sorted(catalog_to_canonical)
        },
        "collision_to_canonical": {
            k: collision_to_canonical[k] for k in sorted(collision_to_canonical)
        },
        "canonical_to_round11": {
            k: canonical_to_round11[k] for k in sorted(canonical_to_round11)
        },
        "mismatch_witnesses": mismatch_witnesses,
        "checks": checks,
    }
    internal = {
        "catalog_data": catalog,
        "collisions_data": collisions,
        "conserved_data": conserved,
        "species_by_canonical_id": species_by_id,
        "alignments_by_canonical_id": alignments_by_id,
        "bg110": bg110_collision,
        "bg54": bg54,
        "bg184_alt": bg184_alt,
        "bg184_zero": bg184_zero,
        "registry": registry,
    }
    return {"public": public, "internal": internal}


# ---------------------------------------------------------------------------
# Real-data Rule-110 language state and committed-table evaluator
# ---------------------------------------------------------------------------


REAL_CAPS = {
    "pair_domain": "approaching_only",
    "separation_scales": [0, 1],
    "horizon": 220,
    "max_keys": 2000,
    "q_max": 32,
    "width_max": 40,
    "arity3_probes": [],
    "ring_periods": 70,
    "initial_margin": 14,
    "verification_margin": 14,
    "backward_verify_steps": 6,
    "residual_window": 90,
    "residual_q_max": 30,
    "residual_min_checks": 15,
    "residual_span_max": 80,
}


def build_table_evaluator(recon: Dict) -> Dict:
    """Build the committed Round-11 Rule-110 collision-table evaluator."""
    collisions = recon["internal"]["collisions_data"]
    species_by_id = recon["internal"]["species_by_canonical_id"]
    coll_to_canon = recon["public"]["collision_to_canonical"]
    alignments_by_id = recon["internal"]["alignments_by_canonical_id"]

    def canonical_rep_for_round11(rid: str) -> Optional[Dict]:
        cid = coll_to_canon.get(rid)
        if cid is None:
            return None
        return species_by_id[cid]

    lookup: Dict[str, Dict] = {}
    duplicates: List[str] = []
    entries = collisions["rule110"]["collision_table"]["entries"]
    for entry in entries:
        al = entry["alignment_pair"]
        key = language.make_pair_key(
            coll_to_canon[entry["species_pair"][0]],
            coll_to_canon[entry["species_pair"][1]],
            al["left"]["phase"],
            al["left"]["anchor_residue"],
            al["right"]["phase"],
            al["right"]["anchor_residue"],
            int(entry["separation_scale"]),
            int(entry["horizon"]),
        )
        kstr = language.reaction_key_string(key)
        if kstr in lookup:
            duplicates.append(entry["tag"])
        kind = entry["outcome_kind"]
        outgoing_known = [
            coll_to_canon[x]
            for x in entry.get("outgoing_known_species_multiset", [])
        ]
        raw: Dict = {
            "key": key,
            "arity": 2,
            "incoming": key["species_pair"],
            "outgoing_known": sorted(outgoing_known),
            "residual": entry.get("residual", {}),
            "escape_witness": None,
            "emergent": None,
            "certificate": None,
            "committed_tag": entry["tag"],
        }
        if kind == "emergent_resolved":
            em = entry["outgoing_emergent"]
            rid = em["species_id"]
            rep = canonical_rep_for_round11(rid)
            if rep is None:
                raise RuntimeError(f"unmapped Round-11 emergent species {rid}")
            emergent_record = None
            for sp in collisions["rule110"]["collision_table"]["emergent_species"]:
                if sp["species_id"] == rid:
                    emergent_record = sp
                    break
            assert emergent_record is not None
            raw["outcome_kind"] = "emergent_resolved"
            raw["emergent"] = rep
            raw["alignments"] = emergent_record.get("alignments", [])
            raw["certificate"] = {
                "type": "round11_committed_persistence_certificate",
                "source": "experiments/round11_collisions/data/results.json",
                "emergent_species_id": rid,
                "persistence_validation": emergent_record.get(
                    "persistence_validation"
                ),
                "residual": entry.get("residual", {}),
            }
        elif kind in ("annihilation", "resolved_known", "non_colliding", "unresolved"):
            raw["outcome_kind"] = kind
        else:
            raise ValueError(f"unexpected committed outcome_kind {kind!r}")
        lookup[kstr] = raw

    def evaluator(state, key: Dict, caps: Dict) -> Dict:
        kstr = language.reaction_key_string(key)
        if kstr in lookup:
            return lookup[kstr]
        return {
            "key": key,
            "arity": int(key.get("arity", 2)),
            "outcome_kind": "unresolved",
            "incoming": language.key_participants(key),
            "outgoing_known": [],
            "emergent": None,
            "certificate": None,
            "residual": {
                "kind": "not_in_committed_table",
                "note": "declared key outside the Round-11 committed table",
            },
            "escape_witness": None,
        }

    return {
        "lookup": lookup,
        "entry_count": len(entries),
        "unique_key_count": len(lookup),
        "duplicate_tags": duplicates,
        "evaluator": evaluator,
    }


def build_real_language_states(recon: Dict) -> Dict:
    """Build the Round-11 Rule-110 input state and the direct-replay state."""
    collisions = recon["internal"]["collisions_data"]
    species_by_id = recon["internal"]["species_by_canonical_id"]
    alignments_by_id = recon["internal"]["alignments_by_canonical_id"]
    coll_to_canon = recon["public"]["collision_to_canonical"]
    bg110 = recon["internal"]["bg110"]

    table_species_ids = list(
        collisions["species_discovery"]["rule110"]["table_species_ids"]
    )
    all_species_ids = [
        sp["species_id"] for sp in collisions["species_discovery"]["rule110"]["species"]
    ]

    def make_state(rids: Sequence[str], origin_kind: str) -> language.LanguageState:
        species: Dict[str, Dict] = {}
        alignments: Dict[str, List[Dict]] = {}
        origins: Dict[str, Dict] = {}
        for rid in rids:
            cid = coll_to_canon[rid]
            species[cid] = species_by_id[cid]
            if cid in alignments_by_id:
                alignments[cid] = alignments_by_id[cid]
            origins[cid] = {
                "kind": origin_kind,
                "round11_committed_id": rid,
            }
        return language.LanguageState(
            rule=110,
            backgrounds=[bg110],
            species={sid: species[sid] for sid in sorted(species)},
            alignments={sid: alignments[sid] for sid in sorted(alignments)},
            reaction_table={},
            conservation_basis={},
            caps=dict(REAL_CAPS),
            provenance={
                "species_origins": {sid: origins[sid] for sid in sorted(origins)},
                "discovery_edges": [],
                "minimization_removed": {},
            },
        )

    return {
        "table_species_round11_ids": sorted(table_species_ids),
        "all_discovered_round11_ids": sorted(all_species_ids),
        "input_state": make_state(table_species_ids, "round11_committed_table_species"),
        "replay_state": make_state(all_species_ids, "round11_committed_discovered_species"),
    }


def matrix_rank(rows: Sequence[Sequence[Fraction]]) -> int:
    """Exact rational rank of a matrix (list of rows)."""
    if not rows:
        return 0
    mat = [[Fraction(x) for x in row] for row in rows]
    n_rows = len(mat)
    n_cols = len(mat[0])
    r = 0
    for c in range(n_cols):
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
        for i in range(r + 1, n_rows):
            if mat[i][c] != 0:
                f = mat[i][c]
                mat[i] = [a - f * b for a, b in zip(mat[i], mat[r])]
        r += 1
        if r == n_rows:
            break
    return r


def run_real_data_checks() -> Dict:
    """Build real Round-11 states, run Phi and verify exact matches."""
    recon = reconcile_round11()
    table_bundle = build_table_evaluator(recon)
    states = build_real_language_states(recon)
    evaluator = table_bundle["evaluator"]
    caps = dict(REAL_CAPS)

    input_state = states["input_state"]
    phi_a = language.phi(input_state, evaluator, caps=caps)
    phi_b = language.phi(input_state, evaluator, caps=caps)
    determinism_equal = language.state_hash(phi_a) == language.state_hash(phi_b)
    state_hashes = {
        "input_state_hash": language.state_hash(input_state),
        "phi_state_hash": language.state_hash(phi_a),
        "phi_repeat_state_hash": language.state_hash(phi_b),
        "phi_projection_hash": language.stabilized_projection_hash(phi_a),
    }
    species_before = sorted(input_state.species)
    species_after = sorted(phi_a.species)
    new_ids = sorted(set(species_after) - set(species_before))
    removed_ids = sorted(set(species_before) - set(species_after))
    inflation_ok = set(species_before) <= set(species_after)

    expected_new = sorted(
        recon["public"]["collision_to_canonical"][rid]
        for rid in ("R110-N01", "R110-N02", "R110-N03")
    )
    new_species_info = [
        {
            "canonical_id": sid,
            "q": phi_a.species[sid]["temporal_period_q"],
            "d": phi_a.species[sid]["displacement_d"],
            "width": phi_a.species[sid]["minimal_window_width"],
            "reduced_velocity": phi_a.species[sid]["reduced_velocity"],
            "round11_labels": recon["public"]["canonical_to_round11"][sid],
        }
        for sid in species_after
    ]

    outcome_counts: Dict[str, int] = {}
    subkind_counts: Dict[str, int] = {}
    for entry in phi_a.reaction_table.values():
        kind = entry["outcome_kind"]
        outcome_counts[kind] = outcome_counts.get(kind, 0) + 1
        sub = entry.get("outcome_subkind")
        if sub is not None:
            subkind_counts[sub] = subkind_counts.get(sub, 0) + 1

    committed_summary = recon["internal"]["collisions_data"]["rule110"][
        "collision_table"
    ]["summary"]["by_outcome_kind"]

    # Conservation nullspace validation against the committed Round-11 basis.
    committed_system = recon["internal"]["conserved_data"][
        "collision_table_linear_algebra"
    ]["rule110"]["count_system"]
    committed_basis = committed_system["basis_vectors"]
    committed_species_order = recon["internal"]["conserved_data"][
        "collision_table_linear_algebra"
    ]["rule110"]["species_order"]
    committed_rank = committed_system["rank"]
    committed_nullity = committed_system["nullity"]
    species_ids = phi_a.conservation_basis["variables"]
    idx = {sid: i for i, sid in enumerate(species_ids)}
    coll_to_canon = recon["public"]["collision_to_canonical"]
    committed_order_canonical = [coll_to_canon[rid] for rid in committed_species_order]
    if set(committed_order_canonical) != set(species_ids):
        raise RuntimeError("committed species order does not match closure species set")
    # Reorder committed basis vectors from committed variable order to our sorted order.
    order_perm = [committed_order_canonical.index(sid) for sid in species_ids]
    committed_basis_reordered = [
        [vec[j] for j in order_perm] for vec in committed_basis
    ]
    our_basis = phi_a.conservation_basis.get("basis_vectors_integer", [])
    our_basis_q = [
        [Fraction(x) for x in vec]
        for vec in phi_a.conservation_basis["basis_vectors"]
    ]
    committed_basis_q = [
        [Fraction(x) for x in vec] for vec in committed_basis_reordered
    ]
    row_checks = 0
    row_failures = 0
    for entry in phi_a.reaction_table.values():
        if entry["outcome_kind"] not in language.RESOLVED_KINDS:
            continue
        if any(sid not in idx for sid in entry.get("outgoing_species", [])):
            continue
        vec = [Fraction(0) for _ in species_ids]
        for sid in entry["incoming"]:
            vec[idx[sid]] -= 1
        for sid in entry["outgoing_species"]:
            vec[idx[sid]] += 1
        for cb in committed_basis_q:
            row_checks += 1
            if sum(a * b for a, b in zip(vec, cb)) != 0:
                row_failures += 1
    rank_ours = matrix_rank(our_basis_q)
    rank_committed = matrix_rank(committed_basis_q)
    rank_combined = matrix_rank(our_basis_q + committed_basis_q)
    basis_space_equal = (
        rank_ours == rank_committed == rank_combined == len(our_basis_q)
    )
    conservation_validation = {
        "our_variables": species_ids,
        "our_rank": phi_a.conservation_basis["rank"],
        "our_nullity": phi_a.conservation_basis["nullity"],
        "our_equations": phi_a.conservation_basis["equations"],
        "our_basis_vectors": our_basis,
        "committed_species_order": committed_species_order,
        "committed_species_order_canonical": committed_order_canonical,
        "committed_rank": committed_rank,
        "committed_nullity": committed_nullity,
        "committed_basis_vectors_in_committed_order": committed_basis,
        "committed_basis_vectors_reordered_to_our_variables": committed_basis_reordered,
        "committed_vectors_satisfy_all_our_resolved_rows": {
            "checks": row_checks,
            "failures": row_failures,
        },
        "basis_space_equal_to_committed": basis_space_equal,
        "rank_values_equal": (
            phi_a.conservation_basis["rank"] == committed_rank
            and phi_a.conservation_basis["nullity"] == committed_nullity
        ),
        "excluded_counts": phi_a.conservation_basis["excluded"],
        "note": "Round-11 conserved lane reported 353 equations (334 collision rows + 19 controls) with the same rank 7 / nullity 3; this lane uses the 334 collision rows only.",
    }

    # Provenance DAG validation.
    dag = phi_a.provenance["dag"]
    provenance_summary = {
        "species_origins_count": len(phi_a.provenance["species_origins"]),
        "discovery_edges_count": len(phi_a.provenance["discovery_edges"]),
        "dag_node_count": dag["node_count"],
        "dag_edge_count": dag["edge_count"],
        "dag_acyclic": dag["acyclic"],
        "dag_sha256": dag["dag_sha256"],
    }

    checks = {
        "table_entries": table_bundle["entry_count"],
        "table_unique_keys": table_bundle["unique_key_count"],
        "table_duplicate_tags": len(table_bundle["duplicate_tags"]),
        "phi_repeat_deterministic": determinism_equal,
        "species_inflation_S_subset_PhiS": inflation_ok,
        "removed_species_count": len(removed_ids),
        "new_species_equal_expected_emergent": new_ids == expected_new,
        "outcome_counts_match_committed": all(
            outcome_counts.get(k, 0) == committed_summary.get(k, 0)
            for k in set(outcome_counts) | set(committed_summary)
        ),
        "conservation_rank_nullity_match_committed": conservation_validation[
            "rank_values_equal"
        ],
        "conservation_basis_space_equal_committed": basis_space_equal,
        "conservation_row_failures": row_failures,
        "provenance_dag_acyclic": dag["acyclic"],
        "failures": sum(
            1
            for ok in (
                determinism_equal,
                inflation_ok,
                new_ids == expected_new,
                all(
                    outcome_counts.get(k, 0) == committed_summary.get(k, 0)
                    for k in set(outcome_counts) | set(committed_summary)
                ),
                conservation_validation["rank_values_equal"],
                basis_space_equal,
                row_failures == 0,
                dag["acyclic"],
            )
            if not ok
        ),
    }

    # Exact direct replays of selected committed collision entries.
    replay_state = states["replay_state"]
    collisions = recon["internal"]["collisions_data"]
    entries_by_tag = {
        e["tag"]: e for e in collisions["rule110"]["collision_table"]["entries"]
    }
    coll_to_canon = recon["public"]["collision_to_canonical"]
    replay_tags = [
        "R110-00001",
        "R110-00113",
        "R110-00137",
        "R110-00179",
    ]
    replays = []
    replay_failures = 0
    for tag in replay_tags:
        entry = entries_by_tag[tag]
        al = entry["alignment_pair"]
        key = language.make_pair_key(
            coll_to_canon[entry["species_pair"][0]],
            coll_to_canon[entry["species_pair"][1]],
            al["left"]["phase"],
            al["left"]["anchor_residue"],
            al["right"]["phase"],
            al["right"]["anchor_residue"],
            int(entry["separation_scale"]),
            int(entry["horizon"]),
        )
        outcome = collision.evaluate_collision_direct(replay_state, key, caps)
        expected_kind = entry["outcome_kind"]
        expected_emergent_id = (
            coll_to_canon[entry["outgoing_emergent"]["species_id"]]
            if entry["outcome_kind"] == "emergent_resolved"
            else None
        )
        got_emergent_id = (
            outcome["emergent"]["id"]
            if outcome.get("emergent") is not None
            else None
        )
        expected_outgoing = sorted(
            coll_to_canon[x]
            for x in entry.get("outgoing_known_species_multiset", [])
        )
        outgoing_match = (
            outcome["outgoing_known"] == expected_outgoing
        )
        emergent_match = got_emergent_id == expected_emergent_id
        kind_match = outcome["outcome_kind"] == expected_kind
        ok = kind_match and outgoing_match and emergent_match
        if not ok:
            replay_failures += 1
        replays.append(
            {
                "tag": tag,
                "committed_outcome_kind": expected_kind,
                "direct_outcome_kind": outcome["outcome_kind"],
                "kind_match": kind_match,
                "committed_outgoing_known": expected_outgoing,
                "direct_outgoing_known": outcome["outgoing_known"],
                "outgoing_match": outgoing_match,
                "committed_emergent_id": expected_emergent_id,
                "direct_emergent_id": got_emergent_id,
                "emergent_match": emergent_match,
                "collision_onset_t_committed": entry["collision_onset_t"],
                "collision_onset_t_direct": outcome["collision_onset_t"],
                "ring_size": outcome["ring_size"],
                "horizon": outcome["horizon"],
                "initial_anchors_direct": outcome[
                    "initial_anchors_relative_center"
                ],
                "initial_anchors_committed": entry[
                    "initial_anchors_relative_center"
                ],
                "residual_kind_committed": entry["residual"].get("kind"),
                "residual_kind_direct": outcome["residual"].get("kind"),
                "certificate": outcome.get("certificate"),
                "hashes": outcome["hashes"],
            }
        )

    checks["direct_replays_count"] = len(replays)
    checks["direct_replay_failures"] = replay_failures
    checks["failures"] += replay_failures

    real_results = {
        "caps": caps,
        "input_state": {
            "species_ids": species_before,
            "species_count": len(species_before),
            "species_inflation_S_subset_PhiS": inflation_ok,
            "removed_species_ids": removed_ids,
        },
        "phi_state": {
            "species_ids": species_after,
            "species_count": len(species_after),
            "new_species_ids": new_ids,
            "new_species_expected_from_committed_emergent": expected_new,
            "new_species_equal_expected": new_ids == expected_new,
            "species": new_species_info,
            "outcome_counts": {k: outcome_counts[k] for k in sorted(outcome_counts)},
            "outcome_subkind_counts": {
                k: subkind_counts[k] for k in sorted(subkind_counts)
            },
            "committed_outcome_counts": {
                k: committed_summary[k] for k in sorted(committed_summary)
            },
            "reaction_table_entries": len(phi_a.reaction_table),
            "reaction_table_sha256": core.sha256_json(
                {
                    k: language._outcome_projection(phi_a.reaction_table[k])
                    for k in sorted(phi_a.reaction_table)
                }
            ),
            "state_hashes": state_hashes,
        },
        "phi_determinism": {
            "repeat_equal": determinism_equal,
            "state_hash": state_hashes["phi_state_hash"],
            "repeat_state_hash": state_hashes["phi_repeat_state_hash"],
        },
        "conservation_validation": conservation_validation,
        "provenance_summary": provenance_summary,
        "direct_replays": replays,
        "checks": checks,
    }
    return {
        "results": real_results,
        "phi_state": phi_a,
        "input_state": input_state,
        "recon": recon,
        "table_bundle": table_bundle,
        "states": states,
    }
