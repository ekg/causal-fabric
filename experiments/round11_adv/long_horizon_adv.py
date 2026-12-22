"""Independent adversarial replication of the decisive Rule-110 long-horizon lane."""

from __future__ import annotations

import hashlib
import math
from collections import Counter
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

from . import core


def _lcm(a: int, b: int) -> int:
    return a * b // math.gcd(a, b)


def _tile_from_word(word: str, n: int) -> int:
    return core.tile_word_int(word, n)


def _verify_background(long_data: Dict, catalog: Dict) -> Dict:
    bg = long_data["background"]
    word = bg["word"]
    p = int(bg["p"])
    s = int(bg["s"])
    L = int(bg["L"])
    x = core.word_to_int_cell_order(word)
    f_word = core.ring_step_int(x, p, 110)
    shift_word = core.shift_cells_int(x, s, p)
    min_period = core.minimal_spatial_period(word)
    # temporal period & orbit words
    orbit = [core.int_to_word_cell_order(x, p)]
    cur = x
    for _ in range(L - 1):
        cur = core.ring_step_int(cur, p, 110)
        orbit.append(core.int_to_word_cell_order(cur, p))
    period = None
    c = x
    for t in range(1, 4 * p + 1):
        c = core.ring_step_int(c, p, 110)
        if c == x:
            period = t
            break
    checks = 0
    failures = 0
    cur = x
    rows = [x]
    for t in range(1, L):
        cur = core.ring_step_int(cur, p, 110)
        rows.append(cur)
    for t in range(L):
        for i in range(p):
            checks += 1
            if ((rows[t] >> i) & 1) != int(word[(i - s * t) % p]):
                failures += 1
    return {
        "word": word,
        "p": p,
        "s": s,
        "L": L,
        "minimal_spatial_period": min_period,
        "minimal_temporal_period": period,
        "F_word_equals_shift_s": f_word == shift_word,
        "orbit_words_match_stored": orbit == bg["words"],
        "phase_formula_checks": checks,
        "phase_formula_failures": failures,
        "word_sha256": core.sha256_text(word),
        "word_sha256_matches_stored": core.sha256_text(word) == bg["word_sha256"],
        "catalogue_ether_agrees": bg["catalogue_ether_agrees"],
        "catalog_word_matches": word == catalog["ether"]["background"]["word"],
        "status": "replicated"
        if (min_period == 14 and period == 7 and f_word == shift_word and failures == 0
            and orbit == bg["words"] and core.sha256_text(word) == bg["word_sha256"])
        else "qualified",
    }


def _species_lookup(collisions: Dict) -> Dict[str, Dict]:
    from .collisions_adv import build_species_lookup
    return build_species_lookup(collisions)


def _verify_declared_species(long_data: Dict, collisions: Dict, catalog: Dict) -> Dict:
    lookup = _species_lookup(collisions)
    out = {}
    field_checks = 0
    mismatches = []
    for sid, declared in long_data["declared_species"].items():
        cs = lookup.get(sid)
        if cs is None:
            mismatches.append({"species": sid, "field": "missing_in_collisions"})
            continue
        for key in ("q", "e", "shapes", "steps"):
            field_checks += 1
            if declared[key] != cs[key]:
                mismatches.append({"species": sid, "field": key,
                                   "own": declared[key], "collisions": cs[key]})
        # alignments as (phase, anchor_residue)
        dec_al = [(int(a["phase"]), int(a["anchor_residue"])) for a in declared["alignments"]]
        col_al = [(int(a["phase"]), int(a["anchor_residue"])) for a in cs["alignments"]]
        field_checks += 1
        if dec_al != col_al:
            mismatches.append({"species": sid, "field": "alignments", "own": dec_al, "collisions": col_al})
        # widths match shapes spans
        width_from_shapes = max(core.span_of_offsets(sh) for sh in cs["shapes"])
        field_checks += 1
        if declared["defect_width"] != width_from_shapes:
            mismatches.append({"species": sid, "field": "defect_width",
                               "own": width_from_shapes, "declared": declared["defect_width"]})
        # catalogue cross-reference
        if sid == "R110-S06":
            cat_matches = []
            dec_shapes = tuple(tuple(int(v) for v in sh) for sh in cs["shapes"])
            for csp in catalog["catalogue"]:
                if int(csp["q"]) == int(cs["q"]) and int(csp["d"]) == int(cs["e"]):
                    csh = tuple(tuple(int(v) for v in sh) for sh in csp["canonical_shape_cycle"])
                    rots = [csh[r:] + csh[:r] for r in range(len(csh))]
                    if dec_shapes in rots:
                        cat_matches.append(csp["id"])
            field_checks += 1
            if declared["catalogue_cross_reference"] is None or declared["catalogue_cross_reference"]["catalog_id"] not in cat_matches:
                mismatches.append({"species": sid, "field": "catalogue_cross_reference",
                                   "own": cat_matches, "declared": declared["catalogue_cross_reference"]})
            cross_ref = {"catalog_matches": cat_matches,
                         "declared_catalog_id": declared["catalogue_cross_reference"]["catalog_id"]
                         if declared["catalogue_cross_reference"] else None}
        elif sid == "R110-S01":
            cat_q4 = [csp["id"] for csp in catalog["catalogue"] if int(csp["q"]) == 4]
            field_checks += 1
            if declared["catalogue_cross_reference"] is not None or cat_q4:
                mismatches.append({"species": sid, "field": "catalogue_cross_reference_null",
                                   "own": cat_q4, "declared": declared["catalogue_cross_reference"]})
            cross_ref = {"catalog_q4_species": cat_q4, "declared_cross_reference": declared["catalogue_cross_reference"]}
        else:
            cross_ref = None
        out[sid] = {
            "q": cs["q"],
            "e": cs["e"],
            "defect_width": declared["defect_width"],
            "alignments": dec_al,
            "cross_reference": cross_ref,
        }
    # explicit cross-lane naming clash map
    cat_mapping = {}
    for csp in catalog["catalogue"]:
        csh = tuple(tuple(int(v) for v in sh) for sh in csp["canonical_shape_cycle"])
        matches = []
        for csid, cs in lookup.items():
            if csid.startswith("R54") or csid.startswith("R184"):
                continue
            if int(csp["q"]) == int(cs["q"]) and int(csp["d"]) == int(cs["e"]):
                osh = tuple(tuple(int(v) for v in sh) for sh in cs["shapes"])
                rots = [osh[r:] + osh[:r] for r in range(len(osh))]
                if csh in rots:
                    matches.append(csid)
        cat_mapping[csp["id"]] = matches
    return {
        "field_checks": field_checks,
        "mismatches": mismatches,
        "per_species": out,
        "catalogue_to_collision_shape_matches": cat_mapping,
        "naming_clash_note": (
            "catalogue S01 (q=3,d=2,w=7) matches collision R110-S05, not collision R110-S01 "
            "(q=4,e=-2); lane identifiers are local and must not be compared across lanes without mapping"
        ),
        "status": "replicated" if not mismatches else "qualified",
    }


def _verify_species_cycles(long_data: Dict, collisions: Dict) -> Dict:
    lookup = _species_lookup(collisions)
    bg_word = long_data["background"]["word"]
    p = int(long_data["background"]["p"])
    s = int(long_data["background"]["s"])
    L = int(long_data["background"]["L"])
    out = {}
    total_checks = 0
    total_failures = 0
    total_translation_checks = 0
    total_translation_failures = 0
    for sid, declared in long_data["declared_species"].items():
        sp = lookup[sid]
        q = int(sp["q"])
        e = int(sp["e"])
        n = 280
        center = n // 2
        align_map = {int(a["phase"]): int(a["anchor_residue"]) for a in declared["alignments"]}
        checks = 0
        failures = 0
        trans_checks = 0
        trans_failures = 0
        horizon = 3 * q
        per_alignment = {}
        for phase, residue in sorted((int(a["phase"]), int(a["anchor_residue"])) for a in declared["alignments"]):
            anchor = center + ((residue - center) % p)
            x = core.tile_word_int(bg_word, n) ^ core.template_mask(sp, phase, anchor, n)
            rows = [x]
            for _ in range(horizon):
                rows.append(core.ring_step_int(rows[-1], n, 110))
            # compare expected free evolution at t=0..2q
            ok = True
            for t in range(0, 2 * q + 1):
                bg_t = core.background_from_pure_shift(bg_word, p, s, t, n)
                ph_t, a_t = core.advance_species(sp, phase, anchor, t)
                expected = bg_t ^ core.template_mask(sp, ph_t, a_t, n)
                checks += 1
                if rows[t] != expected:
                    failures += 1
                    ok = False
            for t in range(0, 2 * q + 1):
                trans_checks += 1
                if core.shift_cells_int(rows[t], e, n) != rows[t + q]:
                    trans_failures += 1
                    ok = False
            per_alignment[f"{phase}@{residue}"] = ok
        # background-phase robustness at every temporal phase: start at time t0
        extra_checks = 0
        extra_failures = 0
        for t0 in range(L):
            bg_t0 = core.background_from_pure_shift(bg_word, p, s, t0, n)
            for phase, residue in sorted((int(a["phase"]), int(a["anchor_residue"])) for a in declared["alignments"]):
                # pick anchor at time t0 whose B_0 alignment residue is (residue)
                anchor = center + ((residue + s * t0 - center) % p)
                x = bg_t0 ^ core.template_mask(sp, phase, anchor, n)
                xq = x
                for _ in range(q):
                    xq = core.ring_step_int(xq, n, 110)
                extra_checks += 1
                if core.shift_cells_int(x, e, n) != xq:
                    extra_failures += 1
        total_checks += checks + extra_checks
        total_failures += failures + extra_failures
        total_translation_checks += trans_checks
        total_translation_failures += trans_failures
        out[sid] = {
            "q": q,
            "e": e,
            "alignments_checked": len(declared["alignments"]),
            "horizon_per_alignment": 2 * q,
            "checks": checks,
            "failures": failures,
            "translation_checks": trans_checks,
            "translation_failures": trans_failures,
            "per_alignment_ok": per_alignment,
            "background_phase_robustness_checks": extra_checks,
            "background_phase_robustness_failures": extra_failures,
        }
    return {
        "per_species": out,
        "total_checks": total_checks,
        "total_failures": total_failures,
        "translation_checks": total_translation_checks,
        "translation_failures": total_translation_failures,
        "status": "replicated" if total_failures == 0 and total_translation_failures == 0 else "qualified",
    }


def _replay_collision_entry(entry: Dict, species: Dict[str, Dict]) -> Dict:
    rule = int(entry["rule"])
    n = int(entry["ring_size"])
    T = int(entry["horizon"])
    bg = entry["background"]
    p = int(bg["p"])
    L = int(bg["L"])
    words = tuple(bg["words"])
    bg_tiles = [core.tile_word_int(w, n) for w in words]
    center = n // 2
    anchors = [(center + int(r)) % n for r in entry["initial_anchors_relative_center"]]
    x = bg_tiles[0]
    for inc, anchor in zip(entry["incoming"], anchors):
        sp = species[inc["species_id"]]
        x ^= core.template_mask(sp, int(inc["phase"]), anchor, n)
    x0 = x
    width = (n + 3) // 4
    header = core.collision_row_series_header(rule, p, L, n, T, words, entry["tag"])
    nde = core.collision_row_series_header(rule, p, L, n, T, words, entry["tag"] + ";defect")
    hs = hashlib.sha256((header + "\n").encode())
    hd = hashlib.sha256((nde + "\n").encode())
    hs.update(f"{x0:0{width}x}\n".encode())
    D0 = x0 ^ bg_tiles[0]
    hd.update(f"{D0:0{width}x}\n".encode())
    Ds = [D0]
    for t in range(1, T + 1):
        x = core.ring_step_int(x, n, rule)
        D = x ^ bg_tiles[t % L]
        Ds.append(D)
        hs.update(f"{x:0{width}x}\n".encode())
        hd.update(f"{D:0{width}x}\n".encode())
    t_ann = None
    if Ds[-1] == 0:
        last_nonzero = max((t for t, d in enumerate(Ds) if d != 0), default=-1)
        t_ann = last_nonzero + 1
    # patch extents relative to entry initial left anchor over t < t_ann
    a1 = anchors[0]
    patch_offsets: Dict[int, List[int]] = {}
    all_offsets: List[int] = []
    if t_ann is not None:
        for tau in range(t_ann):
            offs = []
            y = Ds[tau]
            while y:
                lsb = y & -y
                pos = lsb.bit_length() - 1
                y ^= lsb
                off = (pos - a1) % n
                if off > n // 2:
                    off -= n
                offs.append(off)
                all_offsets.append(off)
            patch_offsets[tau] = offs
    return {
        "initial_hash": core.sha256_text(core.int_to_word_cell_order(x0, n)),
        "final_hash": core.sha256_text(core.int_to_word_cell_order(x, n)),
        "spacetime_hash": hs.hexdigest(),
        "defect_hash": hd.hexdigest(),
        "t_ann": t_ann,
        "patch_offsets": patch_offsets,
        "patch_extent": [min(all_offsets), max(all_offsets)] if all_offsets else [],
        "Ds": Ds,
        "anchors": anchors,
    }


def _verify_scattering_table(long_data: Dict, collisions: Dict) -> Dict:
    by_tag = {e["tag"]: e for e in collisions["rule110"]["collision_table"]["entries"]}
    species = _species_lookup(collisions)
    entries = long_data["scattering_table"]["entries"]
    field_checks = 0
    mismatches = []
    certs = []
    for ent in entries:
        tag = ent["tag"]
        ce = by_tag.get(tag)
        if ce is None:
            mismatches.append({"tag": tag, "field": "missing_collision_entry"})
            continue
        rep = _replay_collision_entry(ce, species)
        checks = [
            ("initial_row_sha256", rep["initial_hash"], ce["hashes"]["initial_row_sha256"]),
            ("final_row_sha256", rep["final_hash"], ce["hashes"]["final_row_sha256"]),
            ("spacetime_sha256", rep["spacetime_hash"], ce["hashes"]["spacetime_sha256"]),
            ("defect_spacetime_sha256", rep["defect_hash"], ce["hashes"]["defect_spacetime_sha256"]),
            ("outcome_kind", ce["outcome_kind"], ent["outcome_kind"]),
            ("collision_onset_t", ce["collision_onset_t"], ent["collision_onset_t"]),
            ("t_ann", rep["t_ann"], ent["t_ann"]),
            ("separation_actual", ce["separation_actual"], ent["separation_actual"]),
            ("alignment_key", [ce["alignment_pair"]["left"]["phase"], ce["alignment_pair"]["left"]["anchor_residue"],
                               ce["alignment_pair"]["right"]["phase"], ce["alignment_pair"]["right"]["anchor_residue"]],
             ent["alignment_key"]),
        ]
        for field, own, target in checks:
            field_checks += 1
            if own != target:
                mismatches.append({"tag": tag, "field": field, "own": own, "target": target})
        # long committed hashes must also equal collision hashes
        for hk in ("initial_row_sha256", "final_row_sha256", "spacetime_sha256", "defect_spacetime_sha256"):
            field_checks += 1
            if ent["hashes_committed"][hk] != ce["hashes"][hk]:
                mismatches.append({"tag": tag, "field": f"committed.{hk}",
                                   "own": ce["hashes"][hk], "target": ent["hashes_committed"][hk]})
        field_checks += 1
        if ent["patch_extent_rel_a1"] != rep["patch_extent"]:
            mismatches.append({"tag": tag, "field": "patch_extent_rel_a1",
                               "own": rep["patch_extent"], "target": ent["patch_extent_rel_a1"]})
        certs.append({
            "tag": tag,
            "alignment_key": tuple(ent["alignment_key"]),
            "separation": int(ent["separation_actual"]),
            "separation_scale": int(ent["separation_scale"]),
            "onset": int(ce["collision_onset_t"]),
            "t_ann": int(rep["t_ann"]),
            "patch_offsets": rep["patch_offsets"],
            "patch_extent": rep["patch_extent"],
        })
    scale0 = [c for c in certs if c["separation_scale"] == 0]
    return {
        "entries_checked": len(entries),
        "field_checks": field_checks,
        "mismatches": mismatches,
        "scale0_certificates": scale0,
        "all_certificates": certs,
        "status": "replicated" if not mismatches and len(entries) == 24 else "qualified",
    }


def _find_first_contact(pa: Dict, pb: Dict, species: Dict[str, Dict],
                        bg: Dict, scale0: Sequence[Dict], max_steps: int = 600) -> Optional[Dict]:
    """Step free kinematics on B_0 and return the first certified onset match."""
    p = int(bg["p"])
    s = int(bg["s"])
    spA = species[pa["species_id"]]
    spB = species[pb["species_id"]]
    n = 14 * 160
    phA, aA = int(pa["phase"]), int(pa["anchor"]) % n
    phB, aB = int(pb["phase"]), int(pb["anchor"]) % n
    for t in range(max_steps + 1):
        resA = (aA - s * t) % p
        resB = (aB - s * t) % p
        sep = (aB - aA) % n
        for c in scale0:
            key = c["alignment_key"]
            if phA == key[0] and resA == key[1] and phB == key[2] and resB == key[3] and sep == c["separation"]:
                return {"t_event": t, "alignment_key": list(key), "delta": sep, "tag": c["tag"]}
        # advance both
        aA = (aA + int(spA["steps"][phA])) % n
        phA = (phA + 1) % int(spA["q"])
        aB = (aB + int(spB["steps"][phB])) % n
        phB = (phB + 1) % int(spB["q"])
    return None


def _verify_first_contact_uniqueness(long_data: Dict, collisions: Dict, scale0: Sequence[Dict]) -> Dict:
    species = _species_lookup(collisions)
    bg = long_data["background"]
    p = int(bg["p"])
    spA = species["R110-S06"]
    spB = species["R110-S01"]
    mapA = {int(a["phase"]): int(a["anchor_residue"]) for a in spA["alignments"]}
    mapB = {int(a["phase"]): int(a["anchor_residue"]) for a in spB["alignments"]}
    separations = list(long_data["caps"]["first_contact_separations"])
    checks = 0
    failures = 0
    keys_seen = set()
    witness = None
    for phA in range(int(spA["q"])):
        for phB in range(int(spB["q"])):
            rA = mapA[phA]
            rB = mapB[phB]
            for s_val in separations:
                sep = int(s_val)
                while (sep - (rB - rA)) % p != 0:
                    sep += 1
                aL = 500 + ((rA - 500) % p)
                pa = {"species_id": "R110-S06", "phase": phA, "anchor": aL}
                pb = {"species_id": "R110-S01", "phase": phB, "anchor": aL + sep}
                cand = _find_first_contact(pa, pb, species, bg, scale0)
                checks += 1
                if cand is None:
                    failures += 1
                    continue
                keys_seen.add(tuple(cand["alignment_key"]))
                if tuple(cand["alignment_key"]) != (1, 12, 3, 9) or cand["delta"] != 39:
                    failures += 1
                if witness is None:
                    witness = cand
    return {
        "checks": checks,
        "failures": failures,
        "keys_seen": [list(k) for k in sorted(keys_seen)],
        "unique_key": [list(k) for k in sorted(keys_seen)] == [[1, 12, 3, 9]],
        "declared_separations": separations,
        "target_checks": long_data["inductive_certificate"]["first_contact_uniqueness"]["checks"],
        "target_failures": long_data["inductive_certificate"]["first_contact_uniqueness"]["failures"],
        "status": "replicated" if failures == 0 and [list(k) for k in sorted(keys_seen)] == [[1, 12, 3, 9]] else "qualified",
    }


def _event_prediction(long_data: Dict, collisions: Dict, scale0: Sequence[Dict],
                      T_verify: int) -> Dict:
    species = _species_lookup(collisions)
    bg_word = long_data["background"]["word"]
    p = int(long_data["background"]["p"])
    s = int(long_data["background"]["s"])
    N = int(long_data["initial_configuration"]["ring_size"])
    init_particles = [dict(pt) for pt in long_data["initial_configuration"]["particles"]]
    # independent initial row
    x0 = core.tile_word_int(bg_word, N)
    for pt in init_particles:
        sp = species[pt["species_id"]]
        x0 ^= core.template_mask(sp, int(pt["phase"]), int(pt["anchor"]) % N, N)
    init_bits = core.int_to_word_cell_order(x0, N)
    init_hash = core.sha256_text(init_bits)
    defect0 = x0 ^ core.tile_word_int(bg_word, N)
    init_defect_hash = core.sha256_text(core.int_to_word_cell_order(defect0, N))

    # direct CA rows
    direct_rows = [x0]
    cur = x0
    for _ in range(T_verify):
        cur = core.ring_step_int(cur, N, 110)
        direct_rows.append(cur)

    # active particles, events, prediction
    active = [dict(pt) for pt in init_particles]
    active_by_id = {pt["id"]: pt for pt in active}
    # keep original unscaled anchors for unwrapped reporting
    pending: List[Dict] = []
    events: List[Dict] = []
    predicted_rows: List[int] = []
    mismatches: List[Dict] = []
    temporal_gap = int(long_data["caps"]["temporal_gap"])
    overlap_violations = 0
    patch_support_checks = 0

    def bg_row(t: int) -> int:
        return core.background_from_pure_shift(bg_word, p, s, t, N)

    for t in range(0, T_verify + 1):
        # completed events drop out at their completion time
        pending = [ev for ev in pending if ev["t_completion"] > t]
        busy_ids = set()
        for ev in pending:
            busy_ids.update(ev["ids"])
        pts = [pt for pt in active if pt["id"] not in busy_ids]
        found = None
        for a in sorted(pts, key=lambda z: z["id"]):
            if a["species_id"] != "R110-S06":
                continue
            resA = (a["anchor"] - s * t) % p
            for b in sorted(pts, key=lambda z: z["id"]):
                if b["species_id"] != "R110-S01" or b is a:
                    continue
                resB = (b["anchor"] - s * t) % p
                sep = (b["anchor"] - a["anchor"]) % N
                for c in scale0:
                    key = c["alignment_key"]
                    if (int(a["phase"]) == key[0] and resA == key[1]
                            and int(b["phase"]) == key[2] and resB == key[3]
                            and sep == c["separation"]):
                        found = (c, a, b)
                        break
                if found:
                    break
            if found:
                break
        if found:
            c, a, b = found
            if t < (pending[-1]["t_completion"] if pending else -1):
                overlap_violations += 1
            min_other = None  # computed over the settling block after the event list is built
            ev = {
                "event_index": len(events),
                "t_event": t,
                "entry_tag": c["tag"],
                "alignment_key": list(c["alignment_key"]),
                "left_id": a["id"],
                "right_id": b["id"],
                "left_phase_at_event": int(a["phase"]),
                "right_phase_at_event": int(b["phase"]),
                "left_anchor_at_event_mod_N": int(a["anchor"]),
                "right_anchor_at_event_mod_N": int(b["anchor"]),
                "left_anchor_at_event": int(a["anchor"]),
                "right_anchor_at_event": int(b["anchor"]),
                "separation_actual": c["separation"],
                "onset": c["onset"],
                "t_ann": c["t_ann"],
                "t_completion": t + c["t_ann"],
                "pair_period": _lcm(int(species[a["species_id"]]["q"]), int(species[b["species_id"]]["q"])),
                "step_sep_per_period": (
                    int(species[b["species_id"]]["e"]) * (_lcm(int(species[a["species_id"]]["q"]), int(species[b["species_id"]]["q"])) // int(species[b["species_id"]]["q"]))
                    - int(species[a["species_id"]]["e"]) * (_lcm(int(species[a["species_id"]]["q"]), int(species[b["species_id"]]["q"])) // int(species[a["species_id"]]["q"]))
                ),
                "min_other_anchor_distance": min_other,
                "temporal_gap_required": temporal_gap,
            }
            ev["ids"] = {a["id"], b["id"]}
            ev["cert"] = c
            events.append(ev)
            pending.append({
                "t_start": t,
                "t_completion": t + c["t_ann"],
                "ids": {a["id"], b["id"]},
                "cert": c,
                "left_anchor": int(a["anchor"]),
                "event_index": len(events) - 1,
            })
            active = [pt for pt in active if pt["id"] not in (a["id"], b["id"])]

        # predicted row
        pred = bg_row(t)
        for pt in active:
            sp = species[pt["species_id"]]
            pred ^= core.template_mask(sp, int(pt["phase"]), int(pt["anchor"]) % N, N)
        for ev in pending:
            if ev["t_start"] <= t < ev["t_completion"]:
                tau = t - ev["t_start"]
                c = ev["cert"]
                if tau in c["patch_offsets"]:
                    for off in c["patch_offsets"][tau]:
                        pred ^= 1 << ((ev["left_anchor"] + off) % N)
        predicted_rows.append(pred)
        if pred != direct_rows[t]:
            if len(mismatches) < 50:
                diff = pred ^ direct_rows[t]
                mismatches.append({"t": t, "diff_cells": diff.bit_count(),
                                   "diff_offsets_first20": core.offsets_from_bits(diff)[:20]})
        # isolation check during pending blocks
        for ev in pending:
            if ev["t_start"] <= t < ev["t_completion"]:
                # every other active particle must be far from patch extent
                c = ev["cert"]
                ext = c["patch_extent"]
                for pt in active:
                    if pt["id"] in ev["ids"]:
                        continue
                    patch_support_checks += 1
                    # crude anchor-distance bound: other anchor must not be within
                    # the patch span (+1 radius) of the event left anchor
                    d = abs(((pt["anchor"] - ev["left_anchor"] + N // 2) % N) - N // 2)
                    if ext and d <= (ext[1] - ext[0]) + 2:
                        overlap_violations += 1
        # advance free active particles
        for pt in active:
            sp = species[pt["species_id"]]
            pt["anchor"] = (pt["anchor"] + int(sp["steps"][int(pt["phase"])])) % N
            pt["phase"] = (int(pt["phase"]) + 1) % int(sp["q"])

    # minimum circular anchor distance from any other live particle to either
    # participant anchor (event-time anchors) over the settling block
    for idx, ev in enumerate(events):
        participants_so_far = set().union(*[set(e["ids"]) for e in events[:idx + 1]])
        others = [pt for pt in init_particles if pt["id"] not in participants_so_far]
        part_anchors = [ev["left_anchor_at_event_mod_N"], ev["right_anchor_at_event_mod_N"]]
        min_other = None
        for tt in range(ev["t_event"], ev["t_completion"]):
            for op in others:
                sp = species[op["species_id"]]
                ph_o, a_o = core.advance_species(sp, int(op["phase"]), int(op["anchor"]), tt)
                a_o = a_o % N
                for pa in part_anchors:
                    d = abs(a_o - pa)
                    d = min(d, N - d)
                    if min_other is None or d < min_other:
                        min_other = d
        ev["min_other_anchor_distance"] = min_other
    # events ordering and disjoint next event times
    for i, ev in enumerate(events):
        ev["disjoint_next_event_t"] = events[i + 1]["t_event"] if i + 1 < len(events) else None
    min_gap = None
    for i in range(len(events) - 1):
        gap = events[i + 1]["t_event"] - events[i]["t_completion"]
        if min_gap is None or gap < min_gap:
            min_gap = gap

    # direct and predicted sequence hashes (long-lane header)
    width = (N + 3) // 4
    seq_header = f"round11_rule110_long;rule=110;p={p};L=7;N={N};T={T_verify};tag=direct_verify"
    direct_seq_hash = core.hash_rows_hex(direct_rows, N, seq_header)
    pred_seq_hash = core.hash_rows_hex(predicted_rows, N, seq_header)

    # tail state/time: surviving particles advanced from time 0 to T_pre
    T_pre = events[-1]["t_completion"] if events else 0
    removed_ids = set().union(*[set(ev["ids"]) for ev in events]) if events else set()
    tail_unwrapped = []
    tail_particles = []
    for pt in sorted(init_particles, key=lambda z: z["id"]):
        if pt["id"] in removed_ids:
            continue
        sp = species[pt["species_id"]]
        ph, a = core.advance_species(sp, int(pt["phase"]), int(pt["anchor"]), T_pre)
        tail_unwrapped.append({"id": pt["id"], "species_id": pt["species_id"],
                               "phase": ph, "anchor": a})
        tail_particles.append({"id": pt["id"], "species_id": pt["species_id"],
                               "phase": ph, "anchor": a % N})

    # tail recurrence and queries
    q_tail = int(species[tail_particles[0]["species_id"]]["q"]) if tail_particles else None
    e_tail = int(species[tail_particles[0]["species_id"]]["e"]) if tail_particles else None
    direct_rec_checks = 0
    direct_rec_failures = 0
    pred_rec_checks = 0
    pred_rec_failures = 0
    if q_tail is not None:
        for t in range(T_pre, T_verify - q_tail + 1):
            direct_rec_checks += 1
            if core.shift_cells_int(direct_rows[t], e_tail, N) != direct_rows[t + q_tail]:
                direct_rec_failures += 1
            pred_rec_checks += 1
            if core.shift_cells_int(predicted_rows[t], e_tail, N) != predicted_rows[t + q_tail]:
                pred_rec_failures += 1

    # base state at T_pre equals background plus tail templates
    base = bg_row(T_pre)
    for pt in tail_particles:
        base ^= core.template_mask(species[pt["species_id"]], pt["phase"], pt["anchor"], N)
    base_matches = base == direct_rows[T_pre] and base == predicted_rows[T_pre]
    # tail separation over q phases
    tail_min_dist = None
    tail_disjoint = True
    if len(tail_particles) == 2:
        for t in range(T_pre, T_pre + (q_tail or 1)):
            pts_t = []
            for tw in tail_unwrapped:
                sp = species[tw["species_id"]]
                ph, an = core.advance_species(sp, tw["phase"], tw["anchor"], t - T_pre)
                pts_t.append((ph, an))
            d = abs(pts_t[0][1] - pts_t[1][1])
            d = min(d, N - d)
            if tail_min_dist is None or d < tail_min_dist:
                tail_min_dist = d
            m0 = core.template_mask(species[tail_unwrapped[0]["species_id"]], pts_t[0][0], pts_t[0][1], N)
            m1 = core.template_mask(species[tail_unwrapped[1]["species_id"]], pts_t[1][0], pts_t[1][1], N)
            if m0 & m1:
                tail_disjoint = False

    # query records independently generated by tail recurrence from predicted rows
    query_records = []
    query_mismatches = []
    for rec in long_data["prediction"]["query_records"]:
        t = int(rec["t"])
        if t < T_pre:
            row = predicted_rows[t]
        else:
            rem = t - T_pre
            k, r = divmod(rem, q_tail)
            base_row = predicted_rows[T_pre + r]
            row = core.shift_cells_int(base_row, e_tail * k, N)
        row_hash = core.sha256_text(core.int_to_word_cell_order(row, N))
        predicted_particles = []
        for tw in tail_unwrapped:
            sp = species[tw["species_id"]]
            ph, an = core.advance_species(sp, tw["phase"], tw["anchor"], t - T_pre)
            predicted_particles.append({
                "id": tw["id"],
                "species_id": tw["species_id"],
                "phase": ph,
                "anchor": an,
                "anchor_mod_N": an % N,
                "anchor_mod_p": an % p,
                "defect_cells": len(sp["shapes"][ph]),
                "alignment_residue_mod_p": (an - s * t) % p,
            })
        own = {
            "t": t,
            "predicted_row_sha256": row_hash,
            "predicted_particles": predicted_particles,
            "predicted_defect_cells": sum(x["defect_cells"] for x in predicted_particles),
        }
        for key in ("t", "predicted_row_sha256", "predicted_defect_cells", "predicted_particles"):
            if rec.get(key) != own.get(key):
                query_mismatches.append({"t": t, "field": key, "own": own.get(key), "target": rec.get(key)})
        query_records.append(own)

    # compare our event log fields against target event log
    event_mismatches = []
    target_events = long_data["prediction"]["events"]
    if len(events) != len(target_events):
        event_mismatches.append({"field": "event_count", "own": len(events), "target": len(target_events)})
    for own, tgt in zip(events, target_events):
        for key in ("t_event", "entry_tag", "left_id", "right_id", "left_phase_at_event",
                    "right_phase_at_event", "onset", "t_ann", "t_completion", "separation_actual",
                    "pair_period", "step_sep_per_period", "min_other_anchor_distance",
                    "disjoint_next_event_t"):
            if key not in tgt:
                continue
            o_val = own.get(key)
            if key in ("left_anchor_at_event",):
                o_val = own.get("left_anchor_at_event")
            if o_val != tgt.get(key):
                event_mismatches.append({"event": own["event_index"], "field": key,
                                         "own": o_val, "target": tgt.get(key)})
        # anchor comparison mod N (target uses unwrapped anchors)
        if int(tgt["left_anchor_at_event"]) % N != own["left_anchor_at_event_mod_N"]:
            event_mismatches.append({"event": own["event_index"], "field": "left_anchor_mod_N",
                                     "own": own["left_anchor_at_event_mod_N"],
                                     "target": int(tgt["left_anchor_at_event"]) % N})
        if int(tgt["right_anchor_at_event"]) % N != own["right_anchor_at_event_mod_N"]:
            event_mismatches.append({"event": own["event_index"], "field": "right_anchor_mod_N",
                                     "own": own["right_anchor_at_event_mod_N"],
                                     "target": int(tgt["right_anchor_at_event"]) % N})

    return {
        "initial_row_sha256": init_hash,
        "initial_row_bits_match": init_bits == long_data["initial_configuration"]["initial_row_bits"],
        "initial_defect_sha256": init_defect_hash,
        "events": [{k: v for k, v in ev.items() if k not in ("cert", "ids")} for ev in events],
        "event_mismatches": event_mismatches,
        "direct_rows_sha256": direct_seq_hash,
        "predicted_rows_sha256": pred_seq_hash,
        "rows_compared": T_verify + 1,
        "mismatch_count": len(mismatches),
        "first_mismatch": mismatches[0] if mismatches else None,
        "sequence_hashes_equal": direct_seq_hash == pred_seq_hash,
        "target_direct_rows_sha256": long_data["direct_verification"]["direct_rows_sha256"],
        "target_predicted_rows_sha256": long_data["direct_verification"]["predicted_rows_sha256"],
        "direct_hash_matches_target": direct_seq_hash == long_data["direct_verification"]["direct_rows_sha256"],
        "predicted_hash_matches_target": pred_seq_hash == long_data["direct_verification"]["predicted_rows_sha256"],
        "tail_particles": tail_particles,
        "tail_unwrapped": tail_unwrapped,
        "T_pre": T_pre,
        "tail_min_anchor_distance": tail_min_dist,
        "tail_support_disjoint": tail_disjoint,
        "tail_base_state_matches": base_matches,
        "direct_recurrence_checks": direct_rec_checks,
        "direct_recurrence_failures": direct_rec_failures,
        "predicted_recurrence_checks": pred_rec_checks,
        "predicted_recurrence_failures": pred_rec_failures,
        "query_records": query_records,
        "query_mismatches": query_mismatches,
        "overlap_violations": overlap_violations,
        "min_inter_event_gap": min_gap,
        "patch_support_checks": patch_support_checks,
        "predicted_rows": predicted_rows,
        "direct_rows": direct_rows,
    }


def _verify_initial_preconditions(long_data: Dict, collisions: Dict) -> Dict:
    species = _species_lookup(collisions)
    N = int(long_data["initial_configuration"]["ring_size"])
    bg_word = long_data["background"]["word"]
    particles = long_data["initial_configuration"]["particles"]
    multiset = Counter(pt["species_id"] for pt in particles)
    base = core.tile_word_int(bg_word, N)
    masks = []
    for pt in particles:
        sp = species[pt["species_id"]]
        masks.append(core.template_mask(sp, int(pt["phase"]), int(pt["anchor"]) % N, N))
    pairwise_disjoint = True
    for i in range(len(masks)):
        for j in range(i + 1, len(masks)):
            if masks[i] & masks[j]:
                pairwise_disjoint = False
    sum_cells = sum(m.bit_count() for m in masks)
    xor_cells = 0
    for m in masks:
        xor_cells ^= m
    min_dist = None
    for i in range(len(particles)):
        for j in range(i + 1, len(particles)):
            d = abs(int(particles[i]["anchor"]) - int(particles[j]["anchor"])) % N
            d = min(d, N - d)
            if min_dist is None or d < min_dist:
                min_dist = d
    defect = core.tile_word_int(bg_word, N)
    # initial defect is XOR of templates
    for m in masks:
        defect ^= m
    return {
        "species_multiset": dict(sorted(multiset.items())),
        "matches_target_multiset": dict(sorted(multiset.items())) == long_data["initial_configuration"]["species_multiset"],
        "pairwise_disjoint": pairwise_disjoint,
        "sum_particle_defect_cells": sum_cells,
        "xor_defect_cells": xor_cells.bit_count(),
        "min_initial_anchor_distance": min_dist,
        "declared_min_anchor_separation": long_data["initial_configuration"]["precondition_check"]["declared_min_anchor_separation"],
        "target_min_initial_anchor_distance": long_data["initial_configuration"]["precondition_check"]["min_initial_anchor_distance"],
        "target_sum_particle_defect_cells": long_data["initial_configuration"]["precondition_check"]["sum_particle_defect_cells"],
        "status": "replicated"
        if pairwise_disjoint and sum_cells == xor_cells.bit_count() == 64
        and min_dist == long_data["initial_configuration"]["precondition_check"]["min_initial_anchor_distance"]
        else "qualified",
    }


def _attack_witnesses(long_data: Dict, collisions: Dict) -> Dict:
    species = _species_lookup(collisions)
    bg_word = long_data["background"]["word"]
    p = 14
    s = 10
    N = int(long_data["initial_configuration"]["ring_size"])
    witnesses = {}

    # 1. invalid alignment residue perturbation (same reflection/species, wrong residue)
    sp = species["R110-S06"]
    phase = 1
    valid_res = {int(a["anchor_residue"]) for a in sp["alignments"] if int(a["phase"]) == phase}
    assert len(valid_res) == 1
    valid_r = next(iter(valid_res))
    invalid_r = (valid_r + 1) % p
    a_valid = 1000 + ((valid_r - 1000) % p)
    a_invalid = 1000 + ((invalid_r - 1000) % p)
    x0_v = core.tile_word_int(bg_word, N) ^ core.template_mask(sp, phase, a_valid, N)
    x0_i = core.tile_word_int(bg_word, N) ^ core.template_mask(sp, phase, a_invalid, N)
    # direct vs free prediction for both
    def one_step_mismatch(x0, anchor):
        direct1 = core.ring_step_int(x0, N, 110)
        bg1 = core.background_from_pure_shift(bg_word, p, s, 1, N)
        ph1, a1 = core.advance_species(sp, phase, anchor, 1)
        pred1 = bg1 ^ core.template_mask(sp, ph1, a1, N)
        diff = direct1 ^ pred1
        return diff.bit_count(), core.offsets_from_bits(diff)[:10]
    v_cnt, v_off = one_step_mismatch(x0_v, a_valid)
    i_cnt, i_off = one_step_mismatch(x0_i, a_invalid)
    witnesses["invalid_alignment_residue"] = {
        "species": "R110-S06",
        "phase": phase,
        "valid_residue": valid_r,
        "invalid_residue": invalid_r,
        "valid_anchor": a_valid,
        "invalid_anchor": a_invalid,
        "valid_t1_mismatch_cells": v_cnt,
        "invalid_t1_mismatch_cells": i_cnt,
        "invalid_diff_offsets_first10": i_off,
        "first_mismatch_t": 1 if i_cnt else None,
        "status": "hypothesis_violation_witness" if (v_cnt == 0 and i_cnt > 0) else "qualified",
    }

    # 2. overlapping initial supports of two S06 particles
    sp0 = species["R110-S06"]
    phase0 = 0
    a0 = 1000
    a1 = 1006
    m0 = core.template_mask(sp0, phase0, a0, N)
    m1 = core.template_mask(sp0, phase0, a1, N)
    x_overlap = core.tile_word_int(bg_word, N) ^ m0 ^ m1
    sum_cells = m0.bit_count() + m1.bit_count()
    xor_cells = (m0 ^ m1).bit_count()
    direct1 = core.ring_step_int(x_overlap, N, 110)
    bg1 = core.background_from_pure_shift(bg_word, p, s, 1, N)
    pred_masks = 0
    for anchor in (a0, a1):
        ph1, a_next = core.advance_species(sp0, phase0, anchor, 1)
        pred_masks ^= core.template_mask(sp0, ph1, a_next, N)
    diff = direct1 ^ (bg1 ^ pred_masks)
    witnesses["overlapping_initial_supports"] = {
        "species": "R110-S06",
        "anchors": [a0, a1],
        "sum_template_cells": sum_cells,
        "xor_defect_cells_at_t0": xor_cells,
        "supports_overlap": bool(m0 & m1),
        "t1_direct_vs_free_xor_diff_cells": diff.bit_count(),
        "first_mismatch_t": 1 if diff.bit_count() else None,
        "status": "hypothesis_violation_witness" if (m0 & m1 and diff.bit_count() > 0) else "qualified",
    }

    # 3. ring boundary not a multiple of p
    N_bad = N + 1  # 2241 not divisible by 14
    bg_bad = core.tile_word_int(bg_word, N_bad)
    f_bg_bad = core.ring_step_int(bg_bad, N_bad, 110)
    shift_bad = core.shift_cells_int(bg_bad, s, N_bad)
    seam_diff = f_bg_bad ^ shift_bad
    witnesses["ring_boundary_not_multiple_of_p"] = {
        "ring_size": N_bad,
        "p": p,
        "N_mod_p": N_bad % p,
        "background_step_vs_shift_diff_cells": seam_diff.bit_count(),
        "diff_offsets_first10": core.offsets_from_bits(seam_diff)[:10],
        "status": "hypothesis_violation_witness" if seam_diff.bit_count() > 0 else "qualified",
    }

    # 4. catalogue/table coverage gap: approaching S03 + S01 is emergent, not covered
    entries = collisions["rule110"]["collision_table"]["entries"]
    pair_entries = [e for e in entries if e["species_pair"] == ["R110-S03", "R110-S01"]]
    pair_outcomes = Counter(e["outcome_kind"] for e in pair_entries)
    witnesses["catalogue_table_coverage_gap"] = {
        "pair": ["R110-S03", "R110-S01"],
        "committed_entries": len(pair_entries),
        "outcomes": dict(pair_outcomes),
        "first_witness_tag": pair_entries[0]["tag"] if pair_entries else None,
        "first_witness_outcome": pair_entries[0]["outcome_kind"] if pair_entries else None,
        "not_covered_by_long_pair_table": any(k != "annihilation" for k in pair_outcomes),
        "status": "hypothesis_scope_note",
    }

    return witnesses


def _verify_query_negative_and_caps(long_data: Dict, collisions: Dict) -> Dict:
    # verify the committed long negative control claims that can be checked exactly
    controls = {c["name"]: c for c in long_data["negative_controls"]}
    species = _species_lookup(collisions)
    N = int(long_data["initial_configuration"]["ring_size"])
    bg_word = long_data["background"]["word"]
    init_particles = long_data["initial_configuration"]["particles"]
    x0 = core.tile_word_int(bg_word, N)
    masks = []
    for pt in init_particles:
        m = core.template_mask(species[pt["species_id"]], int(pt["phase"]), int(pt["anchor"]) % N, N)
        masks.append(m)
        x0 ^= m
    out = {}
    c1 = controls.get("uncatalogued_single_cell_perturbation")
    if c1:
        cell = int(c1["perturbed_cell"])
        perturbed = x0 ^ (1 << cell)
        diff = perturbed ^ x0
        # decomposition check: cell not covered by any declared particle support
        covered = any((m >> cell) & 1 for m in masks)
        bg_bit = (core.tile_word_int(bg_word, N) >> cell) & 1
        out["uncatalogued_single_cell_perturbation"] = {
            "perturbed_cell": cell,
            "t0_diff_cells": diff.bit_count(),
            "t0_diff_offsets": core.offsets_from_bits(diff),
            "cell_covered_by_declared_templates": covered,
            "background_bit_at_cell": bg_bit,
            "precondition_valid": bool(covered),
            "target_first_mismatch_t": c1["first_mismatch_vs_declared_prediction"]["t"],
            "target_diff_cells": c1["first_mismatch_vs_declared_prediction"]["diff_cells"],
            "status": "replicated" if (not covered and diff.bit_count() == 1
                                       and c1["first_mismatch_vs_declared_prediction"]["diff_cells"] == 1) else "qualified",
        }
    c2 = controls.get("overlapping_valid_alignment_pair")
    if c2:
        changed = c2["changed_particle"]
        new_particles = [dict(p) for p in init_particles]
        for pt in new_particles:
            if int(pt["id"]) == int(changed["id"]):
                pt["anchor"] = int(changed["new_anchor"])
        new_masks = []
        new_x0 = core.tile_word_int(bg_word, N)
        for pt in new_particles:
            m = core.template_mask(species[pt["species_id"]], int(pt["phase"]), int(pt["anchor"]) % N, N)
            new_masks.append(m)
            new_x0 ^= m
        overlap_pairs = []
        sum_cells = sum(m.bit_count() for m in new_masks)
        xor_masks = 0
        for m in new_masks:
            xor_masks ^= m
        for i in range(len(new_masks)):
            for j in range(i + 1, len(new_masks)):
                if new_masks[i] & new_masks[j]:
                    overlap_pairs.append([int(new_particles[i]["id"]), int(new_particles[j]["id"])])
        min_dist = None
        for i in range(len(new_particles)):
            for j in range(i + 1, len(new_particles)):
                d = abs(int(new_particles[i]["anchor"]) - int(new_particles[j]["anchor"])) % N
                d = min(d, N - d)
                if min_dist is None or d < min_dist:
                    min_dist = d
        t0_diff = new_x0 ^ x0
        out["overlapping_valid_alignment_pair"] = {
            "overlap_pairs": overlap_pairs,
            "sum_particle_cells": sum_cells,
            "xor_defect_cells": xor_masks.bit_count(),
            "min_initial_anchor_distance": min_dist,
            "t0_diff_vs_declared_prediction_cells": t0_diff.bit_count(),
            "target_overlap_pairs": c2["precondition_check"]["violations"],
            "target_xor_defect_cells": c2["precondition_check"].get("xor_defect_cells"),
            "target_t0_diff_cells": c2["first_mismatch_vs_declared_prediction"]["diff_cells"],
            "precondition_valid": not overlap_pairs,
            "naive_probe_recomputed": False,
            "status": "replicated"
            if (overlap_pairs and xor_masks.bit_count() == c2["precondition_check"].get("xor_defect_cells")
                and t0_diff.bit_count() == c2["first_mismatch_vs_declared_prediction"]["diff_cells"])
            else "qualified",
        }
    c3 = controls.get("unsupported_species_pair_S03_S01")
    if c3:
        entries = collisions["rule110"]["collision_table"]["entries"]
        pair_entries = [e for e in entries if e["species_pair"] == ["R110-S03", "R110-S01"]]
        outcomes = Counter(e["outcome_kind"] for e in pair_entries)
        out["unsupported_species_pair_S03_S01"] = {
            "pair_outcomes": dict(outcomes),
            "target_pair_outcomes": c3.get("committed_collision_table_pair_S03_S01_outcomes"),
            "status": "replicated" if dict(outcomes) == c3.get("committed_collision_table_pair_S03_S01_outcomes") else "qualified",
        }
    return out


def verify_long_horizon(long_data: Dict, collisions: Dict, catalog: Dict) -> Dict:
    bg = _verify_background(long_data, catalog)
    species_block = _verify_declared_species(long_data, collisions, catalog)
    cycles = _verify_species_cycles(long_data, collisions)
    scatter = _verify_scattering_table(long_data, collisions)
    scale0 = scatter["scale0_certificates"]
    first_contact = _verify_first_contact_uniqueness(long_data, collisions, scale0)
    preconditions = _verify_initial_preconditions(long_data, collisions)
    T_verify = int(long_data["caps"]["T_verify"])
    prediction = _event_prediction(long_data, collisions, scale0, T_verify)
    # compare direct verification target fields
    direct_fields = {
        "rows_compared": long_data["direct_verification"]["rows_compared"],
        "mismatch_count": long_data["direct_verification"]["mismatch_count"],
        "sequence_hashes_equal": long_data["direct_verification"]["sequence_hashes_equal"],
        "target_direct_hash": long_data["direct_verification"]["direct_rows_sha256"],
        "target_predicted_hash": long_data["direct_verification"]["predicted_rows_sha256"],
    }
    prediction_summary = {
        "initial_row_bits_match": prediction["initial_row_bits_match"],
        "initial_row_sha256": prediction["initial_row_sha256"],
        "initial_defect_sha256": prediction["initial_defect_sha256"],
        "initial_row_sha256_matches_target": prediction["initial_row_sha256"] == long_data["initial_configuration"]["initial_row_sha256"],
        "initial_defect_sha256_matches_target": prediction["initial_defect_sha256"] == long_data["initial_configuration"]["initial_defect_sha256"],
        "T_verify": T_verify,
        "rows_compared": prediction["rows_compared"],
        "mismatch_count": prediction["mismatch_count"],
        "first_mismatch": prediction["first_mismatch"],
        "sequence_hashes_equal": prediction["sequence_hashes_equal"],
        "direct_rows_sha256": prediction["direct_rows_sha256"],
        "predicted_rows_sha256": prediction["predicted_rows_sha256"],
        "direct_hash_matches_target": prediction["direct_hash_matches_target"],
        "predicted_hash_matches_target": prediction["predicted_hash_matches_target"],
        "target": direct_fields,
        "events": prediction["events"],
        "event_mismatches": prediction["event_mismatches"],
        "overlap_violations": prediction["overlap_violations"],
        "min_inter_event_gap": prediction["min_inter_event_gap"],
        "tail_particles": prediction["tail_particles"],
        "tail_unwrapped": prediction["tail_unwrapped"],
        "T_pre": prediction["T_pre"],
        "tail_min_anchor_distance": prediction["tail_min_anchor_distance"],
        "tail_support_disjoint": prediction["tail_support_disjoint"],
        "tail_base_state_matches": prediction["tail_base_state_matches"],
        "direct_recurrence_checks": prediction["direct_recurrence_checks"],
        "direct_recurrence_failures": prediction["direct_recurrence_failures"],
        "predicted_recurrence_checks": prediction["predicted_recurrence_checks"],
        "predicted_recurrence_failures": prediction["predicted_recurrence_failures"],
        "query_records": prediction["query_records"],
        "query_mismatches": prediction["query_mismatches"],
        "target_query_records": long_data["prediction"]["query_records"],
    }
    attacks = _attack_witnesses(long_data, collisions)
    control_checks = _verify_query_negative_and_caps(long_data, collisions)

    # list proof hypotheses and their status as explicitly checked / conditional
    hypotheses = {
        "H_committed_artifacts_hash_fixed": long_data["committed_artifacts"][
            "experiments/round11_collisions/data/results.json"]["sha256"],
        "H_background_exact": bg["status"] == "replicated",
        "H_species_declared_match_collision_lane": species_block["status"] == "replicated",
        "H_species_cycles_all_alignments": cycles["status"] == "replicated",
        "H_scattering_24_entries_verified": scatter["status"] == "replicated",
        "H_first_contact_unique": first_contact["status"] == "replicated",
        "H_initial_preconditions": preconditions["status"] == "replicated",
        "H_event_series_reproduced": not prediction["event_mismatches"],
        "H_direct_verification_zero_mismatch": prediction["mismatch_count"] == 0,
        "H_tail_recurrence_direct_and_pred": (prediction["direct_recurrence_failures"] == 0
                                               and prediction["predicted_recurrence_failures"] == 0),
        "H_tail_support_disjoint": bool(prediction["tail_support_disjoint"]),
        "H_no_overlap_violations": prediction["overlap_violations"] == 0,
        "H_species_catalogue_complete_within_caps": False,
        "H_species_catalogue_complete_note": (
            "not established: catalogue/collision discovery are bounded caps and not exhaustive; "
            "the long-horizon proof is conditional on the declared two-species table and configuration"
        ),
    }
    total_mismatches = (
        (0 if bg["status"] == "replicated" else 1)
        + len(species_block["mismatches"])
        + cycles["total_failures"]
        + cycles["translation_failures"]
        + len(scatter["mismatches"])
        + first_contact["failures"]
        + (0 if preconditions["status"] == "replicated" else 1)
        + prediction["mismatch_count"]
        + len(prediction["event_mismatches"])
        + len(prediction["query_mismatches"])
        + prediction["direct_recurrence_failures"]
        + prediction["predicted_recurrence_failures"]
    )
    status = "replicated" if total_mismatches == 0 else "qualified"
    return {
        "background": bg,
        "declared_species": species_block,
        "species_cycles": cycles,
        "scattering_table": {k: v for k, v in scatter.items() if k not in ("all_certificates", "scale0_certificates")},
        "first_contact_uniqueness": first_contact,
        "initial_preconditions": preconditions,
        "prediction": prediction_summary,
        "attack_witnesses": attacks,
        "negative_control_checks": control_checks,
        "proof_hypotheses": hypotheses,
        "total_mismatches": total_mismatches,
        "verdict": status,
        "verdict_note": (
            "conditional central certificate replicated; proof is conditional on the declared "
            "configuration, fixed two-species table, finite ring N=2240 and exact finite checks; "
            "not a general Rule-110 prediction theorem"
        ),
    }
