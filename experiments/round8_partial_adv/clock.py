"""Fresh hidden clock / phase / bare-tick adversarial checks."""

from __future__ import annotations

from itertools import combinations, product
from typing import Any, Hashable

from .core import InterfaceProcess, ceil_log2, state_cost_profile, trace_language

# ---------------------------------------------------------------------------
# Explicit phase clock source cost conventions
# ---------------------------------------------------------------------------

def acyclic_phase_source(T: int) -> InterfaceProcess:
    """Unique phase trace prefixes up to T and quiescent at phase T."""
    alphabet = tuple(("phase", t) for t in range(T))
    trans = {(t, ("phase", t)): t + 1 for t in range(T)}
    return InterfaceProcess(
        name=f"acyclic_phase_source_T{T}",
        states=tuple(range(T + 1)),
        initial=(0,),
        alphabet=alphabet,
        transition=trans,
    )


def cyclic_phase_source(T: int) -> InterfaceProcess:
    """Cyclic phase source: T states, period T, no terminal state."""
    alphabet = tuple(("phase", t) for t in range(T))
    trans = {(t, ("phase", t)): (t + 1) % T for t in range(T)}
    return InterfaceProcess(
        name=f"cyclic_phase_source_T{T}",
        states=tuple(range(T)),
        initial=(0,),
        alphabet=alphabet,
        transition=trans,
    )


def phase_clock_cost_table(max_T: int = 8) -> dict[str, Any]:
    rows = []
    differences = []
    for T in range(1, max_T + 1):
        a = acyclic_phase_source(T)
        c = cyclic_phase_source(T)
        a_cost = state_cost_profile(a, T)
        c_cost = state_cost_profile(c, T)
        row = {
            "T": T,
            "acyclic_states": a_cost["states"],
            "acyclic_bits": a_cost["bits"],
            "acyclic_entries": a_cost["entries"],
            "cyclic_states": c_cost["states"],
            "cyclic_bits": c_cost["bits"],
            "cyclic_entries": c_cost["entries"],
            "bit_difference": a_cost["bits"] - c_cost["bits"],
        }
        rows.append(row)
        if a_cost["bits"] != c_cost["bits"]:
            differences.append(T)
    return {
        "rows": rows,
        "bit_difference_T": differences,
        "powers_of_two_below_max": [T for T in (1, 2, 4, 8) if T <= max_T],
    }


def search_min_acyclic_phase_source(T: int, max_states: int = 3) -> dict[str, Any]:
    """Bounded exhaustive search for a smaller fixed-sequence phase source.

    Checks deterministic processes with alphabet {phase_0..phase_{T-1}},
    initial state 0, exact phase-prefix trace language up to T, and
    quiescence at the endpoint after the unique length-T phase word.
    """
    alphabet = tuple(("phase", t) for t in range(T))
    required_prefixes = {
        tuple(("phase", i) for i in range(k)) for k in range(T + 1)
    }
    counts = {}
    for k in range(1, max_states + 1):
        opts = [None] + list(range(k))
        # all transition tables on alphabet, state 0 initial
        examined = 0
        for vals in product(opts, repeat=k * T):
            trans = {}
            idx = 0
            for s in range(k):
                for e in alphabet:
                    v = vals[idx]
                    idx += 1
                    if v is not None:
                        trans[(s, e)] = v
            p = InterfaceProcess("src", tuple(range(k)), (0,), alphabet, trans)
            examined += 1
            if trace_language(p, T) != required_prefixes:
                continue
            # Endpoint after unique phase sequence must be quiescent.
            s = 0
            ok_path = True
            for e in alphabet:
                if (s, e) in trans:
                    s = trans[(s, e)]
                else:
                    ok_path = False
                    break
            if ok_path and not p.enabled(s):
                counts[str(k)] = examined
                return {
                    "T": T,
                    "min_states": k,
                    "bits": ceil_log2(k),
                    "examined": examined,
                }
        counts[str(k)] = examined
    return {
        "T": T,
        "min_states": None,
        "counts_no_hit": counts,
        "searched_up_to": max_states,
        "construction_states": T + 1,
        "construction_bits": ceil_log2(T + 1),
    }


# ---------------------------------------------------------------------------
# Phase recovery under partial observation
# ---------------------------------------------------------------------------

def phase_partial_observation_witness() -> dict[str, Any]:
    """Full-observation residual width 2 collapses to 1 under hidden outputs.

    Source Mealy: states S0,S1, inputs {0,1}; S0 outputs 0 and moves to S0
    on input 0 / S1 on input 1; S1 outputs 1 on both inputs and self-loops.
    Horizon 2.  Full observation distinguishes S0/S1 at layer 1 (q=2,
    minimum time-invariant states 2).  Under the observation map that sends
    both raw outputs to a single observed symbol O, every observed residual
    is identical (q_obs=1, minimum 1).  A fixed-sequence phase clock does not
    restore the full-observation lower bound: its one-state phase-tagged
    region can enable both raw output events (same observed symbol), while
    the full-observation phase-tagged region needs at least two states.
    """
    from .core import InterfaceProcess, compose, Bus

    # Source open-loop raw output functions for all input words length <= 2.
    def source_out(a0, a1=None):
        b0 = 0
        s = 0 if a0 == 0 else 1
        b1 = 0 if s == 0 else 1
        return (b0,) if a1 is None else (b0, b1)

    # Exact layered observed-residual counts for the source at horizon T=2.
    inputs = (0, 1)
    trans = {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 1}
    out = {(0, 0): 0, (0, 1): 0, (1, 0): 1, (1, 1): 1}

    def residual_counts(obs_map):
        def sig(s, rem):
            if rem == 0:
                return ()
            return tuple(
                (a, obs_map[out[(s, a)]], sig(trans[(s, a)], rem - 1))
                for a in inputs
            )

        layers = [{0}, {trans[(0, a)] for a in inputs}, {1}]
        counts = []
        for t, layer in enumerate(layers):
            counts.append(len({sig(s, 2 - t) for s in layer}))
        return counts

    q_full_layers = residual_counts({0: 0, 1: 1})
    q_partial_layers = residual_counts({0: "O", 1: "O"})
    q_full = max(q_full_layers[:2])
    q_partial = max(q_partial_layers[:2])

    def make_region(T, states, transitions):
        alphabet = tuple(
            (t, a, b) for t in range(T) for a in (0, 1) for b in (0, 1)
        )
        return InterfaceProcess(
            "phase_region",
            tuple(range(states)),
            (0,),
            alphabet,
            transitions,
        )

    # Full observation: 2 region states u0, u1.
    # phase 0: u0 --(0,a,0)--> u0 if a=0 else u1 (phase 1 state depends on input)
    # phase 1: u0 --(1,a,0)--> u0; u1 --(1,a,1)--> u1
    full_trans = {}
    for a in (0, 1):
        full_trans[(0, (0, a, 0))] = 0 if a == 0 else 1
        full_trans[(0, (1, a, 0))] = 0
        full_trans[(1, (1, a, 1))] = 1
    full_region = make_region(2, 2, full_trans)

    # Partial observation: 1 state, phase 0 and phase1 events both enabled
    # with a single raw output choice (obs constant); both raw choices could
    # also be enabled and project identically.
    part_trans = {}
    for a in (0, 1):
        part_trans[(0, (0, a, 0))] = 0
        part_trans[(0, (1, a, 0))] = 0
        part_trans[(0, (1, a, 1))] = 0
    part_region = make_region(2, 1, part_trans)

    # Brute-force verify no 1-state phase region matches full raw outputs.
    # Build all 1-state regions: for each (t,a) choose a nonempty subset of
    # raw outputs enabled; at t=0 only b=0 is required; at t=1 for input 0
    # history b=0 required, input 1 history b=1 required.  Because states=1,
    # transitions all self; check the set of enabled raw outputs at phase 1
    # per input cannot satisfy both histories if only one output allowed.
    one_state_full_ok = []
    # Enumerate output subsets per (t,a): 3 choices nonempty subsets of {0,1}
    choices = [frozenset(s) for r in (1, 2) for s in combinations((0, 1), r)]
    for assign in product(choices, repeat=4):
        # assign[(t*2+a)] outputs enabled
        # full-observation deterministic replacement requires exactly source
        # output for each history, so all enabled outputs at a reached state
        # for a given (t,a) must be the same across histories.  Check by
        # simulating both histories.
        ok = True
        for a0 in (0, 1):
            for a1 in (0, 1):
                seq = source_out(a0, a1)
                for t, a in ((0, a0), (1, a1)):
                    if seq[t] not in assign[t * 2 + a]:
                        ok = False
                    if len(assign[t * 2 + a]) > 1:
                        ok = False
                if not ok:
                    break
            if not ok:
                break
        if ok:
            one_state_full_ok.append(assign)

    # Partial observation brute: any nonempty output subset per (t,a) yields
    # the constant observed trace; verify all observed traces equal under obs.
    obs = {b: "O" for b in (0, 1)}
    # Projected traces from full/partial region with the phase clock/bus are
    # directly checked as explicit event-word sets.
    full_lang = set()
    for a0 in (0, 1):
        for a1 in (0, 1):
            seq = source_out(a0, a1)
            full_lang.add(((0, a0, seq[0]), (1, a1, seq[1])))
    # Check explicit full region realizes those event traces (phase 0 state 0
    # -> phase 1 state determined by a0 -> event (1,a1,seq[1])).
    realized_full = set()
    for a0 in (0, 1):
        e0 = (0, a0, 0)
        s1 = full_region.transition[(0, e0)]
        for a1 in (0, 1):
            for b in (0, 1):
                if (s1, (1, a1, b)) in full_region.transition:
                    realized_full.add((e0, (1, a1, b)))
    realized_partial = set()
    for a0 in (0, 1):
        for b0 in (0, 1):
            if (0, (0, a0, b0)) not in part_region.transition:
                continue
            for a1 in (0, 1):
                for b1 in (0, 1):
                    if (0, (1, a1, b1)) in part_region.transition:
                        realized_partial.add(((0, a0, b0), (1, a1, b1)))

    def project_single_obs(events):
        # deletes phase/input coordinates, except HIDDEN observation map would
        # project all events to one symbol; observed length 2 constant.
        return tuple("O" for _ in events)

    return {
        "q_full_layers": q_full_layers,
        "q_partial_layers": q_partial_layers,
        "q_full_observation": q_full,
        "q_partial_observation": q_partial,
        "full_region_states": len(full_region.states),
        "partial_region_states": len(part_region.states),
        "full_realized_event_traces": len(realized_full),
        "full_source_event_traces": len(full_lang),
        "full_region_exact": realized_full == full_lang,
        "full_region_one_state_candidates": len(one_state_full_ok),
        "partial_region_realized_traces": len(realized_partial),
        "partial_observed_length2_traces": sorted(
            {project_single_obs(w) for w in realized_partial}
        ),
        "partial_observed_language": sorted(
            {()}
            | {tuple("O" for _ in range(k)) for k in (1, 2)}
            if realized_partial
            else {()}
        ),
    }


# ---------------------------------------------------------------------------
# Hidden tick / bare tick bounded checks
# ---------------------------------------------------------------------------

def hidden_tick_bounded_search(T: int = 3) -> dict[str, Any]:
    """Bounded search: can a hidden local tick beat the chain's N_T states?

    Source observed behaviour for singleton input and horizon T=3 is the
    single output word 0,0,1 (prefixes ε, 0, 00, 001).  Region alphabet is
    {(io,0),(io,1),tick}; observation hides tick.  An open-loop driver counts
    IO events up to T; tick events may occur in between and stutter the
    driver.  Exhaustive search over k=1,2 states shows no matching region,
    while the 3-state source itself (without tick) matches.
    """
    if T != 3:
        raise ValueError("fixed T=3 witness")
    events = (("io", 0), ("io", 1), "tick")
    target = {(), ("O0",), ("O0", "O0"), ("O0", "O0", "O1")}
    obs_label = {"tick": None, ("io", 0): "O0", ("io", 1): "O1"}

    def product_language(trans, k):
        from collections import deque

        seen = {(0, 0, ())}
        dq = deque([(0, 0, ())])
        lang = {()}
        while dq:
            t, s, seq = dq.popleft()
            if (s, "tick") in trans:
                ns = trans[(s, "tick")]
                if (t, ns, seq) not in seen:
                    seen.add((t, ns, seq))
                    dq.append((t, ns, seq))
            if t < T:
                for e in (("io", 0), ("io", 1)):
                    if (s, e) in trans:
                        ns = trans[(s, e)]
                        nseq = seq + (obs_label[e],)
                        if (t + 1, ns, nseq) not in seen:
                            seen.add((t + 1, ns, nseq))
                            dq.append((t + 1, ns, nseq))
            lang.add(seq)
        return lang

    result: dict[str, Any] = {"T": T, "matches_by_states": {}}
    for k in (1, 2):
        opts = [None] + list(range(k))
        examined = 0
        matches = 0
        example = None
        for vals in product(opts, repeat=k * len(events)):
            trans = {}
            idx = 0
            for s in range(k):
                for e in events:
                    v = vals[idx]
                    idx += 1
                    if v is not None:
                        trans[(s, e)] = v
            examined += 1
            if product_language(trans, k) == target:
                matches += 1
                if example is None:
                    example = {repr(key): val for key, val in trans.items()}
        result["matches_by_states"][str(k)] = {
            "examined": examined,
            "matches": matches,
            "example": example,
        }
    # Explicit 3-state source without tick matches the target under the same
    # driver (state selects the raw output event).
    source_trans = {
        (0, ("io", 0)): 1,
        (1, ("io", 0)): 2,
        (2, ("io", 1)): 2,
    }
    result["explicit_source_matches"] = product_language(source_trans, 3) == target
    return result


def bare_tick_relabeling_check() -> dict[str, Any]:
    """Bundled bare tick is a constant coordinate relabeling, not a clock.

    On interface processes with events (tick,a,b) where tick is constant, the
    map to (a,b) preserves trace lengths/tree structure and reachable states.
    Verified on the 3-state chain witness (row 001) for both alphabets.
    """
    base = InterfaceProcess(
        "chain3",
        (0, 1, 2),
        (0,),
        (("io", 0), ("io", 1)),
        {
            (0, ("io", 0)): 1,
            (1, ("io", 0)): 2,
            (2, ("io", 1)): 2,
        },
    )
    relabeled = InterfaceProcess(
        "chain3_tick",
        (0, 1, 2),
        (0,),
        (("tick", "io", 0), ("tick", "io", 1)),
        {
            (0, ("tick", "io", 0)): 1,
            (1, ("tick", "io", 0)): 2,
            (2, ("tick", "io", 1)): 2,
        },
    )
    h = 5
    def eras(w):
        return tuple(e[1:] for e in w)
    l1 = {eras(w) for w in trace_language(relabeled, h)}
    l0 = trace_language(base, h)
    return {
        "base_trace_count": len(l0),
        "relabeled_trace_count": len(l1),
        "trace_bijection": l0 == l1,
        "base_profile": state_cost_profile(base, h),
        "relabeled_profile": state_cost_profile(relabeled, h),
        "profiles_equal": state_cost_profile(base, h) == state_cost_profile(relabeled, h),
    }
