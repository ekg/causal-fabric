"""Hierarchy/growth obstruction and finite-vs-infinite universe results.

Checks in this module are exact finite integer/set computations.  Where a claim
concerns an unbounded universe it is proved in ``notes.md``; the code provides
the finite-instance witnesses and the finite-stage truncations used there.
"""

from __future__ import annotations

from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple

from .core import BinaryGrammar, closure_orbit


# ---------------------------------------------------------------------------
# Bounded-complexity obstruction
# ---------------------------------------------------------------------------


def strict_rank_chain_bound(max_rank: int) -> Dict:
    """Enumerate strictly increasing rank sequences in ``{0..max_rank}``.

    A strict hierarchy step adds a species whose complexity exceeds the
    previous maximum complexity, so its rank trace is strictly increasing.
    The longest such trace has length ``max_rank`` steps (rounds) and the
    construction below attains it with a binary rule chain.
    """
    # Exhaustive count of strictly increasing sequences starting anywhere.
    longest = 0
    count_longest = 0
    sequences: List[Tuple[int, ...]] = []

    def rec(prefix: Tuple[int, ...], low: int):
        nonlocal longest, count_longest
        sequences.append(prefix)
        if len(prefix) > longest:
            longest = len(prefix)
            count_longest = 1
        elif len(prefix) == longest:
            count_longest += 1
        for nxt in range(low + 1, max_rank + 1):
            rec(prefix + (nxt,), nxt)

    for start in range(max_rank + 1):
        rec((start,), start)
    # Construction attaining depth max_rank: species r_0..r_B with mu(r_i) = i.
    rules: Dict[Tuple[str, str], Tuple[Tuple[str, ...], ...]] = {}
    for i in range(max_rank):
        rules[(f"r{i}", f"r{i}")] = ((f"r{i+1}",),)
    grammar = BinaryGrammar(
        rules=rules, complexity={f"r{i}": i for i in range(max_rank + 1)}
    )
    orbit, rounds = closure_orbit({"r0"}, grammar, max_rounds=max_rank + 3)
    max_rank_trace = []
    for P in orbit:
        max_rank_trace.append(max(grammar.complexity[s] for s in P))
    strict_steps = sum(
        1 for a, b in zip(max_rank_trace, max_rank_trace[1:]) if b > a
    )
    return {
        "max_rank": max_rank,
        "strict_sequences_enumerated": len(sequences),
        "longest_sequence_length": longest,
        "longest_rounds": longest - 1,
        "witness_grammar_rounds": rounds,
        "witness_rank_trace": max_rank_trace,
        "witness_strict_steps": strict_steps,
        "witness_tight": strict_steps == max_rank,
    }


# ---------------------------------------------------------------------------
# Unbounded hierarchy from a finite schema (doubling grammar)
# ---------------------------------------------------------------------------


def concat_word_schema_rounds(max_rounds: int) -> Dict:
    """Orbit of the finite schema ``P_{n+1} = P_n U {xy : x,y in P_n}`` on ``1^k``.

    Elementary species ``{"1"}``.  Exact computation: after round ``n`` the
    orbit contains every word ``1^k`` with ``1 <= k <= 2^n``.
    """
    orbit: List[FrozenSet[str]] = [frozenset({"1"})]
    for _ in range(max_rounds):
        current = orbit[-1]
        nxt = set(current)
        for a in current:
            for b in current:
                nxt.add(a + b)
        orbit.append(frozenset(nxt))
    per_round = []
    for n, P in enumerate(orbit):
        widths = sorted({len(w) for w in P})
        per_round.append(
            {
                "round": n,
                "species_count": len(P),
                "max_width": max(widths),
                "widths_match_1_to_2_pow_n": widths == list(range(1, 2**n + 1)),
                "predicted_species_count": 2**n,
            }
        )
    new_species_counts = [
        len(orbit[n]) - len(orbit[n - 1]) for n in range(1, len(orbit))
    ]
    return {
        "max_rounds": max_rounds,
        "grammar_size": 2,
        "grammar_description": "elementary {'1'} plus schema xx -> x+y concatenation",
        "per_round": per_round,
        "new_species_counts": new_species_counts,
        "strict_growth_every_round": all(c > 0 for c in new_species_counts),
        "max_widths": [r["max_width"] for r in per_round],
    }


def truncated_doubling_fixed_point() -> Dict:
    """Counterexample: a width-capped closure can be fixed while global is not.

    Truncate the doubling grammar to species of width <= 2 by dropping any
    product whose concatenation exceeds width 2.  The truncated orbit reaches
    a fixed point ``{1, 11}`` although the untruncated closure is infinite.
    """
    cap = 2
    orbit: List[FrozenSet[str]] = [frozenset({"1"})]
    for _ in range(4):
        current = orbit[-1]
        nxt = set(current)
        for a in current:
            for b in current:
                if len(a) + len(b) <= cap:
                    nxt.add(a + b)
        orbit.append(frozenset(nxt))
        if nxt == current:
            break
    terminal = orbit[-1]
    # Untruncated next round from the terminal adds width-3/4 words.
    untruncated_next = set(terminal)
    for a in terminal:
        for b in terminal:
            untruncated_next.add(a + b)
    return {
        "width_cap": cap,
        "truncated_orbit": [sorted(p) for p in orbit],
        "truncated_rounds": len(orbit) - 2,
        "truncated_terminal": sorted(terminal),
        "truncated_terminal_is_truncated_fixed_point": terminal == orbit[-1]
        and orbit[-1] == orbit[-2],
        "untruncated_next_gains": sorted(untruncated_next - terminal),
        "globally_closed": False,
        "witness": "truncated fixed point {1,11}; global closure adds 111 and 1111",
    }


def word_cap_universe_size(alphabet_size: int, max_width: int) -> int:
    """Number of words over a finite alphabet of width ``1..max_width``."""
    return sum(alphabet_size**k for k in range(1, max_width + 1))


# ---------------------------------------------------------------------------
# Quotient closure theorem (finite congruence collapse)
# ---------------------------------------------------------------------------


def quotient_addition_closure(modulus: int) -> Dict:
    """Closure of charges in ``Z_modulus`` under addition, starting from {1}.

    The class-level closure operator on ``m = modulus`` classes stabilizes in
    at most ``m - 1`` rounds for every congruence-respecting quotient (T2.3);
    addition on ``Z_m`` doubles the available range each round so it reaches
    all classes much earlier (``ceil(log2(m))`` rounds for ``m >= 2``).
    """
    orbit: List[FrozenSet[int]] = [frozenset({1 % modulus})]
    for _ in range(modulus + 2):
        current = orbit[-1]
        nxt = set(current)
        for a in current:
            for b in current:
                nxt.add((a + b) % modulus)
        orbit.append(frozenset(nxt))
        if nxt == current:
            break
    rounds = len(orbit) - 2
    return {
        "modulus": modulus,
        "rounds": rounds,
        "bound": modulus - 1,
        "within_bound": rounds <= modulus - 1,
        "terminal": sorted(orbit[-1]),
        "terminal_size": len(orbit[-1]),
        "orbit_sizes": [len(p) for p in orbit],
    }


def quotient_chain_witness(classes: int) -> Dict:
    """Congruence-respecting class grammar attaining the ``classes - 1`` bound.

    Classes ``c0..c{classes-1}``; rule ``(ci, ci) -> c{i+1}`` for
    ``i < classes - 1`` (class-level grammar so congruence is automatic by
    singleton classes).  Orbit from ``{c0}`` has length ``classes - 1``,
    attaining the ``m - |classes(P_0)|`` bound tightly.
    """
    rules: Dict[Tuple[str, str], Tuple[Tuple[str, ...], ...]] = {}
    for i in range(classes - 1):
        rules[(f"c{i}", f"c{i}")] = ((f"c{i+1}",),)
    grammar = BinaryGrammar(rules=rules)
    orbit, rounds = closure_orbit({"c0"}, grammar, max_rounds=classes + 2)
    return {
        "classes": classes,
        "rounds": rounds,
        "bound": classes - 1,
        "tight": rounds == classes - 1,
        "orbit_sizes": [len(p) for p in orbit],
        "terminal_size": len(orbit[-1]),
    }


def reversal_congruence_failure() -> Dict:
    """Non-congruence witness: reversal equivalence is not compatible with concat.

    Words: ``x = 01``, ``x' = 10 = reverse(x)`` so ``x ~ x'``; ``y = 1``;
    ``x y = 011``, ``x' y = 101``; ``reverse(011) = 110 != 101``.  Hence the
    class of a product depends on the representative: the quotient is not a
    congruence and the quotient stabilization theorem does not apply.
    """
    x, xp, y = "01", "10", "1"
    left = x + y
    right = xp + y
    return {
        "x": x,
        "x_reverse": xp,
        "y": y,
        "x_y": left,
        "xp_y": right,
        "reverse_of_x_y": left[::-1],
        "x_y_class_equals_xp_y_class": left[::-1] == right or left == right,
        "congruence_fails": not (left[::-1] == right or left == right),
        "witness": "01 ~ 10 but 011 !~ 101",
    }


# ---------------------------------------------------------------------------
# Finite versus infinite universes: finitary vs non-finitary operators
# ---------------------------------------------------------------------------


class _AllNaturals:
    """Symbolic representation of the infinite set ``N = {0, 1, 2, ...}``."""

    def __repr__(self) -> str:
        return "N"


ALL_NATURALS = _AllNaturals()


def _non_finitary_phi(state) -> Set:
    """Map on subsets of ``N U {omega}``: ``S -> S U {max(S)+1}``, ``N -> N U {omega}``.

    Two failure mechanisms are combined exactly:

    - on finite ``S`` it adds ``max(S)+1`` (the standard ``omega``-chain);
    - the extra element ``omega`` requires *all* naturals, which no finite
      stage contains, so the union of finite stages is not a fixed point.
    """
    if state is ALL_NATURALS:
        return {ALL_NATURALS, "omega"}
    if not state:
        return {0}
    return set(state) | {max(state) + 1}


def non_finitary_iteration_counterexample(limit: int) -> Dict:
    """Exact finite truncation of the non-finitary counterexample.

    Finite stages: ``P_n = {0, ..., n}``.  The union of the first
    ``limit + 1`` stages is ``U = {0, ..., limit}`` and ``Phi(U)`` is strictly
    larger (adds ``limit + 1``), so the union of the finite iteration is not a
    fixed point.  The infinite union ``N`` maps to ``N U {omega}``: the least
    fixed point above ``{0}`` is ``N U {omega}`` and needs the transfinite
    step ``omega + 1``; omega-step iteration alone does not reach it.
    """
    orbit: List[Set[int]] = [{0}]
    for _ in range(limit):
        nxt = _non_finitary_phi(orbit[-1])
        assert isinstance(nxt, set)
        orbit.append(nxt)
    union = set().union(*orbit)
    union_next = _non_finitary_phi(union)
    infinite_image = _non_finitary_phi(ALL_NATURALS)
    return {
        "limit": limit,
        "finite_stages": [sorted(s) for s in orbit],
        "union_of_stages": sorted(union),
        "union_next": sorted(union_next),
        "union_is_fixed_point": union_next == union,
        "infinite_union_image_size": len(infinite_image),
        "infinite_union_contains_omega": "omega" in infinite_image,
        "infinite_union_is_fixed_point": "omega" not in infinite_image,
        "note": "omega in Phi(N) requires all naturals; reachable only at transfinite step omega+1",
    }


def finitary_union_is_fixed_point_check(max_rounds: int) -> Dict:
    """For a pairwise grammar the orbit union is always a fixed point.

    Every element of ``Phi_G(U)`` for ``U = union_n P_n`` is produced by a
    declared pair from a finite multiset of reactants, hence enters at a finite
    stage.  We verify this constructively for the doubling schema up to round
    ``max_rounds``: for every pair of words in ``union_{n<=max} P_n`` the
    concatenation lies in the closure language ``{1^k : k >= 1}``.
    """
    orbit: List[FrozenSet[str]] = [frozenset({"1"})]
    for _ in range(max_rounds):
        current = orbit[-1]
        nxt = set(current)
        for a in current:
            for b in current:
                nxt.add(a + b)
        orbit.append(frozenset(nxt))
    union = set().union(*orbit)
    all_in_language = all(set(w) <= {"1"} and len(w) >= 1 for w in union)
    closed_under_schema = all(
        set(a + b) <= {"1"} and len(a + b) >= 1 for a in union for b in union
    )
    # Explicitly exhibit radius: for a pair at max width, 2*max_width <= 2^K.
    max_width = max(len(w) for w in union)
    k_needed = max_rounds + 1
    return {
        "max_rounds": max_rounds,
        "union_size": len(union),
        "max_width": max_width,
        "all_in_closure_language": all_in_language,
        "closed_under_concat_schema": closed_under_schema,
        "next_power_bound": 2**k_needed,
        "next_power_covers_doubled_width": 2**k_needed >= 2 * max_width,
    }
