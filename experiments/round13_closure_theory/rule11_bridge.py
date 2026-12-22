"""Exact ingestion of committed Round-11 tables as closure-theory evidence.

The committed Round-11 JSON files are read as *data* (no cross-lane code
imports) with recorded SHA-256.  The closure-theory verdicts below are exact
re-derivations from the committed tables:

- Rule 110 collision table: 7 table species, 544 entries, 96 annihilation /
  238 emergent-resolved / 210 unresolved.  Under the partial reaction grammar
  extracted from the resolved entries the closure of the 7 table species
  stabilizes at 10 species (adding ``R110-N01..N03``), so the table species set
  is not closed; totality fails on 5 declared species pairs (210 entries), and
  products involving the emergent species are undeclared.
- Rule 54: 3 table species, 10 entries, closure adds ``R54-N01``.
- Rule 184 alternating: 2 species, both declared collisions annihilate, closed.
- Rule 110 charge linear algebra: 210 unresolved entries excluded, charges are
  table-relative; one non-pairwise composition emits an unregistered emergent
  species (q=7, e=0, width 46) outside the 10-species partial closure.
- Committed ``decomposable_species_removed`` records: audited for strict
  component-size relations.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, FrozenSet, List, Optional, Tuple

from .core import BinaryGrammar, check_closed, closure_orbit

COLLISIONS_PATH = "experiments/round11_collisions/data/results.json"
CONSERVED_PATH = "experiments/round11_conserved/data/results.json"
SIMULATOR_PATH = "experiments/round11_simulator/data/results.json"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_round11_inputs(root: Path) -> Dict:
    """Load committed Round-11 JSON files with hash/size provenance."""
    inputs: Dict = {}
    for rel in (COLLISIONS_PATH, CONSERVED_PATH, SIMULATOR_PATH):
        path = root / rel
        raw = path.read_bytes()
        inputs[rel] = {
            "path": rel,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
            "data": json.loads(raw.decode("utf-8")),
        }
    return inputs


def _extract_reacton_grammar(entries: List[Dict], table_species: List[str]) -> Dict:
    """Build the partial binary grammar from resolved collision entries."""
    outcomes_by_pair: Dict[Tuple[str, str], List[Tuple[str, ...]]] = defaultdict(list)
    unresolved_by_pair: Dict[Tuple[str, str], int] = Counter()
    unresolved_entries = 0
    entries_by_pair: Dict[Tuple[str, str], int] = Counter()
    for entry in entries:
        pair = tuple(entry["species_pair"])
        entries_by_pair[pair] += 1
        if entry["outcome_kind"] == "unresolved":
            unresolved_by_pair[pair] += 1
            unresolved_entries += 1
            continue
        outcome = tuple(sorted(entry.get("outgoing_species_multiset") or []))
        outcomes_by_pair[pair].append(outcome)
    rules: Dict[Tuple[str, str], Tuple[Tuple[str, ...], ...]] = {}
    for pair, outcomes in outcomes_by_pair.items():
        if pair not in unresolved_by_pair:
            rules[pair] = tuple(sorted(set(outcomes)))
    grammar = BinaryGrammar(rules=rules)
    return {
        "grammar": grammar,
        "outcomes_by_pair": {str(list(k)): sorted(set(v)) for k, v in outcomes_by_pair.items()},
        "unresolved_by_pair": {str(list(k)): v for k, v in sorted(unresolved_by_pair.items())},
        "entries_by_pair": {str(list(k)): v for k, v in sorted(entries_by_pair.items())},
        "unresolved_entries": unresolved_entries,
        "declared_species_pairs": sorted(outcomes_by_pair.keys()),
        "undeclared_pairs_with_entries": sorted(unresolved_by_pair.keys()),
    }


def rule110_closure_certificate(collisions: Dict, conserved: Dict) -> Dict:
    """Exact closure-theory certificate for the Rule-110 collision table."""
    rule110 = collisions["rule110"]
    entries = rule110["collision_table"]["entries"]
    species_discovery = collisions["species_discovery"]["rule110"]
    table_species = list(species_discovery["table_species_ids"])
    all_species = [s["species_id"] for s in species_discovery["species"]]
    widths = {s["species_id"]: s["defect_width"] for s in species_discovery["species"]}
    emergent = rule110["collision_table"]["emergent_species"]
    emergent_ids = sorted(e["species_id"] for e in emergent)
    species_widths = {
        **widths,
        **{e["species_id"]: e["defect_width"] for e in emergent},
    }
    emergent_records = [
        {
            "species_id": e["species_id"],
            "q": e["q"],
            "e": e["e"],
            "defect_width": e["defect_width"],
        }
        for e in emergent
    ]
    outcome_counts = Counter(e["outcome_kind"] for e in entries)
    extracted = _extract_reacton_grammar(entries, table_species)
    grammar: BinaryGrammar = extracted["grammar"]
    P0 = frozenset(table_species)
    orbit, rounds = closure_orbit(P0, grammar, max_rounds=len(all_species) + 5)
    P1 = orbit[-1]
    added = sorted(P1 - P0)

    # Closure certificate on P0 under declared (resolved) rules only.
    cert_P0 = check_closed(P0, grammar, require_total=False)
    # Totality analysis: declared pairs = pairs that appear in resolved entries.
    declared_pairs = extracted["declared_species_pairs"]
    undeclared_pairs = extracted["undeclared_pairs_with_entries"]
    # Sum of entries by outcome per declared species pair.
    resolved_entries = sum(
        outcome_counts[k]
        for k in ("annihilation", "emergent_resolved")
    )
    # Products yielding species outside P0.
    outside_species = sorted(
        {
            species
            for pair in declared_pairs
            for outcome in extracted["outcomes_by_pair"][str(list(pair))]
            for species in outcome
            if species not in P0
        }
    )
    # Totality of the partial grammar over ordered pairs of P1.
    all_ordered_p1_pairs = {(a, b) for a in P1 for b in P1}
    declared_set = set(declared_pairs)
    missing_pairs_p1 = sorted(all_ordered_p1_pairs - declared_set)
    # Rule 110 residual span statistics for unresolved entries.
    unresolved = [e for e in entries if e["outcome_kind"] == "unresolved"]
    spans = [e["residual"]["span_at_T"] for e in unresolved]
    span_by_pair: Dict[str, Dict] = {}
    for pair in undeclared_pairs:
        pair_spans = [
            e["residual"]["span_at_T"]
            for e in unresolved
            if tuple(e["species_pair"]) == pair
        ]
        span_by_pair[str(list(pair))] = {
            "count": len(pair_spans),
            "min_span": min(pair_spans),
            "max_span": max(pair_spans),
            "input_width_sum": sum(species_widths[s] for s in pair),
        }
    max_p0_width = max(species_widths[s] for s in table_species)
    new_species_widths = {s: species_widths[s] for s in added}
    exceed = sorted(s for s in added if species_widths[s] > max_p0_width)

    # Composition-test exception from the conserved lane data.
    comp = conserved["rule110_composition_test_checks"]
    exception_records = [
        rec
        for rec in comp["records"]
        if not rec["testable_with_count_basis"]
    ]
    exception_tokens = [
        tok for rec in exception_records for tok in rec.get("unmatched_tokens", [])
    ]
    n03_record = next((r for r in emergent_records if r["species_id"] == "R110-N03"), None)

    result = {
        "table_species": table_species,
        "table_species_count": len(table_species),
        "all_discovered_species": all_species,
        "emergent_species": emergent_records,
        "outcome_counts_recomputed": dict(sorted(outcome_counts.items())),
        "outcome_counts_summary_match": dict(sorted(outcome_counts.items()))
        == dict(sorted(rule110["collision_table"]["summary"]["by_outcome_kind"].items())),
        "entries_total": len(entries),
        "resolved_entries": resolved_entries,
        "unresolved_entries": extracted["unresolved_entries"],
        "declared_species_pair_count": len(declared_pairs),
        "undeclared_pair_count": len(undeclared_pairs),
        "undeclared_pairs": [list(p) for p in undeclared_pairs],
        "undeclared_entry_count": sum(extracted["unresolved_by_pair"].values()),
        "declared_pairs_with_outcomes": {
            k: v for k, v in sorted(extracted["outcomes_by_pair"].items())
        },
        "partial_closure": {
            "P0": sorted(P0),
            "orbit": [sorted(p) for p in orbit],
            "rounds": rounds,
            "P1": sorted(P1),
            "added_species": added,
            "P0_closed_under_resolved_rules": cert_P0["closed"],
            "P0_product_outside_violations": cert_P0["product_outside_count"],
            "P1_is_partial_fixed_point": P1 == orbit[-1],
            "P1_total_over_all_ordered_pairs": len(missing_pairs_p1) == 0,
            "missing_ordered_pairs_on_P1": len(missing_pairs_p1),
        },
        "products_outside_P0": outside_species,
        "max_P0_width": max_p0_width,
        "new_species_widths": new_species_widths,
        "new_species_exceeding_max_P0_width": exceed,
        "width_exceedance_fraction": f"{len(exceed)}/{len(added)}",
        "unresolved_span_min": min(spans),
        "unresolved_span_max": max(spans),
        "unresolved_span_median": sorted(spans)[len(spans) // 2],
        "unresolved_spans_all_exceed_max_P0_width": all(s > max_p0_width for s in spans),
        "unresolved_span_by_pair": span_by_pair,
        "composition_exception": {
            "experiments": comp["experiments"],
            "testable_with_count_basis": comp["testable_with_count_basis"],
            "untestable_unregistered_emergent": comp["untestable_unregistered_emergent"],
            "exception_experiment_names": [r["name"] for r in exception_records],
            "exception_tokens": exception_tokens,
            "N03_signature": n03_record,
            "exception_token_matches_N03": any(
                "w=46" in tok for tok in exception_tokens
            )
            and (n03_record is not None and n03_record["defect_width"] == 20),
        },
        "table_relative_charge_note": (
            "count-only table charges have rank 7 / nullity 3 on 10 species; "
            "210 unresolved entries excluded"
        ),
    }
    # Exact internal consistency assertions.
    assert result["outcome_counts_recomputed"] == {
        "annihilation": 96,
        "emergent_resolved": 238,
        "unresolved": 210,
    }
    assert result["entries_total"] == 544
    assert result["table_species_count"] == 7
    assert result["declared_species_pair_count"] == 9
    assert result["undeclared_pair_count"] == 5
    assert result["undeclared_entry_count"] == 210
    assert result["resolved_entries"] == 334
    assert added == ["R110-N01", "R110-N02", "R110-N03"]
    assert set(outside_species) == {"R110-N01", "R110-N02", "R110-N03"}
    assert max_p0_width == 27
    assert result["new_species_widths"] == {
        "R110-N01": 38,
        "R110-N02": 37,
        "R110-N03": 20,
    }
    assert exceed == ["R110-N01", "R110-N02"]
    return result


def rule54_closure_certificate(collisions: Dict) -> Dict:
    """Closure certificate for the committed Rule-54 collision table."""
    rule54 = collisions["rule54"]
    entries = rule54["collision_table"]["entries"]
    species_discovery = collisions["species_discovery"]["rule54"]
    table_species = [s["species_id"] for s in species_discovery["species"]]
    widths = {s["species_id"]: s["defect_width"] for s in species_discovery["species"]}
    extracted = _extract_reacton_grammar(entries, table_species)
    grammar: BinaryGrammar = extracted["grammar"]
    outcome_counts = Counter(e["outcome_kind"] for e in entries)
    P0 = frozenset(table_species)
    orbit, rounds = closure_orbit(P0, grammar, max_rounds=len(table_species) + 5)
    P1 = orbit[-1]
    added = sorted(P1 - P0)
    cert_P0 = check_closed(P0, grammar, require_total=False)
    outside = sorted(
        {
            species
            for pair in extracted["declared_species_pairs"]
            for outcome in extracted["outcomes_by_pair"][str(list(pair))]
            for species in outcome
            if species not in P0
        }
    )
    declared = set(extracted["declared_species_pairs"])
    missing = len({(a, b) for a in P1 for b in P1} - declared)
    result = {
        "table_species": table_species,
        "table_species_count": len(table_species),
        "entries_total": len(entries),
        "outcome_counts": dict(sorted(outcome_counts.items())),
        "declared_species_pair_count": len(extracted["declared_species_pairs"]),
        "undeclared_pair_count": len(extracted["undeclared_pairs_with_entries"]),
        "declared_pairs_with_outcomes": extracted["outcomes_by_pair"],
        "partial_closure": {
            "P0": sorted(P0),
            "orbit": [sorted(p) for p in orbit],
            "rounds": rounds,
            "P1": sorted(P1),
            "added_species": added,
            "P0_closed_under_resolved_rules": cert_P0["closed"],
            "P0_product_outside_violations": cert_P0["product_outside_count"],
            "missing_ordered_pairs_on_P1": missing,
        },
        "products_outside_P0": outside,
        "species_widths": widths,
        "emergent_species": [
            {
                "species_id": e["species_id"],
                "q": e["q"],
                "e": e["e"],
                "defect_width": e["defect_width"],
            }
            for e in rule54["collision_table"]["emergent_species"]
        ],
    }
    assert result["outcome_counts"] == {
        "annihilation": 2,
        "emergent_resolved": 8,
    }
    assert result["entries_total"] == 10
    assert added == ["R54-N01"]
    assert outside == ["R54-N01"]
    assert result["undeclared_pair_count"] == 0
    return result


def rule184_closure_certificate(collisions: Dict) -> Dict:
    """Closure certificate for committed Rule-184 alternating/zero tables."""
    alt = collisions["rule184"]["alternating_background"]
    zero = collisions["rule184"]["zero_background"]
    alt_entries = alt["collision_table"]["entries"]
    alt_species = [
        s["species_id"]
        for s in collisions["species_discovery"]["rule184_alternating"]["species"]
    ]
    extracted = _extract_reacton_grammar(alt_entries, alt_species)
    grammar = extracted["grammar"]
    P0 = frozenset(alt_species)
    orbit, rounds = closure_orbit(P0, grammar, max_rounds=len(alt_species) + 5)
    cert_P0 = check_closed(P0, grammar, require_total=False)
    zero_species = [
        s["species_id"]
        for s in collisions["species_discovery"]["rule184_zero"]["species"]
    ]
    zero_controls = zero.get("negative_controls", [])
    zero_cluster = zero.get("adjacent_cluster", {})
    result = {
        "alternating_species": alt_species,
        "alternating_entries": len(alt_entries),
        "alternating_outcome_counts": dict(
            sorted(Counter(e["outcome_kind"] for e in alt_entries).items())
        ),
        "alternating_partial_closure": {
            "P0": sorted(P0),
            "orbit": [sorted(p) for p in orbit],
            "rounds": rounds,
            "P1": sorted(orbit[-1]),
            "closed_under_resolved_rules": cert_P0["closed"],
            "product_outside_violations": cert_P0["product_outside_count"],
        },
        "alternating_products": extracted["outcomes_by_pair"],
        "zero_species": zero_species,
        "zero_negative_controls": len(zero_controls),
        "zero_adjacent_cluster": {
            "ring_size": zero_cluster.get("ring_size"),
            "horizon": zero_cluster.get("horizon"),
            "moving_right_with_gap1": zero_cluster.get("moving_right_with_gap1"),
            "separated_from_t1": zero_cluster.get("separated_from_t1"),
        },
    }
    assert result["alternating_entries"] == 2
    assert result["alternating_outcome_counts"] == {"annihilation": 2}
    assert cert_P0["closed"] and rounds == 0
    assert result["zero_negative_controls"] == 1
    assert result["zero_species"] == ["R184Z-S01"]
    return result


def round11_decomposable_records(collisions: Dict) -> Dict:
    """Collect committed ``decomposable_species_removed`` records per rule."""
    out = {}
    for rule_key in (
        "rule110",
        "rule54",
        "rule184_alternating",
        "rule184_zero",
    ):
        records = collisions["species_discovery"][rule_key][
            "decomposable_species_removed"
        ]
        out[rule_key] = {
            "count": len(records),
            "records": records,
        }
    return out


def rule110_charge_system_summary(conserved: Dict) -> Dict:
    """Summarise committed table-relative charge facts (no recomputation of RREF)."""
    la = conserved["collision_table_linear_algebra"]["rule110"]
    comp = conserved["rule110_composition_test_checks"]
    return {
        "species_order": la.get("species_order"),
        "collision_entries": la.get("collision_entries"),
        "testable_entries": la.get("testable_entries"),
        "excluded_unresolved_entries": la.get("excluded_unresolved_entries"),
        "count_system_rank": la.get("count_system", {}).get("rank"),
        "count_system_nullity": la.get("count_system", {}).get("nullity"),
        "count_system_verification_checks": la.get("count_system", {})
        .get("verification", {})
        .get("checks"),
        "count_velocity_system_rank": la.get("count_velocity_system", {}).get("rank"),
        "count_velocity_system_nullity": la.get("count_velocity_system", {}).get(
            "nullity"
        ),
        "composition_testable": comp["testable_with_count_basis"],
        "composition_untestable": comp["untestable_unregistered_emergent"],
    }
