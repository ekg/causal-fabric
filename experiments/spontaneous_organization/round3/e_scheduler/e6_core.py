#!/usr/bin/env python3
"""E6 core: resource-constrained endogenous scheduling and selection attribution.

Round 3 Program E, subprogram E6.  Self-contained exact finite-world toolkit
(stdlib only; probabilities are ``fractions.Fraction``; branch products are
integers).  No global clock, metric, lattice, physical geometry, or external
planner is assumed.  The tiny finite worlds are constructed instruments, not
evidence of spontaneous organization.

The module contains:

* ``LocalWorld``: finite one-site-write local-event world with explicit
  ``reads``/``write`` footprints and exact enabledness (``None`` = disabled).
* Fixed-length legal histories and finite terminal histories with exact raw
  uniform-enabled-event (UE) and uniform-enabled-site (US) branch-product
  weights plus the normalized uniform-history (UH) law.  ``P^raw_UE`` and
  ``P^raw_US`` are probability laws when the declared history set has total
  mass 1 (maximal terminal histories of an absorbing/terminating world, or a
  fixed-length set with no early termination); fixed-horizon truncations with
  early termination give subprobability completion masses ``Z <= 1`` and
  completion-conditioned laws ``P^cond = P^raw / Z``.
* Exact Kullback-Leibler (KL) certificates: for rational laws ``P,Q`` the
  value is represented as ``(1/D) log2 R`` with rational ``R``, so bounds of
  the form ``KL(P||Q) >= log2 c`` are checked by integer/rational arithmetic,
  not floating point.
* State-feedback ("consistent") scheduler kernels, history-dependent kernels,
  and the acyclic Doob h-transform kernel; policy evaluation supports fixed
  horizons with early termination (raw subprobability completion masses,
  completion-conditioned laws, and early-termination deficit accounting).
* Exact world constructors used by ``run_study.py``:
    - ``make_w_tri``       baseline-separating three-site world (UE/US/UH).
    - ``make_w_site``      uniform-site vs uniform-event ordering flip.
    - ``make_w_raw``       one-state fixed-horizon path-goal world (no memory).
    - ``make_w_flag``      same word law; five-state executable: initial
                           decision state 0, first-event memory states 1/2,
                           goal terminal 3, fail terminal 4.
    - ``make_w_depth``     state revisited at different depths: UH is not a
                           consistent state-feedback kernel.
    - ``make_w_flag_build`` flag usable only after a forced build event;
                           six-state executable (forced mark 0, flag 1..5).
    - ``make_w_reuse``     one persistent structure reused over r stages.
    - ``make_w_ladder``    k-branch ladder, unique goal word.
    - ``make_w_charge``    charge prefix; increment vs set-to-L charge rule.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from math import gcd, log2
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Small exact-format helpers
# ---------------------------------------------------------------------------

def fstr(value: Fraction) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def lcm(a: int, b: int) -> int:
    return abs(a * b) // gcd(a, b) if a and b else 0


def log2_approx(value: Fraction) -> float:
    """Display-only base-2 logarithm of a positive rational."""
    value = Fraction(value)
    if value <= 0:
        raise ValueError("log2_approx requires a positive rational")
    return log2(value.numerator) - log2(value.denominator)


# ---------------------------------------------------------------------------
# Finite one-site-write local-event world
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class EventSpec:
    name: str
    reads: Tuple[int, ...]
    write: int
    rule: Callable[[Tuple[Any, ...], Any], Optional[Any]]


class LocalWorld:
    """Finite one-site-write local-event world.

    State is a tuple of site values.  An event reads declared sites plus the
    old value of its single write site and returns either a new value for that
    site or ``None`` (disabled).  All reachable values are finite in each
    constructed world.
    """

    def __init__(
        self,
        n_sites: int,
        initial: Tuple[Any, ...],
        events: Mapping[str, EventSpec],
        goal_state: Optional[Callable[[Tuple[Any, ...]], bool]] = None,
        goal_word: Optional[Callable[[Tuple[str, ...], Tuple[Tuple[Any, ...], ...]], bool]] = None,
        terminal_states: Optional[Callable[[Tuple[Any, ...]], bool]] = None,
        description: str = "",
    ) -> None:
        self.n_sites = int(n_sites)
        self.initial = tuple(initial)
        if len(self.initial) != self.n_sites:
            raise ValueError("initial state length must equal n_sites")
        self.events = dict(events)
        self._actions = tuple(sorted(self.events))
        self.goal_state = goal_state
        self.goal_word = goal_word
        self.terminal_states = terminal_states
        self.description = description

    def actions(self) -> Tuple[str, ...]:
        return self._actions

    def apply(self, state: Tuple[Any, ...], action: str) -> Optional[Tuple[Any, ...]]:
        ev = self.events[action]
        reads = tuple(state[i] for i in ev.reads)
        new_val = ev.rule(reads, state[ev.write])
        if new_val is None:
            return None
        out = list(state)
        out[ev.write] = new_val
        return tuple(out)

    def enabled(self, state: Tuple[Any, ...]) -> Tuple[str, ...]:
        return tuple(a for a in self._actions if self.apply(state, a) is not None)

    def site_of_action(self, action: str) -> int:
        return self.events[action].write

    def enabled_by_site(self, state: Tuple[Any, ...]) -> Dict[int, List[str]]:
        by_site: Dict[int, List[str]] = {}
        for a in self.enabled(state):
            by_site.setdefault(self.site_of_action(a), []).append(a)
        return by_site

    def active_sites(self, state: Tuple[Any, ...]) -> Tuple[int, ...]:
        return tuple(sorted(self.enabled_by_site(state)))

    def is_goal(self, word: Tuple[str, ...], prefix_states: Tuple[Tuple[Any, ...], ...]) -> bool:
        if self.goal_word is not None:
            return bool(self.goal_word(word, prefix_states))
        if self.goal_state is not None:
            return bool(self.goal_state(prefix_states[-1]))
        raise ValueError("world has no goal predicate")

    def is_terminal(self, state: Tuple[Any, ...]) -> bool:
        if self.terminal_states is not None:
            return bool(self.terminal_states(state))
        return not self.enabled(state)


# ---------------------------------------------------------------------------
# Exact history enumeration and laws
# ---------------------------------------------------------------------------

def fixed_histories(world: LocalWorld, length: int, max_histories: int = 2_000_000) -> List[Dict[str, Any]]:
    """All legal words of exactly ``length`` steps with exact raw UE/US weights.

    The raw weights need not sum to 1: branches that terminate before
    ``length`` steps are absent, so the totals are the completion masses
    ``Z_UE, Z_US = Pr(reach length) <= 1``.
    """
    out: List[Dict[str, Any]] = []

    def dfs(
        state: Tuple[Any, ...],
        word: Tuple[str, ...],
        states: Tuple[Tuple[Any, ...], ...],
        p_ue: Fraction,
        p_us: Fraction,
        product: int,
    ) -> None:
        if len(out) > max_histories:
            raise RuntimeError("history cap exceeded")
        if len(word) == length:
            out.append(
                {
                    "word": word,
                    "prefix_states": states,
                    "P_UE": p_ue,
                    "P_US": p_us,
                    "product": product,
                }
            )
            return
        en = world.enabled(state)
        if not en:
            return
        by_site = world.enabled_by_site(state)
        n_sites = len(by_site)
        n_events = len(en)
        for a in en:
            nxt = world.apply(state, a)
            if nxt is None:  # pragma: no cover - guarded by enabled()
                continue
            site = world.site_of_action(a)
            k_site = len(by_site[site])
            dfs(
                nxt,
                word + (a,),
                states + (nxt,),
                p_ue * Fraction(1, n_events),
                p_us * Fraction(1, n_sites * k_site),
                product * n_events,
            )

    dfs(world.initial, (), (world.initial,), Fraction(1), Fraction(1), 1)
    return out


def terminal_histories(world: LocalWorld, max_depth: int = 50, max_histories: int = 2_000_000) -> List[Dict[str, Any]]:
    """All maximal finite histories (stop at terminal states or dead ends).

    For an absorbing/terminating world these maximal histories carry raw
    UE/US weights summing to 1, i.e. they are probability laws.
    """
    out: List[Dict[str, Any]] = []

    def dfs(
        state: Tuple[Any, ...],
        word: Tuple[str, ...],
        states: Tuple[Tuple[Any, ...], ...],
        p_ue: Fraction,
        p_us: Fraction,
        product: int,
    ) -> None:
        if len(out) > max_histories:
            raise RuntimeError("history cap exceeded")
        if len(word) > max_depth:
            raise RuntimeError("max depth exceeded; world may be infinite")
        en = world.enabled(state)
        if world.is_terminal(state) or not en:
            out.append(
                {
                    "word": word,
                    "prefix_states": states,
                    "P_UE": p_ue,
                    "P_US": p_us,
                    "product": product,
                }
            )
            return
        by_site = world.enabled_by_site(state)
        n_sites = len(by_site)
        n_events = len(en)
        for a in en:
            nxt = world.apply(state, a)
            if nxt is None:  # pragma: no cover
                continue
            site = world.site_of_action(a)
            k_site = len(by_site[site])
            dfs(
                nxt,
                word + (a,),
                states + (nxt,),
                p_ue * Fraction(1, n_events),
                p_us * Fraction(1, n_sites * k_site),
                product * n_events,
            )

    dfs(world.initial, (), (world.initial,), Fraction(1), Fraction(1), 1)
    return out


def histories(world: LocalWorld, length: Optional[int] = None) -> List[Dict[str, Any]]:
    """Fixed-length histories when ``length`` is given, else terminal histories."""
    if length is None:
        return terminal_histories(world)
    return fixed_histories(world, length)


def records_with_uniform(records: Sequence[Dict[str, Any]], world: LocalWorld) -> List[Dict[str, Any]]:
    """Attach UH weight, product branch counts, and goal flag to records."""
    n = len(records)
    out = []
    for rec in records:
        word = rec["word"]
        states = rec["prefix_states"]
        entry = dict(rec)
        entry["P_UH"] = Fraction(1, n)
        entry["goal"] = world.is_goal(word, states)
        if "product" not in entry:
            entry["product"] = rec.get("product", 1)
        out.append(entry)
    return out


def law_from_records(records: Sequence[Dict[str, Any]], key: str) -> Dict[Tuple[str, ...], Fraction]:
    return {rec["word"]: Fraction(rec[key]) for rec in records}


RAW_WEIGHT_KEYS: Tuple[str, ...] = ("P_UE", "P_US", "P_UH")


def raw_weight_dicts(records: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Declared raw branch-product weights and completion masses for ``records``.

    ``records`` is a declared finite history set ``H`` (fixed-length or
    terminal).  Returns a dict with:

    * ``"weights"``: ``{key: {word: Fraction}}`` for ``P_UE``, ``P_US``,
      ``P_UH``;
    * ``"completion_mass"``: ``{key: Fraction}`` = total raw mass
      ``Z = sum_{h in H} weight(h)``;
    * ``"is_probability_law"``: ``{key: bool}`` = (completion mass == 1);
    * ``"history_count"``: ``|H|``.

    ``P_UE`` and ``P_US`` are raw products of local state-feedback branch
    factors and need not sum to 1: on a fixed-length history set that
    truncates branches which terminated early, ``Z_UE`` and ``Z_US`` are
    subprobability completion masses in ``(0, 1]``.  They are probability
    laws exactly when the mass is 1 (maximal terminal histories of an
    absorbing/terminating world, or a fixed-length set with no early
    termination).  ``P_UH = 1/|H|`` is normalized on any nonempty finite set.
    Raw masses outside ``(0, 1]`` are rejected.
    """
    n = len(records)
    if n == 0:
        raise ValueError("raw_weight_dicts requires a nonempty history set")
    weights = {key: law_from_records(records, key) for key in RAW_WEIGHT_KEYS}
    masses = {key: sum(weights[key].values(), Fraction(0)) for key in RAW_WEIGHT_KEYS}
    if masses["P_UH"] != 1:
        raise AssertionError(f"P_UH must be normalized (sum={masses['P_UH']})")
    for key in ("P_UE", "P_US"):
        if masses[key] <= 0:
            raise AssertionError(f"{key} raw completion mass must be positive")
        if masses[key] > 1:
            raise AssertionError(
                f"{key} raw completion mass {masses[key]} exceeds 1; "
                "declared history set is not a finite branch-product population"
            )
    return {
        "weights": weights,
        "completion_mass": masses,
        "is_probability_law": {key: masses[key] == 1 for key in RAW_WEIGHT_KEYS},
        "history_count": n,
    }


def law_dicts(
    records: Sequence[Dict[str, Any]], normalize: bool = False
) -> Dict[str, Dict[Tuple[str, ...], Fraction]]:
    """Word laws from history records.

    With ``normalize=False`` (default) the declared raw weights are returned
    unchanged: ``P_UE`` and ``P_US`` may be subprobability weights with
    completion mass ``Z`` in ``(0, 1]`` when the declared finite history set
    ``H`` is a fixed-length truncation with early termination (mass > 1 is
    rejected).  With ``normalize=True`` the completion-conditioned laws
    ``P^cond = P^raw / Z`` are returned; they are normalized probability laws
    and coincide with the raw weights whenever ``Z = 1`` (maximal terminal
    histories or fixed-length sets with no early termination).
    """
    raw = raw_weight_dicts(records)
    if not normalize:
        return raw["weights"]
    out: Dict[str, Dict[Tuple[str, ...], Fraction]] = {}
    for key in RAW_WEIGHT_KEYS:
        z = raw["completion_mass"][key]
        out[key] = {w: p / z for w, p in raw["weights"][key].items()}
    return out


def normalized_law_dicts(
    records: Sequence[Dict[str, Any]]
) -> Dict[str, Dict[Tuple[str, ...], Fraction]]:
    """Completion-conditioned probability laws ``P^cond = P^raw / Z``."""
    return law_dicts(records, normalize=True)


def goal_law(law: Mapping[Tuple[str, ...], Fraction], goal_map: Mapping[Tuple[str, ...], bool]) -> Fraction:
    return sum((p for w, p in law.items() if goal_map[w]), Fraction(0))


def conditional_law(
    law: Mapping[Tuple[str, ...], Fraction], goal_map: Mapping[Tuple[str, ...], bool]
) -> Dict[Tuple[str, ...], Fraction]:
    mass = goal_law(law, goal_map)
    if mass <= 0:
        raise ValueError("goal has zero mass")
    return {w: p / mass for w, p in law.items() if goal_map[w] and p > 0}


def fixed_horizon_law_summary(world: LocalWorld, length: int) -> Dict[str, Any]:
    """Raw and completion-conditioned law summary on a fixed-length set.

    Enumerates all legal words of exactly ``length`` steps via
    ``fixed_histories`` and returns the raw weights, completion masses
    ``Z_UE, Z_US <= 1`` (``Z_UH = 1``), the normalized laws obtained with
    ``law_dicts(records, normalize=True)``, and the normalized goal
    probabilities / goal-conditional laws.  Raises ``ValueError`` if a
    completion mass or a normalized goal mass is zero.
    """
    recs = records_with_uniform(fixed_histories(world, length), world)
    raw = raw_weight_dicts(recs)
    goal_map = {r["word"]: r["goal"] for r in recs}
    normalized = law_dicts(recs, normalize=True)
    normalized_goal = {key: goal_law(normalized[key], goal_map) for key in RAW_WEIGHT_KEYS}
    normalized_goal_conditional = {
        key: conditional_law(normalized[key], goal_map)
        for key in RAW_WEIGHT_KEYS
        if normalized_goal[key] > 0
    }
    return {
        "records": recs,
        "goal_map": goal_map,
        "raw": raw,
        "normalized_laws": normalized,
        "normalized_goal_mass": normalized_goal,
        "normalized_goal_conditional": normalized_goal_conditional,
    }


# ---------------------------------------------------------------------------
# Exact KL certificates
# ---------------------------------------------------------------------------

def kl_logarg(P: Mapping[Tuple[str, ...], Fraction], Q: Mapping[Tuple[str, ...], Fraction]) -> Tuple[Fraction, int]:
    """Return ``(R,D)`` with ``KL(P||Q) = (1/D) log2 R`` exactly.

    Requires ``supp(P) subset supp(Q)`` and sums equal to 1.  All P/Q values
    are positive rationals on the support of P.
    """
    if sum(P.values(), Fraction(0)) != 1:
        raise ValueError("P must sum to 1")
    if sum(Q.values(), Fraction(0)) != 1:
        raise ValueError("Q must sum to 1")
    D = 1
    for p in P.values():
        p = Fraction(p)
        if p > 0:
            D = lcm(D, p.denominator)
    R = Fraction(1)
    for w, p in P.items():
        p = Fraction(p)
        if p == 0:
            continue
        q = Fraction(Q[w])
        if q <= 0:
            raise ValueError("P is not absolutely continuous with respect to Q")
        n = p * D
        if n.denominator != 1:  # pragma: no cover - D is a common denominator
            raise AssertionError("non-integer exponent")
        R *= (p / q) ** n.numerator
    return R, D


def kl_cmp_log2(P: Mapping[Tuple[str, ...], Fraction], Q: Mapping[Tuple[str, ...], Fraction], c: Fraction | int) -> int:
    """Compare KL(P||Q) with log2(c): return -1, 0, or +1."""
    c = Fraction(c)
    if c <= 0:
        raise ValueError("comparison constant must be positive")
    R, D = kl_logarg(P, Q)
    rhs = c ** D
    return (R > rhs) - (R < rhs)


def kl_equal_log2(P: Mapping[Tuple[str, ...], Fraction], Q: Mapping[Tuple[str, ...], Fraction], c: Fraction | int) -> bool:
    return kl_cmp_log2(P, Q, c) == 0


def kl_approx_bits(P: Mapping[Tuple[str, ...], Fraction], Q: Mapping[Tuple[str, ...], Fraction]) -> float:
    """Display-only float KL in bits."""
    total = 0.0
    for w, p in P.items():
        p = Fraction(p)
        if p == 0:
            continue
        q = Fraction(Q[w])
        total += float(p) * (log2_approx(p) - log2_approx(q))
    return total


def bernoulli_kl_logarg(p: Fraction, q: Fraction) -> Tuple[Fraction, int]:
    """KL(Bernoulli(p) || Bernoulli(q)) in the same (R,D) certificate form."""
    p, q = Fraction(p), Fraction(q)
    if not (0 <= p <= 1 and 0 <= q <= 1):
        raise ValueError("probabilities must lie in [0,1]")
    if p == 0:
        return Fraction(1, 1 - q), 1
    if p == 1:
        return Fraction(1, q), 1
    return kl_logarg({("0",): p, ("1",): 1 - p}, {("0",): q, ("1",): 1 - q})


# ---------------------------------------------------------------------------
# Policies
# ---------------------------------------------------------------------------

Kernel = Callable[[Tuple[Any, ...], Tuple[str, ...]], Mapping[str, Fraction]]


def policy_histories(
    world: LocalWorld,
    kernel: Kernel,
    length: Optional[int] = None,
    max_depth: int = 50,
    max_histories: int = 2_000_000,
    stats: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """Induced history records under a kernel ``kernel(state, prefix)``.

    If ``length`` is given, stop after exactly that many successful events.
    A branch that reaches a terminal state (``world.is_terminal(state)`` is
    true, even if some events remain enabled) or a state with no enabled
    events before ``length`` terminates early and contributes no length-L
    history; the kernel is not called on such a state.  If ``length`` is
    ``None``, stop at terminal states/dead ends and record them (terminal-
    history convention, unchanged).  Zero-probability branches are omitted
    from the support.  Kernel validation (support subset of enabled actions,
    nonnegative probabilities, total 1) applies only on active branches.

    If ``stats`` is supplied, it is cleared and filled with:

    * ``"history_count"``: number of returned records;
    * ``"completion_mass"``: sum of returned branch products;
    * ``"early_termination_mass"``: total mass of dropped early branches;
    * ``"early_termination_deficit"``: ``1 - completion_mass``;
    * ``"early_terminated_branches"``: list of dicts with ``word``, ``state``,
      ``P``, ``depth`` and ``reason`` (``"terminal"`` or
      ``"no_enabled_events"``).

    For a valid kernel, ``completion_mass + early_termination_mass == 1``.
    """
    out: List[Dict[str, Any]] = []
    dropped: List[Dict[str, Any]] = []

    def dfs(state: Tuple[Any, ...], word: Tuple[str, ...], states: Tuple[Tuple[Any, ...], ...], p: Fraction) -> None:
        if len(out) > max_histories:
            raise RuntimeError("policy history cap exceeded")
        if length is not None:
            if len(word) == length:
                out.append({"word": word, "prefix_states": states, "P": p})
                return
            en_now = world.enabled(state)
            is_term = world.is_terminal(state)
            if is_term or not en_now:
                dropped.append(
                    {
                        "word": word,
                        "state": state,
                        "P": p,
                        "depth": len(word),
                        "reason": "terminal" if is_term else "no_enabled_events",
                    }
                )
                return
        else:
            en_now = world.enabled(state)
            if world.is_terminal(state) or not en_now:
                out.append({"word": word, "prefix_states": states, "P": p})
                return
            if len(word) > max_depth:
                raise RuntimeError("max depth exceeded")
        en = world.enabled(state)
        if not en:  # pragma: no cover - terminal/dead branches returned above
            raise AssertionError("unreachable: nonterminal state has no enabled action")
        dist = dict(kernel(state, word))
        if not set(dist).issubset(set(en)):
            raise AssertionError("kernel assigns positive probability to a disabled action")
        for a, prob in dist.items():
            prob = Fraction(prob)
            if prob < 0:
                raise AssertionError("negative probability")
        if sum((Fraction(v) for v in dist.values()), Fraction(0)) != 1:
            raise AssertionError("kernel does not sum to 1")
        for a, prob in dist.items():
            prob = Fraction(prob)
            if prob == 0:
                continue
            nxt = world.apply(state, a)
            if nxt is None:
                raise AssertionError("positive probability on disabled action")
            dfs(nxt, word + (a,), states + (nxt,), p * prob)

    dfs(world.initial, (), (world.initial,), Fraction(1))
    completion_mass = sum((r["P"] for r in out), Fraction(0))
    early_mass = sum((d["P"] for d in dropped), Fraction(0))
    if completion_mass + early_mass != 1:
        raise AssertionError("policy branch masses do not sum to 1")
    if stats is not None:
        stats.clear()
        stats.update(
            {
                "history_count": len(out),
                "completion_mass": completion_mass,
                "early_termination_mass": early_mass,
                "early_termination_deficit": Fraction(1) - completion_mass,
                "early_terminated_branches": dropped,
            }
        )
    return out


def policy_completion_mass(
    world: LocalWorld, kernel: Kernel, length: Optional[int] = None
) -> Fraction:
    """Raw branch-product completion mass ``Z`` induced by ``kernel``.

    On fixed-length sets this is ``Pr(reach exactly length successful
    events) = 1 - early_termination_mass`` in ``[0, 1]``; on terminal
    histories (``length=None``) it equals 1 for valid kernels.
    """
    return sum((r["P"] for r in policy_histories(world, kernel, length=length)), Fraction(0))


def policy_law(
    world: LocalWorld,
    kernel: Kernel,
    length: Optional[int] = None,
    normalize: bool = False,
) -> Dict[Tuple[str, ...], Fraction]:
    """Raw or completion-conditioned induced law on policy histories.

    With ``normalize=False`` (default) the raw branch-product law is returned
    unchanged.  On maximal terminal histories (``length=None``) and
    fixed-length sets without early termination its total mass is 1; on a
    fixed-length set with early termination it is a subprobability law with
    completion mass ``Z`` in ``[0, 1]`` (``Z > 1`` raises ``ValueError``).
    With ``normalize=True`` the completion-conditioned law
    ``P^cond = P^raw / Z`` is returned and ``Z == 0`` raises ``ValueError``.
    """
    recs = policy_histories(world, kernel, length=length)
    law = {r["word"]: r["P"] for r in recs}
    total = sum(law.values(), Fraction(0))
    if total > 1:
        raise ValueError(f"policy branch-product mass {total} exceeds 1")
    if normalize:
        if total <= 0:
            raise ValueError("cannot normalize zero completion mass")
        return {w: p / total for w, p in law.items()}
    return law


def policy_goal_law(
    world: LocalWorld,
    kernel: Kernel,
    length: Optional[int] = None,
    normalize: bool = False,
) -> Tuple[Fraction, Dict[Tuple[str, ...], Fraction]]:
    """Goal mass and law under raw or completion-conditioned normalization.

    ``normalize=False`` (default) returns ``(raw_goal_mass, raw_law)`` where
    ``raw_law`` is the raw branch-product (sub)probability law and
    ``raw_goal_mass = sum_{h goal} raw_law(h)``.  ``normalize=True`` returns
    ``(normalized_goal_prob, normalized_law)`` where
    ``normalized_law = raw_law / Z`` is the completion-conditioned law and
    ``normalized_goal_prob = raw_goal_mass / Z`` is the goal probability under
    that normalized law; it raises ``ValueError`` if ``Z == 0``.  The
    goal-conditional law ``raw_law(. | goal)`` (which puts mass 1 on the goal
    subset) is a separate object returned by ``conditional_law``.
    """
    recs = policy_histories(world, kernel, length=length)
    raw_law = {r["word"]: r["P"] for r in recs}
    total = sum(raw_law.values(), Fraction(0))
    if total > 1:
        raise ValueError(f"policy branch-product mass {total} exceeds 1")
    goal_map = {r["word"]: world.is_goal(r["word"], r["prefix_states"]) for r in recs}
    raw_goal_mass = goal_law(raw_law, goal_map)
    if normalize:
        if total <= 0:
            raise ValueError("cannot normalize zero completion mass")
        return raw_goal_mass / total, {w: p / total for w, p in raw_law.items()}
    return raw_goal_mass, raw_law


def state_kernel(table: Callable[[Tuple[Any, ...]], Mapping[str, Fraction]]) -> Kernel:
    """Wrap a state-only distribution table as a policy kernel."""
    return lambda state, _word: table(state)


def uniform_ue_kernel(world: LocalWorld) -> Kernel:
    def kernel(state: Tuple[Any, ...], _word: Tuple[str, ...]) -> Dict[str, Fraction]:
        en = world.enabled(state)
        return {a: Fraction(1, len(en)) for a in en}

    return kernel


def uniform_us_kernel(world: LocalWorld) -> Kernel:
    def kernel(state: Tuple[Any, ...], _word: Tuple[str, ...]) -> Dict[str, Fraction]:
        by_site = world.enabled_by_site(state)
        n_sites = len(by_site)
        out: Dict[str, Fraction] = {}
        for site, acts in by_site.items():
            p = Fraction(1, n_sites * len(acts))
            for a in acts:
                out[a] = p
        return out

    return kernel


# ---------------------------------------------------------------------------
# Acyclic Doob h-transform (endpoint reachability)
# ---------------------------------------------------------------------------

def doob_h(world: LocalWorld, state: Tuple[Any, ...]) -> Fraction:
    """P_UE(hit goal_state from state) for acyclic worlds; recursion is exact."""
    @lru_cache(maxsize=None)
    def h(s: Tuple[Any, ...]) -> Fraction:
        if world.goal_state is not None and world.goal_state(s):
            return Fraction(1)
        en = world.enabled(s)
        if not en:
            return Fraction(0)
        return sum((h(world.apply(s, a)) for a in en), Fraction(0)) / len(en)  # type: ignore[arg-type]

    return h(state)


def doob_kernel(world: LocalWorld) -> Kernel:
    """State-feedback Doob h-transform kernel (uniform baseline, acyclic worlds)."""
    def kernel(state: Tuple[Any, ...], _word: Tuple[str, ...]) -> Dict[str, Fraction]:
        en = world.enabled(state)
        h = doob_h(world, state)
        if h == 0:
            return {a: Fraction(1, len(en)) for a in en}
        return {
            a: (Fraction(1, len(en)) * doob_h(world, world.apply(state, a))) / h  # type: ignore[arg-type]
            for a in en
        }

    return kernel


def state_kernel_kl_certificate(
    world: LocalWorld, kernel: Kernel, state: Tuple[Any, ...]
) -> Tuple[Fraction, int]:
    """Exact conditional KL certificate of a state-feedback kernel vs UE uniform.

    Returns ``(R, D)`` such that
    ``KL(kernel(.|state) || Uniform(En(state))) = (1/D) log2 R``.
    """
    en = world.enabled(state)
    if not en:
        raise ValueError("state has no enabled actions")
    dist = dict(kernel(state, ()))
    if set(dist) - set(en):
        raise ValueError("kernel uses disabled action")
    P = {(a,): Fraction(dist.get(a, 0)) for a in en}
    Q = {(a,): Fraction(1, len(en)) for a in en}
    return kl_logarg(P, Q)


def doob_state_kl_contributions(world: LocalWorld) -> List[Dict[str, Any]]:
    """Per-decision-state expected KL contributions of the Doob kernel.

    For acyclic worlds, computes for each reachable nonterminal state its Doob
    visit probability (from terminal histories; each state is visited at most
    once), Doob kernel distribution, and conditional KL certificate ``(R, D)``
    against the uniform enabled-event baseline at that state.
    """
    kernel = doob_kernel(world)
    recs = policy_histories(world, kernel)
    states: List[Tuple[Any, ...]] = []
    for rec in recs:
        for s in rec["prefix_states"]:
            if world.enabled(s) and s not in states:
                states.append(s)
    states.sort()
    out: List[Dict[str, Any]] = []
    for s in states:
        visit = sum((r["P"] for r in recs if s in r["prefix_states"]), Fraction(0))
        dist = dict(kernel(s, ()))
        en = world.enabled(s)
        R, D = state_kernel_kl_certificate(world, kernel, s)
        out.append(
            {
                "state": s,
                "visit_probability": visit,
                "kernel": {a: Fraction(dist.get(a, 0)) for a in en},
                "conditional_KL_R": R,
                "conditional_KL_D": D,
            }
        )
    return out


# ---------------------------------------------------------------------------
# World constructors
# ---------------------------------------------------------------------------

def make_w_tri() -> LocalWorld:
    """Three-site world separating UE, US, and UH at fixed horizon 2."""
    events = {
        "a": EventSpec("a", (0, 1, 2), 0, lambda reads, old: 1 if reads == (0, 0, 0) else None),
        "c": EventSpec("c", (0, 1, 2), 0, lambda reads, old: 2 if reads == (0, 0, 0) else None),
        "b": EventSpec("b", (0, 1, 2), 1, lambda reads, old: 1 if reads == (0, 0, 0) else None),
        "a'": EventSpec("a'", (0, 1, 2), 2, lambda reads, old: 1 if reads == (1, 0, 0) else None),
        "c1": EventSpec("c1", (0, 1, 2), 2, lambda reads, old: 1 if reads == (2, 0, 0) else None),
        "c2": EventSpec("c2", (0, 1, 2), 1, lambda reads, old: 2 if reads == (2, 0, 0) else None),
        "b1": EventSpec("b1", (0, 1, 2), 2, lambda reads, old: 1 if reads == (0, 1, 0) else None),
        "b2": EventSpec("b2", (0, 1, 2), 0, lambda reads, old: 2 if reads == (0, 1, 0) else None),
    }
    return LocalWorld(
        3,
        (0, 0, 0),
        events,
        goal_state=lambda s: s[2] == 1,
        description="three-site UE/US/UH separator, fixed horizon 2",
    )


def make_w_site() -> LocalWorld:
    """One state, site0 has 1 event, site1 has 2 events; goal = first event a."""
    events = {
        "a": EventSpec("a", (), 0, lambda reads, old: old),
        "b": EventSpec("b", (), 1, lambda reads, old: old),
        "c": EventSpec("c", (), 1, lambda reads, old: old),
    }
    return LocalWorld(
        2,
        (0, 0),
        events,
        goal_word=lambda word, _states: word[0] == "a",
        description="uniform-site vs uniform-event ordering flip, fixed horizon 2",
    )


def make_w_raw() -> LocalWorld:
    """One state with two self-loops; goal = length-2 word containing 'a'."""
    events = {
        "a": EventSpec("a", (), 0, lambda reads, old: old),
        "b": EventSpec("b", (), 0, lambda reads, old: old),
    }
    return LocalWorld(
        1,
        (0,),
        events,
        goal_word=lambda word, _states: "a" in word,
        description="no internal memory, fixed horizon 2, path goal 'contains a'",
    )


def make_w_flag() -> LocalWorld:
    """Same 4-word UE law as W_raw; five-state first-event memory executable.

    States (one site):
      0  initial decision phase, enabled ``a1,b1``;
      1  first-event memory (``a1`` seen), enabled ``a2,b2``, both to goal 3;
      2  first-event memory (``b1`` seen), enabled ``rescue,fail``
         (``rescue`` to goal 3, ``fail`` to state 4);
      3  goal terminal; 4 fail terminal.

    The first-event memory is one binary distinction separating states 1 and 2;
    state 0 is a separate initial decision phase with its own kernel
    ``(a1: 2/3, b1: 1/3)``.  The executable has five states total, three of
    them decision states (0, 1, 2).
    """
    events = {
        "a1": EventSpec("a1", (0,), 0, lambda reads, old: 1 if old == 0 else None),
        "b1": EventSpec("b1", (0,), 0, lambda reads, old: 2 if old == 0 else None),
        "a2": EventSpec("a2", (0,), 0, lambda reads, old: 3 if old == 1 else None),
        "b2": EventSpec("b2", (0,), 0, lambda reads, old: 3 if old == 1 else None),
        "rescue": EventSpec("rescue", (0,), 0, lambda reads, old: 3 if old == 2 else None),
        "fail": EventSpec("fail", (0,), 0, lambda reads, old: 4 if old == 2 else None),
    }
    return LocalWorld(
        1,
        (0,),
        events,
        goal_state=lambda s: s[0] == 3,
        description="five-state first-event memory flag, fixed horizon 2",
    )


def make_w_depth() -> LocalWorld:
    """State 0 revisited at depth 0 and depth 1; UH is depth-dependent."""
    events = {
        "a": EventSpec("a", (), 0, lambda reads, old: 0 if old == 0 else None),
        "b": EventSpec("b", (), 0, lambda reads, old: 1 if old == 0 else None),
        "c": EventSpec("c", (), 0, lambda reads, old: 1 if old == 1 else None),
    }
    return LocalWorld(
        1,
        (0,),
        events,
        goal_state=lambda s: s[0] == 1,
        description="state 0 revisited across depths, fixed horizon 2",
    )


def make_w_flag_build() -> LocalWorld:
    """W_flag memory flag usable only after one forced build event.

    Six-state executable: state 0 is the forced ``mark`` phase, states 1..5
    mirror the five W_flag states (1 initial decision of the flag, 2/3 memory,
    4 goal terminal, 5 fail terminal).
    """
    events = {
        "mark": EventSpec("mark", (0,), 0, lambda reads, old: 1 if old == 0 else None),
        "a1": EventSpec("a1", (0,), 0, lambda reads, old: 2 if old == 1 else None),
        "b1": EventSpec("b1", (0,), 0, lambda reads, old: 3 if old == 1 else None),
        "a2": EventSpec("a2", (0,), 0, lambda reads, old: 4 if old == 2 else None),
        "b2": EventSpec("b2", (0,), 0, lambda reads, old: 4 if old == 2 else None),
        "rescue": EventSpec("rescue", (0,), 0, lambda reads, old: 4 if old == 3 else None),
        "fail": EventSpec("fail", (0,), 0, lambda reads, old: 5 if old == 3 else None),
    }
    return LocalWorld(
        1,
        (0,),
        events,
        goal_state=lambda s: s[0] == 4,
        description="six-state forced-build first-event memory flag, fixed horizon 3",
    )


def make_w_reuse(r: int) -> LocalWorld:
    """One build event writes structure reused over r later forced stages."""
    if r < 1:
        raise ValueError("r must be >= 1")
    fail_value = r + 2
    events: Dict[str, EventSpec] = {
        "build": EventSpec("build", (0, 1), 0, lambda reads, old: 1 if reads == (0, 0) else None),
        "direct": EventSpec("direct", (0, 1), 1, lambda reads, old: 1 if reads == (0, 0) else None),
    }
    for j in range(r):
        events[f"forced_{j}"] = EventSpec(
            f"forced_{j}", (0, 1), 1, lambda reads, old, j=j: (j + 1) if reads == (1, j) else None
        )
    for j in range(1, r + 1):
        events[f"good_{j}"] = EventSpec(
            f"good_{j}", (0, 1), 1, lambda reads, old, j=j, fv=fail_value: (j + 1) if reads == (0, j) else None
        )
        events[f"poison_{j}"] = EventSpec(
            f"poison_{j}", (0, 1), 1, lambda reads, old, j=j, fv=fail_value: fv if reads == (0, j) else None
        )

    def is_goal(s: Tuple[Any, ...]) -> bool:
        return (s[0] == 1 and s[1] == r) or (s[0] == 0 and s[1] == r + 1)

    def is_terminal(s: Tuple[Any, ...]) -> bool:
        return is_goal(s) or (s[0] == 0 and s[1] == fail_value)

    world = LocalWorld(
        2,
        (0, 0),
        events,
        goal_state=is_goal,
        terminal_states=is_terminal,
        description=f"structure reuse over r={r} forced stages",
    )
    world._fail_value = fail_value  # type: ignore[attr-defined]
    world._is_goal = is_goal  # type: ignore[attr-defined]
    return world


def make_w_ladder(L: int, k: int) -> LocalWorld:
    """k-branch ladder of length L with one good and k-1 poison actions/stage."""
    if L < 1 or k < 2:
        raise ValueError("need L>=1, k>=2")
    fail = L + 1
    events: Dict[str, EventSpec] = {}
    for j in range(L):
        events[f"good_{j}"] = EventSpec(
            f"good_{j}", (0,), 0, lambda reads, old, j=j: (j + 1) if old == j else None
        )
        for m in range(1, k):
            events[f"bad_{j}_{m}"] = EventSpec(
                f"bad_{j}_{m}", (0,), 0, lambda reads, old, j=j, fail=fail: fail if old == j else None
            )
    return LocalWorld(
        1,
        (0,),
        events,
        goal_state=lambda s: s[0] == L,
        terminal_states=lambda s: s[0] in (L, fail),
        description=f"k={k} branch ladder length L={L}, unique goal word",
    )


def make_w_charge(L: int, k: int, mode: str) -> LocalWorld:
    """Ladder preceded by a forced charge prefix; charge rule is rule-relative.

    ``mode='inc'``: charge increments token count by 1, requiring L charge
    events.  ``mode='set'``: charge sets token count to L in one event.
    Both worlds have the same finite state alphabet and the same ladder.
    """
    if mode not in ("inc", "set"):
        raise ValueError("mode must be 'inc' or 'set'")
    if L < 1 or k < 2:
        raise ValueError("need L>=1, k>=2")
    G = 2 * L + 1
    F = 2 * L + 2

    def charge_rule(reads: Tuple[Any, ...], old: Any) -> Optional[int]:
        if mode == "inc":
            return old + 1 if isinstance(old, int) and 0 <= old < L else None
        return L if old == 0 else None

    events: Dict[str, EventSpec] = {
        "charge": EventSpec("charge", (), 0, charge_rule),
        "start": EventSpec("start", (), 0, lambda reads, old: (L + 1) if old == L else None),
    }
    for j in range(L):
        stage_value = L + 1 + j
        events[f"good_{j}"] = EventSpec(
            f"good_{j}", (), 0, lambda reads, old, sv=stage_value, j=j: (L + 2 + j) if old == sv else None
        )
        for m in range(1, k):
            events[f"bad_{j}_{m}"] = EventSpec(
                f"bad_{j}_{m}", (), 0, lambda reads, old, sv=stage_value, fail=F: fail if old == sv else None
            )
    world = LocalWorld(
        1,
        (0,),
        events,
        goal_state=lambda s: s[0] == G,
        terminal_states=lambda s: s[0] in (G, F),
        description=f"charge-{mode} ladder L={L}, k={k}",
    )
    world._charge_goal = G  # type: ignore[attr-defined]
    world._charge_fail = F  # type: ignore[attr-defined]
    return world
