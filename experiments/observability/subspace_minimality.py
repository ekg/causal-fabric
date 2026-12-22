"""Exact minimality checks for greedy grouped-cover failures over GF(2)."""

from __future__ import annotations

from itertools import combinations


def all_subspaces(n: int) -> list[list[int]]:
    from .gf2 import rowspace_basis

    subs: set[tuple[int, ...]] = set()
    vecs = list(range(1, 1 << n))
    for k in range(0, n + 1):
        for comb in combinations(vecs, k):
            subs.add(tuple(rowspace_basis(list(comb))))
    return [list(s) for s in sorted(subs, key=lambda b: (len(b), b))]


def exhaustive_three_location_analysis(n: int) -> dict:
    """Enumerate all ordered triples of subspaces of GF(2)^n.

    Compares exact minimum group cover (target = span of the three traces) with
    deterministic greedy (max marginal rank, smallest index tie-break), and
    tracks whether any failure has a strict unique max-rank first greedy pick
    (which would fail under every greedy tie-breaking rule).
    """
    from .gf2 import rowspace_basis

    subs = all_subspaces(n)
    idx = {tuple(s): i for i, s in enumerate(subs)}
    dims = [len(s) for s in subs]
    m = len(subs)
    pair_dim = [[0] * m for _ in range(m)]
    pair_idx = [[0] * m for _ in range(m)]
    for i in range(m):
        for j in range(m):
            b = rowspace_basis(subs[i] + subs[j])
            pair_idx[i][j] = idx[tuple(b)]
            pair_dim[i][j] = len(b)

    total = 0
    failures = 0
    strict_first_failures = 0
    example = None
    strict_example = None
    for i in range(m):
        for j in range(m):
            ij = pair_idx[i][j]
            dij = pair_dim[i][j]
            for k in range(m):
                total += 1
                union_dim = pair_dim[ij][k]
                ranks = (dims[i], dims[j], dims[k])
                if max(ranks) == union_dim:
                    exact = 1
                elif max(dij, pair_dim[i][k], pair_dim[j][k]) == union_dim:
                    exact = 2
                else:
                    exact = 3
                # Deterministic greedy: pick first max rank (smallest position
                # on ties), then max marginal gain among remaining (smallest
                # position on ties).
                first = 0
                if ranks[1] > ranks[first]:
                    first = 1
                if ranks[2] > ranks[first]:
                    first = 2
                cur_dim = ranks[first]
                if cur_dim >= union_dim:
                    greedy = 1
                else:
                    remaining = [p for p in range(3) if p != first]
                    gains = {
                        p: pair_dim[(i, j, k)[first]][(i, j, k)[p]] - cur_dim
                        for p in remaining
                    }
                    second = remaining[0]
                    if gains[remaining[1]] > gains[second]:
                        second = remaining[1]
                    cur_dim = pair_dim[(i, j, k)[first]][(i, j, k)[second]]
                    greedy = 2 if cur_dim >= union_dim else 3
                if greedy > exact:
                    failures += 1
                    if example is None:
                        example = {
                            "subspaces": [subs[i], subs[j], subs[k]],
                            "dims": list(ranks),
                            "exact": exact,
                            "greedy": greedy,
                        }
                    if ranks[0] > max(ranks[1], ranks[2]):
                        strict_first_failures += 1
                        if strict_example is None:
                            strict_example = {
                                "subspaces": [subs[i], subs[j], subs[k]],
                                "dims": list(ranks),
                                "exact": exact,
                                "greedy": greedy,
                            }
    return {
        "n": n,
        "num_subspaces": m,
        "ordered_triples": total,
        "greedy_failures": failures,
        "strict_first_pick_failures": strict_first_failures,
        "example": example,
        "strict_example": strict_example,
    }

def strict_first_pick_analysis(n: int) -> dict:
    """Exhaustive scan of triples where greedy's first pick has strict max rank.

    Only ordered triples with dim(T0) > max(dim(T1), dim(T2)) are visited;
    greedy always picks T0 first, so any failure is independent of greedy
    tie-breaking.  Returns counts and an example if one exists.
    """
    from .gf2 import rowspace_basis

    subs = all_subspaces(n)
    idx = {tuple(s): i for i, s in enumerate(subs)}
    dims = [len(s) for s in subs]
    m = len(subs)
    pair_dim = [[0] * m for _ in range(m)]
    pair_idx = [[0] * m for _ in range(m)]
    for i in range(m):
        for j in range(i, m):
            b = rowspace_basis(subs[i] + subs[j])
            p = idx[tuple(b)]
            d = len(b)
            pair_dim[i][j] = pair_dim[j][i] = d
            pair_idx[i][j] = pair_idx[j][i] = p
    by_dim: dict[int, list[int]] = {}
    for i, d in enumerate(dims):
        by_dim.setdefault(d, []).append(i)
    checked = 0
    strict_failures = 0
    example = None
    for rank0 in range(1, n + 1):
        others = [x for d in range(0, rank0) for x in by_dim.get(d, [])]
        for i in by_dim.get(rank0, []):
            row_i = pair_dim[i]
            for j in others:
                dij = row_i[j]
                for k in others:
                    checked += 1
                    union_dim = pair_dim[pair_idx[i][j]][k]
                    ranks = (dims[i], dims[j], dims[k])
                    if max(ranks) == union_dim:
                        exact = 1
                    elif max(dij, row_i[k], pair_dim[j][k]) == union_dim:
                        exact = 2
                    else:
                        exact = 3
                    cur_dim = dims[i]
                    if cur_dim >= union_dim:
                        greedy = 1
                    else:
                        gains = {j: dij - cur_dim, k: row_i[k] - cur_dim}
                        second = j if gains[j] >= gains[k] else k
                        cur_dim = pair_dim[i][second]
                        greedy = 2 if cur_dim >= union_dim else 3
                    if greedy > exact:
                        strict_failures += 1
                        if example is None:
                            example = {
                                "subspaces": [subs[i], subs[j], subs[k]],
                                "dims": list(ranks),
                                "exact": exact,
                                "greedy": greedy,
                                "union_dim": union_dim,
                            }
    return {
        "n": n,
        "num_subspaces": m,
        "strict_pattern_triples_checked": checked,
        "strict_first_pick_failures": strict_failures,
        "example": example,
    }
