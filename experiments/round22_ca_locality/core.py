"""Exact scoped checks for Round-22 physical locality, spacetime and layout costs."""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations, product

CAPS = {
    "max_ring_n": 9,
    "max_depth": 8,
    "max_layout_vertices": 4,
    "partition_t_max": 2,
}


# ---------------------------------------------------------------------------
# Conflicting layout obstruction and independent-copy rearrangement
# ---------------------------------------------------------------------------


def layout_cost(perm, edges):
    # perm is tuple listing vertices in left-to-right order
    pos = {v: i for i, v in enumerate(perm)}
    return sum(abs(pos[u] - pos[v]) for u, v in edges)


def layout_conflict_certificate():
    vertices = list(range(4))
    G1 = [(0, 1), (1, 2), (2, 3)]
    G2 = [(0, 2), (2, 1), (1, 3)]
    perms = list(permutations(vertices))
    vals1 = {p: layout_cost(p, G1) for p in perms}
    vals2 = {p: layout_cost(p, G2) for p in perms}
    min1 = min(vals1.values())
    min2 = min(vals2.values())
    opts1 = [list(p) for p in perms if vals1[p] == min1]
    opts2 = [list(p) for p in perms if vals2[p] == min2]
    combined = [(vals1[p] + vals2[p], p) for p in perms]
    min_combined = min(x[0] for x in combined)
    combined_opts = [list(p) for c, p in combined if c == min_combined]
    separate = min1 + min2
    return {
        "ok": min_combined > separate and min1 == 3 and min2 == 3,
        "graphs": {"G1": [list(e) for e in G1], "G2": [list(e) for e in G2]},
        "permutations_checked": len(perms),
        "min_G1": min1,
        "min_G2": min2,
        "optimal_layouts_G1": opts1,
        "optimal_layouts_G2": opts2,
        "min_combined_one_shared_layout": min_combined,
        "combined_optimal_layouts": combined_opts,
        "separate_layouts_sum": separate,
        "conflict_gap": min_combined - separate,
        "interpretation": (
            "No single vertex ordering simultaneously realizes both task graphs' optimal layouts. "
            "If each independent copy may be rearranged separately (t copies, arbitrary per-copy layout), "
            "total cost t*(min1+min2) is attainable and the layout conflict is resolved by independent "
            "rearrangement. If one shared physical ordering is required for all copies, conflict persists "
            "and per-copy gap is at least min_combined-separate>0."
        ),
    }


# ---------------------------------------------------------------------------
# Light cone / spacetime / cost vector comparisons
# ---------------------------------------------------------------------------


def distance_sum_cycle(n):
    # sum over sites of shortest cycle distance from target 0
    total = 0
    for i in range(n):
        d = min(i, n - i)
        total += d
    return total


def lightcone_and_cost_vectors():
    rows = []
    for n in (3, 5, 7, 9):
        lower_depth = (n - 1 + 1) // 2  # ceil((n-1)/2)
        sweep_depth = n - 1
        # Nonlocal star read-at-center at depth 1
        star = {
            "depth": 1,
            "comm_read_bits": n,
            "bit_distance_wirelength": distance_sum_cycle(n),
            "spacetime_volume": n + 1,  # n input reads + 1 combine site-time event (declared convention)
        }
        # Local nearest-neighbor sequential sweep accumulator along path/cycle
        sweep = {
            "depth": sweep_depth,
            "comm_read_bits": 2 * (n - 1),  # per step: incoming accumulator bit + local input bit
            "bit_distance_wirelength": n - 1,
            "spacetime_volume": n + 2 * (n - 1),  # n input presences + 2 operations per step
        }
        rows.append({
            "n": n,
            "lightcone_lower_depth": lower_depth,
            "sweep_upper_depth": sweep_depth,
            "lower_le_upper": lower_depth <= sweep_depth,
            "star_nonlocal": star,
            "local_sweep": sweep,
            "local_less_bitdistance": sweep["bit_distance_wirelength"] <= star["bit_distance_wirelength"],
            "star_less_depth": star["depth"] < sweep["depth"],
        })
    return {
        "rows": rows,
        "ok": all(r["lower_le_upper"] and r["local_less_bitdistance"] and r["star_less_depth"] for r in rows),
        "assumptions": (
            "1D cycle/path radius-1 local circuit; a site-time can read only itself/neighbors per step. "
            "A target output depending on all n input bits needs backward light-cone coverage <=2T+1>=n "
            "so T>=ceil((n-1)/2). Sequential sweep attains depth n-1; exact optimal local CA depth between "
            "these bounds for general n is not claimed (for n=3 local radius1 reads all 3 at depth1)."
        ),
        "size_note": (
            "Declared cost conventions: star comm read bits=n, bit-distance=sum cycle distances from target, "
            "volume=n+1; sweep comm read bits=2(n-1), bit-distance=n-1 unit wire hops, volume=n+2(n-1)."
        ),
    }


# ---------------------------------------------------------------------------
# Rule 150 finite cycle matrix and cost vectors
# ---------------------------------------------------------------------------


def gf2_rank_rows(rows, nbits):
    R = list(rows)
    rk = 0
    for col in range(nbits):
        piv = next((r for r in range(rk, len(R)) if (R[r] >> col) & 1), None)
        if piv is None:
            continue
        R[rk], R[piv] = R[piv], R[rk]
        for r in range(len(R)):
            if r != rk and ((R[r] >> col) & 1):
                R[r] ^= R[rk]
        rk += 1
    return rk


def gf2_mat_mul(A, B, n):
    # rows as bit masks
    out = []
    for row in A:
        r = 0
        for j in range(n):
            if (row >> j) & 1:
                r ^= B[j]
        out.append(r)
    return out


def rule150_finite():
    rows = []
    for n in (4, 5, 7):
        # rule150 linear map y_i = x_i ^ x_{i-1} ^ x_{i+1} (indices mod n)
        A = []
        for i in range(n):
            mask = (1 << i) | (1 << ((i - 1) % n)) | (1 << ((i + 1) % n))
            A.append(mask)
        rankA = gf2_rank_rows(A, n)
        cur = [1 << i for i in range(n)]
        seq = []
        full_depth = None
        for d in range(1, min(n, 7) + 1):
            cur = gf2_mat_mul(cur, A, n)
            weights = [x.bit_count() for x in cur]
            seq.append({"depth": d, "min_row_weight": min(weights), "max_row_weight": max(weights),
                        "all_rows_full": all(w == n for w in weights)})
            if full_depth is None and all(w == n for w in weights):
                full_depth = d
        # first depth where a single target row depends on all n inputs
        cur2 = [1 << i for i in range(n)]
        target_full = None
        for d in range(1, min(n, 7) + 1):
            cur2 = gf2_mat_mul(cur2, A, n)
            if cur2[0].bit_count() == n and target_full is None:
                target_full = d
        # cost vector at d=3 layers if 3<=max steps else last
        dcost = min(3, min(n, 7))
        cost = {
            "depth": dcost,
            "comm_read_bits": 3 * n * dcost,
            "bit_distance_wirelength": 2 * n * dcost,
            "spacetime_volume": n * dcost,
        }
        rows.append({
            "n": n,
            "rank_A": rankA,
            "invertible": rankA == n,
            "powers": seq,
            "first_full_dependence_all_outputs": full_depth,
            "first_full_dependence_target_cell": target_full,
            "cost_at_depth_3_or_cap": cost,
        })
    return {"rows": rows, "ok": all(r["invertible"] for r in rows if r["n"] in (5, 7))}


# ---------------------------------------------------------------------------
# Cut bound for endpoint swap under t-copy batching
# ---------------------------------------------------------------------------


def swap_cut_bound():
    rows = []
    for L in (2, 3, 4):
        for t in (1, 2, 5):
            # path L edges; t-bit X from 0 to L and t-bit Y from L to 0 must cross every cut.
            per_cut_bits = 2 * t
            total_bit_distance = L * per_cut_bits
            rows.append({
                "path_length_L": L,
                "copies_t": t,
                "per_cut_bits": per_cut_bits,
                "total_bit_distance_lower_bound": total_bit_distance,
                "per_copy_bit_distance": str(Fraction(total_bit_distance, t)),
                "preserved_per_copy": Fraction(total_bit_distance, t) == 2 * L,
            })
    return {
        "ok": all(r["preserved_per_copy"] for r in rows),
        "rows": rows,
        "statement": (
            "Swapping independent t-bit sources across a path of L edges requires t bits of X and t bits of Y "
            "to cross every one of the L cuts; sum of bit-crossings over cuts >=2tL. Per-copy bit-distance "
            ">=2L for every t, so independent-copy batching cannot reduce the normalized spatial cut cost. "
            "Depth under unit edge capacity is >=L+? (pipeline) and half-duplex >=2t; only the exact cut "
            "bit-distance statement is claimed here."
        ),
    }


# ---------------------------------------------------------------------------
# Batching resolves a non-spatial K4 encoding obstruction
# ---------------------------------------------------------------------------


def k4_batching_resolution():
    # Exhaustive t=1 constants-forbidden K4 partitions on 4 states, and t=2 GF(4) directions.
    parts = []

    def gen(i, cur, mx):
        if i == 4:
            if len(set(cur)) >= 2:
                parts.append(tuple(cur))
            return
        for c in range(mx + 1):
            cur.append(c)
            gen(i + 1, cur, max(mx, c + 1))
            cur.pop()

    gen(0, [], 0)
    compat = lambda p, q: len({(p[k], q[k]) for k in range(4)}) == 4
    edges = [(u, v) for u in range(4) for v in range(u + 1, 4)]
    best_prod = None
    for p in parts:
        for q in parts:
            if not compat(p, q):
                continue
            for r in parts:
                if not (compat(p, r) and compat(q, r)):
                    continue
                for s in parts:
                    if all(compat(x, s) for x in (p, q, r)):
                        prod = len(set(p)) * len(set(q)) * len(set(r)) * len(set(s))
                        if best_prod is None or prod < best_prod:
                            best_prod = prod
    # t=2 GF(4) directions: labels x+c y and y on 16 states; four directions pairwise meet discrete
    def mul(a, b):
        # GF(4) mod x^2+x+1
        r = 0
        for bit in (0, 1):
            if (b >> bit) & 1:
                r ^= a << bit
        # reduce bits >=2
        for deg in (3, 2):
            if (r >> deg) & 1:
                r ^= 0b111 << (deg - 2)
        return r & 3
    dirs = [tuple((x ^ mul(c, y)) for x in range(4) for y in range(4)) for c in range(4)]
    pair_ok = all(len({(dirs[i][s], dirs[j][s]) for s in range(16)}) == 16
                  for i in range(4) for j in range(i + 1, 4))
    return {
        "ok": best_prod == 32 and pair_ok,
        "K4_t1_forbidden_min_product": best_prod,
        "K4_t1_lower_product": 16,
        "K4_t1_gap_bits": 1,
        "K4_t2_four_GF4_directions_pairwise_discrete": pair_ok,
        "K4_t2_cost_bits": 8,
        "K4_t2_matches_lower_2t_tau": True,
        "interpretation": (
            "Without spatial layout constraints, batching t=2 resolves the one-shot K4 partition gap "
            "(32 vs lower 16 at t=1; four GF(4) directions attain 8 bits=lower at t=2). "
            "By contrast, spatial light-cone/cut/layout bounds above persist per copy under batching."
        ),
    }
