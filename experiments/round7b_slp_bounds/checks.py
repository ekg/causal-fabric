"""Bounded exact verification batteries for Round-7B lane 5."""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List, Sequence, Tuple

from experiments.round6_query_bounds.core import (
    SLP1Builder,
    ca_simulate_ring_grid,
    slp1_expand,
    slp1_from_word,
    slp1_left_fold,
)

from . import examples as ex
from .core import (
    additive_kernel,
    additive_query_from_slp,
    ca_cone_batch_from_slp,
    cone_batch_formula,
    cone_required_level_sets,
    dependency_coefficients,
    essential_variables_from_table,
    is_power_of_two,
    node_depth_array,
    point_query_census,
    point_query_visit_count,
    rule102_expected_offsets,
    rule150_period,
    rule90_expected_offsets,
    simulate_rule_ring_table,
    slp1_depth,
    visit_sum_from_occurrences,
    window_cover_bounds,
    window_cover_details,
)


def _min_path_depth(slp: SLP1Builder) -> List[int]:
    out = [0] * len(slp.nodes)
    for node in slp.nodes:
        if node.op == "bit":
            out[node.id] = 1
        else:
            out[node.id] = 1 + min(out[node.left], out[node.right])
    return out


def check_window_cover_battery() -> Dict[str, Any]:
    failures: List[str] = []
    words_checked = 0
    intervals_checked = 0
    for n in range(1, 8):
        for word in product((0, 1), repeat=n):
            for kind, slp in (
                ("dyadic", slp1_from_word(word)),
                ("left_fold", slp1_left_fold(word)),
            ):
                depth = slp1_depth(slp)
                bounds = window_cover_bounds(depth)
                full = slp1_expand(slp, max_len=256)
                cache: Dict[int, Tuple[int, ...]] = {}
                for start in range(n):
                    for L in range(1, n - start + 1):
                        detail = window_cover_details(
                            slp, start, L, full=full, expand_cache=cache
                        )
                        if not detail["matches_expansion"]:
                            failures.append(
                                f"bits mismatch {kind} n={n} s={start} L={L}"
                            )
                        if detail["cover_size"] != len(detail["cover_nodes"]):
                            failures.append(f"cover count {kind} n={n}")
                        if detail["visits"] != detail["partial_nodes"] + detail["cover_size"]:
                            failures.append(f"visit decomposition {kind} n={n}")
                        if L == n:
                            if detail["cover_size"] != 1 or detail["visits"] != 1:
                                failures.append(f"whole interval {kind} n={n}")
                        elif start == 0 or start + L == n:
                            if detail["cover_size"] > bounds["prefix_cover"]:
                                failures.append(f"prefix cover bound {kind} n={n}")
                            if detail["visits"] > bounds["prefix_visits"]:
                                failures.append(f"prefix visit bound {kind} n={n}")
                        else:
                            if detail["cover_size"] > bounds["max_cover"]:
                                failures.append(f"internal cover bound {kind} n={n}")
                            if detail["visits"] > bounds["max_visits"]:
                                failures.append(f"internal visit bound {kind} n={n}")
                        if detail["occurrence_total_record_reads"] < 0:
                            failures.append(f"occurrence reads negative {kind}")
                        if detail["memoized_total_record_reads"] < detail["visits"]:
                            failures.append(f"memoized reads below decomp {kind}")
                        intervals_checked += 1
                words_checked += 1
    # Doubling chain all intervals for g=1..8.
    chain_intervals = 0
    for g in range(1, 9):
        slp = ex.doubling_chain(g, bit=1)
        N = 1 << (g - 1)
        depth = slp1_depth(slp)
        bounds = window_cover_bounds(depth)
        full = slp1_expand(slp, max_len=256)
        cache = {}
        max_cover = 0
        max_visits = 0
        for start in range(N):
            for L in range(1, N - start + 1):
                detail = window_cover_details(
                    slp, start, L, full=full, expand_cache=cache
                )
                max_cover = max(max_cover, detail["cover_size"])
                max_visits = max(max_visits, detail["visits"])
                if not detail["matches_expansion"]:
                    failures.append(f"chain bits g={g}")
                if L == N:
                    if detail["visits"] != 1:
                        failures.append(f"chain whole visits g={g}")
                elif start == 0 or start + L == N:
                    if detail["cover_size"] > bounds["prefix_cover"]:
                        failures.append(f"chain prefix cover g={g}")
                    if detail["visits"] > bounds["prefix_visits"]:
                        failures.append(f"chain prefix visits g={g}")
                else:
                    if detail["cover_size"] > bounds["max_cover"]:
                        failures.append(f"chain internal cover g={g}")
                    if detail["visits"] > bounds["max_visits"]:
                        failures.append(f"chain internal visits g={g}")
                chain_intervals += 1
        expected_cover = 1 if g <= 2 else 2 * g - 4
        expected_visits = 1 if g == 1 else (2 if g == 2 else 4 * g - 7)
        if max_cover != expected_cover:
            failures.append(f"chain max cover g={g} got {max_cover}")
        if max_visits != expected_visits:
            failures.append(f"chain max visits g={g} got {max_visits}")
    return {
        "words_checked": words_checked,
        "intervals_checked": intervals_checked,
        "chain_intervals_checked": chain_intervals,
        "failure_count": len(failures),
        "failures": failures[:20],
    }


def check_visit_sum_identity_battery() -> Dict[str, Any]:
    failures: List[str] = []
    words_checked = 0
    queries_checked = 0
    for n in range(1, 7):
        for word in product((0, 1), repeat=n):
            for kind, slp in (
                ("dyadic", slp1_from_word(word)),
                ("left_fold", slp1_left_fold(word)),
            ):
                census = point_query_census(slp)
                if not census["identity_holds"]:
                    failures.append(f"identity {kind} n={n} word={word}")
                if census["max_visits"] != slp1_depth(slp):
                    failures.append(f"max visits != depth {kind} n={n}")
                min_paths = _min_path_depth(slp)
                if census["min_visits"] != min_paths[slp.root]:
                    failures.append(f"min visits != shortest path {kind} n={n}")
                if census["sum_visits"] != sum(census["visit_list"]):
                    failures.append(f"visit list sum {kind} n={n}")
                words_checked += 1
                queries_checked += n
    return {
        "words_checked": words_checked,
        "queries_checked": queries_checked,
        "failure_count": len(failures),
        "failures": failures[:20],
    }


def _enumerate_canonical_slps(g: int):
    """All canonical reachable hash-consed binary SLPs with exactly g nodes.

    Nodes are ordered terminals-first with at most one bit-0 and one bit-1
    record; cat nodes have unique (left,right) pairs and smaller child ids.
    """
    results = []
    for terms in (((0,),), ((1,),), ((0,), (1,))):
        t = len(terms)
        if t > g:
            continue
        nodes = list(terms)

        def rec(i: int, used: set) -> None:
            if i == g:
                reach = {g - 1}
                stack = [g - 1]
                while stack:
                    u = stack.pop()
                    nd = nodes[u]
                    if nd[0] == "cat":
                        for c in (nd[1], nd[2]):
                            if c not in reach:
                                reach.add(c)
                                stack.append(c)
                if len(reach) == g:
                    results.append(tuple(nodes))
                return
            for a in range(i):
                for b in range(i):
                    key = (a, b)
                    if key in used:
                        continue
                    used.add(key)
                    nodes.append(("cat", a, b))
                    rec(i + 1, used)
                    nodes.pop()
                    used.remove(key)

        rec(t, set())
    return results


def _builder_from_canonical(nodes) -> SLP1Builder:
    b = SLP1Builder()
    for nd in nodes:
        if nd[0] == "cat":
            nid = b.cat(nd[1], nd[2])
            if nid != len(b.nodes) - 1:
                raise AssertionError("canonical node id mismatch")
        else:
            nid = b.bit(nd[0])
            if nid != len(b.nodes) - 1:
                raise AssertionError("canonical terminal id mismatch")
    b.root = len(nodes) - 1
    return b


def check_exhaustive_slp_battery(max_g: int = 6, window_max_g: int = 6) -> Dict[str, Any]:
    failures: List[str] = []
    grammars_by_g: Dict[int, int] = {}
    total_grammars = 0
    total_queries = 0
    total_intervals = 0
    for g in range(1, max_g + 1):
        grammars = _enumerate_canonical_slps(g)
        grammars_by_g[g] = len(grammars)
        total_grammars += len(grammars)
        for nodes in grammars:
            slp = _builder_from_canonical(nodes)
            N = slp.nodes[slp.root].length
            depth = slp1_depth(slp)
            if N > (1 << (g - 1)):
                failures.append(f"N bound g={g}")
            if depth > g:
                failures.append(f"depth bound g={g}")
            census = point_query_census(slp, max_len=64)
            if not census["identity_holds"]:
                failures.append(f"identity g={g} nodes={nodes}")
            if census["min_visits"] != _min_path_depth(slp)[slp.root]:
                failures.append(f"min path g={g}")
            total_queries += N
            if g <= window_max_g:
                full = slp1_expand(slp, max_len=64)
                cache: Dict[int, Tuple[int, ...]] = {}
                bounds = window_cover_bounds(depth)
                for start in range(N):
                    for L in range(1, N - start + 1):
                        detail = window_cover_details(
                            slp, start, L, full=full, expand_cache=cache
                        )
                        if not detail["matches_expansion"]:
                            failures.append(f"window bits g={g} nodes={nodes}")
                        if L == N:
                            if detail["visits"] != 1:
                                failures.append(f"whole window g={g}")
                        elif start == 0 or start + L == N:
                            if detail["cover_size"] > bounds["prefix_cover"]:
                                failures.append(f"prefix cover g={g}")
                            if detail["visits"] > bounds["prefix_visits"]:
                                failures.append(f"prefix visits g={g}")
                        else:
                            if detail["cover_size"] > bounds["max_cover"]:
                                failures.append(f"internal cover g={g}")
                            if detail["visits"] > bounds["max_visits"]:
                                failures.append(f"internal visits g={g}")
                        total_intervals += 1
    return {
        "max_g": max_g,
        "window_max_g": window_max_g,
        "grammars_by_g": {str(k): v for k, v in grammars_by_g.items()},
        "total_grammars": total_grammars,
        "total_point_queries": total_queries,
        "total_window_intervals": total_intervals,
        "failure_count": len(failures),
        "failures": failures[:20],
    }


def check_cone_batch_battery() -> Dict[str, Any]:
    failures: List[str] = []
    batch_cases = 0
    noncontiguous_cases = 0
    rules = (30, 90, 110, 150, 128, 254)
    for N in (4, 8, 16):
        slp = ex.periodic_builder(N)
        initial = slp1_expand(slp)
        for T in range(0, 5):
            # Direct sums must equal the closed form.
            for q in range(1, N + 1):
                formula = cone_batch_formula(N, T, q)
                direct = sum(min(N, q + 2 * r) for r in range(T))
                if formula["rule_evals"] != direct:
                    failures.append(f"formula sum N={N} T={T} q={q}")
                if formula["base_queries"] != min(N, q + 2 * T):
                    failures.append(f"formula base N={N} T={T} q={q}")
            for rule in rules:
                explicit = ca_simulate_ring_grid(rule, initial, T) if T > 0 else tuple((initial,))
                for q in (1, 2, N - 1, N):
                    if q < 1 or q > N:
                        continue
                    for start in range(N):
                        targets = [(start + i) % N for i in range(q)]
                        batch = ca_cone_batch_from_slp(slp, rule, T, targets, N)
                        formula = cone_batch_formula(N, T, q)
                        if batch["rule_evals"] != formula["rule_evals"]:
                            failures.append(
                                f"batch rule_evals N={N} T={T} q={q} rule={rule}"
                            )
                        if batch["base_queries"] != formula["base_queries"]:
                            failures.append(
                                f"batch base N={N} T={T} q={q} rule={rule}"
                            )
                        want = (
                            initial if T == 0 else explicit[T - 1]
                        )
                        if any(batch["result_map"][t] != want[t] for t in targets):
                            failures.append(
                                f"batch result N={N} T={T} q={q} start={start} rule={rule}"
                            )
                        if not batch["rule_evals_match_union"] or not batch[
                            "base_queries_match_union"
                        ]:
                            failures.append(f"union counts N={N} T={T} q={q}")
                        batch_cases += 1
        # Non-contiguous target set exact union counts and results.
        slp = ex.periodic_builder(N)
        initial = slp1_expand(slp)
        for T in (1, 2, 3):
            for rule in (30, 110):
                targets = [0, 2 % N, (N // 2) % N]
                # Deduplicate while preserving order for the target list.
                targets = list(dict.fromkeys(targets))
                batch = ca_cone_batch_from_slp(slp, rule, T, targets, N)
                explicit = ca_simulate_ring_grid(rule, initial, T)
                if any(
                    batch["result_map"][t] != explicit[T - 1][t] for t in targets
                ):
                    failures.append(f"noncontig result N={N} T={T} rule={rule}")
                if not batch["rule_evals_match_union"] or not batch[
                    "base_queries_match_union"
                ]:
                    failures.append(f"noncontig union N={N} T={T} rule={rule}")
                noncontiguous_cases += 1
    return {
        "batch_cases": batch_cases,
        "noncontiguous_cases": noncontiguous_cases,
        "failure_count": len(failures),
        "failures": failures[:20],
    }


def check_additive_support_battery() -> Dict[str, Any]:
    failures: List[str] = []
    query_rows_checked = 0
    target_checks = 0
    rules = (90, 102, 150, 170, 204)
    for N in (2, 4, 8, 16):
        if not is_power_of_two(N):
            failures.append(f"N not power of two {N}")
            continue
        periodic = ex.periodic_builder(N)
        rows = [
            slp1_expand(periodic),
            ex.lcg_bits(N, seed=9000 + N),
            tuple(1 if i == 0 else 0 for i in range(N)),
        ]
        targets = list(range(N)) if N <= 8 else [0, 1, N // 2, N - 1]
        for rule in rules:
            kernel = additive_kernel(rule)
            if kernel is None:
                failures.append(f"kernel missing rule={rule}")
                continue
            t_max = min(2 * N, 20)
            for T in range(0, t_max + 1):
                coeffs = dependency_coefficients(kernel, N, T)
                if rule == 90:
                    if coeffs != rule90_expected_offsets(N, T):
                        failures.append(f"rule90 coeff N={N} T={T}")
                    nil_empty = len(coeffs) == 0
                    if nil_empty != (T >= N // 2):
                        failures.append(f"rule90 nilpotency N={N} T={T}")
                elif rule == 102:
                    if coeffs != rule102_expected_offsets(N, T):
                        failures.append(f"rule102 coeff N={N} T={T}")
                    if (len(coeffs) == 0) != (T >= N):
                        failures.append(f"rule102 nilpotency N={N} T={T}")
                elif rule == 150:
                    P = rule150_period(N)
                    if coeffs != dependency_coefficients(kernel, N, T % P):
                        failures.append(f"rule150 period coeff N={N} T={T}")
                    if (T % P == 0) != (coeffs == (0,)):
                        failures.append(f"rule150 identity N={N} T={T}")
                elif rule == 170:
                    if coeffs != ((T % N),):
                        failures.append(f"rule170 shift N={N} T={T}")
                elif rule == 204:
                    if coeffs != (0,):
                        failures.append(f"rule204 identity N={N} T={T}")
                for row in rows:
                    # Build a left-fold grammar for this arbitrary row (N rows).
                    slp = slp1_left_fold(row)
                    explicit = ca_simulate_ring_grid(rule, row, T) if T > 0 else tuple((row,))
                    for target in targets:
                        result = additive_query_from_slp(slp, rule, T, target, N)
                        want = row[target] if T == 0 else explicit[T - 1][target]
                        if result["result_bit"] != want:
                            failures.append(
                                f"additive query N={N} rule={rule} T={T} target={target}"
                            )
                        if result["support_size"] != len(coeffs):
                            failures.append(f"support size N={N} rule={rule} T={T}")
                        target_checks += 1
                    query_rows_checked += 1
    # Nonlinear rules must not have additive kernels.
    for rule in (30, 110, 128, 254):
        if additive_kernel(rule) is not None:
            failures.append(f"rule {rule} unexpectedly additive")
    return {
        "query_rows_checked": query_rows_checked,
        "target_checks": target_checks,
        "failure_count": len(failures),
        "failures": failures[:20],
    }


def check_nonlinear_dependency_battery() -> Dict[str, Any]:
    failures: List[str] = []
    rows = 0
    comparisons = 0
    witness = None
    and_or_checks = 0
    for N in (6, 8):
        for rule in (30, 110, 128, 254):
            for T in (1, 2, 3):
                B = min(N, 2 * T + 1)
                table = simulate_rule_ring_table(rule, N, T)
                # Verify the exact AND/OR cone identity for Rules 128/254.
                if rule in (128, 254):
                    for x in range(1 << N):
                        row = tuple((x >> i) & 1 for i in range(N))
                        for target in range(N):
                            positions = sorted(
                                {(target + d) % N for d in range(-T, T + 1)}
                            )
                            cone = [row[p] for p in positions]
                            expected = 1 if rule == 128 else 0
                            for bit in cone:
                                if rule == 128:
                                    expected &= bit
                                else:
                                    expected |= bit
                            if table[x][target] != expected:
                                failures.append(
                                    f"AND/OR formula N={N} rule={rule} T={T} target={target}"
                                )
                            and_or_checks += 1
                for target in range(N):
                    ess = essential_variables_from_table(table, N, target)
                    if rule in (128, 254) and len(ess) != B:
                        failures.append(f"AND/OR cone essential N={N} rule={rule} T={T}")
                    if rule == 110 and N == 8 and T == 3 and len(ess) != 6:
                        failures.append("rule110 witness count changed")
                    if rule == 110 and N == 8 and T == 3:
                        witness = {
                            "N": N,
                            "rule": rule,
                            "T": T,
                            "target": target,
                            "generic_cone_base_queries": B,
                            "essential_count": len(ess),
                        }
                    comparisons += 1
                rows += 1
    return {
        "rule_time_rows": rows,
        "target_comparisons": comparisons,
        "and_or_formula_checks": and_or_checks,
        "rule110_witness": witness,
        "failure_count": len(failures),
        "failures": failures[:20],
    }


def check_artifact_witnesses() -> Dict[str, Any]:
    failures: List[str] = []
    data = ex.artifact_witness_examples()
    pair = data["same_g_same_N_same_word_pair"]
    if len(pair) != 2:
        failures.append("pair length")
    else:
        a, b = pair
        if not (
            a["g"] == b["g"] == 5
            and a["N"] == b["N"] == 4
            and a["word"] == b["word"] == (0, 0, 0, 1)
            and a["depth"] != b["depth"]
            and a["max_visits"] != b["max_visits"]
            and a["sum_visits"] != b["sum_visits"]
        ):
            failures.append("same g/N/word depth pair")
    shape = {r["label"]: r for r in data["shape_rows"]}
    if shape["balanced_dyadic"]["g"] >= shape["left_fold"]["g"]:
        failures.append("shape g ordering")
    if shape["balanced_dyadic"]["depth"] >= shape["left_fold"]["depth"]:
        failures.append("shape depth ordering")
    if shape["left_fold"]["max_visits"] <= shape["balanced_dyadic"]["max_visits"]:
        failures.append("shape visit ordering")
    chain = data["chain_canonical_vs_sharing"]
    if chain["canonical_cover_visits_internal_window"] != 4 * chain["g"] - 7:
        failures.append("chain canonical cover worst")
    if chain["sharing_aware_record_reads"] != chain["g"]:
        failures.append("chain sharing aware")
    return {
        "pair_checked": len(pair) == 2,
        "shape_rows": len(data["shape_rows"]),
        "chain_factor_num": chain["sharing_aware_saves_factor_num"],
        "chain_factor_den": chain["sharing_aware_saves_factor_den"],
        "failure_count": len(failures),
        "failures": failures[:20],
    }


def collect_checks() -> Dict[str, Any]:
    return {
        "window_cover_battery": check_window_cover_battery(),
        "visit_sum_identity_battery": check_visit_sum_identity_battery(),
        "exhaustive_slp_battery": check_exhaustive_slp_battery(),
        "cone_batch_battery": check_cone_batch_battery(),
        "additive_support_battery": check_additive_support_battery(),
        "nonlinear_dependency_battery": check_nonlinear_dependency_battery(),
        "artifact_witnesses": check_artifact_witnesses(),
    }
