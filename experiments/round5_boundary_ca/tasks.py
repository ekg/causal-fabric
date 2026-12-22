"""Exact sensor and pinned-actuator placement tasks on boundary processes.

Both tasks compare the actual boundary-process trajectory set with the robust
per-time alphabet Cartesian abstraction.  Sensor feasibility requires that
signatures of distinct initial block states be disjoint across all allowed
trajectories (including all hidden exterior/generator initial states).
Actuator feasibility uses the declared open-loop boundary process: boundary
streams are independent of the block actuator state (scope limit for
feedback-coupled rings).  Exact minimum masks are enumerated over all masks.
"""

from __future__ import annotations

from itertools import product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.contextual_ca import core


def _popcount(x: int) -> int:
    return int(x).bit_count()


# ---------------------------------------------------------------------------
# Sensors
# ---------------------------------------------------------------------------


def sensor_signature_sets(
    trajectories: Sequence[Tuple[Tuple[int, ...], Tuple[int, ...]]],
    w: int,
    h: int,
    mask: int,
) -> Dict[int, set]:
    bits_idx = [i for i in range(w) if (int(mask) >> i) & 1]
    sigsets: Dict[int, set] = {}
    for states, _ in trajectories:
        x0 = int(states[0])
        sig = tuple(
            core.bit(int(states[t]), i)
            for t in range(h + 1)
            for i in bits_idx
        )
        sigsets.setdefault(x0, set()).add(sig)
    return sigsets


def sensor_mask_feasible(
    trajectories: Sequence[Tuple[Tuple[int, ...], Tuple[int, ...]]],
    w: int,
    h: int,
    mask: int,
) -> bool:
    sigsets = sensor_signature_sets(trajectories, w, h, mask)
    x0s = sorted(sigsets)
    for a in range(len(x0s)):
        for b in range(a + 1, len(x0s)):
            if sigsets[x0s[a]] & sigsets[x0s[b]]:
                return False
    return True


def min_sensor_masks(
    trajectories: Sequence[Tuple[Tuple[int, ...], Tuple[int, ...]]],
    w: int,
    h: int,
) -> dict:
    best = w + 1
    masks: List[int] = []
    checked = 0
    feasible_count = 0
    for mask in range(1, 1 << w):
        k = _popcount(mask)
        if k > best:
            continue
        checked += 1
        if sensor_mask_feasible(trajectories, w, h, mask):
            feasible_count += 1
            if k < best:
                best = k
                masks = [mask]
            elif k == best:
                masks.append(mask)
    return {
        "min_sensor_count": best,
        "optimal_masks": sorted(masks),
        "full_state_mask_baseline": w,
        "masks_checked": checked,
        "feasible_masks_checked": feasible_count,
        "trajectory_count": len(trajectories),
    }


def sensor_task_summary(
    actual_trajs: Sequence[Tuple[Tuple[int, ...], Tuple[int, ...]]],
    robust_trajs: Sequence[Tuple[Tuple[int, ...], Tuple[int, ...]]],
    w: int,
    h: int,
) -> dict:
    a = min_sensor_masks(actual_trajs, w, h)
    r = min_sensor_masks(robust_trajs, w, h)
    gain = int(r["min_sensor_count"]) - int(a["min_sensor_count"])
    return {
        "actual": a,
        "robust_alphabet": r,
        "sensor_count_gain_actual_minus_robust": gain,
        "strict_gain": gain > 0,
        "loss": gain < 0,
        "argmin_changed": a["optimal_masks"] != r["optimal_masks"],
        "observation_bits_per_window_actual": a["min_sensor_count"] * (h + 1),
        "observation_bits_per_window_robust": r["min_sensor_count"] * (h + 1),
        "mask_configuration_bits": w,
        "units_note": (
            "location count is primary; observation-stream bits per window and "
            "mask configuration bits are reported separately"
        ),
    }


# ---------------------------------------------------------------------------
# Actuators (pinned cells)
# ---------------------------------------------------------------------------


def pin_next_set(rule: int, w: int, x: int, mask: int, b: int) -> set:
    base = core.block_step(rule, w, x, b)
    pins = [i for i in range(w) if (int(mask) >> i) & 1]
    out = set()
    for ctrl in range(1 << len(pins)):
        y = base
        for j, i in enumerate(pins):
            if (ctrl >> j) & 1:
                y |= 1 << i
            else:
                y &= ~(1 << i)
        out.add(y)
    return out


def actuator_mask_feasible(
    rule: int,
    w: int,
    h: int,
    words: Iterable[Sequence[int]],
    mask: int,
    *,
    target: int = 0,
    initial_states: Optional[Sequence[int]] = None,
) -> bool:
    initials = (
        tuple(sorted(range(1 << w)))
        if initial_states is None
        else tuple(sorted({int(x) for x in initial_states}))
    )
    pins = [i for i in range(w) if (int(mask) >> i) & 1]
    word_list = [tuple(int(b) for b in word) for word in words]
    if not word_list:
        return False
    for word in word_list:
        if len(word) != h:
            raise ValueError("word length must equal h")
        good = {int(target)}
        for t in range(h - 1, -1, -1):
            b = int(word[t])
            next_good = set()
            for x in range(1 << w):
                base = core.block_step(rule, w, x, b)
                for ctrl in range(1 << len(pins)):
                    y = base
                    for j, i in enumerate(pins):
                        if (ctrl >> j) & 1:
                            y |= 1 << i
                        else:
                            y &= ~(1 << i)
                    if y in good:
                        next_good.add(x)
                        break
            good = next_good
            if not good:
                break
        if any(x not in good for x in initials):
            return False
    return True


def min_actuator_masks(
    rule: int,
    w: int,
    h: int,
    words: Iterable[Sequence[int]],
    *,
    target: int = 0,
    initial_states: Optional[Sequence[int]] = None,
) -> dict:
    word_list = sorted({tuple(int(b) for b in word) for word in words})
    best = w + 1
    masks: List[int] = []
    checked = 0
    feasible_count = 0
    for mask in range(0, 1 << w):
        k = _popcount(mask)
        if k > best:
            continue
        checked += 1
        if actuator_mask_feasible(
            rule, w, h, word_list, mask, target=target,
            initial_states=initial_states,
        ):
            feasible_count += 1
            if k < best:
                best = k
                masks = [mask]
            elif k == best:
                masks.append(mask)
    return {
        "min_actuator_count": best,
        "optimal_masks": sorted(masks),
        "full_actuation_baseline": w,
        "empty_actuation_mask_feasible": 0 in masks,
        "masks_checked": checked,
        "feasible_masks_checked": feasible_count,
        "word_count": len(word_list),
    }


def verify_actuator_mask_bruteforce(
    rule: int,
    w: int,
    h: int,
    words: Iterable[Sequence[int]],
    mask: int,
    *,
    target: int = 0,
    initial_states: Optional[Sequence[int]] = None,
    max_control_bits: int = 16,
) -> dict:
    """Independent enumeration of every pin-control schedule for a mask."""
    initials = (
        tuple(sorted(range(1 << w)))
        if initial_states is None
        else tuple(sorted({int(x) for x in initial_states}))
    )
    pins = [i for i in range(w) if (int(mask) >> i) & 1]
    word_list = sorted({tuple(int(b) for b in word) for word in words})
    total_bits = len(pins) * h
    if total_bits > max_control_bits:
        return {
            "ok": None,
            "skipped": True,
            "reason": f"control bits {total_bits} exceeds bound {max_control_bits}",
            "mask": int(mask),
        }
    errors: List[str] = []
    checked = 0
    schedule_count = 1 << total_bits
    for word in word_list:
        for x0 in initials:
            found = False
            for ctrl in range(schedule_count):
                x = int(x0)
                for t in range(h):
                    y = core.block_step(rule, w, x, int(word[t]))
                    for j, i in enumerate(pins):
                        bitv = (ctrl >> (t * len(pins) + j)) & 1
                        if bitv:
                            y |= 1 << i
                        else:
                            y &= ~(1 << i)
                    x = y
                if x == target:
                    found = True
                    break
            checked += 1
            if not found:
                errors.append(f"word={word} x0={x0}: no control schedule reaches {target}")
    return {
        "ok": not errors,
        "skipped": False,
        "errors": errors[:20],
        "mask": int(mask),
        "checked_word_initial_pairs": checked,
        "control_schedules_per_pair": schedule_count,
        "words": [list(w) for w in word_list],
    }


def actuator_task_summary(
    rule: int,
    w: int,
    h: int,
    actual_words: Iterable[Sequence[int]],
    robust_words: Iterable[Sequence[int]],
    *,
    target: int = 0,
) -> dict:
    actual_list = sorted({tuple(int(b) for b in word) for word in actual_words})
    robust_list = sorted({tuple(int(b) for b in word) for word in robust_words})
    a = min_actuator_masks(rule, w, h, actual_list, target=target)
    r = min_actuator_masks(rule, w, h, robust_list, target=target)
    gain = int(r["min_actuator_count"]) - int(a["min_actuator_count"])
    initial_count = 1 << w
    plan_a = initial_count * len(actual_list) * h * int(a["min_actuator_count"])
    plan_r = initial_count * len(robust_list) * h * int(r["min_actuator_count"])
    full_plan_a = initial_count * len(actual_list) * h * w
    full_plan_r = initial_count * len(robust_list) * h * w
    return {
        "actual": a,
        "robust_alphabet": r,
        "actuator_count_gain_actual_minus_robust": gain,
        "strict_gain": gain > 0,
        "loss": gain < 0,
        "argmin_changed": a["optimal_masks"] != r["optimal_masks"],
        "mask_configuration_bits": w,
        "clairvoyant_plan_table_bits_actual": plan_a,
        "clairvoyant_plan_table_bits_robust": plan_r,
        "full_actuation_plan_table_bits_actual": full_plan_a,
        "full_actuation_plan_table_bits_robust": full_plan_r,
        "units_note": (
            "actuator count is primary; clairvoyant plan-table bits and mask "
            "configuration bits are separate description units"
        ),
    }
