"""Output-frame actions (translations/reflections) and wiring cost models.

Frame notation: frame (r, s) acts on the OUTPUT vector y of F by
    y' = S^s R^r y,          (S y)_i = y_{i+1},  (R y)_i = y_{-i}.
Thus the frame-changed graph matrix is F_{r,s} = S^s R^r F (rows permuted).
The equivalent permutation of output wires (old site -> new site) is
    sigma(j) = ((-1)^r * j - s) mod N.

Concrete charged models (all evaluated exactly by `frame_costs`):
  C_hop  = sum_j d_cyc(j, sigma(j))
           total cyclic wire-edge traversals required to route the N output
           wires; a lower bound on any nearest-neighbor SWAP routing because
           one adjacent SWAP moves two wires by one edge (2 * #SWAP >= C_hop).
  C_cut  = #{j : block(j) != block(sigma(j))}
           number of output bits whose destination party block differs from
           their source block: communication across the three spatial cuts.
  D_lb   = max_j d_cyc(j, sigma(j))
           light-cone / parallel-depth lower bound for any nearest-neighbor
           routing or depth-limited causal circuit (speed 1).
  C_swap = d * (N - d), d = min(s, N - s), defined for orientation-preserving
           translations (r = 0); exact minimum number of adjacent SWAP gates
           on the N-cycle for a cyclic rotation by s (checked by BFS for
           N <= 8 in the test suite).
"""

from experiments.frames.gf2 import reflect_rows, shift_rows
from experiments.frames.stabilizer import normal_form_price_bounds, stabilizer_profile


def frame_matrix(F, r, s):
    """Graph matrix after output frame (r, s): F_{r,s} = S^s R^r F."""
    M = reflect_rows(F) if r else F
    return shift_rows(M, s)


def frame_permutation(r, s, n):
    """Old output site -> new output site for frame (r, s)."""
    return [((j if r == 0 else -j) - s) % n for j in range(n)]


def cyclic_distance(a, b, n):
    d = (a - b) % n
    return min(d, n - d)


def frame_costs(r, s, n, t):
    """Return the concrete wiring/causal costs of frame (r, s)."""
    if n != 3 * t:
        raise ValueError("C_cut block size requires n == 3*t")
    sigma = frame_permutation(r, s, n)
    dists = [cyclic_distance(j, sigma[j], n) for j in range(n)]
    c_hop = sum(dists)
    d_lb = max(dists) if dists else 0
    c_cut = sum(1 for j in range(n) if (j // t) != (sigma[j] // t))
    c_swap = None
    if r == 0:
        d = min(s % n, n - (s % n))
        c_swap = d * (n - d)
    return {
        "C_hop": c_hop,
        "C_cut": c_cut,
        "D_lb": d_lb,
        "C_swap": c_swap,
    }


def frame_row(F, r, s, t):
    """All computed invariants and costs for one frame."""
    n = 3 * t
    Fs = frame_matrix(F, r, s)
    prof = stabilizer_profile(Fs, t)
    lower, upper = normal_form_price_bounds(prof["g"], prof["e"], prof["s"])
    costs = frame_costs(r, s, n, t)
    g = prof["g"]
    e = prof["e"]
    sv = prof["s"]
    return {
        "r": r,
        "s": s,
        "g": g,
        "e_AB": e[0],
        "e_BC": e[1],
        "e_CA": e[2],
        "s_A": sv[0],
        "s_B": sv[1],
        "s_C": sv[2],
        "price_L": lower,
        "price_U": upper,
        "C_hop": costs["C_hop"],
        "C_cut": costs["C_cut"],
        "D_lb": costs["D_lb"],
        "C_swap": costs["C_swap"],
    }


def enumerate_frames(F, t):
    """All 2*(3t) dihedral output frames for an N=3t ring map."""
    n = 3 * t
    if len(F) != n:
        raise ValueError("ring map must be N=3t")
    rows = []
    for r in (0, 1):
        for s in range(n):
            rows.append(frame_row(F, r, s, t))
    return rows


def _best_price_row(rows):
    """Frame with minimum upper static price; tie-break minimum C_hop, C_cut."""
    min_u = min(row["price_U"] for row in rows)
    candidates = [row for row in rows if abs(row["price_U"] - min_u) <= 1e-12]
    return min(
        candidates,
        key=lambda row: (
            row["price_L"],
            row["C_hop"],
            row["C_cut"],
            row["D_lb"],
            row["r"],
            row["s"],
        ),
    )


def _worst_price_row(rows):
    """Frame with maximum upper static price; tie-break maximum lower price."""
    max_u = max(row["price_U"] for row in rows)
    candidates = [row for row in rows if abs(row["price_U"] - max_u) <= 1e-12]
    return max(
        candidates,
        key=lambda row: (row["price_L"], row["C_hop"], row["r"], row["s"]),
    )


def summarize_frames(rows):
    """Summarize fixed lab, best moving, worst frames and price intervals."""
    lab = [row for row in rows if row["r"] == 0 and row["s"] == 0][0]
    best = _best_price_row(rows)
    worst = _worst_price_row(rows)
    min_l = min(row["price_L"] for row in rows)
    min_u = min(row["price_U"] for row in rows)
    max_u = max(row["price_U"] for row in rows)
    return {
        "lab": lab,
        "best": best,
        "worst": worst,
        "min_price_L": min_l,
        "min_price_U": min_u,
        "max_price_U": max_u,
        "min_L_frame": min(
            (row for row in rows if abs(row["price_L"] - min_l) <= 1e-12),
            key=lambda row: (row["price_U"], row["C_hop"], row["r"], row["s"]),
        ),
    }


def _translation_swap_count_bfs(n):
    """BFS shortest adjacent-SWAP distance on C_n for rotations and reflections.

    Only used for small n in tests to validate `translation_swap_count`.
    Returns dict {(r, s): distance}.
    """
    from collections import deque

    start = tuple(range(n))
    dq = deque([start])
    dist = {start: 0}
    while dq:
        cur = dq.popleft()
        d = dist[cur]
        for i in range(n):
            j = (i + 1) % n
            lst = list(cur)
            lst[i], lst[j] = lst[j], lst[i]
            nxt = tuple(lst)
            if nxt not in dist:
                dist[nxt] = d + 1
                dq.append(nxt)
    out = {}
    for r in (0, 1):
        for s in range(n):
            sigma_old_to_new = frame_permutation(r, s, n)
            token_at_position = [0] * n
            for old_site, new_site in enumerate(sigma_old_to_new):
                token_at_position[new_site] = old_site
            out[(r, s)] = dist[tuple(token_at_position)]
    return out


def translation_swap_count(n, s):
    """Exact minimum adjacent SWAPs on C_n for rotation by s."""
    d = min(s % n, n - (s % n))
    return d * (n - d)
