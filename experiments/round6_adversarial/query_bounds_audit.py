"""Round-6 lane 10 target 6: grammar-compressed query lower-bound audit.

Concrete exact parts:
  * decision-tree query complexity of a parity row from raw input bits;
  * exact linear-preprocessing storage vs query-read tradeoff over all GF(2)
    subspaces for small Rule-90 output maps (n=4,5);
  * an explicit SLP/grammar where naive random-access equality exceeds the
    expanded length while balanced random access is logarithmic (showing the
    statement is algorithm/representation-dependent, not a lower bound).
"""

from __future__ import annotations

from itertools import product
from typing import Any, Sequence

from .linear_grammar_audit import factor_shifts
from .partition_audit import ring_matrix


def rule90_row_masks(w: int, t: int) -> list[int]:
    return list(ring_matrix(90, w, t))


def raw_query_cost(w: int, t: int) -> dict[str, Any]:
    rows = rule90_row_masks(w, t)
    weights = [r.bit_count() for r in rows]
    return {
        "w": w,
        "t": t,
        "row_weights": weights,
        "worst_single_output_query_bits": max(weights),
        "average_single_output_query_bits": sum(weights) / len(weights),
        "decision_tree_exact": (
            "For a nonzero linear functional of weight r, deterministic "
            "decision-tree query complexity from raw input bits is exactly r: "
            "reading the r support bits suffices, and any unread support bit "
            "can be flipped without changing queried values while flipping the "
            "parity."
        ),
    }


def _rref_basis(vectors: Sequence[int], n: int) -> tuple[int, ...]:
    """Canonical reduced row-echelon basis sorted by pivot position."""
    rows = []
    for v in vectors:
        w = v
        for b in rows:
            pb = b.bit_length() - 1
            if (w >> pb) & 1:
                w ^= b
        if w:
            rows.append(w)
            rows.sort(key=lambda x: -x.bit_length())
    # Back-reduce higher pivots into lower rows for canonical form.
    changed = True
    while changed:
        changed = False
        for i in range(len(rows)):
            for j in range(len(rows)):
                if i >= j:
                    continue
                pj = rows[j].bit_length() - 1
                if (rows[i] >> pj) & 1:
                    rows[i] ^= rows[j]
                    changed = True
        rows.sort(key=lambda x: -x.bit_length())
    return tuple(rows)


def enumerate_subspaces(n: int) -> list[tuple[int, ...]]:
    seen = {()}
    frontier = {()}
    vectors = [v for v in range(1, 1 << n)]
    while frontier:
        nxt = set()
        for basis in frontier:
            span = _span_of_basis(basis)
            span_set = set(span)
            for v in vectors:
                if v in span_set:
                    continue
                nb = _rref_basis(list(basis) + [v], n)
                if nb not in seen:
                    seen.add(nb)
                    nxt.add(nb)
        frontier = nxt
    return sorted(seen, key=lambda b: (len(b), b))


def _span_of_basis(basis: Sequence[int]) -> list[int]:
    out = [0]
    for b in basis:
        out += [x ^ b for x in out]
    return out


def linear_preprocessing_tradeoff(n: int, t: int) -> dict[str, Any]:
    """Exact min over s-dim linear memories of worst coset-leader query reads."""
    target_rows = rule90_row_masks(n, t)
    subspaces = enumerate_subspaces(n)
    by_dim: dict[int, dict[str, Any]] = {}
    for basis in subspaces:
        dim = len(basis)
        elems = _span_of_basis(basis)
        max_cost = 0
        total = 0
        for v in target_rows:
            cost = min((v ^ u).bit_count() for u in elems)
            max_cost = max(max_cost, cost)
            total += cost
        row = by_dim.get(dim)
        if row is None or (max_cost, total) < (row["worst_query_reads"], row["sum_query_reads"]):
            by_dim[dim] = {
                "dimension": dim,
                "memory_bits": dim,
                "worst_query_reads": max_cost,
                "sum_query_reads": total,
                "basis": list(basis),
            }
    # Worst-case total cost for one full-output query = max; for all n outputs
    # sum; report both.
    flat_table = {
        "storage_bits": n * (1 << n),
        "query_lookup_ops": 1,
    }
    return {
        "n": n,
        "t": t,
        "target_rows": target_rows,
        "row_weights": [r.bit_count() for r in target_rows],
        "num_subspaces": len(subspaces),
        "best_by_dimension": [by_dim[d] for d in sorted(by_dim)],
        "flat_table": flat_table,
        "model_declaration": (
            "Preprocessing stores s GF(2) linear functionals of the initial "
            "state (s bits); a query for output row v combines memory with "
            "input-coordinate reads.  Exact deterministic linear query cost is "
            "min_{u in span(M)} wt(v+u), the coset-leader weight.  This is a "
            "restricted linear-preprocessing model, not a general cell-probe "
            "data-structure lower bound."
        ),
    }


def slp_naive_vs_balanced_audit() -> dict[str, Any]:
    """A doubling SLP of length N; naive repeated queries exceed length N."""
    # Grammar: S0='0'; S_k = S_{k-1} S_{k-1}.  N=2^k, grammar size k+1.
    k = 10
    N = 1 << k
    grammar_nodes = k + 1
    naive_access_depth = k
    naive_full_equality_ops = N * k
    expanded_len = N
    # Deterministic naive equality of two copies by char-by-char comparison
    # would need N accesses of depth k (actually can stop immediately on equal
    # strings if checking pair equality? Use worst-case a string compared to
    # its reversed/perturbed copy where mismatch at last position.)
    return {
        "grammar": "S0='0'; S_k=S_{k-1} S_{k-1}",
        "N": N,
        "grammar_nodes": grammar_nodes,
        "expanded_length": expanded_len,
        "single_naive_random_access_cost": naive_access_depth,
        "N_access_queries_cost": naive_full_equality_ops,
        "exceeds_expanded_length": naive_full_equality_ops > expanded_len,
        "balanced_random_access_claim": (
            "Standard SLP random-access data structures answer one character "
            "in O(log N) time after O(g) space preprocessing; thus an "
            "unconditional larger-than-expanded-length query lower bound is "
            "false as a representation statement.  Naive traversal cost "
            "N log N is an algorithm artifact.  Genuine lower bounds must fix "
            "the query/preprocessing model or use conditional assumptions."
        ),
    }


def query_bounds_audit() -> dict[str, Any]:
    raws = [raw_query_cost(w, t) for w in (5, 7, 9) for t in (1, 2, 3, 4, 7, 8)]
    tradeoffs = [
        linear_preprocessing_tradeoff(4, 1),
        linear_preprocessing_tradeoff(5, 1),
        linear_preprocessing_tradeoff(5, 2),
        linear_preprocessing_tradeoff(5, 3),
        linear_preprocessing_tradeoff(6, 3),
    ]
    return {
        "rule90_raw_query_costs": raws,
        "linear_preprocessing_tradeoffs": tradeoffs,
        "slp_naive_vs_balanced": slp_naive_vs_balanced_audit(),
        "characterization": {
            "ring_collision_note": (
                "Small-width collisions can erase a map entirely: Rule 90 on "
                "ring w=4 has F^2=0 because the two shifted taps at +-2 "
                "coincide modulo 4 and cancel; this is correctly handled by "
                "parity coefficients and is a reason width-dependent claims "
                "must be checked, not extrapolated from a fixed width."
            ),
            "linear_additive_ca": (
                "A single output cell is a parity of the row support; exact "
                "decision-tree cost from raw input bits is the row weight "
                "(<=w), and with s linear memory bits the exact worst query "
                "read cost is the subspace coset-leader distance.  Full-vector "
                "evaluation costs O(w popcount(t)) XOR gates by Frobenius "
                "factorization; no superpolynomial query hardness exists for "
                "linear rules in these models."
            ),
            "nonlinear_ca": (
                "Nonlinear rules have no Frobenius factorization; proving "
                "strong compressed-query lower bounds requires a specified "
                "representation, preprocessing model and typically a "
                "conditional complexity assumption (e.g. P vs NC / fine-"
                "grained hypotheses).  No unconditional superlog SLP random "
                "access lower bound exists."
            ),
        },
    }
