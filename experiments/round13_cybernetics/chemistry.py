"""Level-II (effective chemistry) formalization and exact finite checks.

Declared operational definitions:

- **Species vocabulary / reaction network.**  A finite set ``V`` of species IDs
  with a partial relation ``R`` from input multisets to output multisets.  In
  the committed Stage-A Rule-110 data an *experiment* contributes the rule
  ``multiset(incoming_ids) -> multiset(outgoing_ids)`` when its outcome class
  is resolved (not ``unresolved``/``foreign``).
- **Composite formation.**  Products of a reaction are composites; elementary
  species are the declared seed species (``origin == "seed"`` in the committed
  registry).
- **Generative grammar vs species count.**  Grammar size
  ``g = |elementary| + |distinct productive reaction rules|``; species count
  ``s = |V|``.  The two are separate coordinates; a constant finite grammar can
  generate unboundedly many species (concatenation schema below).
- **Catalytic / templated production.**  A reaction is *catalytic in* species
  ``a`` if ``a`` occurs in the input multiset and also in the output multiset
  (template retained); it is *autocatalytic* in ``a`` if the output multiplicity
  strictly exceeds the input multiplicity; it is *catalytic synthesis* if a
  retained input species coexists with an output species not present in the
  input multiset.
- **Self-sustaining core (autocatalytic organization).**  A subset ``S subset V``
  is self-sustaining iff every ``x in S`` is emitted by some resolved rule all
  of whose reactant species lie in ``S``.  The greatest such subset is computed
  exactly by iterative pruning from ``V``.
- **Coarse template-modification observable.**  On a declared coarse species
  signature class ``(kind, charge, q, e)``, a reaction is recorded as a
  template-class transition if some input species ``a`` and some distinct
  output species ``b`` share the class.  This is a declared observable
  equivalence, not an identity of physical objects.
- **Bounded fixed point vs global closure.**  A deterministic orbit that
  reaches ``P_n == P_{n+1}`` under an *untruncated* operator is a fixed point
  and hence the exact closure; a fixed point of a width-truncated operator is
  not (explicit witness below).

All arithmetic is exact integer / Boolean / finite-set computation.
"""

from __future__ import annotations

from collections import Counter
from itertools import product
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple


# ---------------------------------------------------------------------------
# Abstract closure operator demos
# ---------------------------------------------------------------------------


def grammar_size(elementary: Iterable[str], productive_rules: Iterable) -> int:
    return len(set(elementary)) + len({r for r in productive_rules})


def synchronous_closure(
    rules: Dict[Tuple[str, str], Tuple[Tuple[str, ...], ...]],
    p0: Iterable[str],
    max_rounds: int = 20,
    width_cap: Optional[int] = None,
    width_of=None,
) -> Dict[str, object]:
    """Deterministic synchronous closure ``P_{n+1} = P_n U Products(P_n,P_n)``.

    ``rules`` maps ordered pairs ``(a,b)`` to a tuple of outcome multisets.
    ``width_cap`` (optional) truncates candidate products with declared measure
    ``width_of``.  Reaching ``P_n == P_{n+1}`` certifies a fixed point of the
    (truncated or untruncated) operator actually iterated.
    """
    P = set(p0)
    rounds: List[Dict[str, object]] = []
    truncated_flag = False
    for r in range(max_rounds):
        new: Set[str] = set()
        for a in sorted(P):
            for b in sorted(P):
                outs = rules.get((a, b), ())
                for multiset in outs:
                    for x in multiset:
                        if x in P or x in new:
                            continue
                        if width_cap is not None and width_of is not None:
                            if width_of(x) > width_cap:
                                truncated_flag = True
                                continue
                        new.add(x)
        P_next = P | new
        rounds.append(
            {
                "round": r + 1,
                "P_size": len(P_next),
                "new_species": sorted(new),
                "fixed_point_reached": len(new) == 0,
            }
        )
        if not new:
            strict = sum(1 for row in rounds if row["new_species"])
            return {
                "P": sorted(P_next),
                "P_size": len(P_next),
                "rounds": rounds,
                "stabilized": True,
                "rounds_run": r + 1,
                "strict_rounds": strict,
                "truncated_products_ignored": truncated_flag,
            }
        P = P_next
    strict = sum(1 for row in rounds if row["new_species"])
    return {
        "P": sorted(P),
        "P_size": len(P),
        "rounds": rounds,
        "stabilized": False,
        "rounds_run": max_rounds,
        "strict_rounds": strict,
        "truncated_products_ignored": truncated_flag,
    }


def finite_ground_table_demo() -> Dict[str, object]:
    """Finite ground reaction table -> finite closure (1 round, size 3)."""
    rules = {
        ("a", "b"): (("c",),),
        ("c", "a"): (("c",),),
        ("a", "a"): (("b",),),
    }
    out = synchronous_closure(rules, {"a", "b"}, max_rounds=10)
    return {
        "elementary": ["a", "b"],
        "rules": {f"{a}+{b}": [list(m) for m in outs] for (a, b), outs in rules.items()},
        "closure": out,
        "grammar_size": grammar_size(["a", "b"], rules.keys()),
        "closed": out["stabilized"] and out["rounds"][-1]["new_species"] == [],
        "stabilized_in_one_round": out["strict_rounds"] == 1,
    }


def concatenation_schema_demo(max_rounds: int = 6) -> Dict[str, object]:
    """Constant-size finite schema with exponentially growing species count.

    Unary words are represented by their positive integer length; the schema
    ``(x, y) -> x + y`` has grammar size 2 (one elementary species ``1`` plus
    one schema rule) while round ``n`` has ``2**n`` species and max width
    ``2**n``.  A width-2 truncation reaches a truncated fixed point that is not
    globally closed.
    """
    P: Set[int] = {1}
    rounds: List[Dict[str, object]] = [
        {
            "round": 0,
            "species_count": len(P),
            "max_width": max(P),
            "new_species_count": 0,
            "predicted_count_2_pow_n": 1,
            "predicted_max_width_2_pow_n": 1,
            "matches_2_pow_n": len(P) == 1 and max(P) == 1,
        }
    ]
    for r in range(1, max_rounds + 1):
        new = {a + b for a in P for b in P if (a + b) not in P}
        P = P | new
        rounds.append(
            {
                "round": r,
                "species_count": len(P),
                "max_width": max(P),
                "new_species_count": len(new),
                "predicted_count_2_pow_n": 1 << r,
                "predicted_max_width_2_pow_n": 1 << r,
                "matches_2_pow_n": len(P) == (1 << r) and max(P) == (1 << r),
            }
        )
    # Width-2 truncation versus untruncated next round
    P_trunc: Set[int] = {1}
    trunc_rounds = []
    for r in range(3):
        cand = {a + b for a in P_trunc for b in P_trunc}
        kept = {c for c in cand if c <= 2}
        ignored = sorted(cand - kept)
        new = kept - P_trunc
        P_trunc = P_trunc | new
        trunc_rounds.append(
            {
                "round": r,
                "P_truncated": sorted(P_trunc),
                "new": sorted(new),
                "ignored_by_width_cap": ignored,
            }
        )
    return {
        "grammar_description": "(x,y) -> x+y on unary lengths; elementary {1}",
        "grammar_size": 2,
        "max_rounds": max_rounds,
        "rounds": rounds,
        "constant_grammar_growing_species": all(
            row["matches_2_pow_n"] for row in rounds
        )
        and rounds[-1]["species_count"] > 1,
        "truncated_width_2_fixed_point": trunc_rounds[2]["P_truncated"]
        == trunc_rounds[1]["P_truncated"],
        "truncated_ignored_next_round": trunc_rounds[2]["ignored_by_width_cap"],
        "truncated_fixed_point_not_global": trunc_rounds[2]["P_truncated"]
        == [1, 2]
        and 3 in trunc_rounds[2]["ignored_by_width_cap"]
        and 4 in trunc_rounds[2]["ignored_by_width_cap"],
    }


def finite_closure_exhaustive_check(n: int = 2) -> Dict[str, object]:
    """All total single-valued grammars on ``n`` species, all starts.

    Confirms ``P_k = P_{k+1}`` for some ``k <= n - |P_0|`` and that the fixed
    point is the least fixed point above ``P_0``.
    """
    species = list(range(n))
    pairs = [(a, b) for a in species for b in species]
    grammars = list(product(species, repeat=len(pairs)))
    orbits = 0
    failures = 0
    max_rounds_by_start_size: Dict[int, int] = {}
    for values in grammars:
        rules = {pair: (v,) for pair, v in zip(pairs, values)}
        for mask in range(1 << n):
            p0 = {species[i] for i in range(n) if (mask >> i) & 1}
            P = set(p0)
            steps = 0
            while True:
                new = {rules[(a, b)][0] for a in P for b in P} - P
                if not new:
                    break
                P = P | new
                steps += 1
                if steps > n:
                    break
            # least fixed point check: least set Q >= P0 closed under rules
            Q = set(p0)
            while True:
                add = {rules[(a, b)][0] for a in Q for b in Q} - Q
                if not add:
                    break
                Q = Q | add
            orbits += 1
            if P != Q or steps > n - len(p0):
                failures += 1
            max_rounds_by_start_size[len(p0)] = max(
                max_rounds_by_start_size.get(len(p0), 0), steps
            )
    return {
        "n": n,
        "grammars_enumerated": len(grammars),
        "starts_per_grammar": 1 << n,
        "orbits_checked": orbits,
        "failures": failures,
        "max_rounds_by_start_size": {
            str(k): v for k, v in sorted(max_rounds_by_start_size.items())
        },
        "holds": failures == 0,
    }


def chain_grammar_tightness(n: int) -> Dict[str, object]:
    """Chain grammar attaining the ``n - |P_0|`` strict-round bound."""
    species = [f"s{i}" for i in range(n)]
    rules = {(species[i], species[i]): ((species[i + 1],),) for i in range(n - 1)}
    out = synchronous_closure(rules, {species[0]}, max_rounds=n + 2)
    return {
        "n": n,
        "rounds": out["rounds"],
        "rounds_run": out["rounds_run"],
        "strict_rounds": out["strict_rounds"],
        "bound_n_minus_1": n - 1,
        "tight": out["stabilized"] and out["strict_rounds"] == n - 1,
    }


# ---------------------------------------------------------------------------
# Reaction network analysis on committed Stage-A experiment records
# ---------------------------------------------------------------------------


def _multiset_key(ids: Sequence[str]) -> Tuple[str, ...]:
    return tuple(sorted(ids))


def analyze_reaction_network(
    experiments: Sequence[Dict], species: Sequence[Dict], modulus: int = 14
) -> Dict[str, object]:
    """Exact reaction-network statistics on committed experiment records."""
    species_by_id = {s["species_id"]: s for s in species}
    outcome_counts = Counter(e["outcome_class"] for e in experiments)
    resolved = [
        e for e in experiments if e["outcome_class"] not in ("unresolved", "foreign")
    ]
    unresolved_or_foreign = [
        e for e in experiments if e["outcome_class"] in ("unresolved", "foreign")
    ]

    # Distinct multiset reaction rules
    rules = sorted(
        {
            (_multiset_key(e["incoming_ids"]), _multiset_key(e["outgoing_ids"]))
            for e in resolved
        }
    )
    incoming_to_outcomes: Dict[Tuple[str, ...], Set[Tuple[str, ...]]] = {}
    for inc, out in rules:
        incoming_to_outcomes.setdefault(inc, set()).add(out)
    ambiguous_inputs = {
        k: sorted(v) for k, v in incoming_to_outcomes.items() if len(v) > 1
    }

    catalytic_reactions = []
    autocatalytic_reactions = []
    catalytic_synthesis = []
    template_class_transitions = []
    for e in sorted(resolved, key=lambda row: row["experiment_id"]):
        inc = Counter(e["incoming_ids"])
        out = Counter(e["outgoing_ids"])
        retained = sorted(s for s in inc if out[s] > 0)
        if retained:
            catalytic_reactions.append(e["experiment_id"])
            autoc = sorted(s for s in retained if out[s] > inc[s])
            if autoc:
                autocatalytic_reactions.append(
                    {
                        "experiment_id": e["experiment_id"],
                        "species_multiplied": autoc,
                        "incoming_counts": dict(sorted(inc.items())),
                        "outgoing_counts": dict(sorted(out.items())),
                    }
                )
            new_products = sorted(s for s in out if s not in inc)
            if new_products:
                catalytic_synthesis.append(
                    {
                        "experiment_id": e["experiment_id"],
                        "retained": retained,
                        "new_products": new_products,
                        "outcome_class": e["outcome_class"],
                    }
                )
        # coarse template-class transition
        for a in sorted(inc):
            sa = species_by_id[a]
            for b in sorted(out):
                if b == a:
                    continue
                sb = species_by_id[b]
                if (
                    sa["kind"],
                    sa["charge"],
                    sa["q"],
                    sa["e"],
                ) == (
                    sb["kind"],
                    sb["charge"],
                    sb["q"],
                    sb["e"],
                ):
                    template_class_transitions.append(
                        {"experiment_id": e["experiment_id"], "from": a, "to": b}
                    )
                    break
            else:
                continue
            break

    # Charge balance (resolved rows only; unresolved rows are reported separately)
    resolved_charge_checks = 0
    resolved_charge_failures = 0
    unresolved_charge_failures = 0
    for e in experiments:
        inc_sum = e.get("incoming_charge_sum")
        out_sum = e.get("outgoing_charge_sum")
        if inc_sum is None or out_sum is None:
            continue
        ok = (inc_sum - out_sum) % modulus == 0
        if e["outcome_class"] in ("unresolved", "foreign"):
            if not ok:
                unresolved_charge_failures += 1
        else:
            resolved_charge_checks += 1
            if not ok:
                resolved_charge_failures += 1

    # Greatest self-sustaining core via exact iterative pruning
    S: Set[str] = set(species_by_id)
    pruning_iterations = 0
    pruning_log = []
    while True:
        pruning_iterations += 1
        removed = []
        for x in sorted(S):
            produced = any(
                x in out and all(r in S for r in inc) for inc, out in rules
            )
            if not produced:
                removed.append(x)
        if not removed:
            break
        S -= set(removed)
        pruning_log.append({"iteration": pruning_iterations, "removed": len(removed)})
    core_product_leaks = [
        {"incoming": list(inc), "outgoing": list(out)}
        for inc, out in rules
        if all(r in S for r in inc) and not all(o in S for o in out)
    ]
    core_rules = [
        (inc, out)
        for inc, out in rules
        if all(r in S for r in inc) and all(o in S for o in out)
    ]
    elementary_ids = {
        s["species_id"] for s in species if s.get("origin") == "seed"
    }
    produced_ids = {o for _, out in rules for o in out}
    elementary_never_produced = sorted(elementary_ids - produced_ids)
    kind_counts = Counter(species_by_id[x]["kind"] for x in S)

    return {
        "total_experiments": len(experiments),
        "resolved_experiments": len(resolved),
        "unresolved_or_foreign_experiments": len(unresolved_or_foreign),
        "outcome_class_counts": dict(sorted(outcome_counts.items())),
        "distinct_multiset_rules": len(rules),
        "distinct_incoming_multisets": len(incoming_to_outcomes),
        "ambiguous_incoming_multisets_count": len(ambiguous_inputs),
        "ambiguous_incoming_multisets": [
            {"incoming": list(k), "outcome_count": len(v)}
            for k, v in list(ambiguous_inputs.items())[:5]
        ],
        "species_count": len(species_by_id),
        "elementary_species_count": len(elementary_ids),
        "composite_species_count": len(species_by_id) - len(elementary_ids),
        "catalytic_reaction_count": len(catalytic_reactions),
        "catalytic_reaction_witnesses": catalytic_reactions[:5],
        "autocatalytic_reaction_count": len(autocatalytic_reactions),
        "autocatalytic_reactions": autocatalytic_reactions,
        "catalytic_synthesis_count": len(catalytic_synthesis),
        "catalytic_synthesis_witnesses": catalytic_synthesis[:5],
        "coarse_template_class_transition_count": len(template_class_transitions),
        "coarse_template_class_transition_witnesses": template_class_transitions[:5],
        "charge_modulus": modulus,
        "resolved_charge_checks": resolved_charge_checks,
        "resolved_charge_failures": resolved_charge_failures,
        "unresolved_or_foreign_charge_failures": unresolved_charge_failures,
        "self_sustaining_core_size": len(S),
        "self_sustaining_core_species": sorted(S),
        "self_sustaining_core_kind_counts": dict(sorted(kind_counts.items())),
        "self_sustaining_pruning_iterations": pruning_iterations,
        "self_sustaining_pruning_log": pruning_log,
        "self_sustaining_core_rule_count": len(core_rules),
        "self_sustaining_core_product_leaks": len(core_product_leaks),
        "elementary_never_produced": elementary_never_produced,
        "elementary_never_produced_count": len(elementary_never_produced),
    }


# ---------------------------------------------------------------------------
# Panel chemistry classification (linked to committed Stage-A closure data)
# ---------------------------------------------------------------------------

OUR_TO_STAGE_A_LABEL = {
    "vacuum_no_species": "vacuous",
    "ballistic_no_reaction": "ballistic_no_approaching_products_within_caps",
    "weak_partial_fixed_point": "weak_fixed_point_with_unresolved",
    "open_growing_combinatorial": "combinatorial_chemistry_within_caps",
    "strong_finite_closure": "finite_closure",
}


def classify_panel_entry(entry: Dict) -> str:
    """Deterministic Level-II chemistry class from committed observed fields."""
    cls = entry["classification"]
    flags = cls["finite_round_observed_flags"]
    gv = cls["grammar_vs_molecule_count"]
    elementary = gv["elementary_species_count"]
    rules = gv["distinct_productive_reaction_rules"]
    if elementary == 0:
        return "vacuum_no_species"
    if rules == 0:
        return "ballistic_no_reaction"
    if flags.get("weak_fixed_point"):
        return "weak_partial_fixed_point"
    if flags.get("growing_species_repeated_rounds") or flags.get(
        "product_cap_truncated_final_round"
    ):
        return "open_growing_combinatorial"
    if flags.get("finite_closure_strong"):
        return "strong_finite_closure"
    return "unclassified"


def classify_panel(panel_entries: Sequence[Dict]) -> Dict[str, object]:
    table = []
    agreement = 0
    class_counts: Counter = Counter()
    for entry in sorted(panel_entries, key=lambda e: e["rule"]):
        cls = entry["classification"]
        gv = cls["grammar_vs_molecule_count"]
        flags = cls["finite_round_observed_flags"]
        our_class = classify_panel_entry(entry)
        stage_a_class = cls["primary_class_finite_round_observed"]
        mapped_label = OUR_TO_STAGE_A_LABEL.get(our_class)
        agrees = mapped_label == stage_a_class
        agreement += 1 if agrees else 0
        class_counts[our_class] += 1
        rounds = entry.get("rounds", [])
        round_new = [r.get("new_species_count", 0) for r in rounds]
        final_round = rounds[-1] if rounds else None
        final_outcomes = (
            final_round.get("outcome_class_counts", {}) if final_round else {}
        )
        final_runs = sum(final_outcomes.values()) if final_outcomes else 0
        unresolved_final = final_outcomes.get("unresolved", 0)
        grammar_size = gv["generating_grammar_size"]
        species_total = gv["species_total"]
        table.append(
            {
                "rule": entry["rule"],
                "role": entry["role"],
                "our_class": our_class,
                "stage_a_class": stage_a_class,
                "mapped_stage_a_label": mapped_label,
                "agrees_with_stage_a": agrees,
                "elementary_species": gv["elementary_species_count"],
                "composite_species": gv["composite_species_count"],
                "species_total": species_total,
                "distinct_productive_reaction_rules": gv[
                    "distinct_productive_reaction_rules"
                ],
                "generating_grammar_size": grammar_size,
                "grammar_to_species_ratio": (
                    f"{grammar_size}/{species_total}" if species_total else None
                ),
                "round_count": len(rounds),
                "round_new_species_counts": round_new,
                "round_cap_truncated": [bool(r.get("cap_truncated")) for r in rounds],
                "final_round_unresolved_fraction": (
                    f"{unresolved_final}/{final_runs}" if final_runs else None
                ),
                "closure_status_stage_a": cls["closure_status"],
                "flags": {
                    k: bool(flags[k])
                    for k in sorted(flags)
                    if k
                    in (
                        "finite_closure_strong",
                        "weak_fixed_point",
                        "growing_species_repeated_rounds",
                        "no_approaching_products",
                        "breakdown_present_final_round",
                        "self_constructing_witness_found",
                        "product_cap_truncated_final_round",
                        "species_cap_reached",
                    )
                },
            }
        )
    return {
        "classification_criteria": {
            "vacuum_no_species": "elementary_species_count == 0",
            "ballistic_no_reaction": "elementary > 0 and distinct_productive_reaction_rules == 0",
            "weak_partial_fixed_point": "productive rules > 0 and Stage-A weak_fixed_point flag",
            "open_growing_combinatorial": (
                "productive rules > 0 and growing_species_repeated_rounds or "
                "product_cap_truncated_final_round flag"
            ),
            "strong_finite_closure": "productive rules > 0 and finite_closure_strong flag",
        },
        "mapping_to_stage_a_labels": OUR_TO_STAGE_A_LABEL,
        "table": table,
        "class_counts": dict(sorted(class_counts.items())),
        "agreement_count": agreement,
        "entry_count": len(table),
        "all_agree": agreement == len(table),
        "scope_note": (
            "All counts are exact observations inside the committed Stage-A caps "
            "(Rule-110 primary rounds 266/591/900; panel caps as recorded in the "
            "Stage-A results JSON); they are not asymptotic claims."
        ),
    }
