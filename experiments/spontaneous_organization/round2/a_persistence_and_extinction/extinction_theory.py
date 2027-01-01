"""Exact finite extinction obstruction: analysis, bounds, and counterexamples.

Round-2 Program A, task A1.

The main mathematical inputs used by this module are elementary and exact:

1. For a finite state space S and finite action alphabet A, uniform selection
   over the enabled actions at a state gives every enabled event probability
   at least 1/M, where M is the maximum number of enabled events at any state.

2. If D is an absorbing extinction set, and from every state s there is an
   enabled path to D of length at most L, then a block of L consecutive steps
   reaches D with probability at least M^{-L}.  Hence, for every k >= 0,
   P_s(T > k L) <= (1 - M^{-L})^k and E_s[T] <= L M^L.

3. In the Lane-C symmetric model the rank R(s) = #active nodes + sum of edge
   lifetimes satisfies: R = 0 iff s = all-inactive/all-zero (the unique
   absorbing state); every enabled decay event lowers R by exactly 1; every
   enabled constructive event raises R by at least 1.  Hence every state has
   an enabled all-decay path of length R(s), and R(s) = dist(s, extinction)
   exactly.  With D = n + L m the bound (2) applies with L = D, and the
   fraction q(s) = (#enabled decay actions)/(#enabled actions) gives the
   sharper per-step progress probability q = min_{s != 0} q(s): every block of
   D steps reaches extinction with probability at least q^D.
"""
from __future__ import annotations

from collections import deque
from fractions import Fraction
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from extinction_model import Action, SymmetricModel

ZERO = Fraction(0)
ONE = Fraction(1)


def frac_dict(f: Fraction, with_decimal: bool = False) -> Dict[str, Any]:
    out: Dict[str, Any] = {
        "numerator": int(f.numerator),
        "denominator": int(f.denominator),
    }
    if with_decimal:
        out["decimal_approx"] = float(f)
    return out


def int_dict(x: int) -> Dict[str, Any]:
    """Exact integer plus compact size metadata; never truncates the integer."""
    return {
        "value": int(x),
        "bit_length": int(x).bit_length(),
        "decimal_digits": len(str(int(x))),
    }


def survival_table(model: SymmetricModel, horizons: Iterable[int]) -> List[Dict[str, Any]]:
    """Exact finite-horizon absorption/survival probabilities under uniform selection.

    Returns rows at every requested horizon h (and computes every intermediate
    horizon from 1 up to max(horizons)).  Probabilities are exact Fractions.
    A state in the support always has at least one enabled action and is not
    the extinction state.
    """
    horizons_set = sorted(set(int(h) for h in horizons))
    if not horizons_set or horizons_set[0] < 1:
        raise ValueError("horizons must be positive integers")
    max_h = horizons_set[-1]
    dist: Dict[Tuple[int, ...], Fraction] = {model.initial_state: ONE}
    absorbed = ZERO
    rows: List[Dict[str, Any]] = []
    for h in range(1, max_h + 1):
        nxt: Dict[Tuple[int, ...], Fraction] = {}
        for state, p in dist.items():
            enabled = model.enabled_actions(state)
            if not enabled:
                # Extinction is absorbing: carry mass as already absorbed.
                absorbed += p
                continue
            share = p / len(enabled)
            for k in enabled:
                nxt_state = model.step(state, model.actions[k])
                assert nxt_state is not None
                if model.is_extinction(nxt_state):
                    absorbed += share
                else:
                    nxt[nxt_state] = nxt.get(nxt_state, ZERO) + share
        dist = nxt
        survival = sum(dist.values(), ZERO)
        if h in horizons_set:
            rows.append(
                {
                    "horizon": h,
                    "absorbed_by_h": frac_dict(absorbed, with_decimal=True),
                    "survival_after_h": frac_dict(survival, with_decimal=True),
                    "support_size": len(dist),
                }
            )
    return rows


def exact_shortest_distances_to_extinction(model: SymmetricModel) -> Dict[Tuple[int, ...], int]:
    """Reverse BFS shortest enabled-event distance from every state to zero."""
    states = list(model.all_states())
    index = {s: i for i, s in enumerate(states)}
    reverse: List[List[int]] = [[] for _ in states]
    for s in states:
        i = index[s]
        for k in model.enabled_actions(s):
            ns = model.step(s, model.actions[k])
            assert ns is not None
            reverse[index[ns]].append(i)
    zero_i = index[model.zero_state]
    dist: Dict[int, int] = {zero_i: 0}
    q = deque([zero_i])
    while q:
        u = q.popleft()
        for v in reverse[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return {s: dist[index[s]] for s in states}


def forward_reachable(model: SymmetricModel, allowed_action_indices: Optional[Sequence[int]] = None,
                      start: Optional[Tuple[int, ...]] = None) -> Dict[Tuple[int, ...], int]:
    """Exact BFS distances in the enabled transition graph."""
    acts = tuple(range(len(model.actions))) if allowed_action_indices is None else tuple(allowed_action_indices)
    init = model.initial_state if start is None else tuple(start)
    dist: Dict[Tuple[int, ...], int] = {init: 0}
    q = deque([init])
    while q:
        s = q.popleft()
        d = dist[s]
        for k in acts:
            if not model.is_enabled(s, model.actions[k]):
                continue
            ns = model.step(s, model.actions[k])
            assert ns is not None
            if ns not in dist:
                dist[ns] = d + 1
                q.append(ns)
    return dist


def cross_check_against_round1_c(model: SymmetricModel) -> Dict[str, Any]:
    """Transition-by-transition check against frozen Round-1 lane-C c_world.

    Read-only import of ``c_world``; this function does not write to the
    frozen tree.  Returns exact action-name and transition-set agreement.
    """
    cw = __import__("extinction_model").load_round1_c_world()
    world = cw.build_world(n=model.n, kind=model.kind, L=model.L)
    names_world = set(world.events.keys())
    names_mine = set(model.action_index.keys())
    mismatches = 0
    checks = 0
    examples: List[Dict[str, Any]] = []
    for s in model.all_states():
        for a in model.actions:
            checks += 1
            mine = model.step(s, a)
            theirs = cw.apply_event(world, s, a.name)
            if mine != theirs:
                mismatches += 1
                if len(examples) < 5:
                    examples.append(
                        {
                            "state": list(s),
                            "action": a.name,
                            "independent": None if mine is None else list(mine),
                            "round1_c_world": None if theirs is None else list(theirs),
                        }
                    )
    return {
        "round1_c_world_source": "experiments/spontaneous_organization/lanes/c_self_maintenance/c_world.py",
        "action_name_sets_equal": names_world == names_mine,
        "action_count": len(names_mine),
        "state_action_checks": checks,
        "transition_mismatches": mismatches,
        "mismatch_examples": examples,
        "all_transitions_match": mismatches == 0 and names_world == names_mine,
    }


def analyze_model(model: SymmetricModel, cross_check: bool = True) -> Dict[str, Any]:
    """Exhaustive exact extinction-obstruction analysis for one finite model."""
    states = list(model.all_states())
    state_index = {s: i for i, s in enumerate(states)}
    n_states = len(states)
    if n_states != model.state_size:
        raise AssertionError("state enumeration size mismatch")

    rank_max = 0
    rank_values = [model.rank(s) for s in states]
    rank_max = max(rank_values)
    rank_distribution: Dict[str, int] = {}
    enabled_count_distribution: Dict[str, int] = {}
    max_enabled = 0
    min_enabled_nonzero: Optional[int] = None
    min_decay_fraction = ONE
    min_decay_fraction_states: List[List[int]] = []
    max_decay_fraction = ZERO
    no_enabled_states: List[Tuple[int, ...]] = []
    no_decay_enabled_nonzero: List[Tuple[int, ...]] = []
    bad_decay_rank_descent = 0
    bad_constructive_rank_ascent = 0
    decay_events_enabled = 0
    constructive_events_enabled = 0
    canonical_decay_word_checks = 0
    canonical_decay_word_mismatches = 0
    all_enabled_transitions = 0
    all_transitions_inside_state_space = 0
    rank_distribution.update({str(r): rank_values.count(r) for r in sorted(set(rank_values))})

    # Exact transition/rank checks over the full state-action graph.
    for s in states:
        rank = model.rank(s)
        enabled = model.enabled_actions(s)
        decay = model.enabled_actions(s, decay_only=True)
        e = len(enabled)
        d = len(decay)
        enabled_count_distribution[str(e)] = enabled_count_distribution.get(str(e), 0) + 1
        max_enabled = max(max_enabled, e)
        if e == 0:
            no_enabled_states.append(s)
        elif min_enabled_nonzero is None or e < min_enabled_nonzero:
            min_enabled_nonzero = e
        if rank > 0 and d == 0:
            no_decay_enabled_nonzero.append(s)
        if rank > 0 and e > 0:
            q = Fraction(d, e)
            if q < min_decay_fraction:
                min_decay_fraction = q
                min_decay_fraction_states = [list(s)]
            elif q == min_decay_fraction:
                if len(min_decay_fraction_states) < 20:
                    min_decay_fraction_states.append(list(s))
            if q > max_decay_fraction:
                max_decay_fraction = q
        for k in enabled:
            action = model.actions[k]
            ns = model.step(s, action)
            all_enabled_transitions += 1
            if ns is not None and ns in state_index:
                all_transitions_inside_state_space += 1
            if action.is_decay:
                decay_events_enabled += 1
                if ns is None or model.rank(ns) != rank - 1:
                    bad_decay_rank_descent += 1
            else:
                constructive_events_enabled += 1
                if ns is None or model.rank(ns) <= rank:
                    bad_constructive_rank_ascent += 1
        # Canonical all-active-decay word: decay every active node, then all
        # positive edge lifetimes to zero.  Every event in the word must be
        # enabled and the final state must be the unique zero state.
        word = model.all_decay_word(s)
        canonical_decay_word_checks += 1
        mid = s
        word_ok = len(word) == rank
        for name in word:
            action = model.actions[model.action_index[name]]
            ns = model.step(mid, action)
            if ns is None:
                word_ok = False
                break
            mid = ns
        if mid != model.zero_state:
            word_ok = False
        if not word_ok:
            canonical_decay_word_mismatches += 1

    # Graph reachability / distances.
    forward = forward_reachable(model)
    reverse_dist = exact_shortest_distances_to_extinction(model)
    all_reach_zero = len(reverse_dist) == n_states
    max_distance_to_zero = max(reverse_dist.values())
    rank_equals_distance = all(reverse_dist[s] == model.rank(s) for s in states)
    unique_absorbing = len(no_enabled_states) == 1 and no_enabled_states[0] == model.zero_state
    reachable_from_seed = len(forward) == n_states

    # Exact bound quantities:
    # (a) general accessibility/decay path bound, using path length D and per
    #     step at least 1/M.
    # (b) decay-fraction bound, using q = min d(s)/e(s) per step and rank D.
    D = rank_max
    M = max_enabled
    p_general = Fraction(1, M ** D)
    E_general = Fraction(D * (M ** D), 1)
    p_decay = min_decay_fraction ** D
    E_decay = Fraction(D, 1) / p_decay
    # General finite-state accessibility bound using |S|-1 as max simple-path
    # length (not expanded here; recorded as an expression for comparison).
    general_state_count_expression = (
        f"P_s(T > k*{n_states - 1}) <= (1 - {M}^(-{n_states - 1}))^k ; "
        f"E_s[T] <= {n_states - 1} * {M}^{n_states - 1}"
    )

    # Exact finite-horizon survival/absorption through D and 2D.
    horizons = list(range(1, D + 1)) + [2 * D]
    surv = survival_table(model, horizons)
    surv_by_h = {row["horizon"]: row for row in surv}

    # Model-level exact checks required by the obstruction theorem.
    checks = {
        "state_count_equals_formula": n_states == 2 ** model.n * (model.L + 1) ** model.m,
        "unique_absorbing_state_is_zero": unique_absorbing,
        "all_states_reachable_from_single_seed": reachable_from_seed,
        "all_states_reach_zero_in_reverse_graph": all_reach_zero,
        "rank_zero_iff_extinction": all(
            (model.rank(s) == 0) == model.is_extinction(s) for s in states
        ),
        "nonzero_state_always_has_enabled_decay": len(no_decay_enabled_nonzero) == 0,
        "every_enabled_decay_lowers_rank_by_one": bad_decay_rank_descent == 0,
        "every_enabled_constructive_raises_rank": bad_constructive_rank_ascent == 0,
        "canonical_all_decay_word_valid_for_every_state": canonical_decay_word_mismatches == 0,
        "rank_equals_shortest_distance_to_extinction": rank_equals_distance,
        "rank_max_equals_n_plus_Lm": D == model.n + model.L * model.m,
        "max_enabled_equals_n_plus_2m": M == model.n + 2 * model.m,
        "all_enabled_transitions_stay_in_state_space": (
            all_enabled_transitions == all_transitions_inside_state_space
        ),
        "survival_at_D_within_decay_bound": (
            Fraction(surv_by_h[D]["survival_after_h"]["numerator"],
                     surv_by_h[D]["survival_after_h"]["denominator"])
            <= ONE - p_decay
        ),
        "survival_at_D_within_general_bound": (
            Fraction(surv_by_h[D]["survival_after_h"]["numerator"],
                     surv_by_h[D]["survival_after_h"]["denominator"])
            <= ONE - p_general
        ),
        "survival_at_2D_within_block_bound_squared": (
            Fraction(surv_by_h[2 * D]["survival_after_h"]["numerator"],
                     surv_by_h[2 * D]["survival_after_h"]["denominator"])
            <= (ONE - p_decay) ** 2
        ),
    }

    # Initial state exact data.
    initial_enabled = [model.actions[k].name for k in model.enabled_actions(model.initial_state)]
    initial_decay = [model.actions[k].name for k in model.enabled_actions(model.initial_state, decay_only=True)]
    initial_immediate_extinction = (
        Fraction(len(initial_decay), len(initial_enabled)) if initial_enabled else ZERO
    )

    # Exact images/counts for key states: the max-rank state(s) and max-enabled.
    max_rank_states = [s for s in states if model.rank(s) == D]
    few_max_rank = [model.state_summary(s) | {"state": list(s)} for s in max_rank_states[:3]]
    max_enabled_states = [s for s in states if len(model.enabled_actions(s)) == M]
    few_max_enabled = [
        model.state_summary(s) | {"state": list(s)} for s in max_enabled_states[:3]
    ]

    out: Dict[str, Any] = {
        "model": {
            "n": model.n,
            "potential_kind": model.kind,
            "pairs": [list(p) for p in model.pairs],
            "m": model.m,
            "L": model.L,
            "action_count": len(model.actions),
            "action_count_formula_n_plus_5m": model.n + 5 * model.m,
            "state_count": n_states,
            "state_count_formula_2pow_n_times_Lplus1pow_m": 2 ** model.n * (model.L + 1) ** model.m,
            "initial_state": list(model.initial_state),
            "zero_state": list(model.zero_state),
            "action_kind_counts": {
                kind: sum(1 for a in model.actions if a.kind == kind)
                for kind in ("decay_node", "decay_edge", "grow", "conduct", "renew")
            },
        },
        "exhaustive": {
            "enabled_transitions_checked": all_enabled_transitions,
            "decay_events_enabled_checked": decay_events_enabled,
            "constructive_events_enabled_checked": constructive_events_enabled,
            "canonical_decay_word_checks": canonical_decay_word_checks,
            "canonical_decay_word_mismatches": canonical_decay_word_mismatches,
            "bad_decay_rank_descent": bad_decay_rank_descent,
            "bad_constructive_rank_ascent": bad_constructive_rank_ascent,
            "states_with_no_enabled_events": [list(s) for s in no_enabled_states],
            "states_with_nonzero_rank_no_enabled_decay": [
                list(s) for s in no_decay_enabled_nonzero[:5]
            ],
            "reachable_from_seed": len(forward),
            "all_states_reachable_from_seed": reachable_from_seed,
            "all_states_reach_zero": all_reach_zero,
            "max_shortest_distance_to_zero": max_distance_to_zero,
            "rank_equals_shortest_distance": rank_equals_distance,
            "rank_distribution": rank_distribution,
            "enabled_count_distribution": enabled_count_distribution,
        },
        "exact_parameters": {
            "D_rank_max": D,
            "D_formula_n_plus_Lm": model.n + model.L * model.m,
            "M_max_enabled": M,
            "M_formula_n_plus_2m": model.n + 2 * model.m,
            "min_enabled_count_nonzero": min_enabled_nonzero,
            "min_decay_fraction_q": frac_dict(min_decay_fraction, with_decimal=True),
            "min_decay_fraction_state_examples": min_decay_fraction_states,
            "max_decay_fraction": frac_dict(max_decay_fraction, with_decimal=True),
            "max_rank_state_examples": few_max_rank,
            "max_enabled_state_examples": few_max_enabled,
            "num_max_rank_states": len(max_rank_states),
            "num_max_enabled_states": len(max_enabled_states),
        },
        "bounds": {
            "general_accessibility_rank_path": {
                "formula": "P_s(T > k*D) <= (1 - M^(-D))^k ; E_s[T] <= D * M^D",
                "D": D,
                "M": M,
                "p_block": frac_dict(p_general, with_decimal=True),
                "expected_time_upper": int_dict(E_general.numerator),
            },
            "decay_fraction_sharpened": {
                "formula": "P_s(T > k*D) <= (1 - q^D)^k ; E_s[T] <= D / q^D",
                "D": D,
                "q": frac_dict(min_decay_fraction, with_decimal=True),
                "p_block": frac_dict(p_decay, with_decimal=True),
                "expected_time_upper": int_dict(E_decay.numerator),
            },
            "general_state_count_expression": general_state_count_expression,
            "improvement_ratio_general_over_sharpened": frac_dict(
                E_general / E_decay, with_decimal=True
            ),
        },
        "initial_state": {
            "state": list(model.initial_state),
            "summary": model.state_summary(model.initial_state),
            "enabled_actions": initial_enabled,
            "enabled_count": len(initial_enabled),
            "enabled_decay_actions": initial_decay,
            "enabled_decay_count": len(initial_decay),
            "immediate_extinction_probability": frac_dict(
                initial_immediate_extinction, with_decimal=True
            ),
        },
        "exact_survival_by_horizon": surv,
        "exact_survival_summary": {
            "horizons": horizons,
            "survival_at_D": surv_by_h[D]["survival_after_h"],
            "absorbed_by_D": surv_by_h[D]["absorbed_by_h"],
            "survival_at_2D": surv_by_h[2 * D]["survival_after_h"],
            "absorbed_by_2D": surv_by_h[2 * D]["absorbed_by_h"],
        },
        "checks": checks,
    }
    if cross_check:
        out["round1_c_cross_check"] = cross_check_against_round1_c(model)
    return out


def verify_k3_round1_finite_horizon() -> Dict[str, Any]:
    """Recompute the frozen Round-1 K3 L=2 uniform finite-horizon control."""
    model = SymmetricModel(3, "complete", 2)
    rows = survival_table(model, [1, 2, 3, 4])
    expected_absorbed = {
        1: Fraction(1, 3),
        2: Fraction(1, 3),
        3: Fraction(5, 9),
        4: Fraction(5, 9),
    }
    matches = {}
    for row in rows:
        h = row["horizon"]
        got = Fraction(
            row["absorbed_by_h"]["numerator"], row["absorbed_by_h"]["denominator"]
        )
        matches[str(h)] = got == expected_absorbed[h]
    return {
        "model": "n=3 complete K3 L=2 single seed",
        "round1_expected_absorbed_at_all_inactive_by_H": {
            str(k): frac_dict(v) for k, v in expected_absorbed.items()
        },
        "recomputed_rows": rows,
        "matches_frozen_round1_values": all(matches.values()),
        "per_horizon_match": matches,
    }


# ---------------------------------------------------------------------------
# Counterexamples delimiting the hypotheses
# ---------------------------------------------------------------------------

def no_decay_counterexample(model: SymmetricModel) -> Dict[str, Any]:
    """Finite model with spontaneous damage removed: extinction is inaccessible.

    Keeps the full finite state space and all constructive events
    (grow/conduct/renew), drops the decay events.  From the active single seed
    the zero state is unreachable and there are non-extinct absorbing states.
    """
    constructive = [k for k, a in enumerate(model.actions) if not a.is_decay]
    reachable = forward_reachable(model, constructive)
    zero_reachable = model.zero_state in reachable
    absorbing = [
        s
        for s in reachable
        if not any(model.is_enabled(s, model.actions[k]) for k in constructive)
    ]
    return {
        "hypothesis_failed": "accessibility of irreversible extinction (A)",
        "variant": "decay events absent / disabled (constructive events only)",
        "finite_state_space": model.state_size,
        "reachable_from_seed": len(reachable),
        "zero_reachable_from_seed": zero_reachable,
        "nonextinct_absorbing_state_count": len(absorbing),
        "nonextinct_absorbing_example": (
            {
                "state": list(absorbing[0]),
                "summary": model.state_summary(absorbing[0]),
                "enabled_constructive_actions": [
                    model.actions[k].name
                    for k in constructive
                    if model.is_enabled(absorbing[0], model.actions[k])
                ],
            }
            if absorbing
            else None
        ),
        "conclusion": (
            "Finite state space alone does not force absorption: with no decay, "
            "the zero state is unreachable from the active seed and the chain "
            "has a non-extinct closed/absorbing class."
        ),
    }


def adversarial_scheduler_cycle(model: SymmetricModel, pair_index: int = 0) -> Dict[str, Any]:
    """Explicit enabled 2-cycle avoiding extinction (uniform selection is needed).

    Start from the maximal closed collective: all nodes active, all edge
    lifetimes L.  Choose decay_edge_p (edge lifetime L -> L-1), then renew_p
    (both endpoints active and 0 < L-1 < L -> L); the state returns exactly to
    the start.  Repeating this enabled word forever never visits extinction.
    """
    n, m = model.n, model.m
    start = tuple([1] * n + [model.L] * m)
    label = f"{model.pairs[pair_index][0]}{model.pairs[pair_index][1]}"
    word = [f"decay_edge_{label}", f"renew_{label}"]
    cur = start
    steps = []
    ok = True
    for _ in range(2):
        for name in word:
            action = model.actions[model.action_index[name]]
            nxt = model.step(cur, action)
            if nxt is None:
                ok = False
                steps.append({"event": name, "enabled": False, "state": None})
                break
            enabled_count = len(model.enabled_actions(cur))
            steps.append(
                {
                    "event": name,
                    "enabled": True,
                    "from_state": list(cur),
                    "from_rank": model.rank(cur),
                    "enabled_count_at_from_state": enabled_count,
                    "to_state": list(nxt),
                    "to_rank": model.rank(nxt),
                }
            )
            cur = nxt
        if not ok:
            break
    cycle_returns = ok and cur == start
    ext = model.is_extinction(cur)
    # Exact probability that uniform selection follows this particular period
    # once (not necessary for the counterexample, recorded for context).
    one_period_prob = ONE
    if ok:
        one_period_prob = Fraction(1, len(model.enabled_actions(start))) * Fraction(
            1, len(model.enabled_actions(tuple(steps[1]["from_state"])))
        )
    return {
        "hypothesis_failed": "uniform/positive non-vanishing selection of enabled events (P)",
        "start_state": list(start),
        "start_summary": model.state_summary(start),
        "word": word,
        "all_events_enabled": ok,
        "two_step_cycle_returns_to_start": cycle_returns,
        "ever_extinct": ext,
        "steps": steps,
        "exact_uniform_probability_of_one_period": frac_dict(one_period_prob, with_decimal=True),
        "uniform_probability_of_repeating_forever": "0 (product of positive factors <1)",
        "conclusion": (
            "A deterministic scheduler can select enabled events forever without "
            "extinction; accessibility of extinction alone does not imply "
            "almost-sure absorption under arbitrary schedules.  Uniform "
            "selection (or a suitable fairness/lower-bound condition) is a "
            "genuine hypothesis."
        ),
    }


def infinite_state_counterexample(max_k: int = 12) -> Dict[str, Any]:
    """Infinite-state chain: extinction accessible from every state, not a.s.

    States are nonnegative integers.  State 0 is absorbing extinction.  From
    state k >= 0, with probability p_k = 2^{-(k+2)} the chain jumps to 0, and
    with probability 1 - p_k it moves to k+1.  Extinction is accessible in one
    step from every state, but

        P_0(never hit 0) = product_{k>=0} (1 - 2^{-(k+2)}) >= 1 - 1/2 = 1/2 > 0

    by the finite Weierstrass product inequality (sum p_k = 1/2).  This shows
    that finiteness is essential even when irreversible extinction is
    accessible from every state.
    """
    probs: List[Dict[str, Any]] = []
    product = ONE
    for k in range(max_k + 1):
        pk = Fraction(1, 2 ** (k + 2))
        product *= ONE - pk
        probs.append(
            {
                "k": k,
                "p_k_to_zero": frac_dict(pk),
                "survival_first_k_plus_1_steps": frac_dict(product, with_decimal=True),
            }
        )
    # Exact rational finite-product lower bound: product >= 1 - sum_{k=0}^{K} p_k.
    tail_upper = sum((Fraction(1, 2 ** (k + 2)) for k in range(max_k + 1)), ZERO)
    lower_bound = ONE - tail_upper
    return {
        "hypothesis_failed": "finiteness of the state space (F)",
        "state_space": "nonnegative integers; 0 absorbing; k -> 0 with prob 2^{-(k+2)} else k+1",
        "extinction_accessible_from_every_state": True,
        "finite_prefix_product_at_max_k": frac_dict(product, with_decimal=True),
        "finite_weierstrass_lower_bound_at_max_k": frac_dict(lower_bound, with_decimal=True),
        "analytic_lower_bound_at_infinity": "1 - sum_{k>=0} 2^{-(k+2)} = 1/2",
        "conclusion": (
            "P_0(T = infinity) >= 1/2 > 0: an infinite-state chain can have "
            "extinction accessible from every state without almost-sure "
            "absorption.  No finite-state bound applies."
        ),
        "finite_prefix_rows": probs,
    }


def nonabsorbing_extinction_counterexample() -> Dict[str, Any]:
    """Tiny chain where hitting 0 is not absorption (extinction reversible)."""
    # Two states: 0 (extinction) and 1 (active).  From 1 -> 0 with prob 1/2,
    # from 0 -> 1 with prob 1/2; hitting 0 does not trap the chain.
    # Exact: starting at 1, probability never returning? Irreducible finite chain
    # revisits both infinitely often a.s.; "absorption at 0" never happens.
    return {
        "hypothesis_failed": "irreversibility / absorbing extinction class (I)",
        "state_space": "{0,1}",
        "transition": "P(1->0)=1/2, P(1->1)=1/2, P(0->1)=1/2, P(0->0)=1/2",
        "extinction_state_absorbing": False,
        "conclusion": (
            "Hitting 0 is not absorption; an extinction set that is not closed "
            "permits return to non-extinct states.  The theorem assumes the "
            "extinction class is absorbing/irreversible."
        ),
    }
