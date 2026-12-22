"""Bounded exact check batteries for Round-8 lane A1 (additive theory).

All checks are exact boolean/GF(2)/integer computations with explicit caps.
The finite batteries validate the proofs on declared small instances and are
not used as asymptotic evidence.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List, Sequence, Tuple

from . import core as c


def _fail(rows: List[Dict[str, Any]], rec: Dict[str, Any]) -> None:
    if len(rows) < 5:
        rows.append(rec)


def check_rule102_submask_formula() -> Dict[str, Any]:
    """Rule 102 Frobenius formula vs direct cone simulation (all rows N<=5)."""
    checks = 0
    failures = 0
    rows: List[Dict[str, Any]] = []
    for N in range(1, 6):
        for word_mask in range(1 << N):
            row = [(word_mask >> b) & 1 for b in range(N)]
            for T in range(7):
                for i in range(-1, N + 1):
                    got = c.rule102_submask_query(row, T, i)
                    ref = c.brute_rule102_cone(row, T, i)
                    checks += 1
                    if got != ref:
                        failures += 1
                        _fail(
                            rows,
                            {"N": N, "row": row, "T": T, "i": i, "got": got, "ref": ref},
                        )
    return {"checks": checks, "failures": failures, "witnesses": rows}


def check_mask_representations() -> Dict[str, Any]:
    """DFA, GF(2) transition matrices and transposed mask SLP vs brute mask."""
    checks = 0
    failures = 0
    rows: List[Dict[str, Any]] = []
    max_mask_nodes = 0
    for H in range(1, 5):
        bound = 1 << H
        for i in range(bound):
            for T in range(bound):
                brute = [c.rule102_mask_bit(j, i, T, H) for j in range(bound)]
                for j in range(bound):
                    ref = brute[j]
                    dfa = c.rule102_mask_dfa_lsb(j, i, T, H)
                    mat = c.rule102_mask_dfa_from_matrices(j, i, T, H)
                    checks += 2
                    if dfa != ref or mat != ref:
                        failures += 2
                        _fail(
                            rows,
                            {
                                "H": H,
                                "i": i,
                                "T": T,
                                "j": j,
                                "brute": ref,
                                "dfa": dfa,
                                "matrix": mat,
                            },
                        )
                slp, _, stats = c.rule102_mask_slp(H, i, T)
                checks += 1
                if slp.expand() != brute:
                    failures += 1
                    _fail(rows, {"H": H, "i": i, "T": T, "mask_slp_mismatch": True})
                max_mask_nodes = max(max_mask_nodes, stats["nodes_created"])
                checks += 1
                if stats["nodes_created"] > 16 * (H + 1) + 4:
                    failures += 1
                    _fail(rows, {"H": H, "i": i, "T": T, "mask_size": stats["nodes_created"]})
    return {
        "checks": checks,
        "failures": failures,
        "witnesses": rows,
        "max_mask_nodes_created_H_le_4": max_mask_nodes,
        "size_bound": "nodes_created <= 16*(H+1)+4 for H<=4",
    }


def _selected_words(N: int) -> List[List[int]]:
    if N <= 4:
        return [
            [(m >> b) & 1 for b in range(N)] for m in range(1 << N)
        ]
    base = [1, 0, 1, 1, 0, 0, 1, 0]
    return [
        [0] * N,
        [1] * N,
        [b & 1 for b in range(N)],
        [(b + 1) & 1 for b in range(N)],
        [1] + [0] * (N - 1),
        [0] * (N - 1) + [1],
        base[:N],
    ]


def check_two_slp_query() -> Dict[str, Any]:
    """Mask-SLP dot product vs Frobenius submask query and cone reference."""
    checks = 0
    failures = 0
    rows: List[Dict[str, Any]] = []
    for N in range(1, 9):
        for word in _selected_words(N):
            slp = c.slp_from_word(word)
            for T in range(6):
                for i in range(0, N + 1):
                    ref = c.rule102_submask_query(word, T, i)
                    got = c.rule102_query_via_two_slps(slp, i, T)["answer"]
                    checks += 1
                    if got != ref:
                        failures += 1
                        _fail(
                            rows,
                            {
                                "N": N,
                                "word": word,
                                "T": T,
                                "i": i,
                                "two_slp": got,
                                "submask": ref,
                            },
                        )
    return {"checks": checks, "failures": failures, "witnesses": rows}


def _small_weight_cases(k: int) -> List[List[int]]:
    L = 1 << k
    cases: List[List[int]] = []
    # q = 1: all weights
    for w in range(min(L, 8)):
        cases.append([w])
    # q = 2,3 selected deterministic tuples
    pairs = [(0, 1), (1, 2), (1, 3), (2, 3), (L - 1, 1)]
    for a, b in pairs:
        cases.append([a % L, b % L])
    triples = [(0, 1, 2), (1, 2, 4), (2, 3, 1), (L - 1, 1, 2)]
    for t in triples:
        cases.append([v % L for v in t])
    return cases


def check_subset_sum_slp_gadget() -> Dict[str, Any]:
    """Subset-sum SLP gadget positions/residues and Rule-102 query reduction."""
    checks = 0
    failures = 0
    rows: List[Dict[str, Any]] = []
    instances = 0
    max_length = 0
    for k in range(1, 4):
        L = 1 << k
        for weights in _small_weight_cases(k):
            instances += 1
            slp, stats = c.build_subset_sum_slp(weights, k)
            word = slp.expand(cap=200_000)
            positions = [j for j, b in enumerate(word) if b == 1]
            max_length = max(max_length, slp.length)
            # 1) exactly 2^q distinct 1-positions
            checks += 1
            if len(positions) != (1 << len(weights)) or len(set(positions)) != len(positions):
                failures += 1
                _fail(rows, {"k": k, "weights": weights, "bad_position_count": True})
            # 2) low residues match subset sums mod L
            checks += 1
            if c.position_residues(word, k) != c.subset_sums_mod(weights, k):
                failures += 1
                _fail(rows, {"k": k, "weights": weights, "residue_mismatch": True})
            # 3) superincreasing shift inequalities and congruence
            cur_len = 1
            ok_shift = True
            for w, s, pad in zip(weights, stats["shifts"], stats["pads"]):
                if s < cur_len or pad != s - cur_len or s % L != w % L:
                    ok_shift = False
                cur_len = s + cur_len
            checks += 1
            if not ok_shift:
                failures += 1
                _fail(rows, {"k": k, "weights": weights, "bad_shifts": True})
            # 4) query reduction for every target residue B and cell i=B
            N = slp.length
            H = 0
            while (1 << H) < N + L + 1:
                H += 1
            T = (1 << H) - L
            for B in range(L):
                got = c.rule102_query_via_two_slps(slp, B, T)["answer"]
                expected = c.parity_subsets_congruent(weights, B, k)
                checks += 1
                if got != expected:
                    failures += 1
                    _fail(
                        rows,
                        {
                            "k": k,
                            "weights": weights,
                            "B": B,
                            "got": got,
                            "expected": expected,
                        },
                    )
    return {
        "checks": checks,
        "failures": failures,
        "witnesses": rows,
        "instances": instances,
        "max_word_length": max_length,
    }


def _count_subsets_equal(
    weights: Sequence[int], target: int, max_items: int = 16
) -> int:
    q = len(weights)
    if q > max_items:
        raise c.ResourceLimitError("count subset cap")
    cnt = 0
    for mask in range(1 << q):
        s = 0
        m = mask
        idx = 0
        while m:
            if m & 1:
                s += weights[idx]
            m >>= 1
            idx += 1
        if s == target:
            cnt += 1
    return cnt


def _count_satisfying_circuit(
    n_inputs: int,
    gates: Sequence[Tuple[str, Tuple[int, ...], int]],
    output_var: int,
) -> int:
    if n_inputs > 8:
        raise c.ResourceLimitError("circuit count cap")
    cnt = 0
    for mask in range(1 << n_inputs):
        assign = [(mask >> b) & 1 for b in range(n_inputs)]
        cnt += c.eval_circuit(n_inputs, gates, output_var, assign)
    return cnt


def check_circuit_surrogate() -> Dict[str, Any]:
    """Parsimonious circuit -> linear system -> subset sum parity/count checks."""
    checks = 0
    failures = 0
    rows: List[Dict[str, Any]] = []
    cases = [
        (1, [("NOT", (0,), 1)], 1),
        (2, [("AND", (0, 1), 2)], 2),
        (2, [("XOR", (0, 1), 2)], 2),
        (2, [("NOT", (1,), 2), ("NOT", (0,), 3)], 3),
    ]
    for n_inputs, gates, out in cases:
        eqs, nv = c.linear_system_from_circuit(n_inputs, gates, out)
        weights, target, base, neq = c.subset_sum_from_equations(eqs, nv)
        if len(weights) > 16:
            continue
        circuit_parity = c.parity_satisfying_circuit(n_inputs, gates, out)
        subset_parity = c.parity_subsets_bounded(weights, target, max_items=16)
        checks += 1
        if circuit_parity != subset_parity:
            failures += 1
            _fail(rows, {"gates": gates, "kind": "parity", "circuit": circuit_parity, "subset": subset_parity})
        sat_count = _count_satisfying_circuit(n_inputs, gates, out)
        sub_count = _count_subsets_equal(weights, target, max_items=16)
        checks += 1
        if sat_count != sub_count:
            failures += 1
            _fail(rows, {"gates": gates, "kind": "count", "circuit": sat_count, "subset": sub_count})
        # base must exceed every column coefficient sum (no carries)
        checks += 1
        if base <= 1:
            failures += 1
            _fail(rows, {"gates": gates, "bad_base": base})
    # Corrected vs buggy allocator witness (documented negative result)
    n_inputs = 2
    gates = [("NOT", (1,), 2), ("NOT", (0,), 3)]
    out = 3
    circuit_parity = c.parity_satisfying_circuit(n_inputs, gates, out)
    # Reconstruct the buggy allocator directly (kept outside core).
    bug_eqs = []
    next_var = n_inputs  # BUG: collides with preassigned gate output ids
    for typ, ins, o in gates:
        x, = ins
        s0, s1 = next_var, next_var + 1
        next_var += 2
        bug_eqs.append(({s0: 1, s1: 1}, 1))
        bug_eqs.append(({x: 1, s1: -1}, 0))
        bug_eqs.append(({o: 1, s0: -1}, 0))
    bug_eqs.append(({out: 1}, 1))
    bug_w, bug_t, _, _ = c.subset_sum_from_equations(bug_eqs, next_var)
    bug_parity = c.parity_subsets_bounded(bug_w, bug_t, max_items=16)
    good_eqs, good_nv = c.linear_system_from_circuit(n_inputs, gates, out)
    good_w, good_t, _, _ = c.subset_sum_from_equations(good_eqs, good_nv)
    good_parity = c.parity_subsets_bounded(good_w, good_t, max_items=16)
    checks += 2
    if bug_parity == circuit_parity:
        failures += 1
        _fail(rows, {"kind": "buggy_allocator_should_mismatch"})
    if good_parity != circuit_parity:
        failures += 1
        _fail(rows, {"kind": "corrected_allocator_mismatch", "circuit": circuit_parity, "subset": good_parity})
    return {
        "checks": checks,
        "failures": failures,
        "witnesses": rows,
        "cases": len(cases),
        "surrogate_collision_witness": {
            "circuit_parity": circuit_parity,
            "buggy_parity": bug_parity,
            "corrected_parity": good_parity,
        },
    }


def check_obstructions() -> Dict[str, Any]:
    """Shift-span formula N-T and all-residues SLP family witnesses."""
    checks = 0
    failures = 0
    rows: List[Dict[str, Any]] = []
    # 1) cyclic shift-span dimension of subcube mask = N - T for N=2^H
    for H in range(1, 5):
        N = 1 << H
        for T in range(N):
            word = c.subcube_indicator_word(H, T)
            rank = c.cyclic_shift_span_rank(word)
            checks += 1
            if rank != N - T:
                failures += 1
                _fail(rows, {"H": H, "T": T, "rank": rank, "expected": N - T})
    # 2) all-residues SLP family: L occurrences of a length-L node at all residues
    for k in range(1, 6):
        fam = c.all_residues_node_family(k)
        L = fam["L"]
        slp: c.SLP1 = fam["slp"]
        word = slp.expand(cap=1_000_000)
        ones = [j for j, b in enumerate(word) if b == 1]
        checks += 1
        if len(ones) != L:
            failures += 1
            _fail(rows, {"k": k, "one_count": len(ones), "L": L})
        checks += 1
        if sorted(set(j % L for j in ones)) != list(range(L)):
            failures += 1
            _fail(rows, {"k": k, "residues": sorted(set(j % L for j in ones))})
        checks += 1
        if any(slp.nodes[u].length == L for u in slp.reachable_ids()) is False:
            failures += 1
            _fail(rows, {"k": k, "missing_length_L_node": True})
        checks += 1
        if c.is_canonical_dyadic_slp(slp):
            failures += 1
            _fail(rows, {"k": k, "unexpected_canonical_dyadic": True})
        checks += 1
        if fam["g"] > 8 * k + 8:
            failures += 1
            _fail(rows, {"k": k, "g": fam["g"]})
    return {"checks": checks, "failures": failures, "witnesses": rows}


def collect_checks() -> Dict[str, Any]:
    batteries = {
        "rule102_submask_formula": check_rule102_submask_formula,
        "mask_representations": check_mask_representations,
        "two_slp_query": check_two_slp_query,
        "subset_sum_slp_gadget": check_subset_sum_slp_gadget,
        "circuit_surrogate": check_circuit_surrogate,
        "obstructions": check_obstructions,
    }
    out: Dict[str, Any] = {}
    total_checks = 0
    total_failures = 0
    for name, fn in batteries.items():
        res = fn()
        out[name] = res
        total_checks += res["checks"]
        total_failures += res["failures"]
    out["total"] = {"checks": total_checks, "failures": total_failures}
    return out
