"""Exact reference core for Round-15 lane A1 (``homeo_formalism``).

This module formalizes endogenous homeostatic regulation with exact operational
definitions and a deterministic finite-state reference implementation.  It is
a scoping / model milestone: it supplies the shared data model, causal
intervention semantics, exact predicate evaluators, a finite truth table with
declared definitional axioms, and synthetic positive/negative/gauge witnesses.
It does **not** claim a CA closure theorem or an endogenous CA thermostat.

Two finite schemas are supported:

* ``finite_control`` -- a finite structural/observable state ``w``, a finite
  internal controller/memory state ``m`` and a declared deterministic
  microscopic transition ``(w, m, env) -> (w', m')`` with declared resource
  supply levels ``env``.  Used for the synthetic reference schemas and truth
  table witnesses.
* ``eca_ring`` -- an exact elementary cellular automaton ring under the project
  convention ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`` with declared
  pure-shift or general temporal-cycle background, exact trajectory hashes and
  cell-level ``do()`` interventions.  Used for exact CA gauge/intervention
  witnesses.

Separation kept explicit everywhere:

* **environment supply / disturbance** (declared resource availability, damage)
  is exogenous but is not *control*;
* **external control** (a declared schedule event writing organization internal
  state or scripting uptake/readout/actuator outside the microscopic rule) is
  the ``EXT_CONTROL_PRESENT`` atom and is what ``EXOGENOUS`` reports;
* **endogenous control** is an internal sensor/actuator/feedback loop
  implemented by the microscopic transition with no external control event;
* **target class / readout / gauge / window / background phase** are declared
  representations, not intrinsic properties of a trajectory.

All arithmetic is exact integer / Boolean / finite-set arithmetic and hashing is
SHA-256 over deterministic ASCII JSON.  No floating point, RNG, wall clock or
unordered iteration is used.
"""

from __future__ import annotations

import hashlib
import json
from itertools import product
from math import gcd
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Canonical conventions and declared vocabulary
# ---------------------------------------------------------------------------

CONVENTIONS: Dict[str, str] = {
    "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
    "ring": "cell i is bit i of an integer; cell 0 leftmost; neighbours (i-1) mod N and (i+1) mod N",
    "line": "cell i is bit i; positions 0..n-1; outside cells carry declared boundary/background bits",
    "shift": "shift_s(w)[i] = w[(i - s) mod p]; pattern moves right for s > 0",
    "pure_shift_background": "word w minimal spatial period p with F_R(w)=shift_s(w); L=p/gcd(p,s); B_t[i]=w[(i - s*t - phase) mod p]",
    "general_cycle_background": "declared words B_0..B_{L-1}; B_t[i]=words[(cycle_phase + t) mod L][(i - phase_shift) mod p]; raw/signed s = null",
    "defect": "D_t = X_t XOR B_t relative to the declared background phase",
    "exactness": "exact integer/Boolean/finite-set arithmetic and SHA-256 over deterministic ASCII JSON; no floating point/RNG/wall clock",
}

#: Base evidence/behavior atoms.  Every derived predicate is a declared formula
#: over these atoms (plus the definitional axioms in ``AXIOMS``).
BASE_ATOMS: Tuple[str, ...] = (
    "PERSIST",
    "REG_INTERNAL",
    "RESTORE",
    "OVERGROWTH_RESIST",
    "FLUCT_PERSIST",
    "INTERNAL_FEEDBACK",
    "EXT_CONTROL_PRESENT",
    "EXT_CONTROL_REQUIRED",
)

#: Derived predicate formulas: name -> conjunctive list of signed predicate
#: names (strings with a leading ``"not "`` negate).
PREDICATE_FORMULAS: Dict[str, Tuple[str, ...]] = {
    "ENDOGENOUS": ("INTERNAL_FEEDBACK", "not EXT_CONTROL_PRESENT"),
    "EXOGENOUS": ("EXT_CONTROL_PRESENT", "EXT_CONTROL_REQUIRED"),
    "MAINTAIN": (
        "PERSIST",
        "REG_INTERNAL",
        "RESTORE",
        "OVERGROWTH_RESIST",
        "FLUCT_PERSIST",
    ),
    "PERSIST_ONLY": (
        "PERSIST",
        "not REG_INTERNAL",
        "not RESTORE",
        "not OVERGROWTH_RESIST",
        "not EXT_CONTROL_PRESENT",
    ),
    "HOMEOSTATIC_REGULATION": ("MAINTAIN", "ENDOGENOUS"),
}

DERIVED_PREDICATES: Tuple[str, ...] = tuple(PREDICATE_FORMULAS.keys())
ALL_PREDICATES: Tuple[str, ...] = BASE_ATOMS + DERIVED_PREDICATES

#: Definitional axioms that hold for every realizable model under the declared
#: operational evaluators (verified on the concrete model suite).
AXIOMS: List[Dict[str, Any]] = [
    {
        "name": "AX1_feedback_loop_has_actuator",
        "lhs": ["INTERNAL_FEEDBACK"],
        "rhs": ["REG_INTERNAL"],
        "statement": "INTERNAL_FEEDBACK -> REG_INTERNAL (a closed sensor/actuator loop requires internal-state-conditioned uptake/response)",
    },
    {
        "name": "AX2_required_implies_present",
        "lhs": ["EXT_CONTROL_REQUIRED"],
        "rhs": ["EXT_CONTROL_PRESENT"],
        "statement": "EXT_CONTROL_REQUIRED -> EXT_CONTROL_PRESENT (a required external control event is a declared external control event)",
    },
    {
        "name": "AX3_maintain_excludes_required_external_control",
        "lhs": ["MAINTAIN"],
        "rhs": ["not EXT_CONTROL_REQUIRED"],
        "statement": "MAINTAIN -> not EXT_CONTROL_REQUIRED (if every declared behavior passes autonomously, none requires external control)",
    },
]

#: Predicate semantics summary used by the machine-readable formalism output.
PREDICATE_SEMANTICS: Dict[str, str] = {
    "PERSIST": "exact unperturbed trajectory (no damage, declared persist environment schedule) is in the declared target class at every t in 0..H; H >= 1",
    "REG_INTERNAL": "declared uptake/response probe table over internal readout states x supply levels is non-constant in the internal-state coordinate; requires a declared uptake channel",
    "RESTORE": "non-empty damage set; for each damage trial the damaged state is outside the target class, and the exact autonomous trajectory (external control disabled) re-enters the target class within restore_T and stays in class through the declared horizon",
    "OVERGROWTH_RESIST": "requires a declared uptake channel and a non-empty excess schedule with supply above nominal; the autonomous trajectory is in the bounded target class at every t through H, and shows a refusal/decay/saturation signature (structural delta <= 0 on an excess-supplied step)",
    "FLUCT_PERSIST": "requires a declared uptake channel and non-empty fluctuation episodes; each episode starts in the target class, its disturbance is non-trivial (a level differs from nominal), and the autonomous trajectory is in the target class at all t >= disturbance_steps + recovery_T through the episode horizon",
    "INTERNAL_FEEDBACK": "exact causal graph has sensor edge STRUCT->INTERNAL (changing structure changes next internal state), actuator edge INTERNAL->UPTAKE (changing internal state changes uptake delta) and response edge UPTAKE->STRUCT (changing uptake changes structure); i.e. a closed INTERNAL->UPTAKE->STRUCT->INTERNAL cycle",
    "EXT_CONTROL_PRESENT": "the model declares a non-empty external_control schedule of external moment-to-moment state-writing/forcing events outside the microscopic rule",
    "EXT_CONTROL_REQUIRED": "ablation: at least one of PERSIST/RESTORE/OVERGROWTH_RESIST/FLUCT_PERSIST is true with external control enabled and false with external control disabled",
    "ENDOGENOUS": "INTERNAL_FEEDBACK and not EXT_CONTROL_PRESENT (control implemented entirely by the microscopic dynamics; no external moment-to-moment forcing/readout/actuator)",
    "EXOGENOUS": "EXT_CONTROL_PRESENT and EXT_CONTROL_REQUIRED (externally scripted/controlled: declared behavior depends on external control events)",
    "MAINTAIN": "PERSIST and REG_INTERNAL and RESTORE and OVERGROWTH_RESIST and FLUCT_PERSIST (behavioral homeostatic maintenance profile, independent of implementation classification)",
    "PERSIST_ONLY": "PERSIST and not REG_INTERNAL and not RESTORE and not OVERGROWTH_RESIST and not EXT_CONTROL_PRESENT (unperturbed target-class persistence with no internal conditioning, restoration, overgrowth resistance or external control)",
    "HOMEOSTATIC_REGULATION": "MAINTAIN and ENDOGENOUS (endogenous homeostatic regulation under the declared finite definitions and caps)",
}

#: Causal intervention semantics vocabulary (kept strictly separate).
INTERVENTION_SEMANTICS: Dict[str, str] = {
    "do_internal": "set the internal controller/memory component m to a declared value independently of its causal parents, then resume exact dynamics",
    "do_structure": "set the structural/observable component w (or CA organization cells) to a declared value independently of the rest of the model, then resume exact dynamics",
    "do_env": "change the declared environment supply level (resource availability input) without writing organization internal state",
    "do_damage": "apply the declared damage intervention (structural cells/level) at a declared time",
    "do_actuator": "apply a declared external actuator/forcing event that writes organization internal state outside the microscopic rule (counts as EXT_CONTROL_PRESENT)",
    "do_readout": "change the declared observation readout/window/target class only; does not modify the microscopic trajectory",
    "do_background": "change the declared background/ether word, phase or gauge; does not modify the microscopic rule",
    "do_gauge": "apply a declared gauge action (translation, temporal origin, background phase, declared reflection) to the representation; target-class verdicts are invariant only when the declared target class quotients that gauge",
}

OUTCOME_CLASSES: Tuple[str, ...] = (
    "in_target",
    "out_target",
    "uptake",
    "refuse",
    "decay",
    "not_applicable",
)


# ---------------------------------------------------------------------------
# Hashing helpers
# ---------------------------------------------------------------------------


def canonical_json(obj: Any) -> str:
    """Deterministic ASCII JSON (sorted keys, compact separators)."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_json(obj: Any) -> str:
    return sha256_text(canonical_json(obj))


def sha256_file(path: Any) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def to_jsonable(obj: Any) -> Any:
    """Recursively convert tuples/sets and non-string keys into deterministic JSON."""
    if isinstance(obj, dict):
        out: Dict[str, Any] = {}
        for key, value in obj.items():
            if isinstance(key, str):
                jkey = key
            elif isinstance(key, tuple):
                jkey = "|".join(str(x) for x in key)
            else:
                jkey = str(key)
            out[jkey] = to_jsonable(value)
        return out
    if isinstance(obj, (list, tuple)):
        return [to_jsonable(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return sorted((to_jsonable(v) for v in obj), key=lambda x: canonical_json(x))
    if obj is None or isinstance(obj, (str, int, bool)):
        return obj
    if isinstance(obj, float):
        raise TypeError("floating point is not used in this exact core")
    raise TypeError(f"object of type {type(obj).__name__} is not JSON-serializable here")


def model_sha256(model: Dict[str, Any]) -> str:
    """Canonical SHA-256 of a model declaration (underscore keys excluded)."""
    spec = {k: v for k, v in model.items() if not str(k).startswith("_")}
    return sha256_json(to_jsonable(spec))


# ---------------------------------------------------------------------------
# Exact ECA / word / background primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, centre: int, right: int) -> int:
    if not 0 <= int(rule) <= 255:
        raise ValueError(f"ECA rule must be 0..255, got {rule}")
    for bit in (left, centre, right):
        if bit not in (0, 1):
            raise ValueError("binary CA symbols must be 0 or 1")
    return (int(rule) >> (4 * int(left) + 2 * int(centre) + int(right))) & 1


def word_to_int(word: str) -> int:
    if not word:
        raise ValueError("empty word")
    out = 0
    for i, ch in enumerate(word):
        if ch not in "01":
            raise ValueError(f"invalid bit {ch!r}")
        if ch == "1":
            out |= 1 << i
    return out


def int_to_word(x: int, n: int) -> str:
    if n <= 0:
        raise ValueError("width must be positive")
    if x < 0 or x >> n:
        raise ValueError("integer has bits outside requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def rotate_word(word: str, shift: int) -> str:
    """Cyclic word rotation ``rotate_word(w, s)[i] = w[(i - s) mod n]``."""
    n = len(word)
    if n == 0:
        raise ValueError("empty word")
    shift %= n
    return "".join(word[(i - shift) % n] for i in range(n))


def rotate_int(x: int, shift: int, n: int) -> int:
    return word_to_int(rotate_word(int_to_word(x, n), shift), n)


def minimal_spatial_period(word: str) -> int:
    n = len(word)
    for d in range(1, n + 1):
        if n % d == 0 and all(word[i] == word[i % d] for i in range(n)):
            return d
    return n


def canonical_rotation_word(word: str) -> str:
    return min(word[i:] + word[:i] for i in range(len(word)))


def ring_step_int(x: int, rule: int, n: int) -> int:
    if n <= 0:
        raise ValueError("ring must be non-empty")
    mask = (1 << n) - 1
    if x < 0 or x >> n:
        raise ValueError("row has bits outside ring")
    out = 0
    for i in range(n):
        b = rule_bit(
            rule,
            (x >> ((i - 1) % n)) & 1,
            (x >> i) & 1,
            (x >> ((i + 1) % n)) & 1,
        )
        if b:
            out |= 1 << i
    return out & mask


def ring_step_word(word: str, rule: int) -> str:
    return int_to_word(ring_step_int(word_to_int(word), rule, len(word)), len(word))


def background_row(
    background: Dict[str, Any], t: int, n: int
) -> str:
    """Declared background row ``B_t`` for pure-shift or general temporal cycle."""
    if "words" in background:
        words = list(background["words"])
        p = int(background.get("spatial_period", len(words[0])))
        L = len(words)
        cycle_phase = int(background.get("cycle_phase", 0))
        phase_shift = int(background.get("phase_shift", 0))
        word = words[(cycle_phase + t) % L]
        return "".join(word[(i - phase_shift) % p] for i in range(n))
    word = str(background["word"])
    p = len(word)
    if p == 0:
        raise ValueError("background word must be non-empty")
    shift = int(background.get("shift", 0))
    phase = int(background.get("phase", 0))
    return "".join(word[(i - shift * t - phase) % p] for i in range(n))


def verify_pure_shift_background(
    rule: int, word: str, shift: int, phase: int, n: int, time_checks: int
) -> Dict[str, Any]:
    """Exact check ``F_R(B_t) = B_{t+1}`` for a declared pure-shift background."""
    p = len(word)
    checks = 0
    mismatches = 0
    for t in range(time_checks):
        b_t = background_row({"word": word, "shift": shift, "phase": phase}, t, n)
        b_next = background_row({"word": word, "shift": shift, "phase": phase}, t + 1, n)
        got = ring_step_word(b_t, rule)
        checks += 1
        if got != b_next:
            mismatches += 1
    period = minimal_spatial_period(word)
    temporal_period = period // gcd(period, shift % period) if period else 0
    return {
        "rule": rule,
        "word": word,
        "minimal_period": period,
        "shift_raw": shift,
        "shift_mod_p": shift % p,
        "phase": phase,
        "temporal_period_L": temporal_period,
        "n": n,
        "time_checks": checks,
        "mismatches": mismatches,
        "pure_shift_verified": mismatches == 0,
    }


# ---------------------------------------------------------------------------
# State events / interventions
# ---------------------------------------------------------------------------


def _apply_event_finite(model: Dict[str, Any], state: Sequence[Any], event: Dict[str, Any]) -> Tuple[Any, Any]:
    w, m = state
    kind = event["kind"]
    if kind == "set_structure":
        return (event["value"], m)
    if kind == "set_memory":
        return (w, event["value"])
    if kind == "set_state":
        value = event["value"]
        return (value[0], value[1])
    if kind == "add_structure":
        levels = model["structure_levels"]
        w2 = w + int(event.get("delta", 1))
        w2 = max(min(levels), min(max(levels), w2))
        return (w2, m)
    raise ValueError(f"unknown finite event kind {kind!r}")


def _mask_from_event(n: int, event: Dict[str, Any]) -> int:
    kind = event["kind"]
    if kind == "set_mask":
        return int(event["mask"])
    if kind in ("set_cells", "flip_cells"):
        mask = 0
        for c in event["cells"]:
            mask |= 1 << (int(c) % n)
        return mask
    raise ValueError(f"unknown CA event kind {kind!r}")


def _apply_event_ca(model: Dict[str, Any], state: int, event: Dict[str, Any]) -> int:
    n = int(model["n"])
    mask = (1 << n) - 1
    kind = event["kind"]
    if kind == "flip_cells":
        return (state ^ _mask_from_event(n, event)) & mask
    if kind == "set_cells":
        value = int(event.get("value", 1))
        m = _mask_from_event(n, event)
        return ((state | m) if value else (state & ~m)) & mask
    if kind == "set_mask":
        mode = event.get("mode", "assign")
        m = int(event["mask"]) & mask
        if mode == "assign":
            return m
        if mode == "or":
            return (state | m) & mask
        if mode == "xor":
            return (state ^ m) & mask
        raise ValueError(f"unknown set_mask mode {mode!r}")
    raise ValueError(f"unknown CA event kind {kind!r}")


def apply_event(model: Dict[str, Any], state: Any, event: Dict[str, Any]) -> Any:
    if model["kind"] == "finite_control":
        return _apply_event_finite(model, state, event)
    if model["kind"] == "eca_ring":
        return _apply_event_ca(model, int(state), event)
    raise ValueError(f"unknown model kind {model['kind']!r}")


# ---------------------------------------------------------------------------
# Readout, observations, target/set-point class
# ---------------------------------------------------------------------------


def window_indices(window: Optional[Dict[str, Any]], n: int) -> List[int]:
    if window is None or window.get("mode", "full") == "full":
        return list(range(n))
    if window.get("mode") == "interval":
        lo = int(window["lo"])
        hi = int(window["hi"])
        if not (0 <= lo < hi <= n):
            raise ValueError(f"invalid window {window!r} for n={n}")
        return list(range(lo, hi))
    raise ValueError(f"unknown window mode {window!r}")


def canonical_defect_gap_signature(
    defect_positions: Sequence[int], n: int, reflection: bool = False
) -> List[int]:
    """Translation-invariant cyclic gap signature of a defect set."""
    pos = sorted({int(p) % n for p in defect_positions})
    k = len(pos)
    if k == 0:
        return []
    if k == 1:
        return [n]
    gaps = [((pos[(i + 1) % k] - pos[i]) % n) for i in range(k)]
    candidates = [tuple(gaps[i:] + gaps[:i]) for i in range(k)]
    if reflection:
        rev = list(reversed(gaps))
        candidates += [tuple(rev[i:] + rev[:i]) for i in range(k)]
    return list(min(candidates))


def observe_finite(model: Dict[str, Any], state: Sequence[Any], t: int) -> Dict[str, Any]:
    w, m = state
    return {
        "t": int(t),
        "state": [w, m],
        "structure": w,
        "memory": m,
        "readout": f"{w}|{m}",
    }


def observe_ca(
    model: Dict[str, Any],
    state: int,
    t: int,
    window_override: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    n = int(model["n"])
    row_word = int_to_word(int(state), n)
    bg_word = background_row(model["background"], t, n)
    defects = [i for i in range(n) if row_word[i] != bg_word[i]]
    window = window_override if window_override is not None else model.get("window", {"mode": "full"})
    idx = window_indices(window, n)
    window_word = "".join(row_word[i] for i in idx)
    window_defects = [i for i in idx if row_word[i] != bg_word[i]]
    reflection = bool(model.get("gauge", {}).get("reflection", False))
    return {
        "t": int(t),
        "row_word": row_word,
        "background_word": bg_word,
        "defect_positions": defects,
        "defect_count": len(defects),
        "defect_signature": canonical_defect_gap_signature(defects, n, reflection=reflection),
        "ones_count": row_word.count("1"),
        "window": window,
        "window_word": window_word,
        "window_ones": window_word.count("1"),
        "window_defect_positions": window_defects,
        "window_defect_count": len(window_defects),
        "readout": {
            "defect_count": len(defects),
            "defect_signature": canonical_defect_gap_signature(defects, n, reflection=reflection),
            "any_registry_absent": bool(model.get("gauge", {}).get("registry_absent", False)),
        },
    }


def observe(
    model: Dict[str, Any],
    state: Any,
    t: int,
    window_override: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if model["kind"] == "finite_control":
        return observe_finite(model, state, t)
    if model["kind"] == "eca_ring":
        return observe_ca(model, state, t, window_override)
    raise ValueError(f"unknown model kind {model['kind']!r}")


def in_target_class(model: Dict[str, Any], obs: Dict[str, Any]) -> bool:
    """Evaluate the declared target/set-point class predicate on one observation."""
    spec = model["target_class"]
    kind = spec["kind"]
    if kind == "structure_equals":
        return obs["structure"] == spec["value"]
    if kind == "structure_in":
        return obs["structure"] in spec["values"]
    if kind == "structure_at_most":
        return obs["structure"] <= spec["value"]
    if kind == "state_equals":
        return obs["state"] == spec["value"]
    if kind == "defect_count_equals":
        return obs["defect_count"] == spec["value"]
    if kind == "defect_count_in":
        return obs["defect_count"] in spec["values"]
    if kind == "defect_count_at_most":
        return obs["defect_count"] <= spec["value"]
    if kind == "defect_signature_equals":
        refl = bool(spec.get("reflection", False))
        got = canonical_defect_gap_signature(obs["defect_positions"], obs["row_word"].__len__(), reflection=refl)
        return got == list(spec["value"])
    if kind == "window_defect_count_equals":
        return obs["window_defect_count"] == spec["value"]
    if kind == "window_ones_equals":
        return obs["window_ones"] == spec["value"]
    if kind == "ones_count_equals":
        return obs["ones_count"] == spec["value"]
    if kind == "window_word_equals":
        return obs["window_word"] == spec["value"]
    if kind == "row_word_equals":
        return obs["row_word"] == spec["value"]
    raise ValueError(f"unknown target_class kind {kind!r}")


def obs_size(model: Dict[str, Any], obs: Dict[str, Any]) -> int:
    """Declared structural size metric used for overgrowth bounds/deltas."""
    if model["kind"] == "finite_control":
        return int(obs["structure"])
    return int(obs["defect_count"])


# ---------------------------------------------------------------------------
# Trajectory engine (finite control and ECA ring)
# ---------------------------------------------------------------------------


def step_finite(model: Dict[str, Any], state: Sequence[Any], env_level: str) -> Tuple[Any, Any]:
    w, m = state
    key = f"{w}|{m}|{env_level}"
    table = model["transition"]
    if key not in table:
        raise KeyError(f"no declared transition for {key}")
    nxt = table[key]
    return (nxt[0], nxt[1])


def _initial_state(model: Dict[str, Any], schedule: Dict[str, Any]) -> Any:
    if model["kind"] == "finite_control":
        if "initial_state" in schedule:
            s = schedule["initial_state"]
            return (s[0], s[1])
        s = model["initial_state"]
        return (s[0], s[1])
    if "initial_word" in schedule:
        return word_to_int(schedule["initial_word"])
    if "initial_state" in schedule and isinstance(schedule["initial_state"], str):
        return word_to_int(schedule["initial_state"])
    return word_to_int(model["initial_word"])


def _state_string(model: Dict[str, Any], state: Any) -> str:
    if model["kind"] == "finite_control":
        return f"{state[0]}|{state[1]}"
    return int_to_word(int(state), int(model["n"]))


def _group_events(events: Optional[Sequence[Dict[str, Any]]]) -> Dict[int, List[Dict[str, Any]]]:
    grouped: Dict[int, List[Dict[str, Any]]] = {}
    for ev in events or []:
        t = int(ev.get("t", 0))
        grouped.setdefault(t, []).append(ev)
    return grouped


def run_model_trajectory(
    model: Dict[str, Any],
    schedule: Dict[str, Any],
    external_control_enabled: bool = False,
    extra_time_events: Optional[Sequence[Dict[str, Any]]] = None,
    window_override: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Exact deterministic trajectory ``x_0..x_H`` under a declared schedule.

    Ordering conventions (declared):

    * environment supply for step ``t -> t+1`` is ``env_sequence[t]``;
    * for ``eca_ring`` a non-null ``model["supply_actions"][env_level]`` is an
      exact cell mask applied to the row *before* stepping (interface supply);
    * at time ``t`` any external-control event (only when
      ``external_control_enabled``) is applied first, then damage/intervention
      events, then the state is recorded and observed.
    """
    kind = model["kind"]
    env_seq = list(schedule.get("env_sequence", []))
    horizon = int(schedule.get("horizon", len(env_seq)))
    if horizon < 0:
        raise ValueError("horizon must be non-negative")
    if len(env_seq) < horizon:
        raise ValueError("env_sequence shorter than horizon")

    ext_events = model.get("schedules", {}).get("external_control", []) if external_control_enabled else []
    ext_grouped = _group_events(ext_events)
    time_events = list(extra_time_events or [])
    time_grouped = _group_events(time_events)

    state = _initial_state(model, schedule)
    states: List[Any] = []
    for t in range(horizon + 1):
        if t > 0:
            level = env_seq[t - 1]
            if kind == "finite_control":
                state = step_finite(model, state, level)
            elif kind == "eca_ring":
                supply_actions = model.get("supply_actions", {})
                action = supply_actions.get(level) if supply_actions else None
                if action is not None:
                    state = _apply_event_ca(model, int(state), action)
                state = ring_step_int(int(state), int(model["rule"]), int(model["n"]))
            else:
                raise ValueError(f"unknown model kind {kind!r}")
        for ev in ext_grouped.get(t, []):
            state = apply_event(model, state, ev)
        for ev in time_grouped.get(t, []):
            state = apply_event(model, state, ev)
        states.append(state)

    observations = [
        observe(model, state, t, window_override=window_override)
        for t, state in enumerate(states)
    ]
    state_strings = [_state_string(model, s) for s in states]
    payload = {
        "model_sha256": model_sha256(model),
        "kind": kind,
        "initial_state": state_strings[0],
        "env_sequence": env_seq[:horizon],
        "horizon": horizon,
        "external_control_enabled": bool(external_control_enabled),
        "external_control_events_applied": [to_jsonable(ev) for ev in ext_events if int(ev.get("t", 0)) <= horizon],
        "time_events_applied": [to_jsonable(ev) for ev in time_events if int(ev.get("t", 0)) <= horizon],
        "state_sequence": state_strings,
    }
    trajectory_sha256 = sha256_json(payload)
    return {
        "horizon": horizon,
        "env_sequence": env_seq[:horizon],
        "states": states,
        "state_sequence": state_strings,
        "state_hashes": [sha256_text(s) for s in state_strings],
        "observations": observations,
        "trajectory_sha256": trajectory_sha256,
        "payload": payload,
        "external_control_enabled": bool(external_control_enabled),
        "external_control_events_applied": payload["external_control_events_applied"],
        "time_events_applied": payload["time_events_applied"],
    }


# ---------------------------------------------------------------------------
# Uptake probe / REG_INTERNAL
# ---------------------------------------------------------------------------


def _observable_value(model: Dict[str, Any], obs: Dict[str, Any], spec: Dict[str, Any]) -> int:
    kind = spec.get("kind", "structure")
    if kind == "structure":
        return int(obs["structure"])
    if kind == "window_ones":
        return int(obs["window_ones"])
    if kind == "window_defect_count":
        return int(obs["window_defect_count"])
    if kind == "defect_count":
        return int(obs["defect_count"])
    if kind == "cell_value":
        return 1 if obs["row_word"][int(spec["cell"])] == "1" else 0
    raise ValueError(f"unknown observable kind {kind!r}")


def evaluate_uptake_table(model: Dict[str, Any]) -> Dict[str, Any]:
    """Exact internal-state x supply uptake/response table and REG_INTERNAL."""
    if not model.get("has_uptake_channel", False):
        return {
            "evaluated": False,
            "reason": "no_uptake_channel",
            "reg_internal": False,
            "table": {},
            "witness_pairs": [],
            "constant_in_internal_state": True,
        }
    kind = model["kind"]
    probe = model.get("uptake_probe", {})
    if kind == "finite_control":
        w_probe = int(probe.get("structure", 1))
        memory_states = list(probe.get("memory_states", model["memory_states"]))
        supply_levels = list(probe.get("supply_levels", list(model["env_levels"].keys())))
        steps = int(probe.get("steps", 1))
        baseline = probe.get("baseline_supply", "none")
        table: Dict[str, Dict[str, int]] = {}
        response_table: Dict[str, Dict[str, int]] = {}
        cat: Dict[str, Dict[str, str]] = {}
        for m in memory_states:
            table[m] = {}
            response_table[m] = {}
            cat[m] = {}
            for e in supply_levels:
                traj = run_model_trajectory(
                    model,
                    {"env_sequence": [e] * steps, "horizon": steps, "initial_state": [w_probe, m]},
                )
                before = obs_size(model, traj["observations"][0])
                after = obs_size(model, traj["observations"][steps])
                delta = after - before
                table[m][e] = delta
        for m in memory_states:
            base_delta = table[m].get(baseline, 0)
            for e in supply_levels:
                effect = table[m][e] - base_delta
                response_table[m][e] = effect
                cat[m][e] = "uptake" if effect > 0 else ("decay" if effect < 0 else "refuse")
        witness_pairs = []
        for i, m1 in enumerate(memory_states):
            for m2 in memory_states[i + 1 :]:
                for e in supply_levels:
                    if response_table[m1][e] != response_table[m2][e]:
                        witness_pairs.append(
                            {
                                "memory_a": m1,
                                "memory_b": m2,
                                "supply": e,
                                "response_a": response_table[m1][e],
                                "response_b": response_table[m2][e],
                                "raw_delta_a": table[m1][e],
                                "raw_delta_b": table[m2][e],
                            }
                        )
        reg_internal = bool(witness_pairs)
        return {
            "evaluated": True,
            "kind": "finite_control",
            "probe_structure": w_probe,
            "steps": steps,
            "baseline_supply": baseline,
            "memory_states": memory_states,
            "supply_levels": supply_levels,
            "delta_table": table,
            "response_table": response_table,
            "categories": cat,
            "witness_pairs": witness_pairs[:8],
            "reg_internal": reg_internal,
            "constant_in_internal_state": not reg_internal,
            "definition": "response = structural delta under supply level minus structural delta under declared baseline supply; uptake/refuse/decay from sign",
        }
    if kind == "eca_ring":
        configurations = probe.get("configurations", {})
        supply_levels = list(probe.get("supply_levels", list(model.get("supply_actions", {}).keys())))
        steps = int(probe.get("steps", 1))
        baseline = probe.get("baseline_supply", "none")
        obs_spec = probe.get("observable", {"kind": "structure"})
        table = {}
        response_table = {}
        cat = {}
        for name in sorted(configurations):
            table[name] = {}
            response_table[name] = {}
            cat[name] = {}
            for s in supply_levels:
                traj = run_model_trajectory(
                    model,
                    {
                        "env_sequence": [s] * steps,
                        "horizon": steps,
                        "initial_word": configurations[name],
                    },
                )
                before = _observable_value(model, traj["observations"][0], obs_spec)
                after = _observable_value(model, traj["observations"][steps], obs_spec)
                table[name][s] = after - before
        for name in sorted(configurations):
            base_delta = table[name].get(baseline, 0)
            for s in supply_levels:
                effect = table[name][s] - base_delta
                response_table[name][s] = effect
                cat[name][s] = "uptake" if effect > 0 else ("decay" if effect < 0 else "refuse")
        names = sorted(configurations)
        witness_pairs = []
        for i, n1 in enumerate(names):
            for n2 in names[i + 1 :]:
                for s in supply_levels:
                    if response_table[n1][s] != response_table[n2][s]:
                        witness_pairs.append(
                            {
                                "internal_a": n1,
                                "internal_b": n2,
                                "supply": s,
                                "response_a": response_table[n1][s],
                                "response_b": response_table[n2][s],
                                "raw_delta_a": table[n1][s],
                                "raw_delta_b": table[n2][s],
                            }
                        )
        reg_internal = bool(witness_pairs)
        return {
            "evaluated": True,
            "kind": "eca_ring",
            "steps": steps,
            "baseline_supply": baseline,
            "configurations": configurations,
            "supply_levels": supply_levels,
            "observable": obs_spec,
            "delta_table": table,
            "response_table": response_table,
            "categories": cat,
            "witness_pairs": witness_pairs[:8],
            "reg_internal": reg_internal,
            "constant_in_internal_state": not reg_internal,
            "definition": "response = observable delta under supply level minus observable delta under declared baseline supply; uptake/refuse/decay from sign",
        }
    raise ValueError(f"unknown model kind {kind!r}")


# ---------------------------------------------------------------------------
# Causal loop / feedback graph (exact do() step probes)
# ---------------------------------------------------------------------------


def build_causal_graph(model: Dict[str, Any]) -> Dict[str, Any]:
    """Exact causal evidence graph via one-step ``do()`` probes (finite models)."""
    kind = model["kind"]
    if kind != "finite_control":
        return {
            "available": False,
            "reason": "ca_causal_graph_not_evaluated_in_stage_a_formalism",
            "edges": [],
            "internal_feedback": False,
        }
    structures = list(model.get("probe_structures", model["structure_levels"]))
    memory_states = list(model["memory_states"])
    env_levels = list(model["env_levels"].keys())

    def info(w: int, m: Any, e: str) -> Tuple[int, Any, int]:
        w1, m1 = step_finite(model, (w, m), e)
        return (w1, m1, w1 - w)

    edge_witness: Dict[str, Optional[Dict[str, Any]]] = {}

    # SENSOR: STRUCT -> INTERNAL (do_structure changes next internal state)
    witness = None
    for m in memory_states:
        for e in env_levels:
            for i, wa in enumerate(structures):
                for wb in structures[i + 1 :]:
                    if info(wa, m, e)[1] != info(wb, m, e)[1]:
                        witness = {
                            "memory": m,
                            "supply": e,
                            "structure_a": wa,
                            "structure_b": wb,
                            "next_memory_a": info(wa, m, e)[1],
                            "next_memory_b": info(wb, m, e)[1],
                        }
                        break
                if witness:
                    break
            if witness:
                break
        if witness:
            break
    edge_witness["STRUCT->INTERNAL"] = witness

    # ACTUATOR: INTERNAL -> UPTAKE (do_internal changes the declared
    # internal-state x supply response table; same condition as REG_INTERNAL).
    uptake_eval = evaluate_uptake_table(model)
    actuator_witness = None
    if uptake_eval["evaluated"] and uptake_eval["witness_pairs"]:
        wp = uptake_eval["witness_pairs"][0]
        actuator_witness = {
            "internal_a": wp.get("memory_a"),
            "internal_b": wp.get("memory_b"),
            "supply": wp.get("supply"),
            "response_a": wp.get("response_a"),
            "response_b": wp.get("response_b"),
            "source": "evaluate_uptake_table response probe",
        }
    edge_witness["INTERNAL->UPTAKE"] = actuator_witness

    # RESPONSE: UPTAKE -> STRUCT (a differing uptake delta yields a differing
    # next structure by the exact transition w' = w + delta).
    response_witness = None
    if actuator_witness is not None:
        response_witness = {
            "internal_a": actuator_witness["internal_a"],
            "internal_b": actuator_witness["internal_b"],
            "supply": actuator_witness["supply"],
            "note": "differing response/delta implies differing next structure for the exact step",
        }
    edge_witness["UPTAKE->STRUCT"] = response_witness

    # Additional causal edges for the table.
    witness = None
    for w in structures:
        for m in memory_states:
            for i, ea in enumerate(env_levels):
                for eb in env_levels[i + 1 :]:
                    if info(w, m, ea)[2] != info(w, m, eb)[2]:
                        witness = {"structure": w, "memory": m, "supply_a": ea, "supply_b": eb}
                        break
                if witness:
                    break
            if witness:
                break
        if witness:
            break
    edge_witness["ENV->UPTAKE"] = witness

    witness = None
    for w in structures:
        for m in memory_states:
            for i, ea in enumerate(env_levels):
                for eb in env_levels[i + 1 :]:
                    if info(w, m, ea)[1] != info(w, m, eb)[1]:
                        witness = {"structure": w, "memory": m, "supply_a": ea, "supply_b": eb}
                        break
                if witness:
                    break
            if witness:
                break
        if witness:
            break
    edge_witness["ENV->INTERNAL"] = witness

    witness = None
    for w in structures:
        for m in memory_states:
            for i, ea in enumerate(env_levels):
                for eb in env_levels[i + 1 :]:
                    if info(w, m, ea)[0] != info(w, m, eb)[0]:
                        witness = {"structure": w, "memory": m, "supply_a": ea, "supply_b": eb}
                        break
                if witness:
                    break
            if witness:
                break
        if witness:
            break
    edge_witness["ENV->STRUCT"] = witness

    edges = sorted(name for name, w in edge_witness.items() if w is not None)
    internal_feedback = (
        edge_witness["STRUCT->INTERNAL"] is not None
        and edge_witness["INTERNAL->UPTAKE"] is not None
        and edge_witness["UPTAKE->STRUCT"] is not None
    )
    return {
        "available": True,
        "nodes": ["ENV", "STRUCT", "INTERNAL", "UPTAKE"],
        "edges": edges,
        "edge_witnesses": edge_witness,
        "sensor_edge": edge_witness["STRUCT->INTERNAL"] is not None,
        "actuator_edge": edge_witness["INTERNAL->UPTAKE"] is not None,
        "response_edge": edge_witness["UPTAKE->STRUCT"] is not None,
        "internal_feedback": bool(internal_feedback),
        "loop": "INTERNAL->UPTAKE->STRUCT->INTERNAL" if internal_feedback else None,
        "scope": "one-step exact do() probes over declared finite structure/memory/supply alphabets; no unbounded claim",
    }


# ---------------------------------------------------------------------------
# Behavioral evaluators
# ---------------------------------------------------------------------------


def _schedule_states_summary(traj: Dict[str, Any]) -> List[str]:
    return list(traj["state_sequence"])


def evaluate_persist(
    model: Dict[str, Any], external_control_enabled: bool = False
) -> Dict[str, Any]:
    schedule = model.get("schedules", {}).get("persist")
    if not schedule:
        return {"evaluated": False, "reason": "no_persist_schedule", "truth": False}
    traj = run_model_trajectory(model, schedule, external_control_enabled=external_control_enabled)
    obs = traj["observations"]
    flags = [in_target_class(model, o) for o in obs]
    failure_times = [o["t"] for o, ok in zip(obs, flags) if not ok]
    truth = bool(traj["horizon"] >= 1 and len(obs) == traj["horizon"] + 1 and not failure_times)
    return {
        "evaluated": True,
        "truth": truth,
        "external_control_enabled": bool(external_control_enabled),
        "horizon": traj["horizon"],
        "checked_times": len(obs),
        "in_class_count": sum(1 for x in flags if x),
        "failure_times": failure_times,
        "first_failure_t": failure_times[0] if failure_times else None,
        "state_sequence": _schedule_states_summary(traj),
        "trajectory_sha256": traj["trajectory_sha256"],
        "target_class": model["target_class"],
    }


def evaluate_restore(
    model: Dict[str, Any], external_control_enabled: bool = False
) -> Dict[str, Any]:
    trials = list(model.get("schedules", {}).get("damage_trials", []))
    if not trials:
        return {
            "evaluated": False,
            "reason": "empty_damage_set",
            "truth": False,
            "trials": [],
        }
    records = []
    all_pass = True
    for trial in trials:
        env_seq = list(trial.get("env_sequence", model.get("schedules", {}).get("persist", {}).get("env_sequence", [])))
        horizon = int(trial.get("horizon", len(env_seq)))
        schedule = {"env_sequence": env_seq, "horizon": horizon}
        if "initial_state" in trial:
            schedule["initial_state"] = trial["initial_state"]
        t_d = int(trial["time"])
        recovery_T = int(trial["recovery_T"])
        ev = dict(trial["event"])
        ev["t"] = t_d
        traj = run_model_trajectory(
            model,
            schedule,
            external_control_enabled=external_control_enabled,
            extra_time_events=[ev],
        )
        obs = traj["observations"]
        flags = [in_target_class(model, o) for o in obs]
        damaged_out_of_target = not flags[t_d]
        return_t = None
        for t in range(t_d, horizon + 1):
            if flags[t]:
                return_t = t
                break
        returned_within_T = return_t is not None and (return_t - t_d) <= recovery_T
        stayed_in_class = bool(returned_within_T and all(flags[t] for t in range(return_t, horizon + 1)))
        passed = bool(damaged_out_of_target and returned_within_T and stayed_in_class)
        all_pass = all_pass and passed
        records.append(
            {
                "trial_id": trial.get("id", f"trial_{len(records)}"),
                "time": t_d,
                "recovery_T": recovery_T,
                "horizon": horizon,
                "damage_event": to_jsonable(ev),
                "damaged_out_of_target": damaged_out_of_target,
                "return_time": return_t,
                "steps_to_return": (return_t - t_d) if return_t is not None else None,
                "returned_within_T": returned_within_T,
                "stayed_in_class": stayed_in_class,
                "passed": passed,
                "state_sequence": _schedule_states_summary(traj),
                "trajectory_sha256": traj["trajectory_sha256"],
            }
        )
    return {
        "evaluated": True,
        "truth": bool(all_pass),
        "external_control_enabled": bool(external_control_enabled),
        "trials_count": len(records),
        "trials_passed": sum(1 for r in records if r["passed"]),
        "trials": records,
    }


def evaluate_overgrowth(
    model: Dict[str, Any], external_control_enabled: bool = False
) -> Dict[str, Any]:
    schedules = model.get("schedules", {})
    schedule = schedules.get("excess")
    if not schedule:
        return {"evaluated": False, "reason": "no_excess_schedule", "truth": False}
    if not model.get("has_uptake_channel", False):
        return {"evaluated": False, "reason": "no_uptake_channel", "truth": False}
    env_levels = model["env_levels"]
    nominal = model.get("nominal_env", "nominal")
    env_seq = list(schedule["env_sequence"])
    horizon = int(schedule.get("horizon", len(env_seq)))
    excess_steps = [t for t in range(horizon) if env_levels[env_seq[t]] > env_levels[nominal]]
    if not excess_steps:
        return {
            "evaluated": False,
            "reason": "excess_schedule_not_above_nominal",
            "truth": False,
            "excess_steps": [],
        }
    traj = run_model_trajectory(model, schedule, external_control_enabled=external_control_enabled)
    obs = traj["observations"]
    flags = [in_target_class(model, o) for o in obs]
    bound = int(model.get("overgrowth_bound", max(model.get("structure_levels", [0]))))
    sizes = [obs_size(model, o) for o in obs]
    in_target_all = all(flags)
    within_bound = all(s <= bound for s in sizes)
    deltas = [sizes[t + 1] - sizes[t] for t in range(horizon)]
    refusal_signature_steps = [t for t in excess_steps if deltas[t] <= 0]
    truth = bool(in_target_all and within_bound and bool(refusal_signature_steps))
    return {
        "evaluated": True,
        "truth": truth,
        "external_control_enabled": bool(external_control_enabled),
        "horizon": horizon,
        "overgrowth_bound": bound,
        "excess_steps": excess_steps,
        "in_target_all": in_target_all,
        "within_bound": within_bound,
        "max_size_observed": max(sizes) if sizes else None,
        "refusal_or_decay_steps": refusal_signature_steps,
        "sizes": sizes,
        "deltas": deltas,
        "state_sequence": _schedule_states_summary(traj),
        "trajectory_sha256": traj["trajectory_sha256"],
    }


def evaluate_fluct(
    model: Dict[str, Any], external_control_enabled: bool = False
) -> Dict[str, Any]:
    sched = model.get("schedules", {}).get("fluctuation")
    if not sched or not sched.get("episodes"):
        return {"evaluated": False, "reason": "no_fluctuation_episodes", "truth": False}
    if not model.get("has_uptake_channel", False):
        return {"evaluated": False, "reason": "no_uptake_channel", "truth": False}
    env_levels = model["env_levels"]
    nominal = model.get("nominal_env", "nominal")
    records = []
    all_pass = True
    for idx, ep in enumerate(sched["episodes"]):
        disturbance = list(ep["disturbance"])
        recovery_steps = int(ep["recovery_steps"])
        recovery_T = int(ep["recovery_T"])
        nontrivial = any(env_levels[lvl] != env_levels[nominal] for lvl in disturbance)
        env_seq = disturbance + [nominal] * recovery_steps
        horizon = len(env_seq)
        schedule = {"env_sequence": env_seq, "horizon": horizon}
        if "initial_state" in ep:
            schedule["initial_state"] = ep["initial_state"]
        traj = run_model_trajectory(model, schedule, external_control_enabled=external_control_enabled)
        obs = traj["observations"]
        flags = [in_target_class(model, o) for o in obs]
        d = len(disturbance)
        initial_in_target = flags[0]
        declaration_ok = bool(nontrivial and recovery_T <= recovery_steps)
        check_from = d + recovery_T
        in_target_from_check = all(flags[t] for t in range(check_from, horizon + 1))
        passed = bool(declaration_ok and initial_in_target and in_target_from_check)
        all_pass = all_pass and passed
        records.append(
            {
                "episode_id": ep.get("id", f"episode_{idx}"),
                "disturbance": disturbance,
                "recovery_steps": recovery_steps,
                "recovery_T": recovery_T,
                "nontrivial_disturbance": nontrivial,
                "initial_in_target": initial_in_target,
                "check_from": check_from,
                "in_target_from_check": in_target_from_check,
                "passed": passed,
                "state_sequence": _schedule_states_summary(traj),
                "trajectory_sha256": traj["trajectory_sha256"],
            }
        )
    return {
        "evaluated": True,
        "truth": bool(all_pass),
        "external_control_enabled": bool(external_control_enabled),
        "episodes_count": len(records),
        "episodes_passed": sum(1 for r in records if r["passed"]),
        "episodes": records,
    }


# ---------------------------------------------------------------------------
# External control ablation and model evaluation
# ---------------------------------------------------------------------------


BEHAVIOR_NAMES: Tuple[str, ...] = (
    "PERSIST",
    "RESTORE",
    "OVERGROWTH_RESIST",
    "FLUCT_PERSIST",
)


def _external_control_ablation(model: Dict[str, Any]) -> Dict[str, Any]:
    declared = list(model.get("schedules", {}).get("external_control", []))
    present = bool(declared)
    autonomous = {
        "PERSIST": evaluate_persist(model, external_control_enabled=False)["truth"],
        "RESTORE": evaluate_restore(model, external_control_enabled=False)["truth"],
        "OVERGROWTH_RESIST": evaluate_overgrowth(model, external_control_enabled=False)["truth"],
        "FLUCT_PERSIST": evaluate_fluct(model, external_control_enabled=False)["truth"],
    }
    controlled = {
        "PERSIST": evaluate_persist(model, external_control_enabled=True)["truth"],
        "RESTORE": evaluate_restore(model, external_control_enabled=True)["truth"],
        "OVERGROWTH_RESIST": evaluate_overgrowth(model, external_control_enabled=True)["truth"],
        "FLUCT_PERSIST": evaluate_fluct(model, external_control_enabled=True)["truth"],
    }
    gained = [b for b in BEHAVIOR_NAMES if controlled[b] and not autonomous[b]]
    lost = [b for b in BEHAVIOR_NAMES if autonomous[b] and not controlled[b]]
    required = bool(gained)
    return {
        "declared_events": len(declared),
        "present": present,
        "required": required,
        "gained_with_control": gained,
        "lost_with_control": lost,
        "autonomous_behaviors": autonomous,
        "controlled_behaviors": controlled,
    }


def resolve_predicate(name: str, atoms: Dict[str, bool]) -> bool:
    """Evaluate a base atom or derived predicate formula from base atoms."""
    if name in BASE_ATOMS:
        return bool(atoms[name])
    if name not in PREDICATE_FORMULAS:
        raise KeyError(f"unknown predicate {name!r}")
    terms = PREDICATE_FORMULAS[name]
    for term in terms:
        if term.startswith("not "):
            if resolve_predicate(term[4:], atoms):
                return False
        else:
            if not resolve_predicate(term, atoms):
                return False
    return True


def derive_predicates(atoms: Dict[str, bool]) -> Dict[str, bool]:
    return {name: resolve_predicate(name, atoms) for name in DERIVED_PREDICATES}


def _eval_conjunction(terms: Sequence[str], assignment: Dict[str, bool]) -> bool:
    for term in terms:
        if term.startswith("not "):
            if resolve_predicate(term[4:], assignment):
                return False
        else:
            if not resolve_predicate(term, assignment):
                return False
    return True


def axiom_violations(atoms: Dict[str, bool]) -> List[str]:
    violations = []
    for ax in AXIOMS:
        if _eval_conjunction(ax["lhs"], atoms) and not _eval_conjunction(ax["rhs"], atoms):
            violations.append(ax["name"])
    return violations


def evaluate_model(model: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate every declared predicate and record exact evidence."""
    persist = evaluate_persist(model, external_control_enabled=False)
    restore = evaluate_restore(model, external_control_enabled=False)
    overgrowth = evaluate_overgrowth(model, external_control_enabled=False)
    fluct = evaluate_fluct(model, external_control_enabled=False)
    uptake = evaluate_uptake_table(model)
    graph = build_causal_graph(model)
    ablation = _external_control_ablation(model)

    atoms: Dict[str, bool] = {
        "PERSIST": bool(persist["truth"]),
        "REG_INTERNAL": bool(uptake["reg_internal"]),
        "RESTORE": bool(restore["truth"]),
        "OVERGROWTH_RESIST": bool(overgrowth["truth"]),
        "FLUCT_PERSIST": bool(fluct["truth"]),
        "INTERNAL_FEEDBACK": bool(graph["internal_feedback"]),
        "EXT_CONTROL_PRESENT": bool(ablation["present"]),
        "EXT_CONTROL_REQUIRED": bool(ablation["required"]),
    }
    derived = derive_predicates(atoms)
    vector = {name: (atoms[name] if name in BASE_ATOMS else derived[name]) for name in ALL_PREDICATES}
    violations = axiom_violations(atoms)
    return {
        "id": model["id"],
        "kind": model["kind"],
        "description": model.get("description", ""),
        "model_sha256": model_sha256(model),
        "atoms": atoms,
        "derived": derived,
        "predicate_vector": vector,
        "axiom_violations": violations,
        "evidence": {
            "persist": persist,
            "restore_autonomous": restore,
            "overgrowth": overgrowth,
            "fluctuation": fluct,
            "uptake": uptake,
            "causal_graph": graph,
            "external_control_ablation": ablation,
        },
    }


# ---------------------------------------------------------------------------
# Exhaustive truth table over admissible base-atom assignments
# ---------------------------------------------------------------------------


def build_truth_table() -> Dict[str, Any]:
    assignments: List[Dict[str, Any]] = []
    admissible: List[Dict[str, Any]] = []
    for bits in product([False, True], repeat=len(BASE_ATOMS)):
        atoms = dict(zip(BASE_ATOMS, bits))
        violations = axiom_violations(atoms)
        predicates = {
            name: resolve_predicate(name, atoms) for name in ALL_PREDICATES
        }
        rec = {
            "index": len(assignments),
            "atoms": atoms,
            "predicates": predicates,
            "admissible": not violations,
            "axiom_violations": violations,
        }
        assignments.append(rec)
        if not violations:
            admissible.append(rec)

    implications: List[Dict[str, Any]] = []
    non_implications: List[Dict[str, Any]] = []
    for lhs in ALL_PREDICATES:
        for rhs in ALL_PREDICATES:
            if lhs == rhs:
                continue
            countermodels = [
                rec for rec in admissible if rec["predicates"][lhs] and not rec["predicates"][rhs]
            ]
            valid = len(countermodels) == 0
            entry = {
                "lhs": lhs,
                "rhs": rhs,
                "valid": valid,
                "countermodel_count": len(countermodels),
                "countermodel_atoms": [
                    {k: bool(v) for k, v in rec["atoms"].items()} for rec in countermodels[:2]
                ],
            }
            if valid:
                implications.append(entry)
            else:
                non_implications.append(entry)
    return {
        "base_atoms": list(BASE_ATOMS),
        "derived_predicates": list(DERIVED_PREDICATES),
        "all_predicates": list(ALL_PREDICATES),
        "predicate_formulas": {k: list(v) for k, v in PREDICATE_FORMULAS.items()},
        "axioms": AXIOMS,
        "models_total": len(assignments),
        "admissible_models": len(admissible),
        "inadmissible_models": len(assignments) - len(admissible),
        "implications": implications,
        "implication_count": len(implications),
        "non_implications": non_implications,
        "non_implication_count": len(non_implications),
        "note": (
            "Truth table is exact over all 2^8 base-atom assignments filtered by the declared "
            "definitional axioms; bounded finite semantics, not an unbounded claim."
        ),
    }


def headline_coverage(
    ledger: Sequence[Dict[str, Any]],
    concrete_vectors: Dict[str, Dict[str, bool]],
    truth_table: Dict[str, Any],
) -> Dict[str, Any]:
    """Check a declared implication ledger against the truth table and concrete models."""
    rows: List[Dict[str, Any]] = []
    uncovered_invalid: List[str] = []
    concrete_violations_valid: List[str] = []
    admissible = []
    # Reconstruct admissible assignments for exact truth-table checks.
    for bits in product([False, True], repeat=len(BASE_ATOMS)):
        atoms = dict(zip(BASE_ATOMS, bits))
        if axiom_violations(atoms):
            continue
        preds = {name: resolve_predicate(name, atoms) for name in ALL_PREDICATES}
        admissible.append(preds)
    for item in ledger:
        lhs_terms = list(item["lhs"])
        rhs_terms = list(item["rhs"])
        expected = bool(item["expected"])
        tt_violations = sum(
            1
            for preds in admissible
            if _eval_conjunction(lhs_terms, preds) and not _eval_conjunction(rhs_terms, preds)
        )
        tt_valid = tt_violations == 0
        concrete_witnesses = []
        concrete_viols = []
        for model_id, vector in sorted(concrete_vectors.items()):
            if _eval_conjunction(lhs_terms, vector) and not _eval_conjunction(rhs_terms, vector):
                concrete_viols.append(model_id)
        if expected:
            if concrete_viols:
                concrete_violations_valid.append(item["implication"])
            status = "valid_truth_table_and_concrete_no_violation" if (tt_valid and not concrete_viols) else "unexpected"
        else:
            concrete_witnesses = concrete_viols
            if not concrete_witnesses:
                uncovered_invalid.append(item["implication"])
            status = "refuted_by_concrete_model" if concrete_witnesses else "uncovered"
        rows.append(
            {
                "lhs": lhs_terms,
                "rhs": rhs_terms,
                "implication": item["implication"],
                "expected_valid": expected,
                "truth_table_valid": tt_valid,
                "truth_table_violations": tt_violations,
                "concrete_violating_models": concrete_witnesses,
                "status": status,
            }
        )
    valid_rows = [r for r in rows if r["expected_valid"]]
    invalid_rows = [r for r in rows if not r["expected_valid"]]
    return {
        "ledger_entries": len(rows),
        "valid_entries": len(valid_rows),
        "invalid_entries": len(invalid_rows),
        "invalid_covered_by_concrete_model": sum(1 for r in invalid_rows if r["concrete_violating_models"]),
        "invalid_uncovered": len(uncovered_invalid),
        "valid_entries_with_concrete_violations": len(concrete_violations_valid),
        "valid_entries_not_truth_table_valid": sum(1 for r in valid_rows if not r["truth_table_valid"]),
        "rows": rows,
        "uncovered_invalid": uncovered_invalid,
        "concrete_violations_valid": concrete_violations_valid,
    }


# ---------------------------------------------------------------------------
# CA gauge / intervention helpers
# ---------------------------------------------------------------------------


def ca_translate_model(model: Dict[str, Any], shift: int) -> Dict[str, Any]:
    """Return a model with initial word and pure-shift phase translated by ``shift``."""
    out = json.loads(json.dumps(to_jsonable({k: v for k, v in model.items() if not str(k).startswith("_")})))
    n = int(out["n"])
    out["initial_word"] = rotate_word(out["initial_word"], shift)
    bg = dict(out["background"])
    if "word" in bg:
        bg["phase"] = int(bg.get("phase", 0)) + shift
    else:
        bg["phase_shift"] = int(bg.get("phase_shift", 0)) + shift
    out["background"] = bg
    out["id"] = f"{out['id']}_shift{shift}"
    return out


def ca_gauge_cases(model: Dict[str, Any]) -> Dict[str, Any]:
    """Exact translation / temporal-origin / phase / window gauge witnesses on a CA model."""
    n = int(model["n"])
    base = run_model_trajectory(model, model["schedules"]["persist"])
    base_rows = [o["row_word"] for o in base["observations"]]
    base_obs = base["observations"]
    base_in_target = all(in_target_class(model, o) for o in base_obs)
    base_norm = sha256_json([canonical_rotation_word(r) for r in base_rows])

    # Translation gauge.
    translation_records = []
    for shift in (1, 2, 3):
        shifted_model = ca_translate_model(model, shift)
        traj = run_model_trajectory(shifted_model, shifted_model["schedules"]["persist"])
        rows = [o["row_word"] for o in traj["observations"]]
        commutes = all(rotate_word(r, shift) == s for r, s in zip(base_rows, rows))
        norm_shifted = sha256_json([canonical_rotation_word(r) for r in rows])
        target_ok = all(in_target_class(shifted_model, o) for o in traj["observations"])
        translation_records.append(
            {
                "shift": shift,
                "translation_commutes": commutes,
                "raw_trajectory_hashes_differ": traj["trajectory_sha256"] != base["trajectory_sha256"],
                "normalized_rotation_hash_equal": norm_shifted == base_norm,
                "target_class_invariant": target_ok,
                "shifted_trajectory_sha256": traj["trajectory_sha256"],
                "rows": rows,
            }
        )

    # Temporal-origin gauge: start at state/background at t_shift.
    t_shift = int(model.get("gauge", {}).get("temporal_origin_shift", 2))
    t_shift = min(t_shift, base["horizon"])
    bg_at = background_row(model["background"], t_shift, n)
    row_at = base_rows[t_shift]
    temporal_model = json.loads(json.dumps(to_jsonable({k: v for k, v in model.items() if not str(k).startswith("_")})))
    temporal_model["initial_word"] = row_at
    temporal_model["id"] = f"{model['id']}_temporal_origin{t_shift}"
    bg = dict(temporal_model["background"])
    if "word" in bg:
        bg["phase"] = int(bg.get("phase", 0)) + int(bg.get("shift", 0)) * t_shift
    else:
        bg["cycle_phase"] = int(bg.get("cycle_phase", 0)) + t_shift
    temporal_model["background"] = bg
    remaining_horizon = max(0, base["horizon"] - t_shift)
    temporal_schedule = {
        "env_sequence": base["env_sequence"][t_shift:],
        "horizon": remaining_horizon,
    }
    temporal_traj = run_model_trajectory(temporal_model, temporal_schedule)
    temporal_rows = [o["row_word"] for o in temporal_traj["observations"]]
    temporal_match = temporal_rows == base_rows[t_shift:]
    temporal_target_ok = all(in_target_class(temporal_model, o) for o in temporal_traj["observations"]) if temporal_rows else False
    temporal_record = {
        "t_shift": t_shift,
        "row_at_shift": row_at,
        "background_at_shift": bg_at,
        "subtrajectory_matches": temporal_match,
        "raw_trajectory_hashes_differ": temporal_traj["trajectory_sha256"] != base["trajectory_sha256"],
        "target_class_invariant": temporal_target_ok,
        "temporal_trajectory_sha256": temporal_traj["trajectory_sha256"],
        "rows": temporal_rows,
    }

    # Observation-window sensitivity: same exact trajectory, declared window changes.
    window = model.get("gauge", {}).get("window_sensitivity")
    window_record: Dict[str, Any] = {"available": False}
    if window:
        narrow = {"mode": "interval", "lo": int(window["lo"]), "hi": int(window["hi"])}
        narrow_failures = []
        full_failures = []
        for o in base_obs:
            full_failures.append(not in_target_class(model, o))
            obs_narrow = observe_ca(model, word_to_int(o["row_word"]), o["t"], window_override=narrow)
            # Evaluate the same declared target on the narrow-window observation.
            spec = model["target_class"]
            ok = True
            if spec["kind"] == "window_defect_count_equals":
                ok = obs_narrow["window_defect_count"] == spec["value"]
            elif spec["kind"] == "window_ones_equals":
                ok = obs_narrow["window_ones"] == spec["value"]
            elif spec["kind"] == "window_word_equals":
                ok = obs_narrow["window_word"] == spec["value"]
            elif spec["kind"] == "defect_count_equals":
                ok = obs_narrow["defect_count"] == spec["value"]
            narrow_failures.append(not ok)
        window_record = {
            "available": True,
            "window": narrow,
            "full_window_target_all_times": not any(full_failures),
            "narrow_window_target_all_times": not any(narrow_failures),
            "verdict_changes_with_window": (not any(full_failures)) and any(narrow_failures),
            "narrow_failure_times": [o["t"] for o, bad in zip(base_obs, narrow_failures) if bad],
            "narrow_window_defect_counts": [
                observe_ca(model, word_to_int(o["row_word"]), o["t"], window_override=narrow)["window_defect_count"]
                for o in base_obs
            ],
        }

    # Background-phase sensitivity: relative defect readout changes with declared phase.
    phase_record: Dict[str, Any] = {"available": False}
    bg = model["background"]
    if "word" in bg and len(bg["word"]) > 1:
        alt_model = json.loads(json.dumps(to_jsonable({k: v for k, v in model.items() if not str(k).startswith("_")})))
        alt_bg = dict(alt_model["background"])
        # Same physical row, misdeclared background phase: compare raw defect sets.
        alt_bg["phase"] = int(alt_bg.get("phase", 0)) + 1
        alt_model["background"] = alt_bg
        alt_obs = observe_ca(alt_model, word_to_int(base_rows[0]), 0)
        base_obs0 = base_obs[0]
        phase_record = {
            "available": True,
            "base_phase": bg.get("phase", 0),
            "alt_phase": alt_bg["phase"],
            "base_defect_positions": base_obs0["defect_positions"],
            "alt_defect_positions": alt_obs["defect_positions"],
            "raw_defect_sets_differ": base_obs0["defect_positions"] != alt_obs["defect_positions"],
            "base_defect_gap_signature": base_obs0["defect_signature"],
            "alt_defect_gap_signature": alt_obs["defect_signature"],
            "gap_signature_invariant_under_phase_mismatch": base_obs0["defect_signature"] == alt_obs["defect_signature"],
        }

    return {
        "base": {
            "model_id": model["id"],
            "n": n,
            "rows": base_rows,
            "trajectory_sha256": base["trajectory_sha256"],
            "normalized_rotation_trajectory_sha256": base_norm,
            "target_all_times": base_in_target,
            "observations": base_obs,
        },
        "translation": {
            "records": translation_records,
            "all_commute": all(r["translation_commutes"] for r in translation_records),
            "all_raw_hashes_differ": all(r["raw_trajectory_hashes_differ"] for r in translation_records),
            "all_normalized_equal": all(r["normalized_rotation_hash_equal"] for r in translation_records),
            "all_target_invariant": all(r["target_class_invariant"] for r in translation_records),
        },
        "temporal_origin": temporal_record,
        "window_sensitivity": window_record,
        "background_phase": phase_record,
    }


def ca_do_interventions(model: Dict[str, Any]) -> Dict[str, Any]:
    """Exact cell-level ``do()`` intervention trajectory evidence on a CA model."""
    schedule = model["schedules"]["persist"]
    base = run_model_trajectory(model, schedule)
    n = int(model["n"])
    # Damage / do_structure: flip declared organization cells at t=1.
    damage_cells = list(model.get("gauge", {}).get("intervention_cells", [0]))
    damage_event = {"t": 1, "kind": "flip_cells", "cells": damage_cells}
    damaged = run_model_trajectory(
        model, schedule, external_control_enabled=False, extra_time_events=[damage_event]
    )
    # External actuator / do_actuator: model variant carrying a declared
    # external_control schedule writing declared cells at t=1.
    control_event = {"t": 1, "kind": "set_cells", "cells": damage_cells, "value": 1}
    with_control = json.loads(json.dumps(to_jsonable({k: v for k, v in model.items() if not str(k).startswith("_")})))
    with_control.setdefault("schedules", {})["external_control"] = [control_event]
    with_control["id"] = f"{model['id']}_with_external_control"
    controlled = run_model_trajectory(with_control, schedule, external_control_enabled=True)
    return {
        "base_trajectory_sha256": base["trajectory_sha256"],
        "base_rows": [o["row_word"] for o in base["observations"]],
        "do_damage_event": to_jsonable(damage_event),
        "damage_trajectory_sha256": damaged["trajectory_sha256"],
        "damage_rows": [o["row_word"] for o in damaged["observations"]],
        "damage_changes_trajectory": damaged["trajectory_sha256"] != base["trajectory_sha256"],
        "do_actuator_event": to_jsonable(control_event),
        "actuator_trajectory_sha256": controlled["trajectory_sha256"],
        "actuator_rows": [o["row_word"] for o in controlled["observations"]],
        "actuator_changes_trajectory": controlled["trajectory_sha256"] != base["trajectory_sha256"],
        "semantics_note": (
            "cell flip is an exact structural damage/do_structure intervention; the external_control "
            "schedule is an external actuator do_actuator intervention outside the microscopic rule"
        ),
    }
