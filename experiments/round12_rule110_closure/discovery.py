"""Rule-derived ether discovery, bounded seed scans and Round-11 reconciliation.

Lane ``rule110-closure``.  Everything is derived from the ECA rule alone or
from committed Round-11 JSON treated as data (source path + SHA-256 recorded).
No glider shape or species ID is hardcoded.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from . import closure, collisions, core

ROOT = Path(__file__).resolve().parents[2]

CATALOG_PATH = "experiments/round11_rule110_catalog/data/results.json"
COLLISIONS_PATH = "experiments/round11_collisions/data/results.json"
CONSERVED_PATH = "experiments/round11_conserved/data/results.json"
A1_RESULTS_PATH = "experiments/round12_closure_model/data/results.json"

SMALL_SCAN_CAPS = {
    "ring_periods": 20,
    "seed_len_max": 6,
    "horizon": 80,
    "q_max": 8,
    "min_checks": 20,
    "span_max": 40,
    "t0_max": 15,
}

WIDE_SCAN_CAPS = {
    "ring_periods": 32,
    "horizon": 120,
    "q_max": 30,
    "min_checks": 20,
    "span_max": 50,
    "t0_max": 20,
    "lcg_trials": 4096,
    "lcg_seed": 777,
    "lcg_stride": 1,
    "lcg_max_seed_len": 24,
    "lcg_bits_seed": 1000,
}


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


# ---------------------------------------------------------------------------
# Ether discovery from the rule alone
# ---------------------------------------------------------------------------


def discover_ether(rule: int, p_max: int = 14) -> Dict:
    """Enumerate all pure-shift backgrounds with minimal spatial period <= p_max.

    Selection rule (declared): maximal ``p``, then maximal temporal period
    ``L``, then lexicographically smallest canonical word cycle.  Exact integer
    arithmetic; no seed or shape input.
    """
    candidates: Dict[str, Dict] = {}
    words_enumerated = 0
    primitive_words = 0
    pure_shift_hits = 0
    for p in range(1, int(p_max) + 1):
        for bits in range(1 << p):
            words_enumerated += 1
            word = core.int_to_word(bits, p)
            if core.minimal_spatial_period(word) != p:
                continue
            primitive_words += 1
            nxt = core.int_to_word(core.step_ring(bits, rule, p), p)
            s_found = None
            for s in range(p):
                if core.shift_word(word, s) == nxt:
                    s_found = s
                    break
            if s_found is None:
                continue
            pure_shift_hits += 1
            bg = core.canonicalize_background_from_pure_shift(rule, word, s_found)
            sha = bg["canonical_sha256"]
            if sha not in candidates:
                candidates[sha] = {
                    "canonical_sha256": sha,
                    "p": bg["p"],
                    "L": bg["L"],
                    "pure_shift": bg["pure_shift"],
                    "shift_s": bg["shift_s"],
                    "shift_s_signed": core.signed_shift(bg["shift_s"], bg["p"]),
                    "canonical_words": bg["canonical_words"],
                    "witness_word": word,
                    "witness_s": s_found,
                    "orbit_words": core.orbit_words_from_pure_shift(
                        bg["canonical_words"][0], int(bg["shift_s"])
                    ),
                }
    ordered = [candidates[k] for k in sorted(candidates)]
    if not ordered:
        raise RuntimeError(f"no pure-shift background found for rule {rule} p_max={p_max}")
    selected = min(
        ordered,
        key=lambda c: (-int(c["p"]), -int(c["L"]), c["canonical_words"][0]),
    )
    bg = core.canonicalize_background_orbit(rule, selected["canonical_words"])
    return {
        "rule": int(rule),
        "p_max": int(p_max),
        "enumeration": {
            "words_enumerated": words_enumerated,
            "primitive_words": primitive_words,
            "pure_shift_hits": pure_shift_hits,
            "distinct_pure_shift_orbits": len(ordered),
        },
        "pure_shift_census": [
            {
                "p": c["p"],
                "L": c["L"],
                "shift_s": c["shift_s"],
                "shift_s_signed": c["shift_s_signed"],
                "canonical_word": c["canonical_words"][0],
                "canonical_sha256": c["canonical_sha256"],
            }
            for c in ordered
        ],
        "selection_rule": "maximal p, then maximal L, then lexicographically smallest canonical word cycle",
        "selected": {
            "p": int(bg["p"]),
            "L": int(bg["L"]),
            "pure_shift": bool(bg["pure_shift"]),
            "shift_s_raw": int(bg["shift_s"]),
            "shift_s_signed": core.signed_shift(int(bg["shift_s"]), int(bg["p"])),
            "word": bg["canonical_words"][0],
            "canonical_words": bg["canonical_words"],
            "canonical_sha256": bg["canonical_sha256"],
        },
        "background": bg,
    }


# ---------------------------------------------------------------------------
# Bounded seed/defect discovery from the rule alone
# ---------------------------------------------------------------------------


def discover_initial_species_rule_only(rule: int, background: Dict) -> Dict:
    """Two-stage bounded seed scan (exhaustive small + deterministic LCG wide).

    Returns the union of small-stage species and at most one additional species
    per previously unseen reduced velocity from the wide stage (deterministic
    tie-break), matching the declared bounded discovery protocol.
    """
    small_caps = dict(SMALL_SCAN_CAPS)
    small = collisions.bounded_localized_species_scan(rule, background, small_caps)

    p = int(background["p"])
    wide_caps = dict(WIDE_SCAN_CAPS)
    seed_iter = collisions.lcg_seeds(wide_caps, p)
    wide = collisions.bounded_localized_species_scan(
        rule, background, wide_caps, seed_iter=seed_iter
    )

    def prim(rep: Dict) -> Tuple[int, int]:
        fr = Fraction(int(rep["displacement_d"]), int(rep["temporal_period_q"]))
        return (fr.numerator, fr.denominator)

    seen_prim = {prim(rep) for rep in small["species"].values()}
    extra_by_prim: Dict[Tuple[int, int], Tuple[Tuple, Dict, Dict]] = {}
    for sid, rep in wide["species"].items():
        key = prim(rep)
        if key in seen_prim:
            continue
        w = wide["witnesses"][sid]
        sort_key = (
            int(rep["minimal_window_width"]),
            int(rep["temporal_period_q"]),
            max(len(sh) for sh in rep["canonical_shape_cycle"]),
            tuple(tuple(sh) for sh in rep["canonical_shape_cycle"]),
            w["seed_len"],
            w["seed_offset"],
            w["seed_bits_int"],
        )
        if key not in extra_by_prim or sort_key < extra_by_prim[key][0]:
            extra_by_prim[key] = (sort_key, rep, w)

    initial: Dict[str, Dict] = {}
    provenance: Dict[str, Dict] = {}
    for sid, rep in sorted(small["species"].items()):
        initial[sid] = rep
        provenance[sid] = {"stage": "exhaustive_small_seed", "witness": small["witnesses"][sid]}
    for key in sorted(extra_by_prim):
        _sk, rep, witness = extra_by_prim[key]
        sid = rep["id"]
        if sid not in initial:
            initial[sid] = rep
            provenance[sid] = {"stage": "lcg_wide_seed", "witness": witness}
    return {
        "small_scan": {
            "caps": small["caps"],
            "seeds_tested": small["seeds_tested"],
            "seeds_accepted": small["seeds_accepted"],
            "seeds_empty_at_T": small["seeds_empty_at_T"],
            "species_count": small["species_count"],
            "species_ids": small["species_ids"],
            "witnesses": small["witnesses"],
        },
        "wide_scan": {
            "caps": wide["caps"],
            "lcg_parameters": {
                k: wide_caps[k]
                for k in (
                    "lcg_trials",
                    "lcg_seed",
                    "lcg_stride",
                    "lcg_max_seed_len",
                    "lcg_bits_seed",
                )
            },
            "seeds_tested": wide["seeds_tested"],
            "seeds_accepted": wide["seeds_accepted"],
            "seeds_empty_at_T": wide["seeds_empty_at_T"],
            "species_count": wide["species_count"],
            "species_ids": wide["species_ids"],
            "witnesses": wide["witnesses"],
        },
        "initial_species": {sid: initial[sid] for sid in sorted(initial)},
        "initial_species_ids": sorted(initial),
        "initial_species_provenance": provenance,
        "initial_species_count": len(initial),
    }


# ---------------------------------------------------------------------------
# Round-11 committed-data refresh and cross-lane reconciliation
# ---------------------------------------------------------------------------


def _catalog_entry_anchor_steps(entry: Dict) -> Tuple[List[int], List[int]]:
    q = int(entry["q"])
    d = int(entry["d"])
    offsets = [int(x) for x in entry["window_offsets_by_phase"]]
    if len(offsets) != q:
        raise ValueError("window_offsets_by_phase length must equal q")
    states = {int(st["phase"]): st for st in entry["object_phase_states"]}
    if len(states) != q:
        raise ValueError("object_phase_states must cover every phase")
    mins = [min(int(o) for o in states[r]["defect_offsets_in_window"]) for r in range(q)]
    anchors = [offsets[r] + mins[r] for r in range(q)]
    steps = [anchors[r + 1] - anchors[r] for r in range(q - 1)]
    steps.append(anchors[0] + d - anchors[q - 1])
    if sum(steps) != d:
        raise ValueError("derived anchor steps do not sum to displacement d")
    return steps, anchors


def _replay_witness_seed(
    rule: int, background: Dict, witness: Dict, q: int, e: int, t0: int
) -> Dict:
    """Replay a committed seed witness and derive its rigid cycle exactly."""
    p = int(background["p"])
    n = int(witness["ring_size"])
    T = int(witness["horizon"])
    if n % p != 0:
        raise ValueError("witness ring size must be a multiple of p")
    center = n // 2
    length = int(witness["seed_len"])
    offset = int(witness["seed_offset"])
    bits = int(witness["seed_bits_int"])
    B = core.background_rows(background, n, T)
    base = B[0]
    pos = center + offset
    block_mask = ((1 << length) - 1) << pos
    init = (base & ~block_mask) | (bits << pos)
    cur = init
    D: List[int] = [init ^ base]
    for t in range(T):
        cur = core.step_ring(cur, rule, n)
        D.append(cur ^ B[t + 1])
    checks = 0
    failures = 0
    for t in range(t0, T - q + 1):
        checks += 1
        if core.shift_int(D[t], e, n) != D[t + q]:
            failures += 1
    raw_supports = [core.offsets_from_int(D[t0 + r]) for r in range(q)]
    anchors = [supp[0] for supp in raw_supports]
    shapes = [tuple(o - anchors[r] for o in raw_supports[r]) for r in range(q)]
    steps = [anchors[r + 1] - anchors[r] for r in range(q - 1)]
    steps.append(anchors[0] + e - anchors[q - 1])
    rep = core.canonicalize_species(
        rule=rule, background=background, q=q, d=e, shapes=shapes, steps=steps
    )
    return {
        "rep": rep,
        "rigidity_checks": checks,
        "rigidity_failures": failures,
        "t0": t0,
        "q": q,
        "e": e,
        "ring_size": n,
        "horizon": T,
    }


def refresh_and_reconcile_rule110(rule: int, background: Dict) -> Dict:
    """Canonicalize Round-11 Rule-110 species, refresh by witness replay and
    compare canonical IDs with lane A1's mapping table and the Round-11 catalog.
    """
    catalog, catalog_meta = load_committed_json(CATALOG_PATH)
    coll, coll_meta = load_committed_json(COLLISIONS_PATH)
    conserved, cons_meta = load_committed_json(CONSERVED_PATH)

    # ---- Rule-110 collision species and emergent species ----
    coll_species_raw = coll["species_discovery"]["rule110"]["species"]
    coll_emergent_raw = coll["rule110"]["collision_table"]["emergent_species"]

    def canon_from_shapes(sp: Dict) -> Dict:
        return core.canonicalize_species(
            rule=rule,
            background=background,
            q=int(sp["q"]),
            d=int(sp["e"]),
            shapes=[tuple(int(o) for o in sh) for sh in sp["shapes"]],
            steps=[int(x) for x in sp["steps"]],
        )

    mapping_rows: List[Dict] = []
    tagged = [(sp, "discovered_species") for sp in coll_species_raw] + [
        (sp, "emergent_species") for sp in coll_emergent_raw
    ]
    for sp, kind_label in tagged:
        rep = canon_from_shapes(sp)
        row = {
            "round11_collision_id": sp["species_id"],
            "kind": kind_label,
            "canonical_id": rep["id"],
            "canonical_sha256": rep["sha256"],
            "q": rep["temporal_period_q"],
            "d": rep["displacement_d"],
            "width": rep["minimal_window_width"],
            "reduced_velocity": rep["reduced_velocity"],
        }
        mapping_rows.append(row)
        if "witness" in sp:
            replayed = _replay_witness_seed(
                rule,
                background,
                sp["witness"],
                int(sp["q"]),
                int(sp["e"]),
                int(sp["witness"]["t0"]),
            )
            row["witness_replay"] = {
                "canonical_id": replayed["rep"]["id"],
                "id_match": replayed["rep"]["id"] == rep["id"],
                "sha_match": replayed["rep"]["sha256"] == rep["sha256"],
                "rigidity_checks": replayed["rigidity_checks"],
                "rigidity_failures": replayed["rigidity_failures"],
                "witness_seed_len": sp["witness"]["seed_len"],
                "witness_seed_offset": sp["witness"]["seed_offset"],
                "witness_seed_word": sp["witness"]["seed_word"],
                "witness_t0": sp["witness"]["t0"],
                "witness_ring_size": sp["witness"]["ring_size"],
                "witness_horizon": sp["witness"]["horizon"],
            }
        if "alignments" in sp:
            al = collisions.find_alignments(rule, background, rep)
            committed_al = sorted(
                [(int(a["phase"]), int(a["anchor_residue"])) for a in sp["alignments"]]
            )
            computed_al = sorted((int(a["phase"]), int(a["anchor_residue"])) for a in al)
            row["alignments_match_committed"] = committed_al == computed_al
            row["alignment_count"] = len(al)

    # ---- Round-11 catalogue entries ----
    catalog_rows: List[Dict] = []
    catalog_ids: Dict[str, str] = {}
    for entry in catalog["catalogue"]:
        q = int(entry["q"])
        d = int(entry["d"])
        steps, _anchors = _catalog_entry_anchor_steps(entry)
        shapes = [tuple(int(o) for o in sh) for sh in entry["canonical_shape_cycle"]]
        rep = core.canonicalize_species(
            rule=rule,
            background=background,
            q=q,
            d=d,
            shapes=shapes,
            steps=steps,
        )
        catalog_ids[entry["id"]] = rep["sha256"]
        catalog_rows.append(
            {
                "round11_catalog_id": entry["id"],
                "canonical_id": rep["id"],
                "canonical_sha256": rep["sha256"],
                "q": rep["temporal_period_q"],
                "d": rep["displacement_d"],
                "width": rep["minimal_window_width"],
            }
        )

    # Cross-lane comparison with lane A1 mapping table (read as data).
    a1, a1_meta = load_committed_json(A1_RESULTS_PATH)
    a1_map_by_coll = {}
    a1_map_by_catalog = {}
    for row in a1.get("round11_reconciliation", {}).get("mapping_table", []):
        for rid in row.get("round11_collision_ids", []):
            a1_map_by_coll[rid] = row["canonical_id"]
        for cid in row.get("round11_catalog_ids", []):
            a1_map_by_catalog[cid] = row["canonical_id"]
    cross_lane_checks = []
    for row in mapping_rows:
        rid = row.get("round11_collision_id")
        if rid and rid in a1_map_by_coll:
            cross_lane_checks.append(
                {
                    "label": rid,
                    "ours": row["canonical_id"],
                    "lane_a1": a1_map_by_coll[rid],
                    "match": row["canonical_id"] == a1_map_by_coll[rid],
                }
            )
    for row in catalog_rows:
        cid = row["round11_catalog_id"]
        if cid in a1_map_by_catalog:
            cross_lane_checks.append(
                {
                    "label": cid,
                    "ours": row["canonical_id"],
                    "lane_a1": a1_map_by_catalog[cid],
                    "match": row["canonical_id"] == a1_map_by_catalog[cid],
                }
            )

    coll_to_canonical = {
        row["round11_collision_id"]: row["canonical_id"] for row in mapping_rows
    }
    catalog_to_canonical = {
        row["round11_catalog_id"]: row["canonical_id"] for row in catalog_rows
    }
    canonical_catalog_set = set(catalog_to_canonical.values())
    canonical_coll_set = set(coll_to_canonical.values())

    mismatch = {
        "catalog_S01_equals_collision_R110_S05": {
            "catalog_id": "S01",
            "collision_id": "R110-S05",
            "catalog_canonical_id": catalog_to_canonical.get("S01"),
            "collision_canonical_id": coll_to_canonical.get("R110-S05"),
            "equal": catalog_to_canonical.get("S01")
            == coll_to_canonical.get("R110-S05"),
        },
        "q4_e_minus2_absent_from_catalog": {
            "collision_id": "R110-S01",
            "canonical_id": coll_to_canonical.get("R110-S01"),
            "absent_from_catalog": coll_to_canonical.get("R110-S01")
            not in canonical_catalog_set,
        },
        "q30_e_minus8_absent_from_catalog": {
            "collision_id": "R110-S02",
            "canonical_id": coll_to_canonical.get("R110-S02"),
            "absent_from_catalog": coll_to_canonical.get("R110-S02")
            not in canonical_catalog_set,
        },
        "catalog_only_canonical_ids": sorted(canonical_catalog_set - canonical_coll_set),
        "collision_only_canonical_ids": sorted(canonical_coll_set - canonical_catalog_set),
    }

    witness_rows = [r for r in mapping_rows if "witness_replay" in r]
    checks = {
        "mapping_rows": len(mapping_rows),
        "catalog_rows": len(catalog_rows),
        "witness_replays": len(witness_rows),
        "witness_replay_id_matches": sum(
            1 for r in witness_rows if r["witness_replay"]["id_match"]
        ),
        "witness_rigidity_failures": sum(
            r["witness_replay"]["rigidity_failures"] for r in witness_rows
        ),
        "alignment_matches": sum(
            1 for r in mapping_rows if r.get("alignments_match_committed") is True
        ),
        "alignment_mismatches": sum(
            1 for r in mapping_rows if r.get("alignments_match_committed") is False
        ),
        "cross_lane_a1_checks": len(cross_lane_checks),
        "cross_lane_a1_mismatches": sum(1 for c in cross_lane_checks if not c["match"]),
        "catalog_S01_equals_collision_R110_S05": mismatch[
            "catalog_S01_equals_collision_R110_S05"
        ]["equal"],
        "q4_e_minus2_absent_from_catalog": mismatch[
            "q4_e_minus2_absent_from_catalog"
        ]["absent_from_catalog"],
        "q30_e_minus8_absent_from_catalog": mismatch[
            "q30_e_minus8_absent_from_catalog"
        ]["absent_from_catalog"],
    }
    checks["failures"] = sum(
        1
        for ok in (
            checks["witness_rigidity_failures"] == 0,
            checks["witness_replay_id_matches"] == checks["witness_replays"],
            checks["alignment_mismatches"] == 0,
            checks["cross_lane_a1_mismatches"] == 0,
            checks["catalog_S01_equals_collision_R110_S05"],
            checks["q4_e_minus2_absent_from_catalog"],
            checks["q30_e_minus8_absent_from_catalog"],
        )
        if not ok
    )

    return {
        "source_files": {
            CATALOG_PATH: catalog_meta,
            COLLISIONS_PATH: coll_meta,
            CONSERVED_PATH: cons_meta,
            A1_RESULTS_PATH: a1_meta,
        },
        "mapping_rows": mapping_rows,
        "catalog_rows": catalog_rows,
        "coll_to_canonical": {
            k: coll_to_canonical[k] for k in sorted(coll_to_canonical)
        },
        "catalog_to_canonical": {
            k: catalog_to_canonical[k] for k in sorted(catalog_to_canonical)
        },
        "cross_lane_a1_checks": cross_lane_checks,
        "mismatch_witnesses": mismatch,
        "checks": checks,
        "round11_collision_summary": coll["summary"].get("rule110_outcome_counts"),
        "round11_conserved_summary": {
            "rule110_count_nullity": conserved["summary"]["by_rule"]["rule110"]["count_nullity"],
            "rule110_count_velocity_nullity": conserved["summary"]["by_rule"]["rule110"]["count_velocity_nullity"],
            "rule110_testable_collision_entries": conserved["summary"]["by_rule"]["rule110"]["testable_collision_entries"],
            "rule110_unresolved_entries_excluded": conserved["summary"]["by_rule"]["rule110"]["unresolved_entries_excluded"],
        },
    }


# ---------------------------------------------------------------------------
# Negative controls and aliasing / re-ID checks
# ---------------------------------------------------------------------------


CONTROL_SCAN_CAPS = {
    "ring_periods": 40,
    "seed_len_max": 2,
    "horizon": 12,
    "q_max": 4,
    "min_checks": 4,
    "span_max": 4,
    "t0_max": 2,
}


def negative_control_scans() -> Dict:
    """Bounded vacuous controls on rules 0, 255, 90, 30 and positive Rule 184."""
    out: Dict = {"scan_caps": dict(CONTROL_SCAN_CAPS), "rules": {}}
    for rule in (0, 255, 90, 30):
        eth = discover_ether(rule, p_max=4)
        bg = eth["background"]
        scan = collisions.bounded_localized_species_scan(rule, bg, CONTROL_SCAN_CAPS)
        out["rules"][str(rule)] = {
            "selected_background": {
                "p": bg["p"],
                "L": bg["L"],
                "canonical_words": bg["canonical_words"],
                "shift_s": bg["shift_s"],
            },
            "seeds_tested": scan["seeds_tested"],
            "seeds_accepted": scan["seeds_accepted"],
            "species_count": scan["species_count"],
            "species_ids": scan["species_ids"],
            "vacuous_within_caps": scan["species_count"] == 0,
        }
    bg184 = core.canonicalize_background_from_pure_shift(184, "0", 0)
    scan184 = collisions.bounded_localized_species_scan(184, bg184, CONTROL_SCAN_CAPS)
    out["rule184_zero_background_positive_control"] = {
        "selected_background": {
            "p": bg184["p"],
            "L": bg184["L"],
            "canonical_words": bg184["canonical_words"],
            "shift_s": bg184["shift_s"],
        },
        "seeds_tested": scan184["seeds_tested"],
        "seeds_accepted": scan184["seeds_accepted"],
        "species_count": scan184["species_count"],
        "species_ids": scan184["species_ids"],
        "non_vacuous": scan184["species_count"] >= 1,
        "species": {
            sid: {
                "q": rep["temporal_period_q"],
                "d": rep["displacement_d"],
                "width": rep["minimal_window_width"],
                "reduced_velocity": rep["reduced_velocity"],
            }
            for sid, rep in sorted(scan184["species"].items())
        },
    }
    out["vacuous_all"] = all(
        v["vacuous_within_caps"] for v in out["rules"].values()
    )
    out["positive_control_non_vacuous"] = out[
        "rule184_zero_background_positive_control"
    ]["non_vacuous"]
    return out


def aliasing_and_reid_checks(
    rule: int,
    background: Dict,
    species: Dict[str, Dict],
    registry_species: Sequence[Dict],
) -> Dict:
    """Determinism, invariance, reflection non-symmetry and registry checks."""
    checks: List[Dict] = []

    def add(name: str, passed: bool, detail: Optional[Dict] = None) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail or {}})

    # 1. Canonicalization idempotence for every species seen.
    idem_ok = True
    for sid in sorted(species):
        rep = species[sid]
        again = core.recanonicalize_species(rep)
        if again["id"] != sid or again["sha256"] != rep["sha256"]:
            idem_ok = False
    add("recanonicalization_idempotent_all_species", idem_ok, {"species": len(species)})

    # 2. Spatial translation invariance (shift all support offsets by k).
    sample_sid = sorted(species)[0] if species else None
    if sample_sid is not None:
        rep = species[sample_sid]
        k = 3
        shifted_shapes = [
            [int(o) + k for o in sh] for sh in rep["canonical_shape_cycle"]
        ]
        again = core.canonicalize_species(
            rule=rule,
            background=background,
            q=rep["temporal_period_q"],
            d=rep["displacement_d"],
            shapes=shifted_shapes,
            steps=rep["canonical_anchor_steps"],
        )
        add(
            "spatial_translation_invariance",
            again["id"] == rep["id"],
            {"species": sample_sid, "shift": k, "shifted_id": again["id"]},
        )
        # 3. Temporal phase rotation invariance.
        r = 1 % int(rep["temporal_period_q"])
        rot_shapes = rep["canonical_shape_cycle"][r:] + rep["canonical_shape_cycle"][:r]
        rot_steps = rep["canonical_anchor_steps"][r:] + rep["canonical_anchor_steps"][:r]
        again = core.canonicalize_species(
            rule=rule,
            background=background,
            q=rep["temporal_period_q"],
            d=rep["displacement_d"],
            shapes=rot_shapes,
            steps=rot_steps,
        )
        add(
            "temporal_phase_rotation_invariance",
            again["id"] == rep["id"],
            {"species": sample_sid, "rotation": r, "rotated_id": again["id"]},
        )

    # 4. Background orbit rotation invariance (temporal + spatial).
    words = list(background["canonical_words"])
    rotated = [
        core.shift_word(words[(i + 1) % len(words)], 1) for i in range(len(words))
    ]
    bg_rot = core.canonicalize_background_orbit(rule, rotated)
    add(
        "background_orbit_rotation_invariance",
        bg_rot["canonical_sha256"] == background["canonical_sha256"],
        {
            "original": background["canonical_sha256"],
            "rotated": bg_rot["canonical_sha256"],
        },
    )

    # 5. Reflection is not a symmetry of Rule 110.
    add(
        "rule110_reflection_not_symmetry",
        core.reflected_rule(110) == 124
        and not core.is_reflection_symmetric(110),
        {"reflected_rule": core.reflected_rule(110)},
    )
    if sample_sid is not None:
        rep = species[sample_sid]
        rejected = False
        try:
            core.canonicalize_species(
                rule=rule,
                background=background,
                q=rep["temporal_period_q"],
                d=rep["displacement_d"],
                shapes=rep["canonical_shape_cycle"],
                steps=rep["canonical_anchor_steps"],
                allow_reflection=True,
            )
        except ValueError:
            rejected = True
        add("reflection_quotient_rejected_on_rule110", rejected, {"species": sample_sid})

    # 6. Canonical-ID registry collision-free at declared prefix.
    registry = core.assign_id_registry(registry_species, min_prefix=12)
    distinct_sha = {core.species_sha256(rep) for rep in registry_species}
    add(
        "id_registry_collision_free",
        len(set(registry["id_by_sha256"].values())) == len(distinct_sha)
        and len(registry["id_by_sha256"]) == len(distinct_sha),
        {
            "species_count": registry["species_count"],
            "prefix_length": registry["prefix_length"],
            "collisions_at_min_prefix": len(registry["collisions_at_min_prefix"]),
        },
    )

    failures = sum(1 for c in checks if not c["passed"])
    return {
        "checks": checks,
        "registry": {
            "min_prefix": registry["min_prefix"],
            "prefix_length": registry["prefix_length"],
            "species_count": registry["species_count"],
            "registry_sha256": registry["registry_sha256"],
        },
        "failures": failures,
        "passed": failures == 0,
    }
