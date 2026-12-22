"""Named finite fixtures, exhaustive checks, and the graph-coloring hardness family."""

from __future__ import annotations

from itertools import permutations, product
from typing import Any, Hashable, Sequence

from .semantics import (
    DC,
    DontCareSpec,
    MealyMachine,
    PartialObservationContext,
    PartialTransitionMachine,
    check_undefined_equivalence,
    compatibility_matrix,
    context_is_empty_observation,
    context_is_full_observation,
    dontcare_to_undefined_abort,
    incompatibility_witness,
    induced_spec,
    undefined_equivalence_classes,
    undefined_to_dontcare_free,
)
from .algorithms import (
    bruteforce_min_spec_replacement,
    bruteforce_min_undefined_replacement,
    certify_closed_cover,
    context_replacement_from_cover,
    min_closed_cover,
    min_partition_quotient,
    min_quotient_of_region,
    ordinary_mealy_minimization,
    replacement_from_cover,
)


# ---------------------------------------------------------------------------
# 3-state non-partition free-don't-care witness (also realized by a total R)
# ---------------------------------------------------------------------------


def three_state_direct_spec() -> DontCareSpec:
    """Minimal 3-state spec whose minimum closed cover (2) beats every partition (3)."""
    return DontCareSpec(
        name="witness3_direct",
        states=(0, 1, 2),
        inputs=("a",),
        outputs=(0, 1),
        transition={(0, "a"): 0, (1, "a"): 2, (2, "a"): 1},
        output={(0, "a"): DC, (1, "a"): 0, (2, "a"): 1},
        initial=(0, 1),
    )


def three_state_region() -> MealyMachine:
    """Total 3-state region whose hidden output induces the 3-state witness."""
    return MealyMachine(
        name="R_witness3",
        states=(0, 1, 2),
        inputs=("a",),
        outputs=(0, 1, 2),
        transition={(0, "a"): 0, (1, "a"): 2, (2, "a"): 1},
        output={(0, "a"): 2, (1, "a"): 0, (2, "a"): 1},
        initial=(0, 1),
    )


def three_state_context() -> PartialObservationContext:
    return PartialObservationContext(
        name="E_witness3_hidden_output",
        allowed_inputs=("a",),
        observation_map={0: 0, 1: 1, 2: DC},
    )


def witness_3state() -> dict[str, Any]:
    spec = three_state_direct_spec()
    R = three_state_region()
    E = three_state_context()
    induced = induced_spec(R, E)
    comp = compatibility_matrix(spec)
    mcc = min_closed_cover(spec, collect_all=True)
    mpq = min_partition_quotient(spec, include_failures=True)
    qr = min_quotient_of_region(R, E, collect_all=True)
    cover = mcc["covers"][0]
    cert = certify_closed_cover(spec, cover)
    direct_rep = replacement_from_cover(spec, cover)
    ctx_rep = context_replacement_from_cover(R, E, induced, cover)
    bf_direct = bruteforce_min_spec_replacement(spec, max_k=2)
    bf_context = bruteforce_min_spec_replacement(
        induced,
        replacement_outputs=R.outputs,
        observe=lambda b: E.observation_map[b],
        max_k=2,
    )
    # Pairwise compatibility witnesses for incompatible pairs.
    pair_witnesses = {}
    for p in spec.states:
        for q in spec.states:
            if p < q and not comp[(p, q)]:
                pair_witnesses[f"{p}-{q}"] = incompatibility_witness(spec, p, q)
    all_small_partition_failures = mpq["failures_small"]
    return {
        "direct_spec": spec,
        "region": R,
        "context": E,
        "induced_spec": induced,
        "induced_equals_direct": (
            induced.states == spec.states
            and induced.inputs == spec.inputs
            and induced.outputs == spec.outputs
            and induced.transition == spec.transition
            and induced.output == spec.output
            and induced.initial == spec.initial
        ),
        "compatibility": {f"{p}-{q}": comp[(p, q)] for p in spec.states for q in spec.states},
        "incompatible_pair_witnesses": pair_witnesses,
        "min_closed_cover": mcc,
        "cover_certificate": cert,
        "direct_replacement": {
            "ok": direct_rep["ok"],
            "counterexample": direct_rep["counterexample"],
            "reachable_states": direct_rep["reachable_states"],
            "persistent_bits": direct_rep["persistent_bits"],
            "transition": dict(direct_rep["machine"].transition),
            "output": dict(direct_rep["machine"].output),
            "initial": direct_rep["machine"].initial,
            "initial_map": direct_rep["initial_map"],
        },
        "context_replacement": {
            "ok": ctx_rep["ok"],
            "counterexample": ctx_rep["counterexample"],
            "reachable_replacement_states": ctx_rep["reachable_replacement_states"],
            "persistent_bits": ctx_rep["persistent_bits"],
            "transition": dict(ctx_rep["machine"].transition),
            "output": dict(ctx_rep["machine"].output),
            "initial": ctx_rep["machine"].initial,
            "initial_map": ctx_rep["initial_map"],
        },
        "bruteforce_direct": bf_direct,
        "bruteforce_context_raw": bf_context,
        "min_partition_quotient": mpq,
        "min_quotient_of_region": {
            "min_reachable_states": qr["min_reachable_states"],
            "min_bits": qr["min_bits"],
            "congruence_count": qr["congruence_count"],
            "best_partitions": qr["all_best_partitions"],
        },
        "strict_cover_beats_partition": mcc["min_states"] < mpq["min_states"],
        "strict_cover_beats_region_quotient": mcc["min_states"] < qr["min_reachable_states"],
        "partition_equals_region_quotient": mpq["min_states"] == qr["min_reachable_states"],
        "all_small_partition_failures": all_small_partition_failures,
    }


# ---------------------------------------------------------------------------
# 2-state contextual witnesses (smallest raw region state count)
# ---------------------------------------------------------------------------


def two_state_hidden_output_fixture() -> dict[str, Any]:
    R = MealyMachine(
        name="R2_hidden_output",
        states=(0, 1),
        inputs=("a",),
        outputs=(0, 1),
        transition={(0, "a"): 0, (1, "a"): 1},
        output={(0, "a"): 1, (1, "a"): 0},
        initial=(0, 1),
    )
    E = PartialObservationContext(
        name="E2_hide_raw1",
        allowed_inputs=("a",),
        observation_map={0: 0, 1: DC},
    )
    spec = induced_spec(R, E)
    mcc = min_closed_cover(spec, collect_all=True)
    mpq = min_partition_quotient(spec)
    qr = min_quotient_of_region(R, E)
    crep = context_replacement_from_cover(R, E, spec, mcc["covers"][0])
    bf_raw = bruteforce_min_spec_replacement(
        spec,
        replacement_outputs=R.outputs,
        observe=lambda b: E.observation_map[b],
        max_k=2,
    )
    return {
        "region": R,
        "context": E,
        "induced_spec": spec,
        "min_closed_cover": {"states": mcc["min_states"], "bits": mcc["min_bits"], "covers": mcc["covers"]},
        "min_partition_quotient": {"states": mpq["min_states"], "bits": mpq["min_bits"]},
        "min_quotient_of_region": {
            "states": qr["min_reachable_states"],
            "bits": qr["min_bits"],
            "best_partitions": qr["all_best_partitions"],
        },
        "context_replacement": {
            "ok": crep["ok"],
            "reachable_states": crep["reachable_replacement_states"],
            "persistent_bits": crep["persistent_bits"],
            "transition": dict(crep["machine"].transition),
            "output": dict(crep["machine"].output),
            "initial": crep["machine"].initial,
            "initial_map": crep["initial_map"],
        },
        "bruteforce_raw": bf_raw,
    }


def two_state_input_restriction_fixture() -> dict[str, Any]:
    R = MealyMachine(
        name="R2_input_restricted",
        states=(0, 1),
        inputs=("a", "b"),
        outputs=(0, 1),
        transition={
            (0, "a"): 0,
            (1, "a"): 1,
            (0, "b"): 0,
            (1, "b"): 1,
        },
        output={
            (0, "a"): 0,
            (1, "a"): 0,
            (0, "b"): 0,
            (1, "b"): 1,
        },
        initial=(0, 1),
    )
    E = PartialObservationContext(
        name="E2_only_input_a",
        allowed_inputs=("a",),
        observation_map={0: 0, 1: 1},
    )
    spec = induced_spec(R, E)
    mcc = min_closed_cover(spec, collect_all=True)
    mpq = min_partition_quotient(spec)
    qr = min_quotient_of_region(R, E)
    crep = context_replacement_from_cover(R, E, spec, mcc["covers"][0])
    return {
        "region": R,
        "context": E,
        "induced_spec": spec,
        "min_closed_cover": {"states": mcc["min_states"], "bits": mcc["min_bits"], "covers": mcc["covers"]},
        "min_partition_quotient": {"states": mpq["min_states"], "bits": mpq["min_bits"]},
        "min_quotient_of_region": {
            "states": qr["min_reachable_states"],
            "bits": qr["min_bits"],
            "best_partitions": qr["all_best_partitions"],
        },
        "context_replacement": {
            "ok": crep["ok"],
            "reachable_states": crep["reachable_replacement_states"],
            "persistent_bits": crep["persistent_bits"],
            "transition": dict(crep["machine"].transition),
            "output": dict(crep["machine"].output),
            "initial": crep["machine"].initial,
            "initial_map": crep["initial_map"],
        },
    }


# ---------------------------------------------------------------------------
# Non-uniqueness of minimum closed cover / minimum replacement machine
# ---------------------------------------------------------------------------


def nonunique_minimum_example() -> dict[str, Any]:
    spec = DontCareSpec(
        name="nonunique4",
        states=(0, 1, 2, 3),
        inputs=("a",),
        outputs=(0, 1),
        transition={(s, "a"): 0 for s in range(4)},
        output={(0, "a"): DC, (1, "a"): DC, (2, "a"): 0, (3, "a"): 1},
        initial=(0, 1, 2, 3),
    )
    mcc = min_closed_cover(spec, collect_all=True)
    mpq = min_partition_quotient(spec)
    # Two explicit minimum covers that yield non-isomorphic 2-state replacements.
    cover_a = ((2,), (0, 1, 3))
    cover_b = ((0, 2), (1, 3))
    cert_a = certify_closed_cover(spec, cover_a)
    cert_b = certify_closed_cover(spec, cover_b)
    rep_a = replacement_from_cover(spec, cover_a)
    rep_b = replacement_from_cover(spec, cover_b)
    noniso = not _machines_isomorphic(rep_a["machine"], rep_b["machine"])
    return {
        "spec": spec,
        "min_closed_cover": {
            "states": mcc["min_states"],
            "bits": mcc["min_bits"],
            "cover_count": len(mcc["covers"]),
            "covers": mcc["covers"],
        },
        "min_partition_quotient": {"states": mpq["min_states"], "bits": mpq["min_bits"]},
        "cover_a": {
            "blocks": cover_a,
            "certificate": cert_a,
            "ok": rep_a["ok"],
            "transition": dict(rep_a["machine"].transition),
            "output": dict(rep_a["machine"].output),
            "initial": rep_a["machine"].initial,
        },
        "cover_b": {
            "blocks": cover_b,
            "certificate": cert_b,
            "ok": rep_b["ok"],
            "transition": dict(rep_b["machine"].transition),
            "output": dict(rep_b["machine"].output),
            "initial": rep_b["machine"].initial,
        },
        "replacements_isomorphic": not noniso,
        "nonisomorphic_minimum_replacements": noniso,
    }


def _machines_isomorphic(a: MealyMachine, b: MealyMachine) -> bool:
    if (
        len(a.states) != len(b.states)
        or tuple(a.inputs) != tuple(b.inputs)
        or len(set(a.outputs)) != len(set(b.outputs))
    ):
        return False
    sa = list(a.states)
    sb = list(b.states)
    for perm in permutations(sb):
        mapping = dict(zip(sa, perm))
        ok = True
        for s in sa:
            for x in a.inputs:
                if a.output[(s, x)] != b.output[(mapping[s], x)]:
                    ok = False
                    break
                if mapping[a.transition[(s, x)]] != b.transition[(mapping[s], x)]:
                    ok = False
                    break
            if not ok:
                break
        if ok and {mapping[s] for s in a.initial} == set(b.initial):
            return True
    return False


# ---------------------------------------------------------------------------
# Missing transition (undefined) versus free don't-care
# ---------------------------------------------------------------------------


def undefined_vs_dontcare_examples() -> dict[str, Any]:
    # P2: state 0 defined self-loop output 0; state 1 missing transition.
    p2 = PartialTransitionMachine(
        name="P2_missing_transition",
        states=(0, 1),
        inputs=("a",),
        outputs=(0, 1),
        transition={(0, "a"): 0},
        output={(0, "a"): 0},
        initial=(0, 1),
    )
    undef = undefined_equivalence_classes(p2)
    bf_undef = bruteforce_min_undefined_replacement(p2, max_k=2)
    free_spec = undefined_to_dontcare_free(p2)
    free_mcc = min_closed_cover(free_spec, collect_all=True)
    free_rep = replacement_from_cover(free_spec, free_mcc["covers"][0])
    # The same missing transition also distinguishes a 1-state aborting
    # replacement from a 1-state defined replacement.
    w3 = three_state_direct_spec()
    undef_interpretation = undefined_equivalence_classes(dontcare_to_undefined_abort(w3))
    # Under abort semantics the quotient is unique; verify it equals the
    # partition-refinement state count.
    p2_quotient_ok, p2_quotient_cex = check_undefined_equivalence(
        p2,
        undef["quotient"],
        {s: undef["class_of"][s] for s in p2.states},
    )
    one_state_abort = PartialTransitionMachine(
        name="one_state_abort",
        states=(0,),
        inputs=("a",),
        outputs=(0, 1),
        transition={},
        output={},
        initial=(0,),
    )
    abort_conflict = check_undefined_equivalence(
        p2, one_state_abort, {0: 0, 1: 0}
    )
    return {
        "missing_transition_example": {
            "machine": p2,
            "undefined_classes": {
                "class_count": undef["class_count"],
                "classes": undef["classes"],
                "persistent_bits": undef["persistent_bits"],
            },
            "undefined_bruteforce": bf_undef,
            "undefined_quotient_check_ok": p2_quotient_ok,
            "undefined_quotient_check_counterexample": p2_quotient_cex,
            "free_dontcare_interpretation_min_states": free_mcc["min_states"],
            "free_dontcare_interpretation_min_bits": free_mcc["min_bits"],
            "free_replacement_ok": free_rep["ok"],
            "free_replacement_transition": dict(free_rep["machine"].transition),
            "free_replacement_output": dict(free_rep["machine"].output),
            "one_state_abort_conflict": abort_conflict,
        },
        "missing_output_example": {
            "description": "3-state don't-care witness reinterpreted as abort-on-DC",
            "undefined_state_count": undef_interpretation["class_count"],
            "undefined_bits": undef_interpretation["persistent_bits"],
            "free_dontcare_states": min_closed_cover(w3)["min_states"],
            "free_dontcare_bits": min_closed_cover(w3)["min_bits"],
        },
        "distinction_holds": (
            undef["class_count"] == 2
            and free_mcc["min_states"] == 1
            and undef_interpretation["class_count"] == 3
        ),
    }


# ---------------------------------------------------------------------------
# Graph-coloring reduction family for NP-hardness of minimum closed cover
# ---------------------------------------------------------------------------


def graph_coloring_machine(n: int, edges: Sequence[tuple[int, int]]) -> DontCareSpec:
    """Reduce k-coloring to minimum closed cover: min cover = chi(G) + 2.

    States: vertices 0..n-1, plus P (output-0 anchor) and Q (output-1 anchor).
    Inputs: ``stay``; one edge input for each edge; one check input per vertex.
    """
    if not all(0 <= u < n and 0 <= v < n and u != v for u, v in edges):
        raise ValueError("invalid graph edges")
    if len({(min(u, v), max(u, v)) for u, v in edges}) != len(edges):
        raise ValueError("duplicate graph edges")
    edges_norm = tuple(sorted((min(u, v), max(u, v)) for u, v in edges))
    P, Q = n, n + 1
    states = tuple(range(n + 2))
    inputs: list[Any] = ["stay"]
    inputs += [("edge", u, v) for u, v in edges_norm]
    inputs += [("check", x) for x in range(n)]
    trans: dict[tuple[Hashable, Hashable], Any] = {}
    out: dict[tuple[Hashable, Hashable], Any] = {}
    for s in states:
        trans[(s, "stay")] = s
        out[(s, "stay")] = DC if s < n else (0 if s == P else 1)
    for u, v in edges_norm:
        a = ("edge", u, v)
        for s in states:
            trans[(s, a)] = DC
            out[(s, a)] = DC
        trans[(u, a)] = P
        trans[(v, a)] = Q
        trans[(P, a)] = P
        trans[(Q, a)] = Q
    for x in range(n):
        a = ("check", x)
        for s in states:
            trans[(s, a)] = DC
            out[(s, a)] = DC
        trans[(x, a)] = Q
        trans[(P, a)] = P
        trans[(Q, a)] = P
    return DontCareSpec(
        name=f"color_machine_{n}",
        states=states,
        inputs=tuple(inputs),
        outputs=(0, 1),
        transition=trans,
        output=out,
        initial=states,
    )


def exact_chromatic_number(n: int, edges: Sequence[tuple[int, int]]) -> int:
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    size = 1 << n
    indep = [True] * size
    for mask in range(1, size):
        bit = mask & -mask
        v = bit.bit_length() - 1
        rest = mask ^ bit
        indep[mask] = indep[rest] and (adj[v] & rest) == 0
    memo: dict[int, int] = {0: 0}

    def chi(mask: int) -> int:
        if mask in memo:
            return memo[mask]
        bit = mask & -mask
        rest = mask ^ bit
        best = n + 1
        sub = rest
        while True:
            independent_set = sub | bit
            if indep[independent_set]:
                cand = 1 + chi(mask ^ independent_set)
                if cand < best:
                    best = cand
            if sub == 0:
                break
            sub = (sub - 1) & rest
        memo[mask] = best
        return best

    return chi(size - 1)


def hardness_family_checks() -> dict[str, Any]:
    results = []
    mismatches = 0
    for n in (1, 2, 3, 4):
        all_edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
        for bits in product((0, 1), repeat=len(all_edges)):
            edges = [e for e, bit in zip(all_edges, bits) if bit]
            machine = graph_coloring_machine(n, edges)
            mc = min_closed_cover(machine)["min_states"]
            chi = exact_chromatic_number(n, edges)
            if mc != chi + 2:
                mismatches += 1
                results.append({"n": n, "edges": edges, "chi": chi, "cover": mc})
    exhaustive_count = sum(2 ** (n * (n - 1) // 2) for n in (1, 2, 3, 4))
    selected = [
        ("empty5", 5, []),
        ("K5", 5, [(i, j) for i in range(5) for j in range(i + 1, 5)]),
        ("C5", 5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]),
        ("C6", 6, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]),
        ("K33", 6, [(i, j) for i in range(3) for j in range(3, 6)]),
    ]
    selected_results = []
    for name, n, edges in selected:
        machine = graph_coloring_machine(n, edges)
        mcc = min_closed_cover(machine)
        chi = exact_chromatic_number(n, edges)
        cert = certify_closed_cover(machine, mcc["covers"][0])
        match = mcc["min_states"] == chi + 2
        if not match:
            mismatches += 1
        selected_results.append(
            {
                "name": name,
                "n": n,
                "edges": edges,
                "chi": chi,
                "min_cover_states": mcc["min_states"],
                "expected_chi_plus_2": chi + 2,
                "match": match,
                "cover": mcc["covers"][0],
                "cover_certificate_ok": cert["ok"],
            }
        )
    return {
        "exhaustive_n_1_to_4": {
            "graph_count": exhaustive_count,
            "mismatch_count": mismatches - sum(1 for r in selected_results if not r["match"]),
            "mismatches": results,
        },
        "selected": selected_results,
        "total_mismatches": mismatches,
        "formula": "min_closed_cover(graph_coloring_machine(G)) == chi(G) + 2",
    }


# ---------------------------------------------------------------------------
# Exhaustive finite theorem checks for closed cover = brute-force minimum
# ---------------------------------------------------------------------------


def _all_binary_specs(n: int, include_free_transitions: bool) -> list[DontCareSpec]:
    labels = (0, 1)
    m = 1
    tchoices = list(range(n)) + ([DC] if include_free_transitions else [])
    ochocies = [DC] + list(labels)
    states = tuple(range(n))
    inputs = (0,)
    initial = states
    specs = []
    for tr in product(tchoices, repeat=n * m):
        for ot in product(ochocies, repeat=n * m):
            specs.append(
                DontCareSpec(
                    name=f"spec{n}_{'dcT' if include_free_transitions else 'totT'}_{len(specs)}",
                    states=states,
                    inputs=inputs,
                    outputs=labels,
                    transition={(s, a): tr[s * m + a] for s in states for a in inputs},
                    output={(s, a): ot[s * m + a] for s in states for a in inputs},
                    initial=initial,
                )
            )
    return specs


def _canonical_gap_signature(spec: DontCareSpec) -> tuple[Any, ...]:
    states = spec.states
    best = None
    for perm in permutations(states):
        mp = dict(zip(states, perm))
        trans = tuple(
            sorted(
                (
                    mp[s],
                    repr(a),
                    None
                    if spec.transition[(s, a)] == DC
                    else mp[spec.transition[(s, a)]],
                )
                for s in states
                for a in spec.inputs
            )
        )
        out = tuple(
            sorted(
                (
                    mp[s],
                    repr(a),
                    "DC"
                    if spec.output[(s, a)] == DC
                    else repr(spec.output[(s, a)]),
                )
                for s in states
                for a in spec.inputs
            )
        )
        sig = (trans, out)
        best = sig if best is None or sig < best else best
    return best


def exhaustive_closed_cover_checks() -> dict[str, Any]:
    report: dict[str, Any] = {}
    for n, include_dc in ((2, False), (3, False), (2, True), (3, True)):
        specs = _all_binary_specs(n, include_dc)
        gaps = 0
        brute_mismatch = 0
        partition_violations = 0
        replacement_invalid = 0
        nodc_gaps = 0
        gap_specs: list[DontCareSpec] = []
        for spec in specs:
            mcc = min_closed_cover(spec)
            mpq = min_partition_quotient(spec, collect_all=False)
            k, q = mcc["min_states"], mpq["min_states"]
            if k > q:
                partition_violations += 1
            if k < q:
                gaps += 1
                gap_specs.append(spec)
            rep = replacement_from_cover(spec, mcc["covers"][0])
            if not rep["ok"]:
                replacement_invalid += 1
            bf = bruteforce_min_spec_replacement(spec, max_k=k)
            if bf["min_states"] != k:
                brute_mismatch += 1
            has_dc = any(
                spec.output[(s, a)] == DC or spec.transition[(s, a)] == DC
                for s in spec.states
                for a in spec.inputs
            )
            if not has_dc and k != q:
                nodc_gaps += 1
        canonical_forms = {_canonical_gap_signature(s) for s in gap_specs}
        report[f"n{n}_{'freeT' if include_dc else 'totalT'}"] = {
            "spec_count": len(specs),
            "strict_cover_beats_partition_gaps": gaps,
            "gap_canonical_forms_under_state_relabeling": len(canonical_forms),
            "no_dc_gaps": nodc_gaps,
            "cover_bruteforce_min_mismatches": brute_mismatch,
            "partition_below_cover_violations": partition_violations,
            "constructed_replacement_invalid": replacement_invalid,
        }
        if gaps and n == 3 and not include_dc:
            report["n3_totalT_gap_machines"] = [
                {
                    "transition": {str(k): v for k, v in s.transition.items()},
                    "output": {
                        str(k): ("DC" if v == DC else v) for k, v in s.output.items()
                    },
                }
                for s in gap_specs
            ]
    return report


# ---------------------------------------------------------------------------
# Empty/full sanity limits
# ---------------------------------------------------------------------------


def _all_small_regions_n2() -> list[MealyMachine]:
    regions = []
    states = (0, 1)
    inputs = ("a",)
    outputs = (0, 1)
    initial = (0, 1)
    for tr in product(range(2), repeat=2):
        for ot in product(outputs, repeat=2):
            regions.append(
                MealyMachine(
                    name=f"R2_{len(regions)}",
                    states=states,
                    inputs=inputs,
                    outputs=outputs,
                    transition={(0, "a"): tr[0], (1, "a"): tr[1]},
                    output={(0, "a"): ot[0], (1, "a"): ot[1]},
                    initial=initial,
                )
            )
    return regions


def sanity_limits() -> dict[str, Any]:
    regions = _all_small_regions_n2()
    full_failures = 0
    empty_failures = 0
    empty_region_quotient_values = []
    full_records = []
    for R in regions:
        E_full = PartialObservationContext(
            name="E_full", allowed_inputs=("a",), observation_map={0: 0, 1: 1}
        )
        E_empty = PartialObservationContext(
            name="E_empty", allowed_inputs=("a",), observation_map={0: DC, 1: DC}
        )
        ordm = ordinary_mealy_minimization(R)
        spec_f = induced_spec(R, E_full)
        kf = min_closed_cover(spec_f)["min_states"]
        qf = min_partition_quotient(spec_f)["min_states"]
        qrf = min_quotient_of_region(R, E_full)["min_reachable_states"]
        rep_f = context_replacement_from_cover(
            R, E_full, spec_f, min_closed_cover(spec_f)["covers"][0]
        )
        if not (
            kf == qf == qrf == ordm["state_count"]
            and rep_f["ok"]
            and context_is_full_observation(R, E_full)
        ):
            full_failures += 1
        spec_e = induced_spec(R, E_empty)
        mcc_e = min_closed_cover(spec_e)
        ke = mcc_e["min_states"]
        qe = min_partition_quotient(spec_e)["min_states"]
        rep_e = context_replacement_from_cover(R, E_empty, spec_e, mcc_e["covers"][0])
        qre = min_quotient_of_region(R, E_empty)["min_reachable_states"]
        empty_region_quotient_values.append(qre)
        if not (
            ke == 1
            and mcc_e["min_bits"] == 0
            and qe == 1
            and rep_e["ok"]
            and rep_e["reachable_replacement_states"] == 1
            and context_is_empty_observation(R, E_empty)
        ):
            empty_failures += 1
    # Zero-interaction context: no allowed inputs, single initial state.
    R0 = MealyMachine(
        name="R_zero_interaction",
        states=(0, 1),
        inputs=("a",),
        outputs=(0, 1),
        transition={(0, "a"): 0, (1, "a"): 1},
        output={(0, "a"): 0, (1, "a"): 1},
        initial=(0,),
    )
    E0 = PartialObservationContext(
        name="E_zero_interaction",
        allowed_inputs=(),
        observation_map={0: 0, 1: 1},
    )
    spec0 = induced_spec(R0, E0)
    mcc0 = min_closed_cover(spec0)
    rep0 = context_replacement_from_cover(R0, E0, spec0, mcc0["covers"][0])
    zero_interaction = {
        "induced_states": spec0.states,
        "induced_inputs": spec0.inputs,
        "min_closed_cover_states": mcc0["min_states"],
        "min_closed_cover_bits": mcc0["min_bits"],
        "min_partition_quotient_states": min_partition_quotient(spec0)["min_states"],
        "min_quotient_of_region_reachable_states": min_quotient_of_region(R0, E0)[
            "min_reachable_states"
        ],
        "replacement_ok": rep0["ok"],
        "replacement_reachable_states": rep0["reachable_replacement_states"],
    }
    return {
        "full_observation": {
            "region_count": len(regions),
            "failures": full_failures,
            "rule": "min_closed_cover == min_partition_quotient == min_quotient_of_region == ordinary_mealy_minimization",
        },
        "empty_observation": {
            "region_count": len(regions),
            "failures": empty_failures,
            "arbitrary_replacement_states": 1,
            "arbitrary_replacement_bits": 0,
            "region_quotient_reachable_values": sorted(set(empty_region_quotient_values)),
        },
        "zero_interaction": zero_interaction,
    }
