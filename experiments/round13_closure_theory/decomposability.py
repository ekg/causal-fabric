"""Decomposability / "made of smaller things": criteria and counterexamples.

A species is *composite* relative to a declared size measure ``mu`` and a
declared binary product grammar if some rule emits a multiset containing it
whose reactants are all strictly smaller (``mu(part) < mu(x)``) and distinct
from ``x``.  Irreducible means no such rule exists.

Two distinct notions are kept separate:

- **support decomposition** (declared grammar or instantaneous defect-support
  split): purely combinatorial, depends on the declared measure and gauge;
- **dynamical decomposition** (linear superposition / non-interacting union):
  the evolved configuration equals the declared combination of the evolved
  parts for a declared horizon.

Naive composition/cost tests fail for exact finite witnesses shown here.
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from . import ca
from .core import BinaryGrammar

ADDITIVE_ECA_RULES = (90, 102, 170)


# ---------------------------------------------------------------------------
# Grammar-level decomposability criterion
# ---------------------------------------------------------------------------


def decompositions_of(
    grammar: BinaryGrammar,
    mu: Dict[str, int],
    species: str,
) -> Dict:
    """All declared decompositions of ``species`` under size measure ``mu``.

    A *strict* decomposition is a rule ``(a, b) -> m`` with ``species`` in
    ``m`` and ``mu[a] < mu[species]`` and ``mu[b] < mu[species]`` (both
    reactants are proper smaller parts).  A *weak support* decomposition drops
    the strictness requirement.
    """
    strict: List[Dict] = []
    weak: List[Dict] = []
    for (a, b), outcomes in sorted(grammar.rules.items()):
        for multiset in outcomes:
            if species not in multiset:
                continue
            record = {
                "reactants": [a, b],
                "outcome": list(multiset),
                "mu_reactants": [mu.get(a), mu.get(b)],
            }
            weak.append(record)
            if (
                a != species
                and b != species
                and mu.get(a, -1) < mu[species]
                and mu.get(b, -1) < mu[species]
            ):
                strict.append(record)
    return {
        "species": species,
        "mu": mu.get(species),
        "strict_decompositions": strict,
        "weak_decompositions": weak,
        "composite": bool(strict),
        "irreducible": not strict,
        "decomposition_count_strict": len(strict),
        "decomposition_count_weak": len(weak),
    }


def nonunique_factorization_example() -> Dict:
    """Counterexample: a species with two distinct irreducible decompositions."""
    grammar = BinaryGrammar(
        rules={
            ("a", "b"): (("x",),),
            ("c", "d"): (("x",),),
        }
    )
    mu = {"a": 1, "b": 1, "c": 1, "d": 1, "x": 2}
    cert = decompositions_of(grammar, mu, "x")
    parts_cert = {p: decompositions_of(grammar, mu, p) for p in ("a", "b", "c", "d")}
    return {
        "species_mu": mu,
        "x_certificate": cert,
        "parts_irreducible": {p: c["irreducible"] for p, c in parts_cert.items()},
        "two_distinct_decompositions": cert["decomposition_count_strict"] == 2,
    }


def cost_nonadditivity_examples() -> Dict:
    """Counterexamples to ``mu(product) == mu(part1) + mu(part2)``.

    Word grammar with ``mu = word length``:

    - overlap/absorption: ``(01, 10) -> 010`` has length 3 < 2 + 2 = 4;
    - superadditive: ``(01, 10) -> 010110`` has length 6 > 2 + 2 = 4;
    - equality: ``(01, 10) -> 0110`` has length 4 = 2 + 2 = 4.

    No universal additivity, subadditivity or superadditivity law holds for a
    general declared product grammar.
    """
    records = []
    for name, outcome, expected in (
        ("overlap_subadditive", "010", 3),
        ("superadditive", "010110", 6),
        ("additive", "0110", 4),
    ):
        lhs = len(outcome)
        rhs = len("01") + len("10")
        records.append(
            {
                "name": name,
                "outcome": outcome,
                "mu_outcome": lhs,
                "sum_mu_parts": rhs,
                "difference": lhs - rhs,
                "relation": (
                    "subadditive"
                    if lhs < rhs
                    else ("superadditive" if lhs > rhs else "additive")
                ),
                "expected_mu": expected,
            }
        )
    return {
        "mu": "word length",
        "records": records,
        "subadditive_witness": records[0],
        "superadditive_witness": records[1],
        "additive_witness": records[2],
    }


def round11_decomposition_record_check(records: Sequence[Dict]) -> Dict:
    """Audit committed Round-11 ``decomposable_species_removed`` records.

    For each record, check the declared component widths and offsets against
    the composite defect width.  A *strict* decomposition into smaller parts
    requires every component width ``< defect_width``; records with a
    component width equal to the composite width are not strict
    decompositions and are preserved as counterexamples to reading the
    Round-11 filter as "made of strictly smaller things".
    """
    violations: List[Dict] = []
    fits = 0
    checked = 0
    for rec in records:
        checked += 1
        sp = rec["species"]
        dec = rec["decomposition"]
        width = sp["defect_width"]
        wa = dec["component_a_width"]
        wb = dec["component_b_width"]
        oa = dec["offset_a"]
        ob = dec["offset_b"]
        strict = wa < width and wb < width
        fit = (oa + wa <= width) and (ob + wb <= width)
        if fit:
            fits += 1
        if not strict:
            violations.append(
                {
                    "defect_width": width,
                    "component_widths": [wa, wb],
                    "offsets": [oa, ob],
                    "q": sp.get("q"),
                    "e": sp.get("e"),
                    "reason": "component width not strictly smaller than composite width",
                }
            )
    return {
        "records_checked": checked,
        "offset_width_fits": fits,
        "non_strict_decomposition_count": len(violations),
        "non_strict_violations": violations,
        "all_offsets_fit": fits == checked,
        "strict_fraction": (
            f"{checked - len(violations)}/{checked}" if checked else "0/0"
        ),
    }


# ---------------------------------------------------------------------------
# Dynamical decomposition: additive superposition and non-interacting unions
# ---------------------------------------------------------------------------


def check_linearity_ring(rule: int, size: int) -> Dict:
    """Exhaustive GF(2)-linearity check ``F(x XOR y) == F(x) XOR F(y)`` on a ring."""
    total = 1 << size
    failures = []
    for x in range(total):
        fx = ca.step_ring(rule, x, size)
        for y in range(total):
            if ca.step_ring(rule, x ^ y, size) != (fx ^ ca.step_ring(rule, y, size)):
                if len(failures) < 5:
                    failures.append({"x": x, "y": y})
    return {
        "rule": rule,
        "ring_size": size,
        "pairs_checked": total * total,
        "linear": not failures,
        "failures": failures,
    }


def line_union_decomposition_witnesses(
    rule: int,
    max_width: int,
    horizon: int,
    padding: int,
) -> Dict:
    """Enumerate support splits of small words and compare union decomposition.

    For a word ``x`` (bitmask) with at least two 1-bits and a disjoint proper
    split ``x = a | b`` (both nonzero masks ``a & b == 0``), the split is
    *non-interacting to horizon T* if for every ``t <= T``
    ``F^t(x) == F^t(a) | F^t(b)`` on the zero-padded line.  Otherwise the
    first divergence step is an interaction witness.  The window has width
    ``2*padding + max_width`` with initial supports in cells
    ``padding..padding+max_width-1``; ``padding >= horizon`` keeps the light
    cone inside the window so the window boundary equals the open zero-padded
    line.
    """
    width = 2 * padding + max_width
    free_splits = 0
    interacting_splits = 0
    words_with_free_split = 0
    words_all_splits_interacting = 0
    words_with_mixed_verdicts = 0
    first_interaction_witness = None
    first_free_witness = None
    for wlen in range(1, max_width + 1):
        for pattern in range(1, 1 << wlen):
            if bin(pattern).count("1") < 2:
                continue
            state = pattern << padding
            rows_x = ca.line_rows(rule, state, width, horizon)
            # Enumerate proper nonzero disjoint submask splits of the support.
            bits = [i for i in range(wlen) if (pattern >> i) & 1]
            split_found_free = False
            split_found_interacting = False
            for mask_index in range(1, (1 << len(bits)) - 1):
                a = 0
                b = 0
                for j, bit in enumerate(bits):
                    if (mask_index >> j) & 1:
                        a |= 1 << (bit + padding)
                    else:
                        b |= 1 << (bit + padding)
                if a == 0 or b == 0:
                    continue
                rows_a = ca.line_rows(rule, a, width, horizon)
                rows_b = ca.line_rows(rule, b, width, horizon)
                free = all(
                    rows_x[t] == (rows_a[t] | rows_b[t]) for t in range(horizon + 1)
                )
                if free:
                    split_found_free = True
                    free_splits += 1
                    if first_free_witness is None:
                        first_free_witness = {
                            "word": ca.bits_to_word(state, width),
                            "word_width": wlen,
                            "pattern": pattern,
                            "split_a": ca.bits_to_word(a, width),
                            "split_b": ca.bits_to_word(b, width),
                        }
                else:
                    split_found_interacting = True
                    interacting_splits += 1
                    diverge = next(
                        t
                        for t in range(horizon + 1)
                        if rows_x[t] != (rows_a[t] | rows_b[t])
                    )
                    if first_interaction_witness is None:
                        first_interaction_witness = {
                            "word": ca.bits_to_word(state, width),
                            "word_width": wlen,
                            "pattern": pattern,
                            "split_a": ca.bits_to_word(a, width),
                            "split_b": ca.bits_to_word(b, width),
                            "first_divergence_step": diverge,
                            "evolved_word": ca.bits_to_word(rows_x[diverge], width),
                            "union_of_evolved_parts": ca.bits_to_word(
                                rows_a[diverge] | rows_b[diverge], width
                            ),
                        }
            if split_found_free:
                words_with_free_split += 1
            if not split_found_free and split_found_interacting:
                words_all_splits_interacting += 1
            if split_found_free and split_found_interacting:
                words_with_mixed_verdicts += 1
    return {
        "rule": rule,
        "max_word_width": max_width,
        "horizon": horizon,
        "padding": padding,
        "window_width": width,
        "words_with_free_split": words_with_free_split,
        "words_all_splits_interacting": words_all_splits_interacting,
        "words_with_mixed_verdicts": words_with_mixed_verdicts,
        "free_splits": free_splits,
        "interacting_splits": interacting_splits,
        "first_free_witness": first_free_witness,
        "first_interaction_witness": first_interaction_witness,
    }


def linear_superposition_witnesses() -> Dict:
    """Rule 90: a single 1 decomposes dynamically as XOR of two evolved cells.

    Also exhibits the *reproduction* of the single-cell object by Rule 90
    (see ``reproduction.py``): a support-indecomposable object can split into
    two copies under a linear rule.
    """
    width = 9
    padding = 4
    initial = 1 << padding
    rows = ca.line_rows(90, initial, width, 2)
    return {
        "rule": 90,
        "window_width": width,
        "padding": padding,
        "initial": ca.bits_to_word(initial, width),
        "rows": [ca.bits_to_word(r, width) for r in rows],
        "row_one_positions": [list(ca.one_positions(r, width)) for r in rows],
        "t1_copies": len(ca.one_positions(rows[1], width)),
        "t1_positions": list(ca.one_positions(rows[1], width)),
    }
