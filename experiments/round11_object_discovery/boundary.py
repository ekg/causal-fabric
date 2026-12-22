"""Exact moving-window boundary transducers, certificates and adversarial tables.

The moving window of an object certificate has width ``w``, temporal period
``q`` and displacement ``d`` per ``q`` lab steps (causal ``|d| <= q``).  At
block times ``t = k*q`` the window start is ``a_t = a_0 + d*k``.  The exact
causal interface for one block step is the set of old-row cells in the
backward cone of ``W_{t+q}`` outside ``W_t``:

* relative offsets ``d-q .. -1`` (``q-d`` left/trailing bits), and
* relative offsets ``w .. d+w+q-1`` (``q+d`` right/leading bits),

for ``2*q`` external input bits total.  The block transition applies the local
rule ``q`` times to the finite row spanning ``[d-q, d+w+q-1]`` (length
``w + 2*q``) with the window bits supplied by the state and the remaining bits
by the input; the shrinking row yields exactly the new ``w``-bit window word.
The state readout is the current window word (``w`` output ports).

Minimisation, cost profiles, sensor/actuator/memory extraction, persistent
modes and environmental dependency use the exact Round-9 definitions in
``experiments.round9_object_theory.transducers`` (self-contained exact finite
Mealy partition refinement, no floating point).
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any, Dict, List, Optional, Sequence, Tuple

from experiments.round9_object_theory import transducers as r9tr

from . import ca
from . import discovery as disc


# ---------------------------------------------------------------------------
# Exact block-step transducer
# ---------------------------------------------------------------------------


def external_offsets_for_block(w: int, q: int, d: int) -> List[int]:
    """Relative old-row offsets outside ``W_t`` needed for ``W_{t+q}``."""
    if w < 1 or q < 1:
        raise ValueError("w >= 1 and q >= 1 required")
    if abs(d) > q:
        raise ValueError("causal interface requires |d| <= q")
    left = list(range(d - q, 0))
    right = list(range(w, d + w + q))
    offsets = left + right
    if len(offsets) != 2 * q:
        raise RuntimeError("block interface must have 2*q external offsets")
    return offsets


def build_block_machine(
    rule: int, w: int, q: int, d: int, output_mode: str = "window"
) -> r9tr.Mealy:
    """Full-state Mealy machine on all ``2**w`` window words."""
    offsets = external_offsets_for_block(w, q, d)
    offset_index = {off: idx for idx, off in enumerate(offsets)}
    input_ports = tuple(f"ext_{off}" for off in offsets)
    if output_mode == "window":
        output_ports = tuple(f"win_{j}" for j in range(w))
    elif output_mode == "edges":
        output_ports = ("edge",) if w == 1 else ("edge_L", "edge_R")
    else:
        raise ValueError("output_mode must be 'window' or 'edges'")
    n_states = 1 << w
    n_inputs = 1 << len(offsets)
    span = w + 2 * q
    start = d - q
    delta: List[List[int]] = []
    lam: List[List[int]] = []
    for state in range(n_states):
        if output_mode == "window":
            out = state
        elif w == 1:
            out = state & 1
        else:
            out = (state & 1) | (((state >> (w - 1)) & 1) << 1)
        drow: List[int] = []
        for u in range(n_inputs):
            ext = [0] * span
            for j in range(span):
                off = start + j
                if 0 <= off < w:
                    ext[j] = (state >> off) & 1
                else:
                    ext[j] = (u >> offset_index[off]) & 1
            nxt = ca.shrink_row(ext, rule, q)
            nstate = 0
            for j, bit in enumerate(nxt):
                nstate |= bit << j
            drow.append(nstate)
        delta.append(drow)
        lam.append([out] * n_inputs)
    return r9tr.make_mealy(
        n_states,
        input_ports,
        output_ports,
        delta,
        lam,
        initial=tuple(range(n_states)),
    )


def restrict_reachable(T: r9tr.Mealy, init_word: int) -> Dict[str, Any]:
    """Restrict ``T`` to states reachable from ``init_word`` and remap."""
    seen = {init_word}
    queue = [init_word]
    idx = 0
    while idx < len(queue):
        s = queue[idx]
        idx += 1
        for u in range(T.n_inputs):
            nxt = T.delta[s][u]
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    words = sorted(seen)
    word_to_idx = {w: i for i, w in enumerate(words)}
    delta = []
    lam = []
    for w in words:
        delta.append([word_to_idx[T.delta[w][u]] for u in range(T.n_inputs)])
        lam.append([T.lam[w][u] for u in range(T.n_inputs)])
    Traw = r9tr.make_mealy(
        len(words),
        T.input_ports,
        T.output_ports,
        delta,
        lam,
        initial=tuple(range(len(words))),
    )
    return {
        "machine": Traw,
        "words": words,
        "word_to_index": word_to_idx,
        "init_word": init_word,
        "init_index": word_to_idx[init_word],
        "reachable_count": len(words),
    }


def machine_summary(
    Tfull: r9tr.Mealy,
    reach: Dict[str, Any],
    max_inline_entries: int = 1024,
) -> Dict[str, Any]:
    """Exact minimal summary of a reachable machine under Round-9 definitions."""
    Traw = reach["machine"]
    part, rounds = r9tr.eventual_partition(Traw)
    Tmin = r9tr.quotient_machine(Traw, part)
    profile = r9tr.cost_profile(Traw)
    # Exact quotient-congruence certificate: for every raw state/input the
    # quotient transition and output agree with the raw machine.  Together
    # with the stabilized eventual partition this is the exact finite-state
    # minimal-realization certificate (no expensive bounded behavior tree).
    congruence_checks = 0
    congruence_failures = 0
    for q_raw in range(Traw.n_states):
        c = part[q_raw]
        for u in range(Traw.n_inputs):
            congruence_checks += 1
            q_next = Traw.delta[q_raw][u]
            if Tmin.delta[c][u] != part[q_next]:
                congruence_failures += 1
            if Tmin.lam[c][u] != Traw.lam[q_raw][u]:
                congruence_failures += 1
    equiv = congruence_failures == 0
    entries = Tmin.n_states * Tmin.n_inputs
    machine_blob = {
        "n_states": Tmin.n_states,
        "input_ports": list(Tmin.input_ports),
        "output_ports": list(Tmin.output_ports),
        "delta": [list(row) for row in Tmin.delta],
        "lam": [list(row) for row in Tmin.lam],
        "initial": list(Tmin.initial),
    }
    summary: Dict[str, Any] = {
        "full_state_space": Tfull.n_states,
        "reachable_states": reach["reachable_count"],
        "reachable_words": list(reach["words"])
        if reach["reachable_count"] <= 64
        else None,
        "reachable_words_sha256": ca.sha256_json(reach["words"]),
        "input_ports": list(Traw.input_ports),
        "output_ports": list(Traw.output_ports),
        "input_bits_per_block": Traw.n_in,
        "output_bits": Traw.n_out,
        "minimal_states": Tmin.n_states,
        "state_bits": ca.ceil_log2(Tmin.n_states),
        "refinement_rounds": rounds,
        "eventual_partition_raw": list(part),
        "quotient_behaviorally_equivalent": equiv,
        "quotient_congruence_checks": congruence_checks,
        "quotient_congruence_failures": congruence_failures,
        "profile": profile,
        "minimal_machine_sha256": ca.sha256_json(machine_blob),
        "minimal_machine": machine_blob if entries <= max_inline_entries else None,
        "minimal_machine_truncated": entries > max_inline_entries,
        "initial_word_class": part[reach["init_index"]],
    }
    summary["_Traw"] = Traw
    summary["_Tmin"] = Tmin
    summary["_part"] = part
    return summary


def block_machine_summary(
    rule: int,
    w: int,
    q: int,
    d: int,
    init_word: int,
    output_mode: str = "window",
    max_inline_entries: int = 1024,
) -> Dict[str, Any]:
    Tfull = build_block_machine(rule, w, q, d, output_mode=output_mode)
    reach = restrict_reachable(Tfull, init_word)
    return machine_summary(Tfull, reach, max_inline_entries=max_inline_entries)


def strip_private(summary: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in summary.items() if not k.startswith("_")}


# ---------------------------------------------------------------------------
# Full-state / defect translation grids
# ---------------------------------------------------------------------------


def full_state_translation_grid(
    xs: Sequence[int],
    n: int,
    q_max: int,
    d_abs_max: int,
    horizon: int,
) -> Dict[str, Any]:
    """Exact scan of ``(q, d)`` with ``X_{t+q} = shift_d(X_t)``."""
    checks = 0
    valid: List[Dict[str, int]] = []
    for q in range(1, q_max + 1):
        if horizon - q < 0:
            continue
        for d in range(-d_abs_max, d_abs_max + 1):
            ok = True
            for t in range(0, horizon - q + 1):
                checks += 1
                if ca.shift_int(xs[t], d, n) != xs[t + q]:
                    ok = False
                    break
            if ok:
                valid.append({"q": q, "d": d})
    valid.sort(key=lambda row: (row["q"], abs(row["d"]), row["d"]))
    return {
        "q_max": q_max,
        "d_abs_max": d_abs_max,
        "horizon": horizon,
        "checks": checks,
        "valid_pairs": valid,
        "minimal_pair": valid[0] if valid else None,
    }


def defect_translation_grid(
    defects: Sequence[int],
    n: int,
    q_max: int,
    horizon: int,
) -> Dict[str, Any]:
    """Exact scan of ``(q, d)`` with ``D_{t+q} = shift_d(D_t)`` (|d| <= q)."""
    checks = 0
    valid: List[Dict[str, int]] = []
    for q in range(1, q_max + 1):
        if horizon - q < 0:
            continue
        for d in range(-q, q + 1):
            ok = True
            for t in range(0, horizon - q + 1):
                checks += 1
                if ca.shift_int(defects[t], d, n) != defects[t + q]:
                    ok = False
                    break
            if ok:
                valid.append({"q": q, "d": d})
    valid.sort(key=lambda row: (row["q"], abs(row["d"]), row["d"]))
    return {
        "q_max": q_max,
        "horizon": horizon,
        "checks": checks,
        "valid_pairs": valid,
        "minimal_pair": valid[0] if valid else None,
    }


# ---------------------------------------------------------------------------
# Frame-width table
# ---------------------------------------------------------------------------


def _balanced_schedule_offsets(num: int, den: int, horizon: int) -> List[int]:
    """Canonical balanced frame offsets ``floor(num*t/den)`` for t=0..horizon."""
    return [(num * t) // den for t in range(horizon + 1)]


def frame_width_table(
    defects: Sequence[int],
    horizons: Sequence[int],
    velocity_grid: Sequence[str],
    object_velocity: Tuple[int, int],
) -> Dict[str, Any]:
    """Required window width to contain the whole defect under declared frames."""
    max_h = max(horizons)
    supports = [
        ca.support_offsets(defects[t]) if defects[t] else () for t in range(max_h + 1)
    ]
    velocities: List[Fraction] = [Fraction(v) for v in velocity_grid]
    obj_frac = Fraction(object_velocity[0], object_velocity[1])
    if obj_frac not in velocities:
        velocities.append(obj_frac)
    causal = [v for v in velocities if abs(v) <= 1]
    inadmissible = [
        {"velocity": ca.rational_string(v.numerator, v.denominator)}
        for v in velocities
        if abs(v) > 1
    ]
    table: Dict[str, Dict[str, int]] = {}
    for frac in causal:
        num, den = frac.numerator, frac.denominator
        offsets = _balanced_schedule_offsets(num, den, max_h)
        row: Dict[str, int] = {}
        for T in horizons:
            lo = None
            hi = None
            for t in range(T + 1):
                if not supports[t]:
                    continue
                mn = supports[t][0] - offsets[t]
                mx = supports[t][-1] - offsets[t]
                lo = mn if lo is None else min(lo, mn)
                hi = mx if hi is None else max(hi, mx)
            if lo is None or hi is None:
                row[str(T)] = 0
            else:
                row[str(T)] = hi - lo + 1
        table[ca.rational_string(num, den)] = row
    return {
        "velocity_grid": [ca.rational_string(v.numerator, v.denominator) for v in causal],
        "inadmissible_velocity_requests": inadmissible,
        "horizons": list(horizons),
        "width_by_velocity_and_horizon": table,
        "object_velocity": ca.rational_string(obj_frac.numerator, obj_frac.denominator),
        "frame_schedule": "a_t = a_0 + floor(num*t/den) (canonical balanced schedule)",
    }


# ---------------------------------------------------------------------------
# Certificate plus adversarial alternatives
# ---------------------------------------------------------------------------


def build_object_certificate(
    rule: int,
    background: Dict[str, Any],
    species_row: Dict[str, Any],
    cert_caps: Optional[Dict[str, Any]] = None,
    object_caps: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build exact object certificate and adversarial alternative tables."""
    cert_caps = dict(disc.CERT_CAPS if cert_caps is None else cert_caps)
    object_caps = dict(disc.OBJECT_CAPS if object_caps is None else object_caps)
    p = background["p"]
    L = background["L"]
    seq = background["sequence_ints"]
    first = species_row["first_hit"]
    q = int(first["q"])
    d = int(first["d"])
    t0 = int(first["t0"])
    length = int(first["seed_len"])
    offset = int(first["seed_offset"])
    bits = int(first["seed_bits_int"])

    n = disc.ring_width_for_background(background, object_caps["target_ring_width"])
    center = (n // 2 // p) * p
    T = int(cert_caps["horizon"])
    # Simulate from the declared seed through t0 + T.
    base0 = ca.periodic_ring_int(seq[0], p, n)
    pos = center + offset
    mask = ((1 << length) - 1) << pos
    init_full = (base0 & ~mask) | (bits << pos)
    xs_full = [init_full]
    total_steps = t0 + T
    for _ in range(total_steps):
        xs_full.append(ca.ring_step_int(rule, n, xs_full[-1]))
    xs = xs_full[t0:t0 + T + 1]
    bases = [
        ca.periodic_ring_int(seq[(t0 + t) % L], p, n) for t in range(T + 1)
    ]
    defects = [xs[t] ^ bases[t] for t in range(T + 1)]

    support_cycle = [ca.support_offsets(defects[r]) for r in range(q)]
    win_info = disc.balanced_window_for_supports(support_cycle, q, d)
    a_star = win_info["anchor"]
    w = win_info["width"]
    offsets = win_info["offsets"]
    increments = win_info["increments"]

    def a_at(t: int) -> int:
        return a_star + (d * t) // q

    # Verify full localization and exact defect periodicity on the certificate.
    localization_checks = 0
    exterior_total = 0
    for t in range(T + 1):
        a_t = a_at(t)
        localization_checks += 1
        cells = ca.support_offsets(defects[t]) if defects[t] else ()
        for c in cells:
            if not (a_t <= c <= a_t + w - 1):
                exterior_total += 1
    if exterior_total != 0:
        raise ValueError("certificate window fails support containment")
    defect_translation_checks = 0
    defect_translation_failures = 0
    for t in range(0, T - q + 1):
        defect_translation_checks += 1
        if ca.shift_int(defects[t], d, n) != defects[t + q]:
            defect_translation_failures += 1
    if defect_translation_failures:
        raise ValueError("certificate defect translation failed")

    window_stream: List[str] = []
    for t in range(T + 1):
        a_t = a_at(t)
        window_stream.append(
            "".join(
                str((xs[t] >> ((a_t + j) % n)) & 1) for j in range(w)
            )
        )
    q_win = disc._minimal_window_period(window_stream, cert_caps.get("window_period_max", 16))
    if q_win is None:
        raise ValueError("comoving window stream has no bounded period within cap")
    window_cycle = window_stream[:q_win]
    window_cycle_canonical = disc._canonical_cycle_rotation(window_cycle)
    window_period_checks = 0
    window_period_failures = 0
    for t in range(T + 1):
        window_period_checks += 1
        if window_stream[t] != window_cycle[t % q_win]:
            window_period_failures += 1
    if window_period_failures:
        raise ValueError("comoving window port failed cycle repeat")

    # Exact minimum moving-window width for the species support cycle.
    min_width = disc.exact_min_window_width(
        support_cycle, q, d, object_caps["schedule_offset_bound"]
    )
    # Narrow-window leakage under the canonical balanced anchor (exact count).
    narrow_leakage: List[Dict[str, Any]] = []
    for w_test in range(1, w):
        count = 0
        for t in range(T + 1):
            a_t = a_at(t)
            for c in ca.support_offsets(defects[t]):
                if not (a_t <= c <= a_t + w_test - 1):
                    count += 1
        narrow_leakage.append(
            {
                "width": w_test,
                "exterior_defect_cells_canonical_alignment": count,
            }
        )

    # Full-state and defect translation grids.
    full_grid = full_state_translation_grid(
        xs,
        n,
        cert_caps["full_state_q_max"],
        cert_caps["full_state_d_abs_max"],
        T,
    )
    defect_grid = defect_translation_grid(
        defects, n, cert_caps["full_state_q_max"], T
    )

    # Ether-frame velocity accounting.
    if background["pure_shift"]:
        s_raw = int(background["s_raw"])
        s_signed = int(background["s_signed"])
        ether_raw_num = d - s_raw * q
        ether_signed_num = d - s_signed * q
        residue = ether_raw_num % p
        ether_frame = {
            "applicable": True,
            "background_shift_s_raw": s_raw,
            "background_shift_s_signed": s_signed,
            "ether_displacement_raw_num": ether_raw_num,
            "ether_displacement_signed_num": ether_signed_num,
            "ether_velocity_raw": ca.rational_string(ether_raw_num, q),
            "ether_velocity_signed": ca.rational_string(ether_signed_num, q),
            "ether_frame_residue_mod_p": residue,
            "phase_locked": residue == 0,
            "note": (
                "residue (d - s*q) mod p is invariant under s -> s mod p; "
                "raw s in 0..p-1 and signed s in (-p/2,p/2] are both reported"
            ),
        }
    else:
        ether_frame = {
            "applicable": False,
            "reason": "background_cycle_is_not_a_pure_spatial_shift",
            "background_temporal_period_p": p,
            "background_temporal_period_L": L,
            "defect_displacement_mod_p": d % p,
            "note": (
                "a temporal-cycle background has no constant spatial shift s, "
                "so no ether-frame velocity residue is defined"
            ),
        }

    # Boundary transducer for the canonical width.
    init_window_word = ca.word_to_int(window_stream[0])
    Tfull = build_block_machine(rule, w, q, d, output_mode="window")
    reach = restrict_reachable(Tfull, init_window_word)
    summary = machine_summary(
        Tfull, reach, max_inline_entries=cert_caps.get("max_transition_entries_inline", 1024)
    )
    Traw = summary.pop("_Traw")
    Tmin = summary.pop("_Tmin")
    part = summary.pop("_part")
    word_to_idx = reach["word_to_index"]

    ext_offsets = external_offsets_for_block(w, q, d)
    n_blocks = T // q
    natural_inputs: List[int] = []
    block_window_words: List[int] = []
    block_states: List[int] = []
    block_transition_checks = 0
    block_transition_failures = 0
    for k in range(0, n_blocks + 1):
        t = k * q
        a_t = a_star + d * k
        u = 0
        for j, off in enumerate(ext_offsets):
            bit = (xs[t] >> ((a_t + off) % n)) & 1
            u |= bit << j
        word = ca.word_to_int(window_stream[t])
        natural_inputs.append(u)
        block_window_words.append(word)
        idx = word_to_idx[word]
        block_states.append(idx)
        if k < n_blocks:
            block_transition_checks += 1
            if Traw.delta[idx][u] != word_to_idx[ca.word_to_int(window_stream[(k + 1) * q])]:
                block_transition_failures += 1
    if block_transition_failures:
        raise ValueError("natural trajectory violates block transducer transition")
    natural_input_constant = len(set(natural_inputs)) == 1
    natural_input_word = natural_inputs[0] if natural_input_constant else None
    accepting_classes = sorted({int(part[idx]) for idx in block_states})
    observed_mode_checks = 0
    observed_mode_failures = 0
    for k in range(n_blocks):
        c = int(part[block_states[k]])
        c_next = int(part[block_states[k + 1]])
        observed_mode_checks += 1
        if Tmin.delta[c][natural_inputs[k]] != c_next:
            observed_mode_failures += 1
    if observed_mode_failures:
        raise ValueError("observed block trajectory violates minimal quotient")

    # Extraction using exact Round-9 definitions on the reachable machine.
    sensors = r9tr.sensor_channels(Traw)
    actuators = r9tr.actuator_channels(Traw)
    memory = r9tr.memory_report(Traw)
    if natural_input_constant:
        assert natural_input_word is not None
        persistent = r9tr.persistent_report(
            Tmin, background_input=natural_input_word, zero_output=0
        )
        environment = r9tr.environment_dependency_report(
            Tmin, accepting_classes, background_input=natural_input_word
        )
        env_definition = "round9_environment_dependency_report_constant_background_input"
    else:
        persistent = {
            "background_input": None,
            "note": "natural block input is periodic, not constant",
            "natural_input_period_words": natural_inputs,
        }
        # Exact periodic-input environment certificate over observed phases.
        min_dist = None
        min_witness = None
        per_phase = []
        for k in range(n_blocks):
            c = int(part[block_states[k]])
            u_ref = natural_inputs[k]
            preserves = Tmin.delta[c][u_ref] in set(accepting_classes)
            per_phase.append({"block": k, "class": c, "u_ref": u_ref, "preserves_mode": preserves})
            for u in range(Tmin.n_inputs):
                nxt = Tmin.delta[c][u]
                if nxt not in set(accepting_classes):
                    dist = (u ^ u_ref).bit_count()
                    if min_dist is None or dist < min_dist:
                        min_dist = dist
                        min_witness = {
                            "block": k,
                            "class": c,
                            "u_ref": u_ref,
                            "u": u,
                            "next_class": nxt,
                            "hamming_distance": dist,
                        }
        environment = {
            "background_input_sequence": natural_inputs,
            "accepting_classes": accepting_classes,
            "per_block_phase": per_phase,
            "periodic_stream_preserves_mode": all(p["preserves_mode"] for p in per_phase),
            "min_disrupting_hamming_distance": min_dist,
            "min_disrupting_witness": min_witness,
        }
        env_definition = "periodic_input_phasewise_exact_equivalent"

    boundary_stream_hash = ca.sha256_json(
        {"natural_inputs": natural_inputs, "window_words": window_stream}
    )
    state_readout_hash = ca.sha256_json(window_cycle)

    # Hashes over canonical exact serializations.
    hashes = {
        "comoving_window_cycle_sha256": ca.sha256_text("\n".join(window_cycle)),
        "canonical_window_cycle_sha256": ca.sha256_text(
            "\n".join(window_cycle_canonical)
        ),
        "window_word_stream_sha256": ca.sha256_text("\n".join(window_stream)),
        "full_lab_spacetime_sha256": ca.sha256_text(
            "\n".join(ca.int_to_word(row, n) for row in xs)
        ),
        "defect_support_cycle_sha256": ca.sha256_text(
            ";".join(",".join(str(c) for c in sup) for sup in support_cycle)
        ),
        "boundary_stream_sha256": boundary_stream_hash,
        "initial_row_sha256": ca.sha256_text(ca.int_to_word(xs[0], n)),
        "minimal_machine_sha256": summary["minimal_machine_sha256"],
    }

    # ------------------------------------------------------------------
    # Adversarial alternatives: widths, anchors, velocities, frames, readout
    # ------------------------------------------------------------------
    ext_max = cert_caps.get("window_extension_max", 2)
    alt_widths = []
    w_limit = min(w + ext_max, cert_caps.get("alternative_widths_max", 9))
    for w_alt in range(1, w_limit + 1):
        # Keep the canonical anchor a_star for every alternative width; the
        # exact exterior-defect count reports any leakage.
        a0_use = a_star
        exterior = 0
        alt_words: List[str] = []
        for t in range(T + 1):
            a_t = a0_use + (d * t) // q
            for c in ca.support_offsets(defects[t]):
                if not (a_t <= c <= a_t + w_alt - 1):
                    exterior += 1
            alt_words.append(
                "".join(
                    str((xs[t] >> ((a_t + j) % n)) & 1) for j in range(w_alt)
                )
            )
        alt_qwin = disc._minimal_window_period(
            alt_words, cert_caps.get("window_period_max", 16)
        )
        init_w = ca.word_to_int(alt_words[0])
        try:
            alt_summary = strip_private(
                block_machine_summary(
                    rule,
                    w_alt,
                    q,
                    d,
                    init_w,
                    output_mode="window",
                    max_inline_entries=0,
                )
            )
        except ValueError as exc:
            alt_summary = {"error": str(exc)}
        alt_widths.append(
            {
                "width": w_alt,
                "is_canonical_width": w_alt == w,
                "exterior_defect_cells": exterior,
                "contains_whole_defect": exterior == 0,
                "window_word_period": alt_qwin,
                "reachable_states": alt_summary.get("reachable_states"),
                "minimal_states": alt_summary.get("minimal_states"),
                "state_bits": alt_summary.get("state_bits"),
                "transition_entries": alt_summary.get("profile", {}).get(
                    "transition_entries"
                ),
                "program_bits": alt_summary.get("profile", {}).get("program_bits"),
            }
        )

    anchor_alternatives = []
    for delta_a in (-2, -1, 0, 1, 2):
        a0_alt = a_star + delta_a
        exterior = 0
        alt_words = []
        for t in range(T + 1):
            a_t = a0_alt + (d * t) // q
            for c in ca.support_offsets(defects[t]):
                if not (a_t <= c <= a_t + w - 1):
                    exterior += 1
            alt_words.append(
                "".join(
                    str((xs[t] >> ((a_t + j) % n)) & 1) for j in range(w)
                )
            )
        alt_qwin = disc._minimal_window_period(
            alt_words, cert_caps.get("window_period_max", 16)
        )
        entry = {
            "anchor_shift": delta_a,
            "anchor": a0_alt,
            "exterior_defect_cells": exterior,
            "contains_whole_defect": exterior == 0,
            "window_word_period": alt_qwin,
        }
        if exterior == 0:
            try:
                alt_summary = strip_private(
                    block_machine_summary(
                        rule, w, q, d, ca.word_to_int(alt_words[0]),
                        output_mode="window", max_inline_entries=0,
                    )
                )
                entry["minimal_states"] = alt_summary["minimal_states"]
                entry["reachable_states"] = alt_summary["reachable_states"]
                entry["state_bits"] = alt_summary["state_bits"]
                entry["transition_entries"] = alt_summary["profile"][
                    "transition_entries"
                ]
                entry["program_bits"] = alt_summary["profile"]["program_bits"]
                entry["port_bundling_class"] = (
                    "same_cost"
                    if alt_summary["minimal_states"] == summary["minimal_states"]
                    and alt_summary["profile"]["transition_entries"]
                    == summary["profile"]["transition_entries"]
                    else "different_cost"
                )
            except ValueError as exc:
                entry["error"] = str(exc)
        anchor_alternatives.append(entry)

    velocity_alternatives = []
    for d_alt in range(-q, q + 1):
        mismatches = 0
        for t in range(0, T - q + 1):
            if ca.shift_int(defects[t], d_alt, n) != defects[t + q]:
                mismatches += 1
        velocity_alternatives.append(
            {
                "q": q,
                "d": d_alt,
                "velocity": ca.rational_string(d_alt, q),
                "one_period_checks": T - q + 1,
                "one_period_mismatches": mismatches,
                "valid": mismatches == 0,
            }
        )

    frames = frame_width_table(
        defects,
        cert_caps["frame_horizons"],
        cert_caps["frame_velocity_grid"],
        (d, q),
    )

    readout_alternatives = {}
    for mode in ("window", "edges"):
        ro = strip_private(
            block_machine_summary(
                rule, w, q, d, init_window_word,
                output_mode=mode, max_inline_entries=0,
            )
        )
        readout_alternatives[mode] = {
            "output_ports": ro["output_ports"],
            "output_bits": ro["output_bits"],
            "reachable_states": ro["reachable_states"],
            "minimal_states": ro["minimal_states"],
            "state_bits": ro["state_bits"],
            "transition_entries": ro["profile"]["transition_entries"],
            "program_bits": ro["profile"]["program_bits"],
            "profile": ro["profile"],
        }

    return {
        "rule": rule,
        "background": {
            "candidate_id": background.get("candidate_id"),
            "p": p,
            "L": L,
            "pure_shift": background["pure_shift"],
            "s_raw": background["s_raw"],
            "s_signed": background["s_signed"],
            "sequence_words": background["sequence_words"],
            "phase_at_certificate_time_zero": t0 % L,
        },
        "seed": {
            "seed_len": length,
            "seed_offset": offset,
            "seed_pos_absolute": pos,
            "seed_word": ca.int_to_word(bits, length),
            "seed_bits_int": bits,
            "discovery_onset_t0": t0,
            "ring_width": n,
            "seed_center": center,
            "background_phase": 0,
        },
        "initial_state": {
            "ring_width": n,
            "time_origin_lab_step": t0,
            "background_phase_at_time_zero": t0 % L,
            "initial_row_sha256": hashes["initial_row_sha256"],
            "initial_window_anchor": a_star,
            "initial_window_width": w,
            "initial_window_bits": window_stream[0],
            "initial_window_sha256": ca.sha256_text(window_stream[0]),
        },
        "object": {
            "temporal_period_q": q,
            "displacement_per_period_d": d,
            "lab_velocity": ca.rational_string(d, q),
            "lab_velocity_parts": ca.rational_parts(d, q),
            "window_schedule": "a_t = a_0 + floor(d*t/q)",
            "schedule_offsets": offsets,
            "schedule_increments": increments,
            "window_anchor_a0": a_star,
            "window_width_w": w,
            "defect_support_cycle": [list(sup) for sup in support_cycle],
            "defect_sizes_by_phase": [len(sup) for sup in support_cycle],
            "defect_spans_by_phase": [
                sup[-1] - sup[0] + 1 for sup in support_cycle
            ],
            "exterior_defect_cells_over_horizon": exterior_total,
            "localization_certificate_checks": localization_checks,
            "localization_certificate_failures": 0,
            "defect_translation_checks": defect_translation_checks,
            "defect_translation_failures": defect_translation_failures,
            "comoving_window_minimal_period": q_win,
            "comoving_window_cycle": window_cycle,
            "comoving_window_cycle_canonical_rotation": list(window_cycle_canonical),
            "window_cycle_repeat_checks": window_period_checks,
            "window_cycle_repeat_failures": window_period_failures,
            "minimal_window_width": min_width,
            "narrow_window_leakage": narrow_leakage,
        },
        "ether_frame_velocity": ether_frame,
        "translation_grids": {
            "full_state": full_grid,
            "defect_relative": defect_grid,
        },
        "boundary_transducer": {
            "definition": (
                "exact causal block-step Mealy machine on window words; state = "
                "current w-bit window word; input = external old-row cells in "
                "the backward cone of W_{t+q} outside W_t; output = current "
                "window word (state-only readout)"
            ),
            "block_lab_steps": q,
            "displacement_per_block": d,
            "causal_admissible": abs(d) <= q,
            "external_offsets": ext_offsets,
            "left_offsets": [o for o in ext_offsets if o < 0],
            "right_offsets": [o for o in ext_offsets if o >= w],
            "input_bits_per_block": len(ext_offsets),
            "output_bits": w,
            "interface_bits_per_block": len(ext_offsets) + w,
            "summary": summary,
            "natural_block_trajectory": {
                "block_count": n_blocks,
                "natural_inputs": natural_inputs,
                "natural_input_strings": [
                    ca.int_to_word(u, len(ext_offsets)) for u in natural_inputs
                ],
                "natural_input_constant": natural_input_constant,
                "natural_input_word_int": natural_input_word,
                "block_window_words": block_window_words,
                "block_window_words_string": [
                    ca.int_to_word(word, w) for word in block_window_words
                ],
                "block_accepting_classes": accepting_classes,
                "block_transition_checks": block_transition_checks,
                "block_transition_failures": block_transition_failures,
                "observed_mode_transition_checks": observed_mode_checks,
                "observed_mode_transition_failures": observed_mode_failures,
                "state_readout_cycle_sha256": state_readout_hash,
            },
            "sensors": sensors,
            "actuators": actuators,
            "memory": memory,
            "persistent": persistent,
            "environment": environment,
            "environment_definition": env_definition,
        },
        "hashes": hashes,
        "adversarial": {
            "exact_minimum_window_width": min_width,
            "narrow_window_leakage": narrow_leakage,
            "alternative_widths": alt_widths,
            "anchor_alternatives": anchor_alternatives,
            "velocity_alternatives_at_object_period": velocity_alternatives,
            "defect_translation_grid": defect_grid,
            "full_state_translation_grid": full_grid,
            "frame_width_table": frames,
            "readout_convention_alternatives": readout_alternatives,
        },
    }
