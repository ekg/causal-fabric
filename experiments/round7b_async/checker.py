"""Bounded exact checks and certificate builder for Round 7B lane 1.

Every check is finite and deterministic.  All assertions in this module are
exact (integers, booleans, finite sets/relations); no floating point is used.
"""

from __future__ import annotations

import itertools
from typing import Any, Hashable, Iterable, Sequence

from . import aia, core, protocols as pr


def ceil_log2(n: int) -> int:
    if n < 1:
        raise ValueError("n >= 1")
    return (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Serialization helpers for small witnesses
# ---------------------------------------------------------------------------

def es_ref(es: core.EventStructure) -> dict[str, Any]:
    return {
        "n": es.n,
        "labels": list(es.labels),
        "lt": [list(p) for p in sorted(es.lt)],
        "conflicts": [list(p) for p in sorted(es.conflicts)],
    }


def partition_ref(part: tuple[tuple[int, ...], ...]) -> list[list[int]]:
    return [list(b) for b in part]


# ---------------------------------------------------------------------------
# Event-structure core
# ---------------------------------------------------------------------------

def check_event_structure_theory() -> dict[str, Any]:
    poset_counts = [len(core.all_strict_partial_orders(n)) for n in range(5)]
    es_counts = [len(core.enumerate_hereditary_event_structures(n)) for n in range(5)]
    total_es = sum(es_counts)

    config_checks = 0
    linear_ext_checks = 0
    firing_matches = 0
    total_configs = 0
    conflict_free_count = 0
    conflict_free_rows = 0
    conflict_rows = 0
    min_maximal_by_conflict: dict[str, int] = {}
    unique_max_conflict_examples: list[dict] = []
    diamond_pair_checks = 0
    diamond_failures = 0
    max_len = 0

    for n in range(5):
        for es in core.enumerate_hereditary_event_structures(n):
            cfgs = core.all_configurations(es)
            fired = core.configs_by_firing(es)
            assert cfgs == fired, ("configuration/reachability mismatch", es)
            firing_matches += 1
            total_configs += len(cfgs)
            ft = core.firing_traces(es)
            for X in cfgs:
                config_checks += 1
                le = set(core.linear_extensions(es, X))
                assert le == ft[X], ("linear extension mismatch", es, X)
                linear_ext_checks += 1
                max_len = max(max_len, len(X))
            maxs = core.maximal_configurations(es, cfgs)
            if es.conflicts:
                conflict_rows += 1
                min_maximal_by_conflict["conflict"] = min(
                    min_maximal_by_conflict.get("conflict", 10**9), len(maxs)
                )
                if len(maxs) == 1 and len(unique_max_conflict_examples) < 3:
                    unique_max_conflict_examples.append(
                        {"es": es_ref(es), "maximal": [sorted(x) for x in maxs]}
                    )
            else:
                conflict_free_count += 1
                conflict_free_rows += 1
                assert maxs == (frozenset(range(n)),), ("conflict-free max not E", es)
                # local diamond on enabled pairs at every configuration
                for X in cfgs:
                    en = core.enabled_events(es, X)
                    for a, b in itertools.combinations(en, 2):
                        diamond_pair_checks += 1
                        if not (
                            a in core.enabled_events(es, X | {b})
                            and b in core.enabled_events(es, X | {a})
                            and X | {a, b} in cfgs
                        ):
                            diamond_failures += 1
    return {
        "poset_counts_n0_to_n4": poset_counts,
        "hereditary_es_counts_n0_to_n4": es_counts,
        "total_es_enumerated": total_es,
        "conflict_free_es_count": conflict_free_count,
        "conflict_es_count": conflict_rows,
        "firing_matches_scan_checks": firing_matches,
        "config_checks": config_checks,
        "linear_extension_checks": linear_ext_checks,
        "total_configurations_enumerated": total_configs,
        "max_execution_length_seen": max_len,
        "diamond_pair_checks_conflict_free": diamond_pair_checks,
        "diamond_failures": diamond_failures,
        "conflict_min_maximal_configurations": min_maximal_by_conflict.get("conflict", 0),
        "conflict_unique_maximal_examples": unique_max_conflict_examples,
        "conflict_all_have_at_least_two_maximal": len(unique_max_conflict_examples) == 0,
    }


# ---------------------------------------------------------------------------
# Quotient by event identification (feedback wiring / composition)
# ---------------------------------------------------------------------------

def check_quotient_identification() -> dict[str, Any]:
    status_counts: dict[str, int] = {}
    min_n_by_status: dict[str, int] = {}
    examples: dict[str, dict[str, Any]] = {}
    config_bijection_checks = 0
    config_bijection_failures = 0
    cycle_internal = 0
    cycle_multi = 0
    cycle_multi_min_n = None
    cycle_multi_by_n: dict[str, int] = {}
    acyclic_cases_with_self_conflict = 0
    total_cases = 0

    for n in range(5):
        ess = core.enumerate_hereditary_event_structures(n)
        parts = core.set_partitions(n)
        for es in ess:
            for part in parts:
                total_cases += 1
                pairs = core.partition_pairs(part)
                q = core.quotient_identify(es, pairs)
                status_counts[q.status] = status_counts.get(q.status, 0) + 1
                min_n_by_status[q.status] = min(min_n_by_status.get(q.status, 99), n)
                if q.status not in examples:
                    examples[q.status] = {
                        "n": n,
                        "es": es_ref(es),
                        "partition": partition_ref(part),
                        "classes": [list(c) for c in q.classes],
                        "cycle_witness": list(q.cycle_witness) if q.cycle_witness else None,
                        "self_conflict_classes": list(q.self_conflict_classes),
                        "inherited_self_conflict_classes": list(q.inherited_self_conflict_classes),
                    }
                if q.es is not None:
                    config_bijection_checks += 1
                    ok, _ = core.saturated_config_check(es, q.classes, q.es)
                    if not ok:
                        config_bijection_failures += 1
                    if q.self_conflict_classes:
                        acyclic_cases_with_self_conflict += 1
                else:
                    # classify causal cycle type: internal comparable vs multi-class
                    internal = any(
                        i != j and (i, j) in es.lt
                        for block in part
                        for i in block
                        for j in block
                    )
                    if internal:
                        cycle_internal += 1
                    else:
                        cycle_multi += 1
                        cycle_multi_by_n[str(n)] = cycle_multi_by_n.get(str(n), 0) + 1
                        if cycle_multi_min_n is None or n < cycle_multi_min_n:
                            cycle_multi_min_n = n
    return {
        "total_es_times_partition_cases": total_cases,
        "status_counts": status_counts,
        "min_n_by_status": min_n_by_status,
        "examples": examples,
        "config_bijection_checks": config_bijection_checks,
        "config_bijection_failures": config_bijection_failures,
        "causal_cycle_internal_comparable_cases": cycle_internal,
        "causal_cycle_multi_class_cases": cycle_multi,
        "causal_cycle_multi_class_min_n": cycle_multi_min_n,
        "causal_cycle_multi_class_by_n": cycle_multi_by_n,
        "acyclic_cases_with_projected_self_conflict": acyclic_cases_with_self_conflict,
    }


# ---------------------------------------------------------------------------
# Parallel composition of event structures
# ---------------------------------------------------------------------------

SMALL_ALPHABET = ("!p", "?p", "!q", "?q")


def small_es_catalogue() -> list[core.EventStructure]:
    cat: list[core.EventStructure] = [core.make_es(0, labels=())]
    for lab in SMALL_ALPHABET:
        cat.append(core.make_es(1, labels=(lab,)))
    for lt in core.all_strict_partial_orders(2):
        for labs in itertools.product(SMALL_ALPHABET, repeat=2):
            cat.append(core.make_es(2, lt, labels=labs, inherit_conflicts=False))
    return cat


def _compatible_pair_configs(
    es1: core.EventStructure,
    es2: core.EventStructure,
    matching: Sequence[tuple[int, int]],
    qes: core.EventStructure,
    classes: tuple[tuple[int, ...], ...],
) -> bool:
    class_of = {}
    for ci, members in enumerate(classes):
        for old in members:
            class_of[old] = ci
    n1 = es1.n
    cfgs1 = core.all_configurations(es1)
    cfgs2 = core.all_configurations(es2)
    sat = set()
    for X1 in cfgs1:
        for X2 in cfgs2:
            if all((i in X1) == (j in X2) for i, j in matching):
                s = frozenset(
                    [class_of[i] for i in X1] + [class_of[n1 + j] for j in X2]
                )
                sat.add(s)
    return sat == set(core.all_configurations(qes))


def check_composition_theory() -> dict[str, Any]:
    cat = small_es_catalogue()
    status_counts: dict[str, int] = {}
    matching_cases = 0
    config_failures = 0
    compatible_failures = 0
    min_cycle_total = None
    min_cycle_example = None
    cycle_by_total: dict[str, int] = {}

    for es1 in cat:
        for es2 in cat:
            cand = core.complementary_pairs(es1, es2)
            for M in core.all_matchings_from_pairs(cand):
                matching_cases += 1
                res = core.compose_es(es1, es2, M)
                q = res.quotient
                status_counts[q.status] = status_counts.get(q.status, 0) + 1
                if q.es is not None:
                    if not res.config_bijection:
                        config_failures += 1
                    if not _compatible_pair_configs(es1, es2, M, q.es, q.classes):
                        compatible_failures += 1
                else:
                    tot = es1.n + es2.n
                    cycle_by_total[str(tot)] = cycle_by_total.get(str(tot), 0) + 1
                    if min_cycle_total is None or tot < min_cycle_total:
                        min_cycle_total = tot
                        min_cycle_example = {
                            "total_events": tot,
                            "es1": es_ref(es1),
                            "es2": es_ref(es2),
                            "matching": [list(p) for p in M],
                            "cycle_witness": list(q.cycle_witness) if q.cycle_witness else None,
                        }

    # Commutativity on the same catalogue.
    comm_cases = 0
    comm_failures = 0
    for es1 in cat:
        for es2 in cat:
            cand = core.complementary_pairs(es1, es2)
            for M in core.all_matchings_from_pairs(cand):
                comm_cases += 1
                r12 = core.compose_es(es1, es2, M)
                r21 = core.compose_es(es2, es1, tuple((b, a) for a, b in M))
                if r12.quotient.status != r21.quotient.status:
                    comm_failures += 1
                elif r12.quotient.status != "causal_cycle":
                    if core.canonical_es_key(r12.quotient.es) != core.canonical_es_key(
                        r21.quotient.es
                    ):
                        comm_failures += 1

    # Associativity: exhaustive single-event triples over {!p,?p,!q,?q,tau}.
    assoc_alpha = ("!p", "?p", "!q", "?q", "tau")
    one_event = [core.make_es(1, labels=(lab,)) for lab in assoc_alpha]
    assoc_cases = 0
    assoc_failures = 0

    def matching_options(labels: Sequence[str]) -> list[tuple[tuple[int, int], ...]]:
        cand = []
        for i in range(3):
            for j in range(i + 1, 3):
                if core.complementary_labels(labels[i], labels[j]):
                    cand.append((i, j))
        out: list[tuple[tuple[int, int], ...]] = []

        def rec(idx: int, used: set[int], chosen: list[tuple[int, int]]) -> None:
            if idx == len(cand):
                out.append(tuple(chosen))
                return
            rec(idx + 1, used, chosen)
            a, b = cand[idx]
            if a not in used and b not in used:
                chosen.append((a, b))
                rec(idx + 1, used | {a, b}, chosen)
                chosen.pop()

        rec(0, set(), [])
        return out

    for labels in itertools.product(assoc_alpha, repeat=3):
        ess = [core.make_es(1, labels=(lab,)) for lab in labels]
        union_all = core.disjoint_union(core.disjoint_union(ess[0], ess[1]), ess[2])
        for M in matching_options(labels):
            assoc_cases += 1
            gp = [(a, b) for a, b in M]  # offsets 0,1,2
            direct = core.quotient_identify(union_all, gp)
            # grouping ((0,1),2)
            ab = core.disjoint_union(ess[0], ess[1])
            pairs_ab = [(a, b) for a, b in M if a < 2 and b < 2]
            q1 = core.quotient_identify(ab, pairs_ab)
            if q1.es is None:
                if direct.status != "causal_cycle":
                    assoc_failures += 1
                continue
            u2 = core.disjoint_union(q1.es, ess[2])
            pairs2 = []
            for a, b in M:
                if a == 2:
                    pairs2.append((q1.es.n, q1.class_of_old[b]))
                elif b == 2:
                    pairs2.append((q1.class_of_old[a], q1.es.n))
            q2 = core.quotient_identify(u2, pairs2)
            # grouping (0,(1,2))
            bc = core.disjoint_union(ess[1], ess[2])
            pairs_bc = [(a - 1, b - 1) for a, b in M if a > 0 and b > 0]
            q1b = core.quotient_identify(bc, pairs_bc)
            if q1b.es is None:
                if direct.status != "causal_cycle":
                    assoc_failures += 1
                continue
            u3 = core.disjoint_union(ess[0], q1b.es)
            nA = ess[0].n
            pairs3 = []
            for a, b in M:
                if a == 0:
                    pairs3.append((0, nA + q1b.class_of_old[b - 1]))
                elif b == 0:
                    pairs3.append((nA + q1b.class_of_old[a - 1], 0))
            q3 = core.quotient_identify(u3, pairs3)
            if direct.status == "causal_cycle":
                if q2.status != "causal_cycle" or q3.status != "causal_cycle":
                    assoc_failures += 1
            else:
                if q2.es is None or q3.es is None:
                    assoc_failures += 1
                else:
                    kd = core.canonical_es_key(direct.es)
                    if kd != core.canonical_es_key(q2.es) or kd != core.canonical_es_key(q3.es):
                        assoc_failures += 1

    # Minimal two-component cycle witness and three-component ring.
    es_a = core.make_es(2, [(0, 1)], labels=("?p", "!q"), inherit_conflicts=False)
    es_b = core.make_es(2, [(0, 1)], labels=("?q", "!p"), inherit_conflicts=False)
    pair_cycle = core.compose_es(es_a, es_b, ((0, 1), (1, 0)))  # !p matches ?p, !q matches ?q

    ring = [
        core.make_es(2, [(0, 1)], labels=("?r", "!p"), inherit_conflicts=False),
        core.make_es(2, [(0, 1)], labels=("?p", "!q"), inherit_conflicts=False),
        core.make_es(2, [(0, 1)], labels=("?q", "!r"), inherit_conflicts=False),
    ]
    # pairwise compositions valid, triple cyclic
    pair_ab = core.compose_es(ring[0], ring[1], ((1, 0),))
    pair_bc = core.compose_es(ring[1], ring[2], ((1, 0),))
    pair_ca = core.compose_es(ring[2], ring[0], ((1, 0),))
    union_ring = core.disjoint_union(core.disjoint_union(ring[0], ring[1]), ring[2])
    ring_direct = core.quotient_identify(union_ring, [(1, 2), (3, 4), (5, 0)])

    return {
        "catalogue_size": len(cat),
        "matching_cases": matching_cases,
        "status_counts": status_counts,
        "config_bijection_failures": config_failures,
        "compatible_pair_failures": compatible_failures,
        "min_causal_cycle_total_events": min_cycle_total,
        "min_causal_cycle_example": min_cycle_example,
        "causal_cycle_by_total_events": cycle_by_total,
        "commutativity_cases": comm_cases,
        "commutativity_failures": comm_failures,
        "associativity_single_event_cases": assoc_cases,
        "associativity_failures": assoc_failures,
        "two_component_cycle_witness": {
            "es1": es_ref(es_a),
            "es2": es_ref(es_b),
            "matching": [[0, 1], [1, 0]],
            "status": pair_cycle.quotient.status,
            "cycle_witness": list(pair_cycle.quotient.cycle_witness)
            if pair_cycle.quotient.cycle_witness
            else None,
        },
        "three_component_ring": {
            "pairwise_statuses": [
                pair_ab.quotient.status,
                pair_bc.quotient.status,
                pair_ca.quotient.status,
            ],
            "total_status": ring_direct.status,
            "cycle_witness": list(ring_direct.cycle_witness)
            if ring_direct.cycle_witness
            else None,
        },
    }


# ---------------------------------------------------------------------------
# LTS composition associativity / commutativity (exclusive binary ports)
# ---------------------------------------------------------------------------

def check_lts_composition() -> dict[str, Any]:
    def mk(name: str, states: tuple[int, ...], ins: tuple[str, ...], outs: tuple[str, ...], trans: list) -> aia.Component:
        return aia.make_component(name, states, 0, ins, outs, trans, accepting=states)

    cat = [
        mk("A", (0,), ("p",), (), [(0, ("?p",), 0, "r")]),
        mk("B", (0,), (), ("p",), [(0, ("!p",), 0, "s")]),
        mk("C", (0,), ("p",), ("q",), [(0, ("?p",), 0, "r"), (0, ("!q",), 0, "s")]),
        mk("D", (0, 1), (), ("p",), [(0, ("!p",), 1, "s"), (1, ("tau",), 0, "t")]),
        mk(
            "E",
            (0, 1),
            (),
            ("p",),
            [(0, ("!p",), 0, "s"), (0, ("tau",), 1, "t"), (1, ("tau",), 0, "u")],
        ),
        mk("F", (0, 1), (), (), [(0, ("tau",), 1, "u"), (1, ("tau",), 0, "v")]),
    ]
    comm_valid = 0
    comm_invalid = 0
    comm_failures = 0
    for a, b in itertools.product(cat, repeat=2):
        if a.name == b.name:
            continue
        try:
            ab = aia.compose(a, b)
            ba = aia.compose(b, a)
        except aia.InterfaceError:
            comm_invalid += 1
            continue
        comm_valid += 1
        if aia.canonical_key(ab) != aia.canonical_key(ba):
            comm_failures += 1

    assoc_valid = 0
    assoc_invalid = 0
    assoc_failures = 0
    for a, b, c in itertools.permutations(cat, 3):
        try:
            ab = aia.compose(a, b)
            abc1 = aia.compose(ab, c)
            bc = aia.compose(b, c)
            abc2 = aia.compose(a, bc)
        except aia.InterfaceError:
            assoc_invalid += 1
            continue
        assoc_valid += 1
        if aia.canonical_key(abc1) != aia.canonical_key(abc2):
            assoc_failures += 1

    # Shared port used by three components: all binary groupings must be rejected.
    A = mk("SA", (0,), ("p",), (), [(0, ("?p",), 0, "r")])
    B = mk("SB", (0,), (), ("p",), [(0, ("!p",), 0, "s")])
    C = mk("SC", (0,), ("p",), (), [(0, ("?p",), 0, "r")])
    triple_rejected = 0
    for grouping in ("ab_c", "a_bc"):
        try:
            if grouping == "ab_c":
                aia.compose(aia.compose(A, B), C)
            else:
                aia.compose(A, aia.compose(B, C))
        except aia.InterfaceError:
            triple_rejected += 1

    return {
        "catalogue_size": len(cat),
        "commutativity_valid_pairs": comm_valid,
        "commutativity_rejected_pairs": comm_invalid,
        "commutativity_failures": comm_failures,
        "associativity_valid_triples": assoc_valid,
        "associativity_rejected_triples": assoc_invalid,
        "associativity_failures": assoc_failures,
        "three_user_port_groupings_rejected": triple_rejected,
        "three_user_port_total_groupings": 2,
    }


# ---------------------------------------------------------------------------
# Backpressure buffers and partial-order bridge
# ---------------------------------------------------------------------------

def _buffer_projection_named(net: aia.Component, state: Any) -> dict[str, Any]:
    return {leaf.name: lstate for leaf, lstate in aia.leaf_states(net, state)}


def check_buffer_protocols() -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    invariant_failures = 0
    trace_failures = 0
    trace_instances = 0
    deadlock_states_total = 0

    for n in range(1, 5):
        for k in range(0, 4):
            net = pr.buffer_network(n, k)
            assert aia.is_closed(net)
            states = aia.reachable_states(net)
            statuses = [aia.state_status(net, s) for s in states]
            kinds = sorted({st["kind"] for st in statuses})
            accepting_reachable = [s for s in states if s in net.accepting]
            deadlocks = [s for s in states if st_kind(net, s) == "deadlock"]
            deadlock_states_total += len(deadlocks)
            max_occ = None
            inv_ok = True
            terminal_ok = False
            if k >= 1:
                for s in states:
                    proj = _buffer_projection_named(net, s)
                    pval = next(v for nm, v in proj.items() if nm.startswith("P"))
                    cval = next(v for nm, v in proj.items() if nm.startswith("C"))
                    bval = next(v for nm, v in proj.items() if nm.startswith("B"))
                    if bval != pval - cval or not (0 <= bval <= k):
                        inv_ok = False
                    max_occ = bval if max_occ is None else max(max_occ, bval)
                assert max_occ == min(n, k), (n, k, max_occ)
                term_proj = _buffer_projection_named(net, accepting_reachable[0])
                pterm = next(v for nm, v in term_proj.items() if nm.startswith("P"))
                cterm = next(v for nm, v in term_proj.items() if nm.startswith("C"))
                bterm = next(v for nm, v in term_proj.items() if nm.startswith("B"))
                terminal_ok = pterm == n and cterm == n and bterm == 0
            else:
                inv_ok = True
                terminal_ok = len(accepting_reachable) == 1
            if not inv_ok or len(accepting_reachable) != 1:
                invariant_failures += 1
            if not terminal_ok:
                invariant_failures += 1

            traces = aia.trace_language(net, observe_ports={"put", "get"})
            if k >= 1:
                es = pr.buffer_poset(n, k)
                es_traces = {
                    tuple((x,) for x in t) for t in core.trace_language(es)
                }
                trace_instances += 1
                if traces != es_traces:
                    trace_failures += 1
                es_linear_extensions = len(core.linear_extensions(es, frozenset(range(es.n))))
            else:
                # direct rendezvous: chain of n put events
                chain = pr.handshake_chain_events(("put",), n)
                es_traces = {
                    tuple((x,) for x in t) for t in core.trace_language(chain)
                }
                trace_instances += 1
                if traces != es_traces:
                    trace_failures += 1
                es_linear_extensions = 1
            rows.append(
                {
                    "N": n,
                    "capacity": k,
                    "reachable_states": len(states),
                    "accepting_reachable_states": len(accepting_reachable),
                    "state_kinds": kinds,
                    "deadlock_states": len(deadlocks),
                    "occupancy_invariant_ok": inv_ok,
                    "max_occupancy": max_occ,
                    "terminal_state_ok": terminal_ok,
                    "trace_language_matches_poset": traces == es_traces,
                    "trace_count": len(traces),
                    "poset_linear_extensions_maximal": es_linear_extensions,
                }
            )

    # Capacity separation: can "done" precede "env"?
    separation_rows = []
    for n, k in ((1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2)):
        net = pr.capacity_separation_network(n, k)
        traces = aia.trace_language(net, observe_ports={"env", "done"})
        done_first = any(t and t[0] == ("done",) for t in traces)
        separation_rows.append(
            {
                "N": n,
                "capacity": k,
                "done_before_env_reachable": done_first,
                "trace_count": len(traces),
                "trace_set": [list(t) for t in sorted(traces, key=repr)],
            }
        )
    sep = {(r["N"], r["capacity"]): r for r in separation_rows}
    separation_checks = {
        "n1_cap0_forbids_done_first": sep[(1, 0)]["done_before_env_reachable"] is False,
        "n1_cap1_allows_done_first": sep[(1, 1)]["done_before_env_reachable"] is True,
        "n1_cap1_equals_cap2": sep[(1, 1)]["trace_set"] == sep[(1, 2)]["trace_set"],
        "n2_cap0_equals_cap1": sep[(2, 0)]["trace_set"] == sep[(2, 1)]["trace_set"],
        "n2_cap1_forbids_done_first": sep[(2, 1)]["done_before_env_reachable"] is False,
        "n2_cap2_allows_done_first": sep[(2, 2)]["done_before_env_reachable"] is True,
    }

    return {
        "buffer_rows": rows,
        "invariant_failures": invariant_failures,
        "trace_equality_failures": trace_failures,
        "trace_equality_instances": trace_instances,
        "deadlock_states_total": deadlock_states_total,
        "capacity_separation_rows": separation_rows,
        "capacity_separation_checks": separation_checks,
        "capacity_separation_all_ok": all(separation_checks.values()),
    }


def st_kind(net: aia.Component, state: Any) -> str:
    return aia.state_status(net, state)["kind"]


# ---------------------------------------------------------------------------
# Handshakes: 2-phase vs 4-phase
# ---------------------------------------------------------------------------

def _alternating_trace_prefixes(events: Sequence[str], max_len: int) -> set[tuple[tuple[str, ...], ...]]:
    out: set[tuple[tuple[str, ...], ...]] = {()}
    seq: list[tuple[str, ...]] = []
    for i in range(max_len):
        seq.append((events[i % len(events)],))
        out.add(tuple(seq))
    return out


def _residual_state_signatures(comp: aia.Component, depth: int = 5) -> int:
    """Number of distinct bounded residual languages of states (deterministic sender)."""
    def lang(state: Any, d: int) -> frozenset[tuple[tuple[str, ...], ...]]:
        if d == 0:
            return frozenset({()})
        trs = [tr for tr in comp.transitions if tr.src == state]
        if not trs:
            return frozenset({()})
        assert len(trs) == 1, ("expected deterministic sender", state, trs)
        tr = trs[0]
        act = tuple(sorted(tr.ops))
        rest = lang(tr.dst, d - 1)
        return frozenset({()} | {((act,) + tail) for tail in rest})

    sigs = {s: lang(s, depth) for s in comp.states}
    return len(set(sigs.values()))


def check_handshake_protocols() -> dict[str, Any]:
    result: dict[str, Any] = {}
    for label, net, sender, events, L in (
        ("phase2_toggle", pr.phase2_network(), pr.phase2_sender(), ("req", "ack"), 6),
        (
            "phase4_level",
            pr.phase4_network(),
            pr.phase4_sender(),
            ("req_up", "ack_up", "req_down", "ack_down"),
            6,
        ),
    ):
        assert aia.is_closed(net)
        states = aia.reachable_states(net)
        enabled_counts = [len(aia.closed_enabled_transitions(net, s)) for s in states]
        statuses = sorted({st_kind(net, s) for s in states})
        _, cycles = aia.simple_cycle_reports(net)
        cycle_details = [
            {
                "cycle_length": len(c.cycle_states),
                "sync_event_count": len(c.cycle_events),
                "weak_fair": c.weak_fair,
                "strong_fair": c.strong_fair,
                "fired_event_keys": [sorted(e, key=repr) for e in c.cycle_events],
            }
            for c in cycles
        ]
        fs = aia.fairness_summary(net)
        traces = aia.trace_language(net, observe_ports=set(events), max_len=L)
        expected = _alternating_trace_prefixes(events, L)
        leaf_sizes = [len(leaf.states) for leaf in net.leaves()]
        result[label] = {
            "reachable_product_states": len(states),
            "leaf_declared_states": leaf_sizes,
            "leaf_state_bits": [ceil_log2(x) for x in leaf_sizes],
            "enabled_transition_counts": sorted(set(enabled_counts)),
            "state_kinds": statuses,
            "simple_cycle_count": len(cycles),
            "simple_cycles": cycle_details,
            "fair_run_classes": fs["run_classes"],
            "has_weak_fair_run": fs["has_weak_fair_infinite_run"],
            "has_strong_fair_run": fs["has_strong_fair_infinite_run"],
            "has_weak_not_strong_run": fs["has_weak_not_strong"],
            "bounded_trace_language_ok": traces == expected,
            "bounded_trace_count": len(traces),
            "bounded_trace_max_len": L,
            "sender_residual_classes": _residual_state_signatures(sender),
        }
    result["state_comparison"] = {
        "phase2_leaf_states_each": [len(leaf.states) for leaf in pr.phase2_network().leaves()],
        "phase4_leaf_states_each": [len(leaf.states) for leaf in pr.phase4_network().leaves()],
        "phase2_phase_bits": ceil_log2(len(pr.phase2_sender().states)),
        "phase4_phase_bits": ceil_log2(len(pr.phase4_sender().states)),
        "phase2_wire_events_per_transfer": 2,
        "phase4_wire_events_per_transfer": 4,
    }
    return result


# ---------------------------------------------------------------------------
# Feedback: zero-delay identification and one-slot channel
# ---------------------------------------------------------------------------

def check_feedback_protocols() -> dict[str, Any]:
    es_rows = {}
    for order in ("input_first", "output_first", "atomic"):
        es, q = pr.feedback_es_identification(order)
        row = {
            "status": q.status,
            "cycle_witness": list(q.cycle_witness) if q.cycle_witness else None,
            "quotient_events": q.es.n if q.es is not None else None,
            "quotient_labels": list(q.es.labels) if q.es is not None else None,
            "config_bijection": (
                core.saturated_config_check(es, q.classes, q.es)[0]
                if q.es is not None
                else None
            ),
        }
        es_rows[order] = row

    zero_delay_rows = {}
    for name, comp in (
        ("seq", pr.transceiver_seq()),
        ("emit", pr.transceiver_emit()),
        ("atomic", pr.transceiver_atomic()),
    ):
        dropped = 0
        for tr in comp.transitions:
            has_out = "!o" in tr.ops
            has_in = "?i" in tr.ops
            if has_out != has_in:
                dropped += 1
        fb = pr.feedback_zero_delay(comp, "o", "i")
        states = aia.reachable_states(fb)
        statuses = [aia.state_status(fb, s) for s in states]
        zero_delay_rows[name] = {
            "dropped_single_port_obligations": dropped,
            "closed_transitions": len(fb.transitions),
            "reachable_states": len(states),
            "statuses": [st["kind"] for st in statuses],
            "closed_enabled_at_initial": len(aia.closed_enabled_transitions(fb, fb.initial)),
            "bounded_trace_language": [
                list(t) for t in sorted(aia.trace_language(fb, max_len=1), key=repr)
            ],
        }

    channel_rows = {}
    for name, transceiver in (
        ("seq_input_first", pr.transceiver_seq()),
        ("emit_output_first", pr.transceiver_emit()),
    ):
        tag_letter = "S" if name.startswith("seq") else "E"
        for token in (0, 1):
            net = pr.feedback_channel_network(transceiver, token, tag=f"{tag_letter}{token}")
            states = aia.reachable_states(net)
            statuses = [aia.state_status(net, s) for s in states]
            _, cycles = aia.simple_cycle_reports(net)
            fs = aia.fairness_summary(net)
            initial_status = aia.state_status(net, net.initial)
            channel_rows[f"{name}_token{token}"] = {
                "token": token,
                "reachable_states": len(states),
                "statuses": [st["kind"] for st in statuses],
                "quiescent_states": sum(1 for st in statuses if st["quiescent"]),
                "initial_blocked_obligations": len(initial_status["blocked_leaf_obligations"]),
                "simple_cycles": [
                    {
                        "length": len(c.cycle_states),
                        "events": [sorted(e) for e in c.cycle_events],
                        "weak_fair": c.weak_fair,
                        "strong_fair": c.strong_fair,
                    }
                    for c in cycles
                ],
                "fair_run_classes": fs["run_classes"],
                "has_weak_fair_run": fs["has_weak_fair_infinite_run"],
            }
    return {
        "es_zero_delay": es_rows,
        "lts_zero_delay": zero_delay_rows,
        "lts_channel_1slot": channel_rows,
    }


# ---------------------------------------------------------------------------
# Quiescence vs deadlock indistinguishability
# ---------------------------------------------------------------------------

def check_quiescence_witness() -> dict[str, Any]:
    success, deadlock = pr.quiescence_witness_pair()
    out = {}
    for name, net in (("completed_network", success), ("deadlock_network", deadlock)):
        assert aia.is_closed(net)
        states = aia.reachable_states(net)
        statuses = {repr(s): aia.state_status(net, s) for s in states}
        traces = aia.trace_language(net, observe_ports={"req"})
        out[name] = {
            "reachable_states": len(states),
            "trace_language": sorted([list(t) for t in traces], key=repr),
            "statuses": [
                {
                    "state": repr(s),
                    "kind": aia.state_status(net, s)["kind"],
                    "blocked_leaf_obligations": aia.state_status(net, s)[
                        "blocked_leaf_obligations"
                    ],
                    "natural_halt": aia.state_status(net, s)["natural_halt"],
                }
                for s in states
            ],
            "accepting_reachable": sum(1 for s in states if s in net.accepting),
        }
    out["trace_languages_equal"] = (
        out["completed_network"]["trace_language"] == out["deadlock_network"]["trace_language"]
    )
    out["statuses_differ"] = out["completed_network"]["statuses"] != out["deadlock_network"]["statuses"]
    return out


# ---------------------------------------------------------------------------
# Fairness
# ---------------------------------------------------------------------------

def _project_local_fairness(
    comp: aia.Component, report: aia.FairRunReport, leaf_name: str
) -> dict[str, Any]:
    leaf = next(l for l in comp.leaves() if l.name == leaf_name)
    proj_states = set()
    for gs in report.states:
        for l, ls in aia.leaf_states(comp, gs):
            if l.name == leaf_name:
                proj_states.add(ls)
                break
    enabled_sets = [
        {nm for tr in leaf.transitions if tr.src == ls for (_, nm) in tr.prov}
        for ls in proj_states
    ]
    always = set.intersection(*enabled_sets) if enabled_sets else set()
    often = set.union(*enabled_sets) if enabled_sets else set()
    fired = {
        nm for key in report.fired_events for (lf, nm) in key if lf == leaf_name
    }
    return {
        "local_states": sorted(proj_states, key=repr),
        "always_enabled": sorted(always),
        "often_enabled": sorted(often),
        "fired": sorted(fired),
        "weak_fair": always <= fired,
        "strong_fair": often <= fired,
    }


def check_fairness() -> dict[str, Any]:
    # Exhaustive deterministic 1- and 2-state 2-action systems.
    category_counts: dict[str, int] = {}
    total_systems = 0
    total_run_classes = 0
    strong_implies_weak_failures = 0
    wns_min_states = None
    wns_system_count = 0
    no_weak_run_system_count = 0
    for q in (1, 2):
        for assign in itertools.product(range(q + 1), repeat=q * 2):
            table: dict[tuple[int, str], int] = {}
            for si in range(q):
                va = assign[si]
                if va < q:
                    table[(si, "a")] = va
                vb = assign[q + si]
                if vb < q:
                    table[(si, "b")] = vb
            comp = pr.deterministic_tau_lts(q, ["a", "b"], table)
            fs = aia.fairness_summary(comp)
            total_systems += 1
            total_run_classes += fs["run_classes"]
            for rep in fs["reports"]:
                if rep.strong_fair and not rep.weak_fair:
                    strong_implies_weak_failures += 1
            key = (
                f"q={q},weak={fs['has_weak_fair_infinite_run']},"
                f"strong={fs['has_strong_fair_infinite_run']},wns={fs['has_weak_not_strong']}"
            )
            category_counts[key] = category_counts.get(key, 0) + 1
            if fs["has_weak_not_strong"]:
                wns_system_count += 1
                if wns_min_states is None or q < wns_min_states:
                    wns_min_states = q
            if not fs["has_weak_fair_infinite_run"]:
                no_weak_run_system_count += 1

    wns_fs = aia.fairness_summary(pr.weak_not_strong_witness())
    unfair_fs = aia.fairness_summary(pr.weak_unfair_witness())

    # Global fairness vs component-wise local fairness.
    global_net = pr.global_fair_component_unfair_network()
    global_fs = aia.fairness_summary(global_net)
    global_rep = global_fs["reports"][0]
    local_projection = {
        leaf.name: _project_local_fairness(global_net, global_rep, leaf.name)
        for leaf in global_net.leaves()
    }

    # Bounded product catalogue: component-wise fairness implies global fairness.
    def mk(name: str, states: tuple[int, ...], ins: tuple[str, ...], outs: tuple[str, ...], trans: list) -> aia.Component:
        return aia.make_component(name, states, 0, ins, outs, trans, accepting=states)

    cat = [
        mk("in_p", (0,), ("p",), (), [(0, ("?p",), 0, "r")]),
        mk("out_p", (0,), (), ("p",), [(0, ("!p",), 0, "s")]),
        mk("in_q", (0,), ("q",), (), [(0, ("?q",), 0, "r")]),
        mk("out_q", (0,), (), ("q",), [(0, ("!q",), 0, "s")]),
        mk("tau_loop", (0,), (), (), [(0, ("tau",), 0, "t")]),
        mk("in_p_silent", (0,), ("p",), (), []),
        mk(
            "out_p_toggle",
            (0, 1),
            (),
            ("p",),
            [(0, ("!p",), 1, "s0"), (1, ("tau",), 0, "t")],
        ),
        mk(
            "in_p_toggle",
            (0, 1),
            ("p",),
            (),
            [(0, ("?p",), 1, "r0"), (1, ("tau",), 0, "t")],
        ),
        mk("in_p_out_q", (0,), ("p",), ("q",), [(0, ("?p",), 0, "r"), (0, ("!q",), 0, "s")]),
    ]
    implication_checks = 0
    implication_failures = 0
    implication_networks = 0
    skipped_networks = 0
    for combo in list(itertools.permutations(cat, 2)) + list(itertools.permutations(cat, 3)):
        try:
            net = aia.compose_all(list(combo))
        except aia.InterfaceError:
            continue
        if not aia.is_closed(net):
            continue
        try:
            _, reports = aia.enumerate_fair_runs(net)
        except ValueError:
            skipped_networks += 1
            continue
        implication_networks += 1
        for rep in reports:
            implication_checks += 1
            loc = {
                leaf.name: _project_local_fairness(net, rep, leaf.name)
                for leaf in net.leaves()
            }
            if all(v["weak_fair"] for v in loc.values()) and not rep.weak_fair:
                implication_failures += 1
            if all(v["strong_fair"] for v in loc.values()) and not rep.strong_fair:
                implication_failures += 1

    return {
        "enumerated_systems_q1_q2": total_systems,
        "enumerated_run_classes": total_run_classes,
        "category_counts": category_counts,
        "strong_implies_weak_failures": strong_implies_weak_failures,
        "weak_not_strong_system_count": wns_system_count,
        "weak_not_strong_min_states": wns_min_states,
        "no_weak_fair_run_system_count": no_weak_run_system_count,
        "weak_not_strong_witness_summary": {
            k: v for k, v in wns_fs.items() if k not in ("reports", "weak_not_strong_example")
        },
        "weak_not_strong_witness_example": wns_fs["weak_not_strong_example"],
        "weak_unfair_witness_summary": {
            k: v for k, v in unfair_fs.items() if k not in ("reports", "weak_not_strong_example")
        },
        "global_fair_component_unfair": {
            "global_weak_fair": global_rep.weak_fair,
            "global_strong_fair": global_rep.strong_fair,
            "local_projections": local_projection,
            "check_global_fair_local_unfair": (
                global_rep.weak_fair and not local_projection["FA"]["weak_fair"]
            ),
        },
        "local_fair_implies_global": {
            "networks_checked": implication_networks,
            "run_classes_checked": implication_checks,
            "skipped_large_edge_networks": skipped_networks,
            "failures": implication_failures,
        },
    }


# ---------------------------------------------------------------------------
# Confluence / diamond and synchronous explicit clock
# ---------------------------------------------------------------------------

def check_confluence_and_clock() -> dict[str, Any]:
    # Deterministic 1-, 2-, 3-state 2-action systems.
    total_systems = 0
    diamond_terminating = 0
    diamond_violations = 0
    terminating_true = 0
    unique_false = 0
    min_states_distinct_sinks = None
    witness_distinct_sinks = None
    min_states_diamond_false_unique_true = None
    witness_diamond_false_unique_true = None
    for q in (1, 2, 3):
        for assign in itertools.product(range(q + 1), repeat=q * 2):
            table: dict[tuple[int, str], int] = {}
            for si in range(q):
                va = assign[si]
                if va < q:
                    table[(si, "a")] = va
                vb = assign[q + si]
                if vb < q:
                    table[(si, "b")] = vb
            comp = pr.deterministic_tau_lts(q, ["a", "b"], table)
            info = aia.check_diamond(comp)
            total_systems += 1
            if info["terminating"]:
                terminating_true += 1
                if info["diamond"]:
                    diamond_terminating += 1
                    if not info["unique_terminal_state"]:
                        diamond_violations += 1
                if not info["unique_terminal_state"]:
                    unique_false += 1
                    if min_states_distinct_sinks is None or q < min_states_distinct_sinks:
                        min_states_distinct_sinks = q
                        witness_distinct_sinks = {
                            "states": q,
                            "table": {f"{s}:{a}": d for (s, a), d in sorted(table.items())},
                            "diamond": info["diamond"],
                        }
                if not info["diamond"] and info["unique_terminal_state"]:
                    if (
                        min_states_diamond_false_unique_true is None
                        or q < min_states_diamond_false_unique_true
                    ):
                        min_states_diamond_false_unique_true = q
                        witness_diamond_false_unique_true = {
                            "states": q,
                            "table": {f"{s}:{a}": d for (s, a), d in sorted(table.items())},
                        }

    clock_rows = []
    for T in range(1, 5):
        net = pr.clocked_network(T)
        assert aia.is_closed(net)
        states = aia.reachable_states(net)
        traces = aia.trace_language(net)
        full_trace = tuple((f"tick{t}",) for t in range(T))
        expected = {full_trace[:i] for i in range(T + 1)}
        counter = pr.unary_counter(T)
        clock_rows.append(
            {
                "T": T,
                "reachable_network_states": len(states),
                "region_declared_states": len(pr.clocked_region(T).states),
                "clock_declared_states": len(pr.clock_component(T).states),
                "clock_interface_labels": T,
                "clock_label_bits_if_binary": ceil_log2(T),
                "expected_prefix_trace_language_ok": traces == expected,
                "unique_maximal_trace": [list(e) for e in full_trace],
                "unary_counter_states": len(counter.states),
                "unary_counter_reachable_states": len(aia.reachable_states(counter)),
            }
        )

    return {
        "deterministic_lts_q1_to_q3_total": total_systems,
        "terminating_systems": terminating_true,
        "diamond_terminating_systems": diamond_terminating,
        "diamond_terminating_nonunique_terminal": diamond_violations,
        "terminating_nonunique_terminal_systems": unique_false,
        "min_states_for_distinct_terminal_sinks": min_states_distinct_sinks,
        "witness_distinct_terminal_sinks": witness_distinct_sinks,
        "min_states_diamond_false_but_unique_terminal": min_states_diamond_false_unique_true,
        "witness_diamond_false_unique_terminal": witness_diamond_false_unique_true,
        "clock_recovery_rows": clock_rows,
    }


# ---------------------------------------------------------------------------
# Aggregate results
# ---------------------------------------------------------------------------

def build_results() -> dict[str, Any]:
    es = check_event_structure_theory()
    quotient = check_quotient_identification()
    composition = check_composition_theory()
    lts_comp = check_lts_composition()
    buffers = check_buffer_protocols()
    handshakes = check_handshake_protocols()
    feedback = check_feedback_protocols()
    quiescence = check_quiescence_witness()
    fairness = check_fairness()
    confluence = check_confluence_and_clock()

    checks = {
        "es_config_reachability_all_match": es["firing_matches_scan_checks"]
        == es["total_es_enumerated"],
        "es_conflict_free_unique_maximal": es["conflict_all_have_at_least_two_maximal"]
        and es["conflict_min_maximal_configurations"] >= 2,
        "es_diamond_zero_failures": es["diamond_failures"] == 0,
        "quotient_config_bijection_all_acyclic": quotient["config_bijection_failures"] == 0,
        "quotient_min_statuses_expected": (
            quotient["min_n_by_status"].get("causal_cycle") == 2
            and quotient["min_n_by_status"].get("contradictory_sync") == 2
            and quotient["min_n_by_status"].get("dead_class") == 3
            and quotient["causal_cycle_multi_class_min_n"] == 4
        ),
        "composition_config_bijections_all": (
            composition["config_bijection_failures"] == 0
            and composition["compatible_pair_failures"] == 0
        ),
        "composition_commutativity_all": composition["commutativity_failures"] == 0,
        "composition_associativity_all": composition["associativity_failures"] == 0,
        "composition_min_cycle_4_events": composition["min_causal_cycle_total_events"] == 4,
        "composition_ring_pairwise_ok_total_cycle": (
            composition["three_component_ring"]["pairwise_statuses"]
            == ["well_defined", "well_defined", "well_defined"]
            and composition["three_component_ring"]["total_status"] == "causal_cycle"
        ),
        "lts_composition_associativity_commutativity": (
            lts_comp["commutativity_failures"] == 0
            and lts_comp["associativity_failures"] == 0
            and lts_comp["three_user_port_groupings_rejected"]
            == lts_comp["three_user_port_total_groupings"]
        ),
        "buffer_invariants_all": buffers["invariant_failures"] == 0,
        "buffer_trace_poset_bridge_all": buffers["trace_equality_failures"] == 0,
        "buffer_no_deadlocks": buffers["deadlock_states_total"] == 0,
        "capacity_separation_all": buffers["capacity_separation_all_ok"],
        "handshake_trace_languages_ok": all(
            handshakes[k]["bounded_trace_language_ok"]
            for k in ("phase2_toggle", "phase4_level")
        ),
        "handshake_state_counts": (
            handshakes["phase2_toggle"]["reachable_product_states"] == 2
            and handshakes["phase4_level"]["reachable_product_states"] == 4
            and handshakes["phase2_toggle"]["sender_residual_classes"] == 2
            and handshakes["phase4_level"]["sender_residual_classes"] == 4
        ),
        "feedback_es_statuses": (
            feedback["es_zero_delay"]["input_first"]["status"] == "causal_cycle"
            and feedback["es_zero_delay"]["output_first"]["status"] == "causal_cycle"
            and feedback["es_zero_delay"]["atomic"]["status"] == "well_defined"
        ),
        "feedback_zero_delay_lts": (
            feedback["lts_zero_delay"]["seq"]["closed_transitions"] == 0
            and feedback["lts_zero_delay"]["emit"]["closed_transitions"] == 0
            and feedback["lts_zero_delay"]["atomic"]["closed_transitions"] == 1
        ),
        "feedback_channel_token_table": (
            feedback["lts_channel_1slot"]["seq_input_first_token0"]["quiescent_states"] == 1
            and feedback["lts_channel_1slot"]["seq_input_first_token1"]["reachable_states"] == 2
            and feedback["lts_channel_1slot"]["emit_output_first_token0"]["reachable_states"] == 2
            and feedback["lts_channel_1slot"]["emit_output_first_token1"]["quiescent_states"] == 1
        ),
        "quiescence_trace_equal_status_diff": (
            quiescence["trace_languages_equal"] and quiescence["statuses_differ"]
        ),
        "fairness_strong_implies_weak": fairness["strong_implies_weak_failures"] == 0,
        "fairness_weak_not_strong_min2": fairness["weak_not_strong_min_states"] == 2,
        "fairness_global_fair_component_unfair": fairness[
            "global_fair_component_unfair"
        ]["check_global_fair_local_unfair"],
        "fairness_local_implies_global": fairness["local_fair_implies_global"][
            "failures"
        ]
        == 0,
        "diamond_terminating_unique_terminal": confluence[
            "diamond_terminating_nonunique_terminal"
        ]
        == 0,
        "diamond_distinct_sinks_min3": confluence[
            "min_states_for_distinct_terminal_sinks"
        ]
        == 3,
        "clock_recovery_all": all(
            row["expected_prefix_trace_language_ok"] for row in confluence["clock_recovery_rows"]
        ),
    }

    return {
        "lane": "round7b-lane1-async-protocols",
        "round": "7B",
        "model": {
            "event_structure": "finite ES (E,<,#,label); configurations = conflict-free downsets; no global clock",
            "composition": "matching of complementary !p/?p events, quotient identification; exclusive binary ports for AIA",
            "interface_automaton": "finite step-labelled component; rendezvous composition; internal *p events; blocking/quiescence/deadlock classification",
            "fairness": "weak (justice) and strong (compassion) on infinite runs via strongly connected fired-edge subgraphs",
            "feedback": "zero-delay same-instant identification, or one-slot channel with declared initial token",
            "synchronous_clock": "explicit clock port with ordered tick_t labels, T+1 clock states, 1-state time-invariant region",
        },
        "checks": checks,
        "all_checks_passed": all(checks.values()),
        "es_theory": es,
        "quotient_identification": quotient,
        "event_structure_composition": composition,
        "lts_composition": lts_comp,
        "backpressure_buffers": buffers,
        "handshake_protocols": handshakes,
        "feedback_protocols": feedback,
        "quiescence_witness": quiescence,
        "fairness": fairness,
        "confluence_and_clock": confluence,
    }
