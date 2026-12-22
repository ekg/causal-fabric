"""Exact primitives, background census and bounded species discovery for the
Round-12 panel-closure lane (A3 ``round12-panel-closure``).

This lane consumes the Round-12 closure formalism of lane A1
(``experiments/round12_closure_model``): canonical species representatives and
ids, the language state ``L``, the synchronous update operator ``Phi``,
outcome classes and the closure modalities all come from the committed A1
reference implementation.  This module supplies the lane-specific pieces:

* exact ECA/ring/shift primitives and a bitwise truth-table ring step used for
  the panel census and seed scan (checked against A1 ``core.step_ring``);
* rule-derived enumeration of periodic background *orbits* (general temporal
  cycles of ``F_R`` on minimal spatial period ``p``, including non-pure-shift
  cycles such as the Rule-54 ether ``0001 -> 1011 -> 0100 -> 1110``);
* deterministic primary-background selection and bounded localized-defect
  species discovery with exact alignment extraction;
* exact rational multiplicity-aware conservation nullspace used to cross-check
  the A1 language-state conservation basis;
* exact affine-rule detection and small-ring superposition checks.

All arithmetic is exact integer / Boolean / rational (``fractions.Fraction``)
arithmetic and SHA-256 over deterministic ASCII JSON; no floating point.
Every finite search is bounded by the declared caps in ``core.SCAN_CAPS`` /
``core.COLLISION_CAPS`` and bounded scans never establish asymptotic claims.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

from experiments.round12_closure_model import collision as closure_collision
from experiments.round12_closure_model import core as closure_core
from experiments.round12_closure_model import language as closure_language

PANEL: Tuple[int, ...] = (110, 54, 184, 30, 45, 22, 90, 0, 255, 170, 204, 60, 102)

# Declared bounded scan caps (species discovery on a candidate background).
SCAN_CAPS: Dict[str, object] = {
    "p_max": 14,
    "L_max": 12,
    "backgrounds_scan_max": 12,
    "ring_width_min": 128,
    "seed_len_max": 4,
    "horizon": 28,
    "q_max": 8,
    "min_checks": 8,
    "span_max": 14,
    "t0_max": "full",
}

# Declared collision / closure caps passed to A1 ``language.iterate_closure``
# and A1 ``collision.evaluate_collision_direct``.
COLLISION_CAPS: Dict[str, object] = {
    "pair_domain": "approaching_only",
    "separation_scales": [0],
    "horizon": 48,
    "max_keys": 5000,
    "q_max": 12,
    "width_max": 24,
    "arity3_probes": [],
    "ring_width_min": 160,
    "initial_margin": 10,
    "verification_margin": 2,
    "backward_verify_steps": 4,
    "residual_window": 24,
    "residual_q_max": 12,
    "residual_min_checks": 8,
    "residual_span_max": 24,
}

MAX_ROUNDS = 3
MINIMIZE = False

# Commonly reported qualitative Wolfram classes for the declared panel
# (Wolfram 1984/2002; reported-level background, not re-derived in this lane
# and never used as an exact predictor; kept only for the qualitative
# comparison table requested by the lane contract).
WOLFRAM_CLASS_REPORTED: Dict[int, int] = {
    110: 4,
    54: 4,
    184: 2,
    30: 3,
    45: 3,
    22: 3,
    90: 3,
    0: 1,
    255: 1,
    170: 2,
    204: 2,
    60: 3,
    102: 3,
}


# ---------------------------------------------------------------------------
# Exact ECA / ring / shift primitives
# ---------------------------------------------------------------------------


def rule_output(rule: int, left: int, center: int, right: int) -> int:
    return (int(rule) >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def fast_ring_step(x: int, rule: int, n: int) -> int:
    """Bitwise truth-table ring update ``x'[i] = f(x[i-1], x[i], x[i+1])``."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    center = x
    out = 0
    for idx in range(8):
        if not ((rule >> idx) & 1):
            continue
        l = (idx >> 2) & 1
        c = (idx >> 1) & 1
        h = idx & 1
        m = mask
        m &= left if l else (~left & mask)
        m &= center if c else (~center & mask)
        m &= right if h else (~right & mask)
        out |= m
    return out


def shift_int(x: int, shift: int, n: int) -> int:
    """``shift_int(x, s, n)[i] = x[(i-s) mod n]`` (patterns move right for s>0)."""
    mask = (1 << n) - 1
    shift %= n
    x &= mask
    if shift == 0:
        return x
    return ((x << shift) | (x >> (n - shift))) & mask


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_json(obj) -> str:
    return closure_core.canonical_json(obj)


def sha256_json(obj) -> str:
    return closure_core.sha256_json(obj)


def affine_representation(rule: int) -> Optional[Dict[str, int]]:
    """Return affine coefficients if ``f`` is affine over GF(2), else ``None``.

    ``f(l,c,h) = a0 XOR (al & l) XOR (ac & c) XOR (ah & h)``.  Checked on all
    eight local inputs; exact and exhaustive for radius-one ECA rules.
    """
    for a0 in (0, 1):
        for al in (0, 1):
            for ac in (0, 1):
                for ah in (0, 1):
                    ok = True
                    for l in (0, 1):
                        for c in (0, 1):
                            for h in (0, 1):
                                val = a0 ^ (al & l) ^ (ac & c) ^ (ah & h)
                                if val != rule_output(rule, l, c, h):
                                    ok = False
                                    break
                            if not ok:
                                break
                        if not ok:
                            break
                    if ok:
                        return {
                            "constant": a0,
                            "left": al,
                            "center": ac,
                            "right": ah,
                        }
    return None


# ---------------------------------------------------------------------------
# Background orbit census (general temporal cycles on minimal period p)
# ---------------------------------------------------------------------------


def _cycle_decomposition(rule: int, p: int) -> Dict[str, int]:
    """Enumerate every cycle of ``F_R`` on the ``2**p`` ring states."""
    n_states = 1 << p
    nxt = [fast_ring_step(x, rule, p) for x in range(n_states)]
    visited = bytearray(n_states)
    cycles: List[List[int]] = []
    for start in range(n_states):
        if visited[start]:
            continue
        path: List[int] = []
        pos: Dict[int, int] = {}
        cur = start
        while not visited[cur] and cur not in pos:
            pos[cur] = len(path)
            path.append(cur)
            cur = nxt[cur]
        if not visited[cur] and cur in pos:
            cycles.append(path[pos[cur]:])
        for node in path:
            visited[node] = 1
    minimal_period_p = 0
    censored_long = 0
    censored_long_cycles: List[List[str]] = []
    accepted: List[List[str]] = []
    for cyc in cycles:
        words = [closure_core.int_to_word(x, p) for x in cyc]
        if any(closure_core.minimal_spatial_period(w) != p for w in words):
            continue
        minimal_period_p += 1
        if len(cyc) > int(SCAN_CAPS["L_max"]):
            censored_long += 1
            if len(censored_long_cycles) < 8:
                censored_long_cycles.append(words)
            continue
        accepted.append(words)
    return {
        "states_enumerated": n_states,
        "cycles_total": len(cycles),
        "cycles_minimal_spatial_period_p": minimal_period_p,
        "cycles_censored_temporal_period_gt_L_max": censored_long,
        "accepted_cycle_words": accepted,
        "censored_long_examples": censored_long_cycles,
    }


def census_backgrounds(
    rule: int,
    p_max: Optional[int] = None,
    L_max: Optional[int] = None,
) -> Dict[str, object]:
    """Rule-derived census of periodic background orbits up to ``p_max``.

    Every cycle of ``F_R`` on the ``2**p`` states of spatial period ``p`` is
    enumerated for ``1 <= p <= p_max``; cycles whose words all have minimal
    spatial period exactly ``p`` and minimal temporal period ``<= L_max`` are
    canonicalized by A1 ``core.canonicalize_background_orbit`` (uniform
    spatial rotation and temporal origin shift) and deduplicated by the
    canonical orbit SHA-256.  Orbits are ordered deterministically by
    ``(p, canonical_words)``.
    """
    p_max = int(SCAN_CAPS["p_max"] if p_max is None else p_max)
    L_max = int(SCAN_CAPS["L_max"] if L_max is None else L_max)
    orbits_by_sha: Dict[str, Dict] = {}
    stats = {
        "p_max": p_max,
        "L_max": L_max,
        "states_enumerated": 0,
        "cycles_total": 0,
        "cycles_minimal_spatial_period_p": 0,
        "cycles_censored_temporal_period_gt_L_max": 0,
        "candidate_cycle_words_checked": 0,
        "canonicalization_failures": 0,
        "censored_long_examples": [],
    }
    for p in range(1, p_max + 1):
        dec = _cycle_decomposition(rule, p)
        stats["states_enumerated"] += int(dec["states_enumerated"])
        stats["cycles_total"] += int(dec["cycles_total"])
        stats["cycles_minimal_spatial_period_p"] += int(
            dec["cycles_minimal_spatial_period_p"]
        )
        stats["cycles_censored_temporal_period_gt_L_max"] += int(
            dec["cycles_censored_temporal_period_gt_L_max"]
        )
        if len(stats["censored_long_examples"]) < 8:
            add = dec["censored_long_examples"][: 8 - len(stats["censored_long_examples"])]
            stats["censored_long_examples"].extend(add)
        for words in dec["accepted_cycle_words"]:
            stats["candidate_cycle_words_checked"] += 1
            try:
                bg = closure_core.canonicalize_background_orbit(rule, words)
            except ValueError:
                stats["canonicalization_failures"] += 1
                continue
            orbits_by_sha.setdefault(bg["canonical_sha256"], bg)
    orbits = sorted(
        orbits_by_sha.values(),
        key=lambda bg: (int(bg["p"]), tuple(bg["canonical_words"])),
    )
    for bg in orbits:
        bg["signed_shift"] = (
            None
            if bg.get("shift_s") is None
            else (
                int(bg["shift_s"])
                if 2 * int(bg["shift_s"]) <= int(bg["p"])
                else int(bg["shift_s"]) - int(bg["p"])
            )
        )
    stats["orbits_total"] = len(orbits)
    stats["pure_shift_orbits"] = sum(1 for bg in orbits if bg["pure_shift"])
    stats["general_temporal_cycle_orbits"] = sum(
        1 for bg in orbits if not bg["pure_shift"]
    )
    stats["orbits_sha256"] = sha256_json(
        [
            {
                "canonical_sha256": bg["canonical_sha256"],
                "p": bg["p"],
                "L": bg["L"],
                "canonical_words": bg["canonical_words"],
                "pure_shift": bg["pure_shift"],
                "shift_s": bg["shift_s"],
            }
            for bg in orbits
        ]
    )
    return {"rule": rule, "stats": stats, "orbits": orbits}


# ---------------------------------------------------------------------------
# Bounded species discovery and alignment extraction
# ---------------------------------------------------------------------------


def background_rows_fast(background: Dict, n: int, horizon: int) -> List[int]:
    if n % int(background["p"]) != 0:
        raise ValueError("ring width must be a multiple of background period")
    words = background["canonical_words"]
    period = int(background["L"])
    return [
        closure_core.word_to_int(words[t % period], n) for t in range(horizon + 1)
    ]


def _species_sort_key(rep: Dict) -> Tuple[object, ...]:
    return (
        int(rep["temporal_period_q"]),
        int(rep["minimal_window_width"]),
        abs(int(rep["displacement_d"])),
        int(rep["displacement_d"]),
        str(rep["id"]),
    )


def scan_species_on_background(
    rule: int,
    background: Dict,
    scan_caps: Optional[Dict[str, object]] = None,
    allow_reflection: bool = False,
) -> Dict[str, object]:
    """Bounded seed scan for rigid localized defect species on one background.

    For every seed word of length ``1..seed_len_max`` and every placement
    residue ``0..p-1`` the seed replaces a block of the background row at
    ``t = 0``; the exact ring trajectory is simulated for ``horizon`` steps
    with ``fast_ring_step`` and checked by A1 ``collision.find_rigid_cycle``
    (rigid translation ``D_{t+q} = shift_d(D_t)`` with span ``<= span_max`` and
    at least ``min_checks`` consecutive checks).  Accepted trajectories are
    canonicalized with A1 ``core.canonicalize_species``; duplicate discoveries
    increment ``occurrences`` and are checked for exact canonical agreement.
    """
    caps = dict(SCAN_CAPS if scan_caps is None else scan_caps)
    p = int(background["p"])
    ring_width_min = int(caps["ring_width_min"])
    n = p * ((ring_width_min + p - 1) // p)
    center = (n // 2 // p) * p
    horizon = int(caps["horizon"])
    b_rows = background_rows_fast(background, n, horizon)
    base = b_rows[0]
    species: Dict[str, Dict[str, object]] = {}
    seeds_tested = 0
    seeds_accepted = 0
    patch_consistency_failures = 0
    t0_max_raw = caps.get("t0_max")
    t0_max = None if t0_max_raw in (None, "full") else int(t0_max_raw)
    for length in range(1, int(caps["seed_len_max"]) + 1):
        for offset in range(p):
            pos = center + offset
            block_mask = ((1 << length) - 1) << pos
            bg_block = (base >> pos) & ((1 << length) - 1)
            for bits in range(1 << length):
                if bits == bg_block:
                    continue
                seeds_tested += 1
                init = (base & ~block_mask) | (bits << pos)
                cur = init
                d_rows = [init ^ base]
                for t in range(horizon):
                    cur = fast_ring_step(cur, rule, n)
                    d_rows.append(cur ^ b_rows[t + 1])
                found = closure_collision.find_rigid_cycle(
                    d_rows,
                    n,
                    int(caps["q_max"]),
                    int(caps["min_checks"]),
                    int(caps["span_max"]),
                    t0_max=t0_max,
                )
                if found is None:
                    continue
                seeds_accepted += 1
                rep = closure_core.canonicalize_species(
                    rule=rule,
                    background=background,
                    q=int(found["q"]),
                    d=int(found["d"]),
                    shapes=found["shapes"],
                    steps=found["steps"],
                    allow_reflection=allow_reflection,
                )
                sid = str(rep["id"])
                if sid not in species:
                    species[sid] = {
                        "rep": rep,
                        "occurrences": 1,
                        "first_hit": {
                            "seed_len": length,
                            "seed_bits_int": bits,
                            "seed_offset": offset,
                            "t0": int(found["t0"]),
                            "q": int(found["q"]),
                            "d": int(found["d"]),
                            "block_start_position": pos,
                        },
                    }
                else:
                    rec = species[sid]
                    rec["occurrences"] = int(rec["occurrences"]) + 1
                    if canonical_json(
                        closure_core.species_canonical_payload(rep)
                    ) != canonical_json(
                        closure_core.species_canonical_payload(rec["rep"])
                    ):
                        patch_consistency_failures += 1
    return {
        "rule": rule,
        "background_canonical_sha256": background["canonical_sha256"],
        "ring_width": n,
        "center": center,
        "caps": {
            "ring_width_min": ring_width_min,
            "ring_width": n,
            "seed_len_max": int(caps["seed_len_max"]),
            "horizon": horizon,
            "q_max": int(caps["q_max"]),
            "min_checks": int(caps["min_checks"]),
            "span_max": int(caps["span_max"]),
            "t0_max": caps.get("t0_max", "full"),
            "allow_reflection": bool(allow_reflection),
        },
        "seeds_tested": seeds_tested,
        "seeds_accepted": seeds_accepted,
        "species_count": len(species),
        "patch_consistency_failures": patch_consistency_failures,
        "species": species,
    }


def valid_alignments(
    rule: int,
    background: Dict,
    rep: Dict,
    ring_width: int,
    steps: int = 16,
) -> Dict[str, object]:
    """Exact placements ``(phase, anchor_residue)`` realizing the species cycle.

    A placement is valid iff the initial defect template ``shapes[phase]`` at an
    anchor with residue ``anchor_residue mod p`` on the canonical background
    row ``B_0`` evolves for ``steps`` steps exactly as
    ``shapes[(phase+t) mod q]`` translated by the canonical anchor steps.
    """
    p = int(background["p"])
    q = int(rep["temporal_period_q"])
    shapes = rep["canonical_shape_cycle"]
    anchor_steps = rep["canonical_anchor_steps"]
    b_rows = background_rows_fast(background, ring_width, steps)
    center = (ring_width // 2 // p) * p
    out: List[Dict[str, int]] = []
    checks = 0
    for phase in range(q):
        for residue in range(p):
            anchor = center + residue
            x = b_rows[0] ^ closure_collision.template_mask(
                shapes, phase, anchor, ring_width
            )
            ok = True
            at = anchor
            ph = phase
            for t in range(steps + 1):
                checks += 1
                expected = closure_collision.template_mask(
                    shapes, ph, at, ring_width
                )
                if (x ^ b_rows[t]) != expected:
                    ok = False
                    break
                if t < steps:
                    x = fast_ring_step(x, rule, ring_width)
                    at += int(anchor_steps[ph])
                    ph = (ph + 1) % q
            if ok:
                out.append({"phase": phase, "anchor_residue": residue})
    out.sort(key=lambda a: (int(a["phase"]), int(a["anchor_residue"])))
    return {"alignments": out, "checks": checks, "steps": steps}


def species_record(rep: Dict, occurrences: int, first_hit: Dict) -> Dict:
    return {
        "id": rep["id"],
        "q": int(rep["temporal_period_q"]),
        "d": int(rep["displacement_d"]),
        "reduced_velocity": rep["reduced_velocity"],
        "minimal_window_width": int(rep["minimal_window_width"]),
        "defect_cells_max": max(len(sh) for sh in rep["canonical_shape_cycle"]),
        "canonical_shape_cycle": [
            list(sh) for sh in rep["canonical_shape_cycle"]
        ],
        "canonical_anchor_steps": [int(x) for x in rep["canonical_anchor_steps"]],
        "canonical_sha256": closure_core.species_sha256(rep),
        "occurrences": int(occurrences),
        "first_hit": first_hit,
    }


def select_primary_background(
    rule: int,
    census: Dict[str, object],
    scan_caps: Optional[Dict[str, object]] = None,
    allow_reflection: bool = False,
) -> Dict[str, object]:
    """Scan up to ``backgrounds_scan_max`` orbits and select the primary one.

    Score key: ``(velocity_class_count, species_count, -p, -ord(canonical_words))``.
    Velocity classes are reduced rational lab velocities ``d/q``.  This prefers
    backgrounds that support multiple velocity classes (so pairwise collisions
    are possible) and then species-rich backgrounds; ties break by smaller
    spatial period and lexicographically smaller canonical word cycle (encoded
    as negated character codes so that the larger tuple is the smaller word).
    A rule with zero species on every scanned orbit keeps the smallest orbit as
    its declared primary background.
    """
    caps = dict(SCAN_CAPS if scan_caps is None else scan_caps)
    orbits = list(census["orbits"])
    scan_orbits = orbits[: int(caps["backgrounds_scan_max"])]
    rows: List[Dict] = []
    best = None
    for bg in scan_orbits:
        scan = scan_species_on_background(
            rule, bg, caps, allow_reflection=allow_reflection
        )
        vel_classes = sorted(
            {
                rep["reduced_velocity"]
                for rec in scan["species"].values()
                for rep in [rec["rep"]]
            }
        )
        score = (
            len(vel_classes),
            int(scan["species_count"]),
            -int(bg["p"]),
            tuple(
                -ord(ch)
                for word in bg["canonical_words"]
                for ch in str(word)
            ),
        )
        row = {
            "p": int(bg["p"]),
            "L": int(bg["L"]),
            "pure_shift": bool(bg["pure_shift"]),
            "shift_s": bg.get("shift_s"),
            "signed_shift": bg.get("signed_shift"),
            "canonical_words": list(bg["canonical_words"]),
            "canonical_sha256": bg["canonical_sha256"],
            "species_count": int(scan["species_count"]),
            "velocity_class_count": len(vel_classes),
            "velocity_classes": vel_classes,
            "seeds_tested": int(scan["seeds_tested"]),
            "seeds_accepted": int(scan["seeds_accepted"]),
            "patch_consistency_failures": int(scan["patch_consistency_failures"]),
        }
        rows.append(row)
        if best is None or score > best["score"]:
            best = {
                "score": score,
                "background": bg,
                "scan": scan,
                "velocity_classes": vel_classes,
            }
    if best is None:
        raise ValueError(f"rule {rule} has no background orbit under declared caps")
    scan = best["scan"]
    bg = best["background"]
    species = scan["species"]
    alignments: Dict[str, List[Dict]] = {}
    alignment_checks = 0
    for sid in sorted(species):
        rep = species[sid]["rep"]
        al = valid_alignments(
            rule,
            bg,
            rep,
            int(scan["ring_width"]),
            steps=max(16, int(rep["temporal_period_q"]) + 2),
        )
        alignments[sid] = al["alignments"]
        alignment_checks += int(al["checks"])
    return {
        "rule": rule,
        "background_scan": rows,
        "backgrounds_scanned": len(scan_orbits),
        "backgrounds_skipped": len(orbits) - len(scan_orbits),
        "primary_background": {
            "p": int(bg["p"]),
            "L": int(bg["L"]),
            "pure_shift": bool(bg["pure_shift"]),
            "shift_s": bg.get("shift_s"),
            "signed_shift": bg.get("signed_shift"),
            "canonical_words": list(bg["canonical_words"]),
            "canonical_sha256": bg["canonical_sha256"],
        },
        "primary_score": {
            "velocity_class_count": int(best["score"][0]),
            "species_count": int(best["score"][1]),
            "negative_p": int(best["score"][2]),
            "velocity_classes": best["velocity_classes"],
        },
        "scan": scan,
        "species": species,
        "alignments": alignments,
        "ring_width": int(scan["ring_width"]),
        "alignment_validity_checks": alignment_checks,
        "allow_reflection": bool(allow_reflection),
    }


# ---------------------------------------------------------------------------
# Exact rational linear algebra / conservation
# ---------------------------------------------------------------------------


def rational_nullspace(
    rows: Sequence[Sequence[Fraction]], n_vars: int
) -> Dict[str, object]:
    """Exact RREF nullspace of ``A x = 0`` over Q."""
    mat = [[Fraction(x) for x in row] for row in rows]
    for row in mat:
        if len(row) != n_vars:
            raise ValueError("row width must equal n_vars")
    n_rows = len(mat)
    pivot_cols: List[int] = []
    r = 0
    for c in range(n_vars):
        pivot = None
        for i in range(r, n_rows):
            if mat[i][c] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        mat[r], mat[pivot] = mat[pivot], mat[r]
        pv = mat[r][c]
        mat[r] = [x / pv for x in mat[r]]
        for i in range(n_rows):
            if i != r and mat[i][c] != 0:
                factor = mat[i][c]
                mat[i] = [a - factor * b for a, b in zip(mat[i], mat[r])]
        pivot_cols.append(c)
        r += 1
        if r == n_rows:
            break
    free_cols = [c for c in range(n_vars) if c not in pivot_cols]
    basis: List[List[Fraction]] = []
    for f in free_cols:
        vec = [Fraction(0) for _ in range(n_vars)]
        vec[f] = Fraction(1)
        for i, pcol in enumerate(pivot_cols):
            vec[pcol] = -mat[i][f]
        basis.append(vec)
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


def exact_multiset_conservation(
    reaction_table: Dict[str, Dict],
    species_ids: Sequence[str],
    caps: Optional[Dict] = None,
) -> Dict[str, object]:
    """Multiplicity-aware exact rational conservation nullspace.

    Equations are ``sum_s count_out(s) - count_in(s) = 0`` on resolved rows
    only, using the left ``incoming`` list and the right outgoing multiset
    ``outgoing_known + [emergent_id]`` (multiplicity preserved).  Included to
    cross-check A1 ``language.compute_conservation_basis`` (whose
    ``outgoing_species`` field deduplicates repeated product ids).
    """
    ids = sorted(species_ids)
    idx = {sid: i for i, sid in enumerate(ids)}
    rows: List[List[Fraction]] = []
    excluded_unresolved = 0
    excluded_foreign = 0
    excluded_uncatalogued = 0
    for kstr in sorted(reaction_table):
        entry = reaction_table[kstr]
        kind = entry["outcome_kind"]
        if kind == "unresolved":
            excluded_unresolved += 1
            continue
        if kind == "foreign":
            excluded_foreign += 1
            continue
        if kind not in closure_language.RESOLVED_KINDS:
            raise ValueError(f"unknown outcome_kind {kind!r}")
        incoming = [str(s) for s in entry.get("incoming", [])]
        outgoing = [str(s) for s in entry.get("outgoing_known", [])]
        if kind == "emergent_resolved" and entry.get("emergent_id") is not None:
            outgoing.append(str(entry["emergent_id"]))
        if any(s not in idx for s in incoming) or any(
            s not in idx for s in outgoing
        ):
            excluded_uncatalogued += 1
            continue
        vec = [Fraction(0) for _ in ids]
        for sid in incoming:
            vec[idx[sid]] -= 1
        for sid in outgoing:
            vec[idx[sid]] += 1
        rows.append(vec)
    ns = rational_nullspace(rows, len(ids))
    out = {
        "field": "Q_exact_rational",
        "variables": ids,
        "equations": len(rows),
        "rank": ns["rank"],
        "nullity": ns["nullity"],
        "pivot_variables": ns["pivot_variables"],
        "free_variables": ns["free_variables"],
        "basis_vectors": ns["basis_vectors"],
        "verification": ns["verification"],
        "excluded": {
            "unresolved": excluded_unresolved,
            "foreign": excluded_foreign,
            "uncatalogued": excluded_uncatalogued,
        },
        "scope": "exact multiplicity-aware nullspace on the declared resolved reaction subtable only",
    }
    if caps is not None:
        out["caps_sha256"] = sha256_json(caps)
    return out


def basis_vector_check(
    basis_vectors: Sequence[Sequence[str]],
    reaction_table: Dict[str, Dict],
    species_ids: Sequence[str],
) -> Dict[str, int]:
    """Verify every declared exact rational basis vector on every resolved row."""
    ids = sorted(species_ids)
    idx = {sid: i for i, sid in enumerate(ids)}
    vecs = [[Fraction(x) for x in b] for b in basis_vectors]
    checks = 0
    failures = 0
    for kstr in sorted(reaction_table):
        entry = reaction_table[kstr]
        kind = entry["outcome_kind"]
        if kind not in closure_language.RESOLVED_KINDS:
            continue
        incoming = [str(s) for s in entry.get("incoming", [])]
        outgoing = [str(s) for s in entry.get("outgoing_known", [])]
        if kind == "emergent_resolved" and entry.get("emergent_id") is not None:
            outgoing.append(str(entry["emergent_id"]))
        if any(s not in idx for s in incoming) or any(
            s not in idx for s in outgoing
        ):
            continue
        row = [Fraction(0) for _ in ids]
        for sid in incoming:
            row[idx[sid]] -= 1
        for sid in outgoing:
            row[idx[sid]] += 1
        for vec in vecs:
            checks += 1
            if sum(a * b for a, b in zip(row, vec)) != 0:
                failures += 1
    return {"checks": checks, "failures": failures}
