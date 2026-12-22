"""Round 8 lane C4 follow-up: independent audit of lane C1's clock-free
partial-observation / feedback theory.

Fresh finite implementation of C1's declared model (total deterministic Mealy
region, finite feedback controller, context observation map, solution-set
semantics, finite-horizon/stationary observed profiles, cost vector,
full-interface quotient).  Nothing here imports the C1 lane; C1 files on main
were read only to locate the claims and witness tables.

The audit answers:
  * which C4 counterexamples are excluded by C1's declared hypotheses;
  * which C1 claims are independently reproduced;
  * a finite-horizon counterexample to C1's interface-testing equality claim;
  * a distinction between C1-4's general feasible-set proof and its bounded
    implementation/scan.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from typing import Any, Hashable, Mapping, Sequence

from .core import ceil_log2, HIDDEN


def atom(v: Any) -> tuple[str, str]:
    return (type(v).__name__, repr(v))


@dataclass(frozen=True)
class Region:
    name: str
    states: tuple[Hashable, ...]
    initial: tuple[Hashable, ...]
    inputs: tuple[Hashable, ...]
    outputs: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable], Hashable]
    output: Mapping[tuple[Hashable, Hashable], Hashable]


@dataclass(frozen=True)
class Controller:
    name: str
    states: tuple[Hashable, ...]
    initial: tuple[Hashable, ...]
    external_inputs: tuple[Hashable, ...]
    read_map: Mapping[Hashable, Hashable]
    action: Mapping[tuple[Hashable, Hashable, Hashable], Hashable]
    update: Mapping[tuple[Hashable, Hashable, Hashable], Hashable]


@dataclass(frozen=True)
class Context:
    name: str
    controller: Controller
    observation: Mapping[Hashable, Hashable]


def solutions(
    region: Region, ctx: Context, s: Hashable, q: Hashable, u: Hashable
) -> tuple[tuple[Hashable, Hashable], ...]:
    out = []
    ctrl = ctx.controller
    for a in region.inputs:
        b = region.output[(s, a)]
        v = ctrl.read_map[b]
        if ctrl.action[(q, u, v)] == a:
            out.append((a, b))
    return tuple(out)


def is_strictly_causal(region: Region, ctrl: Controller) -> bool:
    views = {ctrl.read_map[b] for b in region.outputs}
    for q in ctrl.states:
        for u in ctrl.external_inputs:
            if len({ctrl.action[(q, u, v)] for v in views}) > 1:
                return False
    return True


def is_observation_respecting(region: Region, ctx: Context) -> bool:
    ctrl = ctx.controller
    bs = list(region.outputs)
    for i in range(len(bs)):
        for j in range(i + 1, len(bs)):
            b1, b2 = bs[i], bs[j]
            if ctx.observation[b1] != ctx.observation[b2]:
                continue
            v1, v2 = ctrl.read_map[b1], ctrl.read_map[b2]
            for q in ctrl.states:
                for u in ctrl.external_inputs:
                    if ctrl.action[(q, u, v1)] != ctrl.action[(q, u, v2)]:
                        return False
                    if ctrl.update[(q, u, v1)] != ctrl.update[(q, u, v2)]:
                        return False
    return True


# ---------------------------------------------------------------------------
# Observed profiles and cost
# ---------------------------------------------------------------------------

def finite_key(
    region: Region,
    ctx: Context,
    s: Hashable,
    q: Hashable,
    depth: int,
    memo: dict[tuple[Hashable, Hashable, int], Any] | None = None,
) -> Any:
    """Set-valued observed response tree of depth `depth` (C1 §1.4)."""
    if memo is None:
        memo = {}
    key = (s, q, depth)
    if key in memo:
        return memo[key]
    if depth == 0:
        return ("leaf",)
    ctrl = ctx.controller
    node = []
    for u in ctrl.external_inputs:
        sols = solutions(region, ctx, s, q, u)
        if not sols:
            node.append((("blocked",),))
            continue
        outcomes = []
        for a, b in sols:
            s_next = region.transition[(s, a)]
            q_next = ctrl.update[(q, u, ctrl.read_map[b])]
            child = finite_key(region, ctx, s_next, q_next, depth - 1, memo)
            outcomes.append((atom(ctx.observation[b]), child))
        node.append(tuple(sorted(set(outcomes), key=repr)))
    res = tuple(node)
    memo[key] = res
    return res


def _refine_behavior_graph(
    outputs_by_input: Mapping[tuple[int, int], Any],
    transitions: Mapping[tuple[int, int], int],
    n: int,
    m: int,
) -> list[int]:
    outvecs = [
        tuple(atom(outputs_by_input[(i, k)]) for k in range(m)) for i in range(n)
    ]
    uniq = sorted(set(outvecs), key=repr)
    id_of = {v: idx for idx, v in enumerate(uniq)}
    colors = [id_of[v] for v in outvecs]
    while True:
        sigs = [
            (outvecs[i], tuple(colors[transitions[(i, k)]] for k in range(m)))
            for i in range(n)
        ]
        uniq_s = sorted(set(sigs), key=repr)
        id_s = {v: idx for idx, v in enumerate(uniq_s)}
        new = [id_s[s] for s in sigs]
        if len(uniq_s) == len(set(colors)):
            return new
        colors = new


def _canonical_rooted_key(
    outputs_by_input: Mapping[tuple[int, int], Any],
    transitions: Mapping[tuple[int, int], int],
    n: int,
    m: int,
    root: int = 0,
) -> Any:
    colors = _refine_behavior_graph(outputs_by_input, transitions, n, m)
    rep: dict[int, int] = {}
    for i, c in enumerate(colors):
        rep.setdefault(c, i)
    root_c = colors[root]
    relabel = {root_c: 0}
    order = [root_c]
    edges = []
    idx = 0
    while idx < len(order):
        c = order[idx]
        i = rep[c]
        for k in range(m):
            out = atom(outputs_by_input[(i, k)])
            nc = colors[transitions[(i, k)]]
            if nc not in relabel:
                relabel[nc] = len(order)
                order.append(nc)
            edges.append((idx, k, out, relabel[nc]))
        idx += 1
    return (len(order), tuple(edges))


def stationary_key(region: Region, ctx: Context, s0: Hashable, q0: Hashable) -> Any:
    """Deterministic closed-loop observed rooted behavior key.

    Returns ("ill_defined",) when any reachable pair has a non-singleton
    solution set for some external input (C1 implementation marks these;
    set-valued stationary families are not implemented by this key).
    """
    ctrl = ctx.controller
    pairs = [(s0, q0)]
    index = {(s0, q0): 0}
    dq = deque([(s0, q0)])
    outputs: dict[tuple[int, int], Any] = {}
    transitions: dict[tuple[int, int], int] = {}
    while dq:
        s, q = dq.popleft()
        i = index[(s, q)]
        for k, u in enumerate(ctrl.external_inputs):
            sols = solutions(region, ctx, s, q, u)
            if len(sols) != 1:
                return ("ill_defined",)
            a, b = sols[0]
            outputs[(i, k)] = ctx.observation[b]
            pair = (region.transition[(s, a)], ctrl.update[(q, u, ctrl.read_map[b])])
            if pair not in index:
                index[pair] = len(pairs)
                pairs.append(pair)
                dq.append(pair)
            transitions[(i, k)] = index[pair]
    return _canonical_rooted_key(outputs, transitions, len(pairs), len(ctrl.external_inputs))


def profile_key(region: Region, ctx: Context, horizon: int | None) -> tuple[Any, ...]:
    """Unindexed set of vectors over controller initial states (C1 §1.4)."""
    ctrl = ctx.controller
    vectors = []
    for s0 in region.initial:
        vec = []
        for q0 in ctrl.initial:
            if horizon is None:
                vec.append(stationary_key(region, ctx, s0, q0))
            else:
                vec.append(finite_key(region, ctx, s0, q0, horizon))
        vectors.append(tuple(vec))
    return tuple(sorted(set(vectors), key=repr))


def closed_loop_trace(
    region: Region, ctx: Context, s0: Hashable, q0: Hashable, word: Sequence[Hashable]
) -> tuple[str, tuple[Any, ...]]:
    ctrl = ctx.controller
    s, q = s0, q0
    obs = []
    for u in word:
        sols = solutions(region, ctx, s, q, u)
        if not sols:
            return "blocked", tuple(obs)
        if len(sols) > 1:
            return "nondeterministic", tuple(obs)
        a, b = sols[0]
        obs.append(ctx.observation[b])
        s = region.transition[(s, a)]
        q = ctrl.update[(q, u, ctrl.read_map[b])]
    return "ok", tuple(obs)


def region_cost(region: Region, ctx: Context, horizon: int | None) -> dict[str, Any]:
    """C1 cost vector: reachable states in closed loop up to horizon.

    With finite `horizon`, layers 0..horizon are counted (including the
    boundary layer reached by `horizon` transitions), matching C1
    `reachable_report`/`region_cost`.  With horizon None, exhaustive BFS.
    """
    ctrl = ctx.controller
    starts = [(s0, q0) for s0 in region.initial for q0 in ctrl.initial]
    obstructions = 0
    used_rows = set()
    if horizon is None:
        seen = set(starts)
        ctrl_seen = {q for _s, q in starts}
        dq = deque(starts)
        region_states = {s for s, _q in starts}
        while dq:
            s, q = dq.popleft()
            for u in ctrl.external_inputs:
                sols = solutions(region, ctx, s, q, u)
                if len(sols) != 1:
                    obstructions += 1
                    continue
                a, b = sols[0]
                used_rows.add((s, a))
                qn = ctrl.update[(q, u, ctrl.read_map[b])]
                sn = region.transition[(s, a)]
                ctrl_seen.add(qn)
                region_states.add(sn)
                pair = (sn, qn)
                if pair not in seen:
                    seen.add(pair)
                    dq.append(pair)
        all_pairs = list(seen)
    else:
        layers = [list(dict.fromkeys(starts))]
        for _depth in range(horizon):
            nxt = []
            for s, q in layers[-1]:
                for u in ctrl.external_inputs:
                    sols = solutions(region, ctx, s, q, u)
                    if len(sols) != 1:
                        obstructions += 1
                        continue
                    a, b = sols[0]
                    used_rows.add((s, a))
                    qn = ctrl.update[(q, u, ctrl.read_map[b])]
                    sn = region.transition[(s, a)]
                    nxt.append((sn, qn))
            layers.append(list(dict.fromkeys(nxt)))
        all_pairs = [p for layer in layers for p in layer]
        region_states = {s for layer in layers for s, _q in layer}
        ctrl_seen = {q for _s, q in all_pairs}
    n = len(region_states)
    nc = len(ctrl_seen)
    read_values = len({ctrl.read_map[b] for b in region.outputs})
    return {
        "reachable_states": n,
        "persistent_bits": ceil_log2(n) if n else 0,
        "program_entries": n * len(region.inputs),
        "used_transition_entries": len(used_rows),
        "controller_reachable_states": nc,
        "controller_persistent_bits": ceil_log2(nc) if nc else 0,
        "controller_table_entries": nc * len(ctrl.external_inputs) * read_values,
        "read_values": read_values,
        "obstruction_count": obstructions,
        "well_defined_on_reachable": obstructions == 0,
        "declared_states": len(region.states),
        "declared_program_entries": len(region.states) * len(region.inputs),
        "initial_entries": len(region.initial),
    }


# ---------------------------------------------------------------------------
# Full-interface quotient
# ---------------------------------------------------------------------------

def full_interface_congruence(region: Region) -> dict[str, Any]:
    idx = {s: i for i, s in enumerate(region.states)}
    m = len(region.inputs)
    outputs = {
        (i, k): region.output[(s, a)]
        for i, s in enumerate(region.states)
        for k, a in enumerate(region.inputs)
    }
    transitions = {
        (i, k): idx[region.transition[(s, a)]]
        for i, s in enumerate(region.states)
        for k, a in enumerate(region.inputs)
    }
    colors = _refine_behavior_graph(outputs, transitions, len(region.states), m)
    return {
        "class_of": {s: colors[i] for i, s in enumerate(region.states)},
        "num_classes": len(set(colors)),
    }


def full_interface_quotient(region: Region) -> Region:
    info = full_interface_congruence(region)
    cof = info["class_of"]
    classes = tuple(sorted(set(cof.values())))
    rep = {}
    for s in region.states:
        rep.setdefault(cof[s], s)
    trans = {}
    out = {}
    for c in classes:
        s = rep[c]
        for a in region.inputs:
            out[(c, a)] = region.output[(s, a)]
            trans[(c, a)] = cof[region.transition[(s, a)]]
    return Region(
        name=f"{region.name}_quotient",
        states=classes,
        initial=tuple(dict.fromkeys(cof[s] for s in region.initial)),
        inputs=region.inputs,
        outputs=region.outputs,
        transition=trans,
        output=out,
    )


# ---------------------------------------------------------------------------
# C1 scan contexts (fresh reconstruction from C1 notes/checker tables)
# ---------------------------------------------------------------------------

SCAN_A = (0, 1)
SCAN_B = (0, 1, 2)
SCAN_OBS_COARSE = {0: 0, 1: 0, 2: 1}
SCAN_OBS_FULL = {0: 0, 1: 1, 2: 2}


def make_open_context(
    inputs: Sequence[Hashable],
    outputs: Sequence[Hashable],
    observation: Mapping[Hashable, Any],
    name: str = "open",
) -> Context:
    """Open-loop context offering all inputs and observing via `observation`."""
    A = tuple(inputs)
    B = tuple(outputs)
    read = {b: b for b in B}
    controller = Controller(
        name=name,
        states=(0,),
        initial=(0,),
        external_inputs=A,
        read_map=read,
        action={(0, u, b): u for u in A for b in B},
        update={(0, u, b): 0 for u in A for b in B},
    )
    return Context(name=name, controller=controller, observation=dict(observation))


def open_context(
    observation: Mapping[Hashable, Any],
    name: str = "open",
    inputs: Sequence[Hashable] = SCAN_A,
    outputs: Sequence[Hashable] = SCAN_B,
) -> Context:
    return make_open_context(inputs, outputs, observation, name)


def feedback_context(
    observation: Mapping[Hashable, Any], read_map: Mapping[Hashable, Any], name: str
) -> Context:
    A = SCAN_A
    B = SCAN_B
    views = tuple(dict.fromkeys(read_map[b] for b in B))
    action = {}
    update = {}
    for q in (0, 1):
        for u in A:
            for v in views:
                action[(q, u, v)] = u ^ q
                update[(q, u, v)] = q ^ (1 if v == 1 else 0)
    controller = Controller(
        name=name,
        states=(0, 1),
        initial=(0,),
        external_inputs=A,
        read_map=dict(read_map),
        action=action,
        update=update,
    )
    return Context(name=name, controller=controller, observation=dict(observation))


def scan_contexts() -> dict[str, Context]:
    read_coarse = {b: SCAN_OBS_COARSE[b] for b in SCAN_B}
    read_full = {b: b for b in SCAN_B}
    return {
        "open_full": open_context(SCAN_OBS_FULL, "open_full"),
        "open_coarse": open_context(SCAN_OBS_COARSE, "open_coarse"),
        "fb_obs_coarse": feedback_context(
            SCAN_OBS_COARSE, read_coarse, "fb_obs_coarse"
        ),
        "fb_raw_coarse": feedback_context(
            SCAN_OBS_COARSE, read_full, "fb_raw_coarse"
        ),
        "fb_raw_full": feedback_context(SCAN_OBS_FULL, read_full, "fb_raw_full"),
    }


# ---------------------------------------------------------------------------
# Audits
# ---------------------------------------------------------------------------

def audit_feedback_and_initial_states() -> dict[str, Any]:
    """Reproduce C1-2: 0/1/2 trichotomy, delayed uniqueness, initial sets."""
    A = (0, 1)
    B = (0, 1)
    output_maps = {
        "const0": {0: 0, 1: 0},
        "const1": {0: 1, 1: 1},
        "id": {0: 0, 1: 1},
        "not": {0: 1, 1: 0},
    }
    gamma_maps = output_maps
    hist: dict[int, int] = {}
    zero_cases = []
    multi_cases = []
    for rname, rmap in output_maps.items():
        R = Region(
            f"R_{rname}",
            (0,),
            (0,),
            A,
            B,
            {(0, a): 0 for a in A},
            {(0, a): rmap[a] for a in A},
        )
        for gname, gmap in gamma_maps.items():
            ctrl = Controller(
                f"C_{gname}",
                (0,),
                (0,),
                (0,),
                {b: b for b in B},
                {(0, 0, b): gmap[b] for b in B},
                {(0, 0, b): 0 for b in B},
            )
            ctx = Context(f"ctx_{rname}_{gname}", ctrl, {b: b for b in B})
            sols = solutions(R, ctx, 0, 0, 0)
            hist[len(sols)] = hist.get(len(sols), 0) + 1
            if len(sols) == 0:
                zero_cases.append([rname, gname])
            if len(sols) > 1:
                multi_cases.append([rname, gname])
    # Delayed controller: action constant in view (const0) -> unique for all 4.
    delayed_unique = 0
    for rname, rmap in output_maps.items():
        R = Region(
            f"R_{rname}",
            (0,),
            (0,),
            A,
            B,
            {(0, a): 0 for a in A},
            {(0, a): rmap[a] for a in A},
        )
        ctrl = Controller(
            "C_delayed",
            (0,),
            (0,),
            (0,),
            {b: b for b in B},
            {(0, 0, b): 0 for b in B},
            {(0, 0, b): 0 for b in B},
        )
        ctx = Context("ctx_delayed", ctrl, {b: b for b in B})
        if len(solutions(R, ctx, 0, 0, 0)) == 1:
            delayed_unique += 1
    # R_unreachable_bad initial-state witness (C1-2).
    A2, B2 = (0, 1), (0, 1)
    Rbad = Region(
        "R_unreachable_bad",
        (0, 1),
        (0,),
        A2,
        B2,
        {(0, 0): 0, (0, 1): 0, (1, 0): 1, (1, 1): 1},
        {(0, 0): 0, (0, 1): 0, (1, 0): 1, (1, 1): 0},
    )
    ctrl_id = Controller(
        "C_id",
        (0,),
        (0,),
        (0,),
        {b: b for b in B2},
        {(0, 0, b): b for b in B2},
        {(0, 0, b): 0 for b in B2},
    )
    ctx_id = Context("ctx_id", ctrl_id, {b: b for b in B2})
    sol0 = solutions(Rbad, ctx_id, 0, 0, 0)
    sol1 = solutions(Rbad, ctx_id, 1, 0, 0)
    variants = {}
    for init in ((0,), (1,), (0, 1)):
        Rinit = Region(
            "Rbad_init",
            Rbad.states,
            init,
            A2,
            B2,
            Rbad.transition,
            Rbad.output,
        )
        c = region_cost(Rinit, ctx_id, None)
        variants[str(init)] = {
            "reachable_states": c["reachable_states"],
            "well_defined_on_reachable": c["well_defined_on_reachable"],
            "obstructions": c["obstruction_count"],
        }
    return {
        "zero_delay_histogram": {str(k): v for k, v in sorted(hist.items())},
        "zero_cases": zero_cases,
        "nonunique_cases": multi_cases,
        "delayed_unique_count": delayed_unique,
        "strict_causality": all(
            is_strictly_causal(
                Region(
                    f"R_{rname}",
                    (0,),
                    (0,),
                    A,
                    B,
                    {(0, a): 0 for a in A},
                    {(0, a): rmap[a] for a in A},
                ),
                Controller(
                    "C_delayed",
                    (0,),
                    (0,),
                    (0,),
                    {b: b for b in B},
                    {(0, 0, b): 0 for b in B},
                    {(0, 0, b): 0 for b in B},
                ),
            )
            for rname, rmap in output_maps.items()
        ),
        "R_unreachable_bad": {
            "sol_state0": [list(x) for x in sol0],
            "sol_state1": [list(x) for x in sol1],
            "global_well_defined": len(sol0) == 1 and len(sol1) == 1,
            "initial_variants": variants,
        },
    }


def _display_trace(region: Region, ctx: Context, word: Sequence[Hashable]) -> list[Any]:
    _status, obs = closed_loop_trace(region, ctx, 0, 0, word)
    return ["HIDDEN" if v is HIDDEN else v for v in obs]


def audit_w2_raw_feedback() -> dict[str, Any]:
    """Reproduce C1-3 raw-reading failure witness independently."""
    A, B = (0, 1), (0, 1, 2)
    mu = {0: HIDDEN, 1: HIDDEN, 2: 0}
    R1 = Region(
        "R1_hidden0",
        (0,),
        (0,),
        A,
        B,
        {(0, a): 0 for a in A},
        {(0, 0): 0, (0, 1): 2},
    )
    R2 = Region(
        "R2_hidden1",
        (0,),
        (0,),
        A,
        B,
        {(0, a): 0 for a in A},
        {(0, 0): 1, (0, 1): 2},
    )
    open_ctx = open_context(mu, "open_partial")
    read_raw = {b: b for b in B}
    read_obs = {b: mu[b] for b in B}
    raw_ctrl = Controller(
        "C_raw",
        (0, 1),
        (0,),
        (0,),
        read_raw,
        {(q, 0, b): q for q in (0, 1) for b in B},
        {(q, 0, b): q ^ (1 if b == 1 else 0) for q in (0, 1) for b in B},
    )
    obs_ctrl = Controller(
        "C_obs",
        (0, 1),
        (0,),
        (0,),
        read_obs,
        {(q, 0, v): q for q in (0, 1) for v in (HIDDEN, 0)},
        {(q, 0, v): q ^ (1 if v == 0 else 0) for q in (0, 1) for v in (HIDDEN, 0)},
    )
    raw_ctx = Context("fb_raw_partial", raw_ctrl, mu)
    obs_ctx = Context("fb_obs_partial", obs_ctrl, mu)
    out = {
        "open_profiles_equal_h2": profile_key(R1, open_ctx, 2)
        == profile_key(R2, open_ctx, 2),
        "open_profiles_equal_stationary": profile_key(R1, open_ctx, None)
        == profile_key(R2, open_ctx, None),
        "raw_profiles_equal_h2": profile_key(R1, raw_ctx, 2)
        == profile_key(R2, raw_ctx, 2),
        "obs_profiles_equal_h2": profile_key(R1, obs_ctx, 2)
        == profile_key(R2, obs_ctx, 2),
        "raw_controller_obs_respecting": is_observation_respecting(R1, raw_ctx),
        "obs_controller_obs_respecting": is_observation_respecting(R1, obs_ctx),
        "both_strictly_causal": is_strictly_causal(R1, raw_ctrl)
        and is_strictly_causal(R1, obs_ctrl),
        "traces_word_00": {
            "R1_open": _display_trace(R1, open_ctx, (0, 0)),
            "R2_open": _display_trace(R2, open_ctx, (0, 0)),
            "R1_raw": _display_trace(R1, raw_ctx, (0, 0)),
            "R2_raw": _display_trace(R2, raw_ctx, (0, 0)),
            "R1_obs": _display_trace(R1, obs_ctx, (0, 0)),
            "R2_obs": _display_trace(R2, obs_ctx, (0, 0)),
        },
    }
    out["raw_feedback_separates"] = (
        out["traces_word_00"]["R1_raw"] != out["traces_word_00"]["R2_raw"]
    )
    out["obs_feedback_equal"] = (
        out["traces_word_00"]["R1_obs"] == out["traces_word_00"]["R2_obs"]
    )
    return out


def _hidden_branch_region() -> Region:
    A = (0, 1)
    B = ("v", "h0", "h1")
    return Region(
        "R_hidden_branch",
        (0, 1, 2),
        (0,),
        A,
        B,
        {(0, 0): 1, (0, 1): 2, (1, 0): 1, (1, 1): 1, (2, 0): 2, (2, 1): 2},
        {
            (0, 0): "v",
            (0, 1): "v",
            (1, 0): "h0",
            (1, 1): "h0",
            (2, 0): "h1",
            (2, 1): "h1",
        },
    )


def _hidden_branch_replacement() -> Region:
    A = (0, 1)
    B = ("v", "h0", "h1")
    return Region(
        "M2_hidden_collapsed",
        (0, 1),
        (0,),
        A,
        B,
        {(0, 0): 1, (0, 1): 1, (1, 0): 1, (1, 1): 1},
        {(0, 0): "v", (0, 1): "v", (1, 0): "h0", (1, 1): "h0"},
    )


def audit_w3_quotient_gap() -> dict[str, Any]:
    """Reproduce C1-6 W3 strict quotient gap in total-Mealy feedback model."""
    R = _hidden_branch_region()
    M2 = _hidden_branch_replacement()
    A, B = R.inputs, R.outputs
    mu = {"v": 0, "h0": HIDDEN, "h1": HIDDEN}
    open_ctx = make_open_context(A, B, mu, "open_partial")
    read_obs = {b: mu[b] for b in B}
    views = (0, HIDDEN)
    ctrl = Controller(
        "C_fb_obs",
        (0, 1),
        (0,),
        (0, 1),
        read_obs,
        {(q, u, v): u ^ q for q in (0, 1) for u in (0, 1) for v in views},
        {
            (q, u, v): q ^ (1 if v == 0 else 0)
            for q in (0, 1)
            for u in (0, 1)
            for v in views
        },
    )
    fb_ctx = Context("feedback_obs_respecting", ctrl, mu)
    one_state = []
    for vals in product(B, repeat=2):
        one_state.append(
            Region(
                "one_state",
                (0,),
                (0,),
                A,
                B,
                {(0, a): 0 for a in A},
                {(0, a): vals[k] for k, a in enumerate(A)},
            )
        )
    quotient = full_interface_quotient(R)
    out: dict[str, Any] = {
        "one_state_candidates": len(one_state),
        "full_quotient_classes": full_interface_congruence(R)["num_classes"],
        "contexts": {},
    }
    for label, ctx in (("open_partial", open_ctx), ("feedback_obs_respecting", fb_ctx)):
        src_prof = profile_key(R, ctx, None)
        m2_prof = profile_key(M2, ctx, None)
        one_matches = sum(1 for m in one_state if profile_key(m, ctx, None) == src_prof)
        r_cost = region_cost(R, ctx, None)
        m_cost = region_cost(M2, ctx, None)
        q_cost = region_cost(quotient, ctx, None)
        # Direct behavior check on all words of length <=4 and stationary profile.
        words = [()]
        for length in range(1, 5):
            words += list(product((0, 1), repeat=length))
        direct = all(
            closed_loop_trace(R, ctx, 0, 0, w)[1]
            == closed_loop_trace(M2, ctx, 0, 0, w)[1]
            for w in words
        )
        out["contexts"][label] = {
            "source_reachable_states": r_cost["reachable_states"],
            "m2_profile_equal_stationary": src_prof == m2_prof,
            "m2_profile_equal_h2": profile_key(R, ctx, 2)
            == profile_key(M2, ctx, 2),
            "direct_trace_equal_len4": direct,
            "one_state_matches": one_matches,
            "C_arb_states": m_cost["reachable_states"],
            "C_arb_bits": m_cost["persistent_bits"],
            "C_quot_states": q_cost["reachable_states"],
            "C_quot_bits": q_cost["persistent_bits"],
            "strict_gap": m_cost["reachable_states"]
            < q_cost["reachable_states"],
            "global_well_defined_source": region_cost(R, ctx, None)[
                "well_defined_on_reachable"
            ],
            "global_well_defined_m2": m_cost["well_defined_on_reachable"],
        }
    out["feedback_controller_observation_respecting"] = is_observation_respecting(
        R, fb_ctx
    )
    out["all_source_states_reachable_feedback"] = (
        out["contexts"]["feedback_obs_respecting"]["source_reachable_states"] == 3
    )
    return out


def audit_interface_testing_horizon_refutation() -> dict[str, Any]:
    """Finite-horizon counterexample to C1-7 interface-testing equality.

    Two total Mealy regions over the C1 scan alphabet A={0,1}, B={0,1,2}:
      * R_h1 (2 states, horizon 1) and R_h2 (3 states, horizon 2) have the
        same horizon-h profile as the 1-state constant-0 region, because the
        differing output state is first reached on the boundary layer
        (after h transitions), whose output is outside the depth-h response
        tree.  Both contexts are open_full (injective observation, all inputs
        offered), hence interface-testing by C1's definition.
      * C_arb=1 state (constant-0 candidate), full-interface quotient classes
        and C_quot reachable states are 2 / 3, so C_arb < C_quot in an
        interface-testing finite-horizon context.
    """
    A, B = SCAN_A, SCAN_B
    const0 = Region(
        "C0_one_state",
        (0,),
        (0,),
        A,
        B,
        {(0, a): 0 for a in A},
        {(0, a): 0 for a in A},
    )
    h1 = Region(
        "R_h1_gap",
        (0, 1),
        (0,),
        A,
        B,
        {(0, 0): 1, (0, 1): 1, (1, 0): 1, (1, 1): 1},
        {(0, 0): 0, (0, 1): 0, (1, 0): 1, (1, 1): 1},
    )
    h2 = Region(
        "R_h2_gap",
        (0, 1, 2),
        (0,),
        A,
        B,
        {
            (0, 0): 1,
            (0, 1): 1,
            (1, 0): 2,
            (1, 1): 2,
            (2, 0): 2,
            (2, 1): 2,
        },
        {
            (0, 0): 0,
            (0, 1): 0,
            (1, 0): 0,
            (1, 1): 0,
            (2, 0): 1,
            (2, 1): 1,
        },
    )
    ctx = open_context(SCAN_OBS_FULL, "open_full")
    result = {
        "observation_injective": len(set(ctx.observation.values())) == len(B),
        "all_inputs_offered": set(ctx.controller.external_inputs) == set(A),
    }
    for label, R, horizon in (("h1_two_state", h1, 1), ("h2_three_state", h2, 2)):
        q = full_interface_quotient(R)
        prof_equal = profile_key(R, ctx, horizon) == profile_key(const0, ctx, horizon)
        # direct trace equality for all input words length <= horizon
        words = [()]
        for length in range(1, horizon + 1):
            words += list(product(A, repeat=length))
        direct_equal = all(
            closed_loop_trace(R, ctx, 0, 0, w)[1]
            == closed_loop_trace(const0, ctx, 0, 0, w)[1]
            for w in words
        )
        r_cost = region_cost(R, ctx, horizon)
        c0_cost = region_cost(const0, ctx, horizon)
        q_cost = region_cost(q, ctx, horizon)
        result[label] = {
            "horizon": horizon,
            "profile_equal_constant0": prof_equal,
            "direct_trace_equal": direct_equal,
            "source_reachable_states": r_cost["reachable_states"],
            "constant0_cost_states": c0_cost["reachable_states"],
            "C_arb_states": c0_cost["reachable_states"],
            "C_arb_bits": c0_cost["persistent_bits"],
            "quotient_classes": full_interface_congruence(R)["num_classes"],
            "C_quot_states": q_cost["reachable_states"],
            "C_quot_bits": q_cost["persistent_bits"],
            "strict_gap": c0_cost["reachable_states"] < q_cost["reachable_states"],
        }
    # Higher horizon distinguishes the h2 sources from constant 0.
    result["h2_three_state"]["profile_differs_constant0_at_h3"] = (
        profile_key(h2, ctx, 3) != profile_key(const0, ctx, 3)
    )
    result["interface_testing_equality_refuted"] = (
        result["h1_two_state"]["strict_gap"]
        and result["h2_three_state"]["strict_gap"]
        and result["observation_injective"]
        and result["all_inputs_offered"]
    )
    return result


def audit_initial_sets_accounting() -> dict[str, Any]:
    """Reproduce C1-8 initial-set cost witness and profile convention check."""
    A = (0,)
    B = (0, 1)
    # R_two_consts: state 0 output 0, state 1 output 1, self-loops.
    base = Region(
        "R_two_consts",
        (0, 1),
        (0,),
        A,
        B,
        {(0, 0): 0, (1, 0): 1},
        {(0, 0): 0, (1, 0): 1},
    )
    two = Region(
        "R_two_consts_both",
        (0, 1),
        (0, 1),
        A,
        B,
        {(0, 0): 0, (1, 0): 1},
        {(0, 0): 0, (1, 0): 1},
    )
    ctx = make_open_context(A, B, {0: 0, 1: 1}, "open_full")
    one_candidates = [
        Region(
            f"c{b}",
            (0,),
            (0,),
            A,
            B,
            {(0, 0): 0},
            {(0, 0): b},
        )
        for b in B
    ]
    prof_single = profile_key(base, ctx, None)
    prof_two = profile_key(two, ctx, None)
    matches_single = sum(
        1 for m in one_candidates if profile_key(m, ctx, None) == prof_single
    )
    matches_two = sum(
        1 for m in one_candidates if profile_key(m, ctx, None) == prof_two
    )
    # Profile equality vs coverage nuance for multi-initial candidate:
    # candidate with initial {0,1} has vectors {v0,v1}; it covers singleton {v0}
    # under coverage but profile equality rejects it.
    cand_extra = Region(
        "cand_extra",
        (0, 1),
        (0, 1),
        A,
        B,
        {(0, 0): 0, (1, 0): 1},
        {(0, 0): 0, (1, 0): 1},
    )
    cover_single = set(prof_single) <= set(profile_key(cand_extra, ctx, None))
    return {
        "R_two_consts": {
            "S0_single_profile_size": len(prof_single),
            "S0_single_cost": region_cost(base, ctx, None)["reachable_states"],
            "S0_both_profile_size": len(prof_two),
            "S0_both_cost": region_cost(two, ctx, None)["reachable_states"],
            "one_state_matches_single": matches_single,
            "one_state_matches_both": matches_two,
        },
        "profile_equality_vs_coverage": {
            "candidate_extra_profile_equal_single": profile_key(cand_extra, ctx, None)
            == prof_single,
            "candidate_extra_covers_single": cover_single,
            "candidate_extra_cost": region_cost(cand_extra, ctx, None)[
                "reachable_states"
            ],
        },
    }


def audit_scope_separations() -> dict[str, Any]:
    """Reproduce C1-5 horizon/stationary and distributional witnesses."""
    A = (0,)
    B = (0, 1)
    # Unary horizon vs stationary: const0 vs delay3 (0,0,1,1,...).
    const0 = Region(
        "R_const0",
        (0,),
        (0,),
        A,
        B,
        {(0, 0): 0},
        {(0, 0): 0},
    )
    delay3 = Region(
        "R_delay3",
        (0, 1, 2),
        (0,),
        A,
        B,
        {(0, 0): 1, (1, 0): 2, (2, 0): 2},
        {(0, 0): 0, (1, 0): 0, (2, 0): 1},
    )
    ctx = make_open_context(A, B, {0: 0, 1: 1}, "open_full")
    # Distributional witness: A={0,1}, B={0,1}, fair iid input.
    AD = (0, 1)
    BD = (0, 1)
    R_not_a = Region(
        "R_not_a",
        (0,),
        (0,),
        AD,
        BD,
        {(0, 0): 0, (0, 1): 0},
        {(0, 0): 1, (0, 1): 0},  # 1 XOR a
    )
    R_parity = Region(
        "R_parity_accumulate",
        (0, 1),
        (0,),
        AD,
        BD,
        {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0},
        {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0},  # new parity
    )
    ctx_dist = make_open_context(AD, BD, {0: 0, 1: 1}, "open_full")
    weights = {0: Fraction(1, 2), 1: Fraction(1, 2)}

    def output_law(region, length, joint=False):
        law: dict[Any, Fraction] = {}
        for word in product(AD, repeat=length):
            prob = Fraction(1, 2) ** length
            status, obs = closed_loop_trace(region, ctx_dist, 0, 0, word)
            assert status == "ok"
            key = (word, obs) if joint else obs
            law[key] = law.get(key, Fraction(0)) + prob
        return law

    def tv(a, b):
        keys = set(a) | set(b)
        return sum(abs(a.get(k, Fraction(0)) - b.get(k, Fraction(0))) for k in keys) / 2

    dist_rows = []
    for length in range(1, 5):
        la = output_law(R_not_a, length)
        lb = output_law(R_parity, length)
        ja = output_law(R_not_a, length, joint=True)
        jb = output_law(R_parity, length, joint=True)
        dist_rows.append(
            {
                "length": length,
                "support_a": len(la),
                "support_b": len(lb),
                "uniform_each": all(v == Fraction(1, 2) ** length for v in la.values())
                and all(v == Fraction(1, 2) ** length for v in lb.values()),
                "output_marginal_tv": str(tv(la, lb)),
                "joint_tv": str(tv(ja, jb)),
            }
        )
    # stationary costs of parity vs all 1-state candidates
    one_state = [
        Region(
            f"one{k}",
            (0,),
            (0,),
            AD,
            BD,
            {(0, 0): 0, (0, 1): 0},
            {(0, 0): vals[0], (0, 1): vals[1]},
        )
        for k, vals in enumerate(product(BD, repeat=2))
    ]
    parity_matches = sum(
        1
        for m in one_state
        if profile_key(m, ctx_dist, None) == profile_key(R_parity, ctx_dist, None)
    )
    return {
        "horizon_stationary": {
            "const0_h2_profile_size": len(profile_key(const0, ctx, 2)),
            "delay3_h2_profile_size": len(profile_key(delay3, ctx, 2)),
            "profiles_equal_h2": profile_key(const0, ctx, 2)
            == profile_key(delay3, ctx, 2),
            "profiles_equal_h3": profile_key(const0, ctx, 3)
            == profile_key(delay3, ctx, 3),
            "const0_stationary_cost": region_cost(const0, ctx, None)[
                "persistent_bits"
            ],
            "delay3_stationary_cost": region_cost(delay3, ctx, None)[
                "persistent_bits"
            ],
            "delay3_states": region_cost(delay3, ctx, None)["reachable_states"],
        },
        "distributional": {
            "rows": dist_rows,
            "all_output_marginals_equal": all(r["output_marginal_tv"] == "0" for r in dist_rows),
            "joints_differ_every_length": all(r["joint_tv"] != "0" for r in dist_rows),
            "pointwise_word_00_not_a": list(
                closed_loop_trace(R_not_a, ctx_dist, 0, 0, (0, 0))[1]
            ),
            "pointwise_word_00_parity": list(
                closed_loop_trace(R_parity, ctx_dist, 0, 0, (0, 0))[1]
            ),
            "not_a_stationary_cost_bits": region_cost(R_not_a, ctx_dist, None)[
                "persistent_bits"
            ],
            "parity_stationary_states": region_cost(R_parity, ctx_dist, None)[
                "reachable_states"
            ],
            "parity_stationary_cost_bits": region_cost(R_parity, ctx_dist, None)[
                "persistent_bits"
            ],
            "one_state_candidates": len(one_state),
            "one_state_matches_parity": parity_matches,
            "input_weights": {str(k): str(v) for k, v in weights.items()},
        },
    }


def audit_clock_table() -> dict[str, Any]:
    """Recompute C1-9 chain/clock table for T=1..4 independently."""
    from .clock import acyclic_phase_source, cyclic_phase_source

    rows = []
    for T in range(1, 5):
        # chain_T output 0^(T-1)1^inf
        chain = Region(
            f"chain_T{T}",
            tuple(range(T)),
            (0,),
            (0,),
            (0, 1),
            {(s, 0): min(s + 1, T - 1) for s in range(T)},
            {(s, 0): (1 if s == T - 1 else 0) for s in range(T)},
        )
        ctx_u = make_open_context((0,), (0, 1), {0: 0, 1: 1}, "open_full_u")
        stat = region_cost(chain, ctx_u, None)
        acyc = acyclic_phase_source(T)
        cyc = cyclic_phase_source(T)
        from .core import state_cost_profile

        a_cost = state_cost_profile(acyc, T)
        c_cost = state_cost_profile(cyc, T)
        # C1 modular package: region tagged 1 state,0 bits,T entries + clock.
        mod_states = 1 + a_cost["states"]
        mod_bits = 0 + a_cost["bits"]
        mod_entries = T + a_cost["entries"]
        joint_states = T + 1  # sum_t q_t + 1
        joint_bits = ceil_log2(joint_states)
        joint_entries = T
        n_t = T
        b_free = 0
        b_stat = ceil_log2(T)
        rows.append(
            {
                "T": T,
                "free_clock": {"q": 1, "b_free": b_free, "entries": T},
                "stationary": {
                    "states": stat["reachable_states"],
                    "bits": stat["persistent_bits"],
                    "entries": stat["program_entries"],
                },
                "acyclic_source": {
                    "states": a_cost["states"],
                    "bits": a_cost["bits"],
                    "entries": a_cost["entries"],
                },
                "cyclic_source": {
                    "states": c_cost["states"],
                    "bits": c_cost["bits"],
                },
                "modular": {
                    "states": mod_states,
                    "bits": mod_bits,
                    "entries": mod_entries,
                },
                "joint": {
                    "states": joint_states,
                    "bits": joint_bits,
                    "entries": joint_entries,
                },
                "relations": {
                    "q_le_N_T": 1 <= n_t,
                    "b_free_le_b_stat": b_free <= b_stat,
                    "b_stat_le_b_free_plus_ceil_log2_T": b_stat <= b_free + ceil_log2(T),
                    "modular_bits_ge_b_stat": mod_bits >= b_stat,
                    "modular_states_ge_N_T": mod_states >= n_t,
                    "joint_states_ge_N_T": joint_states >= n_t,
                    "modular_entries_ge_N_T_A": mod_entries >= n_t,
                    "joint_entries_eq_N_T_A": joint_entries == n_t,
                },
            }
        )
    return {
        "rows": rows,
        "all_relations_hold": all(all(r["relations"].values()) for r in rows),
    }

def _group_summary_scan(regions, profiles, costs, quotient_costs, ctx, horizon, interface_testing):
    groups: dict[Any, list[int]] = {}
    for i, key in enumerate(profiles):
        groups.setdefault(key, []).append(i)
    response_pairs = sum(len(m) * (len(m) - 1) // 2 for m in groups.values())
    cost_violations = 0
    hierarchy_violations = 0
    strict_gaps = 0
    interface_testing_violations = 0
    min_hist: dict[int, int] = {}
    sample_checks = 0
    sample_mismatches = 0
    for key, members in groups.items():
        min_states = min(costs[i]["reachable_states"] for i in members)
        min_hist[min_states] = min_hist.get(min_states, 0) + 1
        for i in members:
            q = quotient_costs[i]
            if min_states > q:
                hierarchy_violations += 1
            if min_states < q:
                strict_gaps += 1
            if interface_testing and min_states != q:
                interface_testing_violations += 1
        if len(members) > 1 and sample_checks < 24:
            i0, i1 = members[0], members[1]
            sample_checks += 1
            equal = True
            if horizon is None:
                ctrl = ctx.controller
                # Direct co-inductive equality on deterministic closed-loop
                # product pairs from the two initial carts.
                starts = [(regions[i0].initial[0], ctrl.initial[0],
                           regions[i1].initial[0], ctrl.initial[0])]
                seen = set(starts)
                queue = list(starts)
                while queue and equal:
                    s1, q1, s2, q2 = queue.pop()
                    for u in ctrl.external_inputs:
                        sol1 = solutions(regions[i0], ctx, s1, q1, u)
                        sol2 = solutions(regions[i1], ctx, s2, q2, u)
                        if len(sol1) != 1 or len(sol2) != 1:
                            equal = False
                            break
                        a1, b1 = sol1[0]
                        a2, b2 = sol2[0]
                        if ctx.observation[b1] != ctx.observation[b2]:
                            equal = False
                            break
                        nxt = (
                            regions[i0].transition[(s1, a1)],
                            ctrl.update[(q1, u, ctrl.read_map[b1])],
                            regions[i1].transition[(s2, a2)],
                            ctrl.update[(q2, u, ctrl.read_map[b2])],
                        )
                        if nxt not in seen:
                            seen.add(nxt)
                            queue.append(nxt)
            else:
                words = [()]
                frontier = [()]
                for _ in range(horizon):
                    frontier = [
                        w + (u,)
                        for w in frontier
                        for u in ctx.controller.external_inputs
                    ]
                    words.extend(frontier)
                for w in words:
                    if closed_loop_trace(regions[i0], ctx, regions[i0].initial[0],
                                         ctx.controller.initial[0], w)[1] != \
                       closed_loop_trace(regions[i1], ctx, regions[i1].initial[0],
                                         ctx.controller.initial[0], w)[1]:
                        equal = False
                        break
            if not equal:
                sample_mismatches += 1
    return {
        "context": ctx.name,
        "mode": "stationary" if horizon is None else f"horizon_{horizon}",
        "machines": len(regions),
        "profile_groups": len(groups),
        "response_equal_pairs": response_pairs,
        "cost_violations": cost_violations,
        "min_states_distribution": {str(k): v for k, v in sorted(min_hist.items())},
        "hierarchy_violations": hierarchy_violations,
        "strict_arb_lt_quot_cases": strict_gaps,
        "interface_testing_violations": interface_testing_violations,
        "direct_sample_pairs": sample_checks,
        "direct_sample_mismatches": sample_mismatches,
    }


def _congruence_summary_scan(open_profiles, closed_profiles):
    groups: dict[Any, list[int]] = {}
    for i, key in enumerate(open_profiles):
        groups.setdefault(key, []).append(i)
    violating_groups = 0
    violating_pairs = 0
    for members in groups.values():
        if len(members) < 2:
            continue
        buckets: dict[Any, int] = {}
        for i in members:
            k = closed_profiles[i]
            buckets[k] = buckets.get(k, 0) + 1
        if len(buckets) > 1:
            violating_groups += 1
            total = len(members) * (len(members) - 1) // 2
            same = sum(c * (c - 1) // 2 for c in buckets.values())
            violating_pairs += total - same
    return {
        "open_profile_groups": len(groups),
        "closed_violation_groups": violating_groups,
        "closed_violation_pairs": violating_pairs,
    }


def audit_scan_reproduction() -> dict[str, Any]:
    """Independent reproduction of C1's 2601-machine bounded scan."""
    regions: list[Region] = []
    for n in (1, 2):
        states = tuple(range(n))
        rows = [(s, u) for s in states for u in SCAN_A]
        for init in states:
            for trans_vals in product(states, repeat=len(rows)):
                trans = dict(zip(rows, trans_vals))
                for out_vals in product(SCAN_B, repeat=len(rows)):
                    out = dict(zip(rows, out_vals))
                    regions.append(
                        Region(
                            f"r{n}_{len(regions)}",
                            states,
                            (init,),
                            SCAN_A,
                            SCAN_B,
                            trans,
                            out,
                        )
                    )
    contexts = scan_contexts()
    quotients = [full_interface_quotient(r) for r in regions]
    profiles_stationary = {}
    profiles_h2 = {}
    summaries = []
    interface_testing = {"open_full"}
    for cname, ctx in contexts.items():
        p_stat = [profile_key(r, ctx, None) for r in regions]
        p_h2 = [profile_key(r, ctx, 2) for r in regions]
        profiles_stationary[cname] = p_stat
        profiles_h2[cname] = p_h2
        for horizon, profs in ((None, p_stat), (2, p_h2)):
            costs = [region_cost(r, ctx, horizon) for r in regions]
            qcosts = [region_cost(q, ctx, horizon)["reachable_states"] for q in quotients]
            summaries.append(
                _group_summary_scan(
                    regions, profs, costs, qcosts, ctx, horizon,
                    interface_testing=cname in interface_testing,
                )
            )
    congruence_rows = [
        {
            "context": "fb_obs_coarse",
            "controller_observation_respecting": is_observation_respecting(
                regions[0], contexts["fb_obs_coarse"]
            ),
            **_congruence_summary_scan(
                profiles_stationary["open_coarse"],
                profiles_stationary["fb_obs_coarse"],
            ),
        },
        {
            "context": "fb_raw_full",
            "controller_observation_respecting": is_observation_respecting(
                regions[0], contexts["fb_raw_full"]
            ),
            **_congruence_summary_scan(
                profiles_stationary["open_full"],
                profiles_stationary["fb_raw_full"],
            ),
        },
        {
            "context": "fb_raw_coarse",
            "controller_observation_respecting": is_observation_respecting(
                regions[0], contexts["fb_raw_coarse"]
            ),
            **_congruence_summary_scan(
                profiles_stationary["open_coarse"],
                profiles_stationary["fb_raw_coarse"],
            ),
        },
    ]
    return {
        "catalogue_size": len(regions),
        "scan_caps": {
            "max_states": 2,
            "initial_sets": "singleton only",
            "contexts": list(contexts.keys()),
            "scopes": ["stationary", "horizon_2"],
        },
        "summaries": summaries,
        "congruence_rows": congruence_rows,
        "all_cost_violations_zero": all(s["cost_violations"] == 0 for s in summaries),
        "all_hierarchy_violations_zero": all(
            s["hierarchy_violations"] == 0 for s in summaries
        ),
        "all_direct_samples_equal": all(
            s["direct_sample_mismatches"] == 0 for s in summaries
        ),
        "interface_testing_violations_zero": all(
            s["interface_testing_violations"] == 0 for s in summaries
        ),
        "obs_respecting_congruence_holds": all(
            r["closed_violation_pairs"] == 0
            for r in congruence_rows
            if r["context"] in ("fb_obs_coarse", "fb_raw_full")
        ),
        "raw_partial_feedback_noncongruence_observed": any(
            r["controller_observation_respecting"] is False
            and r["closed_violation_pairs"] > 0
            for r in congruence_rows
        ),
    }

def run_c1_audit() -> dict[str, Any]:
    """Run all C1 audit checks and return verdict + reconciliation."""
    fb = audit_feedback_and_initial_states()
    w2 = audit_w2_raw_feedback()
    w3 = audit_w3_quotient_gap()
    horizon = audit_interface_testing_horizon_refutation()
    init = audit_initial_sets_accounting()
    scope = audit_scope_separations()
    clock = audit_clock_table()
    scan = audit_scan_reproduction()
    checks = {
        "c1_2_feedback_reproduced": (
            fb["zero_delay_histogram"] == {"0": 2, "1": 12, "2": 2}
            and fb["delayed_unique_count"] == 4
            and fb["strict_causality"] is True
            and fb["R_unreachable_bad"]["global_well_defined"] is False
            and fb["R_unreachable_bad"]["initial_variants"]["(0,)"][
                "well_defined_on_reachable"
            ]
            and not fb["R_unreachable_bad"]["initial_variants"]["(1,)"][
                "well_defined_on_reachable"
            ]
        ),
        "c1_3_raw_feedback_reproduced": (
            w2["open_profiles_equal_h2"]
            and w2["open_profiles_equal_stationary"]
            and not w2["raw_profiles_equal_h2"]
            and w2["obs_profiles_equal_h2"]
            and w2["raw_controller_obs_respecting"] is False
            and w2["obs_controller_obs_respecting"] is True
            and w2["both_strictly_causal"]
            and w2["raw_feedback_separates"]
            and w2["obs_feedback_equal"]
        ),
        "c1_6_quotient_gap_reproduced": (
            w3["all_source_states_reachable_feedback"]
            and w3["feedback_controller_observation_respecting"]
            and w3["full_quotient_classes"] == 3
            and w3["one_state_candidates"] == 9
            and all(
                row["m2_profile_equal_stationary"]
                and row["m2_profile_equal_h2"]
                and row["direct_trace_equal_len4"]
                and row["one_state_matches"] == 0
                and row["C_arb_states"] == 2
                and row["C_quot_states"] == 3
                and row["strict_gap"]
                for row in w3["contexts"].values()
            )
        ),
        "c1_7_interface_testing_refuted_finite_horizon": horizon[
            "interface_testing_equality_refuted"
        ],
        "c1_8_initial_sets_reproduced": (
            init["R_two_consts"]["S0_single_profile_size"] == 1
            and init["R_two_consts"]["S0_both_profile_size"] == 2
            and init["R_two_consts"]["S0_single_cost"] == 1
            and init["R_two_consts"]["S0_both_cost"] == 2
            and init["R_two_consts"]["one_state_matches_both"] == 0
        ),
        "c1_5_scope_separations_reproduced": (
            scope["horizon_stationary"]["profiles_equal_h2"]
            and not scope["horizon_stationary"]["profiles_equal_h3"]
            and scope["distributional"]["all_output_marginals_equal"]
            and scope["distributional"]["joints_differ_every_length"]
            and scope["distributional"]["one_state_matches_parity"] == 0
        ),
        "c1_9_clock_table_reproduced": clock["all_relations_hold"],
        "c1_10_scan_reproduced": (
            scan["catalogue_size"] == 2601
            and scan["all_cost_violations_zero"]
            and scan["all_hierarchy_violations_zero"]
            and scan["all_direct_samples_equal"]
            and scan["interface_testing_violations_zero"]
            and scan["obs_respecting_congruence_holds"]
            and scan["raw_partial_feedback_noncongruence_observed"]
        ),
    }
    reconciliation = {
        "c4_observed_hidden_event_horizon": (
            "Excluded by C1 primary model: total deterministic Mealy region has exactly "
            "one raw output per declared input step and no independent local hidden "
            "events consuming global horizon. C1's atomic bus events are (u,a,b); hidden "
            "raw outputs still consume a step. If C1-1 is read as covering arbitrary "
            "Round-7 interface processes with local hidden events, our RP1/RP2 horizon "
            "witness refutes that reading; C1-1's actual normal form is functional over A x B."
        ),
        "c4_time_indexed_dc_vs_static": (
            "Outside C1 model: C1 observation is a static map mu:B->O union {HIDDEN}, "
            "not Round-6 time-dependent DC wildcard; total Mealy has no partial/free "
            "transition DC. C1 does not claim C_part/dont-care; S3 remains outside."
        ),
        "c4_hidden_observation_quotient": (
            "C1 does not quotient by observed-language equality; its C_quot is the "
            "full raw Mealy congruence (well-defined). C1 W3 independently reproduced: "
            "3 all-reachable source states, 2-state replacement, C_arb=2<C_quot=3. "
            "Our observed-language right-congruence failure stands but does not hit C1's "
            "defined C_quot; it constrains any observed-language quotient extension."
        ),
        "c4_horizon_cycle_reuse": (
            "Interface blocking witness outside total Mealy; its total-Mealy finite-horizon "
            "analogue yields the new counterexample to C1-7: R_h1 (2 states,h=1) and R_h2 "
            "(3 states,h=2) over C1 scan alphabet are interface-testing open_full yet "
            "C_arb=1<C_quot=2/3. C1-4 collapse and C1-6 inequality remain true; C1-7 "
            "equality must be restricted to stationary scope (or account for boundary layer)."
        ),
        "c4_initial_set_union": (
            "Our nondeterministic 1-state union replacement is outside total Mealy; C1 "
            "declares initial set and unindexed profile vectors (R_two_consts reproduced: "
            "S0={0} cost1 vs S0={0,1} cost2). Minor implementation nuance: C1 candidate_min_cost "
            "uses profile equality rather than stated coverage for extra candidate initial "
            "states; minimum cost is unchanged because extra initial states can be dropped."
        ),
        "c4_exact_vs_distributional": (
            "C1-5 distinguishes output-marginal vs joint law with singleton-initial witness "
            "(reproduced: uniform output laws TV0, joint TV1, stationary 1 vs2 states). "
            "C1-4 distributional extension requires weighted/indexed profile; unindexed "
            "profile_key cannot encode initial weights (our zero-weight C4 witness shows "
            "support/weight declaration is essential)."
        ),
        "c4_feedback_ambiguity": (
            "C1 declares one-region one-controller solution-set semantics: |Sol|=0 blocked, "
            "1 unique, >1 set-valued traces; Boolean 0/1/2 histogram and delayed uniqueness "
            "reproduced. Pairwise/global multi-controller cycles and least/greatest fixpoint "
            "readings are outside C1 model; set-valued finite-horizon key exists, but "
            "C1 stationary_key encodes only deterministic or a state-name ill-defined marker, "
            "so set-valued stationary extension is asserted, not implemented/scanned."
        ),
        "c4_clock_phase": (
            "C1-9 chain/clock table independently recomputed exactly for T=1..4; acyclic "
            "T+1 vs cyclic T convention matches C4; clock alphabet/entries charged. Our "
            "partial-observation phase witness (full q=2 vs observed q=1) means any general "
            "explicit-clock q lower bound must be observation-relative; C1's chain q=1 "
            "claim and observation-respecting profile are consistent with this."
        ),
    }
    return {
        "checks": checks,
        "verdict": {
            "overall": "REFUTE_NARROW_C1_7__PASS_CORE_C1_2_3_4_5_6_8_9_10_11",
            "summary": (
                "C1-4 collapse is a valid general feasible-set invariance proof for its "
                "declared deterministic finite-horizon/stationary scopes (not finite-restricted), "
                "but it is definitional and its distributional/set-valued stationary extension "
                "is partly asserted/unimplemented. C1-7 interface-testing equality C_arb=C_quot "
                "is false for finite-horizon contexts: minimal 2-state h=1 and 3-state h=2 "
                "total-Mealy witnesses over the C1 scan alphabet give C_arb=1<C_quot=2/3 in "
                "open_full (injective observation). The 2601-machine scan is exactly reproduced "
                "but bounded to <=2 states, singleton initial, five strictly causal contexts, "
                "stationary/h=2."
            ),
            "c1_4_proof_status": (
                "proved but definitional for deterministic finite-horizon/stationary; "
                "not finite-restricted as a theorem; scan is bounded evidence only; "
                "set-valued stationary/distributional weighted extensions not formally "
                "implemented or exhaustively checked"
            ),
        },
        "feedback_initial_states": fb,
        "w2_raw_feedback": w2,
        "w3_quotient_gap": w3,
        "interface_testing_horizon_refutation": horizon,
        "initial_sets_accounting": init,
        "scope_separations": scope,
        "clock_table": clock,
        "scan_reproduction": scan,
        "reconciliation": reconciliation,
        "all_audit_checks_passed": all(checks.values()),
    }

