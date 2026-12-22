"""Exact partial-observation / don't-care minimisation for small CA contexts.

Round 4, lane 3.  This module reuses the exact CA trajectory, observation and
contextual-quotient machinery from ``experiments.contextual_ca.core`` and adds
exact arbitrary layered replacement minimisation for small horizons.

Declared model (all integer/exact; no floating point)
-----------------------------------------------------
Region R is a width-``w`` open CA block (state x in {0,...,2^w-1}) with
boundary input code ``a = 2*L + R`` in {0,1,2,3}, interface output equal to
the endpoint pair ``endpoint_pair_code(x, w) = (x_0 << 1) | x_{w-1}``, and
declared external observations given by lane-2 trace modes at layers t<h and a
final mode at layer h.  A closed ring uses ring observation modes and a dummy
input 0.

A *layered arbitrary replacement* of horizon h is a deterministic clocked
machine with finite layer state sets U_0,...,U_h, an initial map
``rho0: S0 -> U0`` on reachable initial block states, per-layer transition
tables ``delta_t: U_t x A -> U_{t+1}`` and observation labels on states.  It
is valid if on every declared trajectory the observed label sequence matches
the region's declared observation sequence.  The replacement need not be a
homomorphic image/quotient of R: the same block state x_t may occur in several
replacement states at layer t (occurrence splitting / overlapping cover), and
unexercised ``(u,a)`` entries are don't-cares.  Two validity classes are
implemented:

* ``prescribed`` trajectories: the input stream is the declared lane-2
  trajectory; exact optimum for h<=2 is computed by enumerating initial
  partitions and exact minimum colouring of transition buckets.
* ``coupled`` ring product: the replacement emits endpoint interface outputs
  that drive the exterior cells, so the environment trajectory may diverge
  from R's; validity is exact external-observation equality for every initial
  global configuration.  ``verify_coupled_ring_replacement`` performs exact
  rollout verification; it is used to weed out prescribed-trajectory
  candidates that are not genuine product replacements.

Cost units are kept separate: persistent bits (``ceil(log2(max_t |U_t|))``),
class-count profile, transition/output table bits, and initial/lifting encoder
bits.
"""

from __future__ import annotations

from collections import defaultdict
from functools import lru_cache
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.contextual_ca import atlas, core

TRACE_MODES = ("pair", "left", "right", "parity", "none")
FINAL_MODES = ("full", "parity", "site0", "siteR", "none")
ENDPOINT_TRACE_MODES = TRACE_MODES


def ceil_log2(n: int) -> int:
    return core.ceil_log2(max(1, n))


def trace_label_from_endpoint_pair(epair: int, mode: str) -> int:
    """Lane-2 trace observation as a function of the endpoint pair code."""
    left = (epair >> 1) & 1
    right = epair & 1
    if mode == "pair":
        return epair
    if mode == "left":
        return left
    if mode == "right":
        return right
    if mode == "parity":
        return left ^ right
    if mode == "none":
        return 0
    raise KeyError(f"unknown trace observation mode {mode!r}")


def _trace_fn_default(w: int):
    return lambda x, mode: core.trace_label(x, w, mode)


def _final_fn_default(w: int):
    return lambda x, mode: core.final_label(x, w, mode)


def _final_class_map(labels: Iterable[int]) -> Tuple[Dict[int, int], Dict[int, int]]:
    """Return (label -> class id, class id -> label), deterministic sorted."""
    vals = sorted(set(int(v) for v in labels))
    label_to_id = {v: i for i, v in enumerate(vals)}
    id_to_label = {i: v for i, v in enumerate(vals)}
    return label_to_id, id_to_label


# ---------------------------------------------------------------------------
# Exact constrained-input / occurrence-splitting arbitrary replacement solver
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def _incompatibility_masks(sigs: Tuple[Tuple[int, Tuple[Tuple[int, int], ...]], ...]) -> Tuple[int, ...]:
    n = len(sigs)
    masks = [0] * n
    dicts = [dict(s[1]) for s in sigs]
    for i in range(n):
        li = sigs[i][0]
        for j in range(i + 1, n):
            lj = sigs[j][0]
            bad = li != lj
            if not bad:
                common = set(dicts[i]) & set(dicts[j])
                for a in common:
                    if dicts[i][a] != dicts[j][a]:
                        bad = True
                        break
            if bad:
                masks[i] |= 1 << j
                masks[j] |= 1 << i
    return tuple(masks)


def _canonical_coloring(coloring: Sequence[int]) -> Tuple[int, ...]:
    remap: Dict[int, int] = {}
    out: List[int] = []
    for c in coloring:
        if c not in remap:
            remap[c] = len(remap)
        out.append(remap[c])
    return tuple(out)


def _min_coloring_canonical(incomp: Sequence[int]) -> Tuple[int, Tuple[int, ...]]:
    """Exact minimum graph colouring with deterministic canonical tie-break."""
    n = len(incomp)
    if n == 0:
        return 0, ()
    order = sorted(range(n), key=lambda i: (-incomp[i].bit_count(), i))
    col = [-1] * n

    # Greedy colouring for a finite upper bound.
    greedy = [-1] * n
    for v in order:
        used = {greedy[u] for u in range(n) if greedy[u] >= 0 and ((incomp[v] >> u) & 1)}
        c = 0
        while c in used:
            c += 1
        greedy[v] = c
    best_k = [max(greedy) + 1]
    best_col = [_canonical_coloring(greedy)]

    def rec(pos: int, max_used: int) -> None:
        if max_used >= best_k[0]:
            return
        if pos == n:
            canon = _canonical_coloring(col)
            k = max_used
            if k < best_k[0]:
                best_k[0] = k
                best_col[0] = canon
            return
        v = order[pos]
        used = {col[u] for u in range(n) if col[u] >= 0 and ((incomp[v] >> u) & 1)}
        # Existing colours plus one new colour.
        for c in range(max_used + 1):
            if c in used:
                continue
            col[v] = c
            rec(pos + 1, max(max_used, c + 1))
            col[v] = -1

    rec(0, 0)
    return best_k[0], best_col[0]


def _group_trajectories(
    trajectories: Sequence[core.Trajectory], h: int
) -> Dict[int, List[Tuple[Tuple[int, ...], Tuple[int, ...]]]]:
    by_x0: Dict[int, List[Tuple[Tuple[int, ...], Tuple[int, ...]]]] = defaultdict(list)
    for states, inputs in trajectories:
        if len(states) != h + 1 or len(inputs) != h:
            raise ValueError("bad trajectory shape")
        by_x0[int(states[0])].append((tuple(states), tuple(inputs)))
    return by_x0


def prescribed_arbitrary_h1(
    trajectories: Sequence[core.Trajectory],
    w: int,
    trace_modes: Sequence[str],
    final_mode: str,
    *,
    trace_label_fn: Optional[Callable[[int, str], int]] = None,
    final_label_fn: Optional[Callable[[int, str], int]] = None,
) -> dict:
    """Exact minimum arbitrary layered replacement for h=1 (prescribed inputs).

    At h=1 the initial map partitions S0; the terminal layer has no outgoing
    transitions, so all successor states with the same final label can share
    one terminal state.  This is exactly the same partition condition as the
    layer-wise contextual quotient at h=1 (documented as a lemma in notes.md).
    """
    h = 1
    if len(trace_modes) != h:
        raise ValueError("need one trace mode per step")
    trace_fn = trace_label_fn or _trace_fn_default(w)
    final_fn = final_label_fn or _final_fn_default(w)
    S = core.traj_states_layers(trajectories, h)
    S0 = S[0]
    by_x0 = _group_trajectories(trajectories, h)

    trace0 = {x: trace_fn(x, trace_modes[0]) for x in S0}
    final_all = {x: final_fn(x, final_mode) for x in S[1]}
    label_to_u1, u1_labels = _final_class_map(final_all.values())
    k1 = len(label_to_u1)

    best = None
    best_info = None
    for part in core.set_partitions(len(S0)):
        k0 = max(part) + 1
        ok = True
        for i in range(len(S0)):
            for j in range(i):
                if part[i] == part[j] and trace0[S0[i]] != trace0[S0[j]]:
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        req: Dict[Tuple[int, int], int] = {}
        for i, x0 in enumerate(S0):
            u0 = int(part[i])
            for states, inputs in by_x0[x0]:
                a0 = int(inputs[0])
                lab = final_all[states[1]]
                key = (u0, a0)
                if key in req and req[key] != lab:
                    ok = False
                    break
                req[key] = lab
            if not ok:
                break
        if not ok:
            continue
        profile = (k0, k1)
        cost = (max(profile), sum(profile), profile)
        if best is None or cost < best:
            best = cost
            best_info = (profile, tuple(int(p) for p in part), req)
    if best_info is None:
        raise ValueError("no admissible h=1 replacement partition")
    profile, part, req = best_info
    k0 = profile[0]
    initial_map = {S0[i]: int(part[i]) for i in range(len(S0))}
    u0_labels = {}
    for i, x0 in enumerate(S0):
        u0_labels[int(part[i])] = trace0[x0]
    transition_table = [{}]
    for (u0, a0), lab in sorted(req.items()):
        transition_table[0][(u0, a0)] = label_to_u1[lab]
    return {
        "method": "exact_partition_h1",
        "h": h,
        "class_counts": profile,
        "max_class_count": max(profile),
        "persistent_bits": ceil_log2(max(profile)),
        "initial_map": initial_map,
        "transition_table": transition_table,
        "trace_class_labels": [u0_labels],
        "final_class_labels": dict(u1_labels),
        "final_label_to_state": dict(label_to_u1),
        "reachable_states": [list(s) for s in S],
        "validity": "prescribed_trajectories",
    }


def prescribed_arbitrary_h2(
    trajectories: Sequence[core.Trajectory],
    w: int,
    trace_modes: Sequence[str],
    final_mode: str,
    *,
    trace_label_fn: Optional[Callable[[int, str], int]] = None,
    final_label_fn: Optional[Callable[[int, str], int]] = None,
    max_buckets: int = 64,
) -> dict:
    """Exact minimum arbitrary layered replacement for h=2 (prescribed inputs).

    Algorithm: enumerate every initial partition rho0 of reachable S0 that
    respects layer-0 trace labels.  Each bucket ``(u0, a0)`` collects all
    occurrences ``(x0, a0, x1, a1, x2)``; the transition from ``(u0, a0)`` is a
    single layer-1 replacement state, so a bucket must have constant layer-1
    trace label and, for each exercised ``a1``, constant final label.  This
    makes each bucket a partial signature ``trace1, a1 -> final_label``.
    Buckets are compatible iff signatures agree on common inputs (missing
    inputs are don't-cares); a set of pairwise compatible buckets is jointly
    compatible, so the minimum ``|U1|`` is exact minimum graph colouring of the
    incompatibility graph.  Terminal classes merge all states with the same
    final label.  The objective lexicographically minimizes
    ``(max class count, sum class counts, class-count profile)``.
    """
    h = 2
    if len(trace_modes) != h:
        raise ValueError("need one trace mode per step")
    trace_fn = trace_label_fn or _trace_fn_default(w)
    final_fn = final_label_fn or _final_fn_default(w)
    S = core.traj_states_layers(trajectories, h)
    S0 = S[0]
    by_x0 = _group_trajectories(trajectories, h)
    trace0 = {x: trace_fn(x, trace_modes[0]) for x in S0}
    final_all = {x: final_fn(x, final_mode) for x in S[2]}
    label_to_u2, u2_labels = _final_class_map(final_all.values())
    k2 = len(label_to_u2)

    best = None
    best_info = None
    for part in core.set_partitions(len(S0)):
        k0 = max(part) + 1
        ok = True
        for i in range(len(S0)):
            for j in range(i):
                if part[i] == part[j] and trace0[S0[i]] != trace0[S0[j]]:
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        buckets: Dict[Tuple[int, int], List[Tuple[int, int, int]]] = defaultdict(list)
        for i, x0 in enumerate(S0):
            u0 = int(part[i])
            for states, inputs in by_x0[x0]:
                a0, a1 = int(inputs[0]), int(inputs[1])
                buckets[(u0, a0)].append((int(states[1]), a1, int(states[2])))
        if len(buckets) > max_buckets:
            raise RuntimeError(
                f"bucket count {len(buckets)} exceeds declared bound {max_buckets}"
            )
        bucket_keys = sorted(buckets)
        sigs: List[Tuple[int, Tuple[Tuple[int, int], ...]]] = []
        sig_dicts: List[Dict[int, int]] = []
        for key in bucket_keys:
            occs = buckets[key]
            l1 = {trace_fn(x1, trace_modes[1]) for (x1, _, _) in occs}
            if len(l1) != 1:
                ok = False
                break
            req: Dict[int, set] = defaultdict(set)
            for (_, a1, x2) in occs:
                req[a1].add(final_all[x2])
            if any(len(v) != 1 for v in req.values()):
                ok = False
                break
            req_map = {a1: int(next(iter(v))) for a1, v in sorted(req.items())}
            sigs.append((int(next(iter(l1))), tuple(sorted(req_map.items()))))
            sig_dicts.append(req_map)
        if not ok:
            continue
        incomp = _incompatibility_masks(tuple(sigs))
        k1, coloring = _min_coloring_canonical(incomp)
        profile = (k0, k1, k2)
        cost = (max(profile), sum(profile), profile)
        if best is None or cost < best:
            best = cost
            best_info = {
                "profile": profile,
                "part": tuple(int(p) for p in part),
                "bucket_keys": bucket_keys,
                "bucket_color": coloring,
                "sig_trace1": [s[0] for s in sigs],
                "sig_req": sig_dicts,
                "k0": k0,
                "k1": k1,
                "k2": k2,
            }
    if best_info is None:
        raise ValueError("no admissible h=2 replacement partition")

    part = best_info["part"]
    bucket_keys = best_info["bucket_keys"]
    coloring = best_info["bucket_color"]
    k0, k1, k2 = best_info["profile"]
    initial_map = {S0[i]: int(part[i]) for i in range(len(S0))}
    u0_labels: Dict[int, int] = {}
    for i, x0 in enumerate(S0):
        u0_labels[int(part[i])] = trace0[x0]
    u1_labels: Dict[int, int] = {}
    T0: Dict[Tuple[int, int], int] = {}
    T1: Dict[Tuple[int, int], int] = {}
    for idx, key in enumerate(bucket_keys):
        u0, a0 = key
        u1 = int(coloring[idx])
        T0[(u0, a0)] = u1
        if u1 in u1_labels and u1_labels[u1] != best_info["sig_trace1"][idx]:
            raise AssertionError("trace1 label conflict inside a colour class")
        u1_labels[u1] = best_info["sig_trace1"][idx]
        for a1, lab in sorted(best_info["sig_req"][idx].items()):
            target = label_to_u2[lab]
            tkey = (u1, a1)
            if tkey in T1 and T1[tkey] != target:
                raise AssertionError("final label conflict inside a colour class")
            T1[tkey] = target
    return {
        "method": "exact_partition_plus_min_coloring_h2",
        "h": h,
        "class_counts": (k0, k1, k2),
        "max_class_count": max(k0, k1, k2),
        "persistent_bits": ceil_log2(max(k0, k1, k2)),
        "initial_map": initial_map,
        "transition_table": [T0, T1],
        "trace_class_labels": [u0_labels, u1_labels],
        "final_class_labels": dict(u2_labels),
        "final_label_to_state": dict(label_to_u2),
        "reachable_states": [list(s) for s in S],
        "validity": "prescribed_trajectories",
        "bucket_count": len(bucket_keys),
    }


def prescribed_arbitrary_optimum(
    trajectories: Sequence[core.Trajectory],
    w: int,
    h: int,
    trace_modes: Sequence[str],
    final_mode: str,
    *,
    trace_label_fn: Optional[Callable[[int, str], int]] = None,
    final_label_fn: Optional[Callable[[int, str], int]] = None,
) -> dict:
    if h == 1:
        return prescribed_arbitrary_h1(
            trajectories, w, trace_modes, final_mode,
            trace_label_fn=trace_label_fn, final_label_fn=final_label_fn,
        )
    if h == 2:
        return prescribed_arbitrary_h2(
            trajectories, w, trace_modes, final_mode,
            trace_label_fn=trace_label_fn, final_label_fn=final_label_fn,
        )
    raise NotImplementedError(
        "prescribed arbitrary layered solver is bounded to h<=2 in this lane"
    )


# ---------------------------------------------------------------------------
# Rollout verification
# ---------------------------------------------------------------------------


def verify_prescribed_replacement(
    repl: dict,
    trajectories: Sequence[core.Trajectory],
    h: int,
    trace_modes: Sequence[str],
    final_mode: str,
    *,
    trace_label_fn: Optional[Callable[[int, str], int]] = None,
    final_label_fn: Optional[Callable[[int, str], int]] = None,
) -> dict:
    """Exact rollout check of a layered replacement on prescribed trajectories."""
    w = int(repl.get("w", 0)) if "w" in repl else None
    if trace_label_fn is None:
        if w is None:
            raise ValueError("w or trace_label_fn required")
        trace_fn = _trace_fn_default(w)
    else:
        trace_fn = trace_label_fn
    if final_label_fn is None:
        if w is None:
            raise ValueError("w or final_label_fn required")
        final_fn = _final_fn_default(w)
    else:
        final_fn = final_label_fn
    errors: List[str] = []
    rollouts: List[dict] = []
    for states, inputs in trajectories:
        x0 = int(states[0])
        u: Optional[int] = repl["initial_map"].get(x0)
        if u is None:
            errors.append(f"initial state {x0} not mapped")
            continue
        outputs: List[int] = []
        us: List[int] = []
        for t in range(h + 1):
            us.append(int(u))
            if t < h:
                got = repl["trace_class_labels"][t].get(u)
                want = trace_fn(states[t], trace_modes[t])
            else:
                got = repl["final_class_labels"].get(u)
                want = final_fn(states[h], final_mode)
            if got != want:
                errors.append(
                    f"x0={x0} t={t}: label {got!r} != declared {want!r}"
                )
            outputs.append(got)
            if t < h:
                key = (u, int(inputs[t]))
                if key not in repl["transition_table"][t]:
                    errors.append(f"x0={x0} t={t}: missing transition {key}")
                    break
                u = repl["transition_table"][t][key]
        rollouts.append({
            "initial_state": x0,
            "inputs": list(inputs),
            "region_states": list(states),
            "replacement_states": us,
            "observed_labels": outputs,
        })
    return {
        "ok": not errors,
        "errors": errors[:20],
        "rollout_count": len(trajectories),
        "rollouts": rollouts,
    }


def simulate_ring_region(
    rule: int,
    w: int,
    h: int,
    N: int,
    pos: int,
    initial_mode: str,
    trace_modes: Sequence[str],
    final_mode: str,
) -> List[dict]:
    """Exact joint R x E rollouts for a homogeneous ring embedding of the block."""
    block_positions = [((pos + i) % N) for i in range(w)]
    block_set = set(block_positions)
    globals0 = core.ring_initial_globals(N, block_positions, initial_mode)
    rows = []
    for g0 in globals0:
        g = g0
        block_states: List[int] = []
        inputs: List[int] = []
        observations: List[int] = []
        for t in range(h + 1):
            x = core.extract_positions(g, block_positions)
            block_states.append(x)
            if t < h:
                observations.append(core.trace_label(x, w, trace_modes[t]))
                L = core.bit(g, (pos - 1) % N)
                R = core.bit(g, (pos + w) % N)
                inputs.append((L << 1) | R)
                g = core.ring_step_global(g, N, [rule] * N, block_set, freeze_exterior=False)
            else:
                observations.append(core.final_label(x, w, final_mode))
        rows.append({
            "initial_global": g0,
            "initial_block": block_states[0],
            "block_states": block_states,
            "inputs": inputs,
            "observations": observations,
        })
    return rows


def _exterior_update(
    rule: int,
    w: int,
    N: int,
    pos: int,
    ext_state: int,
    epair: int,
) -> int:
    """Update exterior cells of a ring using block endpoint interface output."""
    block_positions = [((pos + i) % N) for i in range(w)]
    block_set = set(block_positions)
    ext_positions = [c for c in range(N) if c not in block_set]
    ge = ext_state
    left_out = (epair >> 1) & 1
    right_out = epair & 1
    # Place endpoint outputs; interior block cells are not adjacent to exterior.
    p_left = block_positions[0]
    p_right = block_positions[-1]
    if left_out:
        ge |= 1 << p_left
    else:
        ge &= ~(1 << p_left)
    if right_out:
        ge |= 1 << p_right
    else:
        ge &= ~(1 << p_right)
    for p in block_positions[1:-1]:
        ge &= ~(1 << p)
    ng = 0
    for c in ext_positions:
        l = core.bit(ge, (c - 1) % N)
        cc = core.bit(ge, c)
        r = core.bit(ge, (c + 1) % N)
        y = core.rule_bit(rule, l, cc, r)
        ng |= y << c
    return ng


def verify_coupled_ring_replacement(
    rule: int,
    w: int,
    h: int,
    N: int,
    pos: int,
    initial_mode: str,
    repl: dict,
    trace_modes: Sequence[str],
    final_mode: str,
) -> dict:
    """Exact coupled-product rollout verification of a layered replacement.

    ``repl`` must contain ``initial_map``, ``transition_table``,
    ``trace_class_labels``, ``final_class_labels`` and ``interface_outputs``
    (list of per-layer maps replacement state -> endpoint-pair code emitted to
    the exterior).  For each initial global configuration of the homogeneous
    ring, the replacement's coupled trajectory drives the exterior with its own
    endpoint outputs and must reproduce R's exact declared observation tuple.
    """
    if "interface_outputs" not in repl:
        raise ValueError("coupled verification requires interface_outputs")
    iface = repl["interface_outputs"]
    block_positions = [((pos + i) % N) for i in range(w)]
    block_set = set(block_positions)
    ext_positions = [c for c in range(N) if c not in block_set]
    ext_mask = 0
    for c in ext_positions:
        ext_mask |= 1 << c
    globals0 = core.ring_initial_globals(N, block_positions, initial_mode)
    region_rows = simulate_ring_region(
        rule, w, h, N, pos, initial_mode, trace_modes, final_mode
    )
    region_by_initial = {r["initial_global"]: r for r in region_rows}
    errors: List[str] = []
    rollouts: List[dict] = []
    for g0 in globals0:
        rrow = region_by_initial[g0]
        x0 = core.extract_positions(g0, block_positions)
        u = repl["initial_map"].get(x0)
        if u is None:
            errors.append(f"g0={g0}: initial block state {x0} not mapped")
            continue
        ext = g0 & ext_mask
        us: List[int] = []
        eps: List[int] = []
        a_hist: List[int] = []
        obs: List[int] = []
        for t in range(h + 1):
            us.append(int(u))
            if t < h:
                ep = iface[t].get(u)
                if ep is None:
                    errors.append(f"g0={g0} t={t}: missing interface output for u={u}")
                    break
                if w == 1 and ((ep >> 1) & 1) != (ep & 1):
                    errors.append(f"g0={g0} t={t}: invalid w=1 endpoint pair {ep}")
                # Interface output must be consistent with the declared trace label.
                trace_from_ep = trace_label_from_endpoint_pair(ep, trace_modes[t])
                declared_u_lab = repl["trace_class_labels"][t].get(u)
                if trace_from_ep != declared_u_lab:
                    errors.append(
                        f"g0={g0} t={t}: interface {ep} trace {trace_from_ep} != class label {declared_u_lab}"
                    )
                eps.append(int(ep))
                obs.append(int(trace_from_ep))
                L = core.bit(ext, (pos - 1) % N)
                R = core.bit(ext, (pos + w) % N)
                a = (L << 1) | R
                a_hist.append(a)
                key = (u, a)
                if key not in repl["transition_table"][t]:
                    errors.append(f"g0={g0} t={t}: missing coupled transition {key}")
                    break
                u = repl["transition_table"][t][key]
                ext = _exterior_update(rule, w, N, pos, ext, int(ep))
            else:
                got = repl["final_class_labels"].get(u)
                obs.append(got)
        if list(obs) != list(rrow["observations"]):
            errors.append(
                f"g0={g0}: observation tuple {obs} != region {rrow['observations']}"
            )
        rollouts.append({
            "initial_global": g0,
            "initial_block": x0,
            "region_block_states": rrow["block_states"],
            "region_inputs": rrow["inputs"],
            "region_observations": rrow["observations"],
            "replacement_states": us,
            "interface_outputs": eps,
            "coupled_inputs": a_hist,
            "replacement_observations": obs,
        })
    return {
        "ok": not errors,
        "errors": errors[:20],
        "initial_global_count": len(globals0),
        "rollout_count": len(rollouts),
        "rollouts": rollouts,
    }


# ---------------------------------------------------------------------------
# Independent brute-force contextual quotient cross-check (small domains)
# ---------------------------------------------------------------------------


def brute_force_quotient_min(
    trajectories: Sequence[core.Trajectory],
    w: int,
    h: int,
    trace_modes: Sequence[str],
    final_mode: str,
    *,
    trace_label_fn: Optional[Callable[[int, str], int]] = None,
    final_label_fn: Optional[Callable[[int, str], int]] = None,
    max_optimal_sequences: int = 100000,
) -> dict:
    """Independent exhaustive layer-partition quotient minimisation (small sizes)."""
    trace_fn = trace_label_fn or _trace_fn_default(w)
    final_fn = final_label_fn or _final_fn_default(w)
    S = core.traj_states_layers(trajectories, h)
    trans = core.exercised_transitions(trajectories, h)
    idx_of = [{x: i for i, x in enumerate(S[t])} for t in range(h + 1)]
    tr_idx = []
    for t in range(h):
        tr_idx.append(sorted((idx_of[t][x], b, idx_of[t + 1][xn]) for x, b, xn in trans[t]))

    def candidate_partitions(t: int) -> List[Tuple[int, ...]]:
        n = len(S[t])
        out = []
        if t < h:
            labels = [trace_fn(x, trace_modes[t]) for x in S[t]]
        else:
            labels = [final_fn(x, final_mode) for x in S[h]]
        for part in core.set_partitions(n):
            k = max(part) + 1
            ok = True
            for c in range(k):
                vals = {labels[i] for i in range(n) if part[i] == c}
                if len(vals) > 1:
                    ok = False
                    break
            if ok:
                out.append(tuple(part))
        return out

    cands = [candidate_partitions(t) for t in range(h + 1)]
    # Backward DP over partitions; state = partition tuple; value = best suffix
    # cost (max, sum, profile) and count of optimal suffix sequences.
    dp: Dict[Tuple[int, ...], Tuple[Tuple[int, int, Tuple[int, ...]], int]] = {}
    for p in cands[h]:
        k = max(p) + 1
        dp[p] = ((k, k, (k,)), 1)
    for t in range(h - 1, -1, -1):
        cur: Dict[Tuple[int, ...], Tuple[Tuple[int, int, Tuple[int, ...]], int]] = {}
        for p in cands[t]:
            k = max(p) + 1
            best_cost = None
            best_count = 0
            # Group successors by (class,input) and require single target class.
            by_ci: Dict[Tuple[int, int], set] = defaultdict(set)
            for i, b, j in tr_idx[t]:
                by_ci[(p[i], b)].add(j)
            for pn, (cost_n, count_n) in dp.items():
                ok = True
                for succs in by_ci.values():
                    targets = {pn[j] for j in succs}
                    if len(targets) != 1:
                        ok = False
                        break
                if not ok:
                    continue
                max_n, sum_n, prof_n = cost_n
                combined = (max(k, max_n), k + sum_n, (k,) + prof_n)
                if best_cost is None or combined < best_cost:
                    best_cost = combined
                    best_count = count_n
                elif combined == best_cost:
                    best_count += count_n
            if best_cost is not None:
                cur[p] = (best_cost, best_count)
        dp = cur
        if not dp:
            raise ValueError("no quotient partition exists")
    best_cost = min(v[0] for v in dp.values())
    total_count = sum(v[1] for v in dp.values() if v[0] == best_cost)
    return {
        "class_counts": best_cost[2],
        "max_class_count": best_cost[0],
        "persistent_bits": ceil_log2(best_cost[0]),
        "optimal_sequence_count": total_count,
        "candidate_partition_counts": [len(c) for c in cands],
        "method": "independent_bruteforce_layer_partition_dp",
    }


# ---------------------------------------------------------------------------
# Cost accounting
# ---------------------------------------------------------------------------


def trace_bit_width(mode: str) -> int:
    return {"pair": 2, "left": 1, "right": 1, "parity": 1, "none": 0}[mode]


def final_bit_width(mode: str, w: int) -> int:
    return {
        "full": w,
        "parity": 1,
        "site0": 1,
        "siteR": 1,
        "none": 0,
    }[mode]


def replacement_accounting(
    repl: dict,
    w: int,
    h: int,
    trace_modes: Sequence[str],
    final_mode: str,
    *,
    interface_width: int = 2,
    interface_outputs: Optional[Sequence[Dict[int, int]]] = None,
    lifting_pairs: Optional[Sequence[Sequence[Tuple[int, int]]]] = None,
    alphabet_size: int = 4,
) -> dict:
    """Description-bit accounting for a layered arbitrary replacement.

    Units are reported separately (never summed into a vague complexity scalar):
    persistent bits, full-alphabet transition-table bits, exercised transition
    bits (if prescribed trajectories supplied externally), trace/final output
    bits, initial interface/encoder bits, interface-output table bits, and
    optional per-layer lifting-relation bits.
    """
    cc = tuple(int(x) for x in repl["class_counts"])
    widths = [ceil_log2(x) for x in cc]
    trans_full = sum(cc[t] * alphabet_size * widths[t + 1] for t in range(h))
    trace_bits = sum(cc[t] * trace_bit_width(trace_modes[t]) for t in range(h))
    final_bits = cc[h] * final_bit_width(final_mode, w)
    initial_bits = len(repl["reachable_states"][0]) * widths[0]
    iface_bits = 0
    if interface_outputs is not None:
        iface_bits = sum(cc[t] * interface_width for t in range(h))
    lifting_bits_noninitial = 0
    lifting_pairs_noninitial = 0
    if lifting_pairs is not None:
        for t, pairs in enumerate(lifting_pairs):
            if t == 0:
                continue  # layer 0 is covered by initial_encoder_bits
            lifting_pairs_noninitial += len(pairs)
            lifting_bits_noninitial += len(pairs) * widths[t]
    standalone = initial_bits + trans_full + trace_bits + final_bits + iface_bits
    standalone_no_iface = standalone - iface_bits
    with_lifting = standalone + lifting_bits_noninitial
    full_state_table_bits = (1 << w) * alphabet_size * w
    return {
        "class_counts": list(cc),
        "persistent_bits": ceil_log2(max(cc)),
        "transition_table_bits_full_alphabet": trans_full,
        "trace_output_storage_bits": trace_bits,
        "final_output_storage_bits": final_bits,
        "initial_encoder_bits": initial_bits,
        "interface_output_table_bits": iface_bits,
        "lifting_relation_pairs_noninitial": lifting_pairs_noninitial,
        "lifting_relation_bits_noninitial": lifting_bits_noninitial,
        "standalone_description_bits": standalone,
        "standalone_description_bits_constant_interface_compressed": standalone_no_iface,
        "conservative_description_with_lifting_bits": with_lifting,
        "full_state_transition_table_bits_free_alphabet": full_state_table_bits,
        "note": (
            "persistent bits are online state width; description bits are separate units; "
            "conservative lifting charges a non-functional per-layer relation for layers >=1"
        ),
    }


def quotient_accounting(
    quot: dict,
    w: int,
    h: int,
    trace_modes: Sequence[str],
    final_mode: str,
    *,
    alphabet_size: int = 4,
) -> dict:
    """Lane-2-compatible memory metrics for the contextual quotient."""
    if len(set(trace_modes)) != 1:
        raise ValueError("atlas.memory_metrics expects a uniform trace mode")
    return atlas.memory_metrics(
        quot,
        model="open_block",
        w=w,
        h=h,
        trace_mode=trace_modes[0],
        final_mode=final_mode,
        alphabet_size=alphabet_size,
    )


# ---------------------------------------------------------------------------
# Witness fixtures
# ---------------------------------------------------------------------------


def rule6_witness() -> dict:
    """Exact genuine coupled CA witness (rule 6, ring N=4, all exterior/block).

    Context: homogeneous rule 6, w=2, h=2, N=4, pos=0, initial_mode='all',
    trace='none' at t=0,1, final='parity'.  All 4 block states are reachable at
    every layer (reachability [4,4,4]).

    Declared contextual quotient: class counts [4,3,2], persistent bits 2.
    Arbitrary layered replacement: class counts [2,2,2], persistent bits 1,
    total tables and constant endpoint interface output 0, verified in the
    coupled ring product on all 16 initial global configurations.
    """
    rule, w, h, N, pos, initial_mode = 6, 2, 2, 4, 0, "all"
    trace_modes = ("none", "none")
    final_mode = "parity"
    env = core.build_ring_env(rule, w, h, N, pos=pos, initial_mode=initial_mode)
    quot = core.min_contextual_quotient(env.trajectories, h, trace_modes, final_mode, w)
    bf = brute_force_quotient_min(env.trajectories, w, h, trace_modes, final_mode)
    if tuple(quot["class_counts"]) != tuple(bf["class_counts"]):
        raise AssertionError(
            f"quotient solver cross-check failed: {quot['class_counts']} != {bf['class_counts']}"
        )
    arb_prescribed = prescribed_arbitrary_h2(
        env.trajectories, w, trace_modes, final_mode
    )
    # Explicit coupled-valid replacement (chosen by bounded exact search over
    # 2-state-per-layer total tables and constant endpoint outputs).
    replacement = {
        "validity": "coupled_ring_product",
        "class_counts": (2, 2, 2),
        "max_class_count": 2,
        "persistent_bits": 1,
        "initial_map": {0: 0, 1: 0, 2: 0, 3: 1},
        "transition_table": [
            {
                (0, 0): 0, (0, 1): 1, (0, 2): 1, (0, 3): 0,
                (1, 0): 0, (1, 1): 0, (1, 2): 0, (1, 3): 0,
            },
            {
                (0, 0): 0, (0, 1): 0, (0, 2): 0, (0, 3): 0,
                (1, 0): 0, (1, 1): 1, (1, 2): 0, (1, 3): 1,
            },
        ],
        "trace_class_labels": [{0: 0, 1: 0}, {0: 0, 1: 0}],
        "final_class_labels": {0: 0, 1: 1},
        "final_label_to_state": {0: 0, 1: 1},
        "interface_outputs": [{0: 0, 1: 0}, {0: 0, 1: 0}],
        "reachable_states": [list(s) for s in core.traj_states_layers(env.trajectories, h)],
    }
    coupled = verify_coupled_ring_replacement(
        rule, w, h, N, pos, initial_mode, replacement, trace_modes, final_mode
    )
    if not coupled["ok"]:
        raise AssertionError(f"rule 6 coupled rollout failed: {coupled['errors']}")
    # Prescribed-trajectory check of the prescribed optimum (different machine
    # may be valid for fixed inputs; record both semantics separately).
    arb_prescribed["w"] = w
    prescribed_check = verify_prescribed_replacement(
        arb_prescribed, env.trajectories, h, trace_modes, final_mode
    )
    # Baselines.
    open_env = core.build_open_env(rule, w, h, list(range(1 << w)), [tuple(range(4))] * h, "open", "open")
    open_quot = core.min_contextual_quotient(open_env.trajectories, h, trace_modes, final_mode, w)
    open_arb = prescribed_arbitrary_h2(open_env.trajectories, w, trace_modes, final_mode)
    complete_trace = ("pair", "pair")
    complete_final = "full"
    complete_quot = core.min_contextual_quotient(env.trajectories, h, complete_trace, complete_final, w)
    complete_arb = prescribed_arbitrary_h2(env.trajectories, w, complete_trace, complete_final)
    # Lifting relation co-occurrence from coupled rollouts.
    lifting_sets = [set() for _ in range(h + 1)]
    for row in coupled["rollouts"]:
        for t in range(h + 1):
            lifting_sets[t].add((int(row["region_block_states"][t]), int(row["replacement_states"][t])))
    lifting_pairs = [sorted(s) for s in lifting_sets]
    qacct = quotient_accounting(quot, w, h, trace_modes, final_mode)
    racct = replacement_accounting(
        replacement, w, h, trace_modes, final_mode,
        interface_outputs=replacement["interface_outputs"],
        lifting_pairs=lifting_pairs,
    )
    # Terminal lower bound for arbitrary replacement: parity takes both values.
    final_values = sorted({final_label for final_label in (core.final_label(x, w, final_mode) for x in core.traj_states_layers(env.trajectories, h)[h])})
    term_lb = ceil_log2(len(final_values))
    return {
        "name": "rule6_ring4_all_none_parity",
        "rule": rule,
        "w": w,
        "h": h,
        "N": N,
        "pos": pos,
        "initial_mode": initial_mode,
        "trace_modes": list(trace_modes),
        "final_mode": final_mode,
        "reachable_states": [list(s) for s in core.traj_states_layers(env.trajectories, h)],
        "reachable_state_counts": [len(s) for s in core.traj_states_layers(env.trajectories, h)],
        "trajectories": [
            {"states": list(st), "inputs": list(inp)}
            for st, inp in env.trajectories
        ],
        "quotient": {
            "class_counts": list(quot["class_counts"]),
            "persistent_bits": quot["persistent_bits"],
            "classes": quot["classes"],
            "class_of": quot["class_of"],
            "transition_table": quot["transition_table"],
            "trace_class_labels": quot["trace_class_labels"],
            "final_class_labels": quot["final_class_labels"],
            "method": quot["method"],
            "optimal_sequence_count": quot["optimal_sequence_count"],
            "bruteforce_crosscheck": bf,
            "accounting": qacct,
        },
        "prescribed_arbitrary": {
            "class_counts": list(arb_prescribed["class_counts"]),
            "persistent_bits": arb_prescribed["persistent_bits"],
            "initial_map": arb_prescribed["initial_map"],
            "transition_table": [
                {f"{u},{a}": v for (u, a), v in sorted(tab.items())}
                for tab in arb_prescribed["transition_table"]
            ],
            "trace_class_labels": arb_prescribed["trace_class_labels"],
            "final_class_labels": arb_prescribed["final_class_labels"],
            "rollout_check": {
                "ok": prescribed_check["ok"],
                "errors": prescribed_check["errors"],
                "rollout_count": prescribed_check["rollout_count"],
            },
        },
        "coupled_replacement": {
            "class_counts": list(replacement["class_counts"]),
            "persistent_bits": replacement["persistent_bits"],
            "initial_map": replacement["initial_map"],
            "transition_table": [
                {f"{u},{a}": v for (u, a), v in sorted(tab.items())}
                for tab in replacement["transition_table"]
            ],
            "trace_class_labels": replacement["trace_class_labels"],
            "final_class_labels": replacement["final_class_labels"],
            "interface_outputs": replacement["interface_outputs"],
            "rollout_check": {
                "ok": coupled["ok"],
                "errors": coupled["errors"],
                "initial_global_count": coupled["initial_global_count"],
                "rollout_count": coupled["rollout_count"],
                "rollouts": coupled["rollouts"],
            },
            "terminal_lower_bound_bits": term_lb,
            "exact_coupled_persistent_bits": max(term_lb, replacement["persistent_bits"]),
            "accounting": racct,
            "lifting_relation_pairs": lifting_pairs,
        },
        "baselines": {
            "total_input_open_block": {
                "context": "open block w=2,h=2 init=all boundary alphabet {0,1,2,3}",
                "quotient_class_counts": list(open_quot["class_counts"]),
                "quotient_persistent_bits": open_quot["persistent_bits"],
                "prescribed_arbitrary_class_counts": list(open_arb["class_counts"]),
                "prescribed_arbitrary_persistent_bits": open_arb["persistent_bits"],
                "separation": (max(open_arb["class_counts"]) < max(open_quot["class_counts"])),
            },
            "complete_observation_ring": {
                "context": "same ring, trace='pair', final='full'",
                "quotient_class_counts": list(complete_quot["class_counts"]),
                "quotient_persistent_bits": complete_quot["persistent_bits"],
                "prescribed_arbitrary_class_counts": list(complete_arb["class_counts"]),
                "prescribed_arbitrary_persistent_bits": complete_arb["persistent_bits"],
                "separation": (max(complete_arb["class_counts"]) < max(complete_quot["class_counts"])),
            },
        },
    }


def rule207_prescribed_candidate() -> dict:
    """A prescribed-trajectory gap that is killed by coupled rollout verification.

    Rule 207, w=2,h=2, N=4, init_mode='ext_zero', trace='left', final='full'.
    Prescribed optimum: class counts [2,2,2] (1 bit) vs contextual quotient
    [3,2,2] (2 bits).  But initial exterior state is the same zero vector for
    all four block initial states; x0=1 and x0=3 share the left trace bit 1 and
    the same initial environment state, yet R's final full observations are 1
    and 3, so any coupled replacement needs distinct U0 states for them; the
    left-0 group {0,2} needs at least a third U0 state, hence >=3 states (2
    bits).  Exact coupled rollout of the total extension of the prescribed
    machine fails, confirming the relaxation is spurious.
    """
    rule, w, h, N, pos, initial_mode = 207, 2, 2, 4, 0, "ext_zero"
    trace_modes = ("left", "left")
    final_mode = "full"
    env = core.build_ring_env(rule, w, h, N, pos=pos, initial_mode=initial_mode)
    quot = core.min_contextual_quotient(env.trajectories, h, trace_modes, final_mode, w)
    bf = brute_force_quotient_min(env.trajectories, w, h, trace_modes, final_mode)
    if tuple(quot["class_counts"]) != tuple(bf["class_counts"]):
        raise AssertionError("rule 207 quotient cross-check failed")
    arb = prescribed_arbitrary_h2(env.trajectories, w, trace_modes, final_mode)
    arb["w"] = w
    prescribed_check = verify_prescribed_replacement(
        arb, env.trajectories, h, trace_modes, final_mode
    )
    # Total extension of the prescribed machine for coupled verification:
    # fill missing transitions with deterministic 0 and interface outputs 0/2
    # consistent with left trace labels.
    ext_repl = {
        "class_counts": arb["class_counts"],
        "persistent_bits": arb["persistent_bits"],
        "initial_map": dict(arb["initial_map"]),
        "transition_table": [dict(tab) for tab in arb["transition_table"]],
        "trace_class_labels": [dict(x) for x in arb["trace_class_labels"]],
        "final_class_labels": dict(arb["final_class_labels"]),
        "interface_outputs": [
            {u: ((int(lab) & 1) << 1) for u, lab in arb["trace_class_labels"][t].items()}
            for t in range(h)
        ],
        "reachable_states": arb["reachable_states"],
    }
    for t in range(h):
        n_next = ext_repl["class_counts"][t + 1]
        for u in range(ext_repl["class_counts"][t]):
            for a in range(4):
                ext_repl["transition_table"][t].setdefault((u, a), 0)
    coupled = verify_coupled_ring_replacement(
        rule, w, h, N, pos, initial_mode, ext_repl, trace_modes, final_mode
    )
    # Analytic coupled lower bound on |U0|: x0=1 and x0=3 cannot share U0,
    # and left-0 states need a separate state from left-1 states.
    return {
        "name": "rule207_ring4_extzero_left_full_prescribed_spurious",
        "rule": rule,
        "w": w,
        "h": h,
        "N": N,
        "pos": pos,
        "initial_mode": initial_mode,
        "trace_modes": list(trace_modes),
        "final_mode": final_mode,
        "reachable_states": [list(s) for s in core.traj_states_layers(env.trajectories, h)],
        "trajectories": [
            {"states": list(st), "inputs": list(inp)}
            for st, inp in env.trajectories
        ],
        "quotient": {
            "class_counts": list(quot["class_counts"]),
            "persistent_bits": quot["persistent_bits"],
            "classes": quot["classes"],
            "class_of": quot["class_of"],
            "transition_table": quot["transition_table"],
            "bruteforce_crosscheck": bf,
        },
        "prescribed_arbitrary": {
            "class_counts": list(arb["class_counts"]),
            "persistent_bits": arb["persistent_bits"],
            "initial_map": arb["initial_map"],
            "transition_table": [
                {f"{u},{a}": v for (u, a), v in sorted(tab.items())}
                for tab in arb["transition_table"]
            ],
            "rollout_check": {
                "ok": prescribed_check["ok"],
                "rollout_count": prescribed_check["rollout_count"],
            },
        },
        "coupled_verification_of_total_extension": {
            "ok": coupled["ok"],
            "errors": coupled["errors"],
            "rollout_count": coupled["rollout_count"],
            "first_rollout": coupled["rollouts"][0] if coupled["rollouts"] else None,
        },
        "coupled_lower_bound": {
            "min_U0_states": 3,
            "persistent_bits": 2,
            "reason": (
                "initial exterior is zero for all x0; x0=1 and x0=3 have the "
                "same observed left trace 1 and same initial environment state "
                "but different R final full observations (1 vs 3), so they "
                "cannot share a U0 state; left-0 group {0,2} is trace-separated "
                "from left-1 states, requiring a third U0 state"
            ),
        },
    }


def compare_profiles(quot: dict, arb: dict) -> dict:
    """Exact comparison in the shared lexicographic (max, sum, profile) objective."""
    qp = tuple(int(x) for x in quot["class_counts"])
    ap = tuple(int(x) for x in arb["class_counts"])
    q_cost = (max(qp), sum(qp), qp)
    a_cost = (max(ap), sum(ap), ap)
    return {
        "quotient_profile": list(qp),
        "arbitrary_profile": list(ap),
        "quotient_persistent_bits": ceil_log2(max(qp)),
        "arbitrary_persistent_bits": ceil_log2(max(ap)),
        "arbitrary_strictly_better": a_cost < q_cost,
        "persistent_bit_gap": ceil_log2(max(ap)) < ceil_log2(max(qp)),
    }
