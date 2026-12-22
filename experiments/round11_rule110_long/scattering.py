"""Certified scattering table and event-driven Rule-110 particle automaton.

The collision table is read from the committed Stage-A artifact
``experiments/round11_collisions/data/results.json``.  Every entry used by this
lane is *independently reproduced* from its declared key and the committed
species/background data: the initial row is reconstructed, evolved locally with
this lane's exact ECA primitives, and checked against all four committed
SHA-256 row-series hashes.  The event-driven automaton below then evolves
particles purely by species kinematics and certified table lookups; it never
calls the lattice update for the long-horizon prediction.
"""

from __future__ import annotations

from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

from . import core

SPECIES_PAIR = ("R110-S06", "R110-S01")
INITIAL_MARGIN = 14  # committed A4 collision-table initial clearance margin


class HypothesisViolation(RuntimeError):
    """Declared simulator preconditions are violated (negative-control path)."""


def _lcm(a: int, b: int) -> int:
    return a * b // gcd(a, b)


def _entry_key(e: Dict) -> Tuple[int, int, int, int]:
    al = e["alignment_pair"]
    return (
        al["left"]["phase"],
        al["left"]["anchor_residue"],
        al["right"]["phase"],
        al["right"]["anchor_residue"],
    )


def reproduce_committed_entry(
    committed: Dict,
    bg: Dict,
    species_by: Dict,
    entry: Dict,
) -> Dict:
    """Independently reconstruct one committed A4 collision entry.

    Returns the reconstructed defect rows ``D[0..T]`` together with the
    committed-vs-computed hash comparison and derived local patch data.
    """
    p = bg["p"]
    n = entry["ring_size"]
    T = entry["horizon"]
    if n % p != 0:
        raise ValueError("entry ring size is not a multiple of p")
    sp_left = species_by[entry["species_pair"][0]]
    sp_right = species_by[entry["species_pair"][1]]
    al_left = entry["alignment_pair"]["left"]
    al_right = entry["alignment_pair"]["right"]
    center = (n // 2 // p) * p
    delta0 = (al_right["anchor_residue"] - al_left["anchor_residue"]) % p
    clearance = sp_left["defect_width"] + INITIAL_MARGIN
    delta = delta0
    while delta < clearance:
        delta += p
    delta += entry["separation_scale"] * p
    if delta != entry["separation_actual"]:
        raise ValueError(f"separation reconstruction mismatch: {delta} != {entry['separation_actual']}")
    a1 = center - delta // 2
    a1 += (al_left["anchor_residue"] - a1) % p
    a2 = a1 + delta
    D1 = core.template_mask(sp_left["shapes"], al_left["phase"], a1, n)
    D2 = core.template_mask(sp_right["shapes"], al_right["phase"], a2, n)
    if D1 & D2:
        raise ValueError("committed entry initial supports overlap")
    init = core.background_row_at(bg, n, 0) ^ D1 ^ D2
    X = [init]
    D = [D1 ^ D2]
    cur = init
    for t in range(T):
        cur = core.step_ring(cur, n, 110)
        X.append(cur)
        D.append(cur ^ core.background_row_at(bg, n, t + 1))
    header = (
        f"round11_collisions;rule=110;p={bg['p']};L={bg['L']};N={n};T={T};"
        f"bg={','.join(bg['words'])};tag={entry['tag']}"
    )
    hashes = {
        "initial_row_sha256": core.sha256_text(core.int_to_word(init, n)),
        "final_row_sha256": core.sha256_text(core.int_to_word(X[-1], n)),
        "spacetime_sha256": core.hash_rows(X, n, header),
        "defect_spacetime_sha256": core.hash_rows(D, n, header + ";defect"),
    }
    verified = all(hashes[k] == entry["hashes"][k] for k in hashes)
    # first time the defect is empty and remains empty through the committed horizon
    t_ann = None
    for t in range(T + 1):
        if D[t] == 0 and all(D[u] == 0 for u in range(t, T + 1)):
            t_ann = t
            break
    offsets = [core.offsets_from_int(D[t]) for t in range(T + 1)]
    rel_extents = [
        [(off - a1) for off in offs]
        for offs in offsets[: (t_ann if t_ann is not None else T + 1)]
    ]
    flat = [x for row in rel_extents for x in row]
    return {
        "ring_size": n,
        "horizon": T,
        "tag": entry["tag"],
        "species_pair": list(entry["species_pair"]),
        "alignment_key": _entry_key(entry),
        "separation_scale": entry["separation_scale"],
        "separation_actual": delta,
        "a1_entry": a1,
        "a2_entry": a2,
        "initial_row_sha256": init,
        "D": D,
        "hashes_computed": hashes,
        "hashes_committed": {k: entry["hashes"][k] for k in hashes},
        "hashes_verified": verified,
        "outcome_kind": entry["outcome_kind"],
        "collision_onset_t": entry["collision_onset_t"],
        "t_ann": t_ann,
        "defect_empty_after_t_ann": t_ann is not None,
        "patch_offsets_rel_a1": rel_extents,
        "patch_extent_min": min(flat) if flat else 0,
        "patch_extent_max": max(flat) if flat else 0,
        "patch_cells_tau0": len(rel_extents[0]) if rel_extents else 0,
    }


def build_scattering_table(committed: Dict) -> Dict:
    """Reproduce the S06+S01 committed collision entries and index them."""
    bg = core.committed_background(committed)
    species = list(committed["collisions"]["species_discovery"]["rule110"]["species"])
    species += list(committed["collisions"]["rule110"]["collision_table"]["emergent_species"])
    species_by = {s["species_id"]: s for s in species}
    entries = committed["collisions"]["rule110"]["collision_table"]["entries"]
    selected = [
        e
        for e in entries
        if tuple(e["species_pair"]) == SPECIES_PAIR
    ]
    selected.sort(key=lambda e: (_entry_key(e), e["separation_scale"]))
    records: List[Dict] = []
    for e in selected:
        rec = reproduce_committed_entry(committed, bg, species_by, e)
        rec["entry_key_full"] = (_entry_key(e), e["separation_scale"])
        records.append(rec)
    scale0_by_key: Dict[Tuple[int, int, int, int], Dict] = {}
    for rec in records:
        if rec["separation_scale"] == 0:
            scale0_by_key[rec["alignment_key"]] = rec
    return {
        "background": bg,
        "species_by": species_by,
        "records": records,
        "scale0_by_key": scale0_by_key,
        "entry_count": len(records),
        "hashes_verified_count": sum(1 for r in records if r["hashes_verified"]),
        "hash_failures": [r["tag"] for r in records if not r["hashes_verified"]],
        "scale0_count": len(scale0_by_key),
        "all_scale0_annihilation": all(
            r["outcome_kind"] == "annihilation" and r["defect_empty_after_t_ann"]
            for r in scale0_by_key.values()
        ),
    }


def verify_first_contact_uniqueness(
    bg: Dict,
    species_by: Dict,
    table: Dict,
    separations: Sequence[int] = (120, 134, 148, 162, 176, 190, 204, 218),
) -> Dict:
    """Bounded exact check: every well-separated free S06+S01 approach first
    matches the same certified alignment key at first contact.

    For every pair of valid alignments and every declared congruence-valid far
    separation, the free kinematic event search is run and the minimum-time
    candidate is recorded.
    """
    spA = species_by[SPECIES_PAIR[0]]
    spB = species_by[SPECIES_PAIR[1]]
    mapA = core.alignment_residue_map(spA)
    mapB = core.alignment_residue_map(spB)
    p = bg["p"]
    checks = 0
    failures = 0
    keys_seen = set()
    for phA in range(spA["q"]):
        for phB in range(spB["q"]):
            rA = mapA[phA]
            rB = mapB[phB]
            for s in separations:
                # adjust separation to the congruence rB - rA (mod p)
                sep = s
                while (sep - (rB - rA)) % p != 0:
                    sep += 1
                particles = [
                    {"id": 0, "species_id": SPECIES_PAIR[0], "phase": phA, "anchor": 500 + ((rA - 500) % p)},
                    {"id": 1, "species_id": SPECIES_PAIR[1], "phase": phB, "anchor": 0},
                ]
                particles[1]["anchor"] = particles[0]["anchor"] + sep
                cand = pair_event_candidate(particles[0], particles[1], 0, 14 * 160, bg, spA, spB, mapA, mapB, table)
                checks += 1
                if cand is None:
                    failures += 1
                    continue
                keys_seen.add(cand["alignment_key"])
                if cand["alignment_key"] != (1, 12, 3, 9) or cand["delta"] != 39:
                    failures += 1
    keys_list = [list(k) for k in sorted(keys_seen)]
    return {
        "checks": checks,
        "failures": failures,
        "keys_seen": keys_list,
        "unique_key": keys_list == [[1, 12, 3, 9]],
        "declared_separations": list(separations),
    }


def pair_event_candidate(
    pa: Dict,
    pb: Dict,
    t0: int,
    n: int,
    bg: Dict,
    spA: Dict,
    spB: Dict,
    mapA: Dict[int, int],
    mapB: Dict[int, int],
    table: Dict,
) -> Optional[Dict]:
    """Earliest free-kinematic first-contact candidate for ordered pair (A fast, B slow)."""
    p = bg["p"]
    P = _lcm(spA["q"], spB["q"])
    # relative separation change over one pair period
    dispA = (P // spA["q"]) * spA["e"]
    dispB = (P // spB["q"]) * spB["e"]
    step_sep = dispB - dispA  # net change of (a_B - a_A) over P steps
    if step_sep >= 0:
        return None
    sep0 = (pb["anchor"] - pa["anchor"]) % n
    if sep0 == 0:
        sep0 = n
    best: Optional[Dict] = None
    for tau in range(P):
        phA_t, aA_t = core.advance(spA, pa["phase"], pa["anchor"], tau)
        phB_t, aB_t = core.advance(spB, pb["phase"], pb["anchor"], tau)
        key = (phA_t, mapA[phA_t], phB_t, mapB[phB_t])
        entry = table["scale0_by_key"].get(key)
        if entry is None:
            continue
        delta = entry["separation_actual"]
        sep_tau = sep0 + (aB_t - pb["anchor"]) - (aA_t - pa["anchor"])
        diff = sep_tau - delta
        if diff < 0:
            continue
        if diff % (-step_sep) != 0:
            continue
        k = diff // (-step_sep)
        t_ev = t0 + tau + P * k
        if t_ev < t0:
            continue
        if best is None or (t_ev, key) < (best["t_event"], best["alignment_key"]):
            best = {
                "t_event": t_ev,
                "alignment_key": key,
                "delta": delta,
                "entry_tag": entry["tag"],
                "pair_period": P,
                "step_sep_per_period": step_sep,
            }
    return best


def all_pair_candidates(
    particles: Sequence[Dict],
    t0: int,
    n: int,
    bg: Dict,
    table: Dict,
) -> Tuple[List[Dict], Dict]:
    """Earliest first-contact candidate for every ordered supported pair."""
    species_by = table["species_by"]
    spA = species_by[SPECIES_PAIR[0]]
    spB = species_by[SPECIES_PAIR[1]]
    mapA = core.alignment_residue_map(spA)
    mapB = core.alignment_residue_map(spB)
    cands: List[Dict] = []
    scans = 0
    for i, pa in enumerate(particles):
        if pa["species_id"] != SPECIES_PAIR[0]:
            continue
        for j, pb in enumerate(particles):
            if i == j or pb["species_id"] != SPECIES_PAIR[1]:
                continue
            scans += 1
            cand = pair_event_candidate(pa, pb, t0, n, bg, spA, spB, mapA, mapB, table)
            if cand is not None:
                cand["i"] = i
                cand["j"] = j
                cand["id_a"] = pa["id"]
                cand["id_b"] = pb["id"]
                cands.append(cand)
    cands.sort(key=lambda c: (c["t_event"], c["id_a"], c["id_b"], c["alignment_key"]))
    return cands, {
        "pair_scans": scans,
        "tau_probes": scans * _lcm(spA["q"], spB["q"]),
    }


def patch_mask(
    record: Dict,
    a1_anchor_at_event: int,
    tau: int,
    n: int,
) -> int:
    """Predicted local defect mask of a collision block at relative time ``tau``."""
    offs = record["patch_offsets_rel_a1"]
    if tau < 0 or tau >= len(offs):
        return 0
    mask = 0
    for rel in offs[tau]:
        mask ^= 1 << ((a1_anchor_at_event + rel) % n)
    return mask


def simulate_events(
    initial_particles: Sequence[Dict],
    n: int,
    table: Dict,
    T_horizon: Optional[int] = None,
    temporal_gap: int = 50,
) -> Dict:
    """Event-driven evolution by certified annihilation lookups only.

    Preconditions checked exactly:
    * every particle belongs to one of the two table species and is a valid
      permitted alignment at its current phase (checked by the residue map);
    * at every event, the pair matches a certified scale-0 entry
      (alignment key and exact separation), the entry is annihilating with a
      known completion time, and the local patch is disjoint from all other
      live particle defects throughout the block;
    * no disjoint pair has an earlier candidate event inside the block plus
      the declared temporal gap.

    Raises :class:`HypothesisViolation` on any violated precondition.
    """
    bg = table["background"]
    species_by = table["species_by"]
    spA = species_by[SPECIES_PAIR[0]]
    spB = species_by[SPECIES_PAIR[1]]
    mapA = core.alignment_residue_map(spA)
    mapB = core.alignment_residue_map(spB)
    particles = [dict(p) for p in initial_particles]
    for p in particles:
        if p["species_id"] not in SPECIES_PAIR:
            raise HypothesisViolation(f"unsupported species {p['species_id']}")
        mp = mapA if p["species_id"] == SPECIES_PAIR[0] else mapB
        if p["phase"] not in mp:
            raise HypothesisViolation(f"invalid phase {p['phase']} for {p['species_id']}")
        if p["anchor"] % bg["p"] != mp[p["phase"]]:
            raise HypothesisViolation(
                f"initial alignment violation for particle {p['id']}: "
                f"anchor mod p = {p['anchor'] % bg['p']} != {mp[p['phase']]}"
            )
    counters = {
        "pair_scans_total": 0,
        "tau_probes_total": 0,
        "event_candidates_evaluated": 0,
        "kinematic_advance_calls": 0,
        "patch_mask_lookups": 0,
        "separation_support_checks": 0,
        "lattice_updates": 0,
    }
    events: List[Dict] = []
    t = 0
    while True:
        cands, cstats = all_pair_candidates(particles, t, n, bg, table)
        counters["pair_scans_total"] += cstats["pair_scans"]
        counters["tau_probes_total"] += cstats["tau_probes"]
        counters["event_candidates_evaluated"] += len(cands)
        if not cands:
            break
        cand = cands[0]
        t_ev = cand["t_event"]
        if T_horizon is not None and t_ev > T_horizon:
            break
        i, j = cand["i"], cand["j"]
        pa, pb = particles[i], particles[j]
        record = table["scale0_by_key"][cand["alignment_key"]]
        if not record["hashes_verified"]:
            raise HypothesisViolation("collision entry hashes not verified")
        if record["outcome_kind"] != "annihilation" or record["t_ann"] is None:
            raise HypothesisViolation("supported event is not a certified annihilation")
        t_ann = record["t_ann"]
        t_comp = t_ev + t_ann
        # participant states at event time
        phA_ev, aA_ev = core.advance(spA, pa["phase"], pa["anchor"], t_ev - t)
        phB_ev, aB_ev = core.advance(spB, pb["phase"], pb["anchor"], t_ev - t)
        counters["kinematic_advance_calls"] += 2
        if phA_ev != cand["alignment_key"][0] or phB_ev != cand["alignment_key"][2]:
            raise HypothesisViolation("event phase mismatch")
        if (aA_ev - bg["s"] * t_ev) % bg["p"] != cand["alignment_key"][1]:
            raise HypothesisViolation("left alignment residue mismatch")
        if (aB_ev - bg["s"] * t_ev) % bg["p"] != cand["alignment_key"][3]:
            raise HypothesisViolation("right alignment residue mismatch")
        sep_actual = (aB_ev - aA_ev) % n
        if sep_actual == 0:
            sep_actual = n
        if sep_actual != cand["delta"]:
            raise HypothesisViolation(f"event separation mismatch {sep_actual} != {cand['delta']}")
        # no disjoint pair has an earlier candidate inside the block + temporal gap
        disjoint = [
            c for c in cands[1 :] if {c["id_a"], c["id_b"]}.isdisjoint({pa["id"], pb["id"]})
        ]
        disjoint_next = disjoint[0]["t_event"] if disjoint else None
        if disjoint_next is not None and disjoint_next < t_comp + temporal_gap:
            raise HypothesisViolation(
                f"temporal isolation violated: disjoint event at {disjoint_next} < {t_comp + temporal_gap}"
            )
        # support separation: patch disjoint from every other live particle defect
        # across the whole collision block
        min_other_anchor_distance = None
        for t_rel in range(t_ann):
            pmask = patch_mask(record, aA_ev, t_rel, n)
            counters["patch_mask_lookups"] += 1
            abs_t = t_ev + t_rel
            for k, pk in enumerate(particles):
                if k == i or k == j:
                    continue
                spk = species_by[pk["species_id"]]
                phk, ak = core.advance(spk, pk["phase"], pk["anchor"], abs_t - t)
                counters["kinematic_advance_calls"] += 1
                omask = core.template_mask(spk["shapes"], phk, ak, n)
                counters["separation_support_checks"] += 1
                if pmask & omask:
                    raise HypothesisViolation(
                        f"spatial isolation violated at t={abs_t} by particle {pk['id']}"
                    )
                # also track minimum circular anchor distance between other and participants
                for x in (aA_ev, aB_ev):
                    d = (ak - x) % n
                    d = min(d, n - d)
                    if min_other_anchor_distance is None or d < min_other_anchor_distance:
                        min_other_anchor_distance = d
        events.append(
            {
                "event_index": len(events),
                "t_event": t_ev,
                "t_completion": t_comp,
                "entry_tag": record["tag"],
                "alignment_key": list(cand["alignment_key"]),
                "separation_actual": cand["delta"],
                "pair_period": cand["pair_period"],
                "step_sep_per_period": cand["step_sep_per_period"],
                "left_id": pa["id"],
                "right_id": pb["id"],
                "left_species": pa["species_id"],
                "right_species": pb["species_id"],
                "left_phase_at_event": phA_ev,
                "left_anchor_at_event": aA_ev,
                "right_phase_at_event": phB_ev,
                "right_anchor_at_event": aB_ev,
                "onset": record["collision_onset_t"],
                "t_ann": t_ann,
                "disjoint_next_event_t": disjoint_next,
                "min_other_anchor_distance": min_other_anchor_distance,
                "temporal_gap_required": temporal_gap,
            }
        )
        # advance all particles to completion, then remove the annihilated pair
        for p in particles:
            sp = species_by[p["species_id"]]
            p["phase"], p["anchor"] = core.advance(sp, p["phase"], p["anchor"], t_comp - t)
            counters["kinematic_advance_calls"] += 1
        particles = [p for p in particles if p["id"] not in (pa["id"], pb["id"])]
        t = t_comp
    counters["kinematic_probes_total"] = 2 * counters["tau_probes_total"]
    return {
        "events": events,
        "final_particles": particles,
        "final_time": t,
        "counters": counters,
        "temporal_gap": temporal_gap,
    }
