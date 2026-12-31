"""Stage-3 exact finite stochastic local-event model and boundary examples.

Each stochastic action is a rational-probability choice among ordinary Stage-1
local events (each branch writes at most one site).  Exact probabilities are
computed with Fractions; eventual hitting probabilities solve finite linear
systems exactly.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

STAGE1 = Path(__file__).resolve().parents[2]
if str(STAGE1) not in sys.path:
    sys.path.append(str(STAGE1))
from core import Event, World, apply_event  # noqa: E402

State = Tuple[int, ...]


@dataclass(frozen=True)
class StochasticBranch:
    prob: Fraction
    event: Event


@dataclass
class StochasticAction:
    name: str
    branches: Tuple[StochasticBranch, ...]

    def __post_init__(self) -> None:
        if sum((b.prob for b in self.branches), Fraction(0)) != Fraction(1):
            raise ValueError(f"probabilities for {self.name} must sum to 1")
        if any(b.prob < 0 for b in self.branches):
            raise ValueError("negative probability")


@dataclass
class StochasticLocalWorld:
    n: int
    initial: State
    actions: Dict[str, StochasticAction]
    description: str = ""

    def step_distribution(self, state: State, action: str) -> Dict[State, Fraction]:
        act = self.actions[action]
        dist: Dict[State, Fraction] = {}
        for branch in act.branches:
            nxt = apply_event(World(self.n, state, {branch.event.name: branch.event}), state, branch.event.name)
            if nxt is None:
                continue
            dist[nxt] = dist.get(nxt, Fraction(0)) + branch.prob
        return dist


def _ev(name: str, reads: Tuple[int, ...], write: int, rule) -> Event:
    return Event(name, reads, write, rule)


def retry_repair_world() -> StochasticLocalWorld:
    # site0 role active, site1 status scratch; attempt repairs 0->1 with p=1/2,
    # stays damaged otherwise; once active both branches keep it active.
    repair = _ev("repair", (), 0, lambda reads, old: 1)
    stay = _ev("stay", (), 0, lambda reads, old: old)
    return StochasticLocalWorld(
        n=2, initial=(0, 0),
        actions={
            "attempt": StochasticAction("attempt", (
                StochasticBranch(Fraction(1, 2), repair),
                StochasticBranch(Fraction(1, 2), stay),
            )),
            "noop": StochasticAction("noop", (
                StochasticBranch(Fraction(1), _ev("noop", (), 0, lambda reads, old: old)),
            )),
        },
        description="retry repair: p=1/2 per attempt, almost-sure eventual repair",
    )


def risky_repair_world() -> StochasticLocalWorld:
    # site0 role, site1 fatal flag; branch repair sets role (if not dead),
    # branch fail sets fatal flag; once dead, repair branch returns 0.
    repair = _ev("repair", (1,), 0, lambda reads, old: 1 if reads[0] == 0 else 0)
    # fail branch only kills an unrepaired state; once repaired (site0=1) or
    # already dead (site1=1), success/failure states are absorbing.
    fail = _ev("fail", (0,), 1, lambda reads, old: 1 if reads[0] == 0 else 0)
    return StochasticLocalWorld(
        n=2, initial=(0, 0),
        actions={
            "attempt": StochasticAction("attempt", (
                StochasticBranch(Fraction(1, 2), repair),
                StochasticBranch(Fraction(1, 2), fail),
            )),
            "noop": StochasticAction("noop", (
                StochasticBranch(Fraction(1), _ev("noop", (), 0, lambda reads, old: old)),
            )),
        },
        description="risky repair: p=1/2 success, p=1/2 absorbing fatal failure",
    )


def deterministic_repair_world() -> StochasticLocalWorld:
    return StochasticLocalWorld(
        n=2, initial=(0, 0),
        actions={
            "attempt": StochasticAction("attempt", (
                StochasticBranch(Fraction(1), _ev("repair", (), 0, lambda reads, old: 1)),
            )),
        },
        description="deterministic repair control p=1",
    )


def noisy_decay_world() -> StochasticLocalWorld:
    # site0 active=1; event decay_or_hold: p=1/2 active->0, p=1/2 stay1;
    # from state0 both branches return 0 (absorbing failure).
    decay = _ev("decay", (), 0, lambda reads, old: 0)
    stay = _ev("stay", (), 0, lambda reads, old: old)
    return StochasticLocalWorld(
        n=2, initial=(1, 0),
        actions={
            "noise": StochasticAction("noise", (
                StochasticBranch(Fraction(1, 2), decay),
                StochasticBranch(Fraction(1, 2), stay),
            )),
        },
        description="noisy persistence: active marker survives each step with p=1/2, fails forever with p=1",
    )


def stochastic_growth_world() -> StochasticLocalWorld:
    # sites0..2 roles; initial (1,0,0). step1 activates site1 with p=1/2;
    # step2 activates site2 with p=1/2; no branch writes >1 site.
    set1 = _ev("set1", (0,), 1, lambda reads, old: 1 if reads[0] == 1 else old)
    noop0 = _ev("noop0", (), 0, lambda reads, old: old)
    set2 = _ev("set2", (1,), 2, lambda reads, old: 1 if reads[0] == 1 else old)
    return StochasticLocalWorld(
        n=3, initial=(1, 0, 0),
        actions={
            "step1": StochasticAction("step1", (
                StochasticBranch(Fraction(1, 2), set1),
                StochasticBranch(Fraction(1, 2), noop0),
            )),
            "step2": StochasticAction("step2", (
                StochasticBranch(Fraction(1, 2), set2),
                StochasticBranch(Fraction(1, 2), noop0),
            )),
        },
        description="stochastic accumulation 3 roles: each probabilistic step writes at most one site",
    )


def distribution_after_word(world: StochasticLocalWorld, start: State, actions: Sequence[str]) -> Dict[State, Fraction]:
    dist = {start: Fraction(1)}
    for a in actions:
        nxt: Dict[State, Fraction] = {}
        for st, p in dist.items():
            for st2, p2 in world.step_distribution(st, a).items():
                nxt[st2] = nxt.get(st2, Fraction(0)) + p * p2
        dist = nxt
    return dist


def prob_target_after_k(world: StochasticLocalWorld, start: State, action: str, target: Callable[[State], bool], k: int) -> Fraction:
    dist = distribution_after_word(world, start, [action] * k)
    return sum((p for st, p in dist.items() if target(st)), Fraction(0))


def reachable_states(world: StochasticLocalWorld, start: State, action: str) -> List[State]:
    seen = {start}
    q = [start]
    while q:
        st = q.pop()
        for nxt, p in world.step_distribution(st, action).items():
            if p > 0 and nxt not in seen:
                seen.add(nxt); q.append(nxt)
    return sorted(seen)


def _solve_linear(A: List[List[Fraction]], b: List[Fraction]) -> List[Fraction]:
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        pivot = None
        for r in range(col, n):
            if M[r][col] != 0:
                pivot = r; break
        if pivot is None:
            raise ValueError("singular linear system")
        M[col], M[pivot] = M[pivot], M[col]
        pv = M[col][col]
        M[col] = [x / pv for x in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                factor = M[r][col]
                M[r] = [M[r][c] - factor * M[col][c] for c in range(n + 1)]
    return [M[i][n] for i in range(n)]


def eventual_hitting_probability(world: StochasticLocalWorld, start: State, action: str, target: Callable[[State], bool]) -> Fraction:
    states = reachable_states(world, start, action)
    # states that can reach target in the positive-probability graph
    can_reach = set()
    for s in states:
        seen = {s}; q = [s]
        while q:
            u = q.pop()
            if target(u):
                can_reach.add(s); break
            for v, p in world.step_distribution(u, action).items():
                if p > 0 and v not in seen:
                    seen.add(v); q.append(v)
    non_target_reach = [s for s in states if not target(s) and s in can_reach]
    idx = {s: i for i, s in enumerate(non_target_reach)}
    m = len(non_target_reach)
    if m == 0:
        return Fraction(1) if target(start) else Fraction(0)
    A = [[Fraction(0) for _ in range(m)] for _ in range(m)]
    b = [Fraction(0) for _ in range(m)]
    for s in non_target_reach:
        i = idx[s]
        A[i][i] = Fraction(1)
        for nxt, p in world.step_distribution(s, action).items():
            if target(nxt):
                b[i] += p
            elif nxt in idx:
                A[i][idx[nxt]] -= p
            # else nxt cannot reach target -> contributes 0
    sol = _solve_linear(A, b)
    if start in idx:
        return sol[idx[start]]
    return Fraction(1) if target(start) else Fraction(0)


def analyze_world(name: str, world: StochasticLocalWorld, action: str, target: Callable[[State], bool], steps: Sequence[int]) -> Dict[str, Any]:
    h = eventual_hitting_probability(world, world.initial, action, target)
    positive = h > 0
    almost = h == 1
    probs = {str(k): str(prob_target_after_k(world, world.initial, action, target, k)) for k in steps}
    return {
        "description": world.description,
        "initial": list(world.initial),
        "action": action,
        "target": "state predicate declared in study",
        "step_probabilities": probs,
        "eventual_hitting_probability": str(h),
        "positive_probability_recovery": positive,
        "almost_sure_recovery": almost,
        "reachable_state_count": len(reachable_states(world, world.initial, action)),
    }


def build_study() -> Dict[str, Any]:
    repair_target = lambda st: st[0] == 1
    det = analyze_world("deterministic_repair", deterministic_repair_world(), "attempt", repair_target, (1, 2))
    retry = analyze_world("retry_repair", retry_repair_world(), "attempt", repair_target, (1, 2, 4))
    risky = analyze_world("risky_repair", risky_repair_world(), "attempt", repair_target, (1, 2, 4))
    noisy = analyze_world("noisy_decay", noisy_decay_world(), "noise", lambda st: st[0] == 0, (1, 2, 4))
    # Rename metrics for the noisy world: target is failure state.
    noisy["failure_step_probabilities"] = noisy.pop("step_probabilities")
    noisy["eventual_failure_probability"] = noisy.pop("eventual_hitting_probability")
    noisy["positive_probability_failure"] = noisy.pop("positive_probability_recovery")
    noisy["almost_sure_failure"] = noisy.pop("almost_sure_recovery")
    noisy["active_survival_step_probabilities"] = {"1": "1/2", "2": "1/4", "4": "1/16"}
    noisy["eventual_active_persistence_probability"] = "0"
    # Growth: fixed action sequences step1 then step2, target (1,1,1)
    gw = stochastic_growth_world()
    growth_target = lambda st: tuple(st) == (1, 1, 1)
    growth_words = {
        "len0": [],
        "step1_only": ["step1"],
        "step2_only": ["step2"],
        "step1_then_step2": ["step1", "step2"],
        "step1_twice": ["step1", "step1"],
    }
    growth_probs = {name: str(sum((p for st, p in distribution_after_word(gw, gw.initial, word).items() if growth_target(st)), Fraction(0))) for name, word in growth_words.items()}
    growth = {
        "description": gw.description,
        "initial": list(gw.initial),
        "word_probabilities": growth_probs,
        "prob_within_1_step": "0",
        "prob_after_optimal_2_step_word": growth_probs["step1_then_step2"],
        "pathwise_event_lower_bound": 2,
        "all_branches_one_site_write": True,
    }
    return {
        "study": "exact_finite_stochastic_local_event_semantics",
        "worlds": {
            "deterministic_repair": det,
            "retry_repair": retry,
            "risky_repair": risky,
            "noisy_decay": noisy,
        },
        "stochastic_growth": growth,
        "contrasts": {
            "positive_vs_almost_sure": "risky_repair has positive eventual recovery 1/2 but not almost-sure; retry_repair has eventual recovery 1 (almost-sure) with finite-horizon probabilities 1/2,3/4,15/16.",
            "noisy_persistence": "noisy_decay survival probabilities decay (1/2,1/4,1/16) and eventual recovery probability 0 (failure absorbs).",
            "pathwise_resource_bound": "Every branch in stochastic_growth writes one site; both roles must be written, so prob target within 1 event = 0, optimal 2-event word prob 1/4; this agrees with the one-site-write pathwise lower bound.",
        },
        "scope": "Finite rational stochastic local-event worlds (each branch is a Stage-1 one-site-write LocalEvent); exact eventual hitting probabilities solve finite rational linear systems; arbitrary adaptive stochastic controllers/infinite-state stochastic theory remain open.",
    }
