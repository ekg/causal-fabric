"""Exact finite model for unknown/adaptive environment contextual realization.

Round 5B lane 4.  All objects are finite, deterministic, synchronous, layered
Moore transducers with a common source region R and a declared family of
layer-wise boundary-alphabet environments.  The contextual quotient and its
cost accounting extend the Round 4 convention
(``experiments/contextual_use/core.py`` / ``experiments/context4_use/core.py``)
from one layer-wise alphabet schedule to an arbitrary nonempty subset of a
declared environment family.

Declared union contract
-----------------------
For a nonempty subset S of environments, the leaf/robust realization task is
the *layer-wise robust union schedule* B^S_t = union_{e in S} B^e_t, exactly
the Round-4 "robust over all allowed words" convention.  A realization for S
must reproduce R on every word in the Cartesian product of those per-layer
unions.  This can contain cross-environment words not in any individual
environment's exact word language; it is a deliberate conservative robust
contract.  The option to minimize exactly over the union of correlated
individual word languages (a don't-care/closed-cover problem) is not used for
leaf costs and is recorded as an open scope limit.  The belief-adaptive
online policy in ``games.py`` instead uses per-environment schedules and
prefix beliefs; it is a constructive valid policy for the actual environment
words and is rollout-verified against them, not claimed minimal.

Timing convention used throughout this lane
-------------------------------------------
At layer t = 0, ..., h-1 the realization is in a class/state q_t and emits
``out_t(x_t)`` *before* observing the current boundary symbol b_t.  It then
observes b_t (b_t in the layer alphabet) and transitions to q_{t+1}.  A
terminal layer h emits the declared terminal payload (the full block state
for the CA cases where ``final_interior=True``, otherwise a single class).
Pre-run query/sensor identification, when present, happens before layer 0:
all probes/readings are completed, a realization leaf is selected, and the
ordinary task timing above begins.  No query is allowed inside the task
horizon; passive input observation is the ordinary Moore transition timing.

Cost units (never combined into a scalar exchange rate)
-------------------------------------------------------
* persistent bits: ``ceil(log2(max_t |P_t|))`` for a quotient/realization;
* transition/output tables: output class bits plus next-class bits for each
  state/alphabet entry, plus initialization encoder, terminal payload table,
  and the active environment interface (schedule) description;
* query/sensor protocol: branching table bits, tree/mask/decoder bits,
  selector bits, sensor observation bits;
* runtime: task table lookups, active query actions, sensor reads, selection
  lookups, and full-state cell/table evaluations are reported separately;
* preprocessing: number of state-symbol transitions enumerated to build the
  tables, kept separate from runtime.

Every quantity in this module is an exact integer, exact rational, or exact
enumeration count.  No asymptotic claim is made from the finite instances.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from itertools import product
from typing import Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from experiments.contextual_use import core as ca_core


def ceil_log2(n: int) -> int:
    if n < 1:
        raise ValueError("ceil_log2 expects a positive state count")
    return 0 if n == 1 else (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Finite layered region
# ---------------------------------------------------------------------------


@dataclass
class LayeredRegion:
    """Finite layered Moore region R = (X, delta_t, out_t, X_0, h).

    ``transition[t][x][b]`` for t < h, state x, boundary symbol b.
    ``output[t][x]`` for t < h is the output emitted at layer t before b_t.
    The terminal payload is the full state x^h when ``final_interior`` else a
    single shared terminal class.  ``output_bits`` is the per-class output
    code width; ``payload_bits`` is the terminal payload width.
    """

    name: str
    n_states: int
    alphabet: Tuple[int, ...]
    h: int
    init_states: Tuple[int, ...]
    transition: Tuple[Tuple[Tuple[int, ...], ...], ...]
    output: Tuple[Tuple[int, ...], ...]
    output_bits: int
    payload_bits: int
    final_interior: bool
    full_state_eval_per_step: int = 1
    meta: Dict[str, object] = field(default_factory=dict, compare=False)

    def validate(self) -> None:
        K = len(self.alphabet)
        if tuple(self.alphabet) != tuple(range(K)):
            raise ValueError(f"{self.name}: alphabet must be 0..K-1")
        if K < 1:
            raise ValueError(f"{self.name}: empty alphabet")
        if self.h < 1:
            raise ValueError(f"{self.name}: horizon must be >= 1")
        if self.n_states < 1:
            raise ValueError(f"{self.name}: state set must be nonempty")
        if len(self.transition) != self.h or len(self.output) != self.h:
            raise ValueError(f"{self.name}: transition/output layer count")
        if not self.init_states:
            raise ValueError(f"{self.name}: initial state set must be nonempty")
        if len(set(self.init_states)) != len(self.init_states):
            raise ValueError(f"{self.name}: duplicate initial states")
        for x in self.init_states:
            if not 0 <= x < self.n_states:
                raise ValueError(f"{self.name}: initial state out of range")
        for t in range(self.h):
            if len(self.output[t]) != self.n_states:
                raise ValueError(f"{self.name}: output length at layer {t}")
            if len(self.transition[t]) != self.n_states:
                raise ValueError(f"{self.name}: transition rows at layer {t}")
            for x in range(self.n_states):
                if self.output[t][x] < 0:
                    raise ValueError(f"{self.name}: negative output")
                if len(self.transition[t][x]) != K:
                    raise ValueError(f"{self.name}: transition row width")
                for b, y in enumerate(self.transition[t][x]):
                    if not 0 <= y < self.n_states:
                        raise ValueError(f"{self.name}: transition target out of range")

    @property
    def alphabet_size(self) -> int:
        return len(self.alphabet)

    def state_bits(self) -> int:
        return ceil_log2(self.n_states)


def make_region(
    name: str,
    n_states: int,
    K: int,
    h: int,
    init_states: Sequence[int],
    delta: Callable[[int, int, int], int],
    out: Callable[[int, int], int],
    output_bits: int,
    payload_bits: int,
    final_interior: bool,
    full_state_eval_per_step: int = 1,
    meta: Optional[Dict[str, object]] = None,
) -> LayeredRegion:
    """Build a layered region from callables delta(t, x, b), out(t, x)."""
    transition = tuple(
        tuple(tuple(int(delta(t, x, b)) for b in range(K)) for x in range(n_states))
        for t in range(h)
    )
    output = tuple(
        tuple(int(out(t, x)) for x in range(n_states)) for t in range(h)
    )
    reg = LayeredRegion(
        name=name,
        n_states=int(n_states),
        alphabet=tuple(range(K)),
        h=int(h),
        init_states=tuple(sorted({int(x) for x in init_states})),
        transition=transition,
        output=output,
        output_bits=int(output_bits),
        payload_bits=int(payload_bits),
        final_interior=bool(final_interior),
        full_state_eval_per_step=int(full_state_eval_per_step),
        meta=dict(meta or {}),
    )
    reg.validate()
    return reg


def ca_region(
    rules: Sequence[int],
    w: int,
    h: int,
    init_states: Sequence[int],
    final_interior: bool,
    name: Optional[str] = None,
) -> LayeredRegion:
    """Round 4 elementary CA block region (endpoint output, block state bits)."""
    if len(rules) != w:
        raise ValueError("rules length must equal width")
    rules_t = tuple(int(r) for r in rules)
    rname = name or f"ca_rules_{list(rules_t)}_w{w}_h{h}"

    def delta(t: int, x: int, b: int) -> int:
        return ca_core.block_step(rules_t, w, x, b)

    def out(t: int, x: int) -> int:
        return ca_core.endpoints_code(x, w)

    return make_region(
        name=rname,
        n_states=1 << w,
        K=4,
        h=h,
        init_states=init_states,
        delta=delta,
        out=out,
        output_bits=2,
        payload_bits=w,
        final_interior=final_interior,
        full_state_eval_per_step=w,
        meta={"kind": "ca_block", "rules": list(rules_t), "w": w, "N_state_bits": w},
    )


# ---------------------------------------------------------------------------
# Layer-wise environments and family descriptions
# ---------------------------------------------------------------------------


def schedule_interface_bits(B: Sequence[Sequence[int]], K: int) -> int:
    """Declared interface description charge for a layer-wise alphabet schedule.

    Conventions aligned with Round 4 ``fixed_boundary_environment`` and
    ``free_environment``:
    * full alphabet at every layer -> 0 bits (the free schedule is known);
    * one constant singleton symbol at every layer -> ceil(log2 K) bits (the
      constant boundary pair; 2 bits for the 4-symbol CA alphabet);
    * any other schedule -> K * h bits (one K-bit subset mask per layer).
    """
    Bt = tuple(tuple(sorted({int(x) for x in bt})) for bt in B)
    if not Bt:
        raise ValueError("empty schedule")
    for bt in Bt:
        if not bt:
            raise ValueError("empty alphabet in schedule")
        if any(not 0 <= b < K for b in bt):
            raise ValueError("schedule symbol out of range")
    if all(len(bt) == K for bt in Bt):
        return 0
    if all(len(bt) == 1 for bt in Bt) and len({bt[0] for bt in Bt}) == 1:
        return ceil_log2(K)
    return K * len(Bt)


@dataclass(frozen=True)
class Env:
    """A declared layer-wise environment on a common region.

    ``B[t]`` is the allowed boundary alphabet at layer t.  ``interface_bits``
    is the interface/table description charge (default: schedule bits).
    ``env_state_bits`` is the physical environment state memory kept in the
    full-state baseline (0 for pure alphabet schedules).
    """

    name: str
    B: Tuple[Tuple[int, ...], ...]
    interface_bits: int
    env_state_bits: int = 0

    def validate(self, K: int, h: int) -> None:
        if len(self.B) != h:
            raise ValueError(f"{self.name}: schedule length must equal horizon")
        for t, bt in enumerate(self.B):
            if not bt:
                raise ValueError(f"{self.name}: empty alphabet at layer {t}")
            if len(set(bt)) != len(bt):
                raise ValueError(f"{self.name}: duplicate symbol at layer {t}")
            for b in bt:
                if not 0 <= b < K:
                    raise ValueError(f"{self.name}: symbol out of range")
        if self.interface_bits < 0 or self.env_state_bits < 0:
            raise ValueError(f"{self.name}: negative interface/state bits")


def make_env(
    name: str,
    B: Sequence[Sequence[int]],
    K: int,
    interface_bits: Optional[int] = None,
    env_state_bits: int = 0,
) -> Env:
    Bt = tuple(tuple(sorted({int(x) for x in bt})) for bt in B)
    ib = schedule_interface_bits(Bt, K) if interface_bits is None else int(interface_bits)
    env = Env(name=name, B=Bt, interface_bits=ib, env_state_bits=int(env_state_bits))
    env.validate(K, len(Bt))
    return env


def union_schedule(envs: Sequence[Env], h: int) -> Tuple[Tuple[int, ...], ...]:
    if not envs:
        raise ValueError("union of empty environment set")
    out = []
    for t in range(h):
        syms = set()
        for env in envs:
            syms.update(env.B[t])
        out.append(tuple(sorted(syms)))
    return tuple(out)


# ---------------------------------------------------------------------------
# Exact quotient for a layer-wise schedule
# ---------------------------------------------------------------------------


def build_quotient(region: LayeredRegion, B: Sequence[Sequence[int]]) -> dict:
    """Exact layer-wise robust contextual quotient of R for schedule B."""
    region.validate()
    h = region.h
    K = region.alphabet_size
    Bt = tuple(tuple(sorted({int(x) for x in bt})) for bt in B)
    if len(Bt) != h:
        raise ValueError("alphabet must have one entry per layer")
    for t, bt in enumerate(Bt):
        if not bt:
            raise ValueError(f"empty alphabet at layer {t}")
        if any(not 0 <= b < K for b in bt):
            raise ValueError(f"alphabet symbol out of range at layer {t}")

    # Forward reachable layers.
    X: List[set] = [set() for _ in range(h + 1)]
    X[0] = set(region.init_states)
    for t in range(h):
        nxt = set()
        for x in sorted(X[t]):
            for b in Bt[t]:
                nxt.add(region.transition[t][x][b])
        X[t + 1] = nxt

    class_of: List[Dict[int, int]] = [{} for _ in range(h + 1)]
    classes: List[List[List[int]]] = [[] for _ in range(h + 1)]
    signatures: List[List[tuple]] = [[] for _ in range(h + 1)]
    output_code: List[List[int]] = [[] for _ in range(h + 1)]
    transitions: List[List[Dict[int, int]]] = [[] for _ in range(h)]
    terminal_payloads: Optional[List[int]]

    if region.final_interior:
        terminal_states = sorted(X[h])
        terminal_payloads = list(terminal_states)
        for cid, x in enumerate(terminal_states):
            class_of[h][x] = cid
            classes[h].append([x])
        signatures[h] = [(x,) for x in terminal_states]
        output_code[h] = [0 for _ in terminal_states]
    else:
        terminal_payloads = None
        states_h = sorted(X[h])
        for x in states_h:
            class_of[h][x] = 0
        classes[h] = [states_h]
        signatures[h] = [()]
        output_code[h] = [0]

    for t in range(h - 1, -1, -1):
        groups: Dict[tuple, List[int]] = {}
        for x in sorted(X[t]):
            sig = (
                region.output[t][x],
                tuple(class_of[t + 1][region.transition[t][x][b]] for b in Bt[t]),
            )
            groups.setdefault(sig, []).append(x)
        keys = sorted(groups.keys())
        signatures[t] = list(keys)
        output_code[t] = [int(key[0]) for key in keys]
        classes[t] = [groups[key] for key in keys]
        for cid, key in enumerate(keys):
            for x in groups[key]:
                class_of[t][x] = cid
        layer_trans: List[Dict[int, int]] = []
        for reps in classes[t]:
            rep = reps[0]
            row = {
                b: class_of[t + 1][region.transition[t][rep][b]] for b in Bt[t]
            }
            layer_trans.append(row)
        transitions[t] = layer_trans

    class_counts = [len(cs) for cs in classes]
    max_classes = max(class_counts)
    return {
        "region": region.name,
        "alphabet": [list(bt) for bt in Bt],
        "init_states": list(region.init_states),
        "final_interior": region.final_interior,
        "states": [sorted(s) for s in X],
        "state_counts": [len(s) for s in X],
        "class_of": class_of,
        "classes": classes,
        "signatures": signatures,
        "output_code": output_code,
        "transition_next": transitions,
        "terminal_payloads": terminal_payloads,
        "class_counts": class_counts,
        "max_classes": max_classes,
        "persistent_bits": ceil_log2(max_classes),
    }


def _direct_transcript(
    region: LayeredRegion, t0: int, x0: int, suffix: Sequence[int]
) -> Tuple[int, ...]:
    cur = x0
    out: List[int] = []
    for i, b in enumerate(suffix):
        t = t0 + i
        out.append(region.output[t][cur])
        cur = region.transition[t][cur][int(b)]
    if region.final_interior and t0 + len(suffix) == region.h:
        out.append(("payload", cur))
    return tuple(out)


def verify_quotient(region: LayeredRegion, B: Sequence[Sequence[int]], quot: dict) -> dict:
    """Structure, minimality, and rollout verification of a quotient."""
    h = region.h
    Bt = tuple(tuple(sorted({int(x) for x in bt})) for bt in B)
    errors: List[str] = []
    pairs_checked = 0
    pairs_distinguished = 0
    suffixes_checked = 0

    # Structure: coverage, output constancy, transition well-definedness.
    for t in range(h + 1):
        states = set(quot["states"][t])
        if set(quot["class_of"][t].keys()) != states:
            errors.append(f"layer {t}: class_of keys mismatch")
        seen = set()
        for cid, members in enumerate(quot["classes"][t]):
            if not members:
                errors.append(f"layer {t}: class {cid} empty")
            for x in members:
                if x not in states:
                    errors.append(f"layer {t}: state {x} not reachable")
                if quot["class_of"][t].get(x) != cid:
                    errors.append(f"layer {t}: class_of mismatch for {x}")
                if t < h and region.output[t][x] != quot["output_code"][t][cid]:
                    errors.append(f"layer {t}: output not constant in class {cid}")
                seen.add(x)
        if seen != states:
            errors.append(f"layer {t}: partition does not cover states")
    for t in range(h):
        for cid, members in enumerate(quot["classes"][t]):
            rep = members[0]
            for b in Bt[t]:
                nxt = region.transition[t][rep][b]
                target = quot["transition_next"][t][cid][b]
                if quot["class_of"][t + 1][nxt] != target:
                    errors.append(f"layer {t}: class {cid} b={b} transition mismatch")
                for x in members[1:]:
                    nxt2 = region.transition[t][x][b]
                    if quot["class_of"][t + 1][nxt2] != target:
                        errors.append(
                            f"layer {t}: class {cid} b={b} state {x} transition mismatch"
                        )
    if region.final_interior:
        payloads = quot["terminal_payloads"]
        if sorted(payloads) != sorted(quot["states"][h]):
            errors.append("terminal payload mismatch")
        if any(
            members != [payloads[cid]]
            for cid, members in enumerate(quot["classes"][h])
        ):
            errors.append("terminal classes must be singleton final states")

    # Minimality: every pair of distinct classes has an allowed distinguishing suffix.
    for t in range(h + 1):
        ncls = len(quot["classes"][t])
        suffixes = list(product(*Bt[t:])) if t < h else [()]
        for c1 in range(ncls):
            for c2 in range(c1 + 1, ncls):
                pairs_checked += 1
                x1 = quot["classes"][t][c1][0]
                x2 = quot["classes"][t][c2][0]
                found = False
                for suffix in suffixes:
                    suffixes_checked += 1
                    if _direct_transcript(region, t, x1, suffix) != _direct_transcript(
                        region, t, x2, suffix
                    ):
                        found = True
                        break
                if found:
                    pairs_distinguished += 1
                else:
                    errors.append(f"layer {t}: classes {c1},{c2} not distinguished")

    # Rollout: every initial state and allowed word is reproduced exactly.
    rollout_checks = 0
    rollout_errors: List[str] = []
    for word in product(*Bt):
        for x0 in region.init_states:
            rollout_checks += 1
            cur = x0
            cid = quot["class_of"][0][x0]
            ok = True
            for t, b in enumerate(word):
                if quot["output_code"][t][cid] != region.output[t][cur]:
                    ok = False
                    break
                cur = region.transition[t][cur][b]
                cid = quot["transition_next"][t][cid][b]
            if ok and region.final_interior:
                payload = quot["terminal_payloads"][cid]
                if payload != cur:
                    ok = False
            if not ok:
                rollout_errors.append(
                    f"rollout mismatch init={x0} word={word}"
                )

    return {
        "structure_ok": not errors,
        "minimality_pairs_checked": pairs_checked,
        "minimality_pairs_distinguished": pairs_distinguished,
        "suffixes_checked": suffixes_checked,
        "rollout_checks": rollout_checks,
        "structure_or_minimality_errors": errors[:20],
        "rollout_errors": rollout_errors[:20],
        "ok": not errors and not rollout_errors,
    }


# ---------------------------------------------------------------------------
# Cost accounting for one realization (region + schedule)
# ---------------------------------------------------------------------------


def cost_quotient(
    region: LayeredRegion,
    B: Sequence[Sequence[int]],
    quot: dict,
    interface_bits: int,
) -> dict:
    """Exact separated costs of a contextual quotient realization."""
    h = region.h
    Bt = tuple(tuple(sorted({int(x) for x in bt})) for bt in B)
    counts = list(quot["class_counts"])
    state_counts = list(quot["state_counts"])

    transition_entries = sum(counts[t] * len(Bt[t]) for t in range(h))
    output_class_bits = sum(counts[t] * region.output_bits for t in range(h))
    next_class_bits = sum(
        counts[t] * len(Bt[t]) * ceil_log2(counts[t + 1]) for t in range(h)
    )
    transition_bits = output_class_bits + next_class_bits

    init_table_bits = region_len_init(region) * ceil_log2(counts[0])
    terminal_output_table_bits = (
        counts[h] * region.payload_bits if region.final_interior else 0
    )
    all_layer_encoder_bits = sum(
        state_counts[t] * ceil_log2(counts[t]) for t in range(h + 1)
    )
    region_tables_bits = transition_bits + init_table_bits + terminal_output_table_bits

    preprocessing_transitions = sum(
        state_counts[t] * len(Bt[t]) for t in range(h)
    )
    active_table_bits = region_tables_bits + int(interface_bits)
    runtime_stored_bits = quot["persistent_bits"] + active_table_bits
    full_description_bits = runtime_stored_bits + all_layer_encoder_bits

    return {
        "class_counts": counts,
        "state_counts": state_counts,
        "max_classes": quot["max_classes"],
        "persistent_bits": quot["persistent_bits"],
        "transition_entries": transition_entries,
        "output_class_bits": output_class_bits,
        "next_class_bits": next_class_bits,
        "transition_bits": transition_bits,
        "initialization_table_bits": init_table_bits,
        "terminal_output_table_bits": terminal_output_table_bits,
        "all_layer_encoder_bits": all_layer_encoder_bits,
        "region_tables_bits": region_tables_bits,
        "active_interface_bits": int(interface_bits),
        "active_table_bits": active_table_bits,
        "runtime_stored_bits": runtime_stored_bits,
        "full_description_bits": full_description_bits,
        "preprocessing_transitions": preprocessing_transitions,
        "preprocessing_full_state_evals": (
            preprocessing_transitions * region.full_state_eval_per_step
        ),
        "runtime_task_lookups": h,
        "runtime_task_cell_evals": 0,
    }


def region_len_init(region: LayeredRegion) -> int:
    return len(region.init_states)


def full_state_baseline(region: LayeredRegion, env_state_bits: int = 0) -> dict:
    """Full-state on-the-fly baseline (oracle access to region transitions)."""
    state_bits = region.state_bits()
    h = region.h
    return {
        "kind": "full_state_on_the_fly",
        "state_bits": state_bits,
        "environment_state_bits": int(env_state_bits),
        "persistent_bits": state_bits + int(env_state_bits),
        "tables_bits": 0,
        "full_description_bits": state_bits + int(env_state_bits),
        "runtime_task_lookups": 0,
        "runtime_task_full_state_evals": h * region.full_state_eval_per_step,
        "runtime_task_cell_evals": h * region.full_state_eval_per_step,
    }


def rational_str(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}" if x.denominator != 1 else str(x.numerator)


def fraction_record(x: Fraction) -> dict:
    return {"exact": rational_str(x), "float": float(x)}
