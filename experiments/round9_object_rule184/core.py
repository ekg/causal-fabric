"""Round-9 lane: constructive Rule-184 particle discovery and exact moving-region certificate.

Conventions (kept compatible with `experiments/round9_coord_horizon` and the Round-9 brief):

* ECA rule convention: ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``.
* Rule 184 (traffic rule) acts on an infinite zero-padded line: a car ``1`` moves one
  site right iff the site immediately to its right is ``0``.
* A moving window (region) is declared by ``(w, v, a)``: at time ``t`` it covers sites
  ``[a + v*t, a + v*t + w - 1]``.  Its state is the ``w``-bit word on those sites.
* Boundary model: the backward cone of the window at ``t+1`` is the set of sites at
  time ``t`` in ``[min W_{t+1} - 1, max W_{t+1} + 1]``.  The *external input* at step
  ``t`` is the restriction of the row to (backward cone) \\ W_t; all other needed bits
  are in the window state.  This is the exact causal interface of the region.
* Boundary transducer: deterministic Moore machine with state = window word, input =
  external boundary bits, transition induced by ``f_R``, declared readout = current
  window word (default) or a declared single-bit readout.
* All arithmetic is exact integer / bit operations; searches are bounded and caps are
  reported in ``data/results.json``.  No numerical tolerances are used anywhere.
"""
from __future__ import annotations

import hashlib
import itertools
from typing import Dict, Iterable, List, Sequence, Tuple

RULE_184 = 184


# ---------------------------------------------------------------------------
# Rule and exact finite-support simulation
# ---------------------------------------------------------------------------

def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """Elementary CA bit lookup ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``."""
    return (rule >> (4 * left + 2 * center + right)) & 1


def rule_truth_table(rule: int) -> List[Dict[str, int]]:
    """Truth table over all eight ``(l,c,h)`` triples in lexicographic order."""
    out = []
    for left in (0, 1):
        for center in (0, 1):
            for right in (0, 1):
                out.append(
                    {
                        "l": left,
                        "c": center,
                        "h": right,
                        "out": rule_bit(rule, left, center, right),
                    }
                )
    return out


def simulate_line(
    rule: int,
    marked_positions: Sequence[int],
    steps: int,
    background: int = 0,
) -> Dict[str, object]:
    """Exact radius-one CA evolution on an infinite line with constant background.

    Sites in ``marked_positions`` take value ``1 - background``; every other site,
    including sites outside the simulated finite range, takes value ``background``.
    The simulated range is padded by ``steps + 2`` sites on each side, which is
    strictly larger than the causal influence radius ``steps`` of any initial
    non-background site.  Therefore the returned rows are exact for the infinite
    line on the whole simulated range.
    """
    if steps < 0:
        raise ValueError("steps must be >= 0")
    if background not in (0, 1):
        raise ValueError("background must be 0 or 1")
    marked = sorted(set(int(p) for p in marked_positions))
    base_lo = marked[0] if marked else 0
    base_hi = marked[-1] if marked else 0
    pad = steps + 2
    lo = base_lo - pad
    hi = base_hi + pad
    width = hi - lo + 1
    row = [background] * width
    for p in marked:
        row[p - lo] = 1 - background
    rows = [row]
    for _ in range(steps):
        prev = rows[-1]
        nxt = [0] * width
        for idx in range(width):
            left = prev[idx - 1] if idx > 0 else background
            center = prev[idx]
            right = prev[idx + 1] if idx + 1 < width else background
            nxt[idx] = rule_bit(rule, left, center, right)
        rows.append(nxt)
    return {
        "rule": rule,
        "background": background,
        "marked_positions": marked,
        "steps": steps,
        "lo": lo,
        "hi": hi,
        "width": width,
        "rows": rows,
    }


def bit_at(sim: Dict[str, object], t: int, i: int) -> int:
    rows = sim["rows"]
    if t < 0 or t >= len(rows):  # type: ignore[arg-type]
        raise IndexError(f"time {t} outside simulated horizon {len(rows) - 1}")  # type: ignore[arg-type]
    lo = int(sim["lo"])  # type: ignore[arg-type]
    hi = int(sim["hi"])  # type: ignore[arg-type]
    if i < lo or i > hi:
        return int(sim["background"])  # type: ignore[arg-type]
    return int(rows[t][i - lo])  # type: ignore[index]


def window_word(sim: Dict[str, object], t: int, start: int, w: int) -> Tuple[int, ...]:
    return tuple(bit_at(sim, t, start + j) for j in range(w))


def word_str(word: Sequence[int]) -> str:
    return "".join("1" if b else "0" for b in word)


# ---------------------------------------------------------------------------
# Constructive discovery of rigidly moving windows from microscopic rows
# ---------------------------------------------------------------------------

def _period_of_window_trajectory(
    sim: Dict[str, object],
    onset: int,
    horizon: int,
    anchor: int,
    v: int,
    w: int,
    max_period: int,
) -> int | None:
    """Smallest ``p in [1, max_period]`` with X_{t+p}(a+v(t+p)) == X_t(a+vt).

    Returns ``None`` if no such ``p`` exists on ``[onset, horizon]``.  Window cells
    may lie outside the simulated range; ``bit_at`` returns the exact constant
    background there (the simulated range is padded by more than the causal
    influence radius of the seed, so every outside cell is background for all
    simulated times).
    """
    words = {
        t: window_word(sim, t, anchor + v * t, w)
        for t in range(onset, horizon + 1)
    }
    for p in range(1, max_period + 1):
        if p > horizon - onset:
            break
        if all(words[t] == words[t + p] for t in range(onset, horizon - p + 1)):
            return p
    return None


def discover_rigid_windows(
    sim: Dict[str, object],
    widths: Iterable[int],
    velocities: Iterable[int],
    max_period: int,
    horizon: int,
    onsets: Iterable[int] = (0,),
    require_defect: bool = True,
) -> Dict[str, object]:
    """Bounded deterministic scan for rigidly translating nonzero windows.

    A record ``(onset, w, v, p, pattern)`` means that for every ``t`` with
    ``onset <= t <= horizon - p`` the window at ``[a + v t, a + v t + w - 1]`` at
    time ``t + p`` equals the window at time ``t`` (same content in the comoving
    frame), where ``p`` is the *minimal* period in ``[1, max_period]`` and the
    window word contains at least one bit different from ``sim[key=background]``.
    Anchors with the same record are grouped.
    The scan is finite: every candidate anchor in the simulated range is tested.
    """
    lo = int(sim["lo"])  # type: ignore[arg-type]
    hi = int(sim["hi"])  # type: ignore[arg-type]
    widths = sorted(set(int(x) for x in widths))
    velocities = sorted(set(int(x) for x in velocities))
    onsets = sorted(set(int(x) for x in onsets))
    grouped: Dict[Tuple[int, int, int, int, str], List[int]] = {}
    scanned = 0
    for onset in onsets:
        if onset < 0 or onset > horizon:
            raise ValueError("onset outside [0, horizon]")
        for w in widths:
            if w < 1:
                raise ValueError("width must be >= 1")
            for v in velocities:
                for anchor in range(lo, hi - w + 2):
                    scanned += 1
                    p = _period_of_window_trajectory(
                        sim, onset, horizon, anchor, v, w, max_period
                    )
                    if p is None:
                        continue
                    word = window_word(sim, onset, anchor + v * onset, w)
                    if require_defect and all(b == int(sim["background"]) for b in word):
                        continue
                    pattern = word_str(word)
                    key = (onset, w, v, p, pattern)
                    grouped.setdefault(key, []).append(anchor)
    records = []
    for (onset, w, v, p, pattern), anchors in sorted(grouped.items()):
        records.append(
            {
                "onset": onset,
                "w": w,
                "v": v,
                "p": p,
                "moving": v != 0,
                "pattern": pattern,
                "anchors": sorted(anchors),
                "anchor_count": len(anchors),
            }
        )
    return {
        "records": records,
        "scanned_candidates": scanned,
        "widths": widths,
        "velocities": velocities,
        "max_period": max_period,
        "horizon": horizon,
        "onsets": onsets,
        "require_defect": require_defect,
    }


def select_records(records: Sequence[Dict[str, object]], **filters: object) -> List[Dict[str, object]]:
    """Filter discovery records by exact field equality (deterministic helper)."""
    out = []
    for rec in records:
        if all(rec.get(k) == val for k, val in filters.items()):
            out.append(rec)
    return out


def collapse_minimal_onset(records: Sequence[Dict[str, object]]) -> List[Dict[str, object]]:
    """Collapse repeated-onset detections of the same anchored rigid window.

    A persistent rigid window detected at onsets ``t0, t0+1, ...`` is reported once
    at its minimal onset for each ``(w, v, p, pattern, anchors)`` key.
    """
    best: Dict[Tuple[int, int, int, str, Tuple[int, ...]], Dict[str, object]] = {}
    for rec in records:
        key = (
            int(rec["w"]),  # type: ignore[arg-type]
            int(rec["v"]),  # type: ignore[arg-type]
            int(rec["p"]),  # type: ignore[arg-type]
            str(rec["pattern"]),
            tuple(int(a) for a in rec["anchors"]),  # type: ignore[union-attr]
        )
        if key not in best or int(rec["onset"]) < int(best[key]["onset"]):  # type: ignore[arg-type]
            best[key] = rec
    return [best[k] for k in sorted(best)]


def support_outside_window(
    sim: Dict[str, object], t: int, anchor: int, v: int, w: int
) -> int:
    """Count non-background cells at time ``t`` outside the declared window."""
    lo = int(sim["lo"])  # type: ignore[arg-type]
    hi = int(sim["hi"])  # type: ignore[arg-type]
    background = int(sim["background"])  # type: ignore[arg-type]
    start = anchor + v * t
    count = 0
    for i in range(lo, hi + 1):
        if bit_at(sim, t, i) != background and not (start <= i <= start + w - 1):
            count += 1
    return count


def trajectory_localization(
    sim: Dict[str, object],
    onset: int,
    horizon: int,
    anchor: int,
    v: int,
    w: int,
) -> Dict[str, object]:
    """Exact support-containment localization certificate for one window trajectory.

    ``localized`` is true iff every non-background cell at every time in
    ``[onset, horizon]`` lies inside the moving window.  This is a *declared* extra
    locality filter; rigidity alone does not imply localization (see Rule-90 control).
    """
    by_t = {
        t: support_outside_window(sim, t, anchor, v, w)
        for t in range(onset, horizon + 1)
    }
    return {
        "outside_counts_by_t": {str(t): c for t, c in by_t.items()},
        "max_outside": max(by_t.values()) if by_t else 0,
        "total_outside": sum(by_t.values()),
        "localized": all(c == 0 for c in by_t.values()),
    }


# ---------------------------------------------------------------------------
# Window boundary transducer (exact, finite, minimizable)
# ---------------------------------------------------------------------------

def _ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def window_interface(w: int, v: int) -> Dict[str, List[int]]:
    """Exact causal interface of window width ``w`` moving with integer speed ``v``.

    Relative to the window start at time ``t``:
    * old window covers offsets ``0 .. w-1``;
    * new window at ``t+1`` covers offsets ``v .. v+w-1``;
    * the backward cone of the new window needs offsets ``q-1, q, q+1`` for each new
      offset ``q``; those outside the old window are the external inputs.
    """
    if w < 1:
        raise ValueError("width must be >= 1")
    new_offsets = list(range(v, v + w))
    needed = set()
    for q in new_offsets:
        needed.update((q - 1, q, q + 1))
    old = set(range(w))
    input_offsets = sorted(needed - old)
    return {
        "new_offsets": new_offsets,
        "input_offsets": input_offsets,
        "output_offsets_dropped": sorted(old - set(new_offsets)),
    }


def build_window_transducer(
    rule: int,
    w: int,
    v: int,
    initial_word: Sequence[int],
    output_mode: str = "window_word",
) -> Dict[str, object]:
    """Build and minimize the moving-window Moore boundary transducer.

    State = window word.  Input = bits on the causal external offsets returned by
    ``window_interface``.  Transition = one application of ``f_rule`` on each cell of
    the new window.  Declared readout:
      * ``window_word``  -- the full current window word (default);
      * ``leading_bit``  -- the rightmost (direction-of-motion leading) window bit;
      * ``trailing_bit`` -- the leftmost (direction-of-motion trailing) window bit.
    The reachable machine is minimized by exact Moore partition refinement.
    """
    interface = window_interface(w, v)
    new_offsets = interface["new_offsets"]
    input_offsets = interface["input_offsets"]
    initial = tuple(int(b) for b in initial_word)
    if len(initial) != w:
        raise ValueError("initial_word length must equal w")
    alphabet = sorted(itertools.product((0, 1), repeat=len(input_offsets)))

    def next_state(state: Tuple[int, ...], inp: Tuple[int, ...]) -> Tuple[int, ...]:
        pos = {p: state[p] for p in range(w)}
        for idx, off in enumerate(input_offsets):
            pos[off] = inp[idx]
        return tuple(
            rule_bit(rule, pos[q - 1], pos[q], pos[q + 1]) for q in new_offsets
        )

    def out_of(state: Tuple[int, ...]) -> Tuple[int, ...]:
        if output_mode == "window_word":
            return state
        if output_mode == "leading_bit":
            return (state[-1],)
        if output_mode == "trailing_bit":
            return (state[0],)
        raise ValueError(f"unknown output_mode {output_mode!r}")

    # Reachable states from the initial window word under every input word.
    seen = {initial}
    queue = [initial]
    while queue:
        s = queue.pop(0)
        for inp in alphabet:
            ns = next_state(s, inp)
            if ns not in seen:
                seen.add(ns)
                queue.append(ns)
    reachable = sorted(seen)

    trans = {
        s: {inp: next_state(s, inp) for inp in alphabet} for s in reachable
    }

    # Exact Moore partition refinement.
    part = {s: out_of(s) for s in reachable}
    prev_classes = len(set(part.values()))
    while True:
        sig_to_id: Dict[Tuple[object, ...], int] = {}
        newpart: Dict[Tuple[int, ...], int] = {}
        for s in reachable:
            sig = (
                out_of(s),
                tuple(part[trans[s][inp]] for inp in alphabet),
            )
            if sig not in sig_to_id:
                sig_to_id[sig] = len(sig_to_id)
            newpart[s] = sig_to_id[sig]
        nclasses = len(set(newpart.values()))
        part = newpart
        if nclasses == prev_classes:
            break
        prev_classes = nclasses

    class_ids = sorted(set(part.values()))
    members = {
        cid: sorted(s for s in reachable if part[s] == cid) for cid in class_ids
    }
    reps = {cid: members[cid][0] for cid in class_ids}
    class_trans: Dict[int, Dict[str, int]] = {}
    class_output: Dict[int, Tuple[int, ...]] = {}
    for cid in class_ids:
        rep = reps[cid]
        class_output[cid] = out_of(rep)
        row = {}
        for inp in alphabet:
            tgt_cid = part[trans[rep][inp]]
            for s in members[cid]:
                if part[trans[s][inp]] != tgt_cid:
                    raise AssertionError("partition refinement not stable")
            row[word_str(inp)] = tgt_cid
        class_trans[cid] = row

    output_bits = len(out_of(initial))
    q = len(class_ids)
    input_bits = len(input_offsets)
    entries = q * len(alphabet)
    cost = {
        "q_minimal_states": q,
        "state_bits": _ceil_log2(q),
        "input_bits_per_step": input_bits,
        "output_bits_per_step": output_bits,
        "interface_bits_per_step": input_bits + output_bits,
        "transition_entries": entries,
        "program_bits_table_encoding": entries * (_ceil_log2(q) + output_bits),
        "clock_bits_declared": 0,
        "initial_state_bits": _ceil_log2(q),
        "full_window_retained_bits": w,
    }

    return {
        "rule": rule,
        "w": w,
        "v": v,
        "initial_word": word_str(initial),
        "output_mode": output_mode,
        "input_offsets": input_offsets,
        "input_bits_per_step": input_bits,
        "alphabet": [word_str(inp) for inp in alphabet],
        "reachable_states": [word_str(s) for s in reachable],
        "reachable_state_count": len(reachable),
        "all_window_words": ["".join(bits) for bits in itertools.product("01", repeat=w)],
        "reachable_transition_table": {
            word_str(s): {word_str(inp): word_str(trans[s][inp]) for inp in alphabet}
            for s in reachable
        },
        "minimal_states": q,
        "minimal_class_members": {
            str(cid): [word_str(s) for s in members[cid]] for cid in class_ids
        },
        "minimal_state_representatives": {
            str(cid): word_str(reps[cid]) for cid in class_ids
        },
        "minimal_outputs": {
            str(cid): word_str(class_output[cid]) for cid in class_ids
        },
        "minimal_transition_table": {
            str(cid): class_trans[cid] for cid in class_ids
        },
        "cost": cost,
    }


def sensor_analysis(transducer: Dict[str, object]) -> Dict[str, object]:
    """Exact input-channel (sensor) influence analysis of the reachable transducer.

    For each reachable state: number of distinct next states over all input symbols
    (a lower bound on the number of input symbols needed to realize that state's
    transitions), and per-input-bit sensitivity (whether flipping that bit, with all
    other bits fixed, can change the next state).  Witnesses are explicit input pairs.
    """
    table: Dict[str, Dict[str, str]] = transducer["reachable_transition_table"]  # type: ignore[assignment]
    alphabet: List[str] = transducer["alphabet"]  # type: ignore[assignment]
    input_bits = int(transducer["input_bits_per_step"])  # type: ignore[arg-type]
    per_state: Dict[str, object] = {}
    max_distinct = 0
    any_bit_sensitive_examples = []
    for state, row in sorted(table.items()):
        distinct = sorted(set(row.values()))
        max_distinct = max(max_distinct, len(distinct))
        bit_sensitive = []
        witnesses = {}
        for bit_idx in range(input_bits):
            found = None
            for a in alphabet:
                for b in alphabet:
                    if a == b:
                        continue
                    if any(a[k] != b[k] for k in range(input_bits) if k != bit_idx):
                        continue
                    if a[bit_idx] == b[bit_idx]:
                        continue
                    if row[a] != row[b]:
                        found = {"input_a": a, "input_b": b, "next_a": row[a], "next_b": row[b]}
                        break
                if found is not None:
                    break
            bit_sensitive.append(found is not None)
            if found is not None:
                witnesses[f"bit_{bit_idx}"] = found
                any_bit_sensitive_examples.append({"state": state, **found})
        per_state[state] = {
            "distinct_next_states": distinct,
            "distinct_next_state_count": len(distinct),
            "min_input_symbols_for_state": len(distinct),
            "min_input_bits_for_state": _ceil_log2(len(distinct)),
            "bit_sensitive": bit_sensitive,
            "witnesses": witnesses,
        }
    min_input_symbols = max_distinct
    min_input_bits = _ceil_log2(max_distinct)
    return {
        "per_state": per_state,
        "max_distinct_next_states": max_distinct,
        "min_input_symbols_needed": min_input_symbols,
        "min_input_bits_needed": min_input_bits,
        "declared_input_offsets": transducer["input_offsets"],
        "declared_input_bits": input_bits,
        "interface_is_minimal": input_bits == min_input_bits,
    }


def actuator_and_memory_analysis(transducer: Dict[str, object]) -> Dict[str, object]:
    """Output (actuator) controllability and residual-memory accounting."""
    table: Dict[str, Dict[str, str]] = transducer["reachable_transition_table"]  # type: ignore[assignment]
    alphabet: List[str] = transducer["alphabet"]  # type: ignore[assignment]
    outputs = transducer["minimal_outputs"]  # type: ignore[assignment]
    members = transducer["minimal_class_members"]  # type: ignore[assignment]
    # Outputs reachable in the full-word readout are the reachable states themselves.
    reachable_outputs = sorted(set(table.keys()))
    # Direct output transitions: from each state, which inputs change the readout
    # relative to the state readout (for full-word readout output == state).
    change_inputs: Dict[str, List[str]] = {}
    for state, row in sorted(table.items()):
        changed = sorted(inp for inp in alphabet if row[inp] != state)
        change_inputs[state] = changed
    return {
        "output_mode": transducer["output_mode"],
        "minimal_state_count": transducer["minimal_states"],
        "minimal_class_members": members,
        "minimal_outputs": outputs,
        "reachable_readout_values": len(outputs),  # type: ignore[arg-type]
        "output_change_inputs_from_state": change_inputs,
        "output_is_state_readout": transducer["output_mode"] == "window_word",
        "output_channel_controlled_by_state": True,
        "residual_memory_bits": transducer["cost"]["state_bits"],  # type: ignore[index]
    }


# ---------------------------------------------------------------------------
# Moving-region certificate
# ---------------------------------------------------------------------------

def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def moving_region_certificate(
    rule: int,
    seed: Sequence[int],
    steps: int,
    w: int,
    v: int,
    anchor: int,
    horizon: int,
) -> Dict[str, object]:
    """Exact certificate for the declared moving region over ``t = 0 .. horizon``."""
    sim = simulate_line(rule, seed, steps)
    if horizon > steps:
        raise ValueError("horizon must be <= simulation steps")
    interface = window_interface(w, v)
    input_offsets = interface["input_offsets"]
    words = [window_word(sim, horizon_t, anchor + v * horizon_t, w) for horizon_t in range(horizon + 1)]
    input_stream = []
    output_stream = []
    for t in range(horizon):
        start = anchor + v * t
        bits = tuple(bit_at(sim, t, start + off) for off in input_offsets)
        input_stream.append(word_str(bits))
        output_stream.append(word_str(words[t]))
    # Exact spacetime cell serialization and hashes.
    lines = [f"rule={rule};w={w};v={v};anchor={anchor};T={horizon}"]
    for t in range(horizon + 1):
        start = anchor + v * t
        for j in range(w):
            i = start + j
            lines.append(f"{i},{t},{bit_at(sim, t, i)}")
    spacetime_text = "\n".join(lines) + "\n"
    word_text = "\n".join(f"{t},{word_str(words[t])}" for t in range(horizon + 1)) + "\n"
    input_text = "\n".join(f"{t},{s}" for t, s in enumerate(input_stream)) + "\n"
    output_text = "\n".join(f"{t},{s}" for t, s in enumerate(output_stream)) + "\n"
    return {
        "rule": rule,
        "seed": sorted(set(int(p) for p in seed)),
        "background": 0,
        "window": {"w": w, "v": v, "anchor": anchor},
        "horizon": horizon,
        "window_words": [word_str(word) for word in words],
        "window_word_set": sorted(set(word_str(word) for word in words)),
        "input_offsets": input_offsets,
        "boundary_input_stream": input_stream,
        "boundary_input_stream_set": sorted(set(input_stream)),
        "boundary_output_stream": output_stream,
        "boundary_output_stream_set": sorted(set(output_stream)),
        "spacetime_sha256": sha256_text(spacetime_text),
        "window_word_sha256": sha256_text(word_text),
        "boundary_input_sha256": sha256_text(input_text),
        "boundary_output_sha256": sha256_text(output_text),
        "spacetime_cell_count": (horizon + 1) * w,
    }


def velocity_refutation_table(
    sim: Dict[str, object],
    seed_pattern_anchor: int,
    w: int,
    v_true: int,
    candidate_velocities: Iterable[int],
    horizon: int,
) -> List[Dict[str, object]]:
    """First-step refutation witnesses for candidate velocities at a 1-step horizon.

    For a window anchored at ``seed_pattern_anchor`` and translated with candidate
    speed ``v``, compare the word at ``t=0`` with the word at ``t=1`` shifted by
    ``v``.  The true speed matches; every other tested speed is refuted by an exact
    finite mismatch witness.
    """
    out = []
    base = window_word(sim, 0, seed_pattern_anchor, w)
    for v in sorted(set(int(x) for x in candidate_velocities)):
        shifted = window_word(sim, 1, seed_pattern_anchor + v, w)
        out.append(
            {
                "v": v,
                "word_t0_at_anchor": word_str(base),
                "word_t1_at_anchor_plus_v": word_str(shifted),
                "matches": base == shifted,
                "matches_expected_true_speed": (v == v_true) == (base == shifted),
            }
        )
    return out


def static_boundary_decay(rule: int, w: int, initial_word: Sequence[int], steps: int) -> Dict[str, object]:
    """Exact zero-input evolution of a static (v=0) window from ``initial_word``."""
    sim_word = tuple(int(b) for b in initial_word)
    sequence = [word_str(sim_word)]
    for _ in range(steps):
        interface = window_interface(w, 0)
        # zero external input: bits on input_offsets are 0
        new_offsets = interface["new_offsets"]
        input_offsets = interface["input_offsets"]
        pos = {p: sim_word[p] for p in range(w)}
        for off in input_offsets:
            pos[off] = 0
        sim_word = tuple(
            rule_bit(rule, pos[q - 1], pos[q], pos[q + 1]) for q in new_offsets
        )
        sequence.append(word_str(sim_word))
    return {"initial": word_str(tuple(int(b) for b in initial_word)), "zero_input_sequence": sequence}


# ---------------------------------------------------------------------------
# Main battery
# ---------------------------------------------------------------------------

def run_all() -> Dict[str, object]:
    rule = RULE_184
    steps = 16
    horizon = 16
    certificate_horizon = 16
    widths = [1, 2, 3, 4]
    velocities = [-2, -1, 0, 1, 2]
    max_period = 3

    # 0. Rule semantics check for Rule 184 (traffic rule).
    truth = rule_truth_table(rule)
    # Rule 184 truth table:
    # f(0,0,0)=0, f(0,0,1)=0, f(0,1,0)=0, f(0,1,1)=1, f(1,0,0)=1, f(1,0,1)=1,
    # f(1,1,0)=0, f(1,1,1)=1.  This equals the traffic formula
    # y_i = (l & ~c) | (c & h) | (l & h): a car advances iff its right site is empty.
    traffic_semantics = [
        {
            "triple": f"{row['l']}{row['c']}{row['h']}",
            "out": row["out"],
            "formula": (row["l"] & (1 - row["c"])) | (row["c"] & row["h"]) | (row["l"] & row["h"]),
            "match": row["out"] == ((row["l"] & (1 - row["c"])) | (row["c"] & row["h"]) | (row["l"] & row["h"])),
        }
        for row in truth
    ]

    # 1. Canonical single-car seed and discovery.
    single_sim = simulate_line(rule, [0], steps)
    single_discovery = discover_rigid_windows(
        single_sim,
        widths=widths,
        velocities=velocities,
        max_period=max_period,
        horizon=horizon,
        onsets=[0],
    )
    single_moving = [r for r in single_discovery["records"] if r["moving"]]
    single_static = [r for r in single_discovery["records"] if not r["moving"]]
    canonical_record = next(
        r for r in single_moving
        if r["w"] == 2 and r["v"] == 1 and r["pattern"] == "10"
    )
    canonical_localization = trajectory_localization(single_sim, 0, horizon, 0, 1, 2)

    # Exact induction/verification of the single-car trajectory for t=0..steps.
    single_positions = [
        [i for i in range(single_sim["lo"], single_sim["hi"] + 1) if bit_at(single_sim, t, i)]
        for t in range(steps + 1)
    ]
    single_car_exact = {
        "positions_by_t": single_positions,
        "expected_single_one_at_t": all(positions == [t] for t, positions in enumerate(single_positions)),
    }

    certificate = moving_region_certificate(
        rule=rule,
        seed=[0],
        steps=steps,
        w=2,
        v=1,
        anchor=0,
        horizon=certificate_horizon,
    )
    velocity_refutations = velocity_refutation_table(
        single_sim,
        seed_pattern_anchor=0,
        w=2,
        v_true=1,
        candidate_velocities=[-2, -1, 0, 1, 2],
        horizon=1,
    )

    # 2. Boundary transducers and costs for canonical and alternative windows.
    transducers = {}
    alternatives = [
        ("canonical_w2_v1_10", 2, 1, (1, 0), "window_word"),
        ("canonical_w2_v1_10_leading", 2, 1, (1, 0), "leading_bit"),
        ("canonical_w2_v1_10_trailing", 2, 1, (1, 0), "trailing_bit"),
        ("narrow_w1_v1_1", 1, 1, (1,), "window_word"),
        ("wide_w3_v1_100", 3, 1, (1, 0, 0), "window_word"),
        ("wide_w4_v1_1000", 4, 1, (1, 0, 0, 0), "window_word"),
        ("anchored_leading_w2_v1_01", 2, 1, (0, 1), "window_word"),
        ("static_w2_v0_10", 2, 0, (1, 0), "window_word"),
        ("wrong_speed_w2_v2_10", 2, 2, (1, 0), "window_word"),
        ("wrong_speed_w2_vm1_10", 2, -1, (1, 0), "window_word"),
    ]
    for name, w, v, init_word, mode in alternatives:
        t = build_window_transducer(rule, w, v, init_word, output_mode=mode)
        t["name"] = name
        transducers[name] = t

    canonical_t = transducers["canonical_w2_v1_10"]
    sensors = sensor_analysis(canonical_t)
    actuators_memory = actuator_and_memory_analysis(canonical_t)
    sensors_leading = sensor_analysis(transducers["canonical_w2_v1_10_leading"])

    static_decay = static_boundary_decay(rule, 2, (1, 0), 4)

    # 3. Adversarial alternative-boundary / frame comparisons (bounded).
    # 3a. Static frame placed behind / far ahead of the single car: zero signal.
    static_far_ahead_anchor = 12  # car at position t; at horizon 4 car cannot reach 12
    static_far_ahead_cert = moving_region_certificate(
        rule=rule, seed=[0], steps=steps, w=2, v=0, anchor=static_far_ahead_anchor, horizon=4
    )
    static_behind_cert = moving_region_certificate(
        rule=rule, seed=[0], steps=steps, w=2, v=0, anchor=-6, horizon=4
    )
    # 3b. Static frame placed on the car's path: transient words, not periodic.
    static_on_path_cert = moving_region_certificate(
        rule=rule, seed=[0], steps=steps, w=2, v=0, anchor=0, horizon=6
    )
    # 3c. Wrong-speed window certificates (exact stream changes / no periodicity).
    wrong_speed_v2 = moving_region_certificate(
        rule=rule, seed=[0], steps=steps, w=2, v=2, anchor=0, horizon=6
    )
    wrong_speed_vm1 = moving_region_certificate(
        rule=rule, seed=[0], steps=steps, w=2, v=-1, anchor=0, horizon=6
    )
    # 3d. Wider / narrower moving windows over the same seed.
    wide3_discovery = select_records(single_discovery["records"], w=3, v=1, p=1)
    narrow1_discovery = select_records(single_discovery["records"], w=1, v=1, p=1)
    wide4_discovery = select_records(single_discovery["records"], w=4, v=1, p=1)

    # 4. Adjacent-particle interaction bounded cases.
    interaction_cases = {}
    for name, seed in [
        ("adjacent_pair_11", [0, 1]),
        ("two_cars_gap_101", [0, 2]),
        ("sensor_trigger_1011", [0, 2, 3]),
    ]:
        sim = simulate_line(rule, seed, horizon)
        disc = discover_rigid_windows(
            sim,
            widths=widths,
            velocities=velocities,
            max_period=max_period,
            horizon=horizon,
            onsets=[0, 1, 2, 3],
        )
        positions = [
            [i for i in range(sim["lo"], sim["hi"] + 1) if bit_at(sim, t, i)]
            for t in range(horizon + 1)
        ]
        interaction_cases[name] = {
            "seed": seed,
            "positions_by_t": positions,
            "scanned_candidates": disc["scanned_candidates"],
            "raw_record_count": len(disc["records"]),
            "records": disc["records"],
            "records_minimal_onset": collapse_minimal_onset(disc["records"]),
            "moving_records_minimal_onset": collapse_minimal_onset(
                [r for r in disc["records"] if r["moving"]]
            ),
            "onset0_moving_records": [
                r for r in disc["records"] if r["moving"] and r["onset"] == 0
            ],
            "onset0_moving_count": sum(
                1 for r in disc["records"] if r["moving"] and r["onset"] == 0
            ),
            "static_record_count": sum(1 for r in disc["records"] if not r["moving"]),
        }
    # Explicit transition witness for the sensor-trigger seed: window (w=2,v=1,a=0)
    # at t=0 is "10" and at t=1 is "11" (matches transducer 10 --(1,1)--> 11).
    trigger_sim = simulate_line(rule, [0, 2, 3], 4)
    trigger_witness = {
        "word_t0_window_0_1": word_str(window_word(trigger_sim, 0, 0, 2)),
        "ahead_bits_t0_offsets_2_3": word_str(tuple(bit_at(trigger_sim, 0, 2 + k) for k in range(2))),
        "word_t1_window_1_2": word_str(window_word(trigger_sim, 1, 1, 2)),
        "matches_transition": (
            word_str(window_word(trigger_sim, 0, 0, 2)) == "10"
            and word_str(tuple(bit_at(trigger_sim, 0, 2 + k) for k in range(2))) == "11"
            and word_str(window_word(trigger_sim, 1, 1, 2)) == "11"
        ),
    }

    # 5. Negative and positive controls.
    controls = {}
    zero_sim = simulate_line(rule, [], horizon)
    zero_disc = discover_rigid_windows(
        zero_sim, widths=widths, velocities=velocities, max_period=max_period,
        horizon=horizon, onsets=[0, 1],
    )
    controls["rule184_empty_seed"] = {
        "rule": 184,
        "seed": [],
        "record_count": len(zero_disc["records"]),
        "records": zero_disc["records"],
        "scanned_candidates": zero_disc["scanned_candidates"],
    }
    for cname, crule, cseed in [
        ("rule0_single_car_seed", 0, [0]),
        ("rule204_single_car_seed", 204, [0]),
        ("rule90_single_car_seed", 90, [0]),
        ("rule170_single_car_seed", 170, [0]),
    ]:
        csim = simulate_line(crule, cseed, horizon)
        cdisc = discover_rigid_windows(
            csim, widths=widths, velocities=velocities, max_period=max_period,
            horizon=horizon, onsets=[0, 1],
        )
        collapsed = collapse_minimal_onset(cdisc["records"])
        moving = [r for r in collapsed if r["moving"]]
        static = [r for r in collapsed if not r["moving"]]
        localized = []
        not_localized = []
        for rec in collapsed:
            loc = trajectory_localization(
                csim,
                int(rec["onset"]),  # type: ignore[arg-type]
                horizon,
                int(rec["anchors"][0]),  # type: ignore[index]
                int(rec["v"]),  # type: ignore[arg-type]
                int(rec["w"]),  # type: ignore[arg-type]
            )
            item = {"record": rec, "localization": loc}
            if loc["localized"]:
                localized.append(item)
            else:
                not_localized.append(item)
        controls[cname] = {
            "rule": crule,
            "seed": cseed,
            "raw_record_count": len(cdisc["records"]),
            "collapsed_record_count": len(collapsed),
            "collapsed_moving_records": moving,
            "collapsed_static_records": static,
            "collapsed_moving_velocities": sorted(set(int(r["v"]) for r in moving)),
            "collapsed_static_velocities": sorted(set(int(r["v"]) for r in static)),
            "localized_record_count": len(localized),
            "localized_moving_count": sum(1 for x in localized if x["record"]["moving"]),
            "localized_static_count": sum(1 for x in localized if not x["record"]["moving"]),
            "localized_records": localized,
            "nonlocalized_record_count": len(not_localized),
            "nonlocalized_examples": not_localized[:3],
            "records": cdisc["records"],
            "scanned_candidates": cdisc["scanned_candidates"],
        }
    controls["rule90_single_car_seed"]["interpretation"] = (
        "raw rigidity scan admits light-cone edge rays as constant word '1' windows "
        "at velocities +1 and -1 even though the additive fractal is not a localized "
        "particle; the declared support-containment localization filter removes them. "
        "Rigidity alone is therefore not sufficient for a localized object."
    )

    # Background contrast: single hole in an all-ones background (complement particle).
    # `require_defect` is relative to the declared background: for background=1 a
    # defect is a 0 (hole), so constant all-ones windows are excluded.
    holes_sim = simulate_line(rule, [0], horizon, background=1)
    holes_disc = discover_rigid_windows(
        holes_sim, widths=[1, 2], velocities=[-2, -1, 0, 1, 2], max_period=2,
        horizon=8, onsets=[0],
    )
    hole_positions = [
        [i for i in range(holes_sim["lo"], holes_sim["hi"] + 1)
         if bit_at(holes_sim, t, i) != 1]
        for t in range(9)
    ]
    controls["rule184_all_ones_bg_single_hole"] = {
        "rule": 184,
        "background": 1,
        "marked_hole": 0,
        "hole_positions_by_t": hole_positions,
        "hole_velocity": -1 if all(pos == [-t] for t, pos in enumerate(hole_positions)) else None,
        "record_count": len(holes_disc["records"]),
        "moving_records": [r for r in holes_disc["records"] if r["moving"]],
        "static_records": [r for r in holes_disc["records"] if not r["moving"]],
        "moving_velocities": sorted(set(int(r["v"]) for r in holes_disc["records"] if r["moving"])),
        "records": holes_disc["records"],
        "scanned_candidates": holes_disc["scanned_candidates"],
    }

    # 6. Summary counts and cost comparison table.
    cost_table = []
    for name, t in transducers.items():
        cost_table.append(
            {
                "name": name,
                "w": t["w"],
                "v": t["v"],
                "initial_word": t["initial_word"],
                "output_mode": t["output_mode"],
                "input_offsets": t["input_offsets"],
                "reachable_state_count": t["reachable_state_count"],
                "minimal_states": t["minimal_states"],
                "cost": t["cost"],
            }
        )

    results = {
        "lane": "round9_object_rule184",
        "rule": rule,
        "model": {
            "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "traffic_semantics_checks": traffic_semantics,
            "line": "infinite zero-padded line; finite-support seeds; exact padding steps+2",
            "window": "W_t = [anchor + v*t, anchor + v*t + w - 1], state = w-bit word",
            "boundary_model": (
                "external input at step t = row bits in backward-cone(W_{t+1}) minus W_t; "
                "backward cone radius 1 per ECA convention"
            ),
            "transducer": "deterministic Moore machine: state=window word, input=external bits, output=declared readout",
            "output_conventions": ["window_word", "leading_bit", "trailing_bit"],
            "cost_vector_separate": [
                "q_minimal_states", "state_bits", "input_bits_per_step",
                "output_bits_per_step", "interface_bits_per_step", "transition_entries",
                "program_bits_table_encoding", "clock_bits_declared", "initial_state_bits",
                "full_window_retained_bits",
            ],
        },
        "scope": {
            "exact_arithmetic": "integer/bit; no floating point or numerical tolerance",
            "caps": {
                "steps": steps,
                "horizon": horizon,
                "certificate_horizon": certificate_horizon,
                "widths": widths,
                "velocities": velocities,
                "max_period": max_period,
                "single_car_onsets": [0],
                "interaction_onsets": [0, 1, 2, 3],
                "control_onsets": [0, 1],
                "anchor_scan": (
                    "all anchors with the t=0 window inside the finite simulated range; "
                    "windows may leave the range later because bit_at is exact background there"
                ),
                "localization_filter": "support_outside_window(sim,t,anchor,v,w)==0 for all t in [onset,horizon]",
            },
            "not_claimed": [
                "general ECA object taxonomy",
                "asymptotic absence of other moving objects beyond the bounded horizon and caps",
                "physical energy or protocol cost from transducer cost vector",
                "agency/functional interpretation beyond declared interface readout",
            ],
        },
        "single_car": {
            "seed": [0],
            "positions_by_t": single_positions,
            "exact_single_one_at_t": single_car_exact["expected_single_one_at_t"],
            "discovery_scanned_candidates": single_discovery["scanned_candidates"],
            "discovery_record_count": len(single_discovery["records"]),
            "discovery_moving_records": single_moving,
            "discovery_static_records": single_static,
            "moving_record_count": len(single_moving),
            "static_record_count": len(single_static),
            "distinct_moving_velocities": sorted(set(r["v"] for r in single_moving)),
            "distinct_moving_periods": sorted(set(r["p"] for r in single_moving)),
            "distinct_moving_widths": sorted(set(r["w"] for r in single_moving)),
            "canonical_w2_v1_record": canonical_record,
            "canonical_w2_v1_localization": canonical_localization,
        },
        "certificate": {
            "object": {
                "window": {"w": 2, "v": 1, "anchor": 0},
                "pattern": "10",
                "velocity_exact": 1,
                "period_exact": 1,
                "moving": True,
                "selection_criterion": (
                    "minimal-width rigid window with the moving 1 at the trailing edge and "
                    "w >= 2 so the immediate site ahead (the causal precondition) is inside; "
                    "the width-1 '1' window is retained as the narrower alternative"
                ),
            },
            "region": certificate,
            "velocity_refutation_table": velocity_refutations,
            "long_horizon_word_constant": all(wd == "10" for wd in certificate["window_words"]),
            "long_horizon_input_constant": all(s == "00" for s in certificate["boundary_input_stream"]),
        },
        "transducers": transducers,
        "sensors": {
            "full_word_readout": sensors,
            "leading_bit_readout": sensors_leading,
        },
        "actuators_memory": actuators_memory,
        "static_decay": static_decay,
        "adversarial": {
            "static_far_ahead_zero_signal": {
                "certificate": static_far_ahead_cert,
                "all_window_words_zero": all(wd == "00" for wd in static_far_ahead_cert["window_words"]),
            },
            "static_behind_zero_signal": {
                "certificate": static_behind_cert,
                "all_window_words_zero": all(wd == "00" for wd in static_behind_cert["window_words"]),
            },
            "static_on_path_transient": {
                "certificate": static_on_path_cert,
                "words": static_on_path_cert["window_words"],
                "periodic_from_t0": len(set(static_on_path_cert["window_words"])) == 1,
            },
            "wrong_speed_v2": {
                "certificate": wrong_speed_v2,
                "words": wrong_speed_v2["window_words"],
                "periodic_from_t0": len(set(wrong_speed_v2["window_words"])) == 1,
                "has_10_in_discovery": any(r["v"] == 2 for r in single_moving),
            },
            "wrong_speed_vm1": {
                "certificate": wrong_speed_vm1,
                "words": wrong_speed_vm1["window_words"],
                "periodic_from_t0": len(set(wrong_speed_vm1["window_words"])) == 1,
                "has_10_in_discovery": any(r["v"] == -1 for r in single_moving),
            },
            "wider_windows": {
                "w3_records": wide3_discovery,
                "w4_records": wide4_discovery,
                "w3_transducer_cost": transducers["wide_w3_v1_100"]["cost"],
                "w4_transducer_cost": transducers["wide_w4_v1_1000"]["cost"],
            },
            "narrower_window": {
                "w1_records": narrow1_discovery,
                "w1_transducer_cost": transducers["narrow_w1_v1_1"]["cost"],
            },
            "leading_anchor_w2_01": {
                "transducer_cost": transducers["anchored_leading_w2_v1_01"]["cost"],
                "reachable_states": transducers["anchored_leading_w2_v1_01"]["reachable_states"],
            },
            "cost_table": cost_table,
            "interaction_cases": interaction_cases,
            "sensor_trigger_witness": trigger_witness,
        },
        "controls": controls,
    }
    return results


if __name__ == "__main__":
    import json

    print(json.dumps(run_all(), indent=2, sort_keys=True))
