"""Independent replication / attack of lane B1 (sustained long-horizon).

Fresh implementation; reads B1/Round-11/Round-13 ``results.json`` as data only.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from . import core

R54_CYCLE = ["0001", "1011", "0100", "1110"]
R110_WORDS = [
    "00010011011111",
    "00110111110001",
    "01111100010011",
    "11000100110111",
    "01001101111100",
    "11011111000100",
    "11110001001101",
]
R110_P = 14
R110_S = 10


def rows_to_text(rows: Sequence[int], n: int, header: str = "") -> str:
    lines = [header] if header else []
    for x in rows:
        lines.append("".join("1" if (x >> i) & 1 else "0" for i in range(n)))
    return "\n".join(lines)


def hash_rows(rows: Sequence[int], n: int, header: str = "") -> str:
    return core.sha256_text(rows_to_text(rows, n, header))


def hash_plain(x: int, n: int) -> str:
    return core.sha256_text(core.word_of(x, n))


# ---------------------------------------------------------------------------
# Rule-110 sustained seven-domain interface recurrence
# ---------------------------------------------------------------------------

def _build_r110_domain_row(
    ring_n: int, positions: Sequence[int], phases: Sequence[int]
) -> int:
    """Piecewise ether row: domain following cut position positions[i] uses
    phase phases[(i+1) % k] with B_t^phi[i] = w[(i - s t - phi) mod p]."""
    word = R110_WORDS[0]
    k = len(positions)
    row = 0
    for idx in range(k):
        start = positions[idx]
        end = positions[(idx + 1) % k]
        if end <= start:
            end += ring_n
        phi = phases[(idx + 1) % k]
        for i in range(start, end):
            if word[(i - phi) % R110_P] == "1":
                row |= 1 << (i % ring_n)
    return row


def verify_rule110_sustained(b1_data: Dict, r13_data: Dict, round11_collisions: Dict) -> Dict:
    out: Dict = {"checks": 0, "mismatches": 0, "mismatch_examples": []}

    def chk(ok: bool, label: str) -> None:
        out["checks"] += 1
        if not ok:
            out["mismatches"] += 1
            if len(out["mismatch_examples"]) < 20:
                out["mismatch_examples"].append(label)

    cert = b1_data["rule110"]["sustained_domain_interface"]
    dec = cert["declared"]
    ring_n = int(dec["ring_n"])
    positions = [int(v) for v in dec["cut_positions"]]
    phases = [int(v) for v in dec["domain_phases"]]
    chk(dec["ether_word"] == "00010011011111" and dec["p"] == 14 and dec["s_raw"] == 10,
        "declared_ether")
    chk([v % R110_P for v in positions] == dec["cut_alignments"],
        "cut_alignments_match_positions_mod_p")
    row0 = _build_r110_domain_row(ring_n, positions, phases)
    init_hash = hash_rows([row0], ring_n, "sustained")
    out["own_initial_row_sha256"] = init_hash
    chk(init_hash == cert["initial_row_sha256"], "initial_row_sha256_match")
    chk(init_hash == r13_data["experiment_sustained_multi_interface"]["initial_row_sha256"],
        "initial_hash_matches_round13_committed")
    chk(cert["initial_hash_matches_committed"] is True, "A1_reported_hash_match")
    # alternative phase indexing (without the +1 shift) does not match
    alt_row = 0
    word = R110_WORDS[0]
    k = len(positions)
    for idx in range(k):
        start = positions[idx]
        end = positions[(idx + 1) % k]
        if end <= start:
            end += ring_n
        phi = phases[idx]
        for i in range(start, end):
            if word[(i - phi) % R110_P] == "1":
                alt_row |= 1 << (i % ring_n)
    out["alternative_phase_indexing_matches"] = (
        hash_rows([alt_row], ring_n, "sustained") == cert["initial_row_sha256"]
    )
    chk(not out["alternative_phase_indexing_matches"], "phase_indexing_unique")

    # exact period-4 recurrence X_{t+4} = shift_{-2} X_t
    T_verify = int(cert["direct_verification"]["t_verify"])
    rows = [row0]
    x = row0
    for _ in range(T_verify):
        x = core.step_ring(x, 110, ring_n)
        rows.append(x)
    rec_checks = 0
    rec_fail = 0
    for t in range(T_verify - 4 + 1):
        rec_checks += 1
        if rows[t + 4] != core.shift_row(rows[t], -2, ring_n):
            rec_fail += 1
    out["recurrence_checks"] = rec_checks
    out["recurrence_failures"] = rec_fail
    chk(rec_fail == 0, "recurrence_period4_displacement_minus2")
    # predicted series (recurrence) vs direct prefix: direct check is implied by
    # the base recurrence; also check the recorded prefix series hashes can be
    # reproduced from base rows 0..3.
    # Continue direct to the full horizon and verify all four recorded spot hashes.
    x = rows[T_verify]
    cur_t = T_verify
    spot = {int(s["t"]): s["row_sha256"] for s in cert["spot_checks"]}
    spot_ok = {}
    T = max(spot)
    for t in range(T_verify + 1, T + 1):
        x = core.step_ring(x, 110, ring_n)
        if t in spot:
            spot_ok[t] = hash_plain(x, ring_n) == spot[t]
    out["spot_hash_matches"] = {str(k): v for k, v in sorted(spot_ok.items())}
    chk(all(spot_ok.values()) and len(spot_ok) == 4, "spot_hashes_4_match")

    # negative control: flip cell 575 at t=0 -> first mismatch at t=1
    flipped = row0 ^ (1 << 575)
    diff = core.step_ring(row0, 110, ring_n) ^ core.step_ring(flipped, 110, ring_n)
    cells, _ = core.defect_cells_span(diff)
    out["negative_control_flip_575"] = {"mismatch_cells": cells, "t": 1}
    chk(cells == cert["negative_control_flip_575"]["mismatch_cells"]
        and cert["negative_control_flip_575"]["t"] == 1, "negative_control_flip_575")

    # interface schedule and costs
    lengths0 = [
        (positions[(i + 1) % k] - positions[i]) % ring_n for i in range(k)
    ]
    chk(lengths0 == cert["interface_schedule"]["domain_lengths_at_r"][0],
        "domain_lengths_r0")
    chk(cert["interface_schedule"]["events"] == 0
        and cert["interface_schedule"]["collision_recurrent"] is False
        and cert["interface_schedule"]["sustained"] is True, "interface_schedule_flags")
    chk(cert["recurrence"]["period"] == 4 and cert["recurrence"]["displacement"] == -2
        and cert["recurrence"]["base_cuts_match_declared_at_r0"] is True,
        "A1_recurrence_fields")
    cost = cert["cost"]
    chk(cost["hypothetical_direct_cell_steps"] == ring_n * T == 112000000,
        "cost_hypothetical")
    chk(cost["direct_verification_cell_steps"] == ring_n * T_verify == 2240000,
        "cost_direct_prefix")
    chk(cost["direct_horizon_cell_steps_used"] == ring_n * T == 112000000,
        "cost_direct_horizon")
    chk(cost["event_driven_interface_operations"] == k * T == 700000,
        "cost_interface_ops")
    chk(cost["predictor_base_lattice_steps"] == 3, "cost_base_lattice_steps")

    # extended 10-species sample direct replay (20 recorded representative entries)
    sample = b1_data["rule110"]["extended_10species_sample"]
    sd = round11_collisions["species_discovery"]["rule110"]
    species = {}
    for s in sd["species"]:
        species[s["species_id"]] = {
            "q": int(s["q"]), "d": int(s["e"]),
            "shapes": [list(map(int, sh)) for sh in s["shapes"]],
            "steps": [int(v) for v in s["steps"]],
            "width": int(s["defect_width"]),
        }
    for s in round11_collisions["rule110"]["collision_table"]["emergent_species"]:
        species[s["species_id"]] = {
            "q": int(s["q"]), "d": int(s["e"]),
            "shapes": [list(map(int, sh)) for sh in s["shapes"]],
            "steps": [int(v) for v in s["steps"]],
            "width": int(s["defect_width"]),
        }
    n980 = 980
    T = 220
    bgs = [core.row_of_word(R110_WORDS[t % 7], n980) for t in range(T + 1)]
    sample_checks = 0
    sample_fail = 0
    for ent in sample["entries_sample"]:
        sid_l, sid_r = ent["pair"]
        sp_l, sp_r = species[sid_l], species[sid_r]
        al = ent["alignment_pair"]
        delta = int(ent["separation"])
        center = (n980 // 2 // R110_P) * R110_P
        a1 = center - delta // 2
        a1 += (int(al[0]["anchor_residue"]) - a1) % R110_P
        a2 = a1 + delta
        Dl = sum(1 << ((a1 + o) % n980) for o in sp_l["shapes"][int(al[0]["phase"])])
        Dr = sum(1 << ((a2 + o) % n980) for o in sp_r["shapes"][int(al[1]["phase"])])
        cur = bgs[0] ^ Dl ^ Dr
        Ds = [Dl ^ Dr]
        for t in range(T):
            cur = core.step_ring(cur, 110, n980)
            Ds.append(cur ^ bgs[t + 1])
        # onset
        an_l, an_r = a1, a2
        ph_l, ph_r = int(al[0]["phase"]), int(al[1]["phase"])
        onset = None
        for t in range(T + 1):
            free = sum(1 << ((an_l + o) % n980) for o in sp_l["shapes"][ph_l]) ^ sum(
                1 << ((an_r + o) % n980) for o in sp_r["shapes"][ph_r]
            )
            if Ds[t] != free:
                onset = t
                break
            an_l += sp_l["steps"][ph_l]
            ph_l = (ph_l + 1) % sp_l["q"]
            an_r += sp_r["steps"][ph_r]
            ph_r = (ph_r + 1) % sp_r["q"]
        cells, _ = core.defect_cells_span(Ds[T])
        sample_checks += 2
        if onset != ent["onset"] or cells != ent["D_T_size"]:
            sample_fail += 1
            if len(out["mismatch_examples"]) < 20:
                out["mismatch_examples"].append(
                    f"sample:{ent['pair']}:onset {onset}!={ent['onset']} cells {cells}!={ent['D_T_size']}"
                )
    out["extended_sample_checks"] = sample_checks
    out["extended_sample_failures"] = sample_fail
    chk(sample_fail == 0, "extended_sample_replay")
    chk(sample["summary"]["multi_outgoing_resolved"] == 0, "multi_outgoing_zero")
    chk(sample["summary"]["pairs_sampled"] == 35, "pairs_sampled_35")

    out["status"] = "replicated" if out["mismatches"] == 0 else "discrepancies"
    return out


# ---------------------------------------------------------------------------
# Rule-54 regenerative collision and interacting long horizon
# ---------------------------------------------------------------------------

def _rule54_templates():
    """Re-derive Rule-54 moving templates and stationary width-12 candidates."""
    return {
        "L": {"shapes": [[0, 1]], "steps": [-1], "q": 1, "d": -1, "width": 2},
        "R": {"shapes": [[0, 1]], "steps": [1], "q": 1, "d": 1, "width": 2},
    }


def _discover_stationary_w12() -> List[Dict]:
    """Bounded own discovery of stationary (q=4,d=0,width=12) Rule-54 species."""
    n = 160
    mask = (1 << n) - 1
    B = [core.row_of_word(R54_CYCLE[t % 4], n) for t in range(12)]

    def span(x: int) -> int:
        return core.defect_cells_span(x)[1]

    out: List[Dict] = []
    seen = set()
    center = 80
    for anchor_off in range(4):
        for subset in range(1 << 11):
            support = [0] + [1 + j for j in range(11) if (subset >> j) & 1]
            if max(support) > 11:
                continue
            D0 = sum(1 << ((center + anchor_off + o) % n) for o in support)
            if span(D0) > 12:
                continue
            cur = B[0] ^ D0
            rows = [D0]
            ok = True
            for t in range(1, 9):
                cur = core.step_ring(cur, 54, n)
                Dt = cur ^ B[t]
                if span(Dt) > 12:
                    ok = False
                    break
                rows.append(Dt)
            if not ok or not all(rows[t] == rows[t + 4] for t in range(5)):
                continue
            shapes = []
            anchors = []
            for t in range(4):
                positions = core.bit_positions(rows[t])
                if not positions:
                    ok = False
                    break
                lo = positions[0]
                anchors.append(lo - center)
                shapes.append(tuple(p - lo for p in positions))
            if not ok or max(max(sh) for sh in shapes) + 1 != 12:
                continue
            steps = [anchors[1] - anchors[0], anchors[2] - anchors[1],
                     anchors[3] - anchors[2], anchors[0] - anchors[3]]
            if sum(steps) != 0:
                continue
            cs, cst = core.canonical_shapes_steps(shapes, steps)
            key = (cs, cst)
            if key in seen:
                continue
            seen.add(key)
            out.append({
                "q": 4, "d": 0,
                "shapes": [list(s) for s in cs],
                "steps": list(cst),
                "width": 12,
            })
    return out


def _find_alignments_rule54(sp: Dict) -> List[Tuple[int, int]]:
    n = 160
    center = 80
    B = [core.row_of_word(R54_CYCLE[t % 4], n) for t in range(60)]
    q = sp["q"]
    horizon = 40
    out = []
    for phase0 in range(q):
        for a0 in range(4):
            anchor = center + a0
            D0 = sum(1 << ((anchor + o) % n) for o in sp["shapes"][phase0])
            cur = B[0] ^ D0
            ok = True
            for t in range(horizon + 1):
                D = cur ^ B[t]
                ph, aa = phase0, anchor
                for _ in range(t):
                    aa += sp["steps"][ph]
                    ph = (ph + 1) % q
                expect = sum(1 << ((aa + o) % n) for o in sp["shapes"][ph])
                if D != expect:
                    ok = False
                    break
                if t < horizon:
                    cur = core.step_ring(cur, 54, n)
            if ok:
                out.append((phase0, a0))
    return out


def verify_rule54_sustained(b1_data: Dict, round11_collisions: Dict) -> Dict:
    out: Dict = {"checks": 0, "mismatches": 0, "mismatch_examples": []}

    def chk(ok: bool, label: str) -> None:
        out["checks"] += 1
        if not ok:
            out["mismatches"] += 1
            if len(out["mismatch_examples"]) < 20:
                out["mismatch_examples"].append(label)

    # 1. ether cycle reproduced from the rule
    x = core.int_of_word("0001")
    cyc = [core.word_of(x, 4)]
    for _ in range(3):
        x = core.step_ring(x, 54, 4)
        cyc.append(core.word_of(x, 4))
    out["own_ether_cycle"] = cyc
    chk(cyc == R54_CYCLE, "rule54_ether_cycle")
    chk(core.step_ring(core.int_of_word(cyc[-1]), 54, 4) == core.int_of_word(cyc[0]),
        "rule54_ether_cycle_closes")

    # 2. derive L/R from committed Round-11 data and verify alignments
    sd = round11_collisions["species_discovery"]["rule54"]["species"]
    by_id = {s["species_id"]: s for s in sd}
    L = {
        "shapes": [list(map(int, sh)) for sh in by_id["R54-S01"]["shapes"]],
        "steps": [int(v) for v in by_id["R54-S01"]["steps"]],
        "q": int(by_id["R54-S01"]["q"]), "d": int(by_id["R54-S01"]["e"]),
        "width": int(by_id["R54-S01"]["defect_width"]),
    }
    R = {
        "shapes": [list(map(int, sh)) for sh in by_id["R54-S03"]["shapes"]],
        "steps": [int(v) for v in by_id["R54-S03"]["steps"]],
        "q": int(by_id["R54-S03"]["q"]), "d": int(by_id["R54-S03"]["e"]),
        "width": int(by_id["R54-S03"]["defect_width"]),
    }
    chk(_find_alignments_rule54(L) == [(0, 0)], "L_alignment_0_0")
    chk(_find_alignments_rule54(R) == [(0, 1)], "R_alignment_0_1")

    # 3. bounded own discovery of stationary width-12 candidates; select the one
    # matching the declared alignments [(1,1),(3,3)] and the B1 initial-row hash.
    lh = b1_data["rule54"]["long_horizon"]
    species_table = b1_data["rule54"]["collision_certificate"]["species"]
    chk(species_table["L"]["canonical_id"] == "R54-06ffd50da866", "L_id_record")
    chk(species_table["R"]["canonical_id"] == "R54-7b91305eb490", "R_id_record")
    s12_decl_alignments = [
        (int(a["phase"]), int(a["anchor_residue"]))
        for a in species_table["S12"]["alignments"]
    ]
    candidates = _discover_stationary_w12()
    filtered = [c for c in candidates if _find_alignments_rule54(c) == s12_decl_alignments]
    out["stationary_w12_candidates"] = {
        "total": len(candidates),
        "matching_declared_alignments": len(filtered),
    }
    chk(len(candidates) >= 1 and len(filtered) >= 1, "stationary_w12_discovery")

    ring_n = int(lh["ring_n"])
    anchor_s = int(lh["initial_particles"][0]["anchor"])
    phase_s = int(lh["initial_particles"][0]["phase"])
    anchor_l = int(lh["initial_particles"][1]["anchor"])
    phase_l = int(lh["initial_particles"][1]["phase"])
    bg4 = [core.row_of_word(w, ring_n) for w in R54_CYCLE]
    B0 = bg4[0]

    def tmask(sp: Dict, phase: int, anchor: int) -> int:
        return sum(1 << ((anchor + o) % ring_n) for o in sp["shapes"][phase])

    hash_matches = []
    chosen = None
    row0 = None
    for cand in filtered:
        D0 = tmask(cand, phase_s, anchor_s) ^ tmask(L, phase_l, anchor_l)
        r0 = B0 ^ D0
        if hash_plain(r0, ring_n) == lh["initial_row_sha256"]:
            hash_matches.append(cand)
            chosen = cand
            row0 = r0
            break
    out["S12_hash_selected"] = chosen is not None
    out["S12_hash_match_candidates"] = len(hash_matches)
    chk(chosen is not None, "S12_initial_row_hash_match")
    if chosen is None:
        out["status"] = "discrepancies"
        return out
    out["S12_shapes"] = chosen["shapes"]
    out["S12_steps"] = chosen["steps"]

    # 4. direct evolution and event-driven prediction
    pre_particles = [("S12", chosen, phase_s, anchor_s), ("L", L, phase_l, anchor_l)]
    out_particles = []
    for part in lh["collision_schedule"]["prelude_events"][0]["outgoing_particles"]:
        sp = chosen if part["label"] == "S12" else (L if part["label"] == "L" else R)
        out_particles.append((part["label"], sp, int(part["phase"]), int(part["anchor"])))
    t_onset = int(lh["collision_schedule"]["prelude_events"][0]["t_onset"])
    t_settle = int(lh["collision_schedule"]["prelude_events"][0]["t_settle"])

    def advance(sp: Dict, phase: int, anchor: int, dt: int) -> Tuple[int, int]:
        ph, a = phase, anchor
        for _ in range(dt):
            a = (a + sp["steps"][ph]) % ring_n
            ph = (ph + 1) % sp["q"]
        return ph, a

    def prediction(t: int) -> Optional[int]:
        if t <= t_onset:
            particles = [advance(sp, ph, an, t) + (sp,) for _, sp, ph, an in pre_particles]
            particles = [(sp, ph, an) for ph, an, sp in particles]
        elif t >= t_settle:
            particles = []
            for _, sp, ph, an in out_particles:
                ph2, an2 = advance(sp, ph, an, t - t_settle)
                particles.append((sp, ph2, an2))
        else:
            return None
        D = 0
        for sp, ph, an in particles:
            D ^= tmask(sp, ph, an)
        return bg4[t % 4] ^ D

    # direct prefix 0..300: compare outside collision window
    x = row0
    direct = [x]
    for _ in range(300):
        x = core.step_ring(x, 54, ring_n)
        direct.append(x)
    compared = 0
    mism = 0
    first_mismatch = None
    window_lo = int(lh["direct_verification"]["collision_window"][0])
    window_hi = int(lh["direct_verification"]["collision_window"][1])
    for t in range(301):
        p = prediction(t)
        if p is None or (window_lo <= t < window_hi):
            continue
        compared += 1
        if p != direct[t]:
            mism += 1
            if first_mismatch is None:
                first_mismatch = t
    # find first mismatch inside window too (should be window_lo)
    onset_own = None
    for t in range(301):
        p = prediction(t)
        if p is not None and p != direct[t]:
            onset_own = t
            break
    out["prefix"] = {
        "rows_compared_outside_window": compared,
        "mismatches": mism,
        "first_mismatch_outside": first_mismatch,
        "first_mismatch_any": onset_own,
        "window": [window_lo, window_hi],
    }
    chk(compared == lh["direct_verification"]["rows_compared_outside_collision_window"],
        "prefix_rows_compared_213")
    chk(mism == 0, "prefix_mismatches_0")
    chk(onset_own == t_onset, "interaction_onset_32")

    # continue direct to T=10000; compare every row with prediction after settle
    x = direct[300]
    tail_mism = 0
    tail_checks = 0
    spot = {int(s["t"]): s for s in lh["spot_checks"]}
    for t in range(301, 10001):
        x = core.step_ring(x, 54, ring_n)
        if t >= t_settle:
            tail_checks += 1
            if prediction(t) != x:
                tail_mism += 1
        if t in spot:
            p = prediction(t)
            if hash_plain(x, ring_n) != spot[t]["row_sha256"] or p != x:
                tail_mism += 1
    out["tail"] = {"rows_checked": tail_checks, "mismatches": tail_mism}
    chk(tail_mism == 0, "tail_collision_free_to_10000")
    chk(len(spot) == 3, "three_spot_checks")

    # final predicted particles: advance the post-settle outgoing particles to T
    final_own = []
    for _, sp, ph, an in out_particles:
        ph2, an2 = advance(sp, ph, an, 10000 - t_settle)
        final_own.append((ph2, an2))
    declared_final = sorted(
        (int(p["phase"]), int(p["anchor"]) % ring_n)
        for p in lh["predicted_final_particles"]
    )
    out["final_particles"] = {
        "own": sorted(final_own),
        "declared": declared_final,
    }
    chk(sorted(final_own) == declared_final, "final_particles_from_kinematics")

    # negative controls
    flip = row0 ^ (1 << ((ring_n // 2) + 500))
    d1 = core.step_ring(row0, 54, ring_n) ^ core.step_ring(flip, 54, ring_n)
    cells, _ = core.defect_cells_span(d1)
    nc = lh["negative_controls"]
    out["far_cell_flip"] = {"mismatch_cells": cells}
    chk(cells == nc["far_cell_flip_first_mismatch"]["mismatch_cells"]
        and nc["far_cell_flip_first_mismatch"]["t"] == 1, "far_cell_flip")
    declared_overlap = (
        tmask(chosen, phase_s, anchor_s) & tmask(L, phase_l, anchor_l)
    ).bit_count()
    overlapping_overlap = (
        tmask(chosen, phase_s, anchor_s) & tmask(L, phase_l, anchor_s)
    ).bit_count()
    out["mask_overlaps"] = {
        "declared": declared_overlap,
        "overlapping_placement": overlapping_overlap,
    }
    chk(declared_overlap == nc["declared_placement_mask_overlap_bits"] == 0,
        "declared_mask_overlap_0")
    chk(overlapping_overlap == nc["overlapping_placement_mask_overlap_bits"] > 0,
        "overlapping_mask_overlap_positive")

    # cost arithmetic and honest obstruction flags
    cost = lh["cost"]
    chk(cost["hypothetical_direct_cell_steps"] == ring_n * 10000 == 480000000,
        "cost_hypothetical")
    chk(cost["direct_verification_cell_steps"] == ring_n * 300 == 14400000,
        "cost_direct_prefix")
    chk(cost["direct_horizon_cell_steps_used"] == ring_n * 10000 == 480000000,
        "cost_direct_horizon")
    chk(cost["event_driven_collision_lookups"] == 1, "cost_lookups_1")
    chk(cost["event_driven_particle_advances"] == 11, "cost_particle_advances_11")
    chk(cost["predictor_base_lattice_steps"] == 0, "cost_base_steps_0")
    cs = lh["collision_schedule"]
    chk(cs["event_count"] == 1 and cs["collision_recurrent"] is False
        and cs["collisions_per_period"] == 0 and cs["period"] is None,
        "honest_obstruction_flags")
    # our own tail verification confirms the schedule has 1 prelude interaction
    # and a collision-free tail (0 further collisions to T=10000) -> not >=2.

    out["status"] = "replicated" if out["mismatches"] == 0 else "discrepancies"
    return out
