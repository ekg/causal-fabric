"""Bounded generating grammar versus unbounded species/molecule sets.

Three distinct formal objects appear and must not be conflated:

1. **Ground reaction table** -- a *finite* set of concrete rules
   ``(a, b) -> multiset`` whose reactants and products all lie in a finite set
   of occurring species ``U_G``.  Its closure from any finite ``P_0`` is finite
   and stabilizes in at most ``|U_G U P_0| - |P_0|`` rounds (T3.5).
2. **Finite schema grammar** -- a finite program with substitution or word
   formation (e.g. concatenation); it can generate infinitely many species from
   a fixed grammar size (T3.6).
3. **Context-free schema** -- finite alphabet, finite nonterminal rules; the
   generated word language is infinite iff a pumping condition holds
   (T3.7, exact decision procedure for Chomsky normal form without ``eps`` or
   unit rules).

All checks are exact integer/set computations.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple

from .core import BinaryGrammar, check_closed, closure_orbit


# ---------------------------------------------------------------------------
# Ground finite reaction table (finiteness theorem) versus schema
# ---------------------------------------------------------------------------


def ground_table_finiteness_example() -> Dict:
    """Finite ground table: closure is finite and stabilizes within its bound."""
    grammar = BinaryGrammar(
        rules={
            ("a", "b"): (("c",),),
            ("c", "a"): (("c",),),
            ("a", "a"): (("b",),),
        }
    )
    universe = grammar.occurring_species() | {"a", "b"}
    orbit, rounds = closure_orbit({"a", "b"}, grammar, max_rounds=len(universe) + 2)
    terminal = orbit[-1]
    return {
        "grammar_species_occurring": sorted(grammar.occurring_species()),
        "universe_size": len(universe),
        "orbit": [sorted(p) for p in orbit],
        "rounds": rounds,
        "bound": len(universe) - 2,
        "terminal": sorted(terminal),
        "terminal_closed": check_closed(terminal, grammar, require_total=False)["closed"],
        "within_bound": rounds <= len(universe) - 2,
    }


def right_projection_schema_example() -> Dict:
    """A finite schema with no growth: ``x . y = y`` (projection)."""
    orbit: List[FrozenSet[str]] = [frozenset({"a"})]
    for _ in range(3):
        cur = orbit[-1]
        nxt = {b for _a in cur for b in cur}
        orbit.append(frozenset(nxt))
        if nxt == cur:
            break
    return {
        "schema": "xy -> y",
        "grammar_size": 1,
        "orbit": [sorted(p) for p in orbit],
        "rounds": len(orbit) - 2,
        "finite_closure": len(orbit[-1]) == 1,
    }


def schema_size_vs_species_counts(max_rounds: int) -> Dict:
    """Grammar size stays constant while species count grows (doubling schema)."""
    orbit: List[FrozenSet[str]] = [frozenset({"1"})]
    for _ in range(max_rounds):
        cur = orbit[-1]
        nxt = set(cur)
        for a in cur:
            for b in cur:
                nxt.add(a + b)
        orbit.append(frozenset(nxt))
    return {
        "grammar_size": 2,
        "rounds": max_rounds,
        "species_counts": [len(p) for p in orbit],
        "max_widths": [max(len(w) for w in p) for p in orbit],
        "counts_match_2_pow_n": [len(p) == 2**n for n, p in enumerate(orbit)],
    }


# ---------------------------------------------------------------------------
# Concatenation chemistry over a finite generator set E
# ---------------------------------------------------------------------------


def concat_closure_cap(generators: Sequence[str], max_width: int) -> Set[str]:
    """All concatenations of generators with total width <= max_width."""
    closure: Set[str] = {g for g in generators if len(g) <= max_width}
    frontier: Set[str] = set(closure)
    while frontier:
        new: Set[str] = set()
        for u in frontier:
            for g in generators:
                w = u + g
                if len(w) <= max_width and w not in closure:
                    closure.add(w)
                    new.add(w)
        frontier = new
    return closure


def concat_closure_is_finite_criterion(generators: Sequence[str]) -> bool:
    """``E^+`` is finite iff every generator is the empty word (proved T3.6a)."""
    return all(g == "" for g in generators)


def concat_criterion_exhaustive_check() -> Dict:
    """Exhaustive check over all generator sets of nonempty words width <= 2."""
    letters = ["a", "b"]
    words = [w for k in (1, 2) for w in map("".join, product(letters, repeat=k))]
    max_width = 4 * 2 + 2
    checked = 0
    mismatches = 0
    witnesses: List[Dict] = []
    for r in range(len(words) + 1):
        for combo in combinations(words, r):
            checked += 1
            predicted_finite = concat_closure_is_finite_criterion(combo)
            closure = concat_closure_cap(combo, max_width)
            observed_leaves_E = closure == set(combo)
            if predicted_finite != observed_leaves_E:
                mismatches += 1
                if len(witnesses) < 5:
                    witnesses.append({"E": list(combo), "closure_size": len(closure)})
            # Direct proof witness: any nonempty u yields u^2 of width <= 4.
            for u in combo:
                if u and (u * 2) not in closure:
                    mismatches += 1
    return {
        "generator_words": words,
        "subsets_checked": checked,
        "width_cap": max_width,
        "mismatches": mismatches,
        "mismatch_witnesses": witnesses,
        "all_checks_passed": mismatches == 0,
    }


# ---------------------------------------------------------------------------
# Context-free schemas in Chomsky normal form (CNF)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CNFGrammar:
    """CNF grammar: no epsilon rules, no unit rules.

    ``binary_rules`` entries are ``(A, B, C)`` meaning ``A -> B C``;
    ``terminal_rules`` entries are ``(A, a)`` meaning ``A -> a``.
    """

    nonterminals: Tuple[str, ...]
    terminals: Tuple[str, ...]
    start: str
    binary_rules: Tuple[Tuple[str, str, str], ...]
    terminal_rules: Tuple[Tuple[str, str], ...]


def productive_nonterminals(g: CNFGrammar) -> Set[str]:
    """Least set of nonterminals deriving at least one terminal word."""
    prod: Set[str] = {a for (a, _t) in g.terminal_rules}
    changed = True
    while changed:
        changed = False
        for (a, b, c) in g.binary_rules:
            if b in prod and c in prod and a not in prod:
                prod.add(a)
                changed = True
    return prod


def reachable_nonterminals(g: CNFGrammar, productive: Set[str]) -> Set[str]:
    """Nonterminals reachable from ``start`` inside productive derivations."""
    reach: Set[str] = {g.start} if g.start in productive else set()
    changed = True
    while changed:
        changed = False
        for (a, b, c) in g.binary_rules:
            if a in reach and b in productive and c in productive:
                for child in (b, c):
                    if child not in reach:
                        reach.add(child)
                        changed = True
    return reach


def growth_edges(g: CNFGrammar, productive: Set[str]) -> Dict[str, Set[str]]:
    """Edges ``A -> B`` where ``A -> B C`` and both children are productive.

    Such an edge means ``A`` derives a word containing ``B`` with at least one
    terminal contributed by the productive sibling ``C``.
    """
    edges: Dict[str, Set[str]] = {a: set() for a in g.nonterminals}
    for (a, b, c) in g.binary_rules:
        if b in productive and c in productive:
            edges[a].add(b)
            edges[a].add(c)
    return edges


def _reachable_via_edges(edges: Dict[str, Set[str]], start: str) -> Set[str]:
    seen: Set[str] = set()
    stack = list(edges.get(start, ()))
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        stack.extend(edges.get(node, ()))
    return seen


def language_is_infinite(g: CNFGrammar) -> Dict:
    """Exact pumping decision for a CNF grammar (no epsilon, no unit rules).

    The language is infinite iff some productive nonterminal ``A`` reachable
    from ``start`` lies on a directed cycle of the growth graph, i.e.
    ``A =>+ u A v`` with ``|uv| >= 1``.  Returns the decision plus an explicit
    pumping nonterminal witness when infinite.
    """
    prod = productive_nonterminals(g)
    reach = reachable_nonterminals(g, prod)
    edges = growth_edges(g, prod)
    witness = None
    for a in g.nonterminals:
        if a not in reach or a not in prod:
            continue
        if a in _reachable_via_edges(edges, a):
            witness = a
            break
    return {
        "productive": sorted(prod),
        "reachable": sorted(reach),
        "growth_edges": {k: sorted(v) for k, v in sorted(edges.items())},
        "infinite": witness is not None,
        "pumping_nonterminal": witness,
    }


def derivable_words_cap(g: CNFGrammar, max_len: int) -> Dict[str, FrozenSet[str]]:
    """All words of length ``<= max_len`` derivable from each nonterminal."""
    words: Dict[str, Set[str]] = {a: set() for a in g.nonterminals}
    for (a, t) in g.terminal_rules:
        if len(t) <= max_len:
            words[a].add(t)
    changed = True
    while changed:
        changed = False
        for (a, b, c) in g.binary_rules:
            for ub in sorted(words[b]):
                for uc in sorted(words[c]):
                    w = ub + uc
                    if len(w) <= max_len and w not in words[a]:
                        words[a].add(w)
                        changed = True
    return {k: frozenset(v) for k, v in words.items()}


def cnf_exhaustive_decision_check() -> Dict:
    """Exhaustive check of the pumping decision on 2-nonterminal CNF grammars.

    Nonterminals ``{S, A}``, terminals ``{a, b}``.  Terminal rules range over
    subsets of ``{S->a, A->a}``; binary rules over subsets of the 8 rules
    ``{X -> Y Z}`` for ``X, Y, Z in {S, A}``.  For each grammar the pumping
    decision is compared with exact bounded derivation enumeration at two
    caps: a finite language must saturate (cap 12 == cap 14), an infinite
    language must produce a word at width > 8 that is absent at cap 8.
    """
    nts = ("S", "A")
    bin_candidates = [(a, b, c) for a in nts for b in nts for c in nts]
    term_candidates = [("S", "a"), ("A", "a")]
    checked = 0
    infinite_count = 0
    finite_count = 0
    mismatches: List[Dict] = []
    for term_mask in range(1 << len(term_candidates)):
        term_rules = tuple(
            term_candidates[i]
            for i in range(len(term_candidates))
            if (term_mask >> i) & 1
        )
        for bin_mask in range(1 << len(bin_candidates)):
            bin_rules = tuple(
                bin_candidates[i]
                for i in range(len(bin_candidates))
                if (bin_mask >> i) & 1
            )
            g = CNFGrammar(
                nonterminals=nts,
                terminals=("a", "b"),
                start="S",
                binary_rules=bin_rules,
                terminal_rules=term_rules,
            )
            decision = language_is_infinite(g)
            words8 = derivable_words_cap(g, 8)
            words14 = derivable_words_cap(g, 14)
            checked += 1
            if decision["infinite"]:
                infinite_count += 1
                # Infinite: there must be a word of width in (8, 14].
                new_words = words14["S"] - words8["S"]
                if not new_words:
                    mismatches.append(
                        {
                            "grammar": {
                                "binary": bin_rules,
                                "terminal": term_rules,
                            },
                            "decision": "infinite",
                            "issue": "no new word of width in (8, 14]",
                        }
                    )
            else:
                finite_count += 1
                # Finite: language must saturate by width 12.
                if words14["S"] != derivable_words_cap(g, 12)["S"]:
                    mismatches.append(
                        {
                            "grammar": {
                                "binary": bin_rules,
                                "terminal": term_rules,
                            },
                            "decision": "finite",
                            "issue": "language still growing at caps 12 vs 14",
                        }
                    )
    return {
        "nonterminals": list(nts),
        "binary_rule_candidates": len(bin_candidates),
        "terminal_rule_candidates": len(term_candidates),
        "grammars_checked": checked,
        "infinite_grammars": infinite_count,
        "finite_grammars": finite_count,
        "mismatches": mismatches,
        "all_checks_passed": not mismatches,
    }


def cnf_named_examples() -> Dict:
    """Named hand-checkable CNF examples with exact decisions."""
    examples = {
        "finite_two_letters": CNFGrammar(
            nonterminals=("S", "A", "B"),
            terminals=("a", "b"),
            start="S",
            binary_rules=(("S", "A", "B"),),
            terminal_rules=(("A", "a"), ("B", "b")),
        ),
        "infinite_right_recursive": CNFGrammar(
            nonterminals=("S", "A"),
            terminals=("a",),
            start="S",
            binary_rules=(("S", "A", "S"),),  # S -> A S
            terminal_rules=(("S", "a"), ("A", "a")),
        ),
        "infinite_left_recursive": CNFGrammar(
            nonterminals=("S", "A"),
            terminals=("a",),
            start="S",
            binary_rules=(("S", "S", "A"),),
            terminal_rules=(("S", "a"), ("A", "a")),
        ),
        "infinite_doubling": CNFGrammar(
            nonterminals=("S",),
            terminals=("a",),
            start="S",
            binary_rules=(("S", "S", "S"),),
            terminal_rules=(("S", "a"),),
        ),
        "finite_unit_like_chain": CNFGrammar(
            nonterminals=("S", "A", "B"),
            terminals=("a",),
            start="S",
            binary_rules=(("S", "A", "A"), ("A", "B", "B")),
            terminal_rules=(("B", "a"),),
        ),
        "empty_language_no_terminal_base": CNFGrammar(
            nonterminals=("S", "A"),
            terminals=("a",),
            start="S",
            binary_rules=(("S", "A", "A"), ("A", "A", "A")),
            terminal_rules=(),
        ),
        "finite_single_word": CNFGrammar(
            nonterminals=("S",),
            terminals=("a",),
            start="S",
            binary_rules=(),
            terminal_rules=(("S", "a"),),
        ),
    }
    out: Dict[str, Dict] = {}
    for name, g in examples.items():
        dec = language_is_infinite(g)
        out[name] = {
            "infinite": dec["infinite"],
            "pumping_nonterminal": dec["pumping_nonterminal"],
            "productive": dec["productive"],
            "words_cap_6": sorted(derivable_words_cap(g, 6)[g.start]),
        }
    return out


# ---------------------------------------------------------------------------
# Delayed growth / finite-round detection caveat
# ---------------------------------------------------------------------------


def fixed_point_detection_example() -> Dict:
    """Once ``P_n == P_{n+1}``, the species set is globally closed (T3.3).

    The doubling schema never equals its next round, so no finite scan
    stabilizes; the right-projection schema stabilizes at round 0.
    """
    grow = [frozenset({"1"})]
    for _ in range(4):
        cur = grow[-1]
        nxt = set(cur)
        for a in cur:
            for b in cur:
                nxt.add(a + b)
        grow.append(frozenset(nxt))
    grow_stabilized = any(grow[i] == grow[i - 1] for i in range(1, len(grow)))
    proj = [frozenset({"a"})]
    for _ in range(3):
        cur = proj[-1]
        nxt = {b for _a in cur for b in cur}
        proj.append(frozenset(nxt))
        if nxt == cur:
            break
    return {
        "growing_orbit_sizes": [len(p) for p in grow],
        "growing_stabilized_within_4": grow_stabilized,
        "projection_orbit_sizes": [len(p) for p in proj],
        "projection_stabilized_at_round": len(proj) - 2,
    }
