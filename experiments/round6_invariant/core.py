"""Round 6 lane 1: time-invariant vs free-clock (layered) contextual replacement.

Declared open-loop model
------------------------
A region is a finite deterministic Mealy machine ``R = (S, A, B, delta, lambda,
S0)`` with nonempty declared initial set ``S0``.  The open-loop context presents
any input word ``w in A^T`` and observes the exact output trace (full input
alphabet, full output observation).  Reachable layer ``t`` is
``S_t = delta(S0, A^t)``.

Residual equivalence at layer ``t`` groups reachable states by equality of the
length-``(T-t)`` output tree on all continuation words.  Let ``q_t`` be the
number of classes, with ``q_T = 1`` (empty continuation).

Free-clock / layered replacement (Rounds 3-5)
---------------------------------------------
A layered transducer may use different state sets, transition functions and
output functions at each layer ``t``.  The exact minimum persistent-bit cost is

    b_free = ceil(log2(max_{0 <= t <= T} q_t)).

Time-invariant replacement (this lane)
--------------------------------------
A time-invariant replacement is a single finite deterministic Mealy machine
``M = (U, A, B, delta_M, lambda_M)`` with an initial map ``rho0: S0 -> U``.
It is valid at horizon ``T`` iff for every ``s0 in S0`` and every input word
``w`` of length ``<= T`` the output trace of ``M`` from ``rho0(s0)`` equals the
output trace of ``R`` from ``s0``.  Persistent state count is the number of
states reachable from ``rho0(S0)`` by words of length ``<= T``; persistent bits
are its ceiling base-2 logarithm.  ``N_T(R)`` denotes the exact minimum state
count over all valid time-invariant replacements, and
``b_stat = ceil(log2(N_T(R)))``.

All computations are exact finite tables/integer arithmetic.  No floating
point, sampling, randomness or asymptotic extrapolation is used.
"""

from __future__ import annotations

import itertools
from typing import Any, Hashable, Mapping, Sequence

from experiments.contextual_theory.model import (
    MealyMachine,
    ceil_log2,
    horizon_signature,
    validate_machine,
)


# ---------------------------------------------------------------------------
# Reachability and layered residual profile
# ---------------------------------------------------------------------------

def reachable_layers(machine: MealyMachine, horizon: int) -> list[tuple[Hashable, ...]]:
    """Reachable state sets at layers t = 0..horizon under exact-length words."""
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    validate_machine(machine)
    layers: list[tuple[Hashable, ...]] = [
        tuple(sorted(set(machine.initial), key=repr))
    ]
    for _ in range(horizon):
        nxt = {
            machine.transition[(s, a)]
            for s in layers[-1]
            for a in machine.inputs
        }
        layers.append(tuple(sorted(nxt, key=repr)))
    return layers


def layered_profile(machine: MealyMachine, horizon: int) -> dict[str, Any]:
    """Exact backward residual-class profile with free clock.

    Mirrors the Round-3/5 definition: at layer t < horizon states are grouped
    by ``horizon_signature(..., horizon - t)``; at layer horizon all reachable
    states form one terminal class.  Classes are canonically ordered by first
    sorted-state occurrence.
    """
    validate_machine(machine)
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    T = horizon
    layers = reachable_layers(machine, T)
    memo: dict[tuple[Hashable, int], Any] = {}
    classes: list[list[tuple[Hashable, ...]]] = []
    class_of: list[dict[Hashable, int]] = []
    for t in range(T + 1):
        layer = layers[t]
        if t == T:
            classes.append([tuple(layer)])
            class_of.append({s: 0 for s in layer})
            continue
        sig_to_id: dict[Any, int] = {}
        members: list[list[Hashable]] = []
        cid: dict[Hashable, int] = {}
        for s in layer:
            sig = horizon_signature(machine, s, T - t, memo)
            if sig not in sig_to_id:
                sig_to_id[sig] = len(members)
                members.append([])
            c = sig_to_id[sig]
            cid[s] = c
            members[c].append(s)
        classes.append([tuple(group) for group in members])
        class_of.append(cid)

    well_defined = True
    for t in range(T):
        for group in classes[t]:
            rep = group[0]
            for s in group:
                for a in machine.inputs:
                    if machine.output[(s, a)] != machine.output[(rep, a)]:
                        well_defined = False
                    if class_of[t + 1][machine.transition[(s, a)]] != class_of[t + 1][
                        machine.transition[(rep, a)]
                    ]:
                        well_defined = False

    class_counts = [len(group) for group in classes]
    max_classes = max(class_counts) if class_counts else 0
    persistent_bits = ceil_log2(max_classes) if max_classes > 1 else 0
    return {
        "horizon": T,
        "reachable_layers": [list(layer) for layer in layers],
        "reachable_counts": [len(layer) for layer in layers],
        "classes": [[list(group) for group in layer] for layer in classes],
        "class_of": class_of,
        "class_counts": class_counts,
        "max_classes": max_classes,
        "persistent_bits": persistent_bits,
        "transitions_well_defined": well_defined,
    }


def residual_dag(machine: MealyMachine, horizon: int, profile: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Layered **situation** diagram used for stationary (time-invariant) synthesis.

    Vertices are reachable situations ``(t, s)`` for ``0 <= t < horizon`` and
    source state ``s`` reached by exact-length-``t`` words from ``S0``.  Each
    vertex carries the immediate output vector (one output per input symbol)
    and, for ``t < horizon - 1``, the deterministic successor situation
    ``(t + 1, delta(s, a))``.  Transitions out of layer ``horizon - 1`` are
    marked ``-1`` because only the immediate output is constrained there.

    Keeping source-state situations rather than collapsing equal same-layer
    residuals is necessary: a stationary machine can realize one depth-``h``
    residual class with several states whose deeper behavior differs (e.g. the
    source machine itself when two states share only a short remaining
    residual).  A separate ``residual_vertices`` list records the layered
    residual-class diagram for the OBDD/width comparison.
    """
    if profile is None:
        profile = layered_profile(machine, horizon)
    T = horizon
    layers = reachable_layers(machine, T)
    if T == 0:
        return {
            "vertices": [],
            "vertex_index": {},
            "outputs": [],
            "successors": [],
            "profile": profile,
            "layers": layers,
        }
    vertices: list[tuple[int, Hashable]] = []
    vertex_index: dict[tuple[int, Hashable], int] = {}
    for t in range(T):
        for s in layers[t]:
            vertex_index[(t, s)] = len(vertices)
            vertices.append((t, s))
    outputs: list[tuple[Hashable, ...]] = []
    successors: list[tuple[int, ...]] = []
    for (t, s) in vertices:
        outputs.append(tuple(machine.output[(s, a)] for a in machine.inputs))
        if t == T - 1:
            successors.append(tuple(-1 for _ in machine.inputs))
        else:
            nxt = []
            for a in machine.inputs:
                s_next = machine.transition[(s, a)]
                nxt.append(vertex_index[(t + 1, s_next)])
            successors.append(tuple(nxt))
    return {
        "vertices": vertices,
        "vertex_index": vertex_index,
        "outputs": outputs,
        "successors": successors,
        "profile": profile,
        "layers": layers,
    }


# ---------------------------------------------------------------------------
# Exact stationary congruence minimization (bounded backtracking)
# ---------------------------------------------------------------------------

def _uf_find(parent: list[int], x: int) -> int:
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def _clone_search_state(state: dict[str, Any]) -> dict[str, Any]:
    return {
        "color": state["color"].copy(),
        "parent": state["parent"].copy(),
        "group_color": state["group_color"].copy(),
        "block_ov": state["block_ov"].copy(),
        "block_rep": [row.copy() for row in state["block_rep"]],
    }


def _try_assign_vertex(
    state: dict[str, Any],
    v: int,
    block: int,
    n_inputs: int,
    outputs: Sequence[tuple[Hashable, ...]],
    successors: Sequence[tuple[int, ...]],
) -> bool:
    color = state["color"]
    parent = state["parent"]
    group_color = state["group_color"]
    block_ov = state["block_ov"]
    block_rep = state["block_rep"]

    root_v = _uf_find(parent, v)
    forced = group_color[root_v]
    if forced != -1 and forced != block:
        return False
    if block_ov[block] is not None and block_ov[block] != outputs[v]:
        return False
    block_ov[block] = outputs[v]
    color[v] = block
    group_color[root_v] = block

    for ai in range(n_inputs):
        target = successors[v][ai]
        if target == -1:
            continue
        rep = block_rep[block][ai]
        if rep == -1:
            block_rep[block][ai] = target
            continue
        rt = _uf_find(parent, target)
        rr = _uf_find(parent, rep)
        if rt == rr:
            continue
        ct = group_color[rt]
        cr = group_color[rr]
        if ct != -1 and cr != -1 and ct != cr:
            return False
        parent[rr] = rt
        group_color[rt] = ct if ct != -1 else cr
    return True


def find_stationary_partition(
    outputs: Sequence[tuple[Hashable, ...]],
    successors: Sequence[tuple[int, ...]],
    n_inputs: int,
    max_blocks: int,
) -> list[int] | None:
    """Exact partition into at most ``max_blocks`` stationary states.

    A block (machine state) must have constant immediate output vector and,
    for each input, all non-wildcard successor vertices of its members must
    belong to a single block.  Vertices at layer ``horizon - 1`` have wildcard
    successors.  Returns a restricted-growth colouring (block labels in order
    of first occurrence) or None.
    """
    m = len(outputs)
    if m == 0:
        return []
    if max_blocks < 1:
        return None
    order = list(range(m))

    init_state = {
        "color": [-1] * m,
        "parent": list(range(m)),
        "group_color": [-1] * m,
        "block_ov": [None] * max_blocks,
        "block_rep": [[-1] * n_inputs for _ in range(max_blocks)],
    }

    def dfs(pos: int, blocks_used: int, state: dict[str, Any]) -> list[int] | None:
        if pos == m:
            return state["color"].copy()
        v = order[pos]
        root_v = _uf_find(state["parent"], v)
        forced = state["group_color"][root_v]
        if forced != -1:
            candidates = [forced]
        else:
            candidates = list(range(blocks_used))
            if blocks_used < max_blocks:
                candidates.append(blocks_used)
        for block in candidates:
            if block >= max_blocks:
                continue
            new_state = _clone_search_state(state)
            if not _try_assign_vertex(
                new_state, v, block, n_inputs, outputs, successors
            ):
                continue
            new_used = blocks_used if block < blocks_used else blocks_used + 1
            result = dfs(pos + 1, new_used, new_state)
            if result is not None:
                return result
        return None

    return dfs(0, 0, init_state)


def _construct_stationary_machine(
    source: MealyMachine,
    horizon: int,
    dag: Mapping[str, Any],
    colors: Sequence[int],
    name: str | None = None,
) -> tuple[MealyMachine, dict[Hashable, int]]:
    profile = dag["profile"]
    vertices = dag["vertices"]
    vertex_index = dag["vertex_index"]
    outputs = dag["outputs"]
    successors = dag["successors"]
    if not vertices:
        # Horizon 0: no output is observed; one arbitrary state suffices.
        out_symbol = source.outputs[0]
        transition = {(0, a): 0 for a in source.inputs}
        output = {(0, a): out_symbol for a in source.inputs}
        machine = MealyMachine(
            name=name or f"{source.name}/stationary-min-{horizon}",
            states=(0,),
            inputs=source.inputs,
            outputs=source.outputs,
            transition=transition,
            output=output,
            initial=(0,),
        )
        validate_machine(machine)
        return machine, {s: 0 for s in source.initial}

    used_blocks = sorted(set(colors))
    renumber = {b: i for i, b in enumerate(used_blocks)}
    K = len(used_blocks)
    block_members: dict[int, list[int]] = {b: [] for b in used_blocks}
    for v_idx, b in enumerate(colors):
        block_members[b].append(v_idx)

    transition: dict[tuple[int, Hashable], int] = {}
    output: dict[tuple[int, Hashable], Hashable] = {}
    for old_b in used_blocks:
        b = renumber[old_b]
        members = block_members[old_b]
        rep_v = members[0]
        for ai, a in enumerate(source.inputs):
            output[(b, a)] = outputs[rep_v][ai]
            target_blocks = {
                colors[successors[v][ai]]
                for v in members
                if successors[v][ai] != -1
            }
            if len(target_blocks) > 1:
                raise AssertionError("partition is not transition-consistent")
            transition[(b, a)] = renumber[next(iter(target_blocks))] if target_blocks else b

    initial_map: dict[Hashable, int] = {}
    for s0 in source.initial:
        v = vertex_index[(0, s0)]
        initial_map[s0] = renumber[colors[v]]
    initial_states = tuple(sorted(set(initial_map.values())))
    machine = MealyMachine(
        name=name or f"{source.name}/stationary-min-{horizon}",
        states=tuple(range(K)),
        inputs=source.inputs,
        outputs=source.outputs,
        transition=transition,
        output=output,
        initial=initial_states,
    )
    validate_machine(machine)
    return machine, initial_map


def verify_stationary_replacement(
    source: MealyMachine,
    candidate: MealyMachine,
    initial_map: Mapping[Hashable, int],
    horizon: int,
) -> dict[str, Any]:
    """Exact trace equality on all declared initial states and words <= horizon."""
    if tuple(source.inputs) != tuple(candidate.inputs):
        raise ValueError("input alphabets differ")
    if tuple(source.outputs) != tuple(candidate.outputs):
        raise ValueError("output alphabets differ")
    initial_dict = derive_initial_map(source, candidate, initial_map)
    memo: dict[tuple[int, Hashable, int], bool] = {}

    def rec(rem: int, s: Hashable, u: Hashable) -> bool:
        if rem == 0:
            return True
        key = (rem, s, u)
        if key in memo:
            return memo[key]
        ok = True
        for a in source.inputs:
            if source.output[(s, a)] != candidate.output[(u, a)]:
                ok = False
                break
            if not rec(rem - 1, source.transition[(s, a)], candidate.transition[(u, a)]):
                ok = False
                break
        memo[key] = ok
        return ok

    valid = all(
        rec(horizon, s0, initial_dict[s0]) for s0 in source.initial
    )
    # Candidate states reachable by words of length <= horizon from initial map.
    current = set(initial_dict.values())
    reachable: set[int] = set(current)
    for _ in range(horizon):
        current = {
            candidate.transition[(u, a)] for u in current for a in candidate.inputs
        }
        reachable |= current
    return {
        "valid": valid,
        "initial_map": {str(k): v for k, v in initial_dict.items()},
        "reachable_state_count": len(reachable),
        "reachable_states": sorted(reachable),
    }


def derive_initial_map(
    source: MealyMachine,
    candidate: MealyMachine,
    initial_map: Mapping[Hashable, int] | None,
) -> dict[Hashable, int]:
    if initial_map is None:
        if len(source.initial) != 1 or len(candidate.initial) != 1:
            raise ValueError("explicit initial_map required for multi-initial machines")
        return {source.initial[0]: candidate.initial[0]}
    return dict(initial_map)


def minimum_stationary_states(
    machine: MealyMachine,
    horizon: int,
    return_witness: bool = False,
    certificate: bool = True,
) -> dict[str, Any]:
    """Exact minimum state count N_T(R) of a valid time-invariant replacement."""
    validate_machine(machine)
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    profile = layered_profile(machine, horizon)
    q = profile["max_classes"]
    if horizon == 0:
        result: dict[str, Any] = {
            "horizon": 0,
            "class_counts": profile["class_counts"],
            "max_classes": q,
            "free_bits": 0,
            "min_stationary_states": 1,
            "stationary_bits": 0,
            "state_gap": 0,
            "bit_gap": 0,
            "layered_nonterminal_nodes": 0,
            "obdd_total_nodes_including_terminal": 1,
            "source_reachable_states": len(set(machine.initial)),
        }
        if return_witness:
            wit, init_map = _construct_stationary_machine(machine, 0, residual_dag(machine, 0, profile), [])
            result["witness"] = wit
            result["initial_map"] = init_map
            result["verification"] = verify_stationary_replacement(machine, wit, init_map, 0)
        return result

    dag = residual_dag(machine, horizon, profile)
    layered_nodes = sum(profile["class_counts"][t] for t in range(horizon))
    n_inputs = len(machine.inputs)
    lower = q
    upper = layered_nodes
    min_states = None
    colors = None
    for n in range(lower, upper + 1):
        found = find_stationary_partition(dag["outputs"], dag["successors"], n_inputs, n)
        if found is not None:
            min_states = max(found) + 1
            colors = found
            break
    if colors is None or min_states is None:
        raise AssertionError("layered-residual partition should always be feasible")

    witness_machine: MealyMachine | None = None
    initial_map: dict[Hashable, int] | None = None
    verification: dict[str, Any] | None = None
    congruence_ok = True
    blocks: dict[int, list[int]] = {}
    for v_idx, b in enumerate(colors):
        blocks.setdefault(b, []).append(v_idx)
    for b, members in blocks.items():
        ov0 = dag["outputs"][members[0]]
        for v in members[1:]:
            if dag["outputs"][v] != ov0:
                congruence_ok = False
        for ai in range(n_inputs):
            target_colors = {
                colors[dag["successors"][v][ai]]
                for v in members
                if dag["successors"][v][ai] != -1
            }
            if len(target_colors) > 1:
                congruence_ok = False
    if certificate:
        witness_machine, initial_map = _construct_stationary_machine(
            machine, horizon, dag, colors
        )
        verification = verify_stationary_replacement(
            machine, witness_machine, initial_map, horizon
        )
        if not verification["valid"]:
            raise AssertionError("constructed stationary machine failed validation")
        if verification["reachable_state_count"] != min_states:
            raise AssertionError("constructed machine has unreachable states")

    source_layers = reachable_layers(machine, horizon)
    source_reach = set().union(*[set(layer) for layer in source_layers])
    result = {
        "horizon": horizon,
        "class_counts": profile["class_counts"],
        "max_classes": q,
        "free_bits": profile["persistent_bits"],
        "min_stationary_states": min_states,
        "stationary_bits": ceil_log2(min_states),
        "state_gap": min_states - q,
        "bit_gap": ceil_log2(min_states) - profile["persistent_bits"],
        "layered_nonterminal_nodes": layered_nodes,
        "obdd_total_nodes_including_terminal": layered_nodes + 1,
        "source_reachable_states": len(source_reach),
        "congruence_ok": congruence_ok,
        "bounds_ok": (
            q <= min_states
            and min_states <= layered_nodes
            and min_states <= horizon * q
            and min_states <= len(source_reach)
        ),
    }
    if return_witness:
        result["witness"] = witness_machine
        result["initial_map"] = initial_map or {}
        result["verification"] = verification
        result["partition"] = list(colors)
        result["vertices"] = list(dag["vertices"])
    return result


# ---------------------------------------------------------------------------
# Characterization: is the free-clock optimum achieved by a stationary machine?
# ---------------------------------------------------------------------------

def check_max_layer_congruence(
    machine: MealyMachine,
    horizon: int,
    profile: Mapping[str, Any] | None = None,
    max_assignments: int = 200000,
) -> dict[str, Any]:
    """Exact max-layer situation-congruence criterion for a q-block realization.

    Let ``q = max_t q_t`` and choose a max-width layer ``t*`` with
    ``q_{t*} = q``.  If a q-state time-invariant replacement exists, every
    block contains exactly one residual class of layer ``t*``; hence all
    reachable situations ``(t, s)`` can be labelled by a class ``ell`` of layer
    ``t*`` with:

    1. ``(t*, s)`` has label equal to the residual class of ``s`` at ``t*``;
    2. the immediate output vector of ``(t, s)`` equals that of class ``ell``;
    3. for every label ``ell`` and input ``a``, all non-terminal successor
       situations of label-``ell`` situations have one common label
       ``delta(ell, a)``.

    This routine enumerates the (small) output-filtered label assignments for
    each max-width layer, bounded by ``max_assignments``.  It is exact when not
    skipped and is used as an independent check of the minimization solver on
    bounded scans and explicit witnesses.
    """
    if profile is None:
        profile = layered_profile(machine, horizon)
    q = profile["max_classes"]
    T = horizon
    if T == 0:
        return {"q": 1, "achievable": True, "skipped": False, "witness": {"t_star": 0}}
    layers = reachable_layers(machine, T)
    situations = [(t, s) for t in range(T) for s in layers[t]]
    sit_index = {x: i for i, x in enumerate(situations)}
    n_inputs = len(machine.inputs)
    ov_sit = [
        tuple(machine.output[(s, a)] for a in machine.inputs)
        for (t, s) in situations
    ]
    next_sit: list[tuple[int, ...]] = []
    for (t, s) in situations:
        if t == T - 1:
            next_sit.append(tuple(-1 for _ in machine.inputs))
        else:
            next_sit.append(
                tuple(
                    sit_index[(t + 1, machine.transition[(s, a)])]
                    for a in machine.inputs
                )
            )
    class_counts = profile["class_counts"]
    if q == 1:
        achievable = all(ov == ov_sit[0] for ov in ov_sit)
        return {
            "q": 1,
            "achievable": achievable,
            "skipped": False,
            "assignments_checked": 1,
            "witness": {
                "t_star": 0,
                "labels": [0] * len(situations),
                "delta": {"(0,0)": 0} if achievable else {},
            } if achievable else None,
            "max_layers": [t for t in range(T + 1) if class_counts[t] == 1],
        }
    max_layers = [t for t in range(T) if class_counts[t] == q]
    total_checked = 0
    skipped = False
    for t_star in max_layers:
        tstar_classes = profile["classes"][t_star]
        class_of_tstar = profile["class_of"][t_star]
        tstar_ov = [
            tuple(machine.output[(group[0], a)] for a in machine.inputs)
            for group in tstar_classes
        ]
        domains: list[list[int]] = []
        feasible = True
        for i, (t, s) in enumerate(situations):
            if t == t_star:
                dom = [class_of_tstar[s]]
            else:
                dom = [ell for ell in range(q) if ov_sit[i] == tstar_ov[ell]]
            if not dom:
                feasible = False
                break
            domains.append(dom)
        if not feasible:
            continue
        combinations = 1
        for dom in domains:
            combinations *= len(dom)
        if combinations > max_assignments:
            skipped = True
            continue
        for labels in itertools.product(*domains):
            total_checked += 1
            delta: dict[tuple[int, int], int] = {}
            consistent = True
            for x_idx, (t, s) in enumerate(situations):
                if t == T - 1:
                    continue
                ell = labels[x_idx]
                for ai in range(n_inputs):
                    target = next_sit[x_idx][ai]
                    value = labels[target]
                    key = (ell, ai)
                    if key in delta and delta[key] != value:
                        consistent = False
                        break
                    delta[key] = value
                if not consistent:
                    break
            if consistent:
                return {
                    "q": q,
                    "achievable": True,
                    "skipped": False,
                    "assignments_checked": total_checked,
                    "witness": {
                        "t_star": t_star,
                        "situations": [[t, str(s)] for (t, s) in situations],
                        "labels": list(labels),
                        "delta": {f"({k[0]},{k[1]})": v for k, v in sorted(delta.items())},
                    },
                }
    return {
        "q": q,
        "achievable": False,
        "skipped": skipped,
        "assignments_checked": total_checked,
        "max_layers": max_layers,
    }


# ---------------------------------------------------------------------------
# Independent brute-force validation and exhaustive small scans
# ---------------------------------------------------------------------------

def _all_candidate_machines(
    n_states: int,
    inputs: tuple[Hashable, ...],
    outputs: tuple[Hashable, ...],
):
    """Enumerate all labeled n-state Mealy machines over fixed alphabets."""
    n_inputs = len(inputs)
    trans_slots = [(s, a) for s in range(n_states) for a in inputs]
    for trans_choice in itertools.product(range(n_states), repeat=len(trans_slots)):
        transition = {
            slot: trans_choice[i] for i, slot in enumerate(trans_slots)
        }
        for out_choice in itertools.product(range(len(outputs)), repeat=len(trans_slots)):
            output = {
                slot: outputs[out_choice[i]] for i, slot in enumerate(trans_slots)
            }
            yield transition, output


def brute_force_min_stationary_states(
    source: MealyMachine,
    horizon: int,
    max_states: int,
) -> dict[str, Any]:
    """Bounded exhaustive search over all labeled Mealy machines with <= max_states.

    For multiple source initials the first initial is mapped to candidate state
    0 without loss of generality (candidate labels are symmetric); remaining
    source initials range over all candidate states.  Returns the first (minimum)
    state count with a valid candidate, plus machine counts tested.
    """
    inputs = tuple(source.inputs)
    outputs = tuple(source.outputs)
    initials = tuple(source.initial)
    for n in range(1, max_states + 1):
        tested = 0
        for transition, output in _all_candidate_machines(n, inputs, outputs):
            tested += 1
            rest_mappings = itertools.product(range(n), repeat=max(0, len(initials) - 1))
            for rest in rest_mappings:
                mapping_values = (0,) + tuple(rest)
                initial_map = {s0: u for s0, u in zip(initials, mapping_values)}
                candidate = MealyMachine(
                    name=f"bf-n{n}",
                    states=tuple(range(n)),
                    inputs=inputs,
                    outputs=outputs,
                    transition=transition,
                    output=output,
                    initial=tuple(sorted(set(mapping_values))),
                )
                # Inline exact trace check (candidate is total, finite horizon).
                memo: dict[tuple[int, Hashable, int], bool] = {}

                def rec(rem: int, s: Hashable, u: int) -> bool:
                    if rem == 0:
                        return True
                    key = (rem, s, u)
                    if key in memo:
                        return memo[key]
                    ok = True
                    for a in inputs:
                        if source.output[(s, a)] != candidate.output[(u, a)]:
                            ok = False
                            break
                        if not rec(
                            rem - 1,
                            source.transition[(s, a)],
                            candidate.transition[(u, a)],
                        ):
                            ok = False
                            break
                    memo[key] = ok
                    return ok

                if all(rec(horizon, s0, initial_map[s0]) for s0 in initials):
                    return {
                        "min_states": n,
                        "machines_tested": tested,
                        "initial_map": initial_map,
                    }
    return {"min_states": None, "machines_tested": None, "initial_map": None}


def _json_symbol(x: Any) -> Any:
    if isinstance(x, (int, str, bool)) or x is None:
        return x
    return repr(x)


def serialize_machine(machine: MealyMachine) -> dict[str, Any]:
    """Deterministic JSON-friendly table serialization."""
    return {
        "name": machine.name,
        "states": [_json_symbol(s) for s in machine.states],
        "inputs": [_json_symbol(a) for a in machine.inputs],
        "outputs": [_json_symbol(b) for b in machine.outputs],
        "initial": [_json_symbol(s) for s in machine.initial],
        "transition": [
            [_json_symbol(s), _json_symbol(a), _json_symbol(machine.transition[(s, a)])]
            for s in machine.states
            for a in machine.inputs
        ],
        "output": [
            [_json_symbol(s), _json_symbol(a), _json_symbol(machine.output[(s, a)])]
            for s in machine.states
            for a in machine.inputs
        ],
    }


def scan_two_state_machines(horizon: int) -> dict[str, Any]:
    """Exhaustive scan: all 2-state 2-input 2-output Mealy machines, all S0."""
    inputs = (0, 1)
    outputs = (0, 1)
    rows = []
    violations = {
        "lower": 0,
        "upper": 0,
        "layered_total": 0,
        "source_upper": 0,
        "congruence": 0,
        "mapping_criterion": 0,
        "brute_force": 0,
        "profile_row_mismatch": 0,
    }
    mapping_skipped = 0
    mapping_checked = 0
    first_witnesses: dict[str, dict[str, Any]] = {}
    for transition, output in _all_candidate_machines(2, inputs, outputs):
        for init_mask in range(1, 4):
            initial = tuple(s for s in range(2) if (init_mask >> s) & 1)
            machine = MealyMachine(
                name=f"two-state-{init_mask}",
                states=(0, 1),
                inputs=inputs,
                outputs=outputs,
                transition=transition,
                output=output,
                initial=initial,
            )
            report = minimum_stationary_states(machine, horizon, certificate=False)
            profile = layered_profile(machine, horizon)
            mapping = check_max_layer_congruence(machine, horizon, profile)
            if mapping["skipped"]:
                mapping_skipped += 1
            else:
                mapping_checked += 1
                if mapping["achievable"] != (report["min_stationary_states"] == report["max_classes"]):
                    violations["mapping_criterion"] += 1
            if not report["bounds_ok"]:
                violations["congruence"] += 1
            if report["min_stationary_states"] < report["max_classes"]:
                violations["lower"] += 1
            if report["min_stationary_states"] > horizon * report["max_classes"]:
                violations["upper"] += 1
            if report["min_stationary_states"] > report["layered_nonterminal_nodes"]:
                violations["layered_total"] += 1
            if report["min_stationary_states"] > report["source_reachable_states"]:
                violations["source_upper"] += 1
            if not report["congruence_ok"]:
                violations["congruence"] += 1
            if independent_residual_row_check(machine, horizon) != report["class_counts"]:
                violations["profile_row_mismatch"] += 1
            q = report["max_classes"]
            n = report["min_stationary_states"]
            # Independent brute-force check of n (source has 2 states, N <= 2).
            bf = brute_force_min_stationary_states(machine, horizon, max_states=1)
            expected = 1 if bf["min_states"] == 1 else 2
            if expected != n:
                violations["brute_force"] += 1
            row = {
                "initial": list(initial),
                "class_counts": report["class_counts"],
                "q": q,
                "N": n,
                "free_bits": report["free_bits"],
                "stat_bits": report["stationary_bits"],
                "state_gap": report["state_gap"],
                "bit_gap": report["bit_gap"],
                "layered_nodes": report["layered_nonterminal_nodes"],
                "source_reach": report["source_reachable_states"],
            }
            rows.append(row)
            gap_key = (
                f"bit_gap={report['bit_gap']},state_gap={report['state_gap']},"
                f"q={q},N={n}"
            )
            if gap_key not in first_witnesses:
                first_witnesses[gap_key] = {
                    **row,
                    "machine": serialize_machine(machine),
                }
    return {
        "horizon": horizon,
        "machines": len(rows),
        "violations": violations,
        "mapping_checked": mapping_checked,
        "mapping_skipped": mapping_skipped,
        "distribution_q_N_bits": _summarize(rows),
        "max_bit_gap": max(row["bit_gap"] for row in rows),
        "max_state_gap": max(row["state_gap"] for row in rows),
        "first_witness_by_bit_gap": _first_by(rows, "bit_gap"),
        "first_witness_by_gap": first_witnesses,
    }


def scan_three_state_one_input(horizon: int) -> dict[str, Any]:
    """Exhaustive scan: all 3-state 1-input 2-output Mealy machines, all S0."""
    inputs = (0,)
    outputs = (0, 1)
    rows = []
    violations = {
        "lower": 0,
        "upper": 0,
        "layered_total": 0,
        "source_upper": 0,
        "congruence": 0,
        "brute_force": 0,
        "profile_row_mismatch": 0,
    }
    first_witnesses: dict[str, dict[str, Any]] = {}
    for transition, output in _all_candidate_machines(3, inputs, outputs):
        for init_mask in range(1, 8):
            initial = tuple(s for s in range(3) if (init_mask >> s) & 1)
            machine = MealyMachine(
                name=f"three-state-1in-{init_mask}",
                states=(0, 1, 2),
                inputs=inputs,
                outputs=outputs,
                transition=transition,
                output=output,
                initial=initial,
            )
            report = minimum_stationary_states(machine, horizon, certificate=False)
            q = report["max_classes"]
            n = report["min_stationary_states"]
            if n < q:
                violations["lower"] += 1
            if n > horizon * q:
                violations["upper"] += 1
            if n > report["layered_nonterminal_nodes"]:
                violations["layered_total"] += 1
            if n > report["source_reachable_states"]:
                violations["source_upper"] += 1
            if not report["congruence_ok"]:
                violations["congruence"] += 1
            if independent_residual_row_check(machine, horizon) != report["class_counts"]:
                violations["profile_row_mismatch"] += 1
            # Independent brute force: source has 3 states so N <= 3; test n<=2.
            bf = brute_force_min_stationary_states(machine, horizon, max_states=2)
            expected = bf["min_states"] if bf["min_states"] is not None else 3
            if expected != n:
                violations["brute_force"] += 1
            row = {
                "initial": list(initial),
                "class_counts": report["class_counts"],
                "q": q,
                "N": n,
                "free_bits": report["free_bits"],
                "stat_bits": report["stationary_bits"],
                "state_gap": report["state_gap"],
                "bit_gap": report["bit_gap"],
                "layered_nodes": report["layered_nonterminal_nodes"],
                "source_reach": report["source_reachable_states"],
            }
            rows.append(row)
            gap_key = (
                f"bit_gap={report['bit_gap']},state_gap={report['state_gap']},"
                f"q={q},N={n}"
            )
            if gap_key not in first_witnesses:
                first_witnesses[gap_key] = {
                    **row,
                    "machine": serialize_machine(machine),
                }
    return {
        "horizon": horizon,
        "machines": len(rows),
        "violations": violations,
        "distribution_q_N_bits": _summarize(rows),
        "max_bit_gap": max(row["bit_gap"] for row in rows),
        "max_state_gap": max(row["state_gap"] for row in rows),
        "first_witness_by_bit_gap": _first_by(rows, "bit_gap"),
        "first_witness_by_state_gap": _first_by(rows, "state_gap"),
        "first_witness_by_gap": first_witnesses,
    }


def scan_three_state_two_input_singleton(horizon: int = 2) -> dict[str, Any]:
    """Bounded exhaustive scan: 3-state 2-input 2-output machines, S0=(0,).

    Exact enumeration of all 46,656 tables at horizon 2.  No brute-force
    candidate check is run in this scan (independent brute force is done on
    explicit witnesses and on the exhaustive 2-state and 3-state 1-input scans).
    """
    inputs = (0, 1)
    outputs = (0, 1)
    rows = []
    violations = {
        "lower": 0,
        "upper": 0,
        "layered_total": 0,
        "source_upper": 0,
        "congruence": 0,
    }
    first_witnesses: dict[str, dict[str, Any]] = {}
    for transition, output in _all_candidate_machines(3, inputs, outputs):
        machine = MealyMachine(
            name="three-state-2in-singleton",
            states=(0, 1, 2),
            inputs=inputs,
            outputs=outputs,
            transition=transition,
            output=output,
            initial=(0,),
        )
        report = minimum_stationary_states(machine, horizon, certificate=False)
        q = report["max_classes"]
        n = report["min_stationary_states"]
        if n < q:
            violations["lower"] += 1
        if n > horizon * q:
            violations["upper"] += 1
        if n > report["layered_nonterminal_nodes"]:
            violations["layered_total"] += 1
        if n > report["source_reachable_states"]:
            violations["source_upper"] += 1
        if not report["congruence_ok"]:
            violations["congruence"] += 1
        row = {
            "initial": [0],
            "class_counts": report["class_counts"],
            "q": q,
            "N": n,
            "free_bits": report["free_bits"],
            "stat_bits": report["stationary_bits"],
            "state_gap": report["state_gap"],
            "bit_gap": report["bit_gap"],
            "layered_nodes": report["layered_nonterminal_nodes"],
            "source_reach": report["source_reachable_states"],
        }
        rows.append(row)
        gap_key = (
            f"bit_gap={report['bit_gap']},state_gap={report['state_gap']},"
            f"q={q},N={n}"
        )
        if gap_key not in first_witnesses:
            first_witnesses[gap_key] = {
                **row,
                "machine": serialize_machine(machine),
            }
    return {
        "horizon": horizon,
        "machines": len(rows),
        "violations": violations,
        "distribution_q_N_bits": _summarize(rows),
        "max_bit_gap": max(row["bit_gap"] for row in rows),
        "max_state_gap": max(row["state_gap"] for row in rows),
        "first_witness_by_gap": first_witnesses,
    }


def _summarize(rows: Sequence[Mapping[str, Any]]) -> dict[str, int]:
    summary: dict[str, int] = {}
    for row in rows:
        key = f"q={row['q']},N={row['N']},b_free={row['free_bits']},b_stat={row['stat_bits']}"
        summary[key] = summary.get(key, 0) + 1
    return dict(sorted(summary.items()))


def _first_by(rows: Sequence[Mapping[str, Any]], field: str) -> dict[str, Any]:
    best: dict[int, dict[str, Any]] = {}
    for row in rows:
        value = row[field]
        if value not in best:
            best[value] = dict(row)
    return {str(k): v for k, v in sorted(best.items())}


def independent_residual_row_check(machine: MealyMachine, horizon: int) -> list[int]:
    """Direct forward residual-row counts per layer (independent of backward profile)."""
    layers = reachable_layers(machine, horizon)
    counts = []
    for t in range(horizon + 1):
        remaining = horizon - t
        words = list(itertools.product(machine.inputs, repeat=remaining))
        rows = set()
        for s in layers[t]:
            row = []
            for word in words:
                state = s
                trace = []
                for a in word:
                    trace.append(machine.output[(state, a)])
                    state = machine.transition[(state, a)]
                row.append(tuple(trace))
            rows.add(tuple(row))
        counts.append(len(rows))
    return counts
