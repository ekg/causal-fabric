"""Exact finite-horizon and stationary solvers (Round 8 lane C2).

Provides:

* exact layer-wise contextual partition quotient (projected or interface-
  faithful) over a finite set of specification trajectories;
* exact stationary contextual and full-interface partition quotients for
  unbounded feedback contexts;
* bounded-complete search for minimum layered, stationary and clocked
  arbitrary replacements using on-the-fly entry assignment with observation
  requirement propagation;
* exhaustive enumeration of small stationary replacement machines with exact
  unbounded observation-existence validation (independent of the DFS solver).

All searches are deterministic, bounded by an explicit node limit, and report
``search_complete``.  No floating point, sampling or random choices are used.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from typing import Any, Hashable, Mapping, Sequence

from . import core
from .core import (
    DC,
    ClockedReplacement,
    FeedbackEnv,
    LayeredReplacement,
    Region,
    StationaryReplacement,
    ceil_log2,
    compatible,
    is_dc,
    replacement_step,
    validate_region,
)


# ---------------------------------------------------------------------------
# Partition utilities
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def set_partitions(n: int) -> tuple[tuple[int, ...], ...]:
    """All set partitions of {0,...,n-1} as restricted-growth tuples."""
    if n == 0:
        return ((),)
    out: list[tuple[int, ...]] = []
    a = [0] * n

    def rec(i: int, max_label: int) -> None:
        if i == n:
            out.append(tuple(a))
            return
        for v in range(max_label + 1):
            a[i] = v
            rec(i + 1, max(max_label, v + 1))

    rec(1, 1)
    return tuple(out)


def _blocks_from_partition(part: Sequence[int]) -> list[list[int]]:
    k = max(part) + 1 if part else 0
    blocks: list[list[int]] = [[] for _ in range(k)]
    for i, c in enumerate(part):
        blocks[c].append(i)
    return blocks


def _restricted_growth_tuples(length: int, max_labels: int, *, exact: bool = False):
    """Yield restricted-growth tuples with values in 0..max_labels-1."""
    if max_labels < 1:
        return
    if length == 0:
        if not exact:
            yield ()
        return
    a = [0] * length

    def rec(i: int, current_max: int):
        if i == length:
            if not exact or current_max + 1 == max_labels:
                yield tuple(a)
            return
        upper = min(current_max + 1, max_labels - 1)
        for v in range(upper + 1):
            if i == 0 and v != 0:
                continue
            a[i] = v
            yield from rec(i + 1, max(current_max, v))

    yield from rec(1, 0)


# ---------------------------------------------------------------------------
# Exact layer-wise contextual partition quotient
# ---------------------------------------------------------------------------


def minimum_partition_quotient(
    states_by_layer: Sequence[Sequence[Hashable]],
    transitions_by_layer: Sequence[set[tuple[Hashable, Hashable, Hashable]]],
    obs_by_layer: Sequence[Mapping[tuple[Hashable, Hashable], Any]],
    terminal_labels: Mapping[Hashable, Any],
    *,
    iface_by_layer: Sequence[Mapping[tuple[Hashable, Hashable], Hashable]] | None = None,
    require_iface: bool = False,
    input_alphabet: Sequence[Hashable] | None = None,
) -> dict[str, Any]:
    """Exact minimum layer-wise partition quotient over exercised trajectories.

    The quotient is a sequence of state partitions ``P_t`` with one class per
    block.  A partition is locally admissible iff:
      * for each block and each exercised input ``a`` (at least one member has
        an exercised transition on ``a``), all concrete observed labels
        among exercised members agree (``DC`` accepts anything);
      * if ``require_iface``, all exercised members of a block/input also emit
        the same raw interface output;
      * at the terminal layer, concrete terminal labels of members agree.
    Closure between layers requires every exercised ``(block, a)`` to have a
    single successor block.  Exact objective: lexicographic
    ``(max class count, sum class counts, profile)``.
    """
    h = len(transitions_by_layer)
    if len(states_by_layer) != h + 1 or len(obs_by_layer) != h:
        raise ValueError("layer lengths inconsistent")
    if require_iface and iface_by_layer is None:
        raise ValueError("require_iface needs iface_by_layer")

    states_by_layer = [tuple(s) for s in states_by_layer]
    index = [{s: i for i, s in enumerate(states)} for states in states_by_layer]
    n_by_layer = [len(s) for s in states_by_layer]
    for n in n_by_layer:
        if n == 0:
            raise ValueError("empty layer")
        if n > 7:
            raise ValueError("partition quotient solver bounded to <=7 states per layer")
    exercised_by_layer = [
        {(x, a) for (x, a, _) in transitions_by_layer[t]} for t in range(h)
    ]

    def local_valid(t: int, part: tuple[int, ...]) -> bool:
        blocks = _blocks_from_partition(part)
        if t == h:
            for block in blocks:
                concrete = set()
                for i in block:
                    x = states_by_layer[h][i]
                    lab = terminal_labels.get(x, DC)
                    if not is_dc(lab):
                        concrete.add(lab)
                if len(concrete) > 1:
                    return False
            return True
        ex = exercised_by_layer[t]
        for block in blocks:
            by_input: dict[Any, set] = {}
            by_input_iface: dict[Any, set] = {}
            for i in block:
                x = states_by_layer[t][i]
                for (s, a) in ex:
                    if s != x:
                        continue
                    lab = obs_by_layer[t].get((s, a), DC)
                    if not is_dc(lab):
                        by_input.setdefault(a, set()).add(lab)
                    if require_iface:
                        by_input_iface.setdefault(a, set()).add(
                            iface_by_layer[t][(s, a)]
                        )
            if any(len(v) > 1 for v in by_input.values()):
                return False
            if require_iface and any(len(v) > 1 for v in by_input_iface.values()):
                return False
        return True

    def closure_ok(t: int, p: tuple[int, ...], p_next: tuple[int, ...]) -> bool:
        for x, a, y in transitions_by_layer[t]:
            i = index[t][x]
            j = index[t + 1][y]
            b = p[i]
            target = p_next[j]
            # Deterministic target block per (block, input).
            for x2, a2, y2 in transitions_by_layer[t]:
                if a2 != a:
                    continue
                if p[index[t][x2]] != b:
                    continue
                target2 = p_next[index[t + 1][y2]]
                if target2 != target:
                    return False
        return True

    partitions: list[list[tuple[int, ...]]] = []
    for t in range(h + 1):
        parts = [
            p
            for p in set_partitions(n_by_layer[t])
            if local_valid(t, p)
        ]
        if not parts:
            raise ValueError(f"no locally admissible partition at layer {t}")
        partitions.append(parts)

    # Backward DP keeping nondominated suffix profiles for each partition.
    # frontier[t][i]: dict profile -> next partition index (None at t=h)
    frontier: list[dict[int, dict[tuple[int, ...], int | None]]] = [
        {} for _ in range(h + 1)
    ]
    store: list[dict[int, dict[tuple[int, ...], int | None]]] = [
        {} for _ in range(h + 1)
    ]
    for i, p in enumerate(partitions[h]):
        frontier[h][i] = {(max(p) + 1,): None}
    for t in range(h - 1, -1, -1):
        for i, p in enumerate(partitions[t]):
            k = max(p) + 1
            cand: dict[tuple[int, ...], int | None] = {}
            for j, p_next in enumerate(partitions[t + 1]):
                if not closure_ok(t, p, p_next):
                    continue
                for suffix in frontier[t + 1].get(j, {}):
                    prof = (k,) + suffix
                    if prof not in cand:
                        cand[prof] = j
            if not cand:
                continue
            # Prune dominated profiles: q dominates p iff max(q)<=max(p) and
            # sum(q)<=sum(p) and (strict somewhere or q<=p lex).
            profiles = list(cand)
            kept: dict[tuple[int, ...], int | None] = {}
            for p_prof in profiles:
                pmax, psum = max(p_prof), sum(p_prof)
                dominated = False
                for q_prof in profiles:
                    if q_prof == p_prof:
                        continue
                    qmax, qsum = max(q_prof), sum(q_prof)
                    if qmax <= pmax and qsum <= psum:
                        if qmax < pmax or qsum < psum or q_prof <= p_prof:
                            dominated = True
                            break
                if not dominated:
                    kept[p_prof] = cand[p_prof]
            frontier[t][i] = kept
            store[t][i] = kept
    best_key = None
    best_start = None
    best_profile = None
    for i, profs in frontier[0].items():
        for prof in profs:
            key = (max(prof), sum(prof), prof, partitions[0][i])
            if best_key is None or key < best_key:
                best_key = key
                best_start = i
                best_profile = prof
    if best_start is None:
        raise ValueError("no closed partition quotient exists")

    seq: list[int] = []
    cur = best_start
    prof = best_profile
    for t in range(h + 1):
        seq.append(cur)
        if t < h:
            nxt = store[t][cur][prof]
            assert nxt is not None
            cur = nxt
            prof = prof[1:]

    class_of_by_layer: list[dict[Hashable, int]] = []
    classes_by_layer: list[list[list[Hashable]]] = []
    for t in range(h + 1):
        part = partitions[t][seq[t]]
        blocks = _blocks_from_partition(part)
        mapping = {
            states_by_layer[t][i]: part[i] for i in range(n_by_layer[t])
        }
        class_of_by_layer.append(mapping)
        classes_by_layer.append(
            [[states_by_layer[t][i] for i in block] for block in blocks]
        )

    transition_tables: list[dict[tuple[int, Hashable], int]] = []
    class_obs: list[dict[tuple[int, Hashable], Any]] = []
    used_entries_by_layer: list[int] = []
    for t in range(h):
        table: dict[tuple[int, Hashable], int] = {}
        obs_map: dict[tuple[int, Hashable], Any] = {}
        for x, a, y in transitions_by_layer[t]:
            cx = class_of_by_layer[t][x]
            cy = class_of_by_layer[t + 1][y]
            key = (cx, a)
            if key in table and table[key] != cy:
                raise AssertionError("partition closure failed")
            table[key] = cy
            lab = obs_by_layer[t].get((x, a), DC)
            if key not in obs_map:
                obs_map[key] = lab
            else:
                old = obs_map[key]
                if is_dc(old) and not is_dc(lab):
                    obs_map[key] = lab
                elif not is_dc(old) and not is_dc(lab) and old != lab:
                    raise AssertionError("observation conflict in class")
        transition_tables.append(table)
        class_obs.append(obs_map)
        used_entries_by_layer.append(len(table))
    terminal_class_labels: dict[int, Any] = {}
    for x, lab in terminal_labels.items():
        c = class_of_by_layer[h][x]
        if c not in terminal_class_labels:
            terminal_class_labels[c] = lab
        else:
            old = terminal_class_labels[c]
            if is_dc(old) and not is_dc(lab):
                terminal_class_labels[c] = lab
            elif not is_dc(old) and not is_dc(lab) and old != lab:
                raise AssertionError("terminal conflict in class")

    class_counts = [len(c) for c in classes_by_layer]
    inputs = (
        tuple(input_alphabet)
        if input_alphabet is not None
        else tuple(sorted({a for tr in transitions_by_layer for _, a, _ in tr}, key=repr))
    )
    full_entries = sum(class_counts[t] * len(inputs) for t in range(h))
    return {
        "method": "exact_partition_dp",
        "require_iface": require_iface,
        "class_counts": class_counts,
        "profile": tuple(class_counts),
        "persistent_bits": ceil_log2(max(class_counts)),
        "class_of_by_layer": class_of_by_layer,
        "classes_by_layer": classes_by_layer,
        "transition_tables": transition_tables,
        "class_observations": class_obs,
        "terminal_class_labels": terminal_class_labels,
        "used_entries_by_layer": used_entries_by_layer,
        "used_entry_count": sum(used_entries_by_layer),
        "full_table_entries": full_entries,
        "reachable_states_by_layer": [list(s) for s in states_by_layer],
    }


def minimum_partition_quotient_from_summary(
    summary: Mapping[str, Any],
    horizon: int,
    *,
    require_iface: bool = False,
    input_alphabet: Sequence[Hashable] | None = None,
) -> dict[str, Any]:
    return minimum_partition_quotient(
        summary["states_by_layer"],
        summary["transitions_by_layer"],
        summary["obs_by_layer"],
        summary["terminal_labels"],
        iface_by_layer=summary.get("iface_by_layer"),
        require_iface=require_iface,
        input_alphabet=input_alphabet,
    )


# ---------------------------------------------------------------------------
# Exact stationary partition quotients (unbounded context)
# ---------------------------------------------------------------------------


def _reachable_states_all_inputs(region: Region) -> tuple[Hashable, ...]:
    seen = set(region.initial)
    queue = deque(region.initial)
    while queue:
        s = queue.popleft()
        for a in region.inputs:
            t = region.transition[(s, a)]
            if t not in seen:
                seen.add(t)
                queue.append(t)
    return tuple(s for s in region.states if s in seen)


def minimum_stationary_partition_quotient(
    region: Region,
    env: FeedbackEnv | None = None,
    *,
    exercised_pairs: set[tuple[Hashable, Hashable]] | None = None,
    reachable_states: Sequence[Hashable] | None = None,
    require_iface: bool = True,
    max_states: int = 6,
) -> dict[str, Any]:
    """Exact minimum stationary partition quotient on reachable states.

    If ``env`` is given, reachable states and exercised ``(state,input)`` pairs
    come from the unbounded coupled specification BFS (state-dependent
    environment semantics).  Otherwise all inputs are exercised from every
    reachable state.
    """
    validate_region(region)
    if exercised_pairs is None or reachable_states is None:
        if env is not None:
            spec = core.spec_exercised_pairs_unbounded(region, env)
            exercised_pairs = spec["exercised_pairs"]
            state_list = list(spec["reachable_region_states"])
        else:
            state_list = list(_reachable_states_all_inputs(region))
            exercised_pairs = {
                (s, a) for s in state_list for a in region.inputs
            }
    else:
        state_list = sorted(set(reachable_states), key=repr)
    state_list = tuple(state_list)
    if len(state_list) > max_states:
        raise ValueError(f"stationary partition quotient bounded to <= {max_states} states")
    index = {s: i for i, s in enumerate(state_list)}
    n = len(state_list)

    def valid_partition(part: tuple[int, ...]) -> bool:
        blocks = _blocks_from_partition(part)
        for block in blocks:
            members = [state_list[i] for i in block]
            # Observation compatibility for exercised pairs.
            for a in region.inputs:
                concrete = set()
                ifaces = set()
                for s in members:
                    if (s, a) not in exercised_pairs:
                        continue
                    lab = region.obs[(s, a)]
                    if not is_dc(lab):
                        concrete.add(lab)
                    ifaces.add(region.iface[(s, a)])
                if len(concrete) > 1:
                    return False
                if require_iface and len(ifaces) > 1:
                    return False
            # Transition closure per input among members exercising it.
            for a in region.inputs:
                targets = set()
                for s in members:
                    if (s, a) not in exercised_pairs:
                        continue
                    t = region.transition[(s, a)]
                    if t not in index:
                        return False
                    targets.add(index[t])
                if len(targets) > 1:
                    # Different target states may still land in the same block.
                    blocks_t = {part[t] for t in targets}
                    if len(blocks_t) > 1:
                        return False
        return True

    best_part = None
    for part in set_partitions(n):
        if valid_partition(part):
            key = (max(part) + 1, part)
            if best_part is None or key < best_part[0]:
                best_part = (key, part)
    if best_part is None:
        raise AssertionError("identity partition must be valid")
    part = best_part[1]
    blocks = _blocks_from_partition(part)
    classes = [[state_list[i] for i in block] for block in blocks]
    class_of = {state_list[i]: part[i] for i in range(n)}
    transition_table: dict[tuple[int, Hashable], int] = {}
    class_obs: dict[tuple[int, Hashable], Any] = {}
    class_iface: dict[tuple[int, Hashable], Hashable] = {}
    for s in state_list:
        c = class_of[s]
        for a in region.inputs:
            if (s, a) not in exercised_pairs:
                continue
            key = (c, a)
            tgt = class_of[region.transition[(s, a)]]
            transition_table[key] = tgt
            lab = region.obs[(s, a)]
            if key not in class_obs:
                class_obs[key] = lab
            elif is_dc(class_obs[key]) and not is_dc(lab):
                class_obs[key] = lab
            if require_iface:
                class_iface[key] = region.iface[(s, a)]
    class_counts = [len(c) for c in classes]
    num_classes = len(classes)
    return {
        "method": "exact_stationary_partition_enumeration",
        "require_iface": require_iface,
        "num_classes": num_classes,
        "class_sizes": class_counts,
        "profile": (num_classes,),
        "persistent_bits": ceil_log2(num_classes),
        "class_of": class_of,
        "classes": classes,
        "transition_table": transition_table,
        "class_observations": class_obs,
        "class_iface": class_iface if require_iface else None,
        "used_entry_count": len(transition_table),
        "full_table_entries": num_classes * len(region.inputs),
        "reachable_states": list(state_list),
        "exercised_pair_count": len(exercised_pairs),
    }


def minimum_full_interface_quotient(
    region: Region,
) -> dict[str, Any]:
    """Standard Mealy/observation congruence quotient on reachable states.

    Preserves raw interface output and exact observation token; ``DC`` is its
    own token distinct from every concrete label.
    """
    validate_region(region)
    states = list(_reachable_states_all_inputs(region))
    index = {s: i for i, s in enumerate(states)}

    def token(s: Hashable, a: Hashable) -> tuple[Any, Any]:
        return (region.iface[(s, a)], region.obs[(s, a)])

    part = [0] * len(states)
    sig_to_id: dict[Any, int] = {}
    for i, s in enumerate(states):
        sig = tuple(token(s, a) for a in region.inputs)
        if sig not in sig_to_id:
            sig_to_id[sig] = len(sig_to_id)
        part[i] = sig_to_id[sig]
    while True:
        new_ids: dict[Any, int] = {}
        new_part = [0] * len(states)
        for i, s in enumerate(states):
            sig = (
                tuple(token(s, a) for a in region.inputs),
                tuple(part[index[region.transition[(s, a)]]] for a in region.inputs),
            )
            if sig not in new_ids:
                new_ids[sig] = len(new_ids)
            new_part[i] = new_ids[sig]
        if new_part == part:
            break
        part = new_part
    # Canonicalize class labels by first state order.
    remap: dict[int, int] = {}
    canon = []
    for c in part:
        if c not in remap:
            remap[c] = len(remap)
        canon.append(remap[c])
    part = canon
    classes: list[list[Hashable]] = [[] for _ in range(max(part) + 1)]
    class_of = {}
    for i, s in enumerate(states):
        classes[part[i]].append(s)
        class_of[s] = part[i]
    class_counts = [len(c) for c in classes]
    num_classes = len(classes)
    return {
        "method": "mealy_congruence_refinement",
        "num_classes": num_classes,
        "class_sizes": class_counts,
        "profile": (num_classes,),
        "persistent_bits": ceil_log2(num_classes),
        "class_of": class_of,
        "classes": classes,
        "used_entry_count": num_classes * len(region.inputs),
        "full_table_entries": num_classes * len(region.inputs),
        "reachable_states": states,
    }


# ---------------------------------------------------------------------------
# Bounded-complete search for arbitrary replacements
# ---------------------------------------------------------------------------


def _initial_maps_canonical(
    region: Region,
    max_states: int,
    *,
    exactly: int | None = None,
) -> list[tuple[dict[Hashable, int], int]]:
    """Canonical restricted-growth initial maps from region.initial to labels.

    Returns pairs ``(map, introduced_count)``.  If ``exactly`` is given, only
    maps using exactly that many labels (surjective) are returned and
    ``introduced_count == exactly``.
    """
    initials = list(region.initial)
    out: list[tuple[dict[Hashable, int], int]] = []
    for m in range(1, max_states + 1):
        if exactly is not None and m != exactly:
            continue
        if m > len(initials):
            continue
        for tup in _restricted_growth_tuples(len(initials), m, exact=True):
            out.append(({s: tup[i] for i, s in enumerate(initials)}, m))
    return out


@dataclass
class _PathView:
    s0: Any
    q0: Any
    word: tuple
    inputs: tuple
    observations: tuple
    terminal: Any


def _path_views(paths: Sequence[Mapping[str, Any]]) -> list[_PathView]:
    return [
        _PathView(
            s0=p["s0"],
            q0=p["q0"],
            word=p["word"],
            inputs=p["inputs"],
            observations=p["observations"],
            terminal=p["terminal"],
        )
        for p in paths
    ]


def _terminal_lower_bound(paths: Sequence[Mapping[str, Any]]) -> int:
    concrete = {p["terminal"] for p in paths if not is_dc(p["terminal"])}
    return max(1, len(concrete))


def _build_layered_replacement(
    region: Region,
    env: FeedbackEnv,
    horizon: int,
    ks: tuple[int, ...],
    initial_map: dict[Hashable, int],
    assign: Mapping[tuple[int, int, Any], tuple[int, Any]],
    req_obs: Mapping[tuple[int, int, Any], Any],
    term_req: Mapping[int, Any],
) -> LayeredReplacement:
    state_sets = tuple(tuple(range(k)) for k in ks)
    transition: list[dict[tuple[int, Hashable], int]] = []
    iface: list[dict[tuple[int, Hashable], Any]] = []
    obs: list[dict[tuple[int, Hashable], Any]] = []
    default_iface = region.iface_outputs[0]
    for t in range(horizon):
        tr: dict[tuple[int, Hashable], int] = {}
        it: dict[tuple[int, Hashable], Any] = {}
        ot: dict[tuple[int, Hashable], Any] = {}
        for u in range(ks[t]):
            for a in region.inputs:
                key3 = (t, u, a)
                if key3 in assign:
                    nu, b = assign[key3]
                    ob = req_obs.get(key3, DC)
                else:
                    nu, b, ob = 0, default_iface, DC
                tr[(u, a)] = nu
                it[(u, a)] = b
                ot[(u, a)] = ob
        transition.append(tr)
        iface.append(it)
        obs.append(ot)
    terminal = {
        u: term_req.get(u, DC) for u in range(ks[horizon])
    }
    repl = LayeredReplacement(
        name=f"layered_{region.name}_h{horizon}_k{ks}",
        state_sets=state_sets,
        transition=tuple(transition),
        iface=tuple(iface),
        obs=tuple(obs),
        terminal=terminal,
        initial_map=dict(initial_map),
    )
    core.validate_layered_replacement(region, repl, horizon)
    return repl


def _build_stationary_replacement(
    region: Region,
    states: tuple[int, ...],
    initial_map: dict[Hashable, int],
    assign: Mapping[tuple[int, Any], tuple[int, Any]],
    req_obs: Mapping[tuple[int, Any], Any],
    term_req: Mapping[int, Any],
    name: str,
) -> StationaryReplacement:
    transition: dict[tuple[int, Hashable], int] = {}
    iface: dict[tuple[int, Hashable], Any] = {}
    obs: dict[tuple[int, Hashable], Any] = {}
    default_iface = region.iface_outputs[0]
    for u in states:
        for a in region.inputs:
            key = (u, a)
            if key in assign:
                nu, b = assign[key]
                ob = req_obs.get(key, DC)
            else:
                nu, b, ob = 0, default_iface, DC
            transition[(u, a)] = nu
            iface[(u, a)] = b
            obs[(u, a)] = ob
    terminal = {u: term_req.get(u, DC) for u in states}
    repl = StationaryReplacement(
        name=name,
        states=states,
        inputs=tuple(region.inputs),
        iface_outputs=tuple(region.iface_outputs),
        observations=tuple(region.observations),
        transition=transition,
        iface=iface,
        obs=obs,
        terminal=terminal,
        initial_map=dict(initial_map),
    )
    core.validate_stationary_replacement(region, repl)
    return repl


def _build_clocked_replacement(
    region: Region,
    states: tuple[int, ...],
    clock_alphabet: tuple,
    clock_word: tuple,
    horizon: int,
    initial_map: dict[Hashable, int],
    assign: Mapping[tuple[int, Any, Any], tuple[int, Any]],
    req_obs: Mapping[tuple[int, Any, Any], Any],
    term_req: Mapping[int, Any],
    name: str,
) -> ClockedReplacement:
    transition: dict[tuple[int, Hashable, Any], int] = {}
    iface: dict[tuple[int, Hashable, Any], Any] = {}
    obs: dict[tuple[int, Hashable, Any], Any] = {}
    default_iface = region.iface_outputs[0]
    for u in states:
        for a in region.inputs:
            for c in clock_alphabet:
                key = (u, a, c)
                if key in assign:
                    nu, b = assign[key]
                    ob = req_obs.get(key, DC)
                else:
                    nu, b, ob = 0, default_iface, DC
                transition[key] = nu
                iface[key] = b
                obs[key] = ob
    terminal = {u: term_req.get(u, DC) for u in states}
    repl = ClockedReplacement(
        name=name,
        states=states,
        clock_alphabet=clock_alphabet,
        clock_word=clock_word,
        transition=transition,
        iface=iface,
        obs=obs,
        terminal=terminal,
        initial_map=dict(initial_map),
    )
    core.validate_clocked_replacement(region, repl, horizon)
    return repl


class _NodeLimit(Exception):
    pass


def _iface_branches(
    env: FeedbackEnv,
    qr: Any,
    i: Any,
    iface_outputs: Sequence[Any],
) -> list[tuple[Any, Any]]:
    """One representative iface output per distinct environment successor.

    Replacement observations are independent of the interface output in the
    declared two-channel model, and the interface output affects the coupled
    behavior only through ``env.update``.  Distinct interface symbols with the
    same environment successor are therefore behaviorally identical.
    """
    seen: dict[Any, Any] = {}
    for b in iface_outputs:
        qr2 = env.update[(qr, i, b)]
        if qr2 not in seen:
            seen[qr2] = b
    return [(b, qr2) for qr2, b in seen.items()]


def _search_layered_for_profile(
    region: Region,
    env: FeedbackEnv,
    paths: Sequence[Mapping[str, Any]],
    horizon: int,
    ks: tuple[int, ...],
    *,
    node_limit: int,
) -> dict[str, Any]:
    views = _path_views(paths)
    if _terminal_lower_bound(paths) > ks[horizon]:
        return {"found": False, "nodes": 0, "search_complete": True, "reason": "terminal_lower_bound"}
    nodes = 0
    complete = True

    # Process a single path from layer `t` with current replacement state u
    # and replacement environment state qr.  On success, recursively process
    # the next path.  Assignments are shared mutable dicts; all additions are
    # undone on backtracking.
    def run() -> LayeredReplacement | None:
        nonlocal nodes, complete
        for initial_map, intro0 in _initial_maps_canonical(region, ks[0], exactly=ks[0]):
            assign: dict[tuple[int, int, Any], tuple[int, Any]] = {}
            req_obs: dict[tuple[int, int, Any], Any] = {}
            term_req: dict[int, Any] = {}
            introduced = [intro0] + [0] * horizon

            def impose_obs(key: tuple, spec_obs: Any) -> tuple[bool, Any]:
                if is_dc(spec_obs):
                    return True, None
                old = req_obs.get(key, None)
                if old is None:
                    req_obs[key] = spec_obs
                    return True, ("set",)
                if old != spec_obs:
                    return False, None
                return True, None

            def undo_obs(key: tuple, spec_obs: Any, marker: Any) -> None:
                if marker == ("set",):
                    del req_obs[key]

            def allowed_next(t_next: int) -> list[int]:
                vals = list(range(introduced[t_next]))
                if introduced[t_next] < ks[t_next]:
                    vals.append(introduced[t_next])
                return vals

            def advance(pi: int, t: int, u: int, qr: Any) -> bool:
                nonlocal nodes, complete
                if pi == len(views):
                    for tt in range(horizon + 1):
                        if introduced[tt] != ks[tt]:
                            return False
                    return True
                p = views[pi]
                if t == horizon:
                    # Check terminal observation requirement for state u.
                    new_term = False
                    if not is_dc(p.terminal):
                        old = term_req.get(u)
                        if old is not None and old != p.terminal:
                            return False
                        if old is None:
                            term_req[u] = p.terminal
                            new_term = True
                    if pi + 1 == len(views):
                        ok = all(
                            introduced[tt] == ks[tt]
                            for tt in range(horizon + 1)
                        )
                    else:
                        np = views[pi + 1]
                        ok = advance(pi + 1, 0, initial_map[np.s0], np.q0)
                    if not ok and new_term:
                        del term_req[u]
                    return ok
                i = p.word[t]
                a_repl = env.emit[(qr, i)]
                key = (t, u, a_repl)
                spec_obs = p.observations[t]
                if key in assign:
                    nu, b = assign[key]
                    ok_obs, marker = impose_obs(key, spec_obs)
                    if not ok_obs:
                        return False
                    qr2 = env.update[(qr, i, b)]
                    ok = advance(pi, t + 1, nu, qr2)
                    if not ok:
                        undo_obs(key, spec_obs, marker)
                    return ok
                for b, qr2 in _iface_branches(env, qr, i, region.iface_outputs):
                    for nu in allowed_next(t + 1):
                        nodes += 1
                        if nodes > node_limit:
                            raise _NodeLimit()
                        assign[key] = (nu, b)
                        ok_obs, marker = impose_obs(key, spec_obs)
                        new_state = nu == introduced[t + 1]
                        if new_state:
                            introduced[t + 1] += 1
                        ok = False
                        if ok_obs:
                            ok = advance(pi, t + 1, nu, qr2)
                        if ok:
                            return True
                        if new_state:
                            introduced[t + 1] -= 1
                        undo_obs(key, spec_obs, marker)
                        del assign[key]
                return False

            try:
                first = views[0]
                if advance(0, 0, initial_map[first.s0], first.q0):
                    repl = _build_layered_replacement(
                        region,
                        env,
                        horizon,
                        ks,
                        initial_map,
                        assign,
                        req_obs,
                        term_req,
                    )
                    return repl
            except _NodeLimit:
                complete = False
                return None
        return None

    try:
        repl = run()
    except _NodeLimit:
        complete = False
        repl = None
    return {
        "found": repl is not None,
        "replacement": repl,
        "nodes": nodes,
        "search_complete": complete,
        "profile": ks,
    }


def min_layered_replacement(
    region: Region,
    env: FeedbackEnv,
    paths: Sequence[Mapping[str, Any]],
    horizon: int,
    *,
    max_layer_states: int = 3,
    node_limit: int = 200_000,
) -> dict[str, Any]:
    """Search minimum layered arbitrary replacement in profile order.

    Objective order: ``(max k_t, sum k_t, profile tuple)``.
    """
    candidates: list[tuple[int, ...]] = []
    lb_term = _terminal_lower_bound(paths)
    for ks in product(range(1, max_layer_states + 1), repeat=horizon + 1):
        if ks[horizon] < lb_term:
            continue
        candidates.append(ks)
    candidates.sort(key=lambda ks: (max(ks), sum(ks), ks))
    progress = []
    total_nodes = 0
    complete = True
    for ks in candidates:
        res = _search_layered_for_profile(
            region, env, paths, horizon, ks, node_limit=node_limit
        )
        total_nodes += res["nodes"]
        progress.append(
            {
                "profile": list(ks),
                "found": res["found"],
                "nodes": res["nodes"],
                "search_complete": res["search_complete"],
            }
        )
        if not res["search_complete"]:
            complete = False
            break
        if res["found"]:
            return {
                "found": True,
                "profile": ks,
                "replacement": res["replacement"],
                "search_complete": True,
                "total_nodes": total_nodes,
                "profile_progress": progress,
                "bounded_max_layer_states": max_layer_states,
            }
    return {
        "found": False,
        "profile": None,
        "replacement": None,
        "search_complete": complete,
        "total_nodes": total_nodes,
        "profile_progress": progress,
        "bounded_max_layer_states": max_layer_states,
    }


def _search_shared_state_machine(
    region: Region,
    env: FeedbackEnv,
    paths: Sequence[Mapping[str, Any]],
    horizon: int,
    max_states: int,
    *,
    clock_word: tuple | None,
    node_limit: int,
) -> dict[str, Any]:
    """DFS for stationary (clock_word=None) or clocked replacements."""
    views = _path_views(paths)
    if _terminal_lower_bound(paths) > max_states:
        return {
            "found": False,
            "states": None,
            "replacement": None,
            "nodes": 0,
            "search_complete": True,
            "initial_map_used": None,
        }
    nodes = 0
    complete = True
    clock_alphabet = (
        tuple(sorted(set(clock_word), key=repr)) if clock_word is not None else None
    )

    def key_for(u: int, a: Any, t: int) -> tuple:
        if clock_word is None:
            return (u, a)
        return (u, a, clock_word[t])

    for k in range(1, max_states + 1):
        for initial_map, intro0 in _initial_maps_canonical(region, k):
            assign: dict[tuple, tuple[int, Any]] = {}
            req_obs: dict[tuple, Any] = {}
            term_req: dict[int, Any] = {}
            introduced = intro0

            def allowed_next() -> list[int]:
                vals = list(range(introduced))
                if introduced < k:
                    vals.append(introduced)
                return vals

            def advance(pi: int, t: int, u: int, qr: Any) -> bool:
                nonlocal nodes, complete, introduced
                if pi == len(views):
                    return introduced == k
                p = views[pi]
                if t == horizon:
                    old = term_req.get(u)
                    new_term = False
                    if not is_dc(p.terminal):
                        if old is not None and old != p.terminal:
                            return False
                        if old is None:
                            term_req[u] = p.terminal
                            new_term = True
                    if pi + 1 == len(views):
                        ok = introduced == k
                    else:
                        np = views[pi + 1]
                        ok = advance(pi + 1, 0, initial_map[np.s0], np.q0)
                    if not ok and new_term:
                        del term_req[u]
                    return ok
                i = p.word[t]
                a_repl = env.emit[(qr, i)]
                key = key_for(u, a_repl, t)
                spec_obs = p.observations[t]
                if key in assign:
                    nu, b = assign[key]
                    added_req = False
                    if not is_dc(spec_obs):
                        old = req_obs.get(key)
                        if old is None:
                            req_obs[key] = spec_obs
                            added_req = True
                        elif old != spec_obs:
                            return False
                    qr2 = env.update[(qr, i, b)]
                    ok = advance(pi, t + 1, nu, qr2)
                    if not ok and added_req:
                        del req_obs[key]
                    return ok
                for b, qr2 in _iface_branches(env, qr, i, region.iface_outputs):
                    for nu in allowed_next():
                        nodes += 1
                        if nodes > node_limit:
                            raise _NodeLimit()
                        assign[key] = (nu, b)
                        old_req = req_obs.get(key)
                        added_req = False
                        if not is_dc(spec_obs) and old_req is None:
                            req_obs[key] = spec_obs
                            added_req = True
                            ok_obs = True
                        elif not is_dc(spec_obs) and old_req != spec_obs:
                            ok_obs = False
                        else:
                            ok_obs = True
                        new_state = nu == introduced
                        if new_state:
                            introduced += 1
                        ok = False
                        if ok_obs:
                            ok = advance(pi, t + 1, nu, qr2)
                        if ok:
                            return True
                        if new_state:
                            introduced -= 1
                        if added_req:
                            del req_obs[key]
                        del assign[key]
                return False

            try:
                first = views[0]
                if advance(0, 0, initial_map[first.s0], first.q0):
                    states = tuple(range(k))
                    if clock_word is None:
                        repl = _build_stationary_replacement(
                            region,
                            states,
                            initial_map,
                            assign,
                            req_obs,
                            term_req,
                            name=f"stationary_{region.name}_h{horizon}_k{k}",
                        )
                    else:
                        repl = _build_clocked_replacement(
                            region,
                            states,
                            clock_alphabet,
                            tuple(clock_word),
                            horizon,
                            initial_map,
                            assign,
                            req_obs,
                            term_req,
                            name=f"clocked_{region.name}_h{horizon}_k{k}",
                        )
                    return {
                        "found": True,
                        "states": k,
                        "replacement": repl,
                        "nodes": nodes,
                        "search_complete": True,
                        "initial_map_used": initial_map,
                    }
            except _NodeLimit:
                complete = False
                return {
                    "found": False,
                    "states": k,
                    "replacement": None,
                    "nodes": nodes,
                    "search_complete": False,
                    "initial_map_used": None,
                }
    return {
        "found": False,
        "states": None,
        "replacement": None,
        "nodes": nodes,
        "search_complete": complete,
        "initial_map_used": None,
    }


def min_stationary_replacement(
    region: Region,
    env: FeedbackEnv,
    paths: Sequence[Mapping[str, Any]],
    horizon: int,
    *,
    max_states: int = 3,
    node_limit: int = 200_000,
) -> dict[str, Any]:
    res = _search_shared_state_machine(
        region,
        env,
        paths,
        horizon,
        max_states,
        clock_word=None,
        node_limit=node_limit,
    )
    return {
        "found": res["found"],
        "states": res["states"],
        "replacement": res["replacement"],
        "nodes": res["nodes"],
        "search_complete": res["search_complete"],
        "bounded_max_states": max_states,
    }


def min_clocked_replacement(
    region: Region,
    env: FeedbackEnv,
    paths: Sequence[Mapping[str, Any]],
    horizon: int,
    clock_word: Sequence[Any],
    *,
    max_states: int = 3,
    node_limit: int = 200_000,
) -> dict[str, Any]:
    word = tuple(clock_word)
    if len(word) != horizon:
        raise ValueError("clock_word length must equal horizon")
    res = _search_shared_state_machine(
        region,
        env,
        paths,
        horizon,
        max_states,
        clock_word=word,
        node_limit=node_limit,
    )
    return {
        "found": res["found"],
        "states": res["states"],
        "replacement": res["replacement"],
        "nodes": res["nodes"],
        "search_complete": res["search_complete"],
        "clock_word": word,
        "bounded_max_states": max_states,
    }


# ---------------------------------------------------------------------------
# Independent exhaustive enumeration for small stationary replacements
# ---------------------------------------------------------------------------


def enumerate_stationary_candidates(
    region: Region,
    k: int,
    *,
    iface_choices: Sequence[Hashable] | None = None,
    initial_map: Mapping[Hashable, int] | None = None,
):
    """Yield (transition, iface, initial_map) candidates with k states.

    Transitions and interface outputs are total on the region input alphabet.
    Observation labels are not enumerated: they are derived by the exact
    observation-existence checker, which is lossless because observations do
    not drive the environment.
    """
    iface_choices = tuple(iface_choices) if iface_choices is not None else tuple(region.iface_outputs)
    inputs = tuple(region.inputs)
    entries = [(u, a) for u in range(k) for a in inputs]
    init_maps = []
    if initial_map is not None:
        init_maps = [dict(initial_map)]
    else:
        for tup in product(range(k), repeat=len(region.initial)):
            init_maps.append(
                {s: tup[i] for i, s in enumerate(region.initial)}
            )
    for init in init_maps:
        for trans_vals in product(range(k), repeat=len(entries)):
            transition = {
                entries[i]: trans_vals[i] for i in range(len(entries))
            }
            for iface_vals in product(iface_choices, repeat=len(entries)):
                iface = {
                    entries[i]: iface_vals[i] for i in range(len(entries))
                }
                yield transition, iface, init


def min_arbitrary_replacement_exhaustive(
    region: Region,
    env: FeedbackEnv,
    *,
    max_states: int = 3,
    horizon: int | None = None,
    iface_choices: Sequence[Hashable] | None = None,
    max_candidates: int = 5_000_000,
) -> dict[str, Any]:
    """Exhaustive minimum k-state replacement over all transition/iface tables.

    Uses :func:`core.check_candidate_exists_obs` (unbounded product BFS or
    finite-horizon enumeration) to decide exact free-DC observation existence.
    Returns the first valid k in ascending order, the explicit replacement
    with derived observations and a count of candidates examined.
    """
    examined_total = 0
    for k in range(1, max_states + 1):
        examined = 0
        for transition, iface, initial_map in enumerate_stationary_candidates(
            region, k, iface_choices=iface_choices
        ):
            examined += 1
            examined_total += 1
            if examined_total > max_candidates:
                return {
                    "found": False,
                    "states": None,
                    "replacement": None,
                    "search_complete": False,
                    "examined_by_k": None,
                    "examined_total": examined_total,
                }
            chk = core.check_candidate_exists_obs(
                region, env, transition, iface, initial_map, horizon=horizon
            )
            if not chk["valid"]:
                continue
            # Derive observation table and terminal table.
            inputs = tuple(region.inputs)
            obs: dict[tuple[int, Hashable], Any] = {}
            for u in range(k):
                for a in inputs:
                    key = (u, a)
                    obs[key] = chk["req_obs"].get(key, DC)
            terminal = {
                u: chk["term_req"].get(u, DC) for u in range(k)
            }
            repl = StationaryReplacement(
                name=f"exhaustive_{region.name}_h{horizon}_k{k}",
                states=tuple(range(k)),
                inputs=tuple(region.inputs),
                iface_outputs=tuple(region.iface_outputs),
                observations=tuple(region.observations),
                transition=dict(transition),
                iface=dict(iface),
                obs=obs,
                terminal=terminal,
                initial_map=dict(initial_map),
            )
            core.validate_stationary_replacement(region, repl)
            return {
                "found": True,
                "states": k,
                "replacement": repl,
                "search_complete": True,
                "examined_by_k": {str(k): examined},
                "examined_total": examined_total,
                "reachable_states": chk["reachable_states"],
                "exercised_entries": chk["exercised_entries"],
            }
    return {
        "found": False,
        "states": None,
        "replacement": None,
        "search_complete": True,
        "examined_by_k": None,
        "examined_total": examined_total,
    }


def restricted_growth_clock_words(horizon: int) -> list[tuple[int, ...]]:
    """Canonical restricted-growth clock words of given length."""
    return list(_restricted_growth_tuples(horizon, horizon, exact=False)) if horizon > 0 else [()]
