"""Independent Rule-184 infinite-line model, discovery, certificate and Moore
window boundary transducer, written from scratch for adversarial replication.

No module from ``experiments/round9_object_rule184`` or
``experiments/round9_object_theory`` is imported.  The row representation is an
exact defect-position set: sites absent from the set carry the declared
background value.  This needs no finite padding because a site farther than
one cell from every defect has the constant triple
``(bg, bg, bg)``, which is required to map to ``bg`` (checked at construction).

Declared conventions replicated (see target lane notes):
* ECA rule convention ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``.
* Moving window ``(w, v, a)``: at time ``t`` covers
  ``[a + v*t, a + v*t + w - 1]``; state is the ``w``-bit word.
* Exact causal boundary interface: new window offsets ``[v, v+w-1]`` have a
  radius-1 backward cone; input offsets are
  ``sorted(cone \\ {0..w-1})``.
* Bounded discovery cap: anchor scan range is the declared finite simulated
  range ``[seed_lo - (steps+2), seed_hi + (steps+2)]`` with the ``t=0`` window
  inside it.  This matches the target lane's cap.
"""
from __future__ import annotations

import hashlib
import itertools
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def traffic_formula(left: int, center: int, right: int) -> int:
    return (left & (1 - center)) | (center & right) | (left & right)


def truth_table(rule: int) -> List[Dict[str, int]]:
    rows = []
    for left in (0, 1):
        for center in (0, 1):
            for right in (0, 1):
                rows.append(
                    {
                        "l": left,
                        "c": center,
                        "h": right,
                        "out": rule_bit(rule, left, center, right),
                    }
                )
    return rows


class LineSim:
    """Exact radius-1 CA evolution on the infinite line with constant background."""

    def __init__(
        self,
        rule: int,
        marked_positions: Sequence[int],
        steps: int,
        background: int = 0,
    ) -> None:
        if steps < 0:
            raise ValueError("steps must be >= 0")
        if background not in (0, 1):
            raise ValueError("background must be 0 or 1")
        if rule_bit(rule, background, background, background) != background:
            raise ValueError("declared background is not a fixed point of the rule")
        marked = sorted(set(int(p) for p in marked_positions))
        self.rule = int(rule)
        self.background = int(background)
        self.marked = marked
        self.steps = int(steps)
        defect_positions = set(marked)  # marked cells carry 1 - background
        rows = [frozenset(defect_positions)]
        for _ in range(steps):
            cur = rows[-1]
            candidates = set()
            for i in cur:
                candidates.update((i - 1, i, i + 1))
            nxt = set()
            for i in candidates:
                l = 1 - background if (i - 1) in cur else background
                c = 1 - background if i in cur else background
                h = 1 - background if (i + 1) in cur else background
                if rule_bit(rule, l, c, h) != background:
                    nxt.add(i)
            rows.append(frozenset(nxt))
        self.rows = rows
        base_lo = marked[0] if marked else 0
        base_hi = marked[-1] if marked else 0
        pad = steps + 2
        self.scan_lo = base_lo - pad
        self.scan_hi = base_hi + pad

    def bit_at(self, t: int, i: int) -> int:
        if t < 0 or t >= len(self.rows):
            raise IndexError(f"time {t} outside simulated horizon {len(self.rows) - 1}")
        return 1 - self.background if i in self.rows[t] else self.background

    def defect_positions(self, t: int) -> List[int]:
        return sorted(self.rows[t])

    def nonzero_positions(self, t: int) -> List[int]:
        """Positions whose value is 1 (independent of the background value)."""
        if self.background == 0:
            return sorted(self.rows[t])
        lo = self.scan_lo
        hi = self.scan_hi
        defects = self.rows[t]
        return [i for i in range(lo, hi + 1) if i not in defects]


def window_word(sim: LineSim, t: int, start: int, w: int) -> Tuple[int, ...]:
    return tuple(sim.bit_at(t, start + j) for j in range(w))


def word_str(word: Sequence[int]) -> str:
    return "".join("1" if b else "0" for b in word)


def period_of_trajectory(
    sim: LineSim,
    onset: int,
    horizon: int,
    anchor: int,
    v: int,
    w: int,
    max_period: int,
) -> Optional[int]:
    """Smallest ``p in [1, max_period]`` with X_{t+p}(a+v(t+p)) == X_t(a+vt)."""
    words = {t: window_word(sim, t, anchor + v * t, w) for t in range(onset, horizon + 1)}
    for p in range(1, max_period + 1):
        if p > horizon - onset:
            break
        if all(words[t] == words[t + p] for t in range(onset, horizon - p + 1)):
            return p
    return None


def discover_rigid_windows(
    sim: LineSim,
    widths: Iterable[int],
    velocities: Iterable[int],
    max_period: int,
    horizon: int,
    onsets: Iterable[int] = (0,),
    require_defect: bool = True,
) -> Dict[str, Any]:
    """Bounded deterministic scan for rigidly translating defect windows."""
    if horizon > sim.steps:
        raise ValueError("horizon must be <= simulation steps")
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
                for anchor in range(sim.scan_lo, sim.scan_hi - w + 2):
                    scanned += 1
                    p = period_of_trajectory(sim, onset, horizon, anchor, v, w, max_period)
                    if p is None:
                        continue
                    word = window_word(sim, onset, anchor + v * onset, w)
                    if require_defect and all(b == sim.background for b in word):
                        continue
                    key = (onset, w, v, p, word_str(word))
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


def collapse_minimal_onset(records: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    best: Dict[Tuple[int, int, int, str, Tuple[int, ...]], Dict[str, Any]] = {}
    for rec in records:
        key = (
            int(rec["w"]),
            int(rec["v"]),
            int(rec["p"]),
            str(rec["pattern"]),
            tuple(int(a) for a in rec["anchors"]),
        )
        if key not in best or int(rec["onset"]) < int(best[key]["onset"]):
            best[key] = rec
    return [best[k] for k in sorted(best)]


def trajectory_localization(
    sim: LineSim,
    onset: int,
    horizon: int,
    anchor: int,
    v: int,
    w: int,
) -> Dict[str, Any]:
    """Exact support-containment filter: no defect outside the moving window."""
    by_t: Dict[int, int] = {}
    for t in range(onset, horizon + 1):
        start = anchor + v * t
        by_t[t] = sum(1 for i in sim.rows[t] if not (start <= i <= start + w - 1))
    return {
        "outside_counts_by_t": {str(t): c for t, c in by_t.items()},
        "max_outside": max(by_t.values()) if by_t else 0,
        "total_outside": sum(by_t.values()),
        "localized": all(c == 0 for c in by_t.values()),
    }


# ---------------------------------------------------------------------------
# Moore window boundary transducer
# ---------------------------------------------------------------------------

def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def window_interface(w: int, v: int) -> Dict[str, Any]:
    """Exact causal boundary interface offsets of window ``(w, v)``."""
    if w < 1:
        raise ValueError("width must be >= 1")
    new_offsets = list(range(v, v + w))
    needed = set()
    for q in new_offsets:
        needed.update((q - 1, q, q + 1))
    old = set(range(w))
    return {
        "new_offsets": new_offsets,
        "input_offsets": sorted(needed - old),
        "output_offsets_dropped": sorted(old - set(new_offsets)),
    }


def build_moore_window_transducer(
    rule: int,
    w: int,
    v: int,
    initial_words: Any,
    output_mode: str = "window_word",
) -> Dict[str, Any]:
    """Build and minimize the moving-window Moore boundary transducer.

    ``initial_words`` is either the string ``"all"`` (state set = all ``2**w``
    words) or a sequence of bit words with the state set = words reachable from
    those declared initial states under every boundary input.  The two choices
    are the declared initial-state-set convention; they give different quotient
    sizes when a word is unreachable from the canonical word.
    """
    interface = window_interface(w, v)
    new_offsets = interface["new_offsets"]
    input_offsets = interface["input_offsets"]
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
        if output_mode == "edge_pair":
            return state if w == 1 else (state[0], state[-1])
        if output_mode == "leading_bit":
            return (state[-1],)
        if output_mode == "trailing_bit":
            return (state[0],)
        raise ValueError(f"unknown output_mode {output_mode!r}")

    if initial_words == "all":
        states = [
            tuple(int(b) for b in bits)
            for bits in itertools.product((0, 1), repeat=w)
        ]
    else:
        seeds = [tuple(int(b) for b in initial_words)]
        seen = set(seeds)
        queue = list(seeds)
        while queue:
            s = queue.pop(0)
            for inp in alphabet:
                ns = next_state(s, inp)
                if ns not in seen:
                    seen.add(ns)
                    queue.append(ns)
        states = sorted(seen)

    trans = {s: {inp: next_state(s, inp) for inp in alphabet} for s in states}

    # Exact Moore partition refinement (canonical class ids by first occurrence).
    part: Dict[Tuple[int, ...], Any] = {s: out_of(s) for s in states}
    prev = len(set(part.values()))
    while True:
        sig_to_id: Dict[Any, int] = {}
        newpart: Dict[Tuple[int, ...], int] = {}
        for s in states:
            sig = (out_of(s), tuple(part[trans[s][inp]] for inp in alphabet))
            if sig not in sig_to_id:
                sig_to_id[sig] = len(sig_to_id)
            newpart[s] = sig_to_id[sig]
        nclasses = len(set(newpart.values()))
        part = newpart
        if nclasses == prev:
            break
        prev = nclasses

    class_ids = sorted(set(part.values()))
    members = {cid: sorted(s for s in states if part[s] == cid) for cid in class_ids}
    reps = {cid: members[cid][0] for cid in class_ids}
    class_trans: Dict[int, Dict[str, int]] = {}
    class_output: Dict[int, Tuple[int, ...]] = {}
    for cid in class_ids:
        rep = reps[cid]
        class_output[cid] = out_of(rep)
        row = {}
        for inp in alphabet:
            tgt = part[trans[rep][inp]]
            for s in members[cid]:
                if part[trans[s][inp]] != tgt:
                    raise AssertionError("partition refinement not stable")
            row[word_str(inp)] = tgt
        class_trans[cid] = row

    q = len(class_ids)
    input_bits = len(input_offsets)
    output_bits = len(out_of(states[0]))
    entries = q * len(alphabet)
    cost = {
        "q_minimal_states": q,
        "state_bits": ceil_log2(q),
        "input_bits_per_step": input_bits,
        "output_bits_per_step": output_bits,
        "interface_bits_per_step": input_bits + output_bits,
        "transition_entries": entries,
        "program_bits_table_encoding": entries * (ceil_log2(q) + output_bits),
        "clock_bits_declared": 0,
        "initial_state_bits": ceil_log2(q),
        "full_window_retained_bits": w,
    }
    reachable_outputs = sorted({word_str(out_of(s)) for s in states})
    output_change_inputs: Dict[str, List[str]] = {}
    for s in states:
        changed = sorted(
            word_str(inp) for inp in alphabet if out_of(trans[s][inp]) != out_of(s)
        )
        output_change_inputs[word_str(s)] = changed
    return {
        "rule": rule,
        "w": w,
        "v": v,
        "initial_spec": "all" if initial_words == "all" else word_str(tuple(int(b) for b in initial_words)),
        "output_mode": output_mode,
        "input_offsets": input_offsets,
        "input_bits_per_step": input_bits,
        "alphabet": [word_str(inp) for inp in alphabet],
        "reachable_states": [word_str(s) for s in states],
        "reachable_state_count": len(states),
        "reachable_transition_table": {
            word_str(s): {word_str(inp): word_str(trans[s][inp]) for inp in alphabet}
            for s in states
        },
        "minimal_states": q,
        "minimal_class_members": {
            str(cid): [word_str(s) for s in members[cid]] for cid in class_ids
        },
        "minimal_outputs": {
            str(cid): word_str(class_output[cid]) for cid in class_ids
        },
        "minimal_transition_table": {str(cid): class_trans[cid] for cid in class_ids},
        "reachable_outputs": reachable_outputs,
        "reachable_readout_values": len(reachable_outputs),
        "state_controlled_output": len(reachable_outputs) >= 2,
        "output_change_inputs_from_state": output_change_inputs,
        "q_io_signature_classes": len({out_of(s) for s in states}),
        "residual_memory_bits": ceil_log2(q),
        "cost": cost,
    }


def sensor_analysis(transducer: Dict[str, Any]) -> Dict[str, Any]:
    """Exact input-channel sensitivity / minimal input-alphabet analysis."""
    table: Dict[str, Dict[str, str]] = transducer["reachable_transition_table"]
    alphabet: List[str] = transducer["alphabet"]
    input_bits = int(transducer["input_bits_per_step"])
    per_state: Dict[str, Any] = {}
    max_distinct = 0
    for state, row in sorted(table.items()):
        distinct = sorted(set(row.values()))
        max_distinct = max(max_distinct, len(distinct))
        bit_sensitive: List[bool] = []
        witnesses: Dict[str, Any] = {}
        for bit_idx in range(input_bits):
            found = None
            for a in alphabet:
                for b in alphabet:
                    if a == b or a[bit_idx] == b[bit_idx]:
                        continue
                    if any(a[k] != b[k] for k in range(input_bits) if k != bit_idx):
                        continue
                    if row[a] != row[b]:
                        found = {"input_a": a, "input_b": b, "next_a": row[a], "next_b": row[b]}
                        break
                if found is not None:
                    break
            bit_sensitive.append(found is not None)
            if found is not None:
                witnesses[f"bit_{bit_idx}"] = found
        per_state[state] = {
            "distinct_next_states": distinct,
            "distinct_next_state_count": len(distinct),
            "min_input_symbols_for_state": len(distinct),
            "min_input_bits_for_state": ceil_log2(len(distinct)),
            "bit_sensitive": bit_sensitive,
            "witnesses": witnesses,
        }
    return {
        "per_state": per_state,
        "max_distinct_next_states": max_distinct,
        "min_input_symbols_needed": max_distinct,
        "min_input_bits_needed": ceil_log2(max_distinct),
        "declared_input_offsets": transducer["input_offsets"],
        "declared_input_bits": input_bits,
        "interface_is_minimal": input_bits == ceil_log2(max_distinct),
    }


def static_zero_input_decay(
    rule: int, w: int, initial_word: Sequence[int], steps: int
) -> Dict[str, Any]:
    """Exact zero-input evolution of a static (v=0) window."""
    interface = window_interface(w, 0)
    new_offsets = interface["new_offsets"]
    input_offsets = interface["input_offsets"]
    word = tuple(int(b) for b in initial_word)
    sequence = [word_str(word)]
    for _ in range(steps):
        pos = {p: word[p] for p in range(w)}
        for off in input_offsets:
            pos[off] = 0
        word = tuple(
            rule_bit(rule, pos[q - 1], pos[q], pos[q + 1]) for q in new_offsets
        )
        sequence.append(word_str(word))
    return {"initial": word_str(tuple(int(b) for b in initial_word)), "zero_input_sequence": sequence}


# ---------------------------------------------------------------------------
# Exact moving-region certificate
# ---------------------------------------------------------------------------

def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def moving_region_certificate(
    sim: LineSim,
    w: int,
    v: int,
    anchor: int,
    horizon: int,
) -> Dict[str, Any]:
    """Exact certificate for the declared moving region over ``t = 0..horizon``."""
    if horizon > sim.steps:
        raise ValueError("horizon must be <= simulation steps")
    interface = window_interface(w, v)
    input_offsets = interface["input_offsets"]
    words = [window_word(sim, t, anchor + v * t, w) for t in range(horizon + 1)]
    input_stream: List[str] = []
    output_stream: List[str] = []
    for t in range(horizon):
        start = anchor + v * t
        bits = tuple(sim.bit_at(t, start + off) for off in input_offsets)
        input_stream.append(word_str(bits))
        output_stream.append(word_str(words[t]))
    lines = [f"rule={sim.rule};w={w};v={v};anchor={anchor};T={horizon}"]
    for t in range(horizon + 1):
        start = anchor + v * t
        for j in range(w):
            i = start + j
            lines.append(f"{i},{t},{sim.bit_at(t, i)}")
    spacetime_text = "\n".join(lines) + "\n"
    word_text = "\n".join(f"{t},{word_str(words[t])}" for t in range(horizon + 1)) + "\n"
    input_text = "\n".join(f"{t},{s}" for t, s in enumerate(input_stream)) + "\n"
    output_text = "\n".join(f"{t},{s}" for t, s in enumerate(output_stream)) + "\n"
    return {
        "rule": sim.rule,
        "seed": list(sim.marked),
        "background": sim.background,
        "window": {"w": w, "v": v, "anchor": anchor},
        "horizon": horizon,
        "window_words": [word_str(word) for word in words],
        "window_word_set": sorted({word_str(word) for word in words}),
        "input_offsets": input_offsets,
        "boundary_input_stream": input_stream,
        "boundary_input_stream_set": sorted(set(input_stream)),
        "boundary_output_stream": output_stream,
        "boundary_output_stream_set": sorted(set(output_stream)),
        "spacetime_sha256": _sha256_text(spacetime_text),
        "window_word_sha256": _sha256_text(word_text),
        "boundary_input_sha256": _sha256_text(input_text),
        "boundary_output_sha256": _sha256_text(output_text),
        "spacetime_cell_count": (horizon + 1) * w,
    }


def velocity_refutation_table(
    sim: LineSim,
    anchor: int,
    w: int,
    v_true: int,
    candidate_velocities: Iterable[int],
) -> List[Dict[str, Any]]:
    """First-step refutation witnesses for candidate velocities at one step."""
    out = []
    base = window_word(sim, 0, anchor, w)
    for v in sorted(set(int(x) for x in candidate_velocities)):
        shifted = window_word(sim, 1, anchor + v, w)
        matches = base == shifted
        out.append(
            {
                "v": v,
                "word_t0_at_anchor": word_str(base),
                "word_t1_at_anchor_plus_v": word_str(shifted),
                "matches": matches,
                "matches_expected_true_speed": (v == v_true) == matches,
            }
        )
    return out
