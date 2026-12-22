"""Self-constructing / reproducing objects: finite constructions and obstructions.

Two exact settings are used, both within declared finite caps:

1. **ECA line objects** under the canonical convention ``f_R(l,c,h)``.  An
   object ``X`` is a declared word on the zero background (up to translation);
   a configuration *contains two copies of X* if it has two occurrences of the
   word separated by more than the radius-1 interaction distance.  All 256 ECA
   rules are scanned for one-step duplication of the single-cell object ``1``.
2. **Finite reaction chemistry** (multiset rewrites) with a declared additive
   mass invariant ``m``.  Conservation of ``m`` obstructs self-reproduction
   from a single copy without a resource; a resource-balanced rule gives an
   explicit finite construction.
"""

from __future__ import annotations

from collections import deque
from itertools import product
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple

from . import ca

Multiset = Tuple[str, ...]


def _multiset_subtract(a: Multiset, b: Multiset) -> Optional[Multiset]:
    """Multiset difference ``a - b`` if ``b <= a`` elementwise, else ``None``."""
    counts: Dict[str, int] = {}
    for x in a:
        counts[x] = counts.get(x, 0) + 1
    for x in b:
        if counts.get(x, 0) == 0:
            return None
        counts[x] -= 1
    return tuple(sorted(k for k, v in counts.items() for _ in range(v)))


def _mass(multiset: Multiset, masses: Dict[str, int]) -> int:
    return sum(masses[x] for x in multiset)


# ---------------------------------------------------------------------------
# ECA one-step duplication scan
# ---------------------------------------------------------------------------


def eca_single_cell_duplication_scan() -> Dict:
    """Scan all 256 ECA rules for one-step duplication of the object ``1``.

    Window: open zero-padded line of width 9, single 1 at cell 4.  One step
    produces the output row.  The object ``1`` is duplicated in one step iff
    the output row has exactly two separated 1s at cells 3 and 5 (distance
    2 > radius 1), i.e. ``f_R(0,0,0) = 0`` (the empty background stays empty),
    ``f_R(0,0,1) = 1``, ``f_R(1,0,0) = 1`` and ``f_R(0,1,0) = 0``.  Bits for
    neighbourhoods 011, 110, 111 are unconstrained on this input, so exactly
    ``2^4 = 16`` ECA rules duplicate the single-cell object in one step.
    """
    width = 9
    padding = 4
    initial = 1 << padding
    duplicating: List[int] = []
    patterns: Dict[str, List[int]] = {}
    for rule in range(256):
        out = ca.step_line(rule, initial, width)
        positions = ca.one_positions(out, width)
        if positions == (padding - 1, padding + 1):
            duplicating.append(rule)
            key = ca.bits_to_word(out, width)
            patterns.setdefault(key, []).append(rule)
    # Bit-level characterisation derived from the scan.
    bit_char = []
    for rule in range(256):
        if (
            ca.rule_bit(rule, 0, 0, 0) == 0
            and ca.rule_bit(rule, 0, 0, 1) == 1
            and ca.rule_bit(rule, 1, 0, 0) == 1
            and ca.rule_bit(rule, 0, 1, 0) == 0
        ):
            bit_char.append(rule)
    rule90_rows = ca.line_rows(90, initial, width, 3)
    return {
        "window_width": width,
        "padding": padding,
        "initial_word": ca.bits_to_word(initial, width),
        "rules_scanned": 256,
        "duplicating_rules": duplicating,
        "duplicating_rule_count": len(duplicating),
        "predicted_by_bit_conditions": bit_char,
        "bit_characterisation_matches_scan": duplicating == bit_char,
        "one_step_output_patterns": {k: v for k, v in sorted(patterns.items())},
        "rule90_rows": [ca.bits_to_word(r, width) for r in rule90_rows],
        "rule90_one_positions": [list(ca.one_positions(r, width)) for r in rule90_rows],
        "rule90_one_count": [bin(r).count("1") for r in rule90_rows],
        "rule90_in_duplicating_set": 90 in duplicating,
    }


def eca_reproduction_witness() -> Dict:
    """Explicit finite construction: Rule 90 duplicates the single-cell object.

    ``X = 1`` on the zero background; at ``t = 1`` the row contains two copies
    of ``X`` at cells 3 and 5 of a width-9 window (distance 2 > radius 1).
    """
    width = 9
    padding = 4
    initial = 1 << padding
    rows = ca.line_rows(90, initial, width, 2)
    positions = [ca.one_positions(r, width) for r in rows]
    copies_t1 = positions[1]
    return {
        "rule": 90,
        "background": "zero-padded infinite line",
        "object": "single 1",
        "window_width": width,
        "padding": padding,
        "rows": [ca.bits_to_word(r, width) for r in rows],
        "one_positions": [list(p) for p in positions],
        "t1_copy_positions": list(copies_t1),
        "t1_copy_count": len(copies_t1),
        "t1_separation": copies_t1[1] - copies_t1[0],
        "reproduces_in_one_step": len(copies_t1) == 2
        and copies_t1[1] - copies_t1[0] >= 2,
        "ones_not_conserved": [bin(r).count("1") for r in rows],
    }


# ---------------------------------------------------------------------------
# Reaction chemistry: mass obstruction and resource construction
# ---------------------------------------------------------------------------


def enumerate_mass_balanced_rules(
    species: Sequence[str],
    masses: Dict[str, int],
    max_in: int = 2,
    max_out: int = 2,
) -> List[Tuple[Multiset, Multiset]]:
    """All multiset rewrite rules with sizes in ``1..max_*`` and equal mass."""
    multisets: List[Multiset] = []
    for size in range(1, max(max_in, max_out) + 1):
        for combo in product(species, repeat=size):
            multisets.append(tuple(sorted(combo)))
    multisets = sorted(set(multisets))
    rules: List[Tuple[Multiset, Multiset]] = []
    for inp in multisets:
        if len(inp) > max_in:
            continue
        mi = _mass(inp, masses)
        for outp in multisets:
            if len(outp) > max_out:
                continue
            if _mass(outp, masses) == mi:
                rules.append((inp, outp))
    return rules


def reachable_multisets(
    rules: Sequence[Tuple[Multiset, Multiset]],
    initial: Multiset,
    max_steps: int,
    max_states: int = 10000,
) -> Dict:
    """Exact bounded BFS over multisets (replace one reactant multiset by output)."""
    seen: Set[Multiset] = {tuple(sorted(initial))}
    frontier: deque = deque([(tuple(sorted(initial)), 0)])
    by_step: List[List[Multiset]] = [[tuple(sorted(initial))]]
    while frontier:
        state, depth = frontier.popleft()
        if depth >= max_steps:
            continue
        for inp, outp in rules:
            remainder = _multiset_subtract(state, inp)
            if remainder is None:
                continue
            nxt = tuple(sorted(remainder + outp))
            if nxt not in seen:
                seen.add(nxt)
                frontier.append((nxt, depth + 1))
                if len(by_step) <= depth + 1:
                    while len(by_step) <= depth + 1:
                        by_step.append([])
                by_step[depth + 1].append(nxt)
                if len(seen) > max_states:
                    return {
                        "states": sorted(seen),
                        "by_step": by_step,
                        "truncated": True,
                        "max_steps": max_steps,
                    }
    return {
        "states": sorted(seen),
        "by_step": by_step,
        "truncated": False,
        "max_steps": max_steps,
    }


def mass_obstruction_exhaustive_check() -> Dict:
    """Exhaustive check on small mass-balanced chemistries.

    Species ``{X, R}`` with masses ``m(X) = m(R) = 1``; all mass-balanced rules
    with one or two reactants and products.  Every network (all subsets of the
    rule set) is started from ``{X}`` and explored exactly: no reachable
    multiset can contain two copies of ``X``.  From ``{X, R}`` networks with
    the resource rule ``(X, R) -> (X, X)`` do reach two copies of ``X``.
    """
    species = ("X", "R")
    masses = {"X": 1, "R": 1}
    rules = enumerate_mass_balanced_rules(species, masses, max_in=2, max_out=2)
    # Keep rule count manageable: all rules whose total mass is 1 or 2.
    repeat_violations = 0
    networks_checked = 0
    reproduces_with_resource = 0
    resource_rule = (("R", "X"), ("X", "X"))
    assert resource_rule in rules
    # Enumerate all networks that contain the resource rule and one optional rule.
    for extra in [None] + list(rules):
        network = [resource_rule] + ([extra] if extra is not None and extra != resource_rule else [])
        networks_checked += 1
        reach_alone = reachable_multisets(network, ("X",), max_steps=4)
        if any(state.count("X") >= 2 for state in reach_alone["states"]):
            repeat_violations += 1
        reach_res = reachable_multisets(network, ("R", "X"), max_steps=4)
        if any(state.count("X") >= 2 for state in reach_res["states"]):
            reproduces_with_resource += 1
    # Also exhaustively enumerate every network (all subsets) of the mass-1 and
    # mass-2 rules from the mass-2 subtable, checking the mass obstruction.
    low_rules = [
        r for r in rules if _mass(r[0], masses) <= 2 and len(r[0]) >= 1
    ]
    subset_violations = 0
    subsets_checked = 0
    for mask in range(1 << len(low_rules)):
        network = [low_rules[i] for i in range(len(low_rules)) if (mask >> i) & 1]
        subsets_checked += 1
        reach = reachable_multisets(network, ("X",), max_steps=4)
        if any(state.count("X") >= 2 for state in reach["states"]):
            subset_violations += 1
    witness = reachable_multisets([resource_rule], ("R", "X"), max_steps=2)
    alone = reachable_multisets([resource_rule], ("X",), max_steps=2)
    return {
        "species": list(species),
        "masses": masses,
        "mass_balanced_rules_total": len(rules),
        "low_mass_rules": len(low_rules),
        "rule_networks_with_resource": networks_checked,
        "networks_from_single_X_reaching_two_X": repeat_violations,
        "networks_from_X_plus_resource_reaching_two_X": reproduces_with_resource,
        "all_subsets_checked": subsets_checked,
        "all_subset_networks_from_single_X_reaching_two_X": subset_violations,
        "single_X_reach": [list(s) for s in alone["states"]],
        "resource_reach": [list(s) for s in witness["states"]],
        "obstruction_holds": repeat_violations == 0 and subset_violations == 0,
    }


def multiplicity_nonincreasing_obstruction_check() -> Dict:
    """Second obstruction: non-increasing total count prevents reproduction.

    Over species ``{X, R}``, build the rule pool with 1 or 2 reactants and
    products whose every rule satisfies ``|out| <= |in|``; enumerate all
    networks containing up to two rules (declared finite cap).  From single
    ``{X}`` no reachable multiset has total size ``>= 2``.
    """
    from itertools import combinations

    species = ("X", "R")
    multisets: List[Multiset] = []
    for size in (1, 2):
        for combo in product(species, repeat=size):
            multisets.append(tuple(sorted(combo)))
    multisets = sorted(set(multisets))
    rules = [
        (inp, outp)
        for inp in multisets
        for outp in multisets
        if len(outp) <= len(inp)
    ]
    networks = [()]
    networks.extend((r,) for r in rules)
    networks.extend(combinations(rules, 2))
    violations = 0
    checked = 0
    for network in networks:
        checked += 1
        reach = reachable_multisets(list(network), ("X",), max_steps=3)
        if any(len(state) >= 2 for state in reach["states"]):
            violations += 1
    return {
        "rules_pool": len(rules),
        "networks_checked": checked,
        "max_rules_per_network": 2,
        "networks_exceeding_single_count": violations,
        "obstruction_holds": violations == 0,
    }


def bounded_mass_state_space_finiteness() -> Dict:
    """Finite state space under a positive mass invariant (exact decision).

    With species masses ``(1, 1, 2)`` and total mass bounded by ``M = 4``, the
    number of multisets with mass ``<= M`` is finite; enumerate them exactly
    and check the counted formula equals the brute-force count.
    """
    species = ("X", "R", "Z")
    masses = {"X": 1, "R": 1, "Z": 2}
    M = 4
    multisets = []
    for total_size in range(0, M + 1):
        for combo in product(species, repeat=total_size):
            if _mass(combo, masses) <= M:
                multisets.append(tuple(sorted(combo)))
    unique = sorted(set(multisets))
    # Generate function coefficient count for masses 1,1,2 up to M.
    ways = [0] * (M + 1)
    ways[0] = 1
    for mass in (1, 1, 2):
        for total in range(mass, M + 1):
            ways[total] += ways[total - mass]
    return {
        "species": list(species),
        "masses": masses,
        "mass_bound": M,
        "multisets_enumerated": len(unique),
        "count_by_mass": {str(m): ways[m] for m in range(M + 1)},
        "formula_total": sum(ways),
        "formula_matches_enumeration": sum(ways) == len(unique),
        "note": "positive mass invariant bounds multiset state space; reachability is then finite-state exact BFS",
    }


def self_constructing_nested_example() -> Dict:
    """Finite construction: an object emits a copy plus a composite containing it.

    Species masses: ``A = 1``, ``R = 2``, ``Z = 2`` where ``Z`` is declared to
    contain ``A`` as a subobject (``Z = A + B`` with ``mu(A) = 1, mu(B) = 1``).
    The rule ``(A, R) -> (A, Z)`` is mass balanced (``1 + 2 = 1 + 2``): from
    ``A`` plus resource ``R`` it yields a copy of ``A`` *and* a composite ``Z``
    containing ``A``.  Without the resource (initial ``{A}`` only) it cannot
    fire, matching the mass obstruction.
    """
    masses = {"A": 1, "R": 2, "Z": 2}
    rule = (("A", "R"), ("A", "Z"))
    mass_in = _mass(rule[0], masses)
    mass_out = _mass(rule[1], masses)
    reach_with = reachable_multisets([rule], ("A", "R"), max_steps=2)
    reach_alone = reachable_multisets([rule], ("A",), max_steps=2)
    contains_subobject = {"composite": "Z", "subobject": "A", "mu": {"A": 1, "Z": 2}}
    states_with = [list(s) for s in reach_with["states"]]
    emits_copy_plus_composite = any(
        "A" in state and "Z" in state and state.count("A") >= 1
        for state in reach_with["states"]
    )
    return {
        "masses": masses,
        "rule": [list(rule[0]), list(rule[1])],
        "mass_balanced": mass_in == mass_out,
        "reachable_with_resource": states_with,
        "reachable_alone": [list(s) for s in reach_alone["states"]],
        "composite_subobject": contains_subobject,
        "emits_copy_plus_composite": emits_copy_plus_composite,
        "requires_resource": [list(s) for s in reach_alone["states"]] == [["A"]],
    }
