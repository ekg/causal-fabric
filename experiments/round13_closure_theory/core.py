"""Finite closure criterion, stabilization theorems and exhaustive checkers.

Objects:

- A *species vocabulary* is an arbitrary set of hashable species names.
- A *binary reaction grammar* ``G`` maps an ordered reactant pair ``(a, b)``
  (declared pairs only) to a finite tuple of outcome multisets.  An empty
  outcome multiset models annihilation.  Pairs absent from ``G`` are
  *undeclared* (no product rule).
- Optional *endpoint signatures* ``sig(a) = (left, right)`` declare which pairs
  are composable: ``(sig(a)[1] == sig(b)[0])``.
- Optional *complexity* ``mu(a) -> int`` is a declared size/width measure.

The closure operator of the Round-13 brief is

    Phi_G(P) = P  union  union over a,b in P of supp(products(a, b)),

where ``supp`` takes every species occurring in any outcome multiset of a
declared rule for ``(a, b)``.  ``Phi_G`` is extensive and monotone by
construction, and finitary: each new species is produced by at most two
elements of ``P``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple


@dataclass(frozen=True)
class BinaryGrammar:
    """Declared binary reaction grammar (partial, multivalued, multiset outcomes)."""

    rules: Dict[Tuple[str, str], Tuple[Tuple[str, ...], ...]] = field(default_factory=dict)
    signature: Optional[Dict[str, Tuple[str, str]]] = None
    complexity: Optional[Dict[str, int]] = None

    def declared_pairs(self) -> FrozenSet[Tuple[str, str]]:
        return frozenset(self.rules.keys())

    def outcome_multisets(self, a: str, b: str) -> Tuple[Tuple[str, ...], ...]:
        return tuple(self.rules.get((a, b), ()))

    def support(self, a: str, b: str) -> FrozenSet[str]:
        out: Set[str] = set()
        for multiset in self.rules.get((a, b), ()):
            out.update(multiset)
        return frozenset(out)

    def occurring_species(self) -> FrozenSet[str]:
        occ: Set[str] = set()
        for (a, b), outcomes in self.rules.items():
            occ.add(a)
            occ.add(b)
            for multiset in outcomes:
                occ.update(multiset)
        return frozenset(occ)

    def composable(self, a: str, b: str) -> Optional[bool]:
        if self.signature is None:
            return None
        if a not in self.signature or b not in self.signature:
            return None
        return self.signature[a][1] == self.signature[b][0]


def phi_step(P: Iterable[str], grammar: BinaryGrammar) -> FrozenSet[str]:
    """One closure round ``Phi_G(P)`` (extensive, monotone, finitary)."""
    current = frozenset(P)
    out: Set[str] = set(current)
    for a in current:
        for b in current:
            out.update(grammar.support(a, b))
    return frozenset(out)


def closure_orbit(
    P0: Iterable[str], grammar: BinaryGrammar, max_rounds: int = 1000
) -> Tuple[List[FrozenSet[str]], int]:
    """Iterate ``P_{n+1} = Phi_G(P_n)`` until a fixed point.

    Returns ``(orbit, rounds)`` where ``orbit[rounds] == orbit[rounds - 1]``
    whenever the iteration stabilized inside ``max_rounds``.  Raises
    ``RuntimeError`` if no fixed point is reached within ``max_rounds``.
    """
    orbit: List[FrozenSet[str]] = [frozenset(P0)]
    for _ in range(max_rounds):
        nxt = phi_step(orbit[-1], grammar)
        orbit.append(nxt)
        if nxt == orbit[-2]:
            return orbit, len(orbit) - 2
    raise RuntimeError(f"no fixed point within {max_rounds} rounds")


def check_closed(
    P: Iterable[str], grammar: BinaryGrammar, require_total: bool = True
) -> Dict:
    """Exact closure certificate for a finite species set ``P``.

    Violation kinds:

    - ``product_outside``: declared rule fires on reactants in ``P`` and emits
      a species outside ``P``;
    - ``missing_product``: ``a, b in P`` are endpoint-composable but the pair
      has no declared rule (only reported when ``require_total`` and the
      grammar carries signatures);
    - ``undeclared_signature``: a product species has no declared signature
      (only when the grammar carries signatures).
    """
    current = frozenset(P)
    violations: List[Dict] = []
    for (a, b), outcomes in sorted(grammar.rules.items()):
        if a not in current or b not in current:
            continue
        for multiset in outcomes:
            for species in multiset:
                if species not in current:
                    violations.append(
                        {
                            "kind": "product_outside",
                            "reactants": [a, b],
                            "outcome": list(multiset),
                            "species": species,
                        }
                    )
                if grammar.signature is not None and species not in grammar.signature:
                    violations.append(
                        {
                            "kind": "undeclared_signature",
                            "reactants": [a, b],
                            "species": species,
                        }
                    )
    if require_total and grammar.signature is not None:
        for a in sorted(current):
            for b in sorted(current):
                if grammar.composable(a, b) and (a, b) not in grammar.rules:
                    violations.append({"kind": "missing_product", "reactants": [a, b]})
    kinds = sorted({v["kind"] for v in violations})
    return {
        "closed": not violations,
        "violations": violations,
        "violation_kinds": kinds,
        "product_outside_count": sum(
            1 for v in violations if v["kind"] == "product_outside"
        ),
        "missing_product_count": sum(
            1 for v in violations if v["kind"] == "missing_product"
        ),
    }


def is_fixed_point(P: Iterable[str], grammar: BinaryGrammar) -> bool:
    """True iff ``Phi_G(P) == P`` (product-closure without totality)."""
    current = frozenset(P)
    return phi_step(current, grammar) == current


def least_fixed_point_equals_orbit(
    P0: Iterable[str], grammar: BinaryGrammar, universe: Iterable[str]
) -> Dict:
    """Exhaustively verify that the orbit terminal is the least fixed point.

    Enumerates every superset of ``P0`` inside the finite ``universe``.
    """
    uni = frozenset(universe)
    start = frozenset(P0)
    orbit, rounds = closure_orbit(start, grammar)
    terminal = orbit[-1]
    subsets = sorted(uni - start)
    closed_supersets: List[FrozenSet[str]] = []
    for mask in range(1 << len(subsets)):
        cand = set(start)
        for i, species in enumerate(subsets):
            if (mask >> i) & 1:
                cand.add(species)
        cand_f = frozenset(cand)
        if is_fixed_point(cand_f, grammar):
            closed_supersets.append(cand_f)
    contains_terminal = all(terminal <= cs for cs in closed_supersets)
    return {
        "terminal": sorted(terminal),
        "rounds": rounds,
        "terminal_is_fixed_point": is_fixed_point(terminal, grammar),
        "closed_supersets_enumerated": len(closed_supersets),
        "terminal_contained_in_every_closed_superset": contains_terminal,
        "least_fixed_point_verified": contains_terminal,
    }


# ---------------------------------------------------------------------------
# Exhaustive finite checks of the stabilization theorem
# ---------------------------------------------------------------------------


def _subsets(n: int) -> List[int]:
    return list(range(1 << n))


def _apply_map(table: List[int], mask: int) -> int:
    return table[mask]


def enumerate_all_maps(n: int) -> Iterable[Tuple[int, ...]]:
    """All set maps ``2^{[n]} -> 2^{[n]}`` (exhaustive, small ``n`` only)."""
    size = 1 << n
    total = size**size
    table = [0] * size
    for code in range(total):
        value = code
        for i in range(size):
            table[i] = value % size
            value //= size
        yield tuple(table)


def is_monotone_map(table: Sequence[int], n: int) -> bool:
    size = 1 << n
    for a in range(size):
        for b in range(size):
            if (a & ~b) == 0 and (table[a] & ~table[b]) != 0:
                return False
    return True


def is_extensive_map(table: Sequence[int], n: int) -> bool:
    return all((mask & ~table[mask]) == 0 for mask in range(1 << n))


def enumerate_extensive_maps(n: int) -> Iterable[Tuple[int, ...]]:
    """All extensive set maps: for each mask pick a superset (exhaustive)."""
    size = 1 << n
    supersets = [
        [sup for sup in range(size) if (mask & ~sup) == 0] for mask in range(size)
    ]
    table = [0] * size

    def rec(i: int):
        if i == size:
            yield tuple(table)
            return
        for sup in supersets[i]:
            table[i] = sup
            yield from rec(i + 1)

    yield from rec(0)


def iterate_mask_map(table: Sequence[int], start: int, n: int) -> Tuple[List[int], int]:
    """Iterate a set map on bitmasks; return ``(orbit, rounds)`` to fixed point."""
    orbit = [start]
    for _ in range((1 << n) + 2):
        nxt = table[orbit[-1]]
        orbit.append(nxt)
        if nxt == orbit[-2]:
            return orbit, len(orbit) - 2
    raise RuntimeError("map did not reach a fixed point")


def check_stabilization_theorem_maps(n: int) -> Dict:
    """Exhaustive check of the stabilization bound for monotone extensive maps.

    For ``n = 2`` every set map is enumerated; for ``n >= 3`` all extensive
    maps are enumerated and filtered to monotone ones (exhaustive over the
    monotone extensive class).  Every orbit from every start must stabilize in
    at most ``n - |P_0|`` strict rounds at a fixed point.
    """
    size = 1 << n
    if n == 2:
        candidates = enumerate_all_maps(n)
    else:
        candidates = enumerate_extensive_maps(n)
    checked = 0
    candidates_enumerated = 0
    monotone_extensive = 0
    monotone_nonextensive_cycles = 0
    monotone_nonextensive_witness = None
    failures: List[Dict] = []
    for table in candidates:
        candidates_enumerated += 1
        mono = is_monotone_map(table, n)
        ext = is_extensive_map(table, n)
        if not mono:
            continue
        if not ext:
            # Look for a cycle from some start (monotone, not extensive).
            for start in range(size):
                try:
                    orbit, rounds = iterate_mask_map(table, start, n)
                except RuntimeError:
                    monotone_nonextensive_cycles += 1
                    if monotone_nonextensive_witness is None:
                        monotone_nonextensive_witness = {
                            "table": list(table),
                            "start_mask": start,
                            "start": [i for i in range(n) if (start >> i) & 1],
                        }
                    break
            continue
        monotone_extensive += 1
        for start in range(size):
            checked += 1
            orbit, rounds = iterate_mask_map(table, start, n)
            bound = n - bin(start).count("1")
            terminal = orbit[-1]
            if rounds > bound:
                failures.append(
                    {
                        "table": list(table),
                        "start_mask": start,
                        "rounds": rounds,
                        "bound": bound,
                        "kind": "bound_exceeded",
                    }
                )
            if table[terminal] != terminal:
                failures.append(
                    {
                        "table": list(table),
                        "start_mask": start,
                        "kind": "terminal_not_fixed_point",
                    }
                )
            if table[terminal] & ~terminal:
                failures.append(
                    {"table": list(table), "start_mask": start, "kind": "not_extensive"}
                )
            # Idempotence: applying the map to the terminal is a no-op.
            if table[terminal] != terminal:
                failures.append(
                    {"table": list(table), "start_mask": start, "kind": "not_idempotent"}
                )
    return {
        "n": n,
        "candidates_enumerated": candidates_enumerated,
        "candidate_source": (
            "all_set_maps" if n == 2 else "all_extensive_maps_filtered_monotone"
        ),
        "monotone_extensive_maps": monotone_extensive,
        "orbit_checks": checked,
        "failures": failures,
        "monotone_nonextensive_cycle_witnesses": monotone_nonextensive_cycles,
        "monotone_nonextensive_witness": monotone_nonextensive_witness,
        "all_checks_passed": not failures,
    }


def single_valued_grammar_table(n: int) -> Iterable[Tuple[int, ...]]:
    """All total single-valued binary product tables on ``n`` species.

    ``table[a*n + b]`` is the unique product species index of ``(a, b)``.
    """
    total = n ** (n * n)
    table = [0] * (n * n)
    for code in range(total):
        value = code
        for i in range(n * n):
            table[i] = value % n
            value //= n
        yield tuple(table)


def phi_mask(mask: int, table: Sequence[int], n: int) -> int:
    out = mask
    for a in range(n):
        if (mask >> a) & 1:
            row = a * n
            for b in range(n):
                if (mask >> b) & 1:
                    out |= 1 << table[row + b]
    return out


def iterate_mask_phi(mask: int, table: Sequence[int], n: int) -> Tuple[List[int], int]:
    orbit = [mask]
    for _ in range(n + 2):
        nxt = phi_mask(orbit[-1], table, n)
        orbit.append(nxt)
        if nxt == orbit[-2]:
            return orbit, len(orbit) - 2
    raise RuntimeError("phi iteration did not stabilize")


def check_single_valued_grammars_exhaustive(n: int) -> Dict:
    """Exhaustive check of stabilization for every total single-valued grammar.

    For ``n = 3`` all ``3^9 = 19683`` tables are enumerated (8 starts each).
    """
    failures: List[Dict] = []
    orbits = 0
    max_rounds_by_size: Dict[int, int] = {}
    for table in single_valued_grammar_table(n):
        for start in range(1 << n):
            orbits += 1
            orbit, rounds = iterate_mask_phi(start, table, n)
            bound = n - bin(start).count("1")
            terminal = orbit[-1]
            if rounds > bound:
                failures.append(
                    {
                        "table": list(table),
                        "start_mask": start,
                        "rounds": rounds,
                        "bound": bound,
                        "kind": "bound_exceeded",
                    }
                )
            if phi_mask(terminal, table, n) != terminal:
                failures.append(
                    {"table": list(table), "start_mask": start, "kind": "terminal_not_fixed"}
                )
            size = bin(start).count("1")
            max_rounds_by_size[size] = max(max_rounds_by_size.get(size, 0), rounds)
    return {
        "n": n,
        "grammars_enumerated": n ** (n * n),
        "orbit_checks": orbits,
        "max_rounds_by_initial_size": {str(k): v for k, v in sorted(max_rounds_by_size.items())},
        "failures": failures,
        "all_checks_passed": not failures,
    }


def check_single_valued_grammars_sampled(n: int, samples: int, seed: int) -> Dict:
    """Deterministic pseudo-random sample of grammars for ``n >= 4`` (support only)."""
    import random

    rng = random.Random(seed)
    failures: List[Dict] = []
    orbits = 0
    max_rounds = 0
    for _ in range(samples):
        table = tuple(rng.randrange(n) for _ in range(n * n))
        for start in range(1 << n):
            orbits += 1
            orbit, rounds = iterate_mask_phi(start, table, n)
            bound = n - bin(start).count("1")
            if rounds > bound or phi_mask(orbit[-1], table, n) != orbit[-1]:
                failures.append(
                    {
                        "table": list(table),
                        "start_mask": start,
                        "rounds": rounds,
                        "bound": bound,
                    }
                )
            max_rounds = max(max_rounds, rounds)
    return {
        "n": n,
        "samples": samples,
        "seed": seed,
        "orbit_checks": orbits,
        "max_rounds_observed": max_rounds,
        "failures": failures,
        "all_checks_passed": not failures,
    }


# ---------------------------------------------------------------------------
# Tightness witnesses and explicit obstructions
# ---------------------------------------------------------------------------


def chain_grammar(n: int) -> BinaryGrammar:
    """Partial grammar on species ``s0..s{n-1}`` with ``(si, si) -> s{i+1}``."""
    rules: Dict[Tuple[str, str], Tuple[Tuple[str, ...], ...]] = {}
    for i in range(n - 1):
        rules[(f"s{i}", f"s{i}")] = ((f"s{i+1}",),)
    return BinaryGrammar(rules=rules)


def tightness_witness(n: int) -> Dict:
    """Chain grammar attains the ``n - |P_0|`` stabilization bound exactly."""
    grammar = chain_grammar(n)
    orbit, rounds = closure_orbit({"s0"}, grammar, max_rounds=n + 2)
    return {
        "n": n,
        "rounds": rounds,
        "bound": n - 1,
        "tight": rounds == n - 1,
        "orbit_sizes": [len(p) for p in orbit],
        "orbit": [sorted(p) for p in orbit],
    }


def non_extensive_cycle_witness() -> Dict:
    """Monotone non-extensive map on ``n = 2`` with a 2-cycle."""
    # Masks over {a, b}: 0=empty, 1={a}, 2={b}, 3={a,b}.
    table = (0, 2, 1, 3)
    n = 2
    orbit = [1]
    for _ in range(4):
        orbit.append(table[orbit[-1]])
    return {
        "table": list(table),
        "n": n,
        "monotone": is_monotone_map(table, n),
        "extensive": is_extensive_map(table, n),
        "orbit_from_a": orbit,
        "cycle_length": 2,
        "note": "P1={b}, P2={a}: raw iteration without cumulative union cycles",
    }


def signature_closure_check(phases: Sequence[str], elementary: Sequence[Tuple[str, str]]) -> Dict:
    """Endpoint-signature closure under path composition on a finite phase set.

    Species are ordered endpoint pairs ``(u, v)``; ``(u, v)`` and ``(v, w)``
    compose to ``(u, w)``.  Returns orbit, terminal, round count and the
    ``|phases|^2`` bound check.
    """
    species = [f"{u}->{v}" for u in phases for v in phases]
    rules: Dict[Tuple[str, str], Tuple[Tuple[str, ...], ...]] = {}
    for a in species:
        u, v = a.split("->")
        for b in species:
            v2, w = b.split("->")
            if v == v2:
                rules[(a, b)] = ((f"{u}->{w}",),)
    grammar = BinaryGrammar(
        rules=rules,
        signature={s: tuple(s.split("->")) for s in species},
    )
    P0 = {f"{u}->{v}" for (u, v) in elementary}
    orbit, rounds = closure_orbit(P0, grammar, max_rounds=len(species) + 2)
    terminal = orbit[-1]
    cert = check_closed(terminal, grammar, require_total=True)
    bound = len(species) - len(P0)
    return {
        "phases": list(phases),
        "elementary": [f"{u}->{v}" for (u, v) in elementary],
        "rounds": rounds,
        "bound": bound,
        "terminal": sorted(terminal),
        "terminal_size": len(terminal),
        "orbit_sizes": [len(p) for p in orbit],
        "closed_with_totality": cert["closed"],
        "violations": cert["violations"][:5],
        "within_size_squared_bound": rounds <= len(species),
    }


def finite_phase_closure_example() -> Dict:
    """Exact finite instance: endpoint-compatible pairs force a third composite."""
    phases = ["0", "1", "2"]
    a = "0->1"
    b = "1->2"
    c = "0->2"
    grammar = BinaryGrammar(
        rules={(a, b): ((c,),)},
        signature={a: ("0", "1"), b: ("1", "2"), c: ("0", "2")},
    )
    open_cert = check_closed({a, b}, grammar, require_total=True)
    closed_cert = check_closed({a, b, c}, grammar, require_total=True)
    orbit, rounds = closure_orbit({a, b}, grammar)
    return {
        "phases": phases,
        "species": {"a": a, "b": b, "c": c},
        "open_set_certificate": open_cert,
        "closed_set_certificate": closed_cert,
        "orbit_rounds": rounds,
        "orbit": [sorted(p) for p in orbit],
    }


def missing_composite_witness() -> Dict:
    """Witness: {0->1, 1->2} without the 0->2 species is not closed."""
    phases = ["0", "1", "2"]
    a = "0->1"
    b = "1->2"
    c = "0->2"
    grammar = BinaryGrammar(
        rules={(a, b): ((c,),)},
        signature={a: ("0", "1"), b: ("1", "2"), c: ("0", "2")},
    )
    return check_closed({a, b}, grammar, require_total=True)
