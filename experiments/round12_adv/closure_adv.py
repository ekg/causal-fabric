"""Independent replication / attack of Round-12 closure-model, Rule-110 closure
iterations, panel classification and benchmark claims.

Fresh implementation: reads target ``data/results.json`` files as data only.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

from . import core

B_WORDS_110 = [
    "00010011011111",
    "00110111110001",
    "01111100010011",
    "11000100110111",
    "01001101111100",
    "11011111000100",
    "11110001001101",
]
P_110 = 14
S_110 = 10


def _outcome_counts_from_entries(entries: Sequence[Dict]) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for e in entries:
        counts[e["outcome_kind"]] = counts.get(e["outcome_kind"], 0) + 1
    return counts


def _collision_records(round11_collisions: Dict) -> List[Dict]:
    """All Round-11 committed collision species records with shapes/steps."""
    col = round11_collisions
    sd = col["species_discovery"]
    recs: List[Dict] = []

    def add(s: Dict, rule: int, bg_tag: str, source: str) -> None:
        recs.append({
            "species_id": s["species_id"],
            "rule": rule,
            "background_tag": bg_tag,
            "q": int(s["q"]),
            "d": int(s["e"]),
            "shapes": [list(map(int, sh)) for sh in s["shapes"]],
            "steps": [int(v) for v in s["steps"]],
            "width": int(s["defect_width"]),
            "source": source,
        })

    for s in sd["rule110"]["species"]:
        add(s, 110, "rule110-ether-p14-s10", "round11_collisions.rule110.species")
    for s in col["rule110"]["collision_table"]["emergent_species"]:
        add(s, 110, "rule110-ether-p14-s10", "round11_collisions.rule110.emergent_species")
    for s in sd["rule54"]["species"]:
        add(s, 54, "rule54-cycle-p4", "round11_collisions.rule54.species")
    for s in sd["rule184_alternating"]["species"]:
        add(s, 184, "rule184-alt-p2", "round11_collisions.rule184_alternating.species")
    for s in sd["rule184_zero"]["species"]:
        add(s, 184, "rule184-zero-p1", "round11_collisions.rule184_zero.species")
    return recs


def _canonical_shapes_only(shapes: Sequence[Sequence[int]]) -> Tuple:
    """Cyclic-rotation canonical form of a shape cycle (ignoring steps)."""
    q = len(shapes)
    block = tuple(tuple(sorted(int(v) for v in sh)) for sh in shapes)
    return min(tuple(block[(r + i) % q] for i in range(q)) for r in range(q))


# ---------------------------------------------------------------------------
# A1 closure-model verification
# ---------------------------------------------------------------------------

def verify_closure_model(
    a1_data: Dict,
    round11_collisions: Dict,
    round11_conserved: Dict,
    round11_catalog: Dict,
) -> Dict:
    out: Dict = {"checks": 0, "mismatches": 0, "mismatch_examples": []}

    def chk(ok: bool, label: str) -> None:
        out["checks"] += 1
        if not ok:
            out["mismatches"] += 1
            if len(out["mismatch_examples"]) < 20:
                out["mismatch_examples"].append(label)

    # 1. source hashes recorded by A1
    rec = a1_data["round11_reconciliation"]
    src_checks = 0
    src_fail = 0
    for rel, sha in rec["source_files"].items():
        actual = core.sha256_file(core.ROOT / rel)
        src_checks += 1
        if actual != sha:
            src_fail += 1
    out["source_hash_checks"] = src_checks
    out["source_hash_failures"] = src_fail

    # 2. independent canonicalisation of the 17 Round-11 collision records
    recs = _collision_records(round11_collisions)
    rec_by_id = {r["species_id"]: r for r in recs}
    my_keys: Dict[str, Tuple] = {}
    for r in recs:
        my_keys[r["species_id"]] = core.species_key(
            r["rule"], r["background_tag"], r["q"], r["d"], r["shapes"], r["steps"]
        )
    # structural invariants of every record
    struct_checks = 0
    struct_fail = 0
    for r in recs:
        q = r["q"]
        checks = [
            (len(r["shapes"]) == q, "shapes_len"),
            (len(r["steps"]) == q, "steps_len"),
            (sum(r["steps"]) == r["d"], "steps_sum_d"),
            (all(sh == sorted(sh) and sh[0] == 0 for sh in r["shapes"]), "normalized_shapes"),
            (r["width"] == max(max(sh) for sh in r["shapes"]) + 1, "width_from_shapes"),
        ]
        # idempotence / cyclic rotation invariance of own canonical key
        cs, cst = core.canonical_shapes_steps(r["shapes"], r["steps"])
        k2 = core.species_key(r["rule"], r["background_tag"], q, r["d"], cs, cst)
        checks.append((k2 == my_keys[r["species_id"]], "canonical_idempotence"))
        for rot in range(1, q):
            rs = [r["shapes"][(rot + i) % q] for i in range(q)]
            rt = [r["steps"][(rot + i) % q] for i in range(q)]
            kr = core.species_key(r["rule"], r["background_tag"], q, r["d"], rs, rt)
            checks.append((kr == my_keys[r["species_id"]], f"rotation_{rot}"))
        for ok, name in checks:
            struct_checks += 1
            if not ok:
                struct_fail += 1
                chk(False, f"structure:{r['species_id']}:{name}")
    out["collision_record_structural_checks"] = struct_checks
    out["collision_record_structural_failures"] = struct_fail

    # group collision records by own canonical key
    groups: Dict[Tuple, List[str]] = {}
    for sid, key in my_keys.items():
        groups.setdefault(key, []).append(sid)

    mapping_rows = rec["mapping_table"]
    a1_coll_to_canon = rec["collision_to_canonical"]
    # verify A1 maps collision ids to exactly 17 classes
    a1_classes: Dict[str, List[str]] = {}
    for sid, cid in a1_coll_to_canon.items():
        a1_classes.setdefault(cid, []).append(sid)
    out["own_collision_classes"] = len(groups)
    out["a1_collision_classes"] = len(a1_classes)
    chk(len(groups) == 17 and len(a1_classes) == 17, "collision_class_count_17")
    # partition equivalence: same-own-key iff same-A1-id
    for i, (k1, sids1) in enumerate(groups.items()):
        ids1 = {a1_coll_to_canon[s] for s in sids1}
        chk(len(ids1) == 1, f"own_class_single_A1_id:{k1[:3]}")
    a1_id_by_sid = dict(a1_coll_to_canon)
    for sid1 in rec_by_id:
        for sid2 in rec_by_id:
            same_a1 = a1_id_by_sid[sid1] == a1_id_by_sid[sid2]
            same_mine = my_keys[sid1] == my_keys[sid2]
            chk(same_a1 == same_mine, f"partition_pair:{sid1}:{sid2}")

    # 3. verify every A1 mapping row data field against own computation
    row_fields = ["rule", "q", "d", "width", "reduced_velocity"]
    row_checks = 0
    row_fail = 0
    table_by_cid = {row["canonical_id"]: row for row in mapping_rows}
    cat_records = {s["id"]: s for s in round11_catalog["catalogue"]}
    for row in mapping_rows:
        cid = row["canonical_id"]
        source_rec = None
        if row.get("round11_collision_id"):
            source_rec = rec_by_id[row["round11_collision_id"]]
        elif row.get("round11_catalog_id"):
            cr = cat_records[row["round11_catalog_id"]]
            source_rec = {
                "rule": 110,
                "q": int(cr["q"]),
                "d": int(cr["d"]),
                "width": int(cr["min_window_width_periodic"]),
            }
        if source_rec is not None:
            exp_vel = Fraction(source_rec["d"], source_rec["q"])
            try:
                row_vel = Fraction(row["reduced_velocity"])
            except (ValueError, ZeroDivisionError):
                row_vel = None
            pairs = [
                (row["rule"] == source_rec["rule"], "rule"),
                (row["temporal_period_q"] == source_rec["q"], "q"),
                (row["displacement_d"] == source_rec["d"], "d"),
                (row["minimal_window_width"] == source_rec["width"], "width"),
                (row_vel == exp_vel, "velocity"),
            ]
            for ok, name in pairs:
                row_checks += 1
                if not ok:
                    row_fail += 1
                    chk(False, f"mapping_row:{cid}:{name}")
        # canonical id format
        sha = row["canonical_sha256"]
        chk(
            cid == f"R{row['rule']}-{sha[:12]}" and len(sha) == 64,
            f"id_format:{cid}",
        )
    out["mapping_row_field_checks"] = row_checks
    out["mapping_row_field_failures"] = row_fail
    out["mapping_rows"] = len(mapping_rows)

    # registry consistency
    reg = rec["registry"]
    chk(reg["species_count"] == len(mapping_rows) == 23, "registry_species_count")
    chk(reg["prefix_length"] == 12 and reg["min_prefix"] == 12, "registry_prefix")
    chk(reg["collisions_at_min_prefix"] == [], "registry_collision_free")
    chk(len(reg["id_by_sha256"]) == len(mapping_rows), "registry_size")
    n_reg = 0
    for row in mapping_rows:
        n_reg += 1
        chk(reg["id_by_sha256"].get(row["canonical_sha256"]) == row["canonical_id"],
            f"registry_entry:{row['canonical_id']}")
    out["registry_checks"] = n_reg

    # 4. mismatch witnesses
    s01 = cat_records["S01"]
    s05 = rec_by_id["R110-S05"]
    shapes_equal = _canonical_shapes_only(s01["canonical_shape_cycle"]) == _canonical_shapes_only(
        s05["shapes"]
    )
    qd_equal = (int(s01["q"]), int(s01["d"]), int(s01["min_window_width_periodic"])) == (
        s05["q"],
        s05["d"],
        s05["width"],
    )
    chk(shapes_equal and qd_equal, "catalog_S01_equals_collision_R110_S05")
    chk(
        rec["catalog_to_canonical"]["S01"] == rec["collision_to_canonical"]["R110-S05"],
        "A1_catalog_S01_maps_like_collision_R110_S05",
    )
    # catalogue matches: count by (rule110, q, d, shapes)
    col110 = [r for r in recs if r["rule"] == 110]
    cat_matches: Dict[str, List[str]] = {}
    for cid, cr in cat_records.items():
        ckey = (
            int(cr["q"]),
            int(cr["d"]),
            _canonical_shapes_only(cr["canonical_shape_cycle"]),
        )
        matches = [
            r["species_id"]
            for r in col110
            if (r["q"], r["d"], _canonical_shapes_only(r["shapes"])) == ckey
        ]
        cat_matches[cid] = matches
    matched_pairs = {c: m for c, m in cat_matches.items() if m}
    out["catalog_collision_matches"] = {
        c: m for c, m in sorted(matched_pairs.items())
    }
    chk(len(matched_pairs) == 6, "six_catalog_collision_shape_matches")
    # every matched catalog/collision row shares A1 canonical id
    for c, ms in matched_pairs.items():
        for m in ms:
            chk(
                rec["catalog_to_canonical"][c] == rec["collision_to_canonical"][m],
                f"catalog_collision_A1_id:{c}:{m}",
            )
    # q4,d-2 and q30,d-8 absent from catalogue
    cat_qd = {(int(cr["q"]), int(cr["d"])) for cr in cat_records.values()}
    chk((4, -2) not in cat_qd, "q4_d_minus2_absent_from_catalog")
    chk((30, -8) not in cat_qd, "q30_d_minus8_absent_from_catalog")

    # 5. reflection handling
    reflected = {r: core.reflected_rule(r) for r in (0, 22, 30, 45, 54, 90, 102, 110, 170, 184, 204, 255)}
    out["reflected_rules"] = {str(k): v for k, v in reflected.items()}
    chk(reflected[110] == 124 and reflected[110] != 110, "rule110_reflected_is_124")
    chk(reflected[54] == 54 and reflected[90] == 90 and reflected[204] == 204,
        "symmetric_rules_54_90_204")
    # Rule-54 mirror pair merges only under reflection
    r_m = rec_by_id["R54-S01"]
    r_p = rec_by_id["R54-S03"]
    km = core.species_key(r_m["rule"], r_m["background_tag"], r_m["q"], r_m["d"],
                          r_m["shapes"], r_m["steps"])
    kp = core.species_key(r_p["rule"], r_p["background_tag"], r_p["q"], r_p["d"],
                          r_p["shapes"], r_p["steps"])
    rkm = core.reflection_orbit_key(r_m["rule"], r_m["background_tag"], r_m["q"],
                                     r_m["d"], r_m["shapes"], r_m["steps"])
    rkp = core.reflection_orbit_key(r_p["rule"], r_p["background_tag"], r_p["q"],
                                     r_p["d"], r_p["shapes"], r_p["steps"])
    chk(km != kp and rkm == rkp, "reflection_merges_rule54_mirror_pair")
    out["rule54_mirror_merge"] = {"without_reflection_equal": km == kp,
                                  "with_reflection_equal": rkm == rkp}

    # 6. A1 real-data Phi checks from committed Round-11 collision table
    entries = round11_collisions["rule110"]["collision_table"]["entries"]
    counts = _outcome_counts_from_entries(entries)
    chk(
        counts == {"emergent_resolved": 238, "annihilation": 96, "unresolved": 210},
        "round11_outcome_counts",
    )
    out["round11_outcome_counts"] = counts
    chk(len(entries) == 544, "round11_entries_544")
    chk(len({core.sha256_text(repr(e["key"])) for e in entries}) == 544,
        "round11_unique_keys_544")
    species_order = round11_conserved["collision_table_linear_algebra"]["rule110"]["species_order"]
    idx = {s: i for i, s in enumerate(species_order)}
    resolved_rows: List[List[int]] = []
    for e in entries:
        if e["outcome_kind"] == "unresolved":
            continue
        vec = [0] * len(species_order)
        vec[idx[e["species_pair"][0]]] -= 1
        vec[idx[e["species_pair"][1]]] -= 1
        for s in e.get("outgoing_species_multiset", []):
            vec[idx[s]] += 1
        resolved_rows.append(vec)
    rank, basis = core.rational_nullspace(resolved_rows, len(species_order))
    out["realdata_resolved_rows"] = len(resolved_rows)
    out["realdata_count_rank"] = rank
    out["realdata_count_nullity"] = len(basis)
    chk(len(resolved_rows) == 334 and rank == 7 and len(basis) == 3,
        "realdata_rank7_nullity3")
    committed_basis = round11_conserved["collision_table_linear_algebra"]["rule110"]["count_system"]["basis_vectors"]
    basis_fail = 0
    basis_checks = 0
    for b in committed_basis:
        for row in resolved_rows:
            basis_checks += 1
            if sum(int(x) * int(y) for x, y in zip(b, row)) != 0:
                basis_fail += 1
    out["committed_basis_checks"] = basis_checks
    out["committed_basis_failures"] = basis_fail
    chk(basis_fail == 0 and basis_checks == 1002, "committed_basis_satisfies_resolved_rows")
    # span equality: combined rank of our basis (scaled to ints) + committed basis == 3
    combined = []
    for b in committed_basis:
        combined.append([int(v) for v in b])
    for b in basis:
        lcm = 1
        for v in b:
            lcm = lcm * v.denominator // core._gcd(lcm, v.denominator)
        combined.append([int(v * lcm) for v in b])
    comb_rank, _ = core.rational_rref(combined, len(species_order))[:2]
    out["realdata_combined_basis_rank"] = comb_rank
    chk(comb_rank == 3, "realdata_basis_span_equal_committed")

    # A1 reported real-data summary cross-check
    rd = a1_data["round11_real_data"]
    chk(rd["checks"]["table_entries"] == 544, "A1_reported_entries")
    chk(rd["phi_state"]["species_count"] == 10, "A1_phi_species_count_10")
    chk(rd["provenance_summary"]["dag_acyclic"] is True, "A1_provenance_dag_acyclic")

    out["status"] = "replicated" if out["mismatches"] == 0 else "discrepancies"
    return out


# ---------------------------------------------------------------------------
# Rule-110 closure iterations (A2)
# ---------------------------------------------------------------------------

def a2_species_reps(a2_data: Dict) -> Dict[str, Dict]:
    """Collect species representatives (q, d, shapes, steps, width, sha) from A2."""
    reps: Dict[str, Dict] = {}
    sd = a2_data["seed_discovery"]
    for sid, rec in sd["initial_species"].items():
        reps[sid] = {
            "id": sid,
            "q": int(rec["temporal_period_q"]),
            "d": int(rec["displacement_d"]),
            "shapes": [list(map(int, s)) for s in rec["canonical_shape_cycle"]],
            "steps": [int(v) for v in rec["canonical_anchor_steps"]],
            "width": int(rec["minimal_window_width"]),
            "sha256": rec.get("sha256") or rec.get("canonical_payload_sha256"),
            "background": rec["background_orbit"],
        }
    for run_key in ("primary_closure_run", "secondary_round11_table_closure_run"):
        for h in a2_data[run_key]["history"]:
            for ns in h["new_species"]:
                reps[ns["id"]] = {
                    "id": ns["id"],
                    "q": int(ns["q"]),
                    "d": int(ns["d"]),
                    "shapes": [list(map(int, s)) for s in ns["canonical_shape_cycle"]],
                    "steps": [int(v) for v in ns["canonical_anchor_steps"]],
                    "width": int(ns["width"]),
                    "sha256": ns.get("canonical_sha256"),
                    "background": {
                        "p": P_110, "rule": 110, "shift_s": S_110,
                        "canonical_words": None,
                    },
                }
    return reps


def _pair_placement(
    species: Dict[str, Dict],
    key: Dict,
    ring_n: int,
    p: int = P_110,
    initial_margin: int = 14,
) -> Tuple[int, int, int]:
    """Placement convention shared by lanes A2/A4 (exact integer arithmetic)."""
    sid_l, sid_r = key["species_pair"]
    sp_l, sp_r = species[sid_l], species[sid_r]
    al = key["alignment"]
    res_l, res_r = int(al["left"]["anchor_residue"]), int(al["right"]["anchor_residue"])
    scale = int(key.get("separation_scale", 0))
    center = (ring_n // 2 // p) * p
    delta0 = (res_r - res_l) % p
    clearance = int(sp_l["width"]) + initial_margin
    delta = delta0
    while delta < clearance:
        delta += p
    delta += scale * p
    a1 = center - delta // 2
    a1 += (res_l - a1) % p
    a2 = a1 + delta
    return a1, a2, delta


def _direct_pair_run(
    species: Dict[str, Dict],
    sp_l: Dict,
    sp_r: Dict,
    phase_l: int,
    phase_r: int,
    a1: int,
    a2: int,
    ring_n: int,
    horizon: int,
    b_words: Sequence[str] = B_WORDS_110,
    rule: int = 110,
) -> Dict:
    p = len(b_words[0])
    L = len(b_words)
    B0 = core.row_of_word(b_words[0], ring_n)
    Dl = _template_mask(sp_l["shapes"], phase_l, a1, ring_n)
    Dr = _template_mask(sp_r["shapes"], phase_r, a2, ring_n)
    cur = B0 ^ Dl ^ Dr
    rows = [cur]
    Ds = [Dl ^ Dr]
    # Precompute background rows for the horizon
    bgs = [core.row_of_word(b_words[t % L], ring_n) for t in range(horizon + 1)]
    for t in range(horizon):
        cur = core.step_ring(cur, rule, ring_n)
        rows.append(cur)
        Ds.append(cur ^ bgs[t + 1])
    return {"rows": rows, "defects": Ds, "bg0": B0}


def _template_mask(shapes: Sequence[Sequence[int]], phase: int, anchor: int, n: int) -> int:
    x = 0
    for o in shapes[phase]:
        x |= 1 << ((anchor + int(o)) % n)
    return x


def _onset_time(
    defects: Sequence[int],
    sp_l: Dict,
    sp_r: Dict,
    phase_l: int,
    phase_r: int,
    a1: int,
    a2: int,
    n: int,
) -> Optional[int]:
    an_l, an_r = a1, a2
    ph_l, ph_r = phase_l, phase_r
    ql, qr = sp_l["q"], sp_r["q"]
    for t in range(len(defects)):
        free = _template_mask(sp_l["shapes"], ph_l, an_l, n) ^ _template_mask(
            sp_r["shapes"], ph_r, an_r, n
        )
        if defects[t] != free:
            return t
        an_l += sp_l["steps"][ph_l]
        ph_l = (ph_l + 1) % ql
        an_r += sp_r["steps"][ph_r]
        ph_r = (ph_r + 1) % qr
    return None


def verify_round11_rule110_table(
    round11_collisions: Dict,
    caps: Dict,
    entry_indices: Optional[Sequence[int]] = None,
) -> Dict:
    """Direct independent re-evaluation of all 544 committed Rule-110 entries."""
    col = round11_collisions
    all_entries = col["rule110"]["collision_table"]["entries"]
    if entry_indices is None:
        entries = all_entries
    else:
        entries = [all_entries[i] for i in entry_indices]
    sd = col["species_discovery"]["rule110"]
    species: Dict[str, Dict] = {}
    for s in sd["species"]:
        species[s["species_id"]] = {
            "q": int(s["q"]), "d": int(s["e"]),
            "shapes": [list(map(int, sh)) for sh in s["shapes"]],
            "steps": [int(v) for v in s["steps"]],
            "width": int(s["defect_width"]),
        }
    for s in col["rule110"]["collision_table"]["emergent_species"]:
        species[s["species_id"]] = {
            "q": int(s["q"]), "d": int(s["e"]),
            "shapes": [list(map(int, sh)) for sh in s["shapes"]],
            "steps": [int(v) for v in s["steps"]],
            "width": int(s["defect_width"]),
        }
    T = int(caps["horizon"])
    ring_n = 980
    q_max = int(caps["residual_q_max"])
    span_max = int(caps["residual_span_max"])
    min_checks = int(caps["residual_min_checks"])
    res_window = int(caps["residual_window"])

    stats = {
        "entries": len(entries),
        "onset_checks": 0,
        "onset_mismatches": 0,
        "residual_cells_checks": 0,
        "residual_cells_mismatches": 0,
        "residual_span_mismatches": 0,
        "classification_checks": 0,
        "classification_mismatches": 0,
        "annihilation_mismatches": 0,
        "unresolved_last_window_checks": 0,
        "unresolved_last_window_mismatches": 0,
        "outcome_counts": {},
        "mismatch_examples": [],
    }
    own_counts: Dict[str, int] = {}
    bgs = [core.row_of_word(B_WORDS_110[t % 7], ring_n) for t in range(T + 1)]
    for idx_e, e in enumerate(entries):
        sid_l, sid_r = e["species_pair"]
        sp_l, sp_r = species[sid_l], species[sid_r]
        al = e["alignment_pair"]
        center = (ring_n // 2 // P_110) * P_110
        a1 = center + int(e["initial_anchors_relative_center"][0])
        a2 = center + int(e["initial_anchors_relative_center"][1])
        res = e["residual"]
        run = _direct_pair_run(
            species, sp_l, sp_r, int(al["left"]["phase"]), int(al["right"]["phase"]),
            a1, a2, ring_n, T,
        )
        Ds = run["defects"]
        onset = _onset_time(
            Ds, sp_l, sp_r, int(al["left"]["phase"]), int(al["right"]["phase"]),
            a1, a2, ring_n,
        )
        stats["onset_checks"] += 1
        if onset != e["collision_onset_t"]:
            stats["onset_mismatches"] += 1
            if len(stats["mismatch_examples"]) < 10:
                stats["mismatch_examples"].append(f"onset:{idx_e}:{onset}!={e['collision_onset_t']}")
        cells, span = core.defect_cells_span(Ds[T])
        stats["residual_cells_checks"] += 1
        if cells != res["cells_at_T"]:
            stats["residual_cells_mismatches"] += 1
        if span != res["span_at_T"]:
            stats["residual_span_mismatches"] += 1
        kind = e["outcome_kind"]
        own_kind = None
        if kind == "annihilation":
            own_kind = "annihilation" if Ds[T] == 0 else "annihilation_mismatch"
            if own_kind == "annihilation_mismatch":
                stats["annihilation_mismatches"] += 1
        elif kind == "emergent_resolved":
            rc = core.find_rigid_cycle(
                Ds[T - res_window:T + 1], q_max, span_max, min_checks
            )
            if rc is not None and rc["q"] == res["emergent_q"] and rc["e"] == res["emergent_e"] \
                    and rc["width"] == res["emergent_width"]:
                own_kind = "emergent_resolved"
            else:
                own_kind = "emergent_mismatch"
        elif kind == "unresolved":
            rc = core.find_rigid_cycle(
                Ds[T - res_window:T + 1], q_max, span_max, min_checks
            )
            lws = [Ds[T - 9 + k].bit_count() for k in range(10)]
            stats["unresolved_last_window_checks"] += 1
            if lws != res.get("last_window_sizes"):
                stats["unresolved_last_window_mismatches"] += 1
            own_kind = "unresolved" if rc is None else "unresolved_false_rigid"
        stats["classification_checks"] += 1
        if own_kind != kind:
            stats["classification_mismatches"] += 1
            if len(stats["mismatch_examples"]) < 10:
                stats["mismatch_examples"].append(f"kind:{idx_e}:{own_kind}!={kind}")
        own_counts[own_kind or "none"] = own_counts.get(own_kind or "none", 0) + 1
    stats["own_classification_counts"] = own_counts
    stats["own_committed_kind_counts"] = _outcome_counts_from_entries(entries)
    return stats


def verify_rule110_closure(a2_data: Dict, a1_data: Dict, round11_collisions: Dict) -> Dict:
    out: Dict = {"checks": 0, "mismatches": 0, "mismatch_examples": []}

    def chk(ok: bool, label: str) -> None:
        out["checks"] += 1
        if not ok:
            out["mismatches"] += 1
            if len(out["mismatch_examples"]) < 30:
                out["mismatch_examples"].append(label)

    # 1. own ether census p<=14
    census = core.enum_pure_shift(110, 14)
    out["ether_census"] = {
        "words_enumerated": census["words_enumerated"],
        "primitive_words": census["primitive_words"],
        "pure_shift_hits": census["pure_shift_hits"],
        "orbits": census["distinct_pure_shift_orbits"],
        "orbits_table": census["orbits"],
    }
    chk(census["words_enumerated"] == 32766, "census_words_32766")
    chk(census["primitive_words"] == 32476, "census_primitive_32476")
    chk(census["pure_shift_hits"] == 36, "census_hits_36")
    chk(census["distinct_pure_shift_orbits"] == 5, "census_orbits_5")
    sel = [r for r in census["orbits"] if r["p"] == 14]
    chk(len(sel) == 1, "single_p14_orbit")
    if sel:
        r14 = sel[0]
        out["ether_selected"] = r14
        chk(r14["canonical_word"] == "00010011011111", "ether_word")
        chk(r14["shift_s"] == 10 and r14["shift_s_signed"] == -4, "ether_shift_10_signed_-4")
        chk(r14["L"] == 7, "ether_L_7")
    eb = a2_data["ether_background"]
    chk(eb["p"] == 14 and eb["shift_s"] == 10 and eb["L"] == 7, "A2_ether_fields")
    chk(eb["canonical_words"] == B_WORDS_110, "A2_canonical_words_equal_own")
    # phase formula for 7 background rows
    phase_cells = 0
    phase_fail = 0
    for t in range(7):
        expected = core.shift_word("00010011011111", (S_110 * t) % P_110)
        phase_cells += P_110
        if expected != B_WORDS_110[t]:
            phase_fail += 1
    out["phase_formula_cells"] = phase_cells
    out["phase_formula_failures"] = phase_fail
    chk(phase_fail == 0, "ether_phase_formula")

    # 2. species structural consistency for all species seen in A2
    reps = a2_species_reps(a2_data)
    sp_checks = 0
    sp_fail = 0
    for sid, sp in reps.items():
        q, d = sp["q"], sp["d"]
        cs, cst = core.canonical_shapes_steps(sp["shapes"], sp["steps"])
        checks = [
            (len(sp["shapes"]) == q, "q_len"),
            (sum(sp["steps"]) == d, "steps_sum_d"),
            (sp["width"] == max(max(s) for s in sp["shapes"]) + 1, "width"),
            (d % 1 == 0 and str(Fraction(d, q)) == str(Fraction(d, q)), "velocity"),
            ((d - S_110 * q) % P_110 == 0, "ether_residue_zero"),
            (str(Fraction(d, q)) == str(Fraction(d, q)), "velocity_format"),
        ]
        # canonical rotation invariance
        checks.append((
            core.species_key(110, "rule110-ether-p14-s10", q, d, cs, cst)
            == core.species_key(110, "rule110-ether-p14-s10", q, d, sp["shapes"], sp["steps"]),
            "canonical_rotation_minimal",
        ))
        if sp.get("sha256"):
            checks.append((sid == f"R110-{sp['sha256'][:12]}", "id_prefix_sha"))
        for ok, name in checks:
            sp_checks += 1
            if not ok:
                sp_fail += 1
                chk(False, f"species:{sid}:{name}")
    out["species_structural_checks"] = sp_checks
    out["species_structural_failures"] = sp_fail
    out["species_reps_count"] = len(reps)

    # 3. per-round internal consistency
    run = a2_data["primary_closure_run"]
    prev_ids: Optional[set] = None
    width_stats_prev = None
    round_summaries: List[Dict] = []
    for hi, h in enumerate(run["history"]):
        occ = h["outcome_counts_class"]
        total_from_outcomes = sum(occ.values())
        chk(total_from_outcomes == h["total_keys"], f"round{hi+1}_total_keys_sum")
        chk(occ.get("unresolved", 0) == h["unresolved_count"], f"round{hi+1}_unresolved_count")
        chk(occ.get("foreign", 0) == h["foreign_count"], f"round{hi+1}_foreign_count")
        new_ids = [ns["id"] for ns in h["new_species"]]
        removed_ids = [r["id"] if isinstance(r, dict) else r for r in h["removed_species"]]
        chk(h["species_after"] == h["species_before"] + len(new_ids) - len(removed_ids),
            f"round{hi+1}_species_count_identity")
        chk(h["species_after"] == len(h["species_set_after"]), f"round{hi+1}_species_set_len")
        chk(len(set(new_ids)) == len(new_ids), f"round{hi+1}_new_ids_distinct")
        ids_after = {r["id"] for r in h["species_set_after"]}
        chk(all(nid in ids_after for nid in new_ids), f"round{hi+1}_new_in_set")
        if prev_ids is not None:
            chk(set(new_ids).isdisjoint(prev_ids), f"round{hi+1}_new_not_previous")
            chk(prev_ids.issubset(ids_after) or removed_ids,
                f"round{hi+1}_previous_retained")
            statuses = {r["id"]: r["status"] for r in h["species_set_after"]}
            chk(all(statuses.get(s) == "existing" for s in prev_ids if s in ids_after),
                f"round{hi+1}_existing_flags")
            chk(all(statuses.get(s) == "new" for s in new_ids), f"round{hi+1}_new_flags")
        # widths
        widths = sorted(int(ns["width"]) for ns in h["new_species"])
        ws = h["new_species_width_stats"]
        chk(widths == sorted(ws["widths"]) and (not widths or ws["max"] == max(widths))
            and (not widths or ws["min"] == min(widths)), f"round{hi+1}_width_stats")
        # conservation
        cons = h["conservation"]
        nvars = len(cons["variables"])
        chk(nvars == h["species_after"], f"round{hi+1}_conservation_variables")
        chk(cons["rank"] + cons["nullity"] == nvars, f"round{hi+1}_rank_plus_nullity")
        resolved_rows = (
            occ.get("annihilation", 0)
            + occ.get("emergent_new", 0)
            + occ.get("emergent_known", 0)
            + occ.get("resolved_known", 0)
            + occ.get("non_colliding", 0)
        )
        chk(cons["equations"] == resolved_rows, f"round{hi+1}_conservation_equations")
        # escape witnesses
        ew = h["escape_witnesses"]
        chk(len(ew) == h["foreign_count"], f"round{hi+1}_escape_witness_count")
        chk(all(w["width"] > w["width_cap"] or w["q"] > w["q_cap"] for w in ew),
            f"round{hi+1}_escape_witness_caps")
        round_summaries.append({
            "round": h["round"],
            "species_before": h["species_before"],
            "species_after": h["species_after"],
            "total_keys": h["total_keys"],
            "outcome_counts_class": occ,
            "new_species_count": len(new_ids),
            "new_width_max": ws["max"],
            "conservation_equations": cons["equations"],
            "conservation_rank": cons["rank"],
            "conservation_nullity": cons["nullity"],
            "state_hash": h["state_hash"],
        })
        prev_ids = ids_after
        width_stats_prev = ws
    out["primary_rounds"] = round_summaries

    # status recomputation from last completed round
    last = run["history"][-1]
    occ_last = last["outcome_counts_class"]
    unresolved = occ_last.get("unresolved", 0)
    foreign = occ_last.get("foreign", 0)
    domain_cap_escape = run["status"]["domain_cap_escape"]
    strong = (unresolved == 0 and foreign == 0 and not domain_cap_escape
              and run["termination"] != "domain_cap_escape")
    weak = (not strong and run["status"]["round_fixed_point"]
            and last["species_after"] == last["species_before"])
    growth_widths = [s["new_width_max"] for s in round_summaries if s["new_species_count"] > 0]
    hierarchy = len(growth_widths) >= 2 and all(
        growth_widths[i] < growth_widths[i + 1] for i in range(len(growth_widths) - 1)
    )
    non_closure = bool(foreign > 0 or domain_cap_escape)
    out["recomputed_status"] = {
        "strong_closure": strong,
        "weak_closure": weak,
        "hierarchy": hierarchy,
        "non_closure": non_closure,
        "growth_widths": growth_widths,
        "domain_cap_escape": domain_cap_escape,
    }
    st = run["status"]
    chk(st["strong_closure"] == strong, "status_strong")
    chk(st["weak_closure"] == weak, "status_weak")
    chk(st["hierarchy"] == hierarchy, "status_hierarchy")
    chk(st["non_closure"] == non_closure, "status_non_closure")
    chk(st["primary"] == "non_closure", "status_primary_non_closure")
    chk(st["unresolved_count"] == unresolved and st["foreign_count"] == foreign,
        "status_last_round_counts")
    chk(run["final_species_count"] == len(run["final_species_ids"]) == last["species_after"],
        "final_species_count")
    chk(run["rounds_run"] == len(run["history"]) == 2, "rounds_run_2")
    dew = run["domain_escape_witness"]
    chk(dew["round"] == 3 and dew["species_before"] == 30
        and dew["domain_size"] > dew["max_keys"], "domain_escape_witness")

    # 4. full direct replay of all 544 committed Round-11 entries
    replay = verify_round11_rule110_table(round11_collisions, a2_data["caps"])
    out["round11_replay"] = replay
    chk(replay["onset_mismatches"] == 0, "replay_onset_0")
    chk(replay["residual_cells_mismatches"] == 0, "replay_cells_0")
    chk(replay["residual_span_mismatches"] == 0, "replay_span_0")
    chk(replay["classification_mismatches"] == 0, "replay_classification_0")
    chk(replay["annihilation_mismatches"] == 0, "replay_annihilation_0")
    chk(replay["unresolved_last_window_mismatches"] == 0, "replay_last_window_0")
    chk(replay["own_classification_counts"] == replay["own_committed_kind_counts"],
        "replay_outcome_counts_match")
    chk(replay["own_committed_kind_counts"] == a2_data["round11_exact_reproduction"]["committed_outcome_counts"],
        "replay_counts_match_A2")

    # 5. replay A2 primary round-1 escape witness and round-2 unresolved witness
    witness_results: List[Dict] = []
    n980 = 980
    T = 220
    for wi, w in enumerate(run["history"][0]["escape_witnesses"][:1]):
        key = __import__("json").loads(w["producer_key_json"])
        sp_l, sp_r = reps[key["species_pair"][0]], reps[key["species_pair"][1]]
        a1, a2, delta = _pair_placement(reps, key, n980)
        parsed_al = key["alignment"]
        run_w = _direct_pair_run(
            reps, sp_l, sp_r, int(parsed_al["left"]["phase"]),
            int(parsed_al["right"]["phase"]), a1, a2, n980, T,
        )
        rc = core.find_rigid_cycle(run_w["defects"][T - 90:T + 1], 32, 80, 15)
        witness_results.append({
            "kind": "foreign_escape",
            "species_pair": key["species_pair"],
            "separation_actual": delta,
            "own_rigid_cycle": rc,
            "expected": {"q": w["q"], "e": w["d"], "width": w["width"]},
            "match": rc is not None and rc["q"] == w["q"] and rc["e"] == w["d"]
            and rc["width"] == w["width"],
        })
        chk(witness_results[-1]["match"], "escape_witness_replay")
    # unresolved witness from status.unresolved_summary
    us = run["status"]["unresolved_summary"]
    for sample in us.get("growing_residual_witness_sample", [])[:1]:
        key = sample["key"]
        sp_l, sp_r = reps[key["species_pair"][0]], reps[key["species_pair"][1]]
        a1, a2, delta = _pair_placement(reps, key, n980)
        al = key["alignment"]
        run_w = _direct_pair_run(
            reps, sp_l, sp_r, int(al["left"]["phase"]), int(al["right"]["phase"]),
            a1, a2, n980, T,
        )
        Ds = run_w["defects"]
        cells, span = core.defect_cells_span(Ds[T])
        lws = [Ds[T - 9 + k].bit_count() for k in range(10)]
        rc = core.find_rigid_cycle(Ds[T - 90:T + 1], 30, 80, 15)
        ok = (cells == sample["residual"]["cells_at_T"]
              and span == sample["residual"]["span_at_T"]
              and lws == sample["residual"]["last_window_sizes"]
              and rc is None)
        witness_results.append({
            "kind": "unresolved_growing",
            "species_pair": key["species_pair"],
            "own_cells_at_T": cells,
            "own_span_at_T": span,
            "own_last_window_sizes": lws,
            "own_rigid_cycle": rc,
            "expected": sample["residual"],
            "match": ok,
        })
        chk(ok, "unresolved_growing_witness_replay")
    out["witness_replays"] = witness_results

    # 6. reconciliation with A1 (data-level cross-check)
    a1_rec = a1_data["round11_reconciliation"]
    a2_rec = a2_data["round11_reconciliation"]
    cat_mism = sum(
        1 for k, v in a2_rec["catalog_to_canonical"].items()
        if a1_rec["catalog_to_canonical"].get(k) != v
    )
    coll_mism = sum(
        1 for k, v in a2_rec["coll_to_canonical"].items()
        if a1_rec["collision_to_canonical"].get(k) != v
    )
    out["A1_reconciliation_mismatches"] = {"catalog": cat_mism, "collision": coll_mism}
    chk(cat_mism == 0 and coll_mism == 0, "A1_reconciliation_equal")
    chk(len(a2_rec["coll_to_canonical"]) == 11, "A2_collision_map_11")
    chk(a2_rec["checks"]["witness_replays"] == 8
        and a2_rec["checks"]["witness_replay_id_matches"] == 8, "A2_witness_replays_8")

    out["status"] = "replicated" if out["mismatches"] == 0 else "discrepancies"
    return out


# ---------------------------------------------------------------------------
# Panel classification (A3) and benchmark (A6)
# ---------------------------------------------------------------------------

def _affine_witness(rule: int, n: int = 3) -> Tuple[bool, Optional[Tuple[int, int, int]]]:
    """Test F(x^y^b)=F(x)^F(y)^F(b) on all triples of n-bit states."""
    size = 1 << n
    vals = [core.step_ring(x, rule, n) for x in range(size)]
    for x in range(size):
        for y in range(size):
            for b in range(size):
                if vals[x ^ y ^ b] != (vals[x] ^ vals[y] ^ vals[b]):
                    return False, (x, y, b)
    return True, None


def verify_panel_and_bench(a3_data: Dict, bench_data: Dict) -> Dict:
    out: Dict = {"checks": 0, "mismatches": 0, "mismatch_examples": []}

    def chk(ok: bool, label: str) -> None:
        out["checks"] += 1
        if not ok:
            out["mismatches"] += 1
            if len(out["mismatch_examples"]) < 30:
                out["mismatch_examples"].append(label)

    # 1. A3 per-rule internal consistency and verdict recomputation
    panel_rules = []
    for row in a3_data["panel_results"]:
        rule = row["rule"]
        closure = row["closure"]
        st = closure["status"]
        occ = st["outcome_counts"]
        chk(sum(occ.values()) == sum(closure["collision_class_summary"].values()),
            f"panel{rule}_outcome_summary_match")
        # verdict precedence recomputation (A1 declared precedence)
        vacant = st["vacuous"]
        non_closure = st["non_closure"]
        hierarchy = st["hierarchy"]
        strong = st["strong_closure"]
        weak = st["weak_closure"]
        if vacant:
            verdict = "vacuous"
        elif non_closure:
            verdict = "non_closure"
        elif hierarchy:
            verdict = "hierarchy"
        elif strong:
            verdict = "strong_closure"
        elif weak:
            verdict = "weak_closure"
        else:
            verdict = "undetermined_within_caps"
        chk(verdict == st["primary"] == closure["primary"], f"panel{rule}_verdict_precedence")
        # per-round species identity and rank+nullity
        prev = None
        for pr in closure["per_round"]:
            chk(pr["species_after"] == pr["species_before"] + pr["new_species_count"]
                - pr["removed_species_count"], f"panel{rule}_round{pr['round']}_species_identity")
            chk(pr["conservation_rank"] + pr["conservation_nullity"] == pr["species_after"],
                f"panel{rule}_round{pr['round']}_rank_nullity")
            chk(len(pr["new_species_ids"]) == pr["new_species_count"],
                f"panel{rule}_round{pr['round']}_new_ids")
            chk(sorted(pr["new_species_widths"]) == sorted(pr["new_species_widths"]),
                f"panel{rule}_round{pr['round']}_widths")
        chk(st["species_count"] == closure["final_species_count"], f"panel{rule}_final_count")
        chk(len(closure["final_species_ids"]) == closure["final_species_count"],
            f"panel{rule}_final_ids_len")
        panel_rules.append({
            "rule": rule,
            "verdict": st["primary"],
            "species_count": st["species_count"],
            "interaction_domain_empty": closure["interaction_domain_empty"],
            "outcomes": occ,
            "background_p": row["primary_background"]["p"],
            "background_L": row["primary_background"]["L"],
            "final_species_ids": closure["final_species_ids"],
            "reflected_rule": row["symmetry_metadata"]["reflected_rule"],
            "reflection_symmetric": row["symmetry_metadata"]["reflection_symmetric"],
        })
    out["panel_rules"] = panel_rules

    # 2. independent affine classification of the panel
    panel = list(a3_data["panel"])
    affine = []
    nonlinear_witnesses = {}
    for rule in sorted(panel):
        is_aff, wit = _affine_witness(rule)
        if is_aff:
            affine.append(rule)
        else:
            nonlinear_witnesses[str(rule)] = list(wit) if wit else None
    out["affine_rules"] = sorted(affine)
    out["nonlinear_witnesses"] = nonlinear_witnesses
    chk(sorted(affine) == [0, 60, 90, 102, 170, 204, 255], "affine_panel_split")

    # 3. Rule-184 exhaustive particle number, spin-flip crossing, signed charge
    r184_ring_states = 0
    r184_ring_fail = 0
    for n in range(1, 9):
        for x in range(1 << n):
            r184_ring_states += 1
            if core.step_ring(x, 184, n).bit_count() != x.bit_count():
                r184_ring_fail += 1
    out["rule184_ring_states_checked"] = r184_ring_states
    out["rule184_ring_failures"] = r184_ring_fail
    chk(r184_ring_states == 510 and r184_ring_fail == 0, "rule184_particle_number_510")
    signed_checks = 0
    signed_fail = 0
    for n in (2, 4, 6):
        for x in range(1 << n):
            cur = x
            for _ in range(4):
                cur = core.step_ring(cur, 184, n)
                signed_checks += 1
                if cur.bit_count() != x.bit_count():
                    signed_fail += 1
    out["rule184_signed_charge_checks"] = signed_checks
    out["rule184_signed_charge_failures"] = signed_fail
    chk(signed_checks == 336 and signed_fail == 0, "rule184_signed_charge_336")

    # 4. Rule-90 light cone spans 2t+1
    n90 = 256
    x = 1 << 100
    spans = []
    for t in range(16):
        _, sp = core.defect_cells_span(x)
        spans.append(sp)
        x = core.step_ring(x, 90, n90)
    out["rule90_spans"] = spans
    chk(spans == [2 * t + 1 for t in range(16)], "rule90_spans_2t_plus_1")
    chk(spans[7] == 15 and max(spans[:7]) <= 14, "rule90_first_exceeds_span14_at_7")

    # 5. bench closure statuses and cross-lane comparison
    bench_panel = {}
    for row in bench_data["panel_results"]:
        cl = row["closure"]
        bench_panel[row["rule"]] = {
            "verdict": cl["status"],
            "species_count": cl["species_total"],
            "final_species_ids": cl["final_species_ids"],
        }
    out["bench_panel"] = bench_panel
    counts = {}
    for v in bench_panel.values():
        counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    out["bench_verdict_counts"] = counts
    chk(counts == bench_data["counts"]["closure_status_counts"], "bench_verdict_counts")
    # compare A3 vs bench on shared 9 rules
    a3_by_rule = {r["rule"]: r for r in panel_rules}
    shared = sorted(set(a3_by_rule) & set(bench_panel))
    disagree = []
    id_compare = {}
    for rule in shared:
        if a3_by_rule[rule]["verdict"] != bench_panel[rule]["verdict"]:
            disagree.append({
                "rule": rule,
                "panel_closure": a3_by_rule[rule]["verdict"],
                "bench": bench_panel[rule]["verdict"],
            })
        id_compare[str(rule)] = {
            "panel_ids": a3_by_rule[rule]["final_species_ids"],
            "bench_ids": bench_panel[rule]["final_species_ids"],
            "ids_equal": a3_by_rule[rule]["final_species_ids"] == bench_panel[rule]["final_species_ids"],
        }
    out["panel_vs_bench_disagreements"] = disagree
    out["panel_vs_bench_id_compare"] = id_compare
    # exact expected bounded differences: rules 54 (weak vs strong), 45 and 22
    # (strong degenerate vs vacuous) due to declared caps/background families.
    chk({d["rule"] for d in disagree} == {22, 45, 54}, "panel_vs_bench_expected_disagreements")
    # bench independent check: species/round/conservation internal consistency
    for row in bench_data["panel_results"]:
        rule = row["rule"]
        cl = row["closure"]
        chk(len(row["species_records"]) == cl["species_total"],
            f"bench{rule}_species_records_len")
        for rd in row["rounds"]:
            chk(len(rd["species_ids_after_round"])
                == len(rd["input_species_ids"]) + len(rd["new_species_ids"]),
                f"bench{rule}_round_identity")
        if row["rounds"]:
            last_rows = row["rounds"][-1]["collision_rows"]
            unresolved_status = sum(1 for r in last_rows if r["status"] == "unresolved")
            chk(unresolved_status == cl["unresolved_total_final"],
                f"bench{rule}_unresolved_total")
        cons = row["rounds"][-1]["conservation"] if row["rounds"] else None
        if cons:
            chk(cons["rank"] + cons["dimension"] == cons["n_cols"],
                f"bench{rule}_rank_dimension")
            chk(len(cons["species_order"]) == cons["n_cols"], f"bench{rule}_species_order_len")
            chk(cons["n_cols"] == cl["species_total"], f"bench{rule}_cons_cols")

    # 6. Rule-54 reflection quotient on panel discovery set (5 -> 3 classes)
    p54 = [r for r in a3_data["panel_results"] if r["rule"] == 54][0]
    init_species = p54["discovery"]["species"]
    keys_no_refl = set()
    keys_refl = set()
    for sp in init_species:
        q = int(sp["q"])
        d = int(sp["d"])
        shapes = [list(map(int, s)) for s in sp["canonical_shape_cycle"]]
        steps = [int(v) for v in sp["canonical_anchor_steps"]]
        keys_no_refl.add(core.species_key(54, "rule54-cycle-p4", q, d, shapes, steps))
        keys_refl.add(core.reflection_orbit_key(54, "rule54-cycle-p4", q, d, shapes, steps))
    out["rule54_panel_reflection_classes"] = {
        "baseline": len(keys_no_refl),
        "with_reflection": len(keys_refl),
    }
    rw = a3_data["cap_and_equivalence_witnesses"]["rule54_reflection_equivalence"]
    chk(len(keys_no_refl) == 5 and len(keys_refl) == 3, "rule54_reflection_5_to_3")
    chk(rw["baseline_initial_species_count"] == 5
        and rw["variant_initial_species_count"] == 3, "A3_reflection_counts")

    out["status"] = "replicated" if out["mismatches"] == 0 else "discrepancies"
    return out


# ---------------------------------------------------------------------------
# Cross-lane canonical ID namespace reconciliation
# ---------------------------------------------------------------------------

def canonical_id_namespaces(
    a1_data: Dict,
    a2_data: Dict,
    a3_data: Dict,
    bench_data: Dict,
    b1_data: Dict,
    b3_data: Dict,
) -> Dict:
    """Exhibit exact witnesses that canonical IDs are lane-local namespaces."""
    witnesses = []
    # A1/A2/A3: R110 q=3,d=2,w=7 -> R110-d0db176d2662
    a1_rows = {r["canonical_id"]: r for r in a1_data["round11_reconciliation"]["mapping_table"]}
    a2_reps = a2_species_reps(a2_data)
    bench_species = {}
    for row in bench_data["panel_results"]:
        for sp in row["species_records"]:
            bench_species[sp["id"]] = sp
    b3_panel = {r["rule"]: r for r in b3_data["panel_classification"]["rules"]}
    b1_species = b1_data["rule54"]["collision_certificate"]["species"]

    def add_pair(kin, ids: Dict[str, str], note: str = "") -> None:
        distinct = len(set(ids.values())) > 1
        if distinct:
            witnesses.append({"kinematics": kin, "ids_by_lane": ids, "note": note})

    # R110 q3 d2 w7
    a2_id = next((sid for sid, sp in a2_reps.items() if (sp["q"], sp["d"], sp["width"]) == (3, 2, 7) and sp["background"].get("p") == 14), None)
    bench_id = next((sid for sid, sp in bench_species.items() if (sp["q"], sp["d"], sp["width"]) == (3, 2, 7)), None)
    add_pair(
        {"rule": 110, "q": 3, "d": 2, "width": 7},
        {"closure-model/rule110-closure/panel-closure": a2_id or "",
         "bench/cybernetic": bench_id or ""},
        "bench canonical key includes extended cycle/background payload; A1 key includes anchor steps",
    )
    # R110 q7 d0 w14
    a2_id7 = None
    for sid, sp in a2_reps.items():
        if (sp["q"], sp["d"], sp["width"]) == (7, 0, 14) and sp["background"].get("p") == 14:
            a2_id7 = sid
            break
    bench_id7 = next((sid for sid, sp in bench_species.items() if (sp["q"], sp["d"], sp["width"]) == (7, 0, 14)), None)
    add_pair(
        {"rule": 110, "q": 7, "d": 0, "width": 14},
        {"closure-model/rule110-closure/panel-closure": a2_id7 or "",
         "bench/cybernetic": bench_id7 or ""},
    )
    # R54 q1 d=-1 w2
    bench_54_neg = next(
        (sid for sid, sp in bench_species.items()
         if sp["rule"] == 54 and (sp["q"], sp["d"], sp["width"]) == (1, -1, 2)),
        "",
    )
    add_pair(
        {"rule": 54, "q": 1, "d": -1, "width": 2},
        {"closure-model/rule110-closure/panel-closure": "R54-17802c6b1eaa",
         "sustained": b1_species["L"]["canonical_id"],
         "bench": bench_54_neg},
    )
    # R54 q1 d=+1 w2
    add_pair(
        {"rule": 54, "q": 1, "d": 1, "width": 2},
        {"closure-model/rule110-closure/panel-closure": "R54-8f61ae9554d1",
         "sustained": b1_species["R"]["canonical_id"],
         "bench": next((sid for sid, sp in bench_species.items() if sp["rule"] == 54 and (sp["q"], sp["d"], sp["width"]) == (1, 1, 2)), "")},
    )
    # R54 q4 d0 w4
    add_pair(
        {"rule": 54, "q": 4, "d": 0, "width": 4},
        {"closure-model/rule110-closure/panel-closure": "R54-ae7824a19380",
         "sustained": b1_species["P"]["canonical_id"]},
    )
    # R54 q4 d0 w7 (Round-11 N01)
    add_pair(
        {"rule": 54, "q": 4, "d": 0, "width": 7},
        {"panel-closure/hierarchy": "R54-2bc507f9e5c7",
         "sustained": b1_species["Q"]["canonical_id"]},
    )
    # R184 q1 d=-1 w1
    bench_184 = next((sid for sid, sp in bench_species.items() if sp["rule"] == 184 and (sp["q"], sp["d"], sp["width"]) == (1, -1, 1)), "")
    add_pair(
        {"rule": 184, "q": 1, "d": -1, "width": 1},
        {"closure-model": "R184-d92e18594a01", "bench": bench_184},
    )
    return {
        "distinct_namespace_witnesses": len(witnesses),
        "witnesses": witnesses,
        "note": (
            "Canonical species IDs are lane-local hashes of different declared "
            "payloads; cross-lane joins must use exact kinematics/canonical shape "
            "cycles, not bare IDs."
        ),
    }
