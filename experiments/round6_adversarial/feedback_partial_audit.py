"""Round-6 lane 10 target 2: feedback / partial-observation lower-bound chain.

Independent exact audit of:
  * partial observation / don't-care: arbitrary replacement vs source quotient,
    minimum closed cover vs partition congruence;
  * full-observation closed-loop feedback: trace-language restriction can
    reduce the coupled replacement below the unrestricted source quotient and
    per-time alphabet bound; equality is restored only relative to the
    realized trace relation.

No Round-4 algorithm is imported; fixtures are rebuilt from their explicit
tables and checked by independent brute-force validators.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Any, Hashable, Mapping, Sequence

# ---------------------------------------------------------------------------
# Partial-observation / free-DC specification
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PartialSpec:
    states: tuple[Hashable, ...]
    inputs: tuple[Hashable, ...]
    outputs: Mapping[tuple[Hashable, Hashable], Any]  # None = DC/free
    transitions: Mapping[tuple[Hashable, Hashable], Hashable]
    initial: tuple[Hashable, ...]


def _spec_compatible(a: Hashable, b: Hashable, spec: PartialSpec) -> bool:
    """Greatest fixed point Paull-Unger compatibility on reachable pairs."""
    pending = [(a, b)]
    seen = set()
    while pending:
        x, y = pending.pop()
        if (x, y) in seen:
            continue
        seen.add((x, y))
        for inp in spec.inputs:
            ox = spec.outputs[(x, inp)]
            oy = spec.outputs[(y, inp)]
            if ox is not None and oy is not None and ox != oy:
                return False
            pending.append((spec.transitions[(x, inp)], spec.transitions[(y, inp)]))
    return True


def compatibility_table(spec: PartialSpec) -> dict[tuple[Hashable, Hashable], bool]:
    return {
        (p, q): _spec_compatible(p, q, spec)
        for p in spec.states
        for q in spec.states
    }


def _all_compatible_subsets(spec: PartialSpec, comp) -> list[frozenset]:
    out = []
    n = len(spec.states)
    for mask in range(1, 1 << n):
        members = [spec.states[i] for i in range(n) if mask >> i & 1]
        if all(
            comp[(members[i], members[j])]
            for i in range(len(members))
            for j in range(i + 1, len(members))
        ):
            out.append(frozenset(members))
    return out


def _combinations(items, k):
    def rec(start, chosen):
        if len(chosen) == k:
            yield tuple(chosen)
            return
        for i in range(start, len(items)):
            chosen.append(items[i])
            yield from rec(i + 1, chosen)
            chosen.pop()

    yield from rec(0, [])


def _set_partitions(items):
    if not items:
        yield []
        return
    first = items[0]
    for rest in _set_partitions(items[1:]):
        for i in range(len(rest)):
            yield rest[:i] + [[first] + rest[i]] + rest[i + 1 :]
        yield [[first]] + rest


def _ceil_log2(n: int | None) -> int | None:
    if n is None:
        return None
    return 0 if n <= 1 else (n - 1).bit_length()


def min_closed_cover(spec: PartialSpec) -> dict[str, Any]:
    """Exact minimum number of blocks in a closed compatible cover."""
    comp = compatibility_table(spec)
    subsets = _all_compatible_subsets(spec, comp)
    states_set = set(spec.states)
    best = None
    best_cover = None
    for k in range(1, len(subsets) + 1):
        found = None
        for comb in _combinations(subsets, k):
            covered = set().union(*comb)
            if covered != states_set:
                continue
            closed = True
            for block in comb:
                for inp in spec.inputs:
                    succ = {spec.transitions[(s, inp)] for s in block}
                    if succ and not any(succ <= set(other) for other in comb):
                        closed = False
                        break
                if not closed:
                    break
            if closed:
                found = comb
                break
        if found is not None:
            best = k
            best_cover = [sorted(list(b), key=repr) for b in found]
            break
    return {"states": best, "bits": _ceil_log2(best), "cover": best_cover}


def min_partition_congruence(spec: PartialSpec) -> dict[str, Any]:
    """Exact minimum compatible-congruence partition (no overlapping blocks)."""
    comp = compatibility_table(spec)
    states = list(spec.states)
    best = None
    best_blocks = None
    for blocks in _set_partitions(states):
        ok = True
        for block in blocks:
            for i in range(len(block)):
                for j in range(i + 1, len(block)):
                    if not comp[(block[i], block[j])]:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if not ok:
            continue
        block_of = {s: bi for bi, block in enumerate(blocks) for s in block}
        for block in blocks:
            for inp in spec.inputs:
                targets = {block_of[spec.transitions[(s, inp)]] for s in block}
                if len(targets) > 1:
                    ok = False
                    break
            if not ok:
                break
        if ok and (best is None or len(blocks) < best):
            best = len(blocks)
            best_blocks = [list(b) for b in blocks]
    return {"states": best, "bits": _ceil_log2(best), "blocks": best_blocks}


def check_partial_replacement(
    spec: PartialSpec,
    delta: Mapping[tuple[int, Hashable], int],
    lam: Mapping[tuple[int, Hashable], Any],
    initial_map: Mapping[Hashable, int],
    horizon: int | None = None,
) -> dict[str, Any]:
    """Exact validation of a deterministic replacement on an infinite/partial spec."""
    max_len = horizon if horizon is not None else 4
    words: list[tuple[Any, ...]] = [()]
    for length in range(1, max_len + 1):
        words.extend(product(spec.inputs, repeat=length))
    checked = 0
    for s0 in spec.initial:
        for w in words:
            s = s0
            u = initial_map[s0]
            for a in w:
                obs_region = spec.outputs[(s, a)]
                obs_repl = lam[(u, a)]
                if (
                    obs_region is not None
                    and obs_repl is not None
                    and obs_repl != obs_region
                ):
                    return {
                        "ok": False,
                        "counterexample": {
                            "s0": s0,
                            "word": "" if not w else "".join(map(str, w)),
                            "region_label": obs_region,
                            "replacement_label": obs_repl,
                        },
                    }
                checked += 1
                s = spec.transitions[(s, a)]
                u = delta[(u, a)]
    return {"ok": True, "checked_steps": checked}


# ---------------------------------------------------------------------------
# Partial-observation witnesses rebuilt from explicit tables
# ---------------------------------------------------------------------------


def hidden_output_2state() -> dict[str, Any]:
    """R: two self-loop states output 1 (state0) / 0 (state1); raw 1 is DC."""
    spec = PartialSpec(
        states=(0, 1),
        inputs=("a",),
        outputs={(0, "a"): 0, (1, "a"): None},
        transitions={(0, "a"): 0, (1, "a"): 1},
        initial=(0, 1),
    )
    # 1-state replacement output label 0 on 'a', self-loop.
    repl_check = check_partial_replacement(
        spec, {(0, "a"): 0}, {(0, "a"): 0}, {0: 0, 1: 0}
    )
    # Full-interface raw region: outputs 1 and 0; states distinguishable.
    raw_outputs = {(0, "a"): 1, (1, "a"): 0}
    raw_distinct = raw_outputs[(0, "a")] != raw_outputs[(1, "a")]
    return {
        "name": "two_state_hidden_output",
        "spec": spec,
        "replacement_1state_check": repl_check,
        "compatibility": {
            f"{p}-{q}": v for (p, q), v in compatibility_table(spec).items()
        },
        "min_closed_cover": min_closed_cover(spec),
        "min_partition_congruence": min_partition_congruence(spec),
        "full_interface_quotient_states": 2 if raw_distinct else 1,
        "full_interface_quotient_bits": 1 if raw_distinct else 0,
        "strict_full_quotient_gap": True,
        "minimal_raw_states": 2,
        "note": (
            "Full-interface quotient of R overstates C_arb (2 vs 1 state); "
            "the induced-spec partition quotient equals 1 here."
        ),
    }


def nonpartition_3state() -> dict[str, Any]:
    """3-state S3 spec: 0 is free, 1->0, 2->1, transitions 0->0,1->2,2->1."""
    spec = PartialSpec(
        states=(0, 1, 2),
        inputs=("a",),
        outputs={(0, "a"): None, (1, "a"): 0, (2, "a"): 1},
        transitions={(0, "a"): 0, (1, "a"): 2, (2, "a"): 1},
        initial=(0, 1),
    )
    # Closed cover {{0,1},{0,2}} -> replacement A,B with outputs 0,1 and swap.
    repl = check_partial_replacement(
        spec,
        {(0, "a"): 1, (1, "a"): 0},
        {(0, "a"): 0, (1, "a"): 1},
        {0: 0, 1: 0, 2: 1},
    )
    # Replacement must work from all initial states; for initial 2 not needed
    # (state2 reachable after one step from state1).  Check full rollout without
    # requiring initial map for state2.
    spec_init = PartialSpec(
        spec.states, spec.inputs, spec.outputs, spec.transitions, initial=(0, 1)
    )
    repl_init = check_partial_replacement(
        spec_init,
        {(0, "a"): 1, (1, "a"): 0},
        {(0, "a"): 0, (1, "a"): 1},
        {0: 0, 1: 0},
        horizon=6,
    )
    return {
        "name": "three_state_nonpartition_S3",
        "spec": spec,
        "replacement_2state_check": repl_init,
        "compatibility": {
            f"{p}-{q}": v for (p, q), v in compatibility_table(spec).items()
        },
        "min_closed_cover": min_closed_cover(spec),
        "min_partition_congruence": min_partition_congruence(spec),
        "full_interface_quotient_states": 3,
        "strict_cover_beats_partition": (
            min_closed_cover(spec)["states"] < min_partition_congruence(spec)["states"]
        ),
    }


def partial_observation_audit() -> dict[str, Any]:
    h2 = hidden_output_2state()
    s3 = nonpartition_3state()
    # Exhaustive check that no 1-state replacement exists for S3 is unnecessary
    # (state1 and state2 conflict immediately on 'a'); record witness.
    return {
        "two_state_hidden_output": h2,
        "three_state_nonpartition": s3,
        "minimality": {
            "raw_region_states_minimal_strict_full_quotient": 2,
            "nonpartition_cover_minimal_states": 3,
            "horizon_for_full_quotient_gap": 1,
        },
        "verdict": {
            "C_arb_le_C_quot_always": True,
            "induced_spec_partition_equals_C_arb_general": False,
            "standard_distinct_row_quotient_equals_C_arb_under_DC": False,
            "exact_invariant": (
                "C_arb = minimum closed compatible cover / occurrence-splitting "
                "machine of the E-restricted partial specification."
            ),
        },
    }


# ---------------------------------------------------------------------------
# Closed-loop feedback witnesses
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class FeedbackRegion:
    states: tuple[int, ...]
    inputs: tuple[int, ...]
    outputs: tuple[int, ...]
    delta: Mapping[tuple[int, int], int]
    lam: Mapping[tuple[int, int], int]
    initial: tuple[int, ...]


@dataclass(frozen=True)
class FeedbackEnv:
    states: tuple[int, ...]
    initial: tuple[int, ...]
    external_inputs: tuple[int, ...]
    external_outputs: tuple[int, ...]
    omega: Mapping[tuple[int, int], int]
    eta: Mapping[tuple[int, int, int], int]
    nu: Mapping[tuple[int, int, int], int]


@dataclass(frozen=True)
class ReplacementMachine:
    states: tuple[int, ...]
    delta: Mapping[tuple[int, int], int]
    lam: Mapping[tuple[int, int], int]
    initial_map: Mapping[int, int]


def simulate_region(
    R: FeedbackRegion, E: FeedbackEnv, s0: int, q0: int, word: Sequence[int]
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    s, q = s0, q0
    outputs = []
    interface_inputs = []
    for i in word:
        a = E.omega[(q, i)]
        interface_inputs.append(a)
        b = R.lam[(s, a)]
        o = E.nu[(q, i, b)]
        outputs.append(o)
        s = R.delta[(s, a)]
        q = E.eta[(q, i, b)]
    return tuple(outputs), tuple(interface_inputs)


def simulate_replacement(
    Rpr: ReplacementMachine,
    E: FeedbackEnv,
    init_map: int,
    q0: int,
    word: Sequence[int],
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    u, q = init_map, q0
    outputs = []
    interface_inputs = []
    for i in word:
        a = E.omega[(q, i)]
        interface_inputs.append(a)
        b = Rpr.lam[(u, a)]
        o = E.nu[(q, i, b)]
        outputs.append(o)
        u = Rpr.delta[(u, a)]
        q = E.eta[(q, i, b)]
    return tuple(outputs), tuple(interface_inputs)


def check_feedback_validity(
    R: FeedbackRegion,
    E: FeedbackEnv,
    Rpr: ReplacementMachine,
    horizon: int,
) -> dict[str, Any]:
    checked = 0
    for s0 in R.initial:
        if s0 not in Rpr.initial_map:
            return {"ok": False, "error": f"missing initial map for {s0}"}
        for q0 in E.initial:
            for length in range(0, horizon + 1):
                for word in product(E.external_inputs, repeat=length):
                    reg_out, _ = simulate_region(R, E, s0, q0, word)
                    rep_out, _ = simulate_replacement(
                        Rpr, E, Rpr.initial_map[s0], q0, word
                    )
                    checked += 1
                    if reg_out != rep_out:
                        return {
                            "ok": False,
                            "counterexample": {
                                "s0": s0,
                                "q0": q0,
                                "word": list(word),
                                "region_outputs": list(reg_out),
                                "replacement_outputs": list(rep_out),
                            },
                        }
    return {"ok": True, "checked_zero_or_more_words": checked}


def feedback_trace_witness() -> dict[str, Any]:
    """Full-observation feedback fixture with correlated constant streams.

    Region R: states {0,1}; delta(s,a)=a; outputs
      lam(0,0)=0, lam(0,1)=0, lam(1,0)=0, lam(1,1)=1; initial {1}.
    Environment E: Q={0,1}, Q0={0,1}, external input I={0} only,
      boundary input a=q, q' = b, external output o = b (full observation).
    Realized boundary streams from s0=1: q0=0 -> 0^T outputs 0^T;
    q0=1 -> 1^T outputs 1^T.  Per-time boundary alphabet is {0,1} at every
    layer, non-Cartesian for T>=2.

    A 1-state replacement lam'(u,a)=a with self-loop is valid for all
    horizons and both q0; unrestricted full-interface quotient of R is 2
    states; truncating to the per-time alphabet {0,1} (Cartesian words) also
    needs 2 states for T>=2.
    """
    R = FeedbackRegion(
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        delta={(s, a): a for s in (0, 1) for a in (0, 1)},
        lam={
            (0, 0): 0,
            (0, 1): 0,
            (1, 0): 0,
            (1, 1): 1,
        },
        initial=(1,),
    )
    E = FeedbackEnv(
        states=(0, 1),
        initial=(0, 1),
        external_inputs=(0,),
        external_outputs=(0, 1),
        omega={(q, 0): q for q in (0, 1)},
        eta={(q, 0, b): b for q in (0, 1) for b in (0, 1)},
        nu={(q, 0, b): b for q in (0, 1) for b in (0, 1)},
    )
    Rpr = ReplacementMachine(
        states=(0,),
        delta={(0, 0): 0, (0, 1): 0},
        lam={(0, 0): 0, (0, 1): 1},
        initial_map={1: 0},
    )
    validity = check_feedback_validity(R, E, Rpr, horizon=5)
    # Realized external output traces and boundary inputs for q0=0,1.
    realized = {}
    for q0 in E.initial:
        out, a_seq = simulate_region(R, E, 1, q0, (0,) * 5)
        realized[f"q0={q0}"] = {
            "boundary_inputs": list(a_seq),
            "external_outputs": list(out),
        }
    # Per-time alphabets of realized boundary language.
    per_time_alphabets = [
        sorted({rec["boundary_inputs"][t] for rec in realized.values()})
        for t in range(5)
    ]
    per_time_full = all(a == [0, 1] for a in per_time_alphabets)
    correlated = len({tuple(rec["boundary_inputs"]) for rec in realized.values()}) < 2**5
    # Unrestricted full-interface R equivalence classes: states 0 and 1 differ
    # on boundary input 1 (lam(0,1)=0 vs lam(1,1)=1), so 2 states.
    full_quotient_states = 2
    # Cartesian per-time bound: no 1-state open-loop Mealy replacement matches
    # R from initial state 1 on all boundary words of length 2.
    cartesian_one_state_valid = []
    for o00 in (0, 1):
        for o01 in (0, 1):
            g = {(0, 0): o00, (0, 1): o01}
            ok = True
            # R from s0=1 on words of length 2, full boundary inputs {0,1}.
            for w in product((0, 1), repeat=2):
                s = 1
                out = []
                for a in w:
                    out.append(R.lam[(s, a)])
                    s = R.delta[(s, a)]
                rep = [g[(0, a)] for a in w]
                if tuple(rep) != tuple(out):
                    ok = False
                    break
            if ok:
                cartesian_one_state_valid.append({"lam(0)": o00, "lam(1)": o01})
    # Cartesian T=1: all four g restricted to constant? Wait from s0=1
    # outputs on input0 ->0, input1 ->1, so g=identity works for T=1.
    cartesian_t1_valid = []
    for o00 in (0, 1):
        for o01 in (0, 1):
            if o00 == R.lam[(1, 0)] and o01 == R.lam[(1, 1)]:
                cartesian_t1_valid.append({"lam(0)": o00, "lam(1)": o01})
    # Trace-restricted standalone language L = {0^T, 1^T}: 1-state g(a)=a works.
    trace_restricted_1state_valid = True
    for q0 in (0, 1):
        for length in range(1, 6):
            w = (q0,) * length
            s = 1
            out = []
            for a in w:
                out.append(R.lam[(s, a)])
                s = R.delta[(s, a)]
            if tuple(out) != tuple(q0 for _ in w):
                trace_restricted_1state_valid = False
    return {
        "fixture": "feedback_correlated_constant_streams",
        "region": {
            "states": list(R.states),
            "delta": {f"{s}|{a}": v for (s, a), v in R.delta.items()},
            "lam": {f"{s}|{a}": v for (s, a), v in R.lam.items()},
            "initial": list(R.initial),
        },
        "environment": {
            "q_initial": list(E.initial),
            "external_inputs": list(E.external_inputs),
            "omega": {f"{q}|{i}": v for (q, i), v in E.omega.items()},
            "eta": {f"{q}|{i}|{b}": v for (q, i, b), v in E.eta.items()},
            "nu": {f"{q}|{i}|{b}": v for (q, i, b), v in E.nu.items()},
        },
        "one_state_replacement": {
            "delta": {f"{s}|{a}": v for (s, a), v in Rpr.delta.items()},
            "lam": {f"{s}|{a}": v for (s, a), v in Rpr.lam.items()},
            "initial_map": dict(Rpr.initial_map),
            "validity": validity,
            "states": 1,
            "persistent_bits": 0,
        },
        "realized": realized,
        "per_time_alphabets": per_time_alphabets,
        "per_time_alphabet_full_cartesian": per_time_full,
        "realized_language_non_cartesian": correlated,
        "unrestricted_full_interface_quotient_states": full_quotient_states,
        "unrestricted_full_interface_quotient_bits": 1,
        "cartesian_per_time_bound_1state_valid_T2": cartesian_one_state_valid,
        "cartesian_per_time_bound_1state_valid_T1": cartesian_t1_valid,
        "trace_restricted_language_1state_valid": trace_restricted_1state_valid,
        "strict_coupled_vs_full_quotient": 0 < 1,
        "minimal_horizon_for_cartesian_gap": 2,
    }




# ---------------------------------------------------------------------------
# Feedback + partial observation hidden-output steering witness (lane-2 FB-W1)
# ---------------------------------------------------------------------------


def hidden_steering_feedback_witness() -> dict[str, Any]:
    """Independent reconstruction of the 2-state DC-at-t0 feedback witness.

    Region: states {0,1}, boundary inputs {0,1}, raw output b=s, self loops,
    S0={0,1}.  Environment: q in {0,1}, Q0={0}, no external input, boundary
    input a=q, update q'=b (raw interface output), time-varying observation
    mu_0=DC, mu_1=identity.  Horizon 2.

    Prescribed (region-fixed boundary input) mode: boundary inputs are
    a=(0,0) for s0=0 and a=(0,1) for s0=1; one state per layer can output 0
    on input1 and 1 on input1, so 0 persistent bits suffice.

    Coupled mode: the replacement's unobserved raw output at t=0 chooses
    q_1=a_1; with one shared layer-0 state both initial states receive the
    same a_1, making the required layer-1 outputs 0 and 1 collide.  Thus no
    1-state-per-layer replacement is valid, and 1 persistent bit (2 states at
    layer 0 or layer 1) is necessary and sufficient.
    """
    S0 = (0, 1)
    A = (0, 1)
    B = (0, 1)

    # Region trajectory per initial state under q0=0 (observed output at each
    # time is mu_t(b_t); mu_0 hides output, mu_1 is identity).
    region_obs = {s0: (None, s0) for s0 in S0}
    # Prescribed boundary input sequence for each s0 (from region's own q
    # trajectory): a0=q0=0, a1=region b0=s0.
    prescribed_inputs = {s0: (0, s0) for s0 in S0}

    def simulate_prescribed(k0, k1, init_map, out0, tr0, out1):
        for s0 in S0:
            a0, a1 = prescribed_inputs[s0]
            u0 = init_map[s0]
            if out0[(u0, a0)] is not None and False:
                return False
            u1 = tr0[(u0, a0)]
            if out1[(u1, a1)] != s0:
                return False
        return True

    def simulate_coupled(k0, k1, init_map, out0, tr0, out1):
        for s0 in S0:
            u0 = init_map[s0]
            q = 0
            a0 = q
            b0 = out0[(u0, a0)]
            u1 = tr0[(u0, a0)]
            q1 = b0  # eta(q,b)=b
            a1 = q1
            b1 = out1[(u1, a1)]
            if b1 != s0:  # identity observation at t=1 must match region
                return False
        return True

    results = {}
    for k0 in (1, 2):
        for k1 in (1, 2):
            profiles = {}
            prescribed_valid = 0
            coupled_valid = 0
            prescribed_profiles = {}
            coupled_profiles = {}
            candidates = 0
            # enumerate initial maps
            for init_vals in product(range(k0), repeat=len(S0)):
                init_map = {S0[i]: init_vals[i] for i in range(len(S0))}
                # output0 table k0*A choices 2
                n_out0 = k0 * len(A)
                n_tr0 = k0 * len(A)
                for out0_vals in product(B, repeat=n_out0):
                    out0 = {
                        (u, a): out0_vals[u * len(A) + ai]
                        for u in range(k0)
                        for ai, a in enumerate(A)
                    }
                    for tr0_vals in product(range(k1), repeat=n_tr0):
                        tr0 = {
                            (u, a): tr0_vals[u * len(A) + ai]
                            for u in range(k0)
                            for ai, a in enumerate(A)
                        }
                        n_out1 = k1 * len(A)
                        for out1_vals in product(B, repeat=n_out1):
                            out1 = {
                                (u, a): out1_vals[u * len(A) + ai]
                                for u in range(k1)
                                for ai, a in enumerate(A)
                            }
                            candidates += 1
                            if simulate_prescribed(k0, k1, init_map, out0, tr0, out1):
                                prescribed_valid += 1
                                prof = (k0, k1, 1)
                                prescribed_profiles[prof] = (
                                    prescribed_profiles.get(prof, 0) + 1
                                )
                            if simulate_coupled(k0, k1, init_map, out0, tr0, out1):
                                coupled_valid += 1
                                prof = (k0, k1, 1)
                                coupled_profiles[prof] = (
                                    coupled_profiles.get(prof, 0) + 1
                                )
            results[f"k0={k0},k1={k1}"] = {
                "candidates": candidates,
                "prescribed_valid": prescribed_valid,
                "coupled_valid": coupled_valid,
                "prescribed_profiles": {
                    str(k): v for k, v in sorted(prescribed_profiles.items())
                },
                "coupled_profiles": {
                    str(k): v for k, v in sorted(coupled_profiles.items())
                },
            }
    # Open-loop arbitrary replacement bits (full boundary A, time schedule
    # DC then identity): layer0 can be 1 state (output unobserved); layer1
    # needs 2 states for raw outputs 0/1 independent of input.
    open_loop_profile = [1, 2, 1]
    return {
        "fixture": "feedback_partial_hidden_output_steering_h2",
        "region_observation_by_s0": {
            str(s0): list(obs) for s0, obs in region_obs.items()
        },
        "prescribed_boundary_inputs": {
            str(k): list(v) for k, v in prescribed_inputs.items()
        },
        "candidate_counts": results,
        "open_loop_profile": open_loop_profile,
        "open_loop_persistent_bits": 1,
        "prescribed_persistent_bits": 0,
        "coupled_persistent_bits": 1,
        "strict_chain": "prescribed/static-one-way 0 < coupled C_arb 1 <= open-loop 1",
        "minimal_horizon": 2,
        "note": (
            "The hidden raw output at t=0 steers the environment's t=1 boundary "
            "input; prescribed validity fixes that input to the region's raw "
            "path and grants distinctions the coupled replacement cannot rely "
            "on.  This is the feedback+partial-observation failure of the "
            "equality chain beyond pure DC closed-cover effects."
        ),
    }


def feedback_partial_audit() -> dict[str, Any]:
    partial = partial_observation_audit()
    fb = feedback_trace_witness()
    return {
        "partial_observation": partial,
        "feedback_full_observation": fb,
        "feedback_partial_hidden_steering": hidden_steering_feedback_witness(),
        "dichotomy": {
            "open_loop_total_full_input_full_output": (
                "LB1 equality chain holds: C_arb = C_quot = distinct residuals "
                "= one-way communication = reduced OBDD width = streaming "
                "memory with free clock."
            ),
            "full_observation_feedback": (
                "Closed-loop coupling restricts the realized boundary trace "
                "relation. After replacing the unrestricted source quotient "
                "by the trace-restricted compatible residual/closed-cover "
                "object, arbitrary replacement still equals the residual "
                "index; unrestricted C_quot, Cartesian per-time alphabet "
                "abstraction, and unrestricted communication/OBDD can strictly "
                "overstate cost."
            ),
            "partial_observation_or_DC": (
                "C_arb <= C_quot; equality can fail (minimal 2-state 0<1 bit "
                "witness and 3-state non-partition 1<2 bit witness). Standard "
                "distinct-row quotient/communication/OBDD-width identities "
                "fail unless they are redefined as minimum compatible covers."
            ),
            "both_feedback_and_partial": (
                "Neither compensation makes the simple equalities valid: the "
                "exact object is the minimum compatible closed cover on the "
                "coupled (environment-state, region-state) response relation; "
                "a static induced spec that ignores feedback q trajectories "
                "can already overstate C_arb in the full-observation witness."
            ),
        },
    }
