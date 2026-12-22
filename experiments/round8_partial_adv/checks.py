"""Round 8 lane C4: independent adversarial check suite for target C.

Every check is an exact finite computation on bounded objects (no floats,
sampling, or timing claims).  Results are plain JSON-serialisable dicts.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Any, Hashable

from . import feedback as fb
from . import partial as pt
from . import clock as ck
from .core import (
    HIDDEN,
    Bus,
    InterfaceProcess,
    compose,
    observed_language,
    product_trace_formula,
    project_word,
    reachable_layers,
    state_cost_profile,
    trace_language,
)


# ---------------------------------------------------------------------------
# 1. Bus trace composition, projection and horizon conventions
# ---------------------------------------------------------------------------

def bus_trace_formula_check() -> dict[str, Any]:
    """Exhaustive small bus composition + observed-projection commutation."""
    alphabet = ("e0", "e1")
    processes = []
    for k in (1, 2):
        opts = [None] + list(range(k))
        for vals in product(opts, repeat=k * 2):
            trans = {}
            idx = 0
            for s in range(k):
                for e in alphabet:
                    v = vals[idx]
                    idx += 1
                    if v is not None:
                        trans[(s, e)] = v
            processes.append(
                InterfaceProcess(f"p{k}_{len(processes)}", tuple(range(k)), (0,), alphabet, trans)
            )

    layouts = [
        # shared identity on both events
        Bus(
            events=alphabet,
            projections=({e: e for e in alphabet}, {e: e for e in alphabet}),
        ),
        # P owns e0, Q owns e1
        Bus(events=alphabet, projections=({"e0": "e0"}, {"e1": "e1"})),
        # asymmetric: P sees both, Q sees only e1
        Bus(
            events=alphabet,
            projections=({e: e for e in alphabet}, {"e1": "e1"}),
        ),
    ]
    checks = 0
    mismatches = 0
    obs_checks = 0
    obs_mismatches = 0
    horizon = 2
    obs_maps = [
        {"e0": "E0", "e1": "E1"},
        {"e0": "E0", "e1": HIDDEN},
        {"e0": HIDDEN, "e1": HIDDEN},
        {"e0": "E", "e1": "E"},
    ]
    for layout in layouts:
        for p in processes:
            for q in processes:
                comp = compose((p, q), layout)
                lhs = trace_language(comp, horizon)
                rhs = product_trace_formula((p, q), layout, horizon)
                checks += 1
                if lhs != rhs:
                    mismatches += 1
                # Observation commutes with composition: project trace words.
                for obs in obs_maps:
                    obs_lhs = {project_word(w, obs) for w in lhs}
                    obs_rhs = {project_word(w, obs) for w in rhs}
                    obs_checks += 1
                    if obs_lhs != obs_rhs:
                        obs_mismatches += 1
    return {
        "processes": len(processes),
        "layouts": len(layouts),
        "trace_formula_checks": checks,
        "trace_formula_mismatches": mismatches,
        "observed_commutation_checks": obs_checks,
        "observed_commutation_mismatches": obs_mismatches,
    }


# ---------------------------------------------------------------------------
# 2. Observation congruence, fine partner, and horizon conventions
# ---------------------------------------------------------------------------

def observation_congruence_boundaries() -> dict[str, Any]:
    """Counterexample: local observed-trace equality fails with hidden-shared partner."""
    # P and P' have the same observed trace language under obs_region, but
    # P enables hidden event h and P' does not.  Partner Q observes h.
    p = InterfaceProcess(
        "P_with_hidden_h",
        (0,),
        (0,),
        ("h", "a"),
        {(0, "h"): 0, (0, "a"): 0},
    )
    p_no = InterfaceProcess(
        "P_without_hidden_h",
        (0,),
        (0,),
        ("h", "a"),
        {(0, "a"): 0},
    )
    obs_region = {"h": HIDDEN, "a": "A"}
    h = 2
    eq_local = observed_language(p, h, obs_region) == observed_language(
        p_no, h, obs_region
    )

    q = InterfaceProcess(
        "Q_sees_h",
        (0, 1),
        (0,),
        ("h", "o"),
        {(0, "h"): 1, (1, "o"): 1},
    )
    bus = Bus(
        events=("h", "a", "o"),
        projections=(
            {"h": "h", "a": "a"},
            {"h": "h", "o": "o"},
        ),
    )
    global_obs = {"h": HIDDEN, "a": "A", "o": "O"}
    prod_p = compose((p, q), bus)
    prod_no = compose((p_no, q), bus)
    prod_h = 3
    obs_p = observed_language(prod_p, prod_h, global_obs)
    obs_no = observed_language(prod_no, prod_h, global_obs)

    # Restricted-partner scan under global-event horizon: partner alphabet
    # uses only visible v and partner-local p (never hidden h).  The scan
    # records failures caused by hidden events consuming global-horizon budget.
    alphabet = ("v", "h")
    procs = []
    for k in (1, 2):
        opts = [None] + list(range(k))
        for vals in product(opts, repeat=k * 2):
            trans = {}
            idx = 0
            for s in range(k):
                for e in alphabet:
                    v = vals[idx]
                    idx += 1
                    if v is not None:
                        trans[(s, e)] = v
            procs.append(
                InterfaceProcess(f"p{k}_{len(procs)}", tuple(range(k)), (0,), alphabet, trans)
            )
    obs_vh = {"v": "V", "h": HIDDEN}
    groups: dict[tuple, list[InterfaceProcess]] = {}
    for pr in procs:
        key = tuple(sorted(observed_language(pr, h, obs_vh)))
        groups.setdefault(key, []).append(pr)
    # Select up to 3 representatives per observed-language class with
    # distinct raw trace languages to stress substitution.
    selected: list[tuple[InterfaceProcess, InterfaceProcess]] = []
    for key, members in groups.items():
        reps = []
        seen_raw = set()
        for pr in members:
            raw_key = tuple(sorted(trace_language(pr, h)))
            if raw_key in seen_raw:
                continue
            seen_raw.add(raw_key)
            reps.append(pr)
            if len(reps) >= 3:
                break
        for i in range(len(reps)):
            for j in range(i + 1, len(reps)):
                selected.append((reps[i], reps[j]))

    partner_alphabet = ("v", "p")
    partners = []
    for k in (1, 2):
        opts = [None] + list(range(k))
        for vals in product(opts, repeat=k * 2):
            trans = {}
            idx = 0
            for s in range(k):
                for e in partner_alphabet:
                    v = vals[idx]
                    idx += 1
                    if v is not None:
                        trans[(s, e)] = v
            partners.append(
                InterfaceProcess(f"q{k}_{len(partners)}", tuple(range(k)), (0,), partner_alphabet, trans)
            )
    restricted_checks = 0
    restricted_mismatches = 0
    restricted_obs = {"v": "V", "h": HIDDEN, "p": "P"}
    restricted_bus = Bus(
        events=("v", "h", "p"),
        projections=({"v": "v", "h": "h"}, {"v": "v", "p": "p"}),
    )
    for pr1, pr2 in selected:
        for qq in partners:
            c1 = compose((pr1, qq), restricted_bus)
            c2 = compose((pr2, qq), restricted_bus)
            l1 = observed_language(c1, h, restricted_obs)
            l2 = observed_language(c2, h, restricted_obs)
            restricted_checks += 1
            if l1 != l2:
                restricted_mismatches += 1

    # Explicit minimal restricted-partner counterexample under global horizon:
    # P1 needs one hidden h before emitting v; P2 emits v directly.  Both have
    # Obs_2 = {(), (V,)}.  Partner Q sees only v and a visible p, never h, yet
    # with global horizon 2 P1+q lacks V,P and P,V because h consumed budget.
    rp1 = InterfaceProcess(
        "RP1_hidden_before_v", (0, 1), (0,), ("v", "h"),
        {(0, "h"): 1, (1, "v"): 0},
    )
    rp2 = InterfaceProcess(
        "RP2_direct_v", (0, 1), (0,), ("v", "h"), {(0, "v"): 1}
    )
    rq = InterfaceProcess(
        "RQ_visible_vp", (0,), (0,), ("v", "p"),
        {(0, "v"): 0, (0, "p"): 0},
    )
    rbus = Bus(
        events=("v", "h", "p"),
        projections=({"v": "v", "h": "h"}, {"v": "v", "p": "p"}),
    )
    rp_obs = {"v": "V", "h": HIDDEN}
    rp_global_obs = {"v": "V", "h": HIDDEN, "p": "P"}
    rp_comp_equal = observed_language(rp1, h, rp_obs) == observed_language(
        rp2, h, rp_obs
    )
    rp_prod1 = observed_language(compose((rp1, rq), rbus), h, rp_global_obs)
    rp_prod2 = observed_language(compose((rp2, rq), rbus), h, rp_global_obs)
    # Under an observed-event horizon (not raw horizon), the raw-horizon-equal
    # pair already differs, because hidden h is free in P1.
    rp_obs_horizon1 = _observed_language_by_observed_length(rp1, h, rp_obs)
    rp_obs_horizon2 = _observed_language_by_observed_length(rp2, h, rp_obs)

    # Horizon-convention witness: raw horizon h=1 says both processes have
    # observed language {()}; observed-event horizon h=1 (allow unbounded raw
    # hidden events) distinguishes them because P can do hidden h then o.
    p_horizon = InterfaceProcess(
        "P_hidden_then_obs",
        (0, 1, 2),
        (0,),
        ("h", "o"),
        {(0, "h"): 1, (1, "o"): 2, (2, "o"): 2},
    )
    p_empty = InterfaceProcess("P_empty", (0,), (0,), ("h", "o"), {})
    obs_ho = {"h": HIDDEN, "o": "O"}
    raw_h1_equal = observed_language(p_horizon, 1, obs_ho) == observed_language(
        p_empty, 1, obs_ho
    )
    observed_horizon_lang_p = _observed_language_by_observed_length(
        p_horizon, 1, obs_ho
    )
    observed_horizon_lang_e = _observed_language_by_observed_length(
        p_empty, 1, obs_ho
    )

    return {
        "witness": {
            "local_observed_equal": eq_local,
            "local_observed_language": sorted(map(tuple, observed_language(p, h, obs_region))),
            "product_with_hidden_partner_P": sorted(obs_p),
            "product_with_hidden_partner_P_no_h": sorted(obs_no),
            "product_observed_differs": obs_p != obs_no,
        },
        "global_horizon_restricted_partner_scan": {
            "observed_language_groups": len(groups),
            "selected_pairs": len(selected),
            "partners": len(partners),
            "checks": restricted_checks,
            "mismatches": restricted_mismatches,
            "minimal_witness": {
                "component_observed_equal": rp_comp_equal,
                "component_observed_language": sorted(
                    map(tuple, observed_language(rp1, h, rp_obs))
                ),
                "product_language_P1": sorted(map(tuple, rp_prod1)),
                "product_language_P2": sorted(map(tuple, rp_prod2)),
                "product_observed_differs": rp_prod1 != rp_prod2,
                "observed_horizon_2_language_P1": sorted(rp_obs_horizon1),
                "observed_horizon_2_language_P2": sorted(rp_obs_horizon2),
                "observed_horizon_differs_for_raw_horizon_pair": rp_obs_horizon1
                != rp_obs_horizon2,
            },
        },
        "horizon_convention": {
            "raw_horizon_1_languages_equal": raw_h1_equal,
            "raw_horizon_1_language": sorted(
                map(tuple, observed_language(p_horizon, 1, obs_ho))
            ),
            "observed_horizon_1_language_P": sorted(
                observed_horizon_lang_p
            ),
            "observed_horizon_1_language_empty": sorted(
                observed_horizon_lang_e
            ),
            "observed_horizon_differs": observed_horizon_lang_p
            != observed_horizon_lang_e,
        },
    }


def _observed_language_by_observed_length(
    proc: InterfaceProcess,
    max_observed: int,
    obs: dict,
) -> set[tuple[Any, ...]]:
    """Observed words reachable with at most max_observed visible events.

    Hidden events may occur arbitrarily but process state space is finite;
    BFS over (state, observed_word) with observed length bounded.
    """
    from collections import deque

    start = {((), s) for s in proc.initial}
    seen = set(start)
    dq = deque(start)
    out = {()}
    while dq:
        word, s = dq.popleft()
        for e in proc.enabled(s):
            label = obs[e]
            nw = word if label is HIDDEN else word + (label,)
            if len(nw) > max_observed:
                continue
            ns = proc.transition[(s, e)]
            out.add(nw)
            if (nw, ns) not in seen:
                seen.add((nw, ns))
                dq.append((nw, ns))
    return out


# ---------------------------------------------------------------------------
# 3. Observed-language quotient can fail to be right-congruent
# ---------------------------------------------------------------------------

def hidden_observation_quotient_witness() -> dict[str, Any]:
    """Three-state witness: states 1 and 2 have equal observed language but
    their hidden-event h transitions target non-equivalent states (2 vs 0)."""
    p = InterfaceProcess(
        "observed_quotient_counterexample",
        (0, 1, 2),
        (1,),
        ("o", "h"),
        {(1, "h"): 2, (2, "o"): 0, (2, "h"): 0},
    )
    obs = {"o": "O", "h": HIDDEN}
    h = 4
    obs_lang = {
        s: sorted(map(tuple, observed_language(p, h, obs, (s,))))
        for s in p.states
    }
    layers = [sorted(layer) for layer in reachable_layers(p, 3)]
    # Observed-language classes of reachable states
    classes: dict[tuple, list[int]] = {}
    for s in p.states:
        classes.setdefault(tuple(obs_lang[s]), []).append(s)
    # Hidden transition well-definedness on class {1,2}
    h_from_1 = p.transition.get((1, "h"))
    h_from_2 = p.transition.get((2, "h"))
    well_defined_h = (
        h_from_1 is not None
        and h_from_2 is not None
        and tuple(obs_lang[h_from_1]) == tuple(obs_lang[h_from_2])
    )

    # Minimum arbitrary replacement states for target observed language
    # {(), ('O',)} at horizon 2.  Enumerate 1-state processes on same alphabet.
    target = {(), ("O",)}
    one_state = []
    opts = [None, 0]  # k=1
    for vals in product(opts, repeat=2):
        trans = {}
        idx = 0
        for s in (0,):
            for e in ("o", "h"):
                v = vals[idx]
                idx += 1
                if v is not None:
                    trans[(s, e)] = v
        cand = InterfaceProcess("one_state", (0,), (0,), ("o", "h"), trans)
        one_state.append((trans, observed_language(cand, 2, obs)))
    hits_1 = [ov for _t, ov in one_state if ov == target]
    cand2 = InterfaceProcess(
        "two_state_replacement",
        (0, 1),
        (0,),
        ("o", "h"),
        {(0, "o"): 1},
    )
    cand2_lang = observed_language(cand2, 2, obs)
    return {
        "reachable_layers": layers,
        "observed_languages_by_state": {str(s): v for s, v in obs_lang.items()},
        "observed_classes": {repr(k): v for k, v in classes.items()},
        "hidden_transition_targets": {"from1": h_from_1, "from2": h_from_2},
        "hidden_transition_well_defined_on_merged_class": well_defined_h,
        "target_language_horizon2": sorted(target),
        "one_state_replacements_tested": len(one_state),
        "one_state_replacements_matching": len(hits_1),
        "two_state_replacement_language": sorted(map(tuple, cand2_lang)),
        "two_state_matches": cand2_lang == target,
    }


# ---------------------------------------------------------------------------
# 4. Fresh partial/don't-care closed cover scan (S3 etc.)
# ---------------------------------------------------------------------------

def partial_cover_scan() -> dict[str, Any]:
    """Fresh S3 witness and exhaustive n=2,3 total/free-transition scans."""
    s3 = pt.PartialSpec(
        name="S3",
        states=(0, 1, 2),
        inputs=("a",),
        transition={(0, "a"): 0, (1, "a"): 2, (2, "a"): 1},
        output={(0, "a"): pt.DC, (1, "a"): 0, (2, "a"): 1},
        initial=(0, 1),
    )
    comp = pt.compatibility(s3)
    cover = pt.min_closed_cover(s3)
    part = pt.min_partition_congruence(s3)
    brute = pt.brute_force_min_states_partial(s3, horizon=4, max_states=2)

    # n=2 scans
    def scan(n: int, free_transitions: bool) -> dict[str, Any]:
        states = tuple(range(n))
        inp = ("a",)
        # Free transitions allow a DC successor entry as well as 0..n-1.
        trans_choices = tuple(range(n)) + ((pt.DC,) if free_transitions else ())
        out_vals = (0, 1, pt.DC)
        total = 0
        gaps = []
        cover_bits = {}
        part_bits = {}
        for tv in product(trans_choices, repeat=n):
            trans = {(s, "a"): tv[s] for s in states}
            for ov in product(out_vals, repeat=n):
                spec = pt.PartialSpec(
                    f"scan_{n}",
                    states,
                    inp,
                    trans,
                    {(s, "a"): ov[s] for s in states},
                    states,
                )
                total += 1
                c = pt.min_closed_cover(spec)["blocks"]
                p = pt.min_partition_congruence(spec)["blocks"]
                cover_bits[c] = cover_bits.get(c, 0) + 1
                part_bits[p] = part_bits.get(p, 0) + 1
                if c < p:
                    gaps.append((tv, ov, c, p))
        return {
            "n": n,
            "total_specs": total,
            "gaps": len(gaps),
            "gap_examples": gaps[:8],
            "cover_blocks_histogram": {str(k): v for k, v in sorted(cover_bits.items())},
            "partition_blocks_histogram": {str(k): v for k, v in sorted(part_bits.items())},
        }

    n2_total = scan(2, False)
    n2_free = scan(2, True)
    n3_total = scan(3, False)
    n3_free = scan(3, True)

    # Verify all n=3 total-transition gaps are isomorphic to S3 (one DC output,
    # one state with output DC; transitions permuted).  S3 has transition tuple
    # (0,2,1) with outputs (DC,0,1).
    def isomorphism_class(tv, ov):
        # returns canonical key over state permutations
        best = None
        from itertools import permutations

        for perm in permutations(range(3)):
            inv = [0, 0, 0]
            for old, new in enumerate(perm):
                inv[new] = old
            new_tv = tuple(perm[tv[inv[s]]] for s in range(3))
            new_ov = tuple(ov[inv[s]] for s in range(3))
            key = (new_tv, new_ov)
            if best is None or key < best:
                best = key
        return best

    s3_key = isomorphism_class((0, 2, 1), (pt.DC, 0, 1))
    # Recompute n3 total-transition gaps with canonical keys (729 specs, fast).
    gap_keys = set()
    for tv in product(range(3), repeat=3):
        trans = {(s, "a"): tv[s] for s in range(3)}
        for ov in product((0, 1, pt.DC), repeat=3):
            spec = pt.PartialSpec(
                "scan", (0, 1, 2), ("a",), trans,
                {(s, "a"): ov[s] for s in range(3)}, (0, 1, 2),
            )
            c = pt.min_closed_cover(spec)["blocks"]
            p = pt.min_partition_congruence(spec)["blocks"]
            if c < p:
                gap_keys.add(isomorphism_class(tv, ov))
    return {
        "S3": {
            "compatibility": {
                f"{a}~{b}": comp[(a, b)] for a in s3.states for b in s3.states
            },
            "min_closed_cover": cover,
            "min_partition_congruence": part,
            "brute_force": brute,
            "cover_gap_states": cover["blocks"],
            "partition_gap_states": part["blocks"],
            "bits_cover": cover["bits"],
            "bits_partition": part["bits"],
        },
        "n2_total_transition_scan": n2_total,
        "n2_free_transition_scan": n2_free,
        "n3_total_transition_scan": n3_total,
        "n3_free_transition_scan": n3_free,
        "n3_total_gap_isomorphism_classes": len(gap_keys),
        "n3_total_gaps_all_S3": gap_keys == {s3_key},
    }


# ---------------------------------------------------------------------------
# 5. Time-indexed DC observation vs static event observation
# ---------------------------------------------------------------------------

def time_indexed_vs_static_observation() -> dict[str, Any]:
    """Round-6 style DC/identity schedule is not a static event observation map."""
    outputs = (0, 1, 2)
    source = pt.ScheduleMealy(
        "R_0_then_1",
        states=(0, 1),
        inputs=("a",),
        outputs=outputs,
        initial=(0,),
        transition={(0, "a"): 1, (1, "a"): 1},
        output={(0, "a"): 0, (1, "a"): 1},
    )
    # Time-indexed schedule: t=0 wildcard DC; t=1 identity.
    schedule = (
        {b: pt.DC for b in outputs},
        {b: b for b in outputs},
    )
    one_states = pt.enumerate_one_state_mealy(("a",), outputs)
    time_valid_one_state = []
    for cand in one_states:
        res = pt.schedule_valid_replacement(
            source, cand, {0: 0}, schedule
        )
        if res["ok"]:
            time_valid_one_state.append(cand.output[(0, "a")])
    # Note enumerate_one_state_mealy always has initial (0,), same singleton.

    # 2-state candidate emitting (2,1): state0 output2 -> state1 output1 self-loop
    cand_21 = pt.ScheduleMealy(
        "cand_2_then_1",
        states=(0, 1),
        inputs=("a",),
        outputs=outputs,
        initial=(0,),
        transition={(0, "a"): 1, (1, "a"): 1},
        output={(0, "a"): 2, (1, "a"): 1},
    )

    def time_valid(cand: pt.ScheduleMealy) -> bool:
        return pt.schedule_valid_replacement(source, cand, {0: 0}, schedule)["ok"]

    time_pattern = {
        "const0": time_valid(one_states[0]),
        "const1": time_valid(one_states[1]),
        "const2": time_valid(one_states[2]),
        "seq_2_1": time_valid(cand_21),
    }

    static_maps = pt.all_static_symbol_maps(outputs)
    static_relation_matches = []
    static_min_state_by_one_valid = {"one_state_possible": 0, "needs_two_or_more": 0}
    identity_map = {b: b for b in outputs}
    identity_result = None
    # Also evaluate the canonical injective map pattern (all outputs distinct).
    injective_maps = [
        obs for obs in static_maps if len(set(obs.values())) == len(outputs)
    ]
    for obs in static_maps:
        valid_consts = {}
        for i, b in enumerate(outputs):
            valid_consts[b] = pt.static_map_valid_replacement(
                source, one_states[i], {0: 0}, 2, obs
            )["ok"]
        seq_valid = pt.static_map_valid_replacement(
            source, cand_21, {0: 0}, 2, obs
        )["ok"]
        pattern = {
            "const0": valid_consts[0],
            "const1": valid_consts[1],
            "const2": valid_consts[2],
            "seq_2_1": seq_valid,
        }
        if any(valid_consts.values()):
            static_min_state_by_one_valid["one_state_possible"] += 1
        else:
            static_min_state_by_one_valid["needs_two_or_more"] += 1
        if pattern == time_pattern:
            static_relation_matches.append(obs)
    # Evaluate the identity map explicitly (raw outputs observed injectively).
    valid_consts_id = {
        b: pt.static_map_valid_replacement(
            source, one_states[i], {0: 0}, 2, identity_map
        )["ok"]
        for i, b in enumerate(outputs)
    }
    seq_valid_id = pt.static_map_valid_replacement(
        source, cand_21, {0: 0}, 2, identity_map
    )["ok"]
    identity_result = {
        "one_state_valid": {str(k): v for k, v in valid_consts_id.items()},
        "seq_2_1_valid": seq_valid_id,
        "min_states": 1 if any(valid_consts_id.values()) else 2,
    }
    # For identity map source itself 2 states is valid; verify.
    identity_source_valid = pt.static_map_valid_replacement(
        source, source, {0: 0}, 2, identity_map
    )["ok"]

    return {
        "source_raw_trace_input_aa": list(pt.schedule_output_trace(source, 0, ("a", "a"))),
        "time_indexed_one_state_valid_outputs": time_valid_one_state,
        "time_indexed_min_states": 1 if time_valid_one_state else 2,
        "time_validity_pattern": time_pattern,
        "static_maps_considered": len(static_maps),
        "injective_static_maps_considered": len(injective_maps),
        "static_maps_matching_time_validity_pattern": len(static_relation_matches),
        "static_identity_map": identity_result,
        "static_identity_source_2_state_valid": identity_source_valid,
        "static_min_state_histogram": static_min_state_by_one_valid,
    }


# ---------------------------------------------------------------------------
# 6. Initial sets: union-language vs per-initial correspondence
# ---------------------------------------------------------------------------

def finite_horizon_cycle_reuse_check() -> dict[str, Any]:
    """Finite horizon lets a cyclic replacement beat state-level residual classes.

    Source chain 0 -o-> 1 -o-> 2 (then blocked), initial {0}, total
    observation, horizon 2: observed language {(), (O,), (O,O)}.  The naive
    per-state residual languages up to horizon 2 are all distinct (3 classes),
    while a 1-state self-loop on o matches the horizon-2 trace language
    exactly (0 bits).  At horizon 3 the same 1-state loop overproduces OOO,
    so the minimum is horizon-dependent and must be defined at the situation
    (layer, state) level, not by source-state presentation.
    """
    source = InterfaceProcess(
        "R_chain_o_o",
        (0, 1, 2),
        (0,),
        ("o",),
        {(0, "o"): 1, (1, "o"): 2},
    )
    obs = {"o": "O"}
    naive_state_classes = {
        s: sorted(map(tuple, observed_language(source, 2, obs, (s,))))
        for s in source.states
    }
    naive_class_count = len({tuple(v) for v in naive_state_classes.values()})
    loop = InterfaceProcess(
        "one_state_loop", (0,), (0,), ("o",), {(0, "o"): 0}
    )
    target_h2 = observed_language(source, 2, obs)
    loop_h2 = observed_language(loop, 2, obs)
    source_h3 = observed_language(source, 3, obs)
    loop_h3 = observed_language(loop, 3, obs)
    # Situation-level residual counts (layers 0,1; terminal layer excluded).
    # Vertex (0,0) needs output O and successor (1,1); vertex (1,1) needs output
    # O and terminal wildcard; one block merges both -> 1 state.
    return {
        "horizon2_target": sorted(map(tuple, target_h2)),
        "naive_state_residual_count": naive_class_count,
        "naive_state_residuals": {
            str(s): v for s, v in naive_state_classes.items()
        },
        "one_state_loop_horizon2": sorted(map(tuple, loop_h2)),
        "one_state_loop_matches_horizon2": loop_h2 == target_h2,
        "one_state_loop_cost": state_cost_profile(loop, 2),
        "source_horizon3": sorted(map(tuple, source_h3)),
        "loop_horizon3": sorted(map(tuple, loop_h3)),
        "one_state_loop_fails_horizon3": loop_h3 != source_h3,
    }


def initial_sets_union_vs_per_initial() -> dict[str, Any]:
    """Union trace equality accepts a 1-state nondeterministic replacement that
    fails per-initial equality; per-initial correspondence needs 2 states."""
    source = InterfaceProcess(
        "R_two_modes",
        (0, 1),
        (0, 1),
        ("o0", "o1"),
        {(0, "o0"): 0, (1, "o1"): 1},
    )
    obs = {"o0": "O0", "o1": "O1"}
    h = 1
    source_union = observed_language(source, h, obs)
    source_per_initial = {
        s: observed_language(source, h, obs, (s,)) for s in source.initial
    }
    # 1-state nondeterministic replacement enabling both output events.
    m1 = InterfaceProcess(
        "M1_one_state",
        (0,),
        (0,),
        ("o0", "o1"),
        {(0, "o0"): 0, (0, "o1"): 0},
    )
    m1_union = observed_language(m1, h, obs)
    m1_from0 = observed_language(m1, h, obs, (0,))
    # 2-state replacement matching per-initial behavior with correspondence.
    m2 = InterfaceProcess(
        "M2_two_states",
        (0, 1),
        (0, 1),
        ("o0", "o1"),
        {(0, "o0"): 0, (1, "o1"): 1},
    )
    m2_lang0 = observed_language(m2, h, obs, (0,))
    m2_lang1 = observed_language(m2, h, obs, (1,))
    # Exhaustive 1-state processes on the same alphabet with initial set {0}.
    opts = [None, 0]
    one_state_processes = []
    for vals in product(opts, repeat=2):
        trans = {}
        for e, v in zip(("o0", "o1"), vals):
            if v is not None:
                trans[(0, e)] = v
        one_state_processes.append(
            InterfaceProcess("c", (0,), (0,), ("o0", "o1"), trans)
        )
    per_initial_one_state_hits = 0
    for cand in one_state_processes:
        lang = observed_language(cand, h, obs, (0,))
        if lang == source_per_initial[0] and lang == source_per_initial[1]:
            per_initial_one_state_hits += 1
    return {
        "source_union_language": sorted(map(tuple, source_union)),
        "source_per_initial_languages": {
            str(k): sorted(map(tuple, v)) for k, v in source_per_initial.items()
        },
        "M1_union_matches": m1_union == source_union,
        "M1_language_from_single_initial": sorted(map(tuple, m1_from0)),
        "M1_per_initial_fails_both": (
            m1_from0 != source_per_initial[0]
            and m1_from0 != source_per_initial[1]
        ),
        "M1_cost": state_cost_profile(m1, h),
        "M2_per_initial_matches": (
            m2_lang0 == source_per_initial[0]
            and m2_lang1 == source_per_initial[1]
        ),
        "M2_cost": state_cost_profile(m2, h),
        "one_state_processes": len(one_state_processes),
        "one_state_per_initial_hits": per_initial_one_state_hits,
        "union_min_states": 1,
        "per_initial_min_states": 2,
    }


# ---------------------------------------------------------------------------
# 7. Exact pointwise vs distributional equality
# ---------------------------------------------------------------------------

def exact_vs_distributional() -> dict[str, Any]:
    """Exact fractions: marginal equality vs joint trace distribution, and
    zero-weight initial states."""
    # Regions A (constant bit per initial) and B (alternating bit).
    # Alphabet events encode observed symbols o0, o1; no inputs (singleton
    # event choice per state).
    a_proc = InterfaceProcess(
        "A_constant",
        (0, 1),
        (0, 1),
        ("o0", "o1"),
        {(0, "o0"): 0, (1, "o1"): 1},
    )
    b_proc = InterfaceProcess(
        "B_alternating",
        (0, 1),
        (0, 1),
        ("o0", "o1"),
        {(0, "o0"): 1, (1, "o1"): 0},
    )
    obs = {"o0": "0", "o1": "1"}

    def unique_word(proc: InterfaceProcess, s0: Any, length: int) -> tuple:
        word = ()
        s = s0
        for _ in range(length):
            enabled = proc.enabled(s)
            if len(enabled) != 1:
                raise ValueError("expected deterministic unique event")
            e = enabled[0]
            word += (e,)
            s = proc.transition[(s, e)]
        return word

    def trace_distribution(
        proc: InterfaceProcess,
        length: int,
        weights: dict[Hashable, Fraction] | None = None,
    ) -> dict[tuple, Fraction]:
        dist: dict[tuple, Fraction] = {}
        if weights is None:
            weights = {
                s0: Fraction(1, len(proc.initial)) for s0 in proc.initial
            }
        for s0, w in weights.items():
            if w == 0:
                continue
            word = unique_word(proc, s0, length)
            obs_word = tuple(obs[e] for e in word)
            dist[obs_word] = dist.get(obs_word, Fraction(0)) + w
        return dist

    def per_step_marginals(proc, steps):
        return [
            {
                sym: sum(
                    (p for word, p in trace_distribution(proc, steps).items() if word[t] == sym),
                    Fraction(0),
                )
                for sym in ("0", "1")
            }
            for t in range(steps)
        ]

    steps = 2
    dist_a = trace_distribution(a_proc, steps)
    dist_b = trace_distribution(b_proc, steps)
    marg_a = per_step_marginals(a_proc, steps)
    marg_b = per_step_marginals(b_proc, steps)

    # Partner statistic z = 1 iff first two observed symbols equal (feedback
    # style observer of the two-step trace).
    def equality_stat_dist(dist):
        out = {0: Fraction(0), 1: Fraction(0)}
        for word, p in dist.items():
            z = 1 if word[0] == word[1] else 0
            out[z] += p
        return {str(k): str(v) for k, v in out.items()}

    # Zero-weight initial-state witness.
    r = InterfaceProcess(
        "R_zero_weight_mode",
        (0, 1),
        (0, 1),
        ("o0", "o1"),
        {(0, "o0"): 0, (1, "o1"): 1},
    )
    state_weights = {0: Fraction(1), 1: Fraction(0)}
    m0 = InterfaceProcess(
        "M0_one_state",
        (0,),
        (0,),
        ("o0", "o1"),
        {(0, "o0"): 0},
    )
    h = 1
    source_weighted_dist = trace_distribution(r, 1, state_weights)
    dist_support_m0 = trace_distribution(m0, 1)
    source_per_initial = {
        s: sorted(map(tuple, observed_language(r, h, obs, (s,)))) for s in r.initial
    }
    # One-state per-initial hits (same alphabet) count.
    opts = [None, 0]
    hits = 0
    tested = 0
    for vals in product(opts, repeat=2):
        trans = {}
        for e, v in zip(("o0", "o1"), vals):
            if v is not None:
                trans[(0, e)] = v
        cand = InterfaceProcess("c", (0,), (0,), ("o0", "o1"), trans)
        tested += 1
        lang = observed_language(cand, h, obs, (0,))
        if all(lang == source_per_initial[s] for s in r.initial):
            hits += 1
    return {
        "uniform_two_mode": {
            "A_trace_distribution": {str(k): str(v) for k, v in dist_a.items()},
            "B_trace_distribution": {str(k): str(v) for k, v in dist_b.items()},
            "trace_distributions_equal": dist_a == dist_b,
            "A_per_step_marginals": [
                {k: str(v) for k, v in m.items()} for m in marg_a
            ],
            "B_per_step_marginals": [
                {k: str(v) for k, v in m.items()} for m in marg_b
            ],
            "per_step_marginals_equal": marg_a == marg_b,
            "A_equality_stat": equality_stat_dist(dist_a),
            "B_equality_stat": equality_stat_dist(dist_b),
            "equality_stat_differs": equality_stat_dist(dist_a)
            != equality_stat_dist(dist_b),
        },
        "zero_weight_mode": {
            "weights": {str(k): str(v) for k, v in state_weights.items()},
            "source_weighted_distribution_at_1": {
                str(k): str(v) for k, v in source_weighted_dist.items()
            },
            "source_per_initial_languages": source_per_initial,
            "M0_distribution_at_1": {
                str(k): str(v) for k, v in dist_support_m0.items()
            },
            "M0_matches_zero_weight_distribution": dist_support_m0
            == source_weighted_dist,
            "M0_cost": state_cost_profile(m0, 1),
            "one_state_per_initial_hits": hits,
            "one_state_tested": tested,
            "exact_per_initial_min_states": 2,
            "distributional_min_states": 1,
        },
    }


# ---------------------------------------------------------------------------
# 8. Feedback well-definedness / non-uniqueness
# ---------------------------------------------------------------------------

def feedback_well_definedness() -> dict[str, Any]:
    table = fb.pair_feedback_table()
    obs = fb.observation_well_definedness()
    cycle = fb.three_cycle_pairwise_vs_global()
    delayed = fb.delayed_feedback_trajectories(4)
    bus_vs_fix = fb.event_bus_vs_fixpoint_semantics(3)
    det = fb.event_bus_determinism_check()
    return {
        "pair_feedback_table": {
            "pairs": table["pairs"],
            "count_histogram": {str(k): v for k, v in table["count_histogram"].items()},
            "nonunique": table["nonunique"],
            "unsatisfiable": table["unsatisfiable"],
        },
        "observation_well_definedness": obs,
        "pairwise_vs_global": cycle,
        "delayed_feedback": delayed,
        "event_bus_vs_fixpoint": bus_vs_fix,
        "event_bus_determinism": det,
    }


# ---------------------------------------------------------------------------
# 9. Clock / phase / bare tick
# ---------------------------------------------------------------------------

def clock_phase_checks() -> dict[str, Any]:
    return {
        "phase_clock_cost_table": ck.phase_clock_cost_table(8),
        "min_acyclic_source_T1": ck.search_min_acyclic_phase_source(1, max_states=3),
        "min_acyclic_source_T2": ck.search_min_acyclic_phase_source(2, max_states=3),
        "min_acyclic_source_T3_bounded": ck.search_min_acyclic_phase_source(3, max_states=2),
        "phase_partial_observation_witness": ck.phase_partial_observation_witness(),
        "hidden_tick_bounded_search": ck.hidden_tick_bounded_search(3),
        "bare_tick_relabeling": ck.bare_tick_relabeling_check(),
    }


# ---------------------------------------------------------------------------
# Aggregate
# ---------------------------------------------------------------------------

def run_all_checks() -> dict[str, Any]:
    return {
        "bus_trace_formula": bus_trace_formula_check(),
        "observation_congruence_boundaries": observation_congruence_boundaries(),
        "hidden_observation_quotient": hidden_observation_quotient_witness(),
        "partial_cover_scan": partial_cover_scan(),
        "time_indexed_vs_static_observation": time_indexed_vs_static_observation(),
        "finite_horizon_cycle_reuse": finite_horizon_cycle_reuse_check(),
        "initial_sets_union_vs_per_initial": initial_sets_union_vs_per_initial(),
        "exact_vs_distributional": exact_vs_distributional(),
        "feedback_well_definedness": feedback_well_definedness(),
        "clock_phase_checks": clock_phase_checks(),
    }
