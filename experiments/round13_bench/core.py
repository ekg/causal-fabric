"""Round-13 bench lane: deterministic exact reference-free benchmark machinery.

Everything in this lane is exact integer / Boolean arithmetic.  All searches
carry explicit finite caps; results are bounded supporting evidence only.

Declared reference-free objects (all definitions are implemented here):

* **Vacuum background / phase track.**  A pure-shift background is a
  minimal-period word ``w`` (period ``p``) with ``F_R(w) = shift_s(w)``.  A
  phase track is a pair ``(B, phi)`` with ``phi in Z_p``; at time ``t`` its
  pattern on a ring of width ``N`` is
  ``P_{B,phi}(t)[i] = w[(i - s*t - phi) mod p]``.
* **Valid matching run.**  For row ``X_t`` and track ``(B, phi)``, a maximal
  cyclic contiguous arc on which ``X_t[i] == P_{B,phi}(t)[i]`` with length
  ``>= Lmin`` (declared per rule as the maximum family period).
* **Support and left-context resolution.**  ``S_t[i]`` is the set of tracks
  with a valid matching run covering cell ``i``; ``R_t[i]`` is the intersection
  of ``S_t[i-k]`` over ``k = 0..Lmin-1``.  Cell ``i`` is *resolved* to a phase
  track iff ``|R_t[i]| = 1``; otherwise it is unresolved (empty or ambiguous).
* **Phase-domain segmentation.**  Maximal cyclic runs of cells resolved to the
  same track are phase-domain segments.  Maximal cyclic runs of unresolved
  cells are interface zones.  Each interface zone delimited by resolved tracks
  ``tau_L`` and ``tau_R`` is a morphism ``tau_L -> tau_R``.  If the two tracks
  share a background class, the phase-displacement charge is
  ``Q = (phi_R - phi_L) mod p``; otherwise the charge is undefined (recorded
  as a cross-background morphism).
* **Composition / closure.**  Track-level morphisms compose when the target of
  the first equals the source of the second; closure iterates
  ``P_{n+1} = P_n union {b o a : a, b in P_n composable}``.  Charge-level
  closure per background iterates ``C_{n+1} = C_n union {a+b mod p}``.
* **Admissible configurations / compressed costs.**  For a grammar with
  alphabet ``A`` of tracks and phase-change edges ``E``, an admissible
  configuration is a cyclic decomposition with a marked boundary at cell 0
  into ``K >= 1`` segments of lengths ``>= Lmin`` summing to ``N``, labelled by
  tracks with consecutive transitions in ``E`` (K = 1 admits any single
  track).  Counts are exact integers; grammar, sequence-graph and enumerated
  word costs are declared constructive encodings, not entropy bounds.
"""

from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

from .eca import (
    PANEL,
    ceil_log2,
    cyclic_span,
    int_to_word,
    lcg_row_int,
    minimal_period_int,
    periodic_word_int,
    pure_shift_census,
    ring_step_int,
    rule_output,
    sha256_text,
    shift_int,
    temporal_period_from_shift,
    tuple_ring_sim,
    word_to_int,
)

# ---------------------------------------------------------------------------
# Declared finite caps (all copied into results.json["caps"])
# ---------------------------------------------------------------------------

CENSUS_CAPS = {"panel": list(PANEL), "p_max": 14}
FAMILY_CAPS = {"p_family_max": 4}
RING_CAPS = {"ring_periods_multiplier": 4, "min_ring_width": 32}
OBSERVATION_CAPS = {
    "ring_width": 56,
    "horizon": 80,
    "window": [40, 80],
    "trials": 4,
    "lcg_seed": 20240917,
    "trial_stride": 7919,
    "weak_margin": "1/100",
}
SEED_CAPS = {
    "structured_horizon": 4,
    "structured_interval_factor": 2,
    "structured_delta_rule": "{1, p//2, p-1} filtered to 1..p-1",
    "short_block_seed_len_max": 3,
    "short_block_horizon": 3,
    "lcg_rows_per_rule": 2,
    "lcg_horizon": 2,
    "lcg_seed": 20250313,
    "lcg_trial_stride": 7919,
}
WITNESS_CAPS = {
    "rule": 110,
    "background_word": "00010011011111",
    "ring_width": 1120,
    "interval": [281, 302],
    "inserted_phase_delta": 8,
    "horizon": 420,
    "sample_times": [0, 84, 168, 252, 336, 420],
    "expected_diff_counts": [11, 67, 123, 179, 235, 291],
    "expected_velocities": ["-1/2", "2/3"],
}
CLOSURE_CAPS = {"iteration_cap": 16, "max_track_morphisms": 4096}
COMPRESSION_CAPS = {"enumeration_cap": 4096, "synthetic_A": 3, "synthetic_N": 6, "synthetic_Lmin": 2}
GAUGE_CAPS = {
    "translations": [1, 3, 7],
    "phase_word_rotations": [1, -2, 3],
    "time_shifts": [1, 2, 3],
}
AMBIGUITY_CAPS = {"rule": 110, "ring_width": 112, "interval": [28, 56], "inserted_phase_delta": 8,
                  "Lmin_values": [1, 2, 4, 7, 14, 28, 40, 56, 84, 112]}
NO_BACKGROUND_CAPS = {"rules": [0, 255], "ring_width": 32}
BLOCK_SHIFT_CAPS = {"rule": 54, "word": "0001", "ring_width": 32}
EXTERNAL_DATA = [
    "experiments/round11_vacuum_discovery/data/results.json",
    "experiments/round11_bench/data/results.json",
]

ROOT = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# Basic helpers
# ---------------------------------------------------------------------------


def rational_string(num: int, den: int) -> str:
    f = Fraction(num, den)
    if f.denominator == 1:
        return str(f.numerator)
    return f"{f.numerator}/{f.denominator}"


def sha256_json(obj) -> str:
    text = json.dumps(obj, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def ring_runs(mask_bits: int, n: int) -> List[Tuple[int, int]]:
    """Maximal cyclic runs of 1 bits in an ``n``-bit ring integer."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    full = (1 << n) - 1
    if mask_bits == 0:
        return []
    if mask_bits == full:
        return [(0, n)]
    prev = shift_int(mask_bits, 1, n)  # prev[i] = mask[i-1]
    starts_bits = mask_bits & (~prev) & full
    out: List[Tuple[int, int]] = []
    sb = starts_bits
    while sb:
        lsb = sb & -sb
        st = lsb.bit_length() - 1
        sb ^= lsb
        rot = shift_int(mask_bits, -st, n)
        length = (rot ^ (rot + 1)).bit_length() - 1
        out.append((st, length))
    out.sort()
    return out


def lcm_int(a: int, b: int) -> int:
    return a // math.gcd(a, b) * b


# ---------------------------------------------------------------------------
# Background census, observation fit and declared family
# ---------------------------------------------------------------------------


def census_panel(caps: Dict = CENSUS_CAPS) -> Dict[int, Dict]:
    return {rule: pure_shift_census(rule, caps["p_max"]) for rule in caps["panel"]}


def select_primary_background(rule: int, census: Dict, caps: Dict = OBSERVATION_CAPS) -> Dict:
    """Exact observation-fit selection of one declared reference background."""
    ring = caps["ring_width"]
    horizon = caps["horizon"]
    wlo, whi = caps["window"]
    trials = caps["trials"]
    seed0 = caps["lcg_seed"]
    stride = caps["trial_stride"]

    rows_by_trial: List[List[int]] = []
    for tr in range(trials):
        cur = lcg_row_int(seed0 + tr * stride, ring)
        rows: List[int] = []
        for t in range(horizon):
            if wlo <= t < whi:
                rows.append(cur)
            cur = ring_step_int(cur, rule, ring, 1)
        rows_by_trial.append(rows)

    profiles: Dict[int, List[List[Tuple[List[int], List[int]]]]] = {}
    ps = sorted({c["p"] for c in census["candidates"] if ring % c["p"] == 0})
    for p in ps:
        per_trial = []
        for rows in rows_by_trial:
            seq = []
            for row in rows:
                ones = [0] * p
                tot = [0] * p
                for i in range(ring):
                    r = i % p
                    tot[r] += 1
                    if (row >> i) & 1:
                        ones[r] += 1
                seq.append((ones, tot))
            per_trial.append(seq)
        profiles[p] = per_trial

    scores: List[Dict] = []
    for cand in census["candidates"]:
        p = cand["p"]
        s = cand["s"]
        if ring % p != 0:
            continue
        wb = [int(ch) for ch in cand["word"]]
        total_agree = 0
        total_cells = 0
        for per_trial in profiles[p]:
            best = -1
            for phase in range(p):
                count = 0
                for idx, (ones, tot) in enumerate(per_trial):
                    t = wlo + idx
                    sh = (phase - s * t) % p
                    for r in range(p):
                        if wb[(r + sh) % p]:
                            count += ones[r]
                        else:
                            count += tot[r] - ones[r]
                if count > best:
                    best = count
            total_agree += best
            total_cells += sum(sum(tot) for _, tot in per_trial)
        scores.append(
            {
                "word": cand["word"],
                "p": p,
                "s": s,
                "signed_s": cand["signed_s"],
                "temporal_period": cand["temporal_period"],
                "agree_cells": total_agree,
                "total_cells": total_cells,
                "agreement_fraction": rational_string(total_agree, total_cells),
            }
        )
    scores.sort(key=lambda r: (-r["agree_cells"], r["p"], r["word"]))
    unscoreable = [
        {"word": c["word"], "p": c["p"], "reason": f"p={c['p']} does not divide ring {ring}"}
        for c in census["candidates"]
        if ring % c["p"] != 0
    ]
    if not scores:
        return {
            "rule": rule,
            "caps": caps,
            "scoreable_count": 0,
            "unscoreable_count": len(unscoreable),
            "scores": [],
            "unscoreable": unscoreable,
            "selected": None,
            "margin_fraction": None,
            "weak_margin": False,
        }
    top = scores[0]
    margin_num = top["agree_cells"] - scores[1]["agree_cells"] if len(scores) > 1 else top["agree_cells"]
    margin_den = top["total_cells"]
    wm_num, wm_den = (int(x) for x in caps["weak_margin"].split("/"))
    weak = margin_num * wm_den < wm_num * margin_den
    return {
        "rule": rule,
        "caps": caps,
        "scoreable_count": len(scores),
        "unscoreable_count": len(unscoreable),
        "scores": scores,
        "unscoreable": unscoreable,
        "selected": {
            "word": top["word"],
            "p": top["p"],
            "s": top["s"],
            "signed_s": top["signed_s"],
            "temporal_period": top["temporal_period"],
        },
        "margin_fraction": rational_string(margin_num, margin_den),
        "weak_margin": weak,
    }


def background_id(rule: int, cand: Dict) -> str:
    return f"r{rule}_p{cand['p']}_{cand['word']}_s{cand['s']}"


def declared_family(rule: int, census: Dict, selection: Dict, caps: Dict = FAMILY_CAPS) -> List[Dict]:
    """Declared background family: all pure-shift candidates p <= p_family_max,
    plus the observation-selected non-uniform primary candidate when outside."""
    p_family_max = caps["p_family_max"]
    chosen: Dict[str, Dict] = {
        c["word"]: dict(c) for c in census["candidates"] if c["p"] <= p_family_max
    }
    sel = selection.get("selected")
    if sel is not None and sel["p"] > 1:
        match = next((c for c in census["candidates"] if c["word"] == sel["word"]), None)
        if match is None:
            raise RuntimeError("selected background not in census")
        chosen[match["word"]] = dict(match)
    out = []
    for word in sorted(chosen, key=lambda w: (chosen[w]["p"], w)):
        c = dict(chosen[word])
        c["background_id"] = background_id(rule, c)
        c["is_primary"] = sel is not None and c["word"] == sel["word"]
        out.append(c)
    out.sort(key=lambda c: (c["p"], c["word"]))
    return out


# ---------------------------------------------------------------------------
# Rule context (tracks, ring width, pattern cache)
# ---------------------------------------------------------------------------


def build_context(rule: int, family: Sequence[Dict], caps: Dict = RING_CAPS,
                  word_rotations: Optional[Dict[str, int]] = None) -> Dict:
    lcm_p = 1
    for c in family:
        lcm_p = lcm_int(lcm_p, c["p"])
    periods = max(caps["ring_periods_multiplier"], (caps["min_ring_width"] + lcm_p - 1) // lcm_p)
    n = lcm_p * periods
    backgrounds = []
    tracks = []
    track_index: Dict[Tuple[str, int], int] = {}
    for bg_index, c in enumerate(family):
        p = c["p"]
        word_bits = [int(ch) for ch in c["word"]]
        rho = 0 if word_rotations is None else word_rotations.get(c["word"], 0)
        alt_bits = [word_bits[(j + rho) % p] for j in range(p)]
        pat0 = periodic_word_int(alt_bits, n)
        bg = {
            "index": bg_index,
            "background_id": c["background_id"],
            "rule": rule,
            "word": c["word"],
            "word_int": c["word_int"],
            "word_bits": alt_bits,
            "canonical_word_bits": word_bits,
            "word_rotation": rho,
            "p": p,
            "s": c["s"],
            "signed_s": c["signed_s"],
            "temporal_period": c["temporal_period"],
            "pattern0_bits": pat0,
            "is_primary": c.get("is_primary", False),
        }
        backgrounds.append(bg)
        for phi in range(p):
            idx = len(tracks)
            tr = {
                "index": idx,
                "bg_index": bg_index,
                "bg_id": bg["background_id"],
                "p": p,
                "s": c["s"],
                "phi": phi,
                "label": (bg["background_id"], phi),
            }
            tracks.append(tr)
            track_index[(bg["background_id"], phi)] = idx
    lmin = max(c["p"] for c in family)
    return {
        "rule": rule,
        "ring_width": n,
        "lcm_p": lcm_p,
        "Lmin": lmin,
        "backgrounds": backgrounds,
        "tracks": tracks,
        "track_index": track_index,
        "word_rotations": dict(word_rotations or {}),
    }


def background_pattern(ctx: Dict, bg_index: int, t: int) -> int:
    bg = ctx["backgrounds"][bg_index]
    n = ctx["ring_width"]
    return shift_int(bg["pattern0_bits"], (bg["s"] * t) % n, n)


def track_pattern(ctx: Dict, track_index: int, t: int) -> int:
    tr = ctx["tracks"][track_index]
    bg = ctx["backgrounds"][tr["bg_index"]]
    pat_t = background_pattern(ctx, tr["bg_index"], t)
    return shift_int(pat_t, tr["phi"], ctx["ring_width"])


# ---------------------------------------------------------------------------
# Reference-free phase-domain segmentation
# ---------------------------------------------------------------------------


def segment_row(row_int: int, t: int, ctx: Dict, Lmin: Optional[int] = None) -> Dict:
    """Exact reference-free phase-domain segmentation of one ring row."""
    n = ctx["ring_width"]
    lmin = ctx["Lmin"] if Lmin is None else Lmin
    if lmin < 1:
        raise ValueError("Lmin must be positive")
    tracks = ctx["tracks"]
    a_count = len(tracks)
    full_cells = (1 << n) - 1
    S_mask = [0] * n
    track_runs = []
    for tr in tracks:
        tp = track_pattern(ctx, tr["index"], t)
        match = (~(row_int ^ tp)) & full_cells
        runs = ring_runs(match, n)
        valid = [(st, ln) for (st, ln) in runs if ln >= lmin]
        track_runs.append(valid)
        bit = 1 << tr["index"]
        for st, ln in valid:
            for k in range(ln):
                S_mask[(st + k) % n] |= bit
    all_tracks = (1 << a_count) - 1
    R_mask = [0] * n
    for i in range(n):
        inter = all_tracks
        for k in range(lmin):
            inter &= S_mask[(i - k) % n]
        R_mask[i] = inter
    resolved = []
    ambiguous_cells = 0
    empty_cells = 0
    for r in R_mask:
        if r == 0:
            empty_cells += 1
            resolved.append(None)
        elif r & (r - 1) == 0:
            resolved.append(r.bit_length() - 1)
        else:
            ambiguous_cells += 1
            resolved.append(None)
    supported_cells = sum(1 for s in S_mask if s != 0)
    singleton_cells = n - ambiguous_cells - empty_cells
    unsegmented = singleton_cells == 0
    segments: List[Tuple[int, int, int]] = []
    gaps: List[Tuple[int, int]] = []
    if unsegmented:
        gaps = [(0, n)]
    elif all(v is not None and v == resolved[0] for v in resolved):
        segments = [(resolved[0], 0, n)]
    else:
        seg_starts = [
            i for i in range(n) if resolved[i] is not None and resolved[(i - 1) % n] != resolved[i]
        ]
        for st in seg_starts:
            tr = resolved[st]
            ln = 0
            while ln < n and resolved[(st + ln) % n] == tr:
                ln += 1
            segments.append((tr, st, ln))
        gap_starts = [
            i for i in range(n) if resolved[i] is None and resolved[(i - 1) % n] is not None
        ]
        for st in gap_starts:
            ln = 0
            while ln < n and resolved[(st + ln) % n] is None:
                ln += 1
            gaps.append((st, ln))
        segments.sort(key=lambda z: (z[1], z[0]))
        gaps.sort()
    if unsegmented:
        seg_desc: List[Dict] = []
        gap_desc: List[Dict] = [
            {
                "start": 0,
                "length": n,
                "left_track": None,
                "right_track": None,
                "morphism_type": "unsegmented",
                "charge": None,
                "modulus": None,
                "charge_defined": False,
            }
        ]
    else:
        seg_desc = []
        for tr_idx, st, ln in segments:
            tr = tracks[tr_idx]
            seg_desc.append(
                {
                    "track": tr["label"],
                    "background_id": tr["bg_id"],
                    "phase": tr["phi"],
                    "start": st,
                    "length": ln,
                }
            )
        gap_desc = []
        for st, ln in gaps:
            left_idx = resolved[(st - 1) % n]
            right_idx = resolved[(st + ln) % n]
            if left_idx is None or right_idx is None:
                raise RuntimeError("gap is not bounded by resolved cells")
            lt = tracks[left_idx]
            rt = tracks[right_idx]
            same_bg = lt["bg_id"] == rt["bg_id"]
            if same_bg:
                q = (rt["phi"] - lt["phi"]) % lt["p"]
                charge_defined = True
                modulus = lt["p"]
                mtype = "same_phase_gap" if left_idx == right_idx else "phase_interface"
            else:
                q = None
                charge_defined = False
                modulus = None
                mtype = "cross_background"
            gap_desc.append(
                {
                    "start": st,
                    "length": ln,
                    "left_track": lt["label"],
                    "right_track": rt["label"],
                    "morphism_type": mtype,
                    "charge": q,
                    "modulus": modulus,
                    "charge_defined": charge_defined,
                }
            )
    interface_morphisms = []
    if not unsegmented:
        for g in gap_desc:
            if g["morphism_type"] in ("phase_interface", "cross_background"):
                interface_morphisms.append(
                    {
                        "left_track": g["left_track"],
                        "right_track": g["right_track"],
                        "morphism_type": g["morphism_type"],
                        "charge": g["charge"],
                        "modulus": g["modulus"],
                    }
                )
    return {
        "t": t,
        "segments": seg_desc,
        "gaps": gap_desc,
        "interface_morphisms": interface_morphisms,
        "segment_count": len(seg_desc) if not unsegmented else 0,
        "interface_count": len(interface_morphisms),
        "gap_count": len(gap_desc) if not unsegmented else 0,
        "resolved_cells": singleton_cells,
        "unresolved_cells": n - singleton_cells,
        "ambiguous_cells": ambiguous_cells,
        "empty_cells": empty_cells,
        "supported_cells": supported_cells,
        "unsegmented": unsegmented,
    }


def descriptor_signature(seg: Dict, ctx: Dict, Lmin: Optional[int] = None) -> Dict:
    """Compact canonical descriptor used by gauge and brute-force comparisons."""
    lmin = ctx["Lmin"] if Lmin is None else Lmin
    n = ctx["ring_width"]
    segs = []
    for s in seg["segments"]:
        if s["length"] == n and s["start"] == 0:
            start = 0
        else:
            start = s["start"]
        segs.append((s["background_id"], s["phase"], start, s["length"]))
    gaps = []
    for g in seg["gaps"]:
        if g["morphism_type"] == "unsegmented":
            continue
        gaps.append(
            (
                g["start"],
                g["length"],
                g["left_track"][0],
                g["left_track"][1],
                g["right_track"][0],
                g["right_track"][1],
                g["morphism_type"],
                g["charge"],
            )
        )
    return {
        "segments": tuple(sorted(segs)),
        "gaps": tuple(sorted(gaps)),
        "resolved_cells": seg["resolved_cells"],
        "unresolved_cells": seg["unresolved_cells"],
        "ambiguous_cells": seg["ambiguous_cells"],
        "unsegmented": seg["unsegmented"],
        "Lmin": lmin,
    }


# ---------------------------------------------------------------------------
# Structured rows, simulation, seed ensemble and reference-biased metrics
# ---------------------------------------------------------------------------


def deltas_for_period(p: int) -> List[int]:
    if p <= 1:
        return []
    return sorted({d for d in (1, p // 2, p - 1) if 1 <= d < p})


def make_piecewise_row(ctx: Dict, bg_index: int, t: int, delta: int, lo: int, hi: int) -> int:
    """Background phase 0 outside ``[lo, hi)`` and phase ``delta`` inside."""
    n = ctx["ring_width"]
    bg = ctx["backgrounds"][bg_index]
    pat_lo = background_pattern(ctx, bg_index, t)
    pat_hi = shift_int(pat_lo, delta, n)
    mask = ((1 << (hi - lo)) - 1) << lo
    return (pat_lo & ~mask) | (pat_hi & mask)


def full_phase_row(ctx: Dict, bg_index: int, t: int, delta: int) -> int:
    pat = background_pattern(ctx, bg_index, t)
    return shift_int(pat, delta, ctx["ring_width"])


def simulate_rows(x0: int, rule: int, n: int, horizon: int) -> List[int]:
    rows = [x0]
    cur = x0
    for _ in range(horizon):
        cur = ring_step_int(cur, rule, n, 1)
        rows.append(cur)
    return rows


def declared_seed_ensemble(rule: int, ctx: Dict) -> List[Dict]:
    """Deterministic declared seed trajectories for one rule."""
    n = ctx["ring_width"]
    lmin = ctx["Lmin"]
    seeds: List[Dict] = []
    for bg in ctx["backgrounds"]:
        p = bg["p"]
        for delta in deltas_for_period(p):
            lo = ((n // 4) // p) * p
            length = min(n // 2, SEED_CAPS["structured_interval_factor"] * lmin)
            hi = lo + length
            x0 = make_piecewise_row(ctx, bg["index"], 0, delta, lo, hi)
            rows = simulate_rows(x0, rule, n, SEED_CAPS["structured_horizon"])
            seeds.append(
                {
                    "seed_id": f"structured_{bg['background_id']}_d{delta}",
                    "kind": "structured_interval",
                    "background_id": bg["background_id"],
                    "delta": delta,
                    "interval": [lo, hi],
                    "rows": rows,
                }
            )
    # Short block flip seeds on every background (wide seed block at center).
    for bg in ctx["backgrounds"]:
        p = bg["p"]
        center = ((n // 2) // p) * p
        base0 = background_pattern(ctx, bg["index"], 0)
        for seed_len in range(1, SEED_CAPS["short_block_seed_len_max"] + 1):
            mask = ((1 << seed_len) - 1) << center
            x0 = base0 ^ mask
            rows = simulate_rows(x0, rule, n, SEED_CAPS["short_block_horizon"])
            seeds.append(
                {
                    "seed_id": f"short_block_{bg['background_id']}_l{seed_len}",
                    "kind": "short_block_flip",
                    "background_id": bg["background_id"],
                    "seed_len": seed_len,
                    "center": center,
                    "rows": rows,
                }
            )
    # Deterministic LCG rows.
    for k in range(SEED_CAPS["lcg_rows_per_rule"]):
        x0 = lcg_row_int(SEED_CAPS["lcg_seed"] + k * SEED_CAPS["lcg_trial_stride"], n)
        rows = simulate_rows(x0, rule, n, SEED_CAPS["lcg_horizon"])
        seeds.append(
            {
                "seed_id": f"lcg_seed_{k}",
                "kind": "lcg_row",
                "seed_value": SEED_CAPS["lcg_seed"] + k * SEED_CAPS["lcg_trial_stride"],
                "rows": rows,
            }
        )
    return seeds


def primary_background_index(ctx: Dict) -> int:
    for bg in ctx["backgrounds"]:
        if bg["is_primary"]:
            return bg["index"]
    return 0


def analyze_seed_ensemble(rule: int, ctx: Dict, seeds: Sequence[Dict]) -> Dict:
    """Segment every declared seed row and collect exact statistics."""
    n = ctx["ring_width"]
    primary_bg = primary_background_index(ctx)
    base_edges: Set[Tuple[int, int]] = set()
    observed_charges: Dict[str, Set[int]] = {
        bg["background_id"]: set() for bg in ctx["backgrounds"]
    }
    morphism_type_counts: Dict[str, int] = {}
    charge_histogram: Dict[str, int] = {}
    seed_rows = 0
    samples = 0
    unsegmented_samples = 0
    segmented_samples = 0
    segment_total = 0
    interface_total = 0
    unresolved_total = 0
    resolved_total = 0
    ambiguous_total = 0
    collisions = 0
    creations = 0
    collision_witnesses: List[Dict] = []
    ref_defect_cells_total = 0
    ref_defect_rows = 0
    ref_false_defect_rows = 0
    ref_span_max = 0
    rows_with_interfaces = 0
    min_segment_count_sample = None
    max_segment_count_sample = 0
    min_interface_count_sample = None
    max_interface_count_sample = 0
    gap_type_counts: Dict[str, int] = {}
    ring_charge_checks = 0
    ring_charge_failures = 0
    sample_records_small: List[Dict] = []
    gauge_examples: List[Dict] = []

    for seed in seeds:
        rows = seed["rows"]
        seed_rows += len(rows)
        prev_interface_count: Optional[int] = None
        for t, row in enumerate(rows):
            seg = segment_row(row, t, ctx)
            samples += 1
            if seg["unsegmented"]:
                unsegmented_samples += 1
            else:
                segmented_samples += 1
            segment_total += seg["segment_count"]
            interface_total += seg["interface_count"]
            if min_segment_count_sample is None or seg["segment_count"] < min_segment_count_sample:
                min_segment_count_sample = seg["segment_count"]
            if seg["segment_count"] > max_segment_count_sample:
                max_segment_count_sample = seg["segment_count"]
            if min_interface_count_sample is None or seg["interface_count"] < min_interface_count_sample:
                min_interface_count_sample = seg["interface_count"]
            if seg["interface_count"] > max_interface_count_sample:
                max_interface_count_sample = seg["interface_count"]
            for g in seg["gaps"]:
                gt = g["morphism_type"]
                gap_type_counts[gt] = gap_type_counts.get(gt, 0) + 1
            unresolved_total += seg["unresolved_cells"]
            resolved_total += seg["resolved_cells"]
            ambiguous_total += seg["ambiguous_cells"]
            if seg["interface_count"] > 0:
                rows_with_interfaces += 1
            for m in seg["interface_morphisms"]:
                lt = m["left_track"]
                rt = m["right_track"]
                li = ctx["track_index"][tuple(lt)]
                ri = ctx["track_index"][tuple(rt)]
                base_edges.add((li, ri))
                morphism_type_counts[m["morphism_type"]] = (
                    morphism_type_counts.get(m["morphism_type"], 0) + 1
                )
                if m["morphism_type"] == "phase_interface":
                    bg_id = lt[0]
                    q = int(m["charge"])
                    observed_charges[bg_id].add(q)
                    key = f"{bg_id}:{q}"
                    charge_histogram[key] = charge_histogram.get(key, 0) + 1
            if (not seg["unsegmented"] and seg["segments"] and seg["gaps"]
                    and all(g["charge_defined"] for g in seg["gaps"])):
                bgs = {s["background_id"] for s in seg["segments"]}
                if len(bgs) == 1:
                    mod_p = seg["gaps"][0]["modulus"]
                    ring_charge_checks += 1
                    if sum(g["charge"] for g in seg["gaps"]) % mod_p != 0:
                        ring_charge_failures += 1
            if prev_interface_count is not None:
                if seg["interface_count"] < prev_interface_count:
                    collisions += 1
                    if len(collision_witnesses) < 8:
                        collision_witnesses.append(
                            {
                                "seed_id": seed["seed_id"],
                                "t": t,
                                "prev_interface_count": prev_interface_count,
                                "interface_count": seg["interface_count"],
                            }
                        )
                elif seg["interface_count"] > prev_interface_count:
                    creations += 1
            prev_interface_count = seg["interface_count"]
            # Reference-biased (single declared primary phase track) metrics.
            ref_pat = background_pattern(ctx, primary_bg, t)
            defect = row ^ ref_pat
            defect_cells = defect.bit_count()
            if defect_cells > 0:
                ref_defect_rows += 1
                span = cyclic_span(defect, n)
                if span > ref_span_max:
                    ref_span_max = span
                if seg["interface_count"] == 0:
                    ref_false_defect_rows += 1
            ref_defect_cells_total += defect_cells
            if len(sample_records_small) < 6:
                sample_records_small.append(
                    {
                        "seed_id": seed["seed_id"],
                        "t": t,
                        "segment_count": seg["segment_count"],
                        "interface_count": seg["interface_count"],
                        "unresolved_cells": seg["unresolved_cells"],
                        "ref_defect_cells": defect_cells,
                    }
                )
        gauge_examples.append(
            {
                "seed_id": seed["seed_id"],
                "rows": rows,
                "structured": seed["kind"] == "structured_interval",
            }
        )
    return {
        "base_edges": base_edges,
        "observed_charges": observed_charges,
        "morphism_type_counts": morphism_type_counts,
        "charge_histogram": charge_histogram,
        "seed_rows": seed_rows,
        "seeds_tested": len(seeds),
        "samples": samples,
        "unsegmented_samples": unsegmented_samples,
        "segmented_samples": segmented_samples,
        "segment_total": segment_total,
        "interface_total": interface_total,
        "resolved_cells_total": resolved_total,
        "unresolved_cells_total": unresolved_total,
        "ambiguous_cells_total": ambiguous_total,
        "rows_with_interfaces": rows_with_interfaces,
        "min_segment_count_sample": min_segment_count_sample if min_segment_count_sample is not None else 0,
        "max_segment_count_sample": max_segment_count_sample,
        "min_interface_count_sample": min_interface_count_sample if min_interface_count_sample is not None else 0,
        "max_interface_count_sample": max_interface_count_sample,
        "gap_type_counts": gap_type_counts,
        "ring_charge_checks": ring_charge_checks,
        "ring_charge_failures": ring_charge_failures,
        "collisions_detected": collisions,
        "interface_creation_events": creations,
        "collision_witnesses": collision_witnesses,
        "reference_biased": {
            "reference_background_id": ctx["backgrounds"][primary_bg]["background_id"],
            "defect_cells_total": ref_defect_cells_total,
            "defect_rows": ref_defect_rows,
            "false_defect_rows_with_zero_interfaces": ref_false_defect_rows,
            "defect_span_max": ref_span_max,
        },
        "sample_records": sample_records_small,
        "gauge_examples": gauge_examples,
    }


# ---------------------------------------------------------------------------
# Closure iterations (charge-level per background, track-level globally)
# ---------------------------------------------------------------------------


def close_charges(base_charges: Iterable[int], p: int, iteration_cap: int) -> Dict:
    base = set(int(q) % p for q in base_charges)
    current = set(base)
    history = [len(current)]
    new_per_round: List[int] = []
    fixed = False
    iterations = 0
    for _ in range(iteration_cap):
        iterations += 1
        additions = set()
        cur_list = sorted(current)
        for a in cur_list:
            for b in cur_list:
                s = (a + b) % p
                if s not in current:
                    additions.add(s)
        if not additions:
            fixed = True
            break
        current |= additions
        new_per_round.append(len(additions))
        history.append(len(current))
    g = p
    for q in base:
        g = math.gcd(g, q)
    formula = p // g if base else 0
    subgroup_verified = formula == len(current)
    return {
        "p": p,
        "base_charges": sorted(base),
        "base_size": len(base),
        "new_species_per_round": new_per_round,
        "growth_rounds": len(new_per_round),
        "iterations_executed": iterations,
        "history_sizes": history,
        "closure_charges": sorted(current),
        "closure_size": len(current),
        "fixed_point_reached": fixed,
        "subgroup_size_formula": formula,
        "subgroup_formula_verified": subgroup_verified,
        "possible_charge_count": p,
    }


def compose_closure(base_edges: Set[Tuple[int, int]], track_count: int, iteration_cap: int) -> Dict:
    """Iterate binary composition closure on track-indexed morphism pairs."""
    current: Set[Tuple[int, int]] = set(base_edges)
    history = [len(current)]
    new_per_round: List[int] = []
    fixed = False
    iterations = 0
    for _ in range(iteration_cap):
        iterations += 1
        by_src: List[Set[int]] = [set() for _ in range(track_count)]
        for a, b in current:
            by_src[a].add(b)
        additions: Set[Tuple[int, int]] = set()
        for a, b in current:
            for c in by_src[b]:
                pair = (a, c)
                if pair not in current:
                    additions.add(pair)
        if not additions:
            fixed = True
            break
        if len(current) + len(additions) > CLOSURE_CAPS["max_track_morphisms"]:
            fixed = False
            break
        current |= additions
        new_per_round.append(len(additions))
        history.append(len(current))
    return {
        "current": current,
        "base_size": len(base_edges),
        "new_species_per_round": new_per_round,
        "growth_rounds": len(new_per_round),
        "iterations_executed": iterations,
        "history_sizes": history,
        "closure_size": len(current),
        "fixed_point_reached": fixed,
        "iterations_cap": iteration_cap,
    }


def track_charge(ctx: Dict, i: int, j: int) -> Optional[Tuple[int, int]]:
    """Return ``(Q, p)`` when tracks i,j share a background, else None."""
    ti = ctx["tracks"][i]
    tj = ctx["tracks"][j]
    if ti["bg_id"] != tj["bg_id"]:
        return None
    p = ti["p"]
    return ((tj["phi"] - ti["phi"]) % p, p)


# ---------------------------------------------------------------------------
# Compressed admissible-configuration representation costs
# ---------------------------------------------------------------------------


def grammar_bits_cost(rule: int, n: int, lmin: int, a_count: int,
                      n_backgrounds: int, p_max_family: int, edge_count: int) -> int:
    """Declared constructive serialization bit cost (not claimed minimal)."""
    header = 8 + ceil_log2(n + 1) + ceil_log2(lmin + 1) + ceil_log2(a_count + 1)
    alphabet = a_count * (ceil_log2(n_backgrounds + 1) + ceil_log2(p_max_family + 1))
    edges = edge_count * 2 * ceil_log2(a_count + 1)
    return header + alphabet + edges


def charge_grammar_bits_cost(p: int, generators: Sequence[int]) -> int:
    """Declared bit cost of a single-background charge grammar."""
    return (
        8
        + ceil_log2(p + 1)
        + ceil_log2(p + 1)
        + len(generators) * ceil_log2(p + 1)
    )


def admissible_decomposition_count(a_count: int, edges: Sequence[Tuple[int, int]],
                                   n: int, lmin: int) -> Dict:
    """Exact count of marked cyclic domain decompositions by integer DP."""
    if n < lmin:
        return {
            "total": 0,
            "by_segment_count": {},
            "single_segment_configs": 0,
        }
    by_k: Dict[str, int] = {}
    k1 = a_count
    by_k["1"] = k1
    total = k1
    # adjacency matrix
    mat = [[0] * a_count for _ in range(a_count)]
    for i, j in edges:
        if i == j:
            continue
        mat[i][j] += 1
    power = [row[:] for row in mat]
    k_max = n // lmin
    for k in range(2, k_max + 1):
        nxt = [[0] * a_count for _ in range(a_count)]
        for i in range(a_count):
            row_i = power[i]
            out_i = nxt[i]
            for m in range(a_count):
                v = row_i[m]
                if v:
                    row_m = mat[m]
                    for j in range(a_count):
                        if row_m[j]:
                            out_i[j] += v * row_m[j]
        power = nxt
        trace = sum(power[i][i] for i in range(a_count))
        if trace == 0:
            continue
        rem = n - k * lmin
        comps = math.comb(rem + k - 1, k - 1)
        cnt = trace * comps
        by_k[str(k)] = cnt
        total += cnt
    return {
        "total": total,
        "by_segment_count": by_k,
        "single_segment_configs": k1,
    }


def enumerate_admissible_words(ctx: Dict, edges: Sequence[Tuple[int, int]], n: int,
                               lmin: int, cap: int,
                               by_segment_count: Optional[Dict[str, int]] = None) -> Optional[List[int]]:
    """Enumerate distinct generated ring words when the decomposition count fits cap."""
    a_count = len(ctx["tracks"])
    # Precompute track patterns at t = 0 as cell bit lists.
    patterns = []
    for i in range(a_count):
        tp = track_pattern(ctx, i, 0)
        patterns.append([(tp >> k) & 1 for k in range(n)])
    words: Set[int] = set()
    # K = 1
    for i in range(a_count):
        x = 0
        for k in range(n):
            if patterns[i][k]:
                x |= 1 << k
        words.add(x)
    adj: List[List[int]] = [[] for _ in range(a_count)]
    for i, j in sorted(set(edges)):
        if i != j:
            adj[i].append(j)
    k_max = n // lmin
    # Enumerate compositions of n into k parts >= lmin.
    def compositions(total_len: int, parts: int) -> List[Tuple[int, ...]]:
        if parts == 1:
            return [(total_len,)] if total_len >= lmin else []
        out = []
        min_rem = (parts - 1) * lmin
        for first in range(lmin, total_len - min_rem + 1):
            for rest in compositions(total_len - first, parts - 1):
                out.append((first,) + rest)
        return out

    def expand(tracks: Sequence[int], lengths: Sequence[int]) -> int:
        x = 0
        pos = 0
        for tr, ln in zip(tracks, lengths):
            pat = patterns[tr]
            for k in range(ln):
                if pat[(pos + k) % n]:
                    x |= 1 << (pos + k)
            pos += ln
        return x

    for k in range(2, k_max + 1):
        if by_segment_count is not None and by_segment_count.get(str(k), 0) == 0:
            continue
        comps = compositions(n, k)
        if not comps:
            continue
        # All closed walks of length k starting at each vertex.
        def walks(start: int, v: int, depth: int, acc: List[int]):
            if depth == k:
                if start in adj[v]:
                    yield acc
                return
            for w in adj[v]:
                acc.append(w)
                yield from walks(start, w, depth + 1, acc)
                acc.pop()

        for start in range(a_count):
            for seq in walks(start, start, 1, [start]):
                for lengths in comps:
                    words.add(expand(seq, lengths))
                    if len(words) > cap:
                        return None
    return sorted(words)


def compressed_representation_cost(ctx: Dict, edges: Sequence[Tuple[int, int]],
                                   enum_cap: int = COMPRESSION_CAPS["enumeration_cap"]) -> Dict:
    n = ctx["ring_width"]
    lmin = ctx["Lmin"]
    a_count = len(ctx["tracks"])
    edge_set = sorted({(i, j) for i, j in edges if i != j})
    e_count = len(edge_set)
    dp = admissible_decomposition_count(a_count, edge_set, n, lmin)
    total = dp["total"]
    words = None
    if total <= enum_cap:
        words = enumerate_admissible_words(ctx, edge_set, n, lmin, enum_cap,
                                           dp["by_segment_count"])
        if words is None:
            distinct_count = None
        else:
            distinct_count = len(words)
    else:
        distinct_count = None
    n_bg = len(ctx["backgrounds"])
    p_max = max(bg["p"] for bg in ctx["backgrounds"])
    bits = grammar_bits_cost(ctx["rule"], n, lmin, a_count, n_bg, p_max, e_count)
    state_nodes = a_count * lmin
    state_edges = a_count * (lmin - 1) + e_count + a_count
    return {
        "alphabet_size": a_count,
        "transition_edges_phase_change": e_count,
        "morphism_templates": e_count,
        "sequence_graph_nodes": state_nodes,
        "sequence_graph_edges": state_edges,
        "admissible_decompositions": total,
        "admissible_decompositions_by_K": dp["by_segment_count"],
        "single_segment_configs": dp["single_segment_configs"],
        "admissible_distinct_words": distinct_count,
        "enumeration_skipped": total > enum_cap,
        "enumeration_cap": enum_cap,
        "grammar_bits_cost": bits,
        "single_word_explicit_bits": n,
        "all_words_explicit_bits": (n * distinct_count) if distinct_count is not None else None,
        "grammar_cheaper_than_all_words_explicit": (
            bits < n * distinct_count if distinct_count is not None else None
        ),
    }


def validate_compressed_cost(ctx: Dict, comp: Dict, enum_cap: int) -> Dict:
    checks = 0
    failures = 0
    a_count = len(ctx["tracks"])
    lmin = ctx["Lmin"]
    checks += 1
    if comp["sequence_graph_nodes"] != a_count * lmin:
        failures += 1
    checks += 1
    if comp["admissible_decompositions"] < comp["single_segment_configs"]:
        failures += 1
    checks += 1
    if comp["grammar_bits_cost"] <= 0:
        failures += 1
    checks += 1
    if comp["admissible_decompositions"] <= enum_cap and comp["enumeration_skipped"]:
        failures += 1
    checks += 1
    if comp["admissible_decompositions"] > enum_cap and not comp["enumeration_skipped"]:
        failures += 1
    if comp["admissible_distinct_words"] is not None:
        checks += 1
        if comp["admissible_distinct_words"] > comp["admissible_decompositions"]:
            failures += 1
        checks += 1
        if comp["admissible_distinct_words"] < 1:
            failures += 1
    return {"checks": checks, "failures": failures}


# ---------------------------------------------------------------------------
# GF(2) incidence nullspace of morphism graph and charge consistency checks
# ---------------------------------------------------------------------------


def incidence_nullspace_gf2(a_count: int, edges: Sequence[Tuple[int, int]]) -> Dict:
    rows = [0] * a_count
    e_list = [(i, j) for i, j in edges if i != j]
    for e_idx, (i, j) in enumerate(e_list):
        rows[i] ^= 1 << e_idx
        rows[j] ^= 1 << e_idx
    basis: Dict[int, int] = {}
    for r in rows:
        x = r
        while x:
            piv = x.bit_length() - 1
            if piv in basis:
                x ^= basis[piv]
            else:
                basis[piv] = x
                break
    rank = len(basis)
    nullity = len(e_list) - rank
    parent = list(range(a_count))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for i, j in e_list:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj
    comps = len({find(i) for i in range(a_count)})
    formula = len(e_list) - a_count + comps
    return {
        "vertex_count": a_count,
        "edge_count": len(e_list),
        "GF2_rank": rank,
        "GF2_nullspace_dimension": nullity,
        "connected_components": comps,
        "cycle_space_formula": formula,
        "formula_verified": formula == nullity,
    }


def charge_consistency_checks(ctx: Dict, edges: Sequence[Tuple[int, int]]) -> Dict:
    """Potential consistency per background subgraph and charge additivity."""
    checks = 0
    failures = 0
    # Per-background spanning-forest potential check.
    by_bg: Dict[str, List[Tuple[int, int, int]]] = {}
    for i, j in edges:
        ti = ctx["tracks"][i]
        tj = ctx["tracks"][j]
        if ti["bg_id"] != tj["bg_id"]:
            continue
        q = (tj["phi"] - ti["phi"]) % ti["p"]
        by_bg.setdefault(ti["bg_id"], []).append((i, j, q))
    for bg_id, e_list in sorted(by_bg.items()):
        p = ctx["tracks"][e_list[0][0]]["p"]
        pot: Dict[int, int] = {}
        # Build undirected incidence with orientation-consistent charge.
        und: Dict[int, List[Tuple[int, int]]] = {}
        for i, j, q in e_list:
            und.setdefault(i, []).append((j, q))
            und.setdefault(j, []).append((i, (-q) % p))
        for start in sorted(und):
            if start in pot:
                continue
            pot[start] = 0
            stack = [start]
            while stack:
                u = stack.pop()
                for v, q in und[u]:
                    if v not in pot:
                        pot[v] = (pot[u] + q) % p
                        stack.append(v)
        for i, j, q in e_list:
            checks += 1
            if (pot[j] - pot[i]) % p != q:
                failures += 1
    # Charge additivity on closure triples is checked by caller.
    return {"forest_checks": checks, "forest_failures": failures}


# ---------------------------------------------------------------------------
# Rule-110 shifted-ether long witness (user-verified Round-13 instance)
# ---------------------------------------------------------------------------


def rule110_shifted_ether_witness(census110: Dict, caps: Dict = WITNESS_CAPS) -> Dict:
    rule = caps["rule"]
    word = caps["background_word"]
    cand = next(c for c in census110["candidates"] if c["word"] == word)
    family = [dict(c, background_id=background_id(rule, c), is_primary=(c["word"] == word))
              for c in [cand]]
    ctx = build_context(rule, family, RING_CAPS)
    # Explicit declared ring width for this witness (multiple of lcm_p=14).
    n = caps["ring_width"]
    if n % ctx["lcm_p"] != 0:
        raise RuntimeError("witness ring width must be a multiple of family periods")
    ctx = dict(ctx)
    ctx["ring_width"] = n
    ctx = build_context(rule, family, {"ring_periods_multiplier": n // ctx["lcm_p"],
                                       "min_ring_width": n})
    if ctx["ring_width"] != n:
        raise RuntimeError("witness ring width construction mismatch")
    lo, hi = caps["interval"]
    delta = caps["inserted_phase_delta"]
    x0 = make_piecewise_row(ctx, 0, 0, delta, lo, hi)
    rows = simulate_rows(x0, rule, n, caps["horizon"])
    sample_times = caps["sample_times"]
    samples = []
    checks = 0
    failures = 0
    observed_edges: Set[Tuple[int, int]] = set()
    sample_all: List[Dict] = []
    for t in sample_times:
        row = rows[t]
        seg = segment_row(row, t, ctx)
        base_ref = background_pattern(ctx, 0, t)
        diff = (row ^ base_ref).bit_count()
        gap_starts = sorted(g["start"] for g in seg["gaps"] if g["morphism_type"] != "unsegmented")
        gap_lengths = sorted(g["length"] for g in seg["gaps"] if g["morphism_type"] != "unsegmented")
        charges = sorted(
            g["charge"] for g in seg["gaps"]
            if g["morphism_type"] == "phase_interface"
        )
        # Track interface charges/roles by left/right phase.
        left_charge = None
        right_charge = None
        for g in seg["gaps"]:
            if g["morphism_type"] == "phase_interface":
                if g["left_track"][1] == 0 and g["right_track"][1] == delta:
                    left_charge = g["charge"]
                if g["left_track"][1] == delta and g["right_track"][1] == 0:
                    right_charge = g["charge"]
        sample_all.append(
            {
                "t": t,
                "row": row,
                "seg": seg,
                "diff": diff,
                "gap_starts": gap_starts,
                "gap_lengths": gap_lengths,
                "charges": charges,
                "left_charge": left_charge,
                "right_charge": right_charge,
            }
        )
        for m in seg["interface_morphisms"]:
            observed_edges.add(
                (ctx["track_index"][tuple(m["left_track"])],
                 ctx["track_index"][tuple(m["right_track"])])
            )
    # Verify exact expected diff counts.
    expected_diff = caps["expected_diff_counts"]
    for idx, s in enumerate(sample_all):
        checks += 1
        if s["diff"] != expected_diff[idx]:
            failures += 1
        checks += 1
        if s["seg"]["segment_count"] != 2:
            failures += 1
        checks += 1
        if s["seg"]["interface_count"] != 2:
            failures += 1
        checks += 1
        if sorted(s["charges"]) != [6, 8]:
            failures += 1
        checks += 1
        if (s["left_charge"] + s["right_charge"]) % 14 != 0:
            failures += 1
        checks += 1
        if s["gap_lengths"] != [10, 13]:
            failures += 1
    # Identify left-mover gap and right-mover gap starts over time.
    left_starts = []
    right_starts = []
    for s in sample_all:
        seg = s["seg"]
        left_start = None
        right_start = None
        for g in seg["gaps"]:
            if g["morphism_type"] == "phase_interface":
                if g["left_track"][1] == 0 and g["right_track"][1] == delta:
                    left_start = g["start"]
                if g["left_track"][1] == delta and g["right_track"][1] == 0:
                    right_start = g["start"]
        left_starts.append(left_start)
        right_starts.append(right_start)
    # Exact linear motion; all sample times divisible by 6 so both are integer.
    expected_left = [lo - (t // 2) for t in sample_times]
    expected_right = [hi + 1 + (2 * t // 3) for t in sample_times]
    for idx, s in enumerate(sample_all):
        checks += 1
        if left_starts[idx] != expected_left[idx]:
            failures += 1
        checks += 1
        if right_starts[idx] != expected_right[idx]:
            failures += 1
    # Velocities exact rationals.
    t0, t1 = sample_times[0], sample_times[1]
    v_left = rational_string(left_starts[1] - left_starts[0], t1 - t0)
    v_right = rational_string(right_starts[1] - right_starts[0], t1 - t0)
    checks += 1
    if v_left != "-1/2":
        failures += 1
    checks += 1
    if v_right != "2/3":
        failures += 1
    # Independent tuple-based simulation at sample times (held-out implementation).
    tuple_row = [(x0 >> i) & 1 for i in range(n)]
    tuple_checks = 0
    tuple_failures = 0
    row_idx = 0
    cur_tuple = tuple_row[:]
    for t in range(0, caps["horizon"] + 1):
        if row_idx < len(sample_times) and t == sample_times[row_idx]:
            s = sample_all[row_idx]
            bits = 0
            for i, b in enumerate(cur_tuple):
                if b:
                    bits |= 1 << i
            tuple_checks += 1
            if bits != s["row"]:
                tuple_failures += 1
            # Diff against ether pattern from tuple bits.
            ref_bits = 0
            bg = ctx["backgrounds"][0]
            wb = bg["word_bits"]
            p = bg["p"]
            sshift = bg["s"]
            for i in range(n):
                if wb[(i - sshift * t) % p]:
                    ref_bits |= 1 << i
            tuple_checks += 1
            if (bits ^ ref_bits).bit_count() != s["diff"]:
                tuple_failures += 1
            row_idx += 1
        if t < caps["horizon"]:
            cur_tuple = [
                rule_output(rule, cur_tuple[(i - 1) % n], cur_tuple[i],
                            cur_tuple[(i + 1) % n])
                for i in range(n)
            ]
    witness_charge_closure = close_charges([6, 8], cand["p"], CLOSURE_CAPS["iteration_cap"])
    charge_closure_checks = 3
    charge_closure_failures = 0
    if not witness_charge_closure["fixed_point_reached"]:
        charge_closure_failures += 1
    if not witness_charge_closure["subgroup_formula_verified"]:
        charge_closure_failures += 1
    if witness_charge_closure["closure_size"] != 7:
        charge_closure_failures += 1
    charge_sums = sorted({(s["left_charge"] + s["right_charge"]) % cand["p"] for s in sample_all})
    zone_cells = sorted({s["seg"]["unresolved_cells"] for s in sample_all})
    if charge_sums != [0]:
        failures += 1
        checks += 1
    else:
        checks += 1
    result = {
        "rule": rule,
        "background_id": ctx["backgrounds"][0]["background_id"],
        "word": word,
        "p": cand["p"],
        "s": cand["s"],
        "signed_s": cand["signed_s"],
        "temporal_period": cand["temporal_period"],
        "ring_width": n,
        "interval": [lo, hi],
        "inserted_phase_delta": delta,
        "phase_convention_note": (
            "P_{B,phi}(t)[i]=w[(i-s*t-phi) mod p]; the brief's 'shifted by 6' "
            "corresponds to phi = -6 = 8 mod 14 under the opposite phase sign."
        ),
        "horizon": caps["horizon"],
        "sample_times": sample_times,
        "diff_counts": [s["diff"] for s in sample_all],
        "expected_diff_counts": expected_diff,
        "segment_counts": [s["seg"]["segment_count"] for s in sample_all],
        "interface_counts": [s["seg"]["interface_count"] for s in sample_all],
        "unresolved_cells": [s["seg"]["unresolved_cells"] for s in sample_all],
        "ambiguous_cells": [s["seg"]["ambiguous_cells"] for s in sample_all],
        "gap_lengths_by_sample": [s["gap_lengths"] for s in sample_all],
        "charges_by_sample": [s["charges"] for s in sample_all],
        "left_interface_starts": left_starts,
        "right_interface_starts": right_starts,
        "left_velocity": v_left,
        "right_velocity": v_right,
        "expected_velocities": caps["expected_velocities"],
        "charge_sum_mod_14": charge_sums[0] if len(charge_sums) == 1 else charge_sums,
        "reference_biased_defect_counts": [s["diff"] for s in sample_all],
        "reference_free": {
            "segment_count": 2 if sorted({s["seg"]["segment_count"] for s in sample_all}) == [2] else None,
            "interface_count": 2 if sorted({s["seg"]["interface_count"] for s in sample_all}) == [2] else None,
            "interface_zone_cells_by_sample": [s["seg"]["unresolved_cells"] for s in sample_all],
            "interface_zone_cells": zone_cells[0] if len(zone_cells) == 1 else None,
            "charges": [6, 8],
        },
        "charge_closure_long_witness": witness_charge_closure,
        "checks": checks + charge_closure_checks,
        "failures": failures + charge_closure_failures,
        "heldout_tuple_checks": tuple_checks,
        "heldout_tuple_failures": tuple_failures,
        "observed_track_edges": sorted(observed_edges),
        "evidence_sha256": sha256_text(
            "\n".join(
                f"{s['t']}:{int_to_word(s['row'], n)}:{s['diff']}" for s in sample_all
            )
        ),
    }
    return result


# ---------------------------------------------------------------------------
# Failure / aliasing cases
# ---------------------------------------------------------------------------


def ambiguity_and_caps_sensitivity(census110: Dict) -> Dict:
    caps = AMBIGUITY_CAPS
    rule = caps["rule"]
    cands = [c for c in census110["candidates"] if c["word"] == WITNESS_CAPS["background_word"]]
    family = [dict(c, background_id=background_id(rule, c), is_primary=True) for c in cands]
    ctx = build_context(rule, family, {"ring_periods_multiplier": 8, "min_ring_width": caps["ring_width"]})
    n = ctx["ring_width"]
    if n != caps["ring_width"]:
        # choose multiplier to reach exactly requested width if possible
        lcm_p = ctx["lcm_p"]
        if caps["ring_width"] % lcm_p != 0:
            raise RuntimeError("ambiguity witness ring width must be multiple of p")
        ctx = build_context(rule, family, {"ring_periods_multiplier": caps["ring_width"] // lcm_p,
                                           "min_ring_width": caps["ring_width"]})
        n = ctx["ring_width"]
    lo, hi = caps["interval"]
    delta = caps["inserted_phase_delta"]
    interval_row = make_piecewise_row(ctx, 0, 0, delta, lo, hi)
    pure_row = background_pattern(ctx, 0, 0)
    rows = []
    checks = 0
    failures = 0
    for lmin in caps["Lmin_values"]:
        seg_int = segment_row(interval_row, 0, ctx, Lmin=lmin)
        seg_pure = segment_row(pure_row, 0, ctx, Lmin=lmin)
        rows.append(
            {
                "Lmin": lmin,
                "interval_row": {
                    "resolved_cells": seg_int["resolved_cells"],
                    "unresolved_cells": seg_int["unresolved_cells"],
                    "ambiguous_cells": seg_int["ambiguous_cells"],
                    "supported_cells": seg_int["supported_cells"],
                    "segment_count": seg_int["segment_count"],
                    "interface_count": seg_int["interface_count"],
                    "phases": sorted({s["phase"] for s in seg_int["segments"]}),
                    "charges": sorted(
                        g["charge"] for g in seg_int["gaps"] if g["morphism_type"] == "phase_interface"
                    ),
                },
                "pure_row": {
                    "resolved_cells": seg_pure["resolved_cells"],
                    "unresolved_cells": seg_pure["unresolved_cells"],
                    "ambiguous_cells": seg_pure["ambiguous_cells"],
                    "supported_cells": seg_pure["supported_cells"],
                    "segment_count": seg_pure["segment_count"],
                    "interface_count": seg_pure["interface_count"],
                    "phases": sorted({s["phase"] for s in seg_pure["segments"]}),
                },
            }
        )
    # Minimal-period uniqueness instantiation: for every background and nonzero
    # phase delta, the maximal run of agreement between w and shift_delta(w)
    # is strictly shorter than p.
    agreement_checks = 0
    agreement_failures = 0
    max_agreement = 0
    for c in census_110_uniform_and_ether(census110):
        p = c["p"]
        wb = [int(ch) for ch in c["word"]]
        for delta in range(1, p):
            match = [wb[i] == wb[(i - delta) % p] for i in range(p)]
            # max cyclic run of True
            if all(match):
                max_run = p
            else:
                max_run = 0
                for st in range(p):
                    if match[st] and not match[(st - 1) % p]:
                        ln = 0
                        while ln < p and match[(st + ln) % p]:
                            ln += 1
                        if ln > max_run:
                            max_run = ln
            max_agreement = max(max_agreement, max_run)
            agreement_checks += 1
            if max_run >= p:
                agreement_failures += 1
    checks += agreement_checks
    failures += agreement_failures
    return {
        "rule": rule,
        "ring_width": n,
        "interval": [lo, hi],
        "inserted_phase_delta": delta,
        "Lmin_values": caps["Lmin_values"],
        "rows": rows,
        "minimal_period_agreement_max": max_agreement,
        "minimal_period_agreement_checks": agreement_checks,
        "minimal_period_agreement_failures": agreement_failures,
        "theorem_instantiation": (
            "for any background of period p, two phase tracks phi, phi' agree on "
            "an arc of length >= p only if phi=phi' mod p"
        ),
        "checks": checks,
        "failures": failures,
    }


def census_110_uniform_and_ether(census110: Dict) -> List[Dict]:
    return [c for c in census110["candidates"] if c["p"] in (1, 14)]


def no_background_rule_checks() -> Dict:
    caps = NO_BACKGROUND_CAPS
    rows_out = []
    checks = 0
    failures = 0
    for rule in caps["rules"]:
        census = pure_shift_census(rule, CENSUS_CAPS["p_max"])
        selection = {"selected": {"word": "0" if rule == 0 else "1", "p": 1, "s": 0,
                                 "signed_s": 0, "temporal_period": 1}}
        family = declared_family(rule, census, selection)
        ctx = build_context(rule, family, RING_CAPS)
        n = ctx["ring_width"]
        if n != caps["ring_width"]:
            ctx = build_context(rule, family, {"ring_periods_multiplier": n // ctx["lcm_p"],
                                               "min_ring_width": caps["ring_width"]})
            n = ctx["ring_width"]
        all_zero = 0
        all_one = (1 << n) - 1
        rows = {
            "all_zero": all_zero,
            "all_one": all_one,
            "single_one_at_center": 1 << (n // 2),
        }
        res = {}
        for name, x in rows.items():
            seg = segment_row(x, 0, ctx)
            res[name] = {
                "segment_count": seg["segment_count"],
                "interface_count": seg["interface_count"],
                "unsegmented": seg["unsegmented"],
                "gaps": [
                    {"start": g["start"], "length": g["length"], "morphism_type": g["morphism_type"]}
                    for g in seg["gaps"]
                ],
                "morphism_types": sorted(
                    g["morphism_type"] for g in seg["gaps"]
                ),
                "phases_present": sorted({s["phase"] for s in seg["segments"]}),
            }
            if x == 0 and rule == 0:
                checks += 1
                if seg["segment_count"] != 1 or seg["unsegmented"]:
                    failures += 1
            if x == all_one and rule == 0:
                checks += 1
                if not seg["unsegmented"]:
                    failures += 1
        # No phase transitions possible: family has one uniform background.
        nontrivial_phase_diff = any(
            c["p"] > 1 for c in census["candidates"]
        )
        checks += 1
        if nontrivial_phase_diff:
            failures += 1
        rows_out.append(
            {
                "rule": rule,
                "background_id": ctx["backgrounds"][0]["background_id"],
                "track_count": len(ctx["tracks"]),
                "phase_transitions_possible": nontrivial_phase_diff,
                "ring_width": n,
                "rows": res,
            }
        )
    return {
        "rules": caps["rules"],
        "ring_width": caps["ring_width"],
        "rows": rows_out,
        "checks": checks,
        "failures": failures,
    }


def block_shift_anomaly_checks() -> Dict:
    caps = BLOCK_SHIFT_CAPS
    rule = caps["rule"]
    word = caps["word"]
    p = len(word)
    w_int = word_to_int(word)
    checks = 0
    failures = 0
    f1 = ring_step_int(w_int, rule, p, 1)
    pure_shift_at_q1 = any(shift_int(w_int, s, p) == f1 for s in range(p))
    f2 = ring_step_int(w_int, rule, p, 2)
    block_relation = f2 == shift_int(w_int, 2, p)
    cycle = []
    cur = w_int
    for _ in range(8):
        cycle.append(int_to_word(cur, p))
        cur = ring_step_int(cur, rule, p, 1)
        if cur == w_int:
            break
    checks += 1
    if pure_shift_at_q1:
        failures += 1
    checks += 1
    if not block_relation:
        failures += 1
    census = pure_shift_census(rule, 14)
    in_pure_shift_census = any(c["word"] == word for c in census["candidates"])
    checks += 1
    if in_pure_shift_census:
        failures += 1
    # Segment a row generated by the block-shift cycle with the pure-shift family.
    selection = {"selected": {"word": "00010111", "p": 8, "s": 5, "signed_s": 5, "temporal_period": 8}}
    family = declared_family(rule, census, selection)
    ctx = build_context(rule, family, RING_CAPS)
    n = ctx["ring_width"]
    if n != caps["ring_width"]:
        ctx = build_context(rule, family, {"ring_periods_multiplier": n // ctx["lcm_p"],
                                           "min_ring_width": caps["ring_width"]})
        n = ctx["ring_width"]
    x0 = periodic_word_int([int(ch) for ch in word], n)
    seg = segment_row(x0, 0, ctx)
    return {
        "rule": rule,
        "word": word,
        "p": p,
        "f1_word": int_to_word(f1, p),
        "pure_shift_at_q1": pure_shift_at_q1,
        "f2_word": int_to_word(f2, p),
        "shift_2_word": int_to_word(shift_int(w_int, 2, p), p),
        "block_relation_verified": block_relation,
        "cycle_words": cycle,
        "in_pure_shift_census": in_pure_shift_census,
        "pure_shift_representable": pure_shift_at_q1,
        "ring_width": n,
        "segmentation_of_cycle_row": {
            "resolved_cells": seg["resolved_cells"],
            "unresolved_cells": seg["unresolved_cells"],
            "ambiguous_cells": seg["ambiguous_cells"],
            "segment_count": seg["segment_count"],
            "interface_count": seg["interface_count"],
            "unsegmented": seg["unsegmented"],
            "phases_present": sorted({s["phase"] for s in seg["segments"]}),
            "gaps": [
                {"start": g["start"], "length": g["length"], "morphism_type": g["morphism_type"]}
                for g in seg["gaps"][:6]
            ],
        },
        "checks": checks,
        "failures": failures,
    }


def full_ring_canonicalization_check(census110: Dict) -> Dict:
    rule = 110
    word = WITNESS_CAPS["background_word"]
    cand = next(c for c in census110["candidates"] if c["word"] == word)
    family = [dict(cand, background_id=background_id(rule, cand), is_primary=True)]
    ctx = build_context(rule, family, RING_CAPS)
    n = ctx["ring_width"]
    checks = 0
    failures = 0
    results = []
    row = background_pattern(ctx, 0, 0)
    for delta in GAUGE_CAPS["translations"]:
        # Rotation of the row shifts phase by delta; full-ring start canonicalises to 0.
        rotated = shift_int(row, delta, n)
        seg = segment_row(rotated, 0, ctx)
        checks += 1
        if seg["segment_count"] != 1 or seg["segments"][0]["start"] != 0 or seg["segments"][0]["length"] != n:
            failures += 1
        checks += 1
        expected_phase = (delta) % cand["p"]
        if seg["segments"][0]["phase"] != expected_phase:
            failures += 1
        results.append({"translation": delta, "phase": seg["segments"][0]["phase"],
                        "expected_phase": expected_phase})
    return {"checks": checks, "failures": failures, "results": results}


# ---------------------------------------------------------------------------
# Gauge invariance checks
# ---------------------------------------------------------------------------


def _map_descriptor_phases(seg: Dict, phase_maps: Dict[str, int]) -> Tuple:
    segs = []
    for s in seg["segments"]:
        bg = s["background_id"]
        phi = (s["phase"] + phase_maps.get(bg, 0)) % 14  # modulus filled below
        segs.append((bg, phi, s["start"], s["length"]))
    return segs


def gauge_invariance_checks(ctx: Dict, examples: Sequence[Dict]) -> Dict:
    """Translation, word-rotation and time-origin gauge checks on trajectories."""
    checks = 0
    failures = 0
    n = ctx["ring_width"]
    mod_p = {bg["background_id"]: bg["p"] for bg in ctx["backgrounds"]}
    shift_s = {bg["background_id"]: bg["s"] for bg in ctx["backgrounds"]}
    # Pick at most 4 examples per rule (structured preferred) and times up to 2.
    chosen = [e for e in examples if e["structured"]][:3] or examples[:2]
    for ex in chosen:
        rows = ex["rows"]
        times = list(range(min(len(rows), 3)))

        def segments_tuple(seg: Dict, maps: Dict[str, int]) -> Tuple:
            out = []
            for s in seg["segments"]:
                bg = s["background_id"]
                phi = (s["phase"] + maps.get(bg, 0)) % mod_p[bg]
                out.append((bg, phi, s["start"], s["length"]))
            return tuple(sorted(out))

        def gaps_tuple(seg: Dict, maps: Dict[str, int]) -> Tuple:
            out = []
            for g in seg["gaps"]:
                if g["morphism_type"] == "unsegmented":
                    continue
                lb, lp = g["left_track"]
                rb, rp = g["right_track"]
                lp2 = (lp + maps.get(lb, 0)) % mod_p[lb]
                rp2 = (rp + maps.get(rb, 0)) % mod_p[rb]
                out.append((g["start"], g["length"], lb, lp2, rb, rp2,
                            g["morphism_type"], g["charge"]))
            return tuple(sorted(out))

        for t in times:
            row = rows[t]
            base_seg = segment_row(row, t, ctx)
            # --- Ring translation gauge: start + delta, phase + delta mod p.
            for delta in GAUGE_CAPS["translations"]:
                rot = shift_int(row, delta, n)
                seg = segment_row(rot, t, ctx)
                expected_segs = []
                for s in base_seg["segments"]:
                    bg = s["background_id"]
                    phi = (s["phase"] + delta) % mod_p[bg]
                    start = 0 if (s["length"] == n and s["start"] == 0) else (s["start"] + delta) % n
                    expected_segs.append((bg, phi, start, s["length"]))
                checks += 1
                if tuple(sorted(expected_segs)) != segments_tuple(seg, {}):
                    failures += 1
                expected_gaps = []
                for g in base_seg["gaps"]:
                    if g["morphism_type"] == "unsegmented":
                        continue
                    lb, lp = g["left_track"]
                    rb, rp = g["right_track"]
                    lp2 = (lp + delta) % mod_p[lb]
                    rp2 = (rp + delta) % mod_p[rb]
                    expected_gaps.append(((g["start"] + delta) % n, g["length"], lb, lp2,
                                          rb, rp2, g["morphism_type"], g["charge"]))
                checks += 1
                if tuple(sorted(expected_gaps)) != gaps_tuple(seg, {}):
                    failures += 1
            # --- Phase relabel (word rotation) gauge.
            for rho_global in GAUGE_CAPS["phase_word_rotations"]:
                rots = {}
                for idx, bg in enumerate(ctx["backgrounds"]):
                    rho_global_mod = (rho_global + idx) % bg["p"]
                    rots[bg["word"]] = rho_global_mod
                alt_ctx = build_context(
                    ctx["rule"],
                    [dict(b, is_primary=b.get("is_primary", False)) for b in ctx["backgrounds"]],
                    {"ring_periods_multiplier": n // ctx["lcm_p"], "min_ring_width": n},
                    word_rotations=rots,
                )
                seg = segment_row(row, t, alt_ctx)
                maps = {bg["background_id"]: rots[bg["word"]] for bg in ctx["backgrounds"]}
                checks += 1
                if segments_tuple(base_seg, maps) != segments_tuple(seg, {}):
                    failures += 1
                checks += 1
                if gaps_tuple(base_seg, maps) != gaps_tuple(seg, {}):
                    failures += 1
            # --- Time-origin gauge: X'_{t0} = X_{t0+tau} at time t0.
            for tau in GAUGE_CAPS["time_shifts"]:
                if t + tau >= len(rows):
                    continue
                shifted_seg = segment_row(rows[t + tau], t, ctx)
                expected_seg = segment_row(rows[t + tau], t + tau, ctx)
                # At time t+tau, track phi corresponds at time t to phi + s*tau.
                # expected_seg is at time t+tau; map its phases back by +s*tau
                # to compare with shifted_seg (time t labels).
                maps = {bg["background_id"]: (bg["s"] * tau) % bg["p"] for bg in ctx["backgrounds"]}
                checks += 1
                if segments_tuple(expected_seg, maps) != segments_tuple(shifted_seg, {}):
                    failures += 1
                checks += 1
                if gaps_tuple(expected_seg, maps) != gaps_tuple(shifted_seg, {}):
                    failures += 1
    return {"checks": checks, "failures": failures, "examples_used": len(chosen)}


# ---------------------------------------------------------------------------
# Independent brute-force segmentation (held-out implementation)
# ---------------------------------------------------------------------------


def segment_row_bruteforce(row_int: int, t: int, ctx: Dict, Lmin: Optional[int] = None) -> Dict:
    """Independent tuple/string implementation of the declared segmentation."""
    n = ctx["ring_width"]
    lmin = ctx["Lmin"] if Lmin is None else Lmin
    bits = [(row_int >> i) & 1 for i in range(n)]
    tracks = ctx["tracks"]
    S = [set() for _ in range(n)]
    for tr in tracks:
        bg = ctx["backgrounds"][tr["bg_index"]]
        wb = bg["word_bits"]
        p = bg["p"]
        s = bg["s"]
        phi = tr["phi"]
        match = [bits[i] == wb[(i - s * t - phi) % p] for i in range(n)]
        # maximal cyclic runs
        if all(match):
            runs = [(0, n)]
        elif not any(match):
            runs = []
        else:
            runs = []
            for i in range(n):
                if match[i] and not match[(i - 1) % n]:
                    ln = 0
                    while ln < n and match[(i + ln) % n]:
                        ln += 1
                    runs.append((i, ln))
        for st, ln in runs:
            if ln >= lmin:
                for k in range(ln):
                    S[(st + k) % n].add(tr["index"])
    resolved = []
    for i in range(n):
        inter = None
        for k in range(lmin):
            cur = S[(i - k) % n]
            inter = set(cur) if inter is None else (inter & cur)
        if inter is not None and len(inter) == 1:
            resolved.append(next(iter(inter)))
        else:
            resolved.append(None)
    singleton = sum(1 for r in resolved if r is not None)
    if singleton == 0:
        return {
            "segments": [],
            "gaps": [(0, n, None)],
            "unsegmented": True,
            "resolved_cells": 0,
            "unresolved_cells": n,
        }
    if all(r is not None and r == resolved[0] for r in resolved):
        segs = [(resolved[0], 0, n)]
        gaps = []
    else:
        segs = []
        for st in range(n):
            if resolved[st] is not None and resolved[(st - 1) % n] != resolved[st]:
                tr = resolved[st]
                ln = 0
                while ln < n and resolved[(st + ln) % n] == tr:
                    ln += 1
                segs.append((tr, st, ln))
        gaps = []
        for st in range(n):
            if resolved[st] is None and resolved[(st - 1) % n] is not None:
                ln = 0
                while ln < n and resolved[(st + ln) % n] is None:
                    ln += 1
                left = resolved[(st - 1) % n]
                right = resolved[(st + ln) % n]
                gaps.append((st, ln, (left, right)))
        segs.sort(key=lambda z: (z[1], z[0]))
        gaps.sort()
    gap_desc = []
    for g in gaps:
        if g[2] is None:
            gap_desc.append((0, n, None, None, None, "unsegmented", None))
            continue
        st, ln, (li, ri) = g
        lt, rt = tracks[li], tracks[ri]
        same = lt["bg_id"] == rt["bg_id"]
        q = (rt["phi"] - lt["phi"]) % lt["p"] if same else None
        mtype = (
            "same_phase_gap" if same and li == ri
            else ("phase_interface" if same else "cross_background")
        )
        gap_desc.append((st, ln, lt["label"], rt["label"], mtype, q))
    seg_desc = [(tracks[tr]["label"], st, ln) for tr, st, ln in segs]
    return {
        "segments": sorted(seg_desc),
        "gaps": gap_desc,
        "unsegmented": False,
        "resolved_cells": singleton,
        "unresolved_cells": n - singleton,
    }


def heldout_bruteforce_segmentation_checks(ctx: Dict, examples: Sequence[Dict]) -> Dict:
    checks = 0
    failures = 0
    for ex in examples[:2]:
        rows = ex["rows"]
        for t in range(min(len(rows), 2)):
            fast = segment_row(rows[t], t, ctx)
            slow = segment_row_bruteforce(rows[t], t, ctx)
            fast_segs = sorted(
                (tuple(s["track"]), s["start"], s["length"]) for s in fast["segments"]
            )
            checks += 1
            if tuple(fast_segs) != tuple(slow["segments"]):
                failures += 1
            fast_gaps = []
            for g in fast["gaps"]:
                if g["morphism_type"] == "unsegmented":
                    fast_gaps.append((0, ctx["ring_width"], None, None, "unsegmented", None))
                else:
                    fast_gaps.append(
                        (g["start"], g["length"], tuple(g["left_track"]),
                         tuple(g["right_track"]), g["morphism_type"], g["charge"])
                    )
            checks += 1
            if tuple(sorted(fast_gaps)) != tuple(sorted(slow["gaps"])):
                failures += 1
            checks += 1
            if fast["resolved_cells"] != slow["resolved_cells"]:
                failures += 1
    return {"checks": checks, "failures": failures}


# ---------------------------------------------------------------------------
# Held-out simulation and synthetic closure/decomposition checks
# ---------------------------------------------------------------------------


def heldout_tuple_simulation_checks(contexts: Dict[int, Dict]) -> Dict:
    checks = 0
    failures = 0
    for rule, ctx in contexts.items():
        n = ctx["ring_width"]
        x0 = lcg_row_int(20260101 + rule, n)
        x = x0
        rows_int = [x]
        for _ in range(3):
            x = ring_step_int(x, rule, n, 1)
            rows_int.append(x)
        row_tuple = [(x0 >> i) & 1 for i in range(n)]
        rows_tuple = tuple_ring_sim(row_tuple, rule, 3)
        for t in range(4):
            bits = sum(b << i for i, b in enumerate(rows_tuple[t]))
            checks += 1
            if bits != rows_int[t]:
                failures += 1
    return {"checks": checks, "failures": failures}


def synthetic_small_machinery_checks() -> Dict:
    """Held-out checks on small declared synthetic grammar (DP vs brute force)."""
    caps = COMPRESSION_CAPS
    checks = 0
    failures = 0
    track_count = caps["synthetic_A"]
    n = caps["synthetic_N"]
    lmin = caps["synthetic_Lmin"]
    edges = [(0, 1), (1, 2), (2, 0)]
    dp = admissible_decomposition_count(track_count, edges, n, lmin)
    # Brute-force enumerate decompositions by direct recursion.
    brute_total = 0
    k_max = n // lmin

    def compositions(total_len: int, parts: int) -> List[Tuple[int, ...]]:
        if parts == 1:
            return [(total_len,)] if total_len >= lmin else []
        out = []
        rem_min = (parts - 1) * lmin
        for first in range(lmin, total_len - rem_min + 1):
            for rest in compositions(total_len - first, parts - 1):
                out.append((first,) + rest)
        return out

    brute_by_k = {}
    for k in range(1, k_max + 1):
        comps = compositions(n, k)
        if k == 1:
            walks = track_count
        else:
            walks = 0
            for a in range(track_count):
                # brute closed walks length k from a
                def count_walks(v: int, depth: int) -> int:
                    if depth == k:
                        return 1 if (v, a) in edges else 0
                    return sum(count_walks(w, depth + 1) for x, w in edges if x == v)
                walks += count_walks(a, 1)
        cnt = len(comps) * walks
        brute_by_k[str(k)] = cnt
        brute_total += cnt
    checks += 1
    if dp["total"] != brute_total:
        failures += 1
    for k in brute_by_k:
        checks += 1
        if dp["by_segment_count"].get(k, 0) != brute_by_k[k]:
            failures += 1
    # Closure monotonicity and idempotence on a small synthetic morphism set.
    base = {(0, 1), (1, 2)}
    cl = compose_closure(base, track_count, 8)
    checks += 1
    if not cl["fixed_point_reached"]:
        failures += 1
    checks += 1
    if not base.issubset(cl["current"]):
        failures += 1
    recomposed = set()
    by_src = {}
    for a, b in cl["current"]:
        by_src.setdefault(a, set()).add(b)
    for a, b in cl["current"]:
        for c in by_src.get(b, ()):
            recomposed.add((a, c))
    checks += 1
    if not recomposed.issubset(cl["current"]):
        failures += 1
    # Charge closure monotonicity and fixed point.
    cc = close_charges([2, 4], 6, 8)
    checks += 1
    if not cc["fixed_point_reached"] or not set([2, 4]).issubset(set(cc["closure_charges"])):
        failures += 1
    checks += 1
    if not cc["subgroup_formula_verified"]:
        failures += 1
    return {
        "synthetic_decomposition_total": dp["total"],
        "synthetic_bruteforce_total": brute_total,
        "synthetic_closure_size": cl["closure_size"],
        "checks": checks,
        "failures": failures,
    }


def nullspace_checks(ctx: Dict, edges: Sequence[Tuple[int, int]]) -> Dict:
    inc = incidence_nullspace_gf2(len(ctx["tracks"]), edges)
    cons = charge_consistency_checks(ctx, edges)
    checks = 2 + inc["edge_count"] + cons["forest_checks"]
    failures = (0 if inc["formula_verified"] else 1) + cons["forest_failures"]
    return {
        "incidence": inc,
        "charge_consistency": cons,
        "checks": checks,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# Data-only comparison with committed Round-11 lane data
# ---------------------------------------------------------------------------


def external_data_comparison(census: Dict[int, Dict], selections: Dict[int, Dict]) -> Dict:
    comparisons = []
    checks = 0
    failures = 0
    for rel in EXTERNAL_DATA:
        path = ROOT / rel
        if not path.exists():
            comparisons.append({"file": rel, "present": False})
            continue
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        data = json.loads(path.read_text())
        entry = {"file": rel, "present": True, "sha256": sha, "comparisons": []}
        if "vacuum_discovery" in rel:
            # Find rule-110 witness entries and compare against our census.
            w = data.get("witness_recovery", {}).get("witnesses", [])
            ether = next((x for x in w if x.get("discovered_p") == 14 and
                          x.get("discovered_kind") == "shift_ether" and
                          x.get("discovered_s_raw") == 10), None)
            our = next(
                (c for c in census[110]["candidates"] if c["word"] == "00010011011111"), None
            )
            ok = (
                ether is not None
                and our is not None
                and ether["discovered_L"] == our["temporal_period"]
            )
            checks += 1
            if not ok:
                failures += 1
            entry["comparisons"].append(
                {"claim": "rule110_ether_p14_s10_L7 matching external witness",
                 "external_present": ether is not None, "ok": bool(ok)}
            )
        if "round11_bench" in rel:
            bc = data.get("background_census", {})
            rows = bc.get("rows", [])
            row110 = next((r for r in rows if r.get("rule") == 110), None)
            ok = row110 is not None and row110.get("candidate_count") == census[110]["candidate_count"]
            checks += 1
            if not ok:
                failures += 1
            entry["comparisons"].append(
                {"claim": "rule110 pure-shift candidate count p<=14",
                 "external": row110.get("candidate_count") if row110 else None,
                 "ours": census[110]["candidate_count"], "ok": bool(ok)}
            )
            obs = data.get("observation_selection", {})
            ext_sel = {r["rule"]: r["selected"]["word"] if r.get("selected") else None
                       for r in obs.get("rows", [])}
            matched = sum(
                1 for r in census if ext_sel.get(r) == (selections[r]["selected"] or {}).get("word")
            )
            checks += 1
            if matched != len(census):
                failures += 1
            entry["comparisons"].append(
                {"claim": "observation-selected background words all rules",
                 "matched": matched, "total": len(census), "ok": matched == len(census)}
            )
        comparisons.append(entry)
    return {
        "note": "Round-11 committed JSON files are read as data only after this "
                "lane's own exact computation; no external result is an input.",
        "comparisons": comparisons,
        "checks": checks,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# Top-level collection
# ---------------------------------------------------------------------------


def _rule_witness_examples(ctx: Dict, examples: Sequence[Dict]) -> List[Dict]:
    # Prefer structured examples for gauge checks; keep raw rows.
    return examples


def collect() -> Dict:
    census = census_panel(CENSUS_CAPS)
    selections = {
        rule: select_primary_background(rule, census[rule], OBSERVATION_CAPS)
        for rule in CENSUS_CAPS["panel"]
    }
    families = {
        rule: declared_family(rule, census[rule], selections[rule], FAMILY_CAPS)
        for rule in CENSUS_CAPS["panel"]
    }
    contexts = {rule: build_context(rule, families[rule], RING_CAPS) for rule in CENSUS_CAPS["panel"]}
    # Long Rule-110 witness uses its declared 1120 ring and the same ether candidate.
    long_witness = rule110_shifted_ether_witness(census[110], WITNESS_CAPS)
    family_meta = {}
    for rule in CENSUS_CAPS["panel"]:
        ctx = contexts[rule]
        family_meta[rule] = {
            "rule": rule,
            "backgrounds": [
                {
                    "background_id": bg["background_id"],
                    "word": bg["word"],
                    "p": bg["p"],
                    "s": bg["s"],
                    "signed_s": bg["signed_s"],
                    "temporal_period": bg["temporal_period"],
                    "is_primary": bg["is_primary"],
                }
                for bg in ctx["backgrounds"]
            ],
            "background_count": len(ctx["backgrounds"]),
            "track_count": len(ctx["tracks"]),
            "ring_width": ctx["ring_width"],
            "lcm_p": ctx["lcm_p"],
            "Lmin": ctx["Lmin"],
            "tracks_sha256": sha256_json(
                [list(tr["label"]) for tr in ctx["tracks"]]
            ),
        }

    per_rule: Dict[int, Dict] = {}
    total_collisions = 0
    total_seed_rows = 0
    total_seed_samples = 0
    total_segments = 0
    total_interfaces = 0
    total_unresolved = 0
    total_resolved = 0
    total_ambiguous = 0
    total_seeds_tested = 0
    gauge_totals = {"checks": 0, "failures": 0}
    closure_totals = {"checks": 0, "failures": 0}
    ring_charge_totals = {"checks": 0, "failures": 0}
    compression_totals = {"checks": 0, "failures": 0}
    null_totals = {"checks": 0, "failures": 0}
    heldout_totals = {"checks": 0, "failures": 0}
    bias_rows: List[Dict] = []

    for rule in CENSUS_CAPS["panel"]:
        ctx = contexts[rule]
        seeds = declared_seed_ensemble(rule, ctx)
        analysis = analyze_seed_ensemble(rule, ctx, seeds)
        base_edges: Set[Tuple[int, int]] = set(analysis["base_edges"])
        observed_charges: Dict[str, Set[int]] = {
            k: set(v) for k, v in analysis["observed_charges"].items()
        }
        if rule == 110:
            bg_id = long_witness["background_id"]
            for i, j in long_witness["observed_track_edges"]:
                base_edges.add((i, j))
            # Record long-witness interface charges explicitly (verified above).
            charge_set = observed_charges.setdefault(bg_id, set())
            charge_set.add(6)
            charge_set.add(8)
            histogram = analysis["charge_histogram"]
            for q in (6, 8):
                key = f"{bg_id}:{q}"
                histogram[key] = histogram.get(key, 0) + 1
        # --- closure: charge level per background and track level globally.
        charge_closures = []
        for bg in ctx["backgrounds"]:
            p = bg["p"]
            if p <= 1:
                continue
            cc = close_charges(observed_charges.get(bg["background_id"], set()), p,
                               CLOSURE_CAPS["iteration_cap"])
            charge_closures.append({"background_id": bg["background_id"], **cc})
            closure_totals["checks"] += 3
            if not cc["fixed_point_reached"]:
                closure_totals["failures"] += 1
            if not cc["subgroup_formula_verified"]:
                closure_totals["failures"] += 1
            if any(cc["history_sizes"][i] > cc["history_sizes"][i + 1]
                   for i in range(len(cc["history_sizes"]) - 1)):
                closure_totals["failures"] += 1
        track_closure = compose_closure(base_edges, len(ctx["tracks"]),
                                        CLOSURE_CAPS["iteration_cap"])
        current = track_closure["current"]
        closure_totals["checks"] += 2
        if not track_closure["fixed_point_reached"]:
            closure_totals["failures"] += 1
        if not base_edges.issubset(current):
            closure_totals["failures"] += 1
        closure_totals["checks"] += 1
        if any(track_closure["history_sizes"][i] > track_closure["history_sizes"][i + 1]
               for i in range(len(track_closure["history_sizes"]) - 1)):
            closure_totals["failures"] += 1
        # Closed under composition re-check + charge additivity on triples.
        by_src: List[Set[int]] = [set() for _ in range(len(ctx["tracks"]))]
        for a, b in current:
            by_src[a].add(b)
        add_checks = 0
        add_failures = 0
        for a, b in current:
            for c in by_src[b]:
                if (a, c) not in current:
                    add_failures += 1
                add_checks += 1
        closure_totals["checks"] += add_checks
        closure_totals["failures"] += add_failures
        charge_add_checks = 0
        charge_add_failures = 0
        for a, b in current:
            q1 = track_charge(ctx, a, b)
            if q1 is None:
                continue
            for c in by_src[b]:
                q2 = track_charge(ctx, b, c)
                q3 = track_charge(ctx, a, c)
                if q2 is None:
                    # same background endpoints a,b and b,c implies same bg
                    continue
                charge_add_checks += 1
                if q3 is None or (q1[0] + q2[0]) % q1[1] != q3[0]:
                    charge_add_failures += 1
        closure_totals["checks"] += charge_add_checks
        closure_totals["failures"] += charge_add_failures
        # --- compressed representation costs (elementary and closure grammars).
        elementary_edges = sorted(base_edges)
        closure_edges = sorted((i, j) for i, j in current if i != j)
        comp_elem = compressed_representation_cost(ctx, elementary_edges)
        comp_closure = compressed_representation_cost(ctx, closure_edges)
        val_elem = validate_compressed_cost(ctx, comp_elem, COMPRESSION_CAPS["enumeration_cap"])
        val_cl = validate_compressed_cost(ctx, comp_closure, COMPRESSION_CAPS["enumeration_cap"])
        compression_totals["checks"] += val_elem["checks"] + val_cl["checks"]
        compression_totals["failures"] += val_elem["failures"] + val_cl["failures"]
        # --- nullspace on closure phase-change graph.
        nsp = nullspace_checks(ctx, closure_edges)
        null_totals["checks"] += nsp["checks"]
        null_totals["failures"] += nsp["failures"]
        # --- gauge invariance on this rule's seed examples.
        gc = gauge_invariance_checks(ctx, analysis["gauge_examples"])
        gauge_totals["checks"] += gc["checks"]
        gauge_totals["failures"] += gc["failures"]
        # --- held-out brute-force segmentation checks.
        hb = heldout_bruteforce_segmentation_checks(ctx, analysis["gauge_examples"])
        heldout_totals["checks"] += hb["checks"]
        heldout_totals["failures"] += hb["failures"]
        # --- pure phase-shift bias witnesses for each non-uniform background.
        bias_entries = []
        primary_bg = primary_background_index(ctx)
        for bg in ctx["backgrounds"]:
            p = bg["p"]
            if p <= 1:
                continue
            for delta in deltas_for_period(p):
                row = full_phase_row(ctx, bg["index"], 0, delta)
                seg = segment_row(row, 0, ctx)
                # Reference-biased relative to this background phase 0.
                defect = row ^ background_pattern(ctx, bg["index"], 0)
                bias_entries.append(
                    {
                        "background_id": bg["background_id"],
                        "delta": delta,
                        "reference_biased_defect_cells": defect.bit_count(),
                        "reference_free_segment_count": seg["segment_count"],
                        "reference_free_interface_count": seg["interface_count"],
                        "reference_free_unresolved_cells": seg["unresolved_cells"],
                        "reference_free_phases": sorted({s["phase"] for s in seg["segments"]}),
                    }
                )
        bias_rows.extend(bias_entries)
        # --- cost vector table row.
        charge_species_summary = []
        grammar_vs_species = []
        for cc in charge_closures:
            gen_bits = charge_grammar_bits_cost(cc["p"], cc["base_charges"])
            charge_species_summary.append(
                {
                    "background_id": cc["background_id"],
                    "p": cc["p"],
                    "base_charges": cc["base_charges"],
                    "closure_charges": cc["closure_charges"],
                    "closure_size": cc["closure_size"],
                    "growth_rounds": cc["growth_rounds"],
                    "new_species_per_round": cc["new_species_per_round"],
                    "base_size": cc["base_size"],
                    "possible_charge_count": cc["possible_charge_count"],
                    "subgroup_size_formula": cc["subgroup_size_formula"],
                    "charge_grammar_bits_cost": gen_bits,
                    "fixed_point_reached": cc["fixed_point_reached"],
                    "subgroup_formula_verified": cc["subgroup_formula_verified"],
                }
            )
            grammar_vs_species.append(
                {
                    "background_id": cc["background_id"],
                    "grammar_generators": cc["base_size"],
                    "closure_species": cc["closure_size"],
                    "possible_charges": cc["possible_charge_count"],
                    "species_per_generator": rational_string(
                        cc["closure_size"], cc["base_size"]
                    ) if cc["base_size"] else None,
                }
            )
        segment_counts = [
            s["segment_count"]
            for ex in analysis["gauge_examples"][:2]
            for s in [segment_row(ex["rows"][0], 0, ctx)]
        ] if analysis["gauge_examples"] else []
        cost_row = {
            "rule": rule,
            "ring_width": ctx["ring_width"],
            "Lmin": ctx["Lmin"],
            "background_count": len(ctx["backgrounds"]),
            "track_count": len(ctx["tracks"]),
            "seeds_tested": analysis["seeds_tested"],
            "seed_rows": analysis["seed_rows"],
            "segmentation_samples": analysis["samples"],
            "segment_count_total": analysis["segment_total"],
            "segment_count_stats": {
                "min_sample_segments": analysis["min_segment_count_sample"],
                "max_sample_segments": analysis["max_segment_count_sample"],
            },
            "interface_count_stats": {
                "min_sample_interfaces": analysis["min_interface_count_sample"],
                "max_sample_interfaces": analysis["max_interface_count_sample"],
            },
            "interface_count_total": analysis["interface_total"],
            "unresolved_cells_total": analysis["unresolved_cells_total"],
            "ambiguous_cells_total": analysis["ambiguous_cells_total"],
            "morphism_type_counts": analysis["morphism_type_counts"],
            "all_gap_type_counts": analysis["gap_type_counts"],
            "charge_histogram": analysis["charge_histogram"],
            "interface_charges": {
                cc["background_id"]: cc["base_charges"] for cc in charge_species_summary
            },
            "ring_charge_checks": analysis["ring_charge_checks"],
            "ring_charge_failures": analysis["ring_charge_failures"],
            "base_observed_morphisms": len(base_edges),
            "closure_species_count": track_closure["closure_size"],
            "closure_growth_rounds": track_closure["growth_rounds"],
            "closure_new_species_per_round": track_closure["new_species_per_round"],
            "closure_fixed_point_reached": track_closure["fixed_point_reached"],
            "charge_closures": charge_species_summary,
            "grammar_vs_species": grammar_vs_species,
            "nodes": comp_elem["sequence_graph_nodes"],
            "edges": comp_elem["sequence_graph_edges"],
            "templates": comp_elem["morphism_templates"],
            "alphabet_nodes": comp_elem["alphabet_size"],
            "grammar_edges": comp_elem["transition_edges_phase_change"],
            "compressed_elementary_grammar": comp_elem,
            "compressed_closure_grammar": comp_closure,
            "nullspace_dimension_GF2": nsp["incidence"]["GF2_nullspace_dimension"],
            "nullspace_rank_GF2": nsp["incidence"]["GF2_rank"],
            "nullspace": nsp["incidence"],
            "charge_consistency": nsp["charge_consistency"],
            "collisions_detected": analysis["collisions_detected"],
            "interface_creation_events": analysis["interface_creation_events"],
            "reference_biased": analysis["reference_biased"],
            "gauge": gc,
            "heldout_bruteforce": hb,
            "bias_witnesses": bias_entries,
            "closure_checks": {
                "composition_closure_checks": add_checks,
                "composition_closure_failures": add_failures,
                "charge_additivity_checks": charge_add_checks,
                "charge_additivity_failures": charge_add_failures,
            },
        }
        per_rule[rule] = {
            "analysis": analysis,
            "cost_row": cost_row,
            "charge_closures": charge_species_summary,
            "track_closure": track_closure,
            "compressed_elementary": comp_elem,
            "compressed_closure": comp_closure,
            "nullspace": nsp,
            "gauge": gc,
            "heldout": hb,
            "bias_witnesses": bias_entries,
            "base_edges": sorted(base_edges),
        }
        total_collisions += analysis["collisions_detected"]
        total_seed_rows += analysis["seed_rows"]
        total_seed_samples += analysis["samples"]
        total_segments += analysis["segment_total"]
        total_interfaces += analysis["interface_total"]
        total_unresolved += analysis["unresolved_cells_total"]
        total_resolved += analysis["resolved_cells_total"]
        total_ambiguous += analysis["ambiguous_cells_total"]
        total_seeds_tested += analysis["seeds_tested"]
        ring_charge_totals["checks"] += analysis["ring_charge_checks"]
        ring_charge_totals["failures"] += analysis["ring_charge_failures"]

    # Failure / aliasing cases and remaining held-out checks.
    amb = ambiguity_and_caps_sensitivity(census[110])
    no_bg = no_background_rule_checks()
    blk = block_shift_anomaly_checks()
    canon = full_ring_canonicalization_check(census[110])
    tuple_sim = heldout_tuple_simulation_checks(contexts)
    synthetic = synthetic_small_machinery_checks()
    external = external_data_comparison(census, selections)

    # Per-seed-reference bias comparison for the long witness.
    bias_comparison = {
        "rule110_shifted_ether": {
            "reference_biased_defect_counts": long_witness["reference_biased_defect_counts"],
            "reference_free_segment_counts": long_witness["segment_counts"],
            "reference_free_interface_counts": long_witness["interface_counts"],
            "reference_free_unresolved_cells": long_witness["unresolved_cells"],
            "reference_free_charges": long_witness["charges_by_sample"],
            "note": "same rows: single-reference defect grows 11..291 while "
                    "reference-free segmentation stays 2 segments / 2 interfaces.",
        },
        "pure_phase_shift_rows": bias_rows,
        "seed_ensemble": {
            str(rule): per_rule[rule]["cost_row"]["reference_biased"]
            for rule in CENSUS_CAPS["panel"]
        },
    }

    # Census serialization (compact candidates list).
    census_out = {}
    census_checks = 0
    census_failures = 0
    census_candidates = 0
    for rule in CENSUS_CAPS["panel"]:
        c = census[rule]
        census_checks += c["checks"]
        census_failures += c["failures"]
        census_candidates += c["candidate_count"]
        census_out[str(rule)] = {
            "rule": rule,
            "p_max": c["p_max"],
            "states_enumerated": c["states_enumerated"],
            "checks": c["checks"],
            "failures": c["failures"],
            "candidate_count": c["candidate_count"],
            "fixed_point_count": c["fixed_point_count"],
            "pure_shift_count": c["pure_shift_count"],
            "candidates": [
                {
                    "word": x["word"],
                    "p": x["p"],
                    "s": x["s"],
                    "signed_s": x["signed_s"],
                    "temporal_period": x["temporal_period"],
                    "kind": x["kind"],
                    "is_uniform": x["is_uniform"],
                }
                for x in c["candidates"]
            ],
        }
    selection_out = {}
    for rule in CENSUS_CAPS["panel"]:
        sel = selections[rule]
        selection_out[str(rule)] = {
            "rule": rule,
            "selected": sel["selected"],
            "scoreable_count": sel["scoreable_count"],
            "unscoreable_count": sel["unscoreable_count"],
            "weak_margin": sel["weak_margin"],
            "margin_fraction": sel["margin_fraction"],
            "selected_agree_cells": sel["scores"][0]["agree_cells"] if sel["scores"] else None,
            "selected_total_cells": sel["scores"][0]["total_cells"] if sel["scores"] else None,
        }

    # Held-out and failure totals.
    failure_checks = (
        amb["checks"] + no_bg["checks"] + blk["checks"] + canon["checks"]
        + long_witness["checks"] + long_witness["heldout_tuple_checks"]
        + tuple_sim["checks"] + synthetic["checks"]
    )
    failure_failures = (
        amb["failures"] + no_bg["failures"] + blk["failures"] + canon["failures"]
        + long_witness["failures"] + long_witness["heldout_tuple_failures"]
        + tuple_sim["failures"] + synthetic["failures"]
    )
    external_checks = external["checks"]
    external_failures = external["failures"]
    invariant_failures_total = (
        census_failures
        + gauge_totals["failures"]
        + closure_totals["failures"]
        + ring_charge_totals["failures"]
        + compression_totals["failures"]
        + null_totals["failures"]
        + heldout_totals["failures"]
        + failure_failures
        + external_failures
    )
    results = {
        "lane": "round13_bench",
        "evidence_type": (
            "exact integer/Boolean enumeration, exact rationals and SHA-256 hashes; "
            "bounded by declared caps; no floating point in the lane"
        ),
        "status_labels": ["proved", "independently reproduced", "numerically supported",
                          "conjectural", "refuted"],
        "model": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i = bit i; cell 0 leftmost; neighbours i-1,i+1 mod N",
            "shift": "shift_s(w)[i] = w[(i - s) mod N] (pattern moves right for s > 0)",
            "vacuum_phase_track": (
                "P_{B,phi}(t)[i] = w[(i - s*t - phi) mod p] for pure-shift background B"
            ),
            "valid_matching_run": "maximal cyclic contiguous arc matching a track with length >= Lmin",
            "left_context_resolution": (
                "R_t[i] = intersection of S_t[i-k] for k=0..Lmin-1; resolved iff |R_t[i]| = 1"
            ),
            "segmentation": (
                "maximal cyclic runs of same resolved track = phase domains; maximal "
                "runs of unresolved cells = interface zones"
            ),
            "morphism": "interface zone delimited by resolved tracks tau_L -> tau_R",
            "charge": "Q = (phi_R - phi_L) mod p when tau_L,tau_R share a background; else undefined",
            "closure": (
                "track morphisms: P_{n+1}=P_n union {b o a : a,b in P_n composable}; "
                "charges per background: C_{n+1}=C_n union {a+b mod p}"
            ),
            "admissible_configuration": (
                "marked cyclic decomposition (K>=1 segments of length>=Lmin summing to N) "
                "with consecutive tracks joined by grammar edges; K=1 admits any single track"
            ),
            "cost_encoding": (
                "declared constructive bit counts (header+alphabet adjacency+edges); "
                "not claimed minimal and not an entropy lower bound"
            ),
        },
        "caps": {
            "census": CENSUS_CAPS,
            "family": FAMILY_CAPS,
            "ring": RING_CAPS,
            "observation": OBSERVATION_CAPS,
            "seeds": SEED_CAPS,
            "witness": WITNESS_CAPS,
            "closure": CLOSURE_CAPS,
            "compression": COMPRESSION_CAPS,
            "gauge": GAUGE_CAPS,
            "ambiguity": AMBIGUITY_CAPS,
            "no_background": NO_BACKGROUND_CAPS,
            "block_shift": BLOCK_SHIFT_CAPS,
        },
        "background_census": census_out,
        "observation_selection": selection_out,
        "background_families": {str(k): v for k, v in family_meta.items()},
        "rule110_shifted_ether_witness": long_witness,
        "per_rule": {str(k): {
            "cost_row": per_rule[k]["cost_row"],
            "charge_closures": per_rule[k]["charge_closures"],
            "track_closure": {
                "base_size": per_rule[k]["track_closure"]["base_size"],
                "closure_size": per_rule[k]["track_closure"]["closure_size"],
                "growth_rounds": per_rule[k]["track_closure"]["growth_rounds"],
                "new_species_per_round": per_rule[k]["track_closure"]["new_species_per_round"],
                "fixed_point_reached": per_rule[k]["track_closure"]["fixed_point_reached"],
                "iterations_executed": per_rule[k]["track_closure"]["iterations_executed"],
                "history_sizes": per_rule[k]["track_closure"]["history_sizes"],
            },
            "base_edges": per_rule[k]["base_edges"],
        } for k in CENSUS_CAPS["panel"]},
        "cost_vectors": [per_rule[r]["cost_row"] for r in CENSUS_CAPS["panel"]],
        "bias_comparison": bias_comparison,
        "gauge_invariance": {"totals": gauge_totals},
        "closure_totals": closure_totals,
        "ring_charge_totals": ring_charge_totals,
        "compression_totals": compression_totals,
        "nullspace_totals": null_totals,
        "heldout_checks": {
            "bruteforce_segmentation_totals": heldout_totals,
            "tuple_simulation": tuple_sim,
            "synthetic_machinery": synthetic,
            "rule110_witness_tuple": {
                "checks": long_witness["heldout_tuple_checks"],
                "failures": long_witness["heldout_tuple_failures"],
            },
        },
        "failure_and_aliasing": {
            "caps_and_phase_label_ambiguity": amb,
            "no_background_rules": no_bg,
            "rule54_block_shift_anomaly": blk,
            "full_ring_canonicalization": canon,
        },
        "external_data_comparison": external,
        "checks_summary": {
            "census_checks": census_checks,
            "census_failures": census_failures,
            "long_witness_checks": long_witness["checks"],
            "long_witness_failures": long_witness["failures"],
            "gauge_checks": gauge_totals["checks"],
            "gauge_failures": gauge_totals["failures"],
            "closure_checks": closure_totals["checks"],
            "closure_failures": closure_totals["failures"],
            "ring_charge_checks": ring_charge_totals["checks"],
            "ring_charge_failures": ring_charge_totals["failures"],
            "compression_checks": compression_totals["checks"],
            "compression_failures": compression_totals["failures"],
            "nullspace_checks": null_totals["checks"],
            "nullspace_failures": null_totals["failures"],
            "heldout_segmentation_checks": heldout_totals["checks"],
            "heldout_segmentation_failures": heldout_totals["failures"],
            "failure_case_checks": failure_checks,
            "failure_case_failures": failure_failures,
            "external_data_checks": external_checks,
            "external_data_failures": external_failures,
            "invariant_failures_total": invariant_failures_total,
        },
        "counts": {
            "rules": len(CENSUS_CAPS["panel"]),
            "census_candidates_total": census_candidates,
            "census_checks_total": census_checks,
            "census_failures_total": census_failures,
            "background_families_total": sum(v["background_count"] for v in family_meta.values()),
            "family_tracks_total": sum(v["track_count"] for v in family_meta.values()),
            "seeds_tested_total": total_seeds_tested,
            "seed_rows_total": total_seed_rows,
            "segmentation_samples_total": total_seed_samples,
            "segment_count_total": total_segments,
            "interface_count_total": total_interfaces,
            "resolved_cells_total": total_resolved,
            "unresolved_cells_total": total_unresolved,
            "ambiguous_cells_total": total_ambiguous,
            "collisions_detected_total": total_collisions,
            "bias_witness_rows_total": len(bias_rows),
            "long_witness_diff_counts": long_witness["diff_counts"],
            "long_witness_interface_velocities": [
                long_witness["left_velocity"], long_witness["right_velocity"]
            ],
            "long_witness_charges": long_witness["charges_by_sample"][0],
            "invariant_failures_total": invariant_failures_total,
        },
    }
    return results
