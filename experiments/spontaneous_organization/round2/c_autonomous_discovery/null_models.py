"""C3 null models and controls for blinded homogeneous discovery (Round 2, Program C).

Status: control/measurement design implementation.  No empirical discovery claim
is made here.  Standard library only; every probability reported as an exact
``fractions.Fraction`` (JSON-serialised as ``"n/d"``).

What this module provides
-------------------------
* Exact enumeration of the G36 binary swap-equivariant structural pair-kernel
  family (36 rules = 16 deterministic + 20 stochastic) and of fair,
  support-matched swap-equivariant kernels, so that *distinct-rule* randomized
  baselines can be counted exactly rather than sampled through a potentially
  biased parameterisation.
* Resource vectors (row support cardinalities, entropy, determinism, flattened
  support/description entries) for declaring and checking matched-resource
  controls.
* Exact finite pair-event transition matrices and terminal recurrent classes
  for small complete/ring worlds, used to compute exact null distributions of
  simple organization predicates over the whole 36-rule family (randomized-rule
  baseline), and exact static/noisy negative controls (identity vs random
  reset, with exact stationary-distribution check).
* Exact site-relabelling orbit calculations (S_n, ring D_n, path reflection)
  and exact degree-/edge-sequence-preserving directed-graph null counts,
  including a hierarchical lower-order-matched example in the spirit of
  Milo et al. (2002).
* Exact permutation p-values, Holm/Benjamini-Hochberg adjusted p-values,
  Bonferroni/permutation-resolution arithmetic and exact one-sided binomial
  tail calculations for out-of-sample predictive checks.

These tools instantiate the criteria in
``notes/spontaneous_organization/round2/C3_null_models_and_controls.md``.
They are deliberately independent of the Round-1/2 generator code: they take
declared finite kernels/graphs only and import no third-party packages.

Usage
-----
    python3 -B null_models.py            # run self-tests and print exact results
    python3 -B null_models.py --json     # same, compact JSON on stdout
"""

from __future__ import annotations

import itertools
import json
import math
import sys
from collections import Counter
from fractions import Fraction
from typing import Dict, Iterable, List, Sequence, Tuple

Q2 = (0, 1)
State = Tuple[int, ...]
Kernel = Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]


# ---------------------------------------------------------------------------
# Kernels and exact validation
# ---------------------------------------------------------------------------


def frac(x: object) -> Fraction:
    """Coerce an int/Fraction/str to an exact Fraction."""
    if isinstance(x, Fraction):
        return x
    return Fraction(x)  # type: ignore[arg-type]


def validate_swap_equivariant(K: Kernel, Q: Sequence[int] = Q2) -> bool:
    """Validate row sums, nonnegativity and K((a,b))->(c,d) = K((b,a))->(d,c)."""
    Q = tuple(Q)
    for a in Q:
        for b in Q:
            if (a, b) not in K:
                raise ValueError(f"missing input row {(a, b)}")
            row = K[(a, b)]
            total = sum(row.values())
            if total != 1:
                raise ValueError(f"K{(a, b)} sums to {total}, not 1")
            for (c, d), p in row.items():
                if c not in Q or d not in Q:
                    raise ValueError(f"output {(c, d)} outside Q={Q}")
                if p < 0:
                    raise ValueError(f"negative probability {p} in K{(a, b)}")
                q = K[(b, a)].get((d, c), Fraction(0))
                if q != p:
                    raise ValueError(
                        f"swap equivariance fails: K{(a, b)}->{(c, d)}={p} "
                        f"but K{(b, a)}->{(d, c)}={q}"
                    )
    return True


def _equal_action(value: int, op: str) -> Dict[Tuple[int, int], Fraction]:
    if op == "S":
        return {(value, value): Fraction(1)}
    if op == "F":
        return {(1 - value, 1 - value): Fraction(1)}
    if op == "X":
        return {
            (value, 1 - value): Fraction(1, 2),
            (1 - value, value): Fraction(1, 2),
        }
    raise ValueError(f"unknown equal-pair action {op!r}")


def structural_kernel(eq0: str, eq1: str, mixed: str, Q: Sequence[int] = Q2) -> Kernel:
    """Binary swap-equivariant structural pair kernel (Lane-A G36 family).

    ``eq0`` acts on (0,0), ``eq1`` on (1,1), each in {S=stay, F=flip both,
    X=split by a fair local coin}; ``mixed`` acts on (0,1)/(1,0) in
    {stay, swap, copy0, copy1}.
    """
    if tuple(Q) != Q2:
        raise ValueError("structural_kernel is defined for binary Q only")
    K: Kernel = {}
    K[(0, 0)] = _equal_action(0, eq0)
    K[(1, 1)] = _equal_action(1, eq1)
    if mixed == "stay":
        K[(0, 1)] = {(0, 1): Fraction(1)}
        K[(1, 0)] = {(1, 0): Fraction(1)}
    elif mixed == "swap":
        K[(0, 1)] = {(1, 0): Fraction(1)}
        K[(1, 0)] = {(0, 1): Fraction(1)}
    elif mixed == "copy0":
        K[(0, 1)] = {(0, 0): Fraction(1)}
        K[(1, 0)] = {(0, 0): Fraction(1)}
    elif mixed == "copy1":
        K[(0, 1)] = {(1, 1): Fraction(1)}
        K[(1, 0)] = {(1, 1): Fraction(1)}
    else:
        raise ValueError(f"unknown mixed action {mixed!r}")
    validate_swap_equivariant(K, Q)
    return K


def all_g36_kernels() -> List[Tuple[str, Kernel]]:
    """All 36 distinct G36 structural kernels with deterministic names."""
    out: List[Tuple[str, Kernel]] = []
    for eq0 in ("S", "F", "X"):
        for eq1 in ("S", "F", "X"):
            for mixed in ("stay", "swap", "copy0", "copy1"):
                out.append((f"{eq0}{eq1}_{mixed}", structural_kernel(eq0, eq1, mixed)))
    if len(out) != 36:
        raise AssertionError("G36 family must have 36 rules")
    return out


def identity_kernel(Q: Sequence[int] = Q2) -> Kernel:
    Q = tuple(Q)
    return {(a, b): {(a, b): Fraction(1)} for a in Q for b in Q}


def random_reset_kernel(Q: Sequence[int] = Q2) -> Kernel:
    """Reset the selected pair to independent uniform states (outer negative control)."""
    Q = tuple(Q)
    p = Fraction(1, len(Q) ** 2)
    return {(a, b): {(c, d): p for c in Q for d in Q} for a in Q for b in Q}


_EQUAL_OUTPUTS = ((0, 0), (1, 1))
_MIXED_OUTPUTS = ((0, 0), (1, 1), (0, 1), (1, 0))


def fair_equivariant_kernels(
    s00: int, s11: int, s01: int, Q: Sequence[int] = Q2
) -> List[Kernel]:
    """Enumerate fair swap-equivariant kernels with per-orbit row support sizes.

    Each row is uniform on a chosen subset of its *possible* swap-consistent
    outputs: 2 symmetric outputs for an equal input, 4 outputs for a mixed
    input (the swapped input row is forced).  All distinct kernels are
    returned, so uniform sampling over the returned list is uniform over
    distinct functions.  Count = C(2,s00)*C(2,s11)*C(4,s01).
    """
    if tuple(Q) != Q2:
        raise ValueError("fair_equivariant_kernels is binary-only")
    if not (1 <= s00 <= 2 and 1 <= s11 <= 2 and 1 <= s01 <= 4):
        raise ValueError("support size out of range for binary pair rows")
    out: List[Kernel] = []
    for e0 in itertools.combinations(_EQUAL_OUTPUTS, s00):
        for e1 in itertools.combinations(_EQUAL_OUTPUTS, s11):
            for mx in itertools.combinations(_MIXED_OUTPUTS, s01):
                K: Kernel = {}
                K[(0, 0)] = {pair: Fraction(1, s00) for pair in e0}
                K[(1, 1)] = {pair: Fraction(1, s11) for pair in e1}
                K[(0, 1)] = {pair: Fraction(1, s01) for pair in mx}
                row10: Dict[Tuple[int, int], Fraction] = {}
                for c, d in mx:
                    row10[(d, c)] = Fraction(1, s01)
                K[(1, 0)] = row10
                validate_swap_equivariant(K, Q)
                out.append(K)
    return out


def fair_kernel_count(s00: int, s11: int, s01: int) -> int:
    return math.comb(2, s00) * math.comb(2, s11) * math.comb(4, s01)


def is_deterministic(K: Kernel) -> bool:
    return all(len(row) == 1 for row in K.values())


def row_entropy_bits(row: Dict[Tuple[int, int], Fraction]) -> float:
    h = 0.0
    for p in row.values():
        if p > 0:
            pf = float(p)
            h -= pf * math.log2(pf)
    return h


def resource_vector(K: Kernel) -> Dict[str, object]:
    """Exact declared resource vector for a binary swap-equivariant pair kernel.

    The exact entries are support cardinalities, determinism, and the number
    of positive *flattened* (input, output) entries (the explicit table size /
    description budget of the kernel).  Entropy is reported as a labelled
    floating summary; exact matching uses support cardinalities because a
    uniform-on-s row has entropy log2(s) exactly.
    """
    keys = ((0, 0), (1, 1), (0, 1), (1, 0))
    supports = tuple(len([1 for p in K[k].values() if p > 0]) for k in keys)
    entropies = tuple(round(row_entropy_bits(K[k]), 12) for k in keys)
    return {
        "support_sizes_ordered_rows": list(supports),
        "support_orbit_000111mixed": [supports[0], supports[1], supports[2]],
        "deterministic": is_deterministic(K),
        "stochastic_ordered_rows": sum(1 for s in supports if s > 1),
        "description_entries": sum(supports),
        "max_support": max(supports),
        "row_entropy_bits": list(entropies),
        "max_entropy_bits": max(entropies),
    }


# ---------------------------------------------------------------------------
# G36 exact enumeration counts (randomized rule baseline)
# ---------------------------------------------------------------------------


def g36_exact_counts() -> Dict[str, object]:
    """Exact counts/probabilities of structural properties over all 36 rules."""
    rules = all_g36_kernels()
    n = len(rules)
    names = [name for name, _ in rules]

    split00 = [name for name, K in rules if len(K[(0, 0)]) > 1]
    split11 = [name for name, K in rules if len(K[(1, 1)]) > 1]
    both = sorted(set(split00) & set(split11))
    exactly_one = sorted(set(split00) ^ set(split11))
    det = [name for name, K in rules if is_deterministic(K)]
    mixed_counts = {
        m: sum(1 for name, _ in rules if name.split("_")[1] == m)
        for m in ("stay", "swap", "copy0", "copy1")
    }
    support_vectors = Counter(
        tuple(resource_vector(K)["support_orbit_000111mixed"]) for _, K in rules
    )
    counts = {
        "total": n,
        "deterministic": len(det),
        "stochastic": n - len(det),
        "eq0_X_rule_names": sum(1 for name in names if name[0] == "X"),
        "eq1_X_rule_names": sum(1 for name in names if name[1] == "X"),
        "split_00": len(split00),
        "split_11": len(split11),
        "split_both_equal_pairs": len(both),
        "split_exactly_one_equal_pair": len(exactly_one),
        "mixed_action_counts": mixed_counts,
    }
    probabilities = {
        k: Fraction(v, n) for k, v in counts.items() if k not in ("total", "mixed_action_counts")
    }
    probabilities["mixed_stay"] = Fraction(mixed_counts["stay"], n)
    probabilities["mixed_swap"] = Fraction(mixed_counts["swap"], n)
    probabilities["mixed_copy0"] = Fraction(mixed_counts["copy0"], n)
    probabilities["mixed_copy1"] = Fraction(mixed_counts["copy1"], n)
    return {
        "counts": counts,
        "probabilities": probabilities,
        "support_vector_orbit_counts": {
            str(list(k)): v for k, v in sorted(support_vectors.items())
        },
    }


# ---------------------------------------------------------------------------
# Exact small pair-event worlds and terminal recurrent classes
# ---------------------------------------------------------------------------


def edges_for(n: int, kind: str) -> Tuple[Tuple[int, int], ...]:
    if kind == "complete":
        return tuple((i, j) for i in range(n) for j in range(i + 1, n))
    if kind == "ring":
        if n < 3:
            raise ValueError("ring needs n >= 3")
        return tuple(
            sorted({(min(i, (i + 1) % n), max(i, (i + 1) % n)) for i in range(n)})
        )
    if kind == "path":
        return tuple((i, i + 1) for i in range(n - 1))
    raise ValueError(kind)


def pair_event_matrix(
    n: int, kind: str, K: Kernel, Q: Sequence[int] = Q2
) -> Tuple[List[State], Dict[State, int], List[List[Fraction]]]:
    """Exact one-event transition matrix for the declared uniform pair-event law."""
    edges = edges_for(n, kind)
    states = list(itertools.product(Q, repeat=n))
    idx = {s: i for i, s in enumerate(states)}
    m = len(states)
    P: List[List[Fraction]] = [[Fraction(0) for _ in range(m)] for _ in range(m)]
    weight = Fraction(1, len(edges))
    for si, x in enumerate(states):
        for i, j in edges:
            row = K[(x[i], x[j])]
            for (c, d), p in row.items():
                if p == 0:
                    continue
                y = list(x)
                y[i], y[j] = c, d
                P[si][idx[tuple(y)]] += weight * p
    return states, idx, P


def _reachability(P: List[List[Fraction]]) -> List[set]:
    m = len(P)
    adj = [[j for j in range(m) if P[i][j] > 0] for i in range(m)]
    reach: List[set] = []
    for s in range(m):
        seen = {s}
        stack = [s]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        reach.append(seen)
    return reach


def recurrent_classes(P: List[List[Fraction]]) -> Tuple[List[List[int]], List[List[int]]]:
    """Return (all SCCs, terminal SCCs) of the positive-transition graph."""
    m = len(P)
    reach = _reachability(P)
    comp_of: Dict[int, int] = {}
    comps: List[List[int]] = []
    for s in range(m):
        if s in comp_of:
            continue
        C = sorted(t for t in range(m) if t in reach[s] and s in reach[t])
        cid = len(comps)
        for t in C:
            comp_of[t] = cid
        comps.append(C)
    terminal: List[List[int]] = []
    for cid, C in enumerate(comps):
        outgoing = False
        for u in C:
            for v in range(m):
                if P[u][v] > 0 and comp_of[v] != cid:
                    outgoing = True
                    break
            if outgoing:
                break
        if not outgoing:
            terminal.append(C)
    return comps, terminal


def world_profile(n: int, kind: str, K: Kernel, Q: Sequence[int] = Q2) -> Dict[str, object]:
    """Exact organizational profile over terminal recurrent classes from all-0."""
    states, idx, P = pair_event_matrix(n, kind, K, Q)
    comps, terminal = recurrent_classes(P)
    reach0 = _reachability(P)[idx[tuple([0] * n)]]
    reachable_terminal = [C for C in terminal if C[0] in reach0]

    def consensus(C: List[int]) -> bool:
        return all(len(set(states[i])) == 1 for i in C)

    def frozen(C: List[int]) -> bool:
        return all(P[u][u] == 1 for u in C)

    profiles = []
    for C in reachable_terminal:
        profiles.append(
            {
                "size": len(C),
                "consensus": consensus(C),
                "frozen": frozen(C),
                "heterogeneous": not consensus(C),
                "active": not frozen(C),
            }
        )
    # exact uniformity of the uniform distribution as a stationary law
    m = len(states)
    uniform = Fraction(1, m)
    max_dev = Fraction(0)
    for y in range(m):
        col = sum(uniform * P[x][y] for x in range(m))
        dev = abs(col - uniform)
        if dev > max_dev:
            max_dev = dev

    return {
        "num_states": m,
        "num_sccs": len(comps),
        "num_terminal_classes": len(terminal),
        "num_terminal_classes_reachable_from_all0": len(reachable_terminal),
        "reachable_states_from_all0": len(reach0),
        "static_from_all0": P[idx[tuple([0] * n)]][idx[tuple([0] * n)]] == 1,
        "uniform_stationary": max_dev == 0,
        "uniform_stationary_max_deviation": max_dev,
        "terminal_profiles": profiles,
        "any_heterogeneous_terminal_reachable": any(p["heterogeneous"] for p in profiles),
        "any_active_terminal_reachable": any(p["active"] for p in profiles),
        "all_terminal_consensus": all(p["consensus"] for p in profiles) if profiles else True,
        "max_terminal_class_size": max((p["size"] for p in profiles), default=0),
    }


def g36_world_null_distribution(n: int, kind: str = "complete") -> Dict[str, object]:
    """Exact null distribution of simple organization predicates over G36."""
    rules = all_g36_kernels()
    total = len(rules)
    tally = {
        "static_from_all0": 0,
        "any_heterogeneous_terminal_reachable": 0,
        "any_active_terminal_reachable": 0,
        "any_heterogeneous_and_active_terminal_reachable": 0,
        "all_terminal_consensus": 0,
        "zero_terminal_classes_reachable_from_all0": 0,
        "uniform_stationary": 0,
    }
    max_terminal_sizes: List[int] = []
    hetero_names: List[str] = []
    active_names: List[str] = []
    hetero_active_names: List[str] = []
    uniform_names: List[str] = []
    for name, K in rules:
        prof = world_profile(n, kind, K)
        if prof["static_from_all0"]:
            tally["static_from_all0"] += 1
        hetero = bool(prof["any_heterogeneous_terminal_reachable"])
        active = bool(prof["any_active_terminal_reachable"])
        if hetero:
            tally["any_heterogeneous_terminal_reachable"] += 1
            hetero_names.append(name)
        if active:
            tally["any_active_terminal_reachable"] += 1
            active_names.append(name)
        if hetero and active:
            tally["any_heterogeneous_and_active_terminal_reachable"] += 1
            hetero_active_names.append(name)
        if prof["all_terminal_consensus"]:
            tally["all_terminal_consensus"] += 1
        if prof["num_terminal_classes_reachable_from_all0"] == 0:
            tally["zero_terminal_classes_reachable_from_all0"] += 1
        if prof["uniform_stationary"]:
            tally["uniform_stationary"] += 1
            uniform_names.append(name)
        max_terminal_sizes.append(int(prof["max_terminal_class_size"]))
    return {
        "n": n,
        "kind": kind,
        "rule_count": total,
        "counts": tally,
        "probabilities": {k: Fraction(v, total) for k, v in tally.items()},
        "heterogeneous_rule_names": hetero_names,
        "active_rule_names": active_names,
        "heterogeneous_and_active_rule_names": hetero_active_names,
        "uniform_stationary_rule_names": uniform_names,
        "terminal_size_histogram": dict(sorted(Counter(max_terminal_sizes).items())),
    }


def negative_controls_exact(n: int = 3, kind: str = "complete") -> Dict[str, object]:
    """Exact identity (static) and random-reset (noisy) controls on a small world."""
    out: Dict[str, object] = {}
    for label, K in (
        ("identity", identity_kernel()),
        ("random_reset", random_reset_kernel()),
        ("XX_stay_split", structural_kernel("X", "X", "stay")),
    ):
        prof = world_profile(n, kind, K)
        out[label] = {
            "resource_vector": resource_vector(K),
            "profile": prof,
        }
    return out


# ---------------------------------------------------------------------------
# Relabelling, graph and hierarchical-null exact examples
# ---------------------------------------------------------------------------


def _apply_site_perm(state: State, perm: Tuple[int, ...]) -> State:
    return tuple(state[perm[i]] for i in range(len(state)))


def site_relabeling_exact() -> Dict[str, object]:
    """Orbit sizes and group orders for n=4: S4, ring D4 and path reflection."""
    n = 4
    x: State = (1, 0, 0, 0)

    s4 = list(itertools.permutations(range(n)))
    rotations = [tuple((i + t) % n for i in range(n)) for t in range(n)]
    reflections = [tuple((t - i) % n for i in range(n)) for t in range(n)]
    d4 = sorted(set(rotations + reflections))
    path_group = sorted({tuple(range(n)), tuple(reversed(range(n)))})

    def orbit(group: Iterable[Tuple[int, ...]]) -> List[State]:
        return sorted({_apply_site_perm(x, g) for g in group})

    data: Dict[str, object] = {}
    for name, group in (("S4", s4), ("ring_D4", d4), ("path_reflection", path_group)):
        group_list = list(group)
        orb = orbit(group_list)
        stabilizer = len(group_list) // len(orb)
        data[name] = {
            "group_order": len(group_list),
            "orbit_size": len(orb),
            "stabilizer_order": stabilizer,
            "orbit": [list(s) for s in orb],
            "prob_each_orbit_state_under_uniform_group": Fraction(1, len(orb)),
        }
    data["S4"]["prob_specified_site_is_active_under_uniform_relabeling"] = Fraction(
        math.factorial(n - 1), math.factorial(n)
    )
    data["path_reflection"]["transitive_on_sites"] = False
    data["ring_D4"]["transitive_on_sites"] = True
    data["S4"]["transitive_on_sites"] = True
    return data


def directed_graph_null_exact() -> Dict[str, object]:
    """Exact degree-sequence- and edge-sequence-preserving directed-graph nulls."""
    nodes = range(3)
    possible = [(i, j) for i in nodes for j in nodes if i != j]  # 6 loopless arcs
    tri_cycles = {frozenset({(0, 1), (1, 2), (2, 0)}), frozenset({(0, 2), (2, 1), (1, 0)})}
    subsets3 = list(itertools.combinations(possible, 3))
    edge_count_cycle = sum(1 for E in subsets3 if frozenset(E) in tri_cycles)

    degree_matched: List[Tuple[Tuple[int, int], ...]] = []
    for mask in range(1 << len(possible)):
        E = tuple(possible[k] for k in range(len(possible)) if mask & (1 << k))
        if len(E) != 3:
            continue
        outd = {i: 0 for i in nodes}
        ind = {i: 0 for i in nodes}
        for i, j in E:
            outd[i] += 1
            ind[j] += 1
        if all(outd[i] == 1 and ind[i] == 1 for i in nodes):
            degree_matched.append(E)
    degree_cycle = sum(1 for E in degree_matched if frozenset(E) in tri_cycles)

    # 4-node permutation matrices (loops allowed): cycle-type counts.
    cycle_type_counts: Counter = Counter()
    for perm in itertools.permutations(range(4)):
        seen = set()
        lens = []
        for i in range(4):
            if i in seen:
                continue
            cur = i
            L = 0
            while cur not in seen:
                seen.add(cur)
                cur = perm[cur]
                L += 1
            lens.append(L)
        cycle_type_counts[tuple(sorted(lens))] += 1

    return {
        "loopless_directed_n3": {
            "total_3_edge_graphs": len(subsets3),
            "directed_3_cycles_under_edge_count_null": edge_count_cycle,
            "P_3cycle_given_edge_count_3": Fraction(edge_count_cycle, len(subsets3)),
            "degree_sequence_matched_graphs": len(degree_matched),
            "directed_3_cycles_under_degree_null": degree_cycle,
            "P_3cycle_given_degseq_1in_1out": Fraction(
                degree_cycle, len(degree_matched)
            ),
            "degree_matched_edges": [list(E) for E in degree_matched],
        },
        "directed_n4_permutation_matrices_loops_allowed": {
            "total": sum(cycle_type_counts.values()),
            "cycle_type_counts": {
                str(list(k)): v for k, v in sorted(cycle_type_counts.items())
            },
            "P_4cycle": Fraction(cycle_type_counts[(4,)], 24),
            "P_contains_3cycle": Fraction(cycle_type_counts[(1, 3)], 24),
            "P_no_fixed_point": Fraction(
                cycle_type_counts[(4,)] + cycle_type_counts[(2, 2)], 24
            ),
        },
    }


# ---------------------------------------------------------------------------
# Permutation p-values, multiple testing, exact out-of-sample arithmetic
# ---------------------------------------------------------------------------


def permutation_p_value(observed: object, null_scores: Sequence[object]) -> Fraction:
    """Monte-Carlo/exchangeable p-value (1 + #{null >= obs}) / (B + 1)."""
    if len(null_scores) == 0:
        raise ValueError("null_scores must be non-empty")
    ge = sum(1 for s in null_scores if s >= observed)  # type: ignore[operator]
    return Fraction(1 + ge, len(null_scores) + 1)


def exhaustive_orbit_p_value(observed: object, orbit_scores: Sequence[object]) -> Fraction:
    """Exact orbit permutation p-value #{g in G : T(gD) >= T(D)} / |G|."""
    if len(orbit_scores) == 0:
        raise ValueError("orbit_scores must be non-empty")
    ge = sum(1 for s in orbit_scores if s >= observed)  # type: ignore[operator]
    return Fraction(ge, len(orbit_scores))


def bonferroni_threshold(M: int, alpha: Fraction) -> Fraction:
    return alpha / M


def holm_adjusted(pvals: Sequence[Fraction]) -> List[Fraction]:
    """Holm step-down adjusted p-values (exact); FWER control under any dependence."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: (pvals[i], i))
    adjusted = [Fraction(1) for _ in range(m)]
    running = Fraction(0)
    for rank, i in enumerate(order, start=1):
        val = Fraction(m - rank + 1) * pvals[i]
        if val > 1:
            val = Fraction(1)
        if val > running:
            running = val
        adjusted[i] = running
    return adjusted


def benjamini_hochberg_adjusted(pvals: Sequence[Fraction]) -> List[Fraction]:
    """BH step-up adjusted p-values (exact); FDR control for independent tests."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: (pvals[i], i))
    adjusted = [Fraction(1) for _ in range(m)]
    running = Fraction(1)
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        val = Fraction(m) * pvals[i] / rank
        if val > 1:
            val = Fraction(1)
        if val < running:
            running = val
        adjusted[i] = running
    return adjusted


def min_permutations_for_threshold(M: int, alpha: Fraction) -> int:
    """Smallest B with 1/(B+1) <= alpha/M, i.e. ceil(M/alpha) - 1."""
    return math.ceil(Fraction(M) / alpha) - 1


def binomial_tail(m: int, p: Fraction, k: int) -> Fraction:
    """Exact one-sided P(X >= k) for X ~ Binomial(m, p)."""
    if not (0 <= k <= m):
        raise ValueError("k out of range")
    total = Fraction(0)
    for j in range(k, m + 1):
        total += Fraction(math.comb(m, j)) * (p ** j) * ((1 - p) ** (m - j))
    return total


def min_perfect_predictions(p0: Fraction, M: int, alpha: Fraction) -> int:
    """Smallest m with p0**m <= alpha/M (all-m held-out successes)."""
    m = 1
    threshold = alpha / M
    while p0 ** m > threshold:
        m += 1
    return m


def multiple_testing_exact() -> Dict[str, object]:
    M = 36
    alpha = Fraction(1, 20)
    pvals = [Fraction(1, 1000), Fraction(2, 1000), Fraction(3, 1000), Fraction(4, 1000)] + [
        Fraction(1)
    ] * 32
    holm = holm_adjusted(pvals)
    bh = benjamini_hochberg_adjusted(pvals)
    thresholds = {
        "M": M,
        "alpha": alpha,
        "bonferroni_threshold": bonferroni_threshold(M, alpha),
        "min_permutations_B_for_bonferroni": min_permutations_for_threshold(M, alpha),
        "min_permutation_p_B1000": Fraction(1, 1001),
        "min_permutation_p_B100": Fraction(1, 101),
        "min_permutation_p_B719": Fraction(1, 720),
        "exhaustive_site_permutation_min_p": {
            str(n): Fraction(1, math.factorial(n)) for n in range(2, 8)
        },
        "fwer_independent_M36_at_nominal_alpha_1over20": 1 - Fraction(19, 20) ** M,
        "expected_false_positives_M36_at_nominal_alpha_1over20": Fraction(M, 20),
        "fwer_independent_M36_at_nominal_alpha_1over100": 1 - Fraction(99, 100) ** M,
    }
    example = {
        "p_values_first_four": [str(p) for p in pvals[:4]],
        "p_values_remaining": "32 values equal to 1 (textual; exact list length 36)",
        "num_pvals": len(pvals),
        "holm_adjusted_first_four": [str(p) for p in holm[:4]],
        "holm_rejections_at_alpha": [i for i, p in enumerate(holm) if p <= alpha],
        "bh_adjusted_first_four": [str(p) for p in bh[:4]],
        "bh_rejections_at_alpha": [i for i, p in enumerate(bh) if p <= alpha],
        "bonferroni_rejections_at_alpha": [
            i for i, p in enumerate(pvals) if p <= alpha / M
        ],
    }
    out_of_sample = {
        "m10_p0_1over5_k10": binomial_tail(10, Fraction(1, 5), 10),
        "m10_p0_1over2_k10": binomial_tail(10, Fraction(1, 2), 10),
        "m9_p0_1over2_k9": binomial_tail(9, Fraction(1, 2), 9),
        "bonferroni_36_times_10of10_p0_1over5": 36
        * binomial_tail(10, Fraction(1, 5), 10),
        "bonferroni_36_times_10of10_p0_1over2": 36
        * binomial_tail(10, Fraction(1, 2), 10),
        "bonferroni_100_times_10of10_p0_1over2": 100
        * binomial_tail(10, Fraction(1, 2), 10),
        "min_m_perfect_prediction": {
            "p0_1over2_M36_alpha_1over20": min_perfect_predictions(
                Fraction(1, 2), 36, Fraction(1, 20)
            ),
            "p0_1over5_M36_alpha_1over20": min_perfect_predictions(
                Fraction(1, 5), 36, Fraction(1, 20)
            ),
        },
    }
    return {"thresholds": thresholds, "multiple_testing_example": example, "out_of_sample": out_of_sample}


# ---------------------------------------------------------------------------
# Self-tests: every exact number asserted here must hold
# ---------------------------------------------------------------------------


def self_test() -> None:
    # G36 family
    g = g36_exact_counts()
    c = g["counts"]
    assert c["total"] == 36 and c["deterministic"] == 16 and c["stochastic"] == 20
    assert c["split_00"] == 12 and c["split_11"] == 12
    assert c["split_both_equal_pairs"] == 4
    assert c["split_exactly_one_equal_pair"] == 16
    assert g["probabilities"]["split_00"] == Fraction(1, 3)
    assert g["probabilities"]["deterministic"] == Fraction(4, 9)

    # Fair support-matched classes
    assert fair_kernel_count(1, 1, 1) == 16 == len(fair_equivariant_kernels(1, 1, 1))
    assert fair_kernel_count(2, 2, 2) == 6 == len(fair_equivariant_kernels(2, 2, 2))
    assert fair_kernel_count(2, 2, 1) == 4 == len(fair_equivariant_kernels(2, 2, 1))
    for K in fair_equivariant_kernels(2, 2, 2):
        rv = resource_vector(K)
        assert rv["support_sizes_ordered_rows"] == [2, 2, 2, 2]
        assert rv["max_entropy_bits"] == 1.0
    for K in fair_equivariant_kernels(2, 2, 1):
        assert len(K[(0, 0)]) == 2 and len(K[(1, 1)]) == 2 and len(K[(0, 1)]) == 1

    # Equivariant kernels validate and are distinct
    assert len({tuple((k, tuple(sorted(v.items()))) for k, v in K.items()) for _, K in all_g36_kernels()}) == 36

    # Site orbits
    rel = site_relabeling_exact()
    assert rel["S4"]["group_order"] == 24
    assert rel["ring_D4"]["group_order"] == 8
    assert rel["path_reflection"]["group_order"] == 2
    assert rel["S4"]["orbit_size"] == 4 and rel["ring_D4"]["orbit_size"] == 4
    assert rel["path_reflection"]["orbit_size"] == 2
    assert rel["S4"]["prob_specified_site_is_active_under_uniform_relabeling"] == Fraction(1, 4)
    assert rel["path_reflection"]["transitive_on_sites"] is False

    # Graph null examples
    dg = directed_graph_null_exact()
    n3 = dg["loopless_directed_n3"]
    assert n3["total_3_edge_graphs"] == 20
    assert n3["directed_3_cycles_under_edge_count_null"] == 2
    assert n3["P_3cycle_given_edge_count_3"] == Fraction(1, 10)
    assert n3["degree_sequence_matched_graphs"] == 2
    assert n3["P_3cycle_given_degseq_1in_1out"] == Fraction(1, 1)
    n4 = dg["directed_n4_permutation_matrices_loops_allowed"]
    assert n4["total"] == 24
    assert n4["P_4cycle"] == Fraction(1, 4)
    assert n4["P_contains_3cycle"] == Fraction(1, 3)

    # Negative controls
    nc = negative_controls_exact(3, "complete")
    assert nc["identity"]["profile"]["static_from_all0"] is True
    assert nc["identity"]["profile"]["num_terminal_classes_reachable_from_all0"] == 1
    assert nc["random_reset"]["profile"]["uniform_stationary"] is True
    assert nc["random_reset"]["profile"]["uniform_stationary_max_deviation"] == 0
    assert nc["random_reset"]["profile"]["any_heterogeneous_terminal_reachable"] is True
    # Uniform stationarity alone does not separate static from noisy: P=I
    # makes every distribution stationary, exactly as random reset makes the
    # uniform distribution stationary.  The static control is identified by
    # P[x,x]=1 / zero activity, not by stationarity.
    assert nc["identity"]["profile"]["uniform_stationary"] is True
    assert nc["identity"]["profile"]["static_from_all0"] is True
    assert nc["random_reset"]["profile"]["static_from_all0"] is False
    assert nc["XX_stay_split"]["resource_vector"]["deterministic"] is False

    # G36 null distribution self-consistency on K3
    dist = g36_world_null_distribution(3, "complete")
    assert dist["rule_count"] == 36

    # Multiple testing
    mt = multiple_testing_exact()
    th = mt["thresholds"]
    assert th["bonferroni_threshold"] == Fraction(1, 720)
    assert th["min_permutations_B_for_bonferroni"] == 719
    assert Fraction(1, 1001) < Fraction(1, 720) < Fraction(1, 101)
    assert th["expected_false_positives_M36_at_nominal_alpha_1over20"] == Fraction(9, 5)
    assert th["fwer_independent_M36_at_nominal_alpha_1over20"] == 1 - Fraction(19, 20) ** 36
    ex = mt["multiple_testing_example"]
    assert len(ex["holm_rejections_at_alpha"]) == 1
    assert len(ex["bh_rejections_at_alpha"]) == 4
    assert len(ex["bonferroni_rejections_at_alpha"]) == 1
    oos = mt["out_of_sample"]
    assert oos["m10_p0_1over5_k10"] == Fraction(1, 5 ** 10)
    assert oos["m10_p0_1over2_k10"] == Fraction(1, 1024)
    assert oos["bonferroni_36_times_10of10_p0_1over2"] == Fraction(36, 1024)
    assert oos["bonferroni_100_times_10of10_p0_1over2"] == Fraction(100, 1024)
    assert oos["min_m_perfect_prediction"]["p0_1over2_M36_alpha_1over20"] == 10
    assert oos["min_m_perfect_prediction"]["p0_1over5_M36_alpha_1over20"] == 5

    # Permutation p-value conventions
    assert permutation_p_value(5, [1, 2, 3, 4]) == Fraction(1, 5)
    assert permutation_p_value(0, [1, 2, 3, 4]) == Fraction(1)
    assert permutation_p_value(4, [1, 2, 3, 4]) == Fraction(2, 5)
    assert exhaustive_orbit_p_value(5, [1, 2, 3, 4]) == Fraction(0, 4)
    assert exhaustive_orbit_p_value(4, [4, 1, 2, 3]) == Fraction(1, 4)


# ---------------------------------------------------------------------------
# Assemble exact results
# ---------------------------------------------------------------------------


def build_results() -> Dict[str, object]:
    return {
        "status": "C3 exact null/control arithmetic; no empirical discovery claim",
        "g36_counts": g36_exact_counts(),
        "resource_vectors_examples": {
            "identity": resource_vector(identity_kernel()),
            "random_reset": resource_vector(random_reset_kernel()),
            "X_X_stay": resource_vector(structural_kernel("X", "X", "stay")),
            "S_S_copy0": resource_vector(structural_kernel("S", "S", "copy0")),
            "fair_support_1_1_1": resource_vector(fair_equivariant_kernels(1, 1, 1)[0]),
            "fair_support_2_2_2": resource_vector(fair_equivariant_kernels(2, 2, 2)[0]),
            "fair_support_2_2_1": resource_vector(fair_equivariant_kernels(2, 2, 1)[0]),
        },
        "fair_support_class_counts": {
            "supports_1_1_1": fair_kernel_count(1, 1, 1),
            "supports_2_2_2": fair_kernel_count(2, 2, 2),
            "supports_2_2_1": fair_kernel_count(2, 2, 1),
        },
        "support_matched_split_examples": {
            "fair_1_1_1_P_split00": Fraction(0),
            "G36_P_split00": Fraction(12, 36),
            "fair_2_2_1_P_split00": Fraction(1),
            "fair_2_2_2_P_split00": Fraction(1),
            "explanation": (
                "Row support cardinality alone changes the local-split probability: "
                "support 1 forces no split; G36 (uniform on its 36 rules) mixes "
                "support 1 and 2 equal-pair rows and gives 1/3; support-2 fair "
                "equal-pair rows force a symmetric split.  Hence a local split is "
                "not a structure claim without a declared rule prior."
            ),
        },
        "g36_null_distributions": {
            "K3_complete": g36_world_null_distribution(3, "complete"),
            "K4_complete": g36_world_null_distribution(4, "complete"),
            "C4_ring": g36_world_null_distribution(4, "ring"),
        },
        "negative_controls_K3_complete": negative_controls_exact(3, "complete"),
        "site_relabeling": site_relabeling_exact(),
        "directed_graph_null": directed_graph_null_exact(),
        "multiple_testing": multiple_testing_exact(),
    }


def main(argv: Sequence[str]) -> int:
    self_test()
    results = build_results()
    if "--json" in argv:
        print(json.dumps(results, indent=2, sort_keys=True, default=str))
    else:
        print("C3 null-model exact self-tests PASS")
        print(json.dumps(results, indent=2, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
