#!/usr/bin/env python3
"""E3 core: resource-constrained endogenous scheduling and causal classes.

Self-contained exact finite-world toolkit for Round 2 Program E (scheduler
information / causal histories).  Standard library only; all probabilities are
``fractions.Fraction`` and all branch products are integers.  No global clock,
metric, lattice or physical geometry is assumed.  The path6/cycle6 worlds are
the Stage-1 calibration worlds (declared supplied topology, hand-designed local
rules); they are calibration instruments only, never evidence of spontaneous
organization.

Contents
--------
* ``LocalWorld``: finite one-site-write local-event world with explicit
  ``reads``/``write`` footprints and exact enabledness (``None`` = disabled).
* ``make_generational_world``: Stage-1 intact path6/cycle6 generational world
  (nucleate/grow/role/catalyze/disrupt; goal = >=3 scaffold, >=2 role and a
  simple alternating SCAFFOLD-ROLE-SCAFFOLD-ROLE chain of length 4).
* ``ResourceWorld`` wrappers:
    - ``LocalBudgetWorld``: per-site activation budgets ``m_i`` decremented by
      events at site i (still one-site-write over composite local values);
    - ``GlobalBudgetWorld``: a shared additive event budget ``g`` decremented
      by each event's declared additive cost (default 1; weighted costs for the
      1/6 vs 1/5 restriction counterexample);
    - ``PrioritySerialWorld``: a serialized (single-active-site) scheduler
      resource that authorises only events at the least-index site that has an
      enabled event.
* Scheduling laws on any finite world from its initial state:
    - ``P^raw_UE`` (uniform enabled events): raw unrestricted per-word weight
      ``prod_t 1/|E(s_t)|`` with feasible-slice mass
      ``Z_UE = sum of P^raw_UE over the feasible horizon-L slice`` = probability
      an unrestricted local-clock run reaches horizon L AND stays within the
      declared resource budget at every prefix (reaches horizon within budget),
      not the bare horizon-reaching probability when the budget excludes
      unrestricted branches;
    - ``P^raw_US`` (uniform enabled sites): raw unrestricted per-word weight
      ``prod_t 1/(|S(s_t)|*|E_{e_t}(s_t)|)`` with feasible-slice mass ``Z_US``
      (same within-budget horizon event under the site-uniform raw law);
    - ``P^cond_UE = P^raw_UE/Z_UE`` and ``P^cond_US = P^raw_US/Z_US`` are the
      normalized conditional unrestricted laws on the feasible slice
      (conditioning on within-budget horizon membership, not on budgeted
      sequential completion ``Q``);
    - raw sequential budgeted weights ``q_UE(w)=prod_t 1/|A(s_t,r_t)|`` and
      ``q_US(w)=prod_t 1/(|S_A(s_t,r_t)|*|A_{e_t}(s_t,r_t)|)`` with budgeted
      completion masses ``Q_UE=sum q_UE``, ``Q_US=sum q_US`` (subprobabilities,
      ``<=1``; probability budgeted local selection takes all L steps without
      early termination).  ``Z_L`` and ``Q_L`` refer to different laws and
      different events and need not be equal;
    - normalized sequential fixed-horizon laws ``q^norm_UE=q_UE/Q_UE`` and
      ``q^norm_US=q_US/Q_US`` (reported as ``P_UE``/``P_US`` in tables and
      ``*_goal`` fields when the law is normalized);
    - ``P_UH`` uniform over legal fixed-length histories (words); ``P_UC``
      uniform over causal-equivalence classes of legal words.
  Exact law conventions and identities (``rho_UE=prod |E|/|A|``,
  ``rho_US=rho_site*rho_within``): raw ``q_UE=P^raw_UE*rho_UE`` and
  ``q_US=P^raw_US*rho_US``; normalized
  ``q^norm_L=P^cond_L*rho_L*(Z_L/Q_L)``.  Mixing the normalized conditional
  law into the raw identity is invalid; the restricted path6 horizon/budget-5
  counterexample (README C14) has ``Q=Z=1/2``, raw ``P^raw_UE=q_UE=1/6``,
  normalized/conditioned ``1/3`` and ``rho=1``.
* Audit counterexample worlds for Theorem 1(4):
    - ``make_site_branching_budget_world``: constant event-count ``rho_UE`` and
      site-count ``rho_site`` but site-dependent within-site factor, so P_US
      differs from conditioned while P_UE agrees;
    - ``make_early_termination_budget_world``: constant ``rho`` with early
      termination mass Q<1, separating raw sequential weights from conditioned
      weights while normalized weights agree;
    - ``make_restricted_path6_world``: declared restriction of the path6
      growth-only world at horizon 5 with unit additive budget 5; dead-end
      prefixes reduce the unrestricted base horizon mass to 1/2 and give
      budgeted completion mass Q=1/2 and feasible-slice unrestricted mass
      Z=1/2 (Q=Z because budget 5 never binds), raw UE weight 1/6, normalized
      and conditioned weight 1/3, and rho=1, separating the named
      raw/normalized identities from the mixed ``q=P^cond*rho`` reading;
    - ``law_ratio_terms``: exact prefix ratio products rho_UE, rho_site,
      rho_within, rho_US, raw/normalized identities ``q_raw=P^raw*rho`` and
      ``q_norm=P^cond*rho*(Z/Q)`` for a resource-feasible word.
* Causal equivalence: union-find over legal fixed-length words, merging words
  that differ by an adjacent swap of two event occurrences that are
  *operationally independent* at the actual prefix state: both orders are
  defined and end in the same state (sound local diamond).  The unsound global
  "commute wherever co-enabled" relation (vacuously independent when events are
  never co-enabled) is NOT used.

Audit distinction (reaching the horizon vs reaching the horizon within budget):
  * unrestricted horizon mass: sum over all base-legal length-L words of
    P^raw_L(w) = probability unrestricted local selection reaches horizon L
    (early dead ends drop out);
  * feasible-slice unrestricted mass Z_L = sum_{w in H_L^R} P^raw_L(w) =
    probability an unrestricted local-clock run reaches horizon L AND stays
    within budget at every prefix;
  * budgeted sequential completion mass Q_L = sum_{w in H_L^R} q_L(w) =
    probability budgeted local selection takes all L steps without early
    termination.
  Z_L is not the bare horizon-reaching probability and need not equal Q_L
  (C10: base horizon mass 1, Z=5/6, Q=1; C11: Z=1/2, Q=1; C12: Z_UE=2/3,
  Z_US=3/4, Q=1; C13: Z=1/3, Q=2/3; C14: base horizon mass = Z = Q = 1/2
  because dead ends reduce the unrestricted horizon mass while budget 5 never
  binds).
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
import math
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Set, Tuple

VAC, RAW, SCAF, ROLE = 0, 1, 2, 3


# Shared exact definitions for the scheduling-law conventions (README 1.1,
# Theorem 1(4), Theorem 3).  Raw unrestricted weights are subprobability
# weights on the feasible horizon-L slice; normalized conditional laws divide
# by their feasible-slice unrestricted mass Z_L.  Z_L is the mass of the
# unrestricted raw law on H_L^R (an unrestricted local-clock run reaches
# horizon L AND stays within budget at every prefix), not the bare
# reach-horizon probability and not the budgeted sequential completion mass Q_L
# (probability budgeted local selection takes all L steps without early
# termination); Z_L and Q_L refer to different laws and events and need not be
# equal.
LAW_CONVENTIONS: Dict[str, str] = {
    "raw_unrestricted_UE": (
        "P^raw_UE(w)=prod_t 1/|E(s_t)| with |E(s_t)| the unrestricted enabled "
        "events at the base prefix state; Z_UE=sum_{w in H_L^R} P^raw_UE(w) is "
        "the feasible-slice unrestricted mass: probability an unrestricted "
        "local-clock run reaches horizon L AND stays within budget at every "
        "prefix (reaches horizon within budget), not the bare horizon-reaching "
        "probability and not Q_UE"
    ),
    "raw_unrestricted_US": (
        "P^raw_US(w)=prod_t 1/(|S(s_t)|*|E_{e_t}(s_t)|); "
        "Z_US=sum_{w in H_L^R} P^raw_US(w) is the feasible-slice unrestricted "
        "mass under the site-uniform raw law (same within-budget horizon event "
        "as Z_UE; not the bare horizon-reaching probability and not Q_US)"
    ),
    "feasible_slice_mass_Z": (
        "Z_L=sum_{w in H_L^R} P^raw_L(w) is the unrestricted raw mass over the "
        "feasible horizon-L slice H_L^R = probability an unrestricted "
        "local-clock run reaches horizon L AND stays within budget at every "
        "prefix. It is not the bare horizon-reaching probability. Z_L=1 iff "
        "every unrestricted branch reaches horizon L and stays resource-feasible "
        "through L (no early dead-end and no within-horizon budget violation). "
        "Z_L is a different law/event from the budgeted sequential completion "
        "mass Q_L=sum_{w in H_L^R} q_L(w) "
        "(probability budgeted local selection can take all L steps without "
        "early termination); Z_L and Q_L need not be equal (C10: base horizon "
        "mass 1, Z=5/6, Q=1; C11: Z=1/2, Q=1; C12: Z_UE=2/3, Z_US=3/4, Q=1; "
        "C13: Z=1/3, Q=2/3; C14: Z=Q=1/2)"
    ),
    "normalized_conditional_unrestricted": (
        "P^cond_UE(w)=P^raw_UE(w)/Z_UE; P^cond_US(w)=P^raw_US(w)/Z_US "
        "(unrestricted law conditioned on feasible-slice membership: reaches "
        "horizon L within budget, not conditioning on budgeted completion Q)"
    ),
    "raw_sequential_UE": (
        "q_UE(w)=prod_t 1/|A(s_t,r_t)| with A the affordable enabled events; "
        "Q_UE=sum_{w in H_L^R} q_UE(w) is the budgeted sequential completion "
        "mass (probability budgeted local selection takes all L steps without "
        "early termination; distinct from Z_UE)"
    ),
    "raw_sequential_US": (
        "q_US(w)=prod_t 1/(|S_A(s_t,r_t)|*|A_{e_t}(s_t,r_t)|); "
        "Q_US=sum_{w in H_L^R} q_US(w) is the budgeted sequential completion "
        "mass (distinct from Z_US)"
    ),
    "normalized_sequential": (
        "q^norm_UE(w)=q_UE(w)/Q_UE; q^norm_US(w)=q_US(w)/Q_US"
    ),
    "ratios": (
        "rho_UE=prod_t |E_t|/|A_t|; rho_site=prod_t |S_t|/|S_A_t|; "
        "rho_within=prod_t |E_{e_t,t}|/|A_{e_t,t}|; "
        "rho_US=rho_site*rho_within"
    ),
    "raw_identity": (
        "q_UE(w)=P^raw_UE(w)*rho_UE(w); q_US(w)=P^raw_US(w)*rho_US(w)"
    ),
    "normalized_identity": (
        "q^norm_L(w)=P^cond_L(w)*rho_L(w)*(Z_L/Q_L) for L in {UE,US}, "
        "Q_L>0, Z_L>0"
    ),
    "selection_law_scope": (
        "Normalized fixed-horizon goal/TV fields (P_UE_goal, P_US_goal, "
        "TV_*) use the normalized sequential law q^norm=q/Q; raw sequential "
        "masses are reported in *_raw fields with completion_mass_Q_*"
    ),
    "local_clock_scope": (
        "Sequential raw selection q_UE/q_US is local-event/site-clock "
        "implementable up to stopping at the horizon or early termination. "
        "Two distinct global renormalizations must not be conflated: "
        "conditioning budgeted sequential completion by Q_UE/Q_US (divide "
        "q by Q to obtain q/Q; event = budgeted selection takes all L steps "
        "without early termination) and conditioning unrestricted feasible-slice "
        "membership (within-budget horizon) by Z_UE/Z_US (divide P^raw by Z to "
        "obtain P^cond=P^raw/Z; event = unrestricted run reaches horizon L "
        "within budget at every prefix). Both require a global mass and are "
        "global post-selection/renormalization steps, not a local online clock; "
        "Z_L and Q_L need not agree"
    ),
}


# ---------------------------------------------------------------------------
# Exact formatting helpers
# ---------------------------------------------------------------------------

def fstr(value: Fraction) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def log2_approx(value: Fraction) -> float:
    """Display-only base-2 logarithm; load-bearing quantities are exact."""
    value = Fraction(value)
    if value <= 0:
        raise ValueError("log2_approx requires a positive rational")
    return math.log2(value.numerator) - math.log2(value.denominator)


# ---------------------------------------------------------------------------
# Base finite one-site-write local-event world
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class EventSpec:
    name: str
    reads: Tuple[int, ...]
    write: int
    rule: Callable[[Tuple[int, ...], int], Optional[int]]


class LocalWorld:
    """Finite one-site-write local-event world with a goal predicate."""

    def __init__(
        self,
        n: int,
        initial: Tuple[int, ...],
        events: Mapping[str, EventSpec],
        goal: Callable[[Tuple[int, ...]], bool],
        description: str = "",
    ) -> None:
        self.n = n
        self.initial = tuple(initial)
        self.events = dict(events)
        self.goal_fn = goal
        self.description = description
        self._actions = tuple(sorted(self.events))

    def actions(self) -> Tuple[str, ...]:
        return self._actions

    def apply(self, state: Tuple[int, ...], action: str) -> Optional[Tuple[int, ...]]:
        ev = self.events[action]
        reads = tuple(state[i] for i in ev.reads)
        new_val = ev.rule(reads, state[ev.write])
        if new_val is None:
            return None
        out = list(state)
        out[ev.write] = new_val
        return tuple(out)

    def enabled(self, state: Tuple[int, ...]) -> Tuple[str, ...]:
        return tuple(a for a in self._actions if self.apply(state, a) is not None)

    def site(self, action: str) -> int:
        return self.events[action].write

    def goal(self, state: Tuple[int, ...]) -> bool:
        return bool(self.goal_fn(state))


class ScheduledWorld:
    """Generic interface implemented by all resource-constrained wrappers.

    State may be any hashable; ``base_actions`` names the organisation events,
    and ``site`` returns the responsible site (used by the site-uniform law).
    """

    def actions(self) -> Tuple[str, ...]:  # pragma: no cover - interface
        raise NotImplementedError

    def apply(self, state: Any, action: str) -> Optional[Any]:  # pragma: no cover
        raise NotImplementedError

    def enabled(self, state: Any) -> Tuple[str, ...]:  # pragma: no cover
        raise NotImplementedError

    def site(self, action: str) -> int:  # pragma: no cover
        raise NotImplementedError

    def goal(self, state: Any) -> bool:  # pragma: no cover
        raise NotImplementedError

    @property
    def initial(self) -> Any:  # pragma: no cover
        raise NotImplementedError


# ---------------------------------------------------------------------------
# Stage-1 generational calibration world (supplied topology)
# ---------------------------------------------------------------------------

def topology(graph: str, n: int) -> Tuple[Tuple[int, ...], ...]:
    if graph == "path":
        edges = [(i, i + 1) for i in range(n - 1)]
    elif graph == "cycle":
        edges = [(i, (i + 1) % n) for i in range(n)]
    else:
        raise ValueError(f"unsupported calibration graph {graph!r}")
    adj: List[Set[int]] = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return tuple(tuple(sorted(a)) for a in adj)


def alternating_chain(
    state: Tuple[int, ...], neighbors: Tuple[Tuple[int, ...], ...], length: int = 4
) -> Optional[List[int]]:
    def dfs(path: List[int]) -> Optional[List[int]]:
        if len(path) == length:
            return list(path)
        last = path[-1]
        if state[last] == SCAF:
            want = ROLE
        elif state[last] == ROLE:
            want = SCAF
        else:
            return None
        for v in neighbors[last]:
            if v in path or state[v] != want:
                continue
            got = dfs(path + [v])
            if got is not None:
                return got
        return None

    for start in range(len(state)):
        if state[start] in (SCAF, ROLE):
            got = dfs([start])
            if got is not None:
                return got
    return None


def generational_goal(
    state: Tuple[int, ...], neighbors: Tuple[Tuple[int, ...], ...], chain_len: int = 4
) -> bool:
    scaffolds = sum(1 for v in state if v == SCAF)
    roles = sum(1 for v in state if v == ROLE)
    return (
        scaffolds >= 3
        and roles >= 2
        and alternating_chain(state, neighbors, chain_len) is not None
    )


def make_generational_world(graph: str, n: int = 6) -> LocalWorld:
    """Build the Stage-1 intact generational world (exact rule copy)."""
    neighbors = topology(graph, n)
    events: Dict[str, EventSpec] = {}
    for i in range(n):
        nb = neighbors[i]
        events[f"nucleate_{i}"] = EventSpec(
            f"nucleate_{i}",
            nb,
            i,
            lambda reads, old: SCAF
            if (old == VAC and sum(1 for v in reads if v == RAW) >= 2)
            else None,
        )
        events[f"grow_{i}"] = EventSpec(
            f"grow_{i}",
            nb,
            i,
            lambda reads, old: SCAF
            if (old in (VAC, RAW) and any(v == SCAF for v in reads))
            else None,
        )
        events[f"role_{i}"] = EventSpec(
            f"role_{i}",
            nb,
            i,
            lambda reads, old: ROLE
            if (old in (VAC, RAW) and any(v in (SCAF, ROLE) for v in reads))
            else None,
        )
        events[f"catalyze_{i}"] = EventSpec(
            f"catalyze_{i}",
            nb,
            i,
            lambda reads, old: SCAF if (old == VAC and any(v == ROLE for v in reads)) else None,
        )
        events[f"disrupt_{i}"] = EventSpec(
            f"disrupt_{i}", (), i, lambda reads, old: VAC
        )
    initial = (RAW, VAC, RAW, VAC, VAC, VAC)
    return LocalWorld(
        n=n,
        initial=initial,
        events=events,
        goal=lambda s: generational_goal(s, neighbors, 4),
        description=f"Stage-1 intact generational {graph}{n}",
    )


# ---------------------------------------------------------------------------
# Tiny abstract negative-case worlds
# ---------------------------------------------------------------------------

def make_enabling_vacuity_world() -> LocalWorld:
    """SB0 enabling-vacuity micro-world (one site, chain a:0->1, b:1->2).

    The two events are never co-enabled, so the naive global relation "commute
    at every co-enabled state" is vacuously true for (a,b); yet ``ab`` is legal
    and ``ba`` is illegal.  The sound operational relation records no diamond.
    """
    events = {
        "a": EventSpec("a", (0,), 0, lambda reads, old: 1 if old == 0 else None),
        "b": EventSpec("b", (0,), 0, lambda reads, old: 2 if old == 1 else None),
    }
    return LocalWorld(
        n=1,
        initial=(0,),
        events=events,
        goal=lambda s: s[0] == 2,
        description="SB0 enabling vacuity micro-world",
    )


# Costs and geometry of the Round-3 audit counterexample (README C10): four
# independent one-shot events a,b (cost 1 each) and c,d (cost 2 each), budget 3,
# horizon 2; target = both cheap sites active.
FOUR_EVENT_BUDGET_COSTS: Dict[str, int] = {"a": 1, "b": 1, "c": 2, "d": 2}
FOUR_EVENT_BUDGET = 3
FOUR_EVENT_HORIZON = 2

# Costs and geometry of the Round-3 follow-up counterexample (README C11):
# two mutually exclusive root actions a,b (cost 1 each) each enable two
# continuations c,d (costs 1,2); budget 2 at horizon 2 removes d from each
# branch, yet the budgeted law and the conditioned unrestricted law both put
# probability 1/2 on each remaining word ac, bc.
AFFORDABLE_BRANCH_COSTS: Dict[str, int] = {"a": 1, "b": 1, "c": 1, "d": 2}
AFFORDABLE_BRANCH_BUDGET = 2
AFFORDABLE_BRANCH_HORIZON = 2

# Costs and geometry of the audit counterexample for within-site P_US branching
# (README C12): two events a (cost 1) and b (cost 2) at site 0, one event c
# (cost 1) at site 1; budget 1, horizon 1.  Event-count ratio is constant 3/2
# and site-count ratio is constant 1 on the feasible words {a,c}, but P_US
# differs (sequential 1/2,1/2 vs conditioned 1/3,2/3) because the within-site
# factor at site 0 is 2/1 while at site 1 it is 1/1.
SITE_BRANCHING_BUDGET_COSTS: Dict[str, int] = {"a": 1, "b": 2, "c": 1}
SITE_BRANCHING_BUDGET = 1
SITE_BRANCHING_HORIZON = 1

# Costs and geometry of the audit counterexample for early termination mass
# (README C13): three independent one-shot events a,b (cost 1 each) and c
# (cost 2); budget 2, horizon 2.  The event-count ratio rho_UE=2 is constant on
# the feasible words {ab,ba}, yet raw sequential weights (1/3,1/3) differ from
# conditioned unrestricted weights (1/2,1/2) because after c first the budget is
# exhausted and the process terminates at length 1 with mass 1/3.  Budgeted
# completion mass Q=2/3 while the feasible-slice unrestricted mass is Z_R=1/3
# (the base world reaches horizon 2 with raw mass 1 on every branch); the
# constant rho is Q/Z_R, not 1/Z_R.
EARLY_TERMINATION_BUDGET_COSTS: Dict[str, int] = {"a": 1, "b": 1, "c": 2}
EARLY_TERMINATION_BUDGET = 2
EARLY_TERMINATION_HORIZON = 2


def make_four_event_budget_world() -> LocalWorld:
    """Four independent one-shot events on four sites for Counterexample 1/6 vs 1/5.

    Events ``a,b,c,d`` write sites 0,1,2,3 respectively and are enabled once
    (while their own site is 0). Their additive costs are 1,1,2,2. Goal: sites
    0 and 1 (the two cheap sites) are both active. All pairs of unused events
    commute, so the unrestricted operational quotient has one class per event
    multiset; with budget 3 and horizon 2 the sequential budgeted law is not
    the unrestricted law conditioned on the feasible slice.
    """
    events: Dict[str, EventSpec] = {}
    for name, site in (("a", 0), ("b", 1), ("c", 2), ("d", 3)):
        events[name] = EventSpec(
            name,
            (site,),
            site,
            lambda reads, old: 1 if old == 0 else None,
        )
    return LocalWorld(
        n=4,
        initial=(0, 0, 0, 0),
        events=events,
        goal=lambda s: s[0] == 1 and s[1] == 1,
        description=(
            "four independent one-shot events a,b (cost 1) and c,d (cost 2); "
            "goal = both cheap sites 0 and 1 active"
        ),
    )


def make_affordable_branch_world() -> LocalWorld:
    """Four-action branching world for Counterexample 1/2 vs 1/2.

    Sites: 0 is a readiness/root register, 1 and 2 are continuation sites.
    Root actions ``a`` and ``b`` both write site 0 and are mutually exclusive
    (``a: 0->1``, ``b: 0->2``, enabled only while site 0 is 0).  Once either
    root action fires, continuations ``c`` (writes site 1) and ``d`` (writes
    site 2) are both enabled.  At horizon 2 the unrestricted legal words are
    ``ac, ad, bc, bd`` with probability 1/4 each.  With additive costs
    ``a=b=c=1, d=2`` and initial budget 2, after either root action the
    remaining budget 1 makes only ``c`` affordable, so affordability removes
    the continuation ``d`` from each branch.  The budgeted law and the
    unrestricted law conditioned on the feasible slice (``ac, bc``) both put
    probability 1/2 on each remaining word, even though the affordable set
    changed along every feasible prefix.  Goal is site 1 active (``c``
    fired); the load-bearing distinction is the per-word law, not the scalar
    goal probability.
    """
    events: Dict[str, EventSpec] = {
        "a": EventSpec("a", (), 0, lambda reads, old: 1 if old == 0 else None),
        "b": EventSpec("b", (), 0, lambda reads, old: 2 if old == 0 else None),
        "c": EventSpec(
            "c",
            (0,),
            1,
            lambda reads, old: 1 if (old == 0 and reads[0] != 0) else None,
        ),
        "d": EventSpec(
            "d",
            (0,),
            2,
            lambda reads, old: 1 if (old == 0 and reads[0] != 0) else None,
        ),
    }
    return LocalWorld(
        n=3,
        initial=(0, 0, 0),
        events=events,
        goal=lambda s: s[1] == 1,
        description=(
            "four-action branching world: root a,b (cost 1 each), continuations "
            "c (cost 1), d (cost 2); budget 2 removes d from each branch"
        ),
    )


def make_site_branching_budget_world() -> LocalWorld:
    """Two events at site 0 and one event at site 1 (README C12).

    Events ``a`` (cost 1) and ``b`` (cost 2) write site 0 and are mutually
    exclusive (``a: 0->1``, ``b: 0->2``, enabled only at site value 0); event
    ``c`` (cost 1) writes site 1 independently (``c: 0->1``).  Initial state
    ``(0, 0)``; budget 1, horizon 1; goal = site 0 value 1 (``a`` fired).
    Feasible words are ``a`` and ``c``.  On them the event-count ratio
    ``rho_UE=3/2`` and site-count ratio ``rho_site=1`` are both constant, but
    the within-site ratio is 2 on ``a`` and 1 on ``c``, so ``rho_US`` is
    nonconstant and budgeted P_US puts 1/2 on each of ``a,c`` while conditioned
    unrestricted P_US puts 1/3 on ``a`` and 2/3 on ``c``.
    """
    events: Dict[str, EventSpec] = {
        "a": EventSpec("a", (0,), 0, lambda reads, old: 1 if old == 0 else None),
        "b": EventSpec("b", (0,), 0, lambda reads, old: 2 if old == 0 else None),
        "c": EventSpec("c", (1,), 1, lambda reads, old: 1 if old == 0 else None),
    }
    return LocalWorld(
        n=2,
        initial=(0, 0),
        events=events,
        goal=lambda s: s[0] == 1,
        description=(
            "site 0 has events a (cost 1), b (cost 2); site 1 has event c "
            "(cost 1); budget 1, horizon 1, goal = a fired"
        ),
    )


def make_early_termination_budget_world() -> LocalWorld:
    """Three independent one-shot events a,b (cost 1), c (cost 2) (README C13).

    Events ``a,b,c`` write sites 0,1,2 and are one-shot (enabled iff their site
    is 0).  Initial state ``(0,0,0)``; budget 2, horizon 2; goal = sites 0 and
    1 both active (``a`` and ``b`` fired).  Unrestricted length-2 words are all
    six ordered pairs of distinct events (each P_UE=P_US=1/6); the feasible
    slice (cost <= 2) is ``{ab, ba}`` with feasible-slice unrestricted mass
    Z_R=1/3 (the base world reaches horizon L=2 with raw mass 1 on every
    branch) and conditioned weights 1/2 each.  Under sequential budgeted
    selection ``a``, ``b``, ``c`` are all initially affordable, so ``ab`` and
    ``ba`` each get raw weight 1/3, while ``c`` first exhausts the budget
    (remaining 0) and terminates at length 1 with mass 1/3; budgeted completion
    mass Q_R=2/3 differs from Z_R=1/3.  The ratio
    ``rho_UE=rho_US=2`` is constant on the feasible words, but raw sequential
    weights (1/3,1/3) differ from conditioned weights (1/2,1/2); normalized
    sequential weights (1/2,1/2) coincide with conditioned.
    """
    events: Dict[str, EventSpec] = {}
    for name, site in (("a", 0), ("b", 1), ("c", 2)):
        events[name] = EventSpec(
            name,
            (site,),
            site,
            lambda reads, old: 1 if old == 0 else None,
        )
    return LocalWorld(
        n=3,
        initial=(0, 0, 0),
        events=events,
        goal=lambda s: s[0] == 1 and s[1] == 1,
        description=(
            "three independent one-shot events a,b (cost 1) and c (cost 2); "
            "budget 2, horizon 2, goal = sites 0 and 1 active; c first "
            "terminates early with mass 1/3"
        ),
    )


# Declared restriction of the path6 growth-only world for the horizon-5,
# unit-budget-5 counterexample (README C14).  The retained actions are
# nucleate_1, grow_0, grow_2, role_2, catalyze_3 and role_4.  At horizon 5 the
# world has four goal words; dead-end prefixes (nucleate_1,grow_0,grow_2) and
# (nucleate_1,grow_2,grow_0) carry mass 1/2, so the unrestricted base horizon
# mass is 1/2 and the feasible-slice unrestricted mass is Z=1/2.  Unit budget
# 5 never binds before horizon 5 (every length-5 word costs 5), so the budgeted
# sequential weights equal raw unrestricted
# weights: P^raw_UE = q_UE in {1/6, 1/12}, Q=Z=1/2, rho=1, normalized and
# conditioned weights in {1/3, 1/6}.  The 1/6 word w gives
# q_raw(w)=P^raw(w)*rho(w)=1/6 and q_norm(w)=P^cond(w)*rho(w)*(Z/Q)=1/3,
# while the mixed reading q_raw(w)=P^cond(w)*rho(w) would assert 1/6=1/3.
RESTRICTED_PATH6_ACTIONS: Tuple[str, ...] = (
    "catalyze_3",
    "grow_0",
    "grow_2",
    "nucleate_1",
    "role_2",
    "role_4",
)
RESTRICTED_PATH6_BUDGET = 5
RESTRICTED_PATH6_HORIZON = 5


def make_restricted_path6_world() -> LocalWorld:
    """Restricted path6 growth-only world for the horizon/budget-5 counterexample.

    Retains only the declared action subset ``RESTRICTED_PATH6_ACTIONS`` from
    ``make_generational_world('path')`` (removing all disrupt actions and the
    other growth actions).  Supplied calibration restriction only; not
    evidence of spontaneous organization.
    """
    base = make_generational_world("path")
    return LocalWorld(
        n=base.n,
        initial=base.initial,
        events={a: base.events[a] for a in RESTRICTED_PATH6_ACTIONS},
        goal=base.goal_fn,
        description=(
            "restricted path6 growth-only world: actions "
            + ",".join(RESTRICTED_PATH6_ACTIONS)
            + "; horizon 5, unit budget 5"
        ),
    )


class TwoSiteBitWorld(ScheduledWorld):
    """Two independent bit-setting events (a writes site 0, b writes site 1)."""

    def __init__(self, resource: Optional[str] = None) -> None:
        if resource not in (None, "additive", "nonadditive"):
            raise ValueError("resource must be None, 'additive', or 'nonadditive'")
        self.resource = resource
        self._actions = ("a", "b")

    @property
    def initial(self) -> Any:
        x = (0, 0)
        if self.resource is None:
            return x
        return (x, 2 if self.resource == "additive" else 1)

    def actions(self) -> Tuple[str, ...]:
        return self._actions

    def site(self, action: str) -> int:
        return 0 if action == "a" else 1

    def apply(self, state: Any, action: str) -> Optional[Any]:
        if action not in self._actions:
            return None
        if self.resource is None:
            x = state
            if action == "a":
                return (1, x[1]) if x[0] == 0 else None
            return (x[0], 1) if x[1] == 0 else None
        x, r = state
        if r < 1:
            return None
        if action == "a":
            if x[0] != 0:
                return None
            nx = (1, x[1])
            nr = r - 1 if self.resource == "additive" else r + 1
        else:
            if x[1] != 0:
                return None
            nx = (x[0], 1)
            nr = r - 1 if self.resource == "additive" else 2 * r
        return (nx, nr)

    def enabled(self, state: Any) -> Tuple[str, ...]:
        return tuple(a for a in self._actions if self.apply(state, a) is not None)

    def goal(self, state: Any) -> bool:
        x = state if self.resource is None else state[0]
        return x == (1, 1)


# ---------------------------------------------------------------------------
# Resource-constrained world wrappers
# ---------------------------------------------------------------------------

class LocalBudgetWorld(ScheduledWorld):
    """Per-site activation budgets (local, one-site-write composite values).

    State is ``(x, m)`` where ``m`` is a tuple of nonnegative integers.  An
    event writing site ``i`` is affordable iff ``m[i] > 0``; firing it writes
    the composite local value ``(x_i, m_i-1)``.  Event read sets are only the
    original neighbour *values* plus the event's own local site value/budget, so
    events at non-adjacent sites keep disjoint read/write footprints and their
    operational diamonds survive.
    """

    def __init__(self, base: LocalWorld, budgets: Sequence[int]) -> None:
        self.base = base
        self.n = base.n
        self.base_budgets = tuple(int(b) for b in budgets)
        if len(self.base_budgets) != self.n or any(b < 0 for b in self.base_budgets):
            raise ValueError("budgets must be a length-n tuple of nonnegative integers")
        self._actions = base.actions()

    @property
    def initial(self) -> Tuple[Tuple[int, ...], Tuple[int, ...]]:
        return (self.base.initial, self.base_budgets)

    def actions(self) -> Tuple[str, ...]:
        return self._actions

    def site(self, action: str) -> int:
        return self.base.site(action)

    def apply(
        self, state: Tuple[Tuple[int, ...], Tuple[int, ...]], action: str
    ) -> Optional[Tuple[Tuple[int, ...], Tuple[int, ...]]]:
        x, m = state
        i = self.base.site(action)
        if m[i] <= 0:
            return None
        nx = self.base.apply(x, action)
        if nx is None:
            return None
        nm = list(m)
        nm[i] -= 1
        return (nx, tuple(nm))

    def enabled(self, state: Tuple[Tuple[int, ...], Tuple[int, ...]]) -> Tuple[str, ...]:
        x, m = state
        return tuple(
            a for a in self._actions if m[self.base.site(a)] > 0 and self.base.apply(x, a) is not None
        )

    def goal(self, state: Tuple[Tuple[int, ...], Tuple[int, ...]]) -> bool:
        return self.base.goal(state[0])


class GlobalBudgetWorld(ScheduledWorld):
    """Shared additive event budget ``g`` decremented by declared event cost.

    State ``(x, g)``; an event ``a`` is affordable iff ``g >= c(a)`` and firing
    it sends ``(x, g)`` to ``(x', g - c(a))``, where ``c(a)`` defaults to 1.
    The budget is a shared resource but consumption is additive and
    order-independent: two organisationally independent events remain
    operationally independent when their combined cost ``c(a) + c(b)`` fits in
    the budget (both orders defined, same final state and same remaining
    budget). This is the contrast case for a *serialising* resource.

    The original calibration use has unit costs and ``budget = horizon``, so
    every fixed-length word is feasible. The weighted four-event world used in
    the 1/6 vs 1/5 counterexample has costs ``1,1,2,2`` and budget 3; there the
    sequential feasible law is *not* the unrestricted law conditioned on the
    feasible slice (see README Counterexample 1/6 vs 1/5).
    """

    def __init__(
        self,
        base: LocalWorld,
        budget: int,
        costs: Optional[Mapping[str, int]] = None,
    ) -> None:
        self.base = base
        self.n = base.n
        self.initial_budget = int(budget)
        self._actions = base.actions()
        if costs is None:
            self.costs = {a: 1 for a in self._actions}
        else:
            unknown = set(costs) - set(self._actions)
            if unknown:
                raise ValueError(f"costs for unknown actions: {sorted(unknown)}")
            self.costs = {a: int(costs.get(a, 1)) for a in self._actions}
        if any(c < 0 for c in self.costs.values()):
            raise ValueError("additive event costs must be nonnegative")

    @property
    def initial(self) -> Tuple[Tuple[int, ...], int]:
        return (self.base.initial, self.initial_budget)

    def actions(self) -> Tuple[str, ...]:
        return self._actions

    def site(self, action: str) -> int:
        return self.base.site(action)

    def apply(
        self, state: Tuple[Tuple[int, ...], int], action: str
    ) -> Optional[Tuple[Tuple[int, ...], int]]:
        x, g = state
        cost = self.costs[action]
        if g < cost:
            return None
        nx = self.base.apply(x, action)
        if nx is None:
            return None
        return (nx, g - cost)

    def enabled(self, state: Tuple[Tuple[int, ...], int]) -> Tuple[str, ...]:
        x, g = state
        return tuple(
            a
            for a in self._actions
            if g >= self.costs[a] and self.base.apply(x, a) is not None
        )

    def goal(self, state: Tuple[Tuple[int, ...], int]) -> bool:
        return self.base.goal(state[0])


class PrioritySerialWorld(ScheduledWorld):
    """Serialised single-active-site scheduler (a resource-limited scheduler).

    At each state only events writing the least-index site that has at least
    one enabled event in the declared action set are authorised.  At most one
    site is active at a time, so no two events at different sites are ever
    co-enabled; operational causal classes degenerate to single words.
    """

    def __init__(self, base: LocalWorld, actions: Optional[Sequence[str]] = None) -> None:
        self.base = base
        self.n = base.n
        self._actions = tuple(sorted(actions)) if actions is not None else base.actions()
        self._all_base_actions = base.actions()

    @property
    def initial(self) -> Tuple[int, ...]:
        return self.base.initial

    def actions(self) -> Tuple[str, ...]:
        return self._actions

    def site(self, action: str) -> int:
        return self.base.site(action)

    def active_site(self, state: Tuple[int, ...]) -> Optional[int]:
        sites = sorted(
            {
                self.base.site(a)
                for a in self._actions
                if a in self.base.events and self.base.apply(state, a) is not None
            }
        )
        return sites[0] if sites else None

    def apply(self, state: Tuple[int, ...], action: str) -> Optional[Tuple[int, ...]]:
        if action not in self._actions:
            return None
        active = self.active_site(state)
        if active is None or self.base.site(action) != active:
            return None
        return self.base.apply(state, action)

    def enabled(self, state: Tuple[int, ...]) -> Tuple[str, ...]:
        active = self.active_site(state)
        if active is None:
            return ()
        return tuple(
            a
            for a in self._actions
            if self.base.site(a) == active and self.base.apply(state, a) is not None
        )

    def goal(self, state: Tuple[int, ...]) -> bool:
        return self.base.goal(state)


# ---------------------------------------------------------------------------
# Generic finite-world scheduling laws and causal-equivalence classes
# ---------------------------------------------------------------------------

def legal_words(
    world: ScheduledWorld, length: int, start: Any = "initial", max_words: int = 2_000_000
) -> List[Tuple[Tuple[str, ...], Any]]:
    """All fully enabled length-``length`` action words from the initial state."""
    s0 = world.initial if start == "initial" else start
    acts = world.actions()
    out: List[Tuple[Tuple[str, ...], Any]] = []

    def dfs(state: Any, prefix: Tuple[str, ...]) -> None:
        if len(out) > max_words:
            raise RuntimeError("legal word cap exceeded")
        if len(prefix) == length:
            out.append((prefix, state))
            return
        for a in acts:
            nxt = world.apply(state, a)
            if nxt is not None:
                dfs(nxt, prefix + (a,))

    dfs(s0, ())
    return out


def legal_words_with_prefix_states(
    world: ScheduledWorld, length: int, max_words: int = 2_000_000
) -> List[Tuple[Tuple[str, ...], Tuple[Any, ...]]]:
    """Legal words paired with the full prefix state list (including s0)."""
    out = []
    for w, st, _pue, _pus, _prod in legal_words_with_data(world, length, max_words=max_words):
        out.append((w, st))
    return out


def legal_words_with_data(
    world: ScheduledWorld, length: int, max_words: int = 2_000_000
) -> List[Tuple[Tuple[str, ...], Tuple[Any, ...], Fraction, Fraction, int]]:
    """Legal words with prefix states and exact raw per-word weights.

    Returns records
    ``(word, prefix_states, q_UE_raw(word), q_US_raw(word), B_UE_raw(word))``.
    The weights are raw sequential weights of the supplied world:
    ``q_UE_raw = prod_t 1/|enabled events|`` and
    ``q_US_raw = prod_t 1/(#enabled sites * #enabled events at chosen site)``.
    They are a subprobability on legal length-``length`` words whose sum is the
    completion mass ``Q_UE``/``Q_US`` (normalized fixed-horizon probabilities
    are ``q_UE_raw/Q_UE`` and ``q_US_raw/Q_US``).  ``B_UE_raw`` is the prefix
    branch product ``prod_t |enabled events|``.  For a world with no early
    termination the raw and normalized weights coincide because ``Q=1``.
    """
    s0 = world.initial
    acts = world.actions()
    out: List[Tuple[Tuple[str, ...], Tuple[Any, ...], Fraction, Fraction, int]] = []

    def dfs(
        state: Any,
        prefix: Tuple[str, ...],
        states: Tuple[Any, ...],
        p_ue: Fraction,
        p_us: Fraction,
        product: int,
    ) -> None:
        if len(out) > max_words:
            raise RuntimeError("legal word cap exceeded")
        if len(prefix) == length:
            out.append((prefix, states, p_ue, p_us, product))
            return
        en = world.enabled(state)
        if not en:
            return
        by_site: Dict[int, List[str]] = defaultdict(list)
        for e in en:
            by_site[world.site(e)].append(e)
        n_events = len(en)
        n_sites = len(by_site)
        for a in en:
            nxt = world.apply(state, a)
            if nxt is None:
                continue
            site = world.site(a)
            dfs(
                nxt,
                prefix + (a,),
                states + (nxt,),
                p_ue * Fraction(1, n_events),
                p_us * Fraction(1, n_sites * len(by_site[site])),
                product * n_events,
            )

    dfs(s0, (), (s0,), Fraction(1), Fraction(1), 1)
    return out


def static_footprint_independent(world: ScheduledWorld, a: str, b: str) -> bool:
    """Static read/write footprint independence (declared sufficient relation).

    For the base one-site-write generational world only; resource wrappers whose
    event semantics are not captured by these footprints are checked with the
    operational diamond instead.
    """
    base = getattr(world, "base", world)
    if not isinstance(base, LocalWorld):
        return False
    ea, eb = base.events[a], base.events[b]
    return (
        ea.write != eb.write
        and ea.write not in eb.reads
        and eb.write not in ea.reads
    )


def operational_independent(world: ScheduledWorld, state: Any, a: str, b: str) -> bool:
    """Sound local two-step independence at an actual state (diamond)."""
    if a == b:
        return False
    sa = world.apply(state, a)
    if sa is None:
        return False
    sb = world.apply(state, b)
    if sb is None:
        return False
    sab = world.apply(sa, b)
    sba = world.apply(sb, a)
    return sab is not None and sba is not None and sab == sba


def prefix_branch_counts(world: ScheduledWorld, word: Sequence[str]) -> Tuple[Tuple[int, ...], int]:
    """Enabled-event counts along a legal word and their product."""
    state = world.initial
    counts: List[int] = []
    product = 1
    for a in word:
        en = world.enabled(state)
        if a not in en:
            raise ValueError(f"word not legal: {a} disabled at {state}")
        counts.append(len(en))
        product *= len(en)
        state = world.apply(state, a)
    return tuple(counts), product


def prefix_site_probability(world: ScheduledWorld, word: Sequence[str]) -> Fraction:
    """P_US(word) = prod 1/(#enabled sites * #enabled events at chosen site)."""
    state = world.initial
    p = Fraction(1)
    for a in word:
        en = world.enabled(state)
        if a not in en:
            raise ValueError(f"word not legal: {a} disabled at {state}")
        by_site: Dict[int, List[str]] = defaultdict(list)
        for e in en:
            by_site[world.site(e)].append(e)
        site = world.site(a)
        p *= Fraction(1, len(by_site) * len(by_site[site]))
        state = world.apply(state, a)
    return p


def law_ratio_terms(
    base: LocalWorld,
    budgeted: ScheduledWorld,
    word: Sequence[str],
    Z_UE: Optional[Fraction] = None,
    Z_US: Optional[Fraction] = None,
    Q_UE: Optional[Fraction] = None,
    Q_US: Optional[Fraction] = None,
) -> Dict[str, Any]:
    """Exact raw and normalized law identities for a resource-feasible word.

    Walks the declared base world ``base`` (unrestricted) and the budgeted
    wrapper ``budgeted`` in parallel along ``word``.  Returns

    - raw unrestricted per-word weights ``P_UE_raw``, ``P_US_raw``;
    - raw sequential per-word weights ``q_UE_raw``, ``q_US_raw``;
    - ratio products
      ``rho_UE = prod_t |E(s_t)|/|A(s_t,r_t)|``,
      ``rho_site = prod_t |S(s_t)|/|S_A(s_t,r_t)|``,
      ``rho_within = prod_t |E_{e_t}(s_t)|/|A_{e_t}(s_t,r_t)|``,
      ``rho_US = rho_site * rho_within``.

    The raw identities ``q_UE_raw = P_UE_raw*rho_UE`` and
    ``q_US_raw = P_US_raw*rho_US`` are asserted exactly.

    If the feasible-slice unrestricted masses ``Z_UE=sum_feasible P_UE_raw``,
    ``Z_US`` and the budgeted completion masses ``Q_UE=sum_feasible q_UE_raw``,
    ``Q_US`` are supplied (all positive), the returned record also contains the
    normalized conditional laws
    ``P_UE_cond=P_UE_raw/Z_UE``, ``P_US_cond=P_US_raw/Z_US``,
    ``q_UE_norm=q_UE_raw/Q_UE``, ``q_US_norm=q_US_raw/Q_US`` and asserts the
    normalized identities ``q_norm_L = P_cond_L*rho_L*(Z_L/Q_L)``.  The mixed
    identity ``q_UE_raw = P_UE_cond*rho_UE`` is recorded as a boolean
    diagnostic (false when ``Z/Q != 1`` or ``Z != 1``).
    """
    bstate: Any = base.initial
    rstate: Any = budgeted.initial
    p_ue = Fraction(1)
    p_us = Fraction(1)
    q_ue = Fraction(1)
    q_us = Fraction(1)
    rho_ue = Fraction(1)
    rho_site = Fraction(1)
    rho_within = Fraction(1)
    for a in word:
        ben = base.enabled(bstate)
        aen = budgeted.enabled(rstate)
        if a not in ben:
            raise ValueError(f"word not legal in base world: {a}")
        if a not in aen:
            raise ValueError(f"word not legal in budgeted world: {a}")
        b_by_site: Dict[int, List[str]] = defaultdict(list)
        for e in ben:
            b_by_site[base.site(e)].append(e)
        a_by_site: Dict[int, List[str]] = defaultdict(list)
        for e in aen:
            a_by_site[budgeted.site(e)].append(e)
        site = base.site(a)
        if budgeted.site(a) != site:
            raise AssertionError("base and budgeted site assignment differ")
        b_site_events = b_by_site[site]
        a_site_events = a_by_site[site]
        p_ue *= Fraction(1, len(ben))
        q_ue *= Fraction(1, len(aen))
        p_us *= Fraction(1, len(b_by_site) * len(b_site_events))
        q_us *= Fraction(1, len(a_by_site) * len(a_site_events))
        rho_ue *= Fraction(len(ben), len(aen))
        rho_site *= Fraction(len(b_by_site), len(a_by_site))
        rho_within *= Fraction(len(b_site_events), len(a_site_events))
        bstate = base.apply(bstate, a)
        rstate = budgeted.apply(rstate, a)
        if bstate is None or rstate is None:
            raise AssertionError("feasible word became illegal")
    rho_us = rho_site * rho_within
    if p_ue * rho_ue != q_ue:
        raise AssertionError("P_UE_raw * rho_UE != q_UE_raw")
    if p_us * rho_us != q_us:
        raise AssertionError("P_US_raw * rho_US != q_US_raw")
    out: Dict[str, Any] = {
        "P_UE_raw": p_ue,
        "P_US_raw": p_us,
        "q_UE_raw": q_ue,
        "q_US_raw": q_us,
        "rho_UE": rho_ue,
        "rho_site": rho_site,
        "rho_within": rho_within,
        "rho_US": rho_us,
        "raw_identity_holds": True,
    }
    totals_supplied = (
        Z_UE is not None
        and Z_US is not None
        and Q_UE is not None
        and Q_US is not None
    )
    if totals_supplied:
        assert Z_UE is not None and Z_US is not None
        assert Q_UE is not None and Q_US is not None
        if Z_UE <= 0 or Z_US <= 0 or Q_UE <= 0 or Q_US <= 0:
            raise ValueError("normalization totals must be positive")
        p_ue_cond = p_ue / Z_UE
        p_us_cond = p_us / Z_US
        q_ue_norm = q_ue / Q_UE
        q_us_norm = q_us / Q_US
        if q_ue_norm != p_ue_cond * rho_ue * (Z_UE / Q_UE):
            raise AssertionError(
                "normalized identity q_UE_norm != P_UE_cond*rho_UE*(Z_UE/Q_UE)"
            )
        if q_us_norm != p_us_cond * rho_us * (Z_US / Q_US):
            raise AssertionError(
                "normalized identity q_US_norm != P_US_cond*rho_US*(Z_US/Q_US)"
            )
        out.update(
            {
                "Z_UE": Z_UE,
                "Z_US": Z_US,
                "Q_UE": Q_UE,
                "Q_US": Q_US,
                "P_UE_cond": p_ue_cond,
                "P_US_cond": p_us_cond,
                "q_UE_norm": q_ue_norm,
                "q_US_norm": q_us_norm,
                "normalized_identity_holds": True,
                "mixed_identity_q_raw_equals_P_cond_rho_UE": (
                    q_ue == p_ue_cond * rho_ue
                ),
                "mixed_identity_q_raw_equals_P_cond_rho_US": (
                    q_us == p_us_cond * rho_us
                ),
            }
        )
    return out


def _causal_partition_indices(
    world: ScheduledWorld,
    recs: Sequence[Tuple[Tuple[str, ...], Tuple[Any, ...], Fraction, Fraction, int]],
    length: int,
    independence: str,
) -> Dict[str, Any]:
    """Union-find partition of legal word indices under the chosen relation."""
    words = [w for w, _st, _pu, _ps, _pr in recs]
    states = [st[-1] for _w, st, _pu, _ps, _pr in recs]
    prefix_states = [st for _w, st, _pu, _ps, _pr in recs]
    index = {w: i for i, w in enumerate(words)}
    if len(index) != len(words):
        raise AssertionError("duplicate legal word")

    def independent_at(i: int, k: int) -> bool:
        a, b = words[i][k], words[i][k + 1]
        if independence == "operational":
            return operational_independent(world, prefix_states[i][k], a, b)
        if not static_footprint_independent(world, a, b):
            return False
        # Footprint independence is only declared for the base world; verify
        # its diamond at this actual state so it remains a sound swap.
        return operational_independent(world, prefix_states[i][k], a, b)

    parent = list(range(len(words)))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x: int, y: int) -> None:
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[max(rx, ry)] = min(rx, ry)

    swap_checks = 0
    nondiamond_swaps = 0
    static_indep_checked = 0
    static_indep_failures = 0
    contextual_commutations = 0
    static_indep_pairs = 0
    for i, w in enumerate(words):
        for k in range(length - 1):
            a, b = w[k], w[k + 1]
            op = operational_independent(world, prefix_states[i][k], a, b)
            fp = static_footprint_independent(world, a, b)
            if fp:
                static_indep_pairs += 1
                if op:
                    static_indep_checked += 1
                else:
                    static_indep_failures += 1
            if op and not fp:
                contextual_commutations += 1
            if independent_at(i, k):
                swapped = w[:k] + (b, a) + w[k + 2 :]
                j = index.get(swapped)
                if j is None:
                    raise AssertionError(
                        f"independent swap left the legal language: {w} -> {swapped}"
                    )
                if states[j] != states[i]:
                    raise AssertionError("independent swap changed endpoint")
                union(i, j)
                swap_checks += 1
            else:
                swapped = w[:k] + (b, a) + w[k + 2 :]
                j = index.get(swapped)
                if j is not None and states[j] != states[i]:
                    nondiamond_swaps += 1

    classes: Dict[int, List[int]] = defaultdict(list)
    for i in range(len(words)):
        classes[find(i)].append(i)
    return {
        "words": words,
        "states": states,
        "index": index,
        "classes": classes,
        "swap_checks": swap_checks,
        "nondiamond_swaps": nondiamond_swaps,
        "static_indep_pairs": static_indep_pairs,
        "static_indep_verified_operational": static_indep_checked,
        "static_indep_failures": static_indep_failures,
        "contextual_commutations": contextual_commutations,
    }


def class_partition(
    world: ScheduledWorld, length: int, independence: str = "operational"
) -> Dict[Tuple[str, ...], int]:
    """Map every legal word to a class id (for partition refinement tests)."""
    if independence not in ("operational", "footprint"):
        raise ValueError("independence must be 'operational' or 'footprint'")
    recs = legal_words_with_data(world, length)
    part = _causal_partition_indices(world, recs, length, independence)
    label_of_root = {root: n for n, root in enumerate(sorted(part["classes"]))}
    word_to_label = {}
    for root, members in part["classes"].items():
        for i in members:
            word_to_label[part["words"][i]] = label_of_root[root]
    return word_to_label


def partition_refines(fine: Mapping[Any, int], coarse: Mapping[Any, int]) -> bool:
    """True iff every ``fine`` class is contained in a single ``coarse`` class."""
    if set(fine) != set(coarse):
        return False
    seen: Dict[int, int] = {}
    for x, f in fine.items():
        c = coarse[x]
        if f in seen and seen[f] != c:
            return False
        seen[f] = c
    return True


def trace_class_analysis(
    world: ScheduledWorld, length: int, independence: str = "operational"
) -> Dict[str, Any]:
    """Exact causal-equivalence classes of legal length-L words.

    ``independence='operational'`` merges adjacent occurrences that form a
    sound local diamond at the actual prefix state (both orders defined and the
    same endpoint).  ``independence='footprint'`` uses static read/write
    footprint independence (Round-1 declared sufficient relation), which is a
    conservative refinement of the operational relation on these worlds.

    Returns class records, law-wise goal probabilities and distributional
    distances.  Throughout this record ``P_UE``/``P_US`` fields are the
    *normalized sequential fixed-horizon law* ``q^norm_L = q_L/Q_L`` (the raw
    sequential subprobability masses are in ``*_raw`` fields and completion
    masses in ``completion_mass_Q_*``); ``P_UH`` is uniform over legal words;
    ``P_UC`` uniform over classes.  Endpoint and goal invariance within every
    class are checked.  Selection-information fields are computed from the
    normalized goal-word probabilities: normalized_goal_b_min = min_{w in G}
    1/q^norm_UE(w) = Q_UE * min_{w in G} B^seq_UE(w), where B^seq_UE is the raw
    sequential prefix branch product.
    """
    if independence not in ("operational", "footprint"):
        raise ValueError("independence must be 'operational' or 'footprint'")
    recs = legal_words_with_data(world, length)
    words = [w for w, _st, _pu, _ps, _pr in recs]
    states = [st[-1] for _w, st, _pu, _ps, _pr in recs]
    pue_raw_words = [pu for _w, _st, pu, _ps, _pr in recs]
    pus_raw_words = [ps for _w, _st, _pu, ps, _pr in recs]
    q_ue_total = sum(pue_raw_words, Fraction(0))
    q_us_total = sum(pus_raw_words, Fraction(0))
    pue_words = [x / q_ue_total if q_ue_total != 0 else Fraction(0) for x in pue_raw_words]
    pus_words = [x / q_us_total if q_us_total != 0 else Fraction(0) for x in pus_raw_words]
    products_words = [pr for _w, _st, _pu, _ps, pr in recs]
    part = _causal_partition_indices(world, recs, length, independence)
    classes = part["classes"]
    swap_checks = part["swap_checks"]
    nondiamond_swaps = part["nondiamond_swaps"]

    class_records: List[Dict[str, Any]] = []
    pue_goal = Fraction(0)
    pus_goal = Fraction(0)
    goal_products: List[int] = []
    pue_hist: Counter[str] = Counter()
    class_pue_mass: List[Fraction] = []
    class_uh_mass: List[Fraction] = []
    class_goal: List[bool] = []
    hit_mixed_classes = 0
    for root, members in sorted(classes.items(), key=lambda kv: min(kv[1])):
        members = sorted(members)
        endpoints = {states[i] for i in members}
        if len(endpoints) != 1:
            raise AssertionError("causal class has multiple endpoints")
        endpoint = next(iter(endpoints))
        goal_flags = {world.goal(states[i]) for i in members}
        if len(goal_flags) != 1:
            raise AssertionError("goal is not invariant within causal class")
        is_goal = next(iter(goal_flags))
        hit_flags = {
            any(world.goal(s) for s in recs[i][1]) for i in members
        }
        if len(hit_flags) > 1:
            hit_mixed_classes += 1
        products = [products_words[i] for i in members]
        pue_mass = sum((pue_words[i] for i in members), Fraction(0))
        pus_mass = sum((pus_words[i] for i in members), Fraction(0))
        if is_goal:
            pue_goal += pue_mass
            pus_goal += pus_mass
            goal_products.extend(products)
        for i in members:
            pue_hist[fstr(pue_words[i])] += 1
        class_pue_mass.append(pue_mass)
        class_uh_mass.append(Fraction(len(members), len(words)))
        class_goal.append(is_goal)
        class_records.append(
            {
                "size": len(members),
                "endpoint": repr(endpoint),
                "goal": is_goal,
                "products": sorted(products),
                "varying_I": len(set(products)) > 1,
                "P_UE_mass": fstr(pue_mass),
                "P_US_mass": fstr(pus_mass),
                "P_UH_mass": fstr(Fraction(len(members), len(words))),
                "P_UC_mass": fstr(Fraction(1, len(classes))),
                "linearization_products": sorted(products),
                "sample_words": [list(words[i]) for i in members[:4]],
            }
        )

    n_classes = len(classes)
    goal_words = sum(1 for i in range(len(words)) if world.goal(states[i]))
    goal_classes = sum(1 for g in class_goal if g)
    uc_goal = Fraction(goal_classes, n_classes)
    p_uh_goal = Fraction(goal_words, len(words))

    p_uh_word = Fraction(1, len(words))
    tv_ue_uh = sum(abs(a - p_uh_word) for a in pue_words) / 2
    tv_us_uh = sum(abs(a - p_uh_word) for a in pus_words) / 2
    tv_ue_us = sum(abs(a - b) for a, b in zip(pue_words, pus_words)) / 2
    tv_ue_uc = sum(abs(m - Fraction(1, n_classes)) for m in class_pue_mass) / 2
    tv_uh_uc = sum(abs(m - Fraction(1, n_classes)) for m in class_uh_mass) / 2
    tv_raw_ue_uh = sum(abs(a - p_uh_word) for a in pue_raw_words) / 2
    tv_raw_ue_us = sum(abs(a - b) for a, b in zip(pue_raw_words, pus_raw_words)) / 2
    pue_goal_raw = sum((pue_raw_words[i] for i in range(len(words)) if world.goal(states[i])), Fraction(0))
    pus_goal_raw = sum((pus_raw_words[i] for i in range(len(words)) if world.goal(states[i])), Fraction(0))
    normalized_goal_probs = [
        pue_words[i] for i in range(len(words)) if world.goal(states[i])
    ]
    normalized_b_min = (
        min((Fraction(1, 1) / x for x in normalized_goal_probs), default=None)
        if normalized_goal_probs and q_ue_total > 0
        else None
    )
    if normalized_b_min is not None:
        if normalized_b_min != q_ue_total * min(goal_products):
            raise AssertionError(
                "normalized selection b_min must equal Q_UE * raw min branch product"
            )

    endpoint_counts = Counter(rec["endpoint"] for rec in class_records)
    endpoints_all = {states[i] for i in range(len(words))}
    bijection = len(class_records) == len(endpoints_all) and all(
        c == 1 for c in endpoint_counts.values()
    )

    size_hist = dict(sorted(Counter(r["size"] for r in class_records).items()))

    return {
        "length": length,
        "independence": independence,
        "legal_word_count": len(words),
        "goal_word_count": goal_words,
        "trace_class_count": n_classes,
        "goal_trace_class_count": goal_classes,
        "endpoint_count": len(endpoints_all),
        "goal_endpoint_count": len(
            {states[i] for i in range(len(words)) if world.goal(states[i])}
        ),
        "class_endpoint_bijection": bijection,
        "class_size_histogram": size_hist,
        "classes_with_varying_I": sum(1 for r in class_records if r["varying_I"]),
        "classes_with_mixed_ever_hit_status": hit_mixed_classes,
        "operational_diamond_swap_checks": swap_checks,
        "nondiamond_legal_swaps": nondiamond_swaps,
        "static_indep_adjacent_pairs": part["static_indep_pairs"],
        "static_indep_verified_operational": part["static_indep_verified_operational"],
        "static_indep_failures": part["static_indep_failures"],
        "contextual_commutations_operational_not_footprint": part["contextual_commutations"],
        "P_UH_goal": fstr(p_uh_goal),
        "P_UE_goal": fstr(pue_goal),
        "P_US_goal": fstr(pus_goal),
        "P_UC_goal": fstr(uc_goal),
        "P_UE_goal_raw": fstr(pue_goal_raw),
        "P_US_goal_raw": fstr(pus_goal_raw),
        "completion_mass_Q_UE": fstr(q_ue_total),
        "completion_mass_Q_US": fstr(q_us_total),
        "TV_raw_PUE_vs_PUH_word": fstr(tv_raw_ue_uh),
        "TV_raw_PUE_vs_PUS_word": fstr(tv_raw_ue_us),
        "P_UE_word_prob_histogram": dict(
            sorted(pue_hist.items(), key=lambda kv: Fraction(kv[0]))
        ),
        "TV_PUE_vs_PUH_word": fstr(tv_ue_uh),
        "TV_PUS_vs_PUH_word": fstr(tv_us_uh),
        "TV_PUE_vs_PUS_word": fstr(tv_ue_us),
        "TV_PUE_vs_PUC_class": fstr(tv_ue_uc),
        "TV_PUH_vs_PUC_class": fstr(tv_uh_uc),
        "P_UE_mass_equals_P_US_mass_per_word": tv_ue_us == 0,
        "P_UE_equals_uniform_word_per_word": tv_ue_uh == 0,
        "min_goal_branch_product": min(goal_products) if goal_products else None,
        "min_goal_branch_product_raw": min(goal_products) if goal_products else None,
        "goal_branch_product_histogram": {
            str(k): v for k, v in sorted(Counter(goal_products).items())
        },
        "normalized_goal_b_min": (
            fstr(normalized_b_min) if normalized_b_min is not None else None
        ),
        "max_goal_word_probability_P_UE": (
            fstr(Fraction(1, 1) / normalized_b_min)
            if normalized_b_min is not None
            else None
        ),
        "min_goal_self_information_bits_approx": (
            log2_approx(normalized_b_min)
            if normalized_b_min is not None
            else None
        ),
        "class_records": class_records,
    }


def terminal_histories(
    world: ScheduledWorld, max_length: int = 20, max_histories: int = 1_000_000
) -> List[Tuple[Tuple[str, ...], Any]]:
    """All maximal finite histories: terminal states or budget exhaustion."""
    s0 = world.initial
    acts = world.actions()
    out: List[Tuple[Tuple[str, ...], Any]] = []

    def dfs(state: Any, prefix: Tuple[str, ...]) -> None:
        if len(out) > max_histories:
            raise RuntimeError("terminal history cap exceeded")
        en = world.enabled(state)
        if not en:
            out.append((prefix, state))
            return
        if len(prefix) >= max_length:
            out.append((prefix, state))
            return
        for a in en:
            nxt = world.apply(state, a)
            if nxt is not None:
                dfs(nxt, prefix + (a,))

    dfs(s0, ())
    return out


def fixed_length_summary(world: ScheduledWorld, length: int) -> Dict[str, Any]:
    """Lightweight normalized fixed-length exact law summary without trace classes.

    Returns raw sequential subprobability goal/hit masses in ``*_raw`` fields
    and completion masses in ``completion_mass_Q_UE``/``completion_mass_Q_US``;
    ``P_UE_*``/``P_US_*`` fields are the normalized sequential fixed-horizon
    laws ``q^norm = q/Q``.  ``min_goal_branch_product`` is the raw sequential
    prefix branch product ``B^seq`` and ``normalized_goal_b_min`` is
    ``Q_UE * min B^seq``.
    """
    recs = legal_words_with_data(world, length)
    words = [w for w, _st, _pu, _ps, _pr in recs]
    states = [st[-1] for _w, st, _pu, _ps, _pr in recs]
    q_ue = sum((pu for _w, _st, pu, _ps, _pr in recs), Fraction(0))
    q_us = sum((ps for _w, _st, _pu, ps, _pr in recs), Fraction(0))
    p_ue_goal_raw = sum(
        (pu for _w, st, pu, _ps, _pr in recs if world.goal(st[-1])), Fraction(0)
    )
    p_us_goal_raw = sum(
        (ps for _w, st, _pu, ps, _pr in recs if world.goal(st[-1])), Fraction(0)
    )
    p_ue_hit_raw = sum(
        (pu for _w, st, pu, _ps, _pr in recs if any(world.goal(s) for s in st)),
        Fraction(0),
    )
    p_us_hit_raw = sum(
        (ps for _w, st, _pu, ps, _pr in recs if any(world.goal(s) for s in st)),
        Fraction(0),
    )
    p_ue_goal = p_ue_goal_raw / q_ue if q_ue != 0 else Fraction(0)
    p_us_goal = p_us_goal_raw / q_us if q_us != 0 else Fraction(0)
    p_ue_hit = p_ue_hit_raw / q_ue if q_ue != 0 else Fraction(0)
    p_us_hit = p_us_hit_raw / q_us if q_us != 0 else Fraction(0)
    goal_words = sum(1 for s in states if world.goal(s))
    hit_words = sum(1 for _w, st, _pu, _ps, _pr in recs if any(world.goal(s) for s in st))
    goal_products = [
        pr for _w, st, _pu, _ps, pr in recs if world.goal(st[-1])
    ]
    normalized_goal_probs = [
        pu / q_ue for _w, st, pu, _ps, _pr in recs if world.goal(st[-1])
    ] if q_ue > 0 else []
    normalized_b_min = (
        min((Fraction(1, 1) / p for p in normalized_goal_probs), default=None)
        if normalized_goal_probs
        else None
    )
    if normalized_b_min is not None:
        if normalized_b_min != q_ue * min(goal_products):
            raise AssertionError(
                "normalized selection b_min must equal Q_UE * raw min branch product"
            )
    return {
        "length": length,
        "legal_word_count": len(words),
        "goal_word_count": goal_words,
        "goal_hit_word_count": hit_words,
        "P_UH_goal": fstr(Fraction(goal_words, len(words))),
        "P_UH_hit": fstr(Fraction(hit_words, len(words))),
        "P_UE_goal": fstr(p_ue_goal),
        "P_UE_hit": fstr(p_ue_hit),
        "P_US_goal": fstr(p_us_goal),
        "P_US_hit": fstr(p_us_hit),
        "P_UE_goal_raw": fstr(p_ue_goal_raw),
        "P_US_goal_raw": fstr(p_us_goal_raw),
        "P_UE_hit_raw": fstr(p_ue_hit_raw),
        "P_US_hit_raw": fstr(p_us_hit_raw),
        "completion_mass_Q_UE": fstr(q_ue),
        "completion_mass_Q_US": fstr(q_us),
        "min_goal_branch_product": min(goal_products) if goal_products else None,
        "min_goal_branch_product_raw": min(goal_products) if goal_products else None,
        "goal_branch_product_histogram": {
            str(k): v for k, v in sorted(Counter(goal_products).items())
        },
        "normalized_goal_b_min": (
            fstr(normalized_b_min) if normalized_b_min is not None else None
        ),
        "max_goal_word_probability_P_UE": (
            fstr(Fraction(1, 1) / normalized_b_min)
            if normalized_b_min is not None
            else None
        ),
        "min_goal_self_information_bits_approx": (
            log2_approx(normalized_b_min)
            if normalized_b_min is not None
            else None
        ),
    }
