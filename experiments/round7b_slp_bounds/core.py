"""Round-7B lane 5: exact query/evaluation bounds for SLP-compressed rows and CA cones.

This lane reuses the Round-6 grammar and CA primitives (package-qualified
import) and adds exact accounting for:

* substring/window extraction by canonical interval decomposition;
* the exact point-query visit-sum identity;
* batch CA cone evaluation with shared memoization;
* exact additive dependency masks for Rules 90, 102, 150, 170, 204;
* bounded exhaustive enumeration of small SLP DAGs.

Declared inspection model (inherits Round 6)
--------------------------------------------
A node inspection reads one grammar node record.  The record exposes the
node opcode, its expanded length, child ids and (for terminals) the bit.
All structural decisions made at a visited node (including comparing a query
offset with the left child length) are part of that single inspection.  A
point query counts every node visited on its root-to-terminal descent,
including the terminal leaf.  A canonical interval decomposition counts every
recursive call, including full-cover calls.  Repeated visits to the same DAG
node id on different branches are counted as separate inspections
(occurrence-level accounting); the distinct-node memoized variant is reported
separately where relevant.  Output bits are charged separately as bit writes.

All arithmetic in this module is exact integer/boolean arithmetic.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Sequence, Tuple

from experiments.round6_query_bounds.core import (
    SLP1Builder,
    ca_step_ring,
    ceil_log2,
    rule_bit,
    slp1_depth_nodes,
    slp1_expand,
    slp1_from_word,
    slp1_left_fold,
    slp1_program_bits,
    slp1_query,
    slp1_query_stats,
)


# ---------------------------------------------------------------------------
# Grammar shape, occurrences, exact point / window / census accounting
# ---------------------------------------------------------------------------


def node_depth_array(slp: SLP1Builder) -> List[int]:
    depths = [0] * len(slp.nodes)
    for node in slp.nodes:
        if node.op == "bit":
            depths[node.id] = 1
        else:
            depths[node.id] = 1 + max(depths[node.left], depths[node.right])
    return depths


def slp1_depth(slp: SLP1Builder) -> int:
    if slp.root < 0:
        return 0
    return node_depth_array(slp)[slp.root]


def expansion_occurrences(slp: SLP1Builder) -> List[int]:
    """Occurrences of each distinct node id in the expanded derivation tree."""
    g = len(slp.nodes)
    occ = [0] * g
    if slp.root < 0:
        return occ
    occ[slp.root] = 1
    # Children always have smaller ids than parents in SLP1Builder.
    for i in range(g - 1, -1, -1):
        if occ[i] and slp.nodes[i].op == "cat":
            occ[slp.nodes[i].left] += occ[i]
            occ[slp.nodes[i].right] += occ[i]
    return occ


def point_query_visit_count(slp: SLP1Builder, pos: int) -> int:
    """Exact visits of Round-6 root-to-leaf point descent (bit not returned)."""
    if slp.root < 0:
        raise ValueError("empty grammar")
    root = slp.nodes[slp.root]
    if not (0 <= pos < root.length):
        raise IndexError(pos)
    i = slp.root
    p = pos
    visited = 0
    while True:
        visited += 1
        node = slp.nodes[i]
        if node.op == "bit":
            return visited
        left = slp.nodes[node.left]
        if p < left.length:
            i = node.left
        else:
            p -= left.length
            i = node.right


def visit_sum_from_occurrences(slp: SLP1Builder) -> Dict[str, Any]:
    """Exact identity: sum over positions of point-query visits = sum_u occ[u]*len[u]."""
    occ = expansion_occurrences(slp)
    lengths = [node.length for node in slp.nodes]
    predicted = sum(o * L for o, L in zip(occ, lengths))
    N = lengths[slp.root] if slp.root >= 0 else 0
    return {
        "occurrences": tuple(occ),
        "predicted_sum_visits": predicted,
        "expanded_length": N,
        "distinct_nodes": len(slp.nodes),
    }


def point_query_census(slp: SLP1Builder, max_len: int = 20000) -> Dict[str, Any]:
    """Full per-position exact visit census and occurrence-identity check."""
    if slp.root < 0:
        raise ValueError("empty grammar")
    N = slp.nodes[slp.root].length
    if N > max_len:
        raise ValueError("census exceeds bounded max_len")
    visits = [point_query_visit_count(slp, p) for p in range(N)]
    ident = visit_sum_from_occurrences(slp)
    return {
        "length": N,
        "min_visits": min(visits),
        "max_visits": max(visits),
        "sum_visits": sum(visits),
        "predicted_sum_visits": ident["predicted_sum_visits"],
        "identity_holds": sum(visits) == ident["predicted_sum_visits"],
        "depth": slp1_depth(slp),
        "visit_list": tuple(visits),
    }


def window_cover(slp: SLP1Builder, start: int, length: int) -> Dict[str, Any]:
    """Canonical interval decomposition of a nonempty substring.

    Returns the cover sequence (node ids, with multiplicity), number of
    recursive calls (inspections), partial-node count and cover size.
    """
    if slp.root < 0:
        raise ValueError("empty grammar")
    N = slp.nodes[slp.root].length
    if length <= 0 or start < 0 or start + length > N:
        raise ValueError((start, length, N))
    cover: List[int] = []
    stats = {"visits": 0, "partial": 0, "cover": 0}

    def rec(u: int, a: int, b: int) -> None:
        stats["visits"] += 1
        node = slp.nodes[u]
        if a == 0 and b == node.length:
            cover.append(u)
            stats["cover"] += 1
            return
        stats["partial"] += 1
        if node.op == "bit":
            raise AssertionError("legal nonempty interval cannot partially hit a bit")
        left = slp.nodes[node.left]
        nl = left.length
        if a < nl:
            rec(node.left, a, min(b, nl))
        if b > nl:
            rec(node.right, max(0, a - nl), b - nl)

    rec(slp.root, start, start + length)
    return {
        "cover_nodes": tuple(cover),
        "visits": stats["visits"],
        "partial_nodes": stats["partial"],
        "cover_size": stats["cover"],
        "emitted_bits": length,
    }


def window_cover_details(
    slp: SLP1Builder,
    start: int,
    length: int,
    full: Tuple[int, ...] | None = None,
    expand_cache: Dict[int, Tuple[int, ...]] | None = None,
) -> Dict[str, Any]:
    """Window decomposition plus occurrence/memoized expansion read costs."""
    res = window_cover(slp, start, length)
    cover = res["cover_nodes"]
    c = res["cover_size"]
    L = length
    # Occurrence-level expansion below cover roots: a full binary forest
    # with L leaves and c trees has 2L-c node occurrences; cover roots were
    # already inspected, leaving 2L-2c additional record reads.
    extra_occ = 2 * L - 2 * c
    # Distinct-node memoized expansion reads below cover roots.
    reachable: set = set()
    stack = list(cover)
    while stack:
        u = stack.pop()
        if u in reachable:
            continue
        reachable.add(u)
        node = slp.nodes[u]
        if node.op == "cat":
            stack.append(node.left)
            stack.append(node.right)
    distinct_cover_nodes = len(reachable)
    distinct_cover_roots = len(set(cover))
    extra_memo = distinct_cover_nodes - distinct_cover_roots
    # Concatenate cover expansions and verify against direct expansion.
    parts: List[Tuple[int, ...]] = []
    cache = expand_cache if expand_cache is not None else {}

    def expand_node(u: int) -> Tuple[int, ...]:
        if u in cache:
            return cache[u]
        node = slp.nodes[u]
        if node.op == "bit":
            out = (node.bit,)
        else:
            out = expand_node(node.left) + expand_node(node.right)
        cache[u] = out
        return out

    for u in cover:
        parts.append(expand_node(u))
    bits = tuple(b for part in parts for b in part)
    if full is None:
        full = slp1_expand(slp, max_len=max(4096, slp.nodes[slp.root].length))
    res.update(
        {
            "cover_bits": bits,
            "matches_expansion": bits == full[start : start + length],
            "occurrence_expansion_extra_reads": extra_occ,
            "occurrence_total_record_reads": res["visits"] + extra_occ,
            "occurrence_total_ops": res["visits"] + extra_occ + L,
            "distinct_cover_nodes": distinct_cover_nodes,
            "distinct_cover_roots": distinct_cover_roots,
            "memoized_expansion_extra_reads": extra_memo,
            "memoized_total_record_reads": res["visits"] + extra_memo,
            "memoized_total_ops": res["visits"] + extra_memo + L,
        }
    )
    return res


def window_cover_bounds(depth: int) -> Dict[str, int]:
    """Proved upper bounds for any nonempty interval in a binary tree of depth d.

    For d >= 3: proper-interval cover <= 2d-4, inspections <= 4d-7;
    prefix/suffix cover <= d-1, inspections <= 2d-2; whole tree: 1.
    Small depths are handled explicitly.
    """
    if depth <= 1:
        return {"max_visits": 1, "max_cover": 1, "prefix_visits": 1, "prefix_cover": 1}
    if depth == 2:
        return {"max_visits": 2, "max_cover": 1, "prefix_visits": 2, "prefix_cover": 1}
    return {
        "max_visits": 4 * depth - 7,
        "max_cover": 2 * depth - 4,
        "prefix_visits": 2 * depth - 2,
        "prefix_cover": depth - 1,
    }


def reachable_node_count(slp: SLP1Builder) -> int:
    if slp.root < 0:
        return 0
    seen: set = set()
    stack = [slp.root]
    while stack:
        u = stack.pop()
        if u in seen:
            continue
        seen.add(u)
        node = slp.nodes[u]
        if node.op == "cat":
            stack.append(node.left)
            stack.append(node.right)
    return len(seen)


def query_set_costs(slp: SLP1Builder, positions: Sequence[int]) -> Dict[str, Any]:
    """Exact costs for three named batch strategies on a set of point queries.

    * independent descent: sum visits, one output bit per query;
    * full memoized expansion census: read distinct reachable records once,
      write N expanded bits, then read q output bits;
    * duplicate-aware cache: positions counted once for record reads.
    """
    if slp.root < 0:
        raise ValueError("empty grammar")
    N = slp.nodes[slp.root].length
    visits = [point_query_visit_count(slp, p) for p in positions]
    distinct = list(dict.fromkeys(positions))
    distinct_visits = sum(point_query_visit_count(slp, p) for p in distinct)
    reachable = reachable_node_count(slp)
    q = len(positions)
    return {
        "q": q,
        "distinct_q": len(distinct),
        "independent_record_reads": sum(visits),
        "independent_bit_writes": q,
        "independent_total_ops": sum(visits) + q,
        "duplicate_cache_record_reads": distinct_visits,
        "duplicate_cache_saved_reads": sum(visits) - distinct_visits,
        "census_record_reads": reachable,
        "census_internal_bit_writes": N,
        "census_output_bit_writes": q,
        "census_total_ops": reachable + N + q,
        "census_beats_independent_record_reads": reachable < sum(visits),
        "census_beats_independent_total_ops": reachable + N < sum(visits),
    }


def is_self_similar_doubling_chain(slp: SLP1Builder) -> bool:
    """True iff every cat node on the root path has identical children (hash-consed)."""
    if slp.root < 0:
        return False
    u = slp.root
    while True:
        node = slp.nodes[u]
        if node.op == "bit":
            return True
        if node.left != node.right:
            return False
        u = node.left


# ---------------------------------------------------------------------------
# CA cone: batch memoization and interval-union formulas
# ---------------------------------------------------------------------------


def cone_batch_formula(N: int, T: int, q: int) -> Dict[str, int]:
    """Closed form for a contiguous block of q targets at time T on ring N.

    Required distinct cells at time s (0 <= s <= T) form one cyclic interval of
    length min(N, q + 2(T-s)).  Rule evaluations occur at levels s=1..T;
    base SLP queries at s=0.
    """
    if not (1 <= q <= N) or T < 0:
        raise ValueError((N, T, q))
    s = min(T, (N - q) // 2 + 1)
    rule_evals = s * (q + s - 1) + (T - s) * N
    base_queries = min(N, q + 2 * T)
    return {
        "N": N,
        "T": T,
        "q": q,
        "unsaturated_levels": s,
        "rule_evals": rule_evals,
        "base_queries": base_queries,
    }


def cone_required_level_sets(
    N: int, T: int, targets: Sequence[int]
) -> List[Tuple[int, ...]]:
    """Exact required cell sets at levels 0..T for arbitrary target list."""
    levels: List[Tuple[int, ...]] = []
    for s in range(T + 1):
        r = T - s
        cells = set()
        for target in targets:
            for delta in range(-r, r + 1):
                cells.add((target + delta) % N)
        levels.append(tuple(sorted(cells)))
    return levels


def ca_cone_batch_from_slp(
    slp: SLP1Builder, rule: int, T: int, targets: Sequence[int], ring_width: int
) -> Dict[str, Any]:
    """Shared memoized causal-cone evaluation for a batch of targets."""
    N = ring_width
    if slp.root < 0 or slp.nodes[slp.root].length != N:
        raise ValueError("SLP length must equal ring_width")
    memo: Dict[Tuple[int, int], int] = {}
    base_cache: Dict[int, int] = {}
    stats = {"rule_evals": 0, "base_queries": 0, "slp_visits": 0}

    def get(step: int, pos: int) -> int:
        pos %= N
        key = (step, pos)
        if key in memo:
            return memo[key]
        if step == 0:
            if pos in base_cache:
                value = base_cache[pos]
            else:
                value, visits = slp1_query(slp, pos)
                stats["base_queries"] += 1
                stats["slp_visits"] += visits
                base_cache[pos] = value
            memo[key] = value
            return value
        left = get(step - 1, pos - 1)
        center = get(step - 1, pos)
        right = get(step - 1, pos + 1)
        stats["rule_evals"] += 1
        value = rule_bit(rule, left, center, right)
        memo[key] = value
        return value

    outputs = {t: get(T, t) for t in targets}
    levels = cone_required_level_sets(N, T, targets)
    predicted_rule_evals = sum(len(levels[s]) for s in range(1, T + 1))
    predicted_base = len(levels[0])
    return {
        "outputs": tuple((t, outputs[t]) for t in targets),
        "result_map": outputs,
        "rule_evals": stats["rule_evals"],
        "base_queries": stats["base_queries"],
        "slp_visits": stats["slp_visits"],
        "computed_cells": len(memo),
        "predicted_rule_evals": predicted_rule_evals,
        "predicted_base_queries": predicted_base,
        "rule_evals_match_union": stats["rule_evals"] == predicted_rule_evals,
        "base_queries_match_union": stats["base_queries"] == predicted_base,
        "total_work": stats["rule_evals"] + stats["slp_visits"],
    }


# ---------------------------------------------------------------------------
# Additive rules: exact GF(2) dependency masks and closed-form families
# ---------------------------------------------------------------------------


def additive_kernel(rule: int) -> Tuple[int, ...] | None:
    """Return local GF(2) offsets for an additive rule, or None if nonlinear.

    Offset convention matches ca_step_ring: output at i depends on source
    positions i+offset with offset in {-1, 0, +1}.
    """
    a_l = rule_bit(rule, 1, 0, 0)
    a_c = rule_bit(rule, 0, 1, 0)
    a_r = rule_bit(rule, 0, 0, 1)
    if rule_bit(rule, 0, 0, 0) != 0:
        return None
    for l, c, r in (
        (0, 0, 0),
        (0, 0, 1),
        (0, 1, 0),
        (0, 1, 1),
        (1, 0, 0),
        (1, 0, 1),
        (1, 1, 0),
        (1, 1, 1),
    ):
        expected = (a_l & l) ^ (a_c & c) ^ (a_r & r)
        if rule_bit(rule, l, c, r) != expected:
            return None
    kernel = []
    if a_l:
        kernel.append(-1)
    if a_c:
        kernel.append(0)
    if a_r:
        kernel.append(1)
    return tuple(kernel)


def dependency_coefficients(kernel: Sequence[int], N: int, T: int) -> Tuple[int, ...]:
    """Exact offsets (mod N) with odd parity in x^T[i] as XOR of x^0[i+offset]."""
    coeff = {0}
    for _ in range(T):
        new: set = set()
        for c in coeff:
            for d in kernel:
                v = (c + d) % N
                if v in new:
                    new.remove(v)
                else:
                    new.add(v)
        coeff = new
        if not coeff:
            break
    return tuple(sorted(coeff))


def additive_query_from_slp(
    slp: SLP1Builder, rule: int, T: int, target: int, ring_width: int
) -> Dict[str, Any]:
    N = ring_width
    kernel = additive_kernel(rule)
    if kernel is None:
        raise ValueError(f"rule {rule} is not additive")
    if slp.root < 0 or slp.nodes[slp.root].length != N:
        raise ValueError("SLP length must equal ring_width")
    offsets = dependency_coefficients(kernel, N, T)
    value = 0
    visits = 0
    positions = tuple((target + off) % N for off in offsets)
    for pos in positions:
        bit, v = slp1_query(slp, pos)
        visits += v
        value ^= bit
    return {
        "kernel": kernel,
        "offsets": offsets,
        "support_size": len(offsets),
        "query_positions": positions,
        "slp_visits": visits,
        "result_bit": value,
        "xor_operations": max(0, len(offsets) - 1),
        "total_work": visits + max(0, len(offsets) - 1),
    }


def submasks(T: int) -> Tuple[int, ...]:
    out = []
    a = T
    while True:
        out.append(a)
        if a == 0:
            break
        a = (a - 1) & T
    return tuple(sorted(out))


def is_power_of_two(n: int) -> bool:
    return n >= 1 and (n & (n - 1)) == 0


def rule90_expected_offsets(N: int, T: int) -> Tuple[int, ...]:
    """Offsets for Rule 90 on ring N=2^k: empty if T>=N/2 else -T+2a (a subset T)."""
    if not is_power_of_two(N):
        raise ValueError("Rule-90 closed form is stated for N a power of two")
    if T >= N // 2:
        return ()
    return tuple(sorted({(-T + 2 * a) % N for a in submasks(T)}))


def rule102_expected_offsets(N: int, T: int) -> Tuple[int, ...]:
    """Offsets for Rule 102 on ring N=2^k: empty if T>=N else a (a subset T)."""
    if not is_power_of_two(N):
        raise ValueError("Rule-102 closed form is stated for N a power of two")
    if T >= N:
        return ()
    return tuple(sorted({a % N for a in submasks(T)}))


def rule150_period(N: int) -> int:
    """Exact period of Rule 150 on ring N=2^k (k>=1): N/2, with N=2 -> 1."""
    if not is_power_of_two(N):
        raise ValueError("Rule-150 period is stated for N a power of two")
    return max(1, N // 2)


# ---------------------------------------------------------------------------
# Bounded exhaustive essential-variable counts (exact finite truth tables)
# ---------------------------------------------------------------------------


def simulate_rule_ring_table(rule: int, N: int, T: int, max_states: int = 4096):
    """Truth table rows: for every initial row x (bit i = x_i), output row at T."""
    if (1 << N) > max_states:
        raise ValueError("bounded table cap exceeded")
    table: List[Tuple[int, ...]] = []
    for x in range(1 << N):
        row = tuple((x >> i) & 1 for i in range(N))
        cur = row
        for _ in range(T):
            cur = tuple(
                rule_bit(rule, cur[(i - 1) % N], cur[i], cur[(i + 1) % N])
                for i in range(N)
            )
        table.append(cur)
    return table


def essential_variables_from_table(
    table: Sequence[Sequence[int]], N: int, target: int
) -> Tuple[int, ...]:
    """Indices of initial variables that affect x^T[target] in the full table."""
    ess = []
    for j in range(N):
        bit = 1 << j
        found = False
        for x in range(1 << N):
            if x & bit:
                continue
            if table[x][target] != table[x | bit][target]:
                found = True
                break
        if found:
            ess.append(j)
    return tuple(ess)
