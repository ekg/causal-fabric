"""Alice/Bob one-message apex prediction for a radius-one CA light cone."""

from __future__ import annotations

from itertools import product
from typing import Dict, List, Sequence, Tuple

from .benchmark import ceil_log2
from .linalg import gf2_rank, fraction_rank, rank_mod_prime, rational_rank
from .rules import rule_bit


def evolve_apex(rule: int, h: int, cone_bits: Sequence[int]) -> int:
    """Evolve a radius-one light cone of length 2h+1 to its apex bit.

    Cone positions are ordered from left to right; the apex is the centre
    position at time 0 and the single remaining cell after h shrinking
    updates.  Each update replaces a window of length L by length L-2.
    """
    if len(cone_bits) != 2 * h + 1:
        raise ValueError("cone width must be 2h+1")
    cur = list(cone_bits)
    for _ in range(h):
        cur = [
            rule_bit(rule, cur[j], cur[j + 1], cur[j + 2])
            for j in range(len(cur) - 2)
        ]
    if len(cur) != 1:
        raise AssertionError("light cone did not shrink to one cell")
    return cur[0]


def split_indices(h: int, split: str = "left_rest") -> Tuple[List[int], List[int]]:
    """Partition cone positions 0..2h (left to right) into Alice and Bob."""
    L = 2 * h + 1
    if split == "left_rest":
        # Alice gets the h left-wing cells (offsets -h..-1);
        # Bob gets centre and right wing (offsets 0..h).
        return list(range(h)), list(range(h, L))
    if split == "rest_right":
        # Mirror split: Alice gets offsets -h..0, Bob gets offsets 1..h.
        return list(range(h + 1)), list(range(h + 1, L))
    raise ValueError(f"unknown split {split}")


def _cone_from_ab(
    a: int,
    b: int,
    alice_idx: Sequence[int],
    bob_idx: Sequence[int],
    L: int,
) -> List[int]:
    bits = [0] * L
    for j, pos in enumerate(alice_idx):
        bits[pos] = (a >> j) & 1
    for j, pos in enumerate(bob_idx):
        bits[pos] = (b >> j) & 1
    return bits


def apex_truth_table(
    rule: int, h: int, split: str = "left_rest"
) -> dict:
    """Exact truth-table matrix M[a][b] = apex_bit(rule, h; a, b)."""
    if h < 1:
        raise ValueError("require h >= 1")
    L = 2 * h + 1
    alice_idx, bob_idx = split_indices(h, split)
    na = 1 << len(alice_idx)
    nb = 1 << len(bob_idx)
    matrix: List[List[int]] = []
    row_tuples: List[Tuple[int, ...]] = []
    for a in range(na):
        row = []
        for b in range(nb):
            bits = _cone_from_ab(a, b, alice_idx, bob_idx, L)
            row.append(evolve_apex(rule, h, bits))
        row_tuples.append(tuple(row))
        matrix.append(row)
    distinct_rows = sorted(set(row_tuples))
    row_count = len(distinct_rows)
    row_id = {row: i for i, row in enumerate(distinct_rows)}
    message_of_alice = {a: row_id[row_tuples[a]] for a in range(na)}
    decoder = {
        (mid, b): row[b]
        for mid, row in enumerate(distinct_rows)
        for b in range(nb)
    }
    # Verify the explicit one-message protocol.
    protocol_ok = all(
        decoder[(message_of_alice[a], b)] == matrix[a][b]
        for a in range(na)
        for b in range(nb)
    )
    return {
        "rule": rule,
        "h": h,
        "split": split,
        "cone_width": L,
        "alice_indices": alice_idx,
        "bob_indices": bob_idx,
        "n_alice_bits": len(alice_idx),
        "n_bob_bits": len(bob_idx),
        "matrix": matrix,
        "row_tuples": row_tuples,
        "distinct_row_count": row_count,
        "message_bits": ceil_log2(row_count),
        "message_of_alice": message_of_alice,
        "decoder": decoder,
        "protocol_ok": protocol_ok,
    }


def graph_tensor_ranks(
    matrix: Sequence[Sequence[int]],
) -> Dict[str, Dict[str, int]]:
    """Static flattening ranks of the declared 3-party graph tensor.

    Parties: A (Alice input), B (Bob input), C (one apex output bit).
    T[a,b,c] = 1 iff c = matrix[a][b].  Ranks are exact over Q and GF(2);
    these are static tensor ranks on this declared grouping, not a bound on
    the one-message protocol unless a bridge is supplied.
    """
    na = len(matrix)
    nb = len(matrix[0]) if na else 0
    # A | (B,C): rows a, columns (b,c) encoded as b*2+c.
    def mat_A_BC() -> List[List[int]]:
        M = [[0] * (nb * 2) for _ in range(na)]
        for a in range(na):
            for b in range(nb):
                M[a][2 * b + matrix[a][b]] = 1
        return M

    # B | (A,C): rows b, columns (a,c).
    def mat_B_AC() -> List[List[int]]:
        M = [[0] * (na * 2) for _ in range(nb)]
        for b in range(nb):
            for a in range(na):
                M[b][2 * a + matrix[a][b]] = 1
        return M

    # C | (A,B): rows c, columns (a,b).
    def mat_C_AB() -> List[List[int]]:
        M = [[0] * (na * nb) for _ in range(2)]
        for a in range(na):
            for b in range(nb):
                M[matrix[a][b]][a * nb + b] = 1
        return M

    # (A,B) | C: rows (a,b), columns c (same rank as C|AB).
    out = {}
    for name, M in (
        ("A|BC", mat_A_BC()),
        ("B|AC", mat_B_AC()),
        ("C|AB", mat_C_AB()),
    ):
        out[name] = {
            "rational_rank": rational_rank(M),
            "gf2_rank": gf2_rank(M),
            "rank_mod_1000003": rank_mod_prime(M, 1000003),
        }
    return out


def apex_report(rule: int, h: int, split: str = "left_rest") -> dict:
    tt = apex_truth_table(rule, h, split)
    M = tt["matrix"]
    q_rank = rational_rank(M)
    gf2 = gf2_rank(M)
    mod = rank_mod_prime(M, 1000003)
    D = tt["distinct_row_count"]
    # Proved rank lower bound on message bits (see bridge_statement).
    rank_lower_bound_ok = (q_rank <= D) and (gf2 <= D)
    report = {
        "rule": rule,
        "h": h,
        "split": split,
        "matrix_shape": [len(M), len(M[0]) if M else 0],
        "distinct_row_count": D,
        "message_bits": tt["message_bits"],
        "protocol_ok": tt["protocol_ok"],
        "communication_matrix_rational_rank": q_rank,
        "communication_matrix_gf2_rank": gf2,
        "communication_matrix_rank_mod_1000003": mod,
        "log2_rational_rank": (
            None if q_rank == 0 else __import__("math").log2(q_rank)
        ),
        "log2_distinct_rows": __import__("math").log2(D),
        "rank_leq_distinct_rows": rank_lower_bound_ok,
        "graph_tensor_ranks": graph_tensor_ranks(M),
    }
    if len(M) * (len(M[0]) if M else 0) <= 4096:
        report["communication_matrix_fraction_rank"] = fraction_rank(M)
    return report


BRIDGE_STATEMENT = {
    "proved": (
        "For a Boolean function f(a,b), let D be the number of distinct rows "
        "of the 0/1 truth table M_f (rows Alice inputs, columns Bob inputs). "
        "A deterministic one-message protocol from Alice to Bob that outputs "
        "f(a,b) exists iff Alice's message separates all distinct rows, so "
        "the exact message count is D (and the message alphabet needs "
        "ceil(log2 D) bits). Over any field F, rank_F(M_f) <= number of "
        "distinct rows = D, hence log2 D >= log2 rank_F(M_f) and "
        "ceil(log2 D) >= ceil(log2 rank_F(M_f)) for rank>=1.  Thus a field "
        "rank of the communication matrix is a proved lower bound on message "
        "bits, not an upper bound.  The same inequality applies to the "
        "A|BC flattening rank of the graph tensor: its rows are distinct "
        "whenever Alice row functions are distinct, and its rank is at most "
        "the number of distinct rows."
    ),
    "conditional": (
        "Tripartite multipartite quantities such as stabilizer GHZ/EPR counts "
        "(g,e) or general tensor restriction prices are computed on the "
        "declared graph-tensor grouping.  They bound deterministic one-message "
        "communication only if a bridge is proved in an explicit free-"
        "operation model: a restriction/price inequality converting the "
        "communication matrix or protocol into the declared tensor resource.  "
        "No such bridge is asserted here for arbitrary nonlinear apex "
        "functions, and we do not use multipartite g/e as a predictor of "
        "message count.  Comparisons in this lane are reported as static "
        "rank quantities or as conditional/conjectural."
    ),
}
