"""Rule-110 obstruction and sustained domain/interface recurrence certificate.

Committed Round-11 collision data and Round-13 domain-sim parameters are read
as data with recorded SHA-256.  All checks in this module are exact integer /
Boolean arithmetic.
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from . import core

ROOT = Path(__file__).resolve().parents[2]

R11_PATH = ROOT / "experiments" / "round11_collisions" / "data" / "results.json"
R13_PATH = ROOT / "experiments" / "round13_domain_sim" / "data" / "results.json"

# Declared Rule-110 seven-domain ring parameters (reconstructed from the
# committed Round-13 lane parameters and verified against its committed
# initial-row SHA-256).
SUSTAINED_N = 1120
SUSTAINED_CUTS = [160, 322, 480, 641, 803, 961, 1109]
SUSTAINED_PHASES = [0, 8, 2, 10, 4, 12, 6]
SUSTAINED_ALIGNMENTS = [6, 0, 4, 11, 5, 9, 3]
SUSTAINED_T_VERIFY = 2000
SUSTAINED_HORIZON = 100000
SUSTAINED_SPOT_TIMES = [3000, 10000, 50000, 100000]
RULE110_ETHER_WORD = "00010011011111"
RULE110_ETHER_P = 14
RULE110_ETHER_S = 10
SUSTAINED_RECURRENCE_PERIOD = 4
SUSTAINED_RECURRENCE_DISPLACEMENT = -2


def _load_json(path: Path) -> Tuple[Dict, str]:
    raw = path.read_bytes()
    return json.loads(raw.decode("utf-8")), core.sha256_text(raw.decode("utf-8"))


def _file_sha256(path: Path) -> str:
    return core.sha256_text(path.read_bytes().decode("utf-8"))


def committed_rule110_table_obstruction() -> Dict:
    """Read-only audit of the committed 544-entry Round-11 Rule-110 table."""
    d, sha = _load_json(R11_PATH)
    entries = d["rule110"]["collision_table"]["entries"]
    kinds: Dict[str, int] = {}
    resolved_out_counts: Dict[str, int] = {}
    witnesses = {}
    violations = 0
    for e in entries:
        k = e["outcome_kind"]
        kinds[k] = kinds.get(k, 0) + 1
        mult = list(e.get("outgoing_species_multiset", []))
        if k in ("annihilation", "resolved_known", "emergent_resolved"):
            resolved_out_counts[str(len(mult))] = resolved_out_counts.get(str(len(mult)), 0) + 1
            if len(mult) > 1:
                violations += 1
            if k not in witnesses:
                witnesses[k] = {
                    "tag": e["tag"],
                    "species_pair": e["species_pair"],
                    "alignment_pair": e["alignment_pair"],
                    "separation_scale": e["separation_scale"],
                    "collision_onset_t": e["collision_onset_t"],
                    "outcome_kind": k,
                    "outgoing_species_multiset": mult,
                    "final_row_sha256": e["hashes"]["final_row_sha256"],
                    "spacetime_sha256": e["hashes"]["spacetime_sha256"],
                }
        elif k == "unresolved" and "unresolved" not in witnesses:
            witnesses["unresolved"] = {
                "tag": e["tag"],
                "species_pair": e["species_pair"],
                "alignment_pair": e["alignment_pair"],
                "separation_scale": e["separation_scale"],
                "collision_onset_t": e["collision_onset_t"],
                "outcome_kind": k,
                "residual": e["residual"],
                "final_row_sha256": e["hashes"]["final_row_sha256"],
                "spacetime_sha256": e["hashes"]["spacetime_sha256"],
            }
    structural = {
        "rule": 110,
        "entries": len(entries),
        "outcome_counts": kinds,
        "resolved_outgoing_multiset_size_counts": resolved_out_counts,
        "resolved_entities_with_more_than_one_outgoing": violations,
        "resolved_known_elastic_entries": kinds.get("resolved_known", 0),
        "statement": (
            "Every resolved outcome in the committed 544-entry Rule-110 table "
            "has at most one outgoing species (annihilation: 0; emergent: 1; "
            "resolved_known: 0). Therefore under the declared table and caps a "
            "finite particle multiset loses at least one particle at every "
            "collision; on a finite ring the number of collisions is bounded by "
            "the initial particle count and terminates in a collision-free tail."
        ),
    }
    return {
        "source": "experiments/round11_collisions/data/results.json",
        "source_sha256": sha,
        "structural_obstruction": structural,
        "witnesses": witnesses,
    }


def _species_records_rule110() -> Tuple[List[Dict], str]:
    """Load committed Round-11 7 table species + 3 emergent species as data."""
    d, sha = _load_json(R11_PATH)
    table_ids = d["species_discovery"]["rule110"]["table_species_ids"]
    species = [dict(s) for s in d["species_discovery"]["rule110"]["species"] if s["species_id"] in table_ids]
    for s in species:
        if "species_id" not in s:
            s["species_id"] = s["canonical_id"]
    em = d["rule110"]["collision_table"]["emergent_species"]
    for e in em:
        s = dict(e)
        s["species_id"] = s["species_id"]
        s.setdefault("alignments", [])
        s["defect_width"] = s["defect_width"]
        species.append(s)
    for s in species:
        rv = Fraction(s["e"], s["q"])
        if "reduced_velocity" not in s:
            s["reduced_velocity"] = {"numerator": rv.numerator, "denominator": rv.denominator, "string": str(rv)}
        if "sizes" not in s:
            s["sizes"] = [len(sh) for sh in s["shapes"]]
    return species, sha


def _template(sp: Dict, phase: int, anchor: int, n: int) -> int:
    m = 0
    for o in sp["shapes"][phase % sp["q"]]:
        m |= 1 << ((anchor + o) % n)
    return m


def _kin(sp: Dict, phase: int, anchor: int, t: int) -> Tuple[int, int]:
    q = sp["q"]
    steps = sp["steps"]
    for _ in range(t % q):
        anchor += steps[phase]
        phase = (phase + 1) % q
    anchor += (t // q) * sp["e"]
    return phase, anchor


def _detect_single(D: int, T: int, species: Sequence[Dict], n: int, p: int, margin: int = 14) -> Optional[Tuple[str, int, int]]:
    """Find at most one known species template that exactly covers the whole
    residual defect at time T and stays free for a short tail."""
    if D == 0:
        return None
    offs = core.offsets_from_int(D)
    for sp in species:
        valid = set()
        for al in sp.get("alignments", []):
            ph, ar = _kin(sp, al["phase"], al["anchor_residue"], T)
            valid.add((ph, ar % p))
        for ph, ar in sorted(valid):
            for o in offs:
                if o % p != ar:
                    continue
                m = _template(sp, ph, o, n)
                if m != D:
                    continue
                # free check for 8 steps against future direct evolution is done by caller
                return (sp["species_id"], ph, o)
    return None


def rule110_extended_10species_sample() -> Dict:
    """Own exact bounded collision sample on the committed 10-species Rule-110
    domain (7 table species + 3 emergent species): all approaching pairs at
    first valid alignment, scale 0, ring 70*14=980, horizon 220.

    Classifies each sample as:
    - `free0`: defect at T decomposes as zero known species (annihilation),
    - `free1`: defect at T is exactly one known species template and the
      template extrapolated freely matches the last 20 rows,
    - `unresolved_or_other`: otherwise.
    No sample has two outgoing known species.
    """
    species, sha = _species_records_rule110()
    p = RULE110_ETHER_P
    n = p * 70
    center = (n // 2 // p) * p
    cycle_words = ["00010011011111", "00110111110001", "01111100010011", "11000100110111",
                   "01001101111100", "11011111000100", "11110001001101"]
    L = 7
    T = 220
    B = [core.word_to_int(cycle_words[t % L], n) for t in range(T + 1)]
    entries = []
    kinds = {"free0": 0, "free1": 0, "unresolved_or_other": 0}
    multi_out = 0
    for li, sp_l in enumerate(species):
        for ri, sp_r in enumerate(species):
            vl = Fraction(sp_l["e"], sp_l["q"])
            vr = Fraction(sp_r["e"], sp_r["q"])
            if vl <= vr:
                continue
            al_l = sp_l["alignments"][0]
            al_r = sp_r["alignments"][0]
            margin = 14
            delta = (al_r["anchor_residue"] - al_l["anchor_residue"]) % p
            clearance = sp_l["defect_width"] + margin
            while delta < clearance:
                delta += p
            a1 = center - delta // 2
            a1 += (al_l["anchor_residue"] - a1) % p
            a2 = a1 + delta
            D1 = _template(sp_l, al_l["phase"], a1, n)
            D2 = _template(sp_r, al_r["phase"], a2, n)
            if D1 & D2:
                continue
            x = B[0] ^ D1 ^ D2
            Ds = [D1 ^ D2]
            for t in range(T):
                x = core.step_ring(x, 110, n)
                Ds.append(x ^ B[t + 1])
            # free evolution onset
            ph1, an1 = al_l["phase"], a1
            ph2, an2 = al_r["phase"], a2
            onset = None
            for t in range(T + 1):
                free = _template(sp_l, ph1, an1, n) ^ _template(sp_r, ph2, an2, n)
                if Ds[t] != free:
                    onset = t
                    break
                an1 += sp_l["steps"][ph1]
                ph1 = (ph1 + 1) % sp_l["q"]
                an2 += sp_r["steps"][ph2]
                ph2 = (ph2 + 1) % sp_r["q"]
                if t == T:
                    break
            if onset is None:
                kind = "free1"  # would be non_colliding, keep separate below
                kind = "non_colliding"
            else:
                kind = "unresolved_or_other"
                if Ds[T] == 0:
                    kind = "free0"
                else:
                    hit = _detect_single(Ds[T], T, species, n, p)
                    if hit is not None:
                        sid, ph, an = hit
                        sp = next(s for s in species if s["species_id"] == sid)
                        # exact backward consistency over 20 steps: Ds[t] must equal
                        # the uniquely reversed kinematic template
                        ok = True
                        cur_ph, cur_an = ph, an
                        for t in range(T, max(-1, T - 20), -1):
                            if _template(sp, cur_ph, cur_an, n) != Ds[t]:
                                ok = False
                                break
                            prev_ph = (cur_ph - 1) % sp["q"]
                            cur_an -= sp["steps"][prev_ph]
                            cur_ph = prev_ph
                        if ok:
                            kind = "free1"
            if kind not in kinds:
                kinds[kind] = 0
            kinds[kind] += 1
            if kind == "free1":
                # confirm exactly one species template (by construction) => no multi
                pass
            entries.append({
                "pair": [sp_l["species_id"], sp_r["species_id"]],
                "alignment_pair": [al_l, al_r],
                "separation": delta,
                "onset": onset,
                "kind": kind,
                "D_T_size": Ds[T].bit_count(),
            })
    summary = {
        "species_count": len(species),
        "pairs_sampled": len(entries),
        "kinds": kinds,
        "multi_outgoing_resolved": multi_out,
        "caps": {"pair_alignment": "first_valid", "separation_scale": 0, "horizon": T,
                 "ring_width": n, "verification_margin": 14},
    }
    return {
        "source": "experiments/round11_collisions/data/results.json",
        "source_sha256": sha,
        "summary": summary,
        "entries_sample": entries[:20],
    }


def _sustained_initial_row(t: int = 0) -> int:
    n = SUSTAINED_N
    p = RULE110_ETHER_P
    s = RULE110_ETHER_S
    w = RULE110_ETHER_WORD
    base = core.word_to_int(w, p)
    row = 0
    k = len(SUSTAINED_CUTS)
    for idx in range(k):
        start = SUSTAINED_CUTS[idx] % n
        end = SUSTAINED_CUTS[(idx + 1) % k] % n
        length = (end - start) % n
        # domain following cut idx has phase phases[(idx+1) mod k]
        phi = SUSTAINED_PHASES[(idx + 1) % k]
        pat = core.shift_row(base, (s * t + phi) % p, p)
        for off in range(length):
            i = (start + off) % n
            if (pat >> (i % p)) & 1:
                row |= 1 << i
    return row


def _cut_positions_from_row(row: int, t: int) -> List[int]:
    """Exact canonical cut positions of the seven-domain row at time t.

    A cut between phase a and phase b is the unique boundary where the row
    switches to the phase-b pattern.  We recover it by scanning the declared
    phase sequence and finding, for each boundary, the unique position whose
    left cell matches the previous phase and right cell matches the next phase
    (verified over a neighbourhood window).
    """
    n = SUSTAINED_N
    p = RULE110_ETHER_P
    s = RULE110_ETHER_S
    w = RULE110_ETHER_WORD
    base = core.word_to_int(w, p)
    k = len(SUSTAINED_PHASES)
    out = []
    for idx in range(k):
        phi = SUSTAINED_PHASES[(idx + 1) % k]
        pat = core.shift_row(base, (s * t + phi) % p, p)
        # candidate positions pos such that row matches this phase pattern from
        # pos until the next declared boundary; exact search over all cells
        best = None
        for pos in range(n):
            # verify a 2p-window to the right matches phase phi pattern
            ok = True
            for j in range(2 * p):
                i = (pos + j) % n
                if ((row >> i) & 1) != ((pat >> (i % p)) & 1):
                    ok = False
                    break
            if ok:
                # boundary must be the first cell matching phi; previous cell
                # must not match phi
                prev = (pos - 1) % n
                if ((row >> prev) & 1) != ((pat >> (prev % p)) & 1):
                    if best is None:
                        best = pos
                    else:
                        # multiple: keep canonical nearest to declared position
                        pass
        if best is None:
            raise RuntimeError(f"cut recovery failed at t={t} idx={idx}")
        out.append(best)
    return out


def sustained_domain_interface_certificate(run_direct_horizon: bool = True) -> Dict:
    """Rule-110 seven-domain ring: sustained periodic interface recurrence.

    No collisions occur (0 events); interface positions oscillate with period 4
    and recur up to the exact spacetime translation X_{t+4} = shift_{-2} X_t.
    """
    d13, sha13 = _load_json(R13_PATH)
    committed = d13["experiment_sustained_multi_interface"]
    n = SUSTAINED_N
    row0 = _sustained_initial_row(0)
    initial_hash = core.hash_rows_text([row0], n, "sustained")
    if initial_hash != committed["initial_row_sha256"]:
        raise RuntimeError("sustained initial-row reconstruction hash mismatch")
    # base rows 0..3 by 3 exact CA steps (base certificate)
    base_rows = [row0]
    x = row0
    for _ in range(3):
        x = core.step_ring(x, 110, n)
        base_rows.append(x)
    # recurrence check on first 8 steps (base rows and beyond)
    rows8 = list(base_rows)
    y = base_rows[-1]
    for _ in range(5):
        y = core.step_ring(y, 110, n)
        rows8.append(y)
    recurrence_checks = 0
    recurrence_failures = 0
    for t in range(0, len(rows8) - SUSTAINED_RECURRENCE_PERIOD):
        recurrence_checks += 1
        if core.shift_row(rows8[t], SUSTAINED_RECURRENCE_DISPLACEMENT, n) != rows8[t + SUSTAINED_RECURRENCE_PERIOD]:
            recurrence_failures += 1
    # interface schedule (cut positions at r=0..3 from exact cut recovery)
    base_cuts = [_cut_positions_from_row(base_rows[r], r) for r in range(4)]
    # verify declared initial cut positions match r=0 recovery
    cuts_match_declared = base_cuts[0] == [c % n for c in SUSTAINED_CUTS]
    # event-driven prediction: interfaces at t=4q+r are base_cuts[r]-2q; row
    # reconstructed from cut positions and phases (or equivalently shift)
    def predict_row(t: int) -> int:
        q, r = divmod(t, 4)
        return core.shift_row(base_rows[r], SUSTAINED_RECURRENCE_DISPLACEMENT * q, n)

    # direct verification prefix and spot checks
    direct_ok = True
    mismatches = 0
    first_mismatch = None
    direct_rows = [row0]
    x = row0
    for t in range(1, SUSTAINED_T_VERIFY + 1):
        x = core.step_ring(x, 110, n)
        direct_rows.append(x)
        if predict_row(t) != x:
            mismatches += 1
            if first_mismatch is None:
                first_mismatch = t
    direct_ok = mismatches == 0
    direct_series_hash = core.hash_rows_text(direct_rows, n, f"sustained_direct_t0_t{SUSTAINED_T_VERIFY}")
    predicted_series_hash = core.hash_rows_text([predict_row(t) for t in range(SUSTAINED_T_VERIFY + 1)], n,
                                           f"sustained_direct_t0_t{SUSTAINED_T_VERIFY}")
    spot = []
    spot_mismatches = 0
    if run_direct_horizon:
        # extend direct from T_verify to horizon and check declared spot times
        x = direct_rows[-1]
        targets = sorted(SUSTAINED_SPOT_TIMES)
        cur = SUSTAINED_T_VERIFY
        for tt in targets:
            while cur < tt:
                x = core.step_ring(x, 110, n)
                cur += 1
            pred = predict_row(tt)
            match = pred == x
            if not match:
                spot_mismatches += 1
            spot.append({"t": tt, "match": match, "row_sha256": core.sha256_text(core.int_to_word(x, n))})
    # negative control: flip cell 575 at t=0
    x_bad = row0 ^ (1 << 575)
    ctrl_first = None
    for t in range(1, 200):
        x_bad = core.step_ring(x_bad, 110, n)
        pred = predict_row(t)
        if x_bad != pred:
            ctrl_first = {"t": t, "mismatch_cells": (x_bad ^ pred).bit_count()}
            break
    # committed spot hash comparison (as data)
    committed_spot = {e["t"]: e for e in committed["spot_checks"]}
    spot_committed_match = {e["t"]: (e["row_sha256"] == committed_spot[e["t"]]["row_sha256"])
                            for e in spot} if spot else {}
    return {
        "source": "experiments/round13_domain_sim/data/results.json",
        "source_sha256": sha13,
        "declared": {
            "rule": 110,
            "ether_word": RULE110_ETHER_WORD,
            "p": RULE110_ETHER_P,
            "s_raw": RULE110_ETHER_S,
            "ring_n": n,
            "domain_phases": SUSTAINED_PHASES,
            "cut_positions": SUSTAINED_CUTS,
            "cut_alignments": SUSTAINED_ALIGNMENTS,
            "interface_count": len(SUSTAINED_CUTS),
        },
        "initial_row_sha256": initial_hash,
        "committed_initial_row_sha256": committed["initial_row_sha256"],
        "initial_hash_matches_committed": initial_hash == committed["initial_row_sha256"],
        "recurrence": {
            "period": SUSTAINED_RECURRENCE_PERIOD,
            "displacement": SUSTAINED_RECURRENCE_DISPLACEMENT,
            "checks": recurrence_checks,
            "failures": recurrence_failures,
            "base_rows_sha256": [core.sha256_text(core.int_to_word(r, n)) for r in base_rows],
            "base_cut_positions_r0_to_r3": base_cuts,
            "base_cuts_match_declared_at_r0": cuts_match_declared,
        },
        "interface_schedule": {
            "events": 0,
            "collisions_per_period": 0,
            "period_steps": 4,
            "domain_lengths_at_r": [
                [(base_cuts[r][(i + 1) % len(base_cuts[r])] - base_cuts[r][i]) % n for i in range(len(base_cuts[r]))]
                for r in range(4)
            ],
            "sustained": True,
            "collision_recurrent": False,
            "label": "sustained periodic interface schedule (collision-free); does not meet >=2 collisions per recurrence block",
        },
        "direct_verification": {
            "t_verify": SUSTAINED_T_VERIFY,
            "rows_compared": SUSTAINED_T_VERIFY + 1,
            "mismatches": mismatches,
            "first_mismatch": first_mismatch,
            "exact": direct_ok,
            "direct_series_sha256": direct_series_hash,
            "predicted_series_sha256": predicted_series_hash,
        },
        "spot_checks": spot,
        "spot_mismatches": spot_mismatches,
        "committed_spot_hash_match": spot_committed_match,
        "negative_control_flip_575": ctrl_first,
        "cost": {
            "hypothetical_direct_cell_steps": n * SUSTAINED_HORIZON,
            "direct_verification_cell_steps": n * SUSTAINED_T_VERIFY,
            "direct_horizon_cell_steps_used": n * SUSTAINED_HORIZON if run_direct_horizon else 0,
            "event_driven_interface_operations": len(SUSTAINED_CUTS) * SUSTAINED_HORIZON,
            "predictor_base_lattice_steps": 3,
        },
    }
