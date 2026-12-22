"""Round-2 cross-checks: N=9,t=3 dihedral frames and Rule 90 ordinary times.

Part (1) builds the periodic matrices directly from the rule bit definition
``f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`` and evaluates every dihedral output
frame ``(r,s)`` with the lane-10 convention
``(S u)_i = u_{i+1}``, ``(R u)_i = u_{-i}``, ``F_{r,s} = S^s R^r F``.
It uses this lane's packed GF(2) stabilizer code, independently of lane 10.

Part (2) gives an exact symbolic reduction for periodic ordinary-time Rule 90
on ``N = 3t``.  Let ``q_k = C(t, k/2) mod 2`` for even ``k < t`` (Lucas: the
submasks of ``t``), and let ``L`` be the ``t x t`` lower-triangular Toeplitz
matrix with entries ``q_{i-j}`` for ``i >= j``.  Then
    gamma(t) := nullity_GF(2)(I + (L^{-1} L^T)^3)
equals ``g(t)/2`` for the periodic Rule-90 graph state on ``3t`` cells at time
``t``.  Hence ``g(t) = 2 gamma(t)`` and ``e_AB=e_AC=e_BC=t-gamma(t)``.
"""

from __future__ import annotations

from functools import lru_cache
import json
import math

from experiments.matroids import ca_families, gf2, linear_codes, stabilizer


# ---------------------------------------------------------------------------
# Part 1: independent raw rule matrices and dihedral output frames
# ---------------------------------------------------------------------------


def rule_bit(rule, l, c, h):
    return (rule >> (4 * l + 2 * c + h)) & 1


def raw_periodic_step_rows(rule, N):
    """One-step matrix over GF(2) from the raw rule bit definition."""
    rows = []
    for i in range(N):
        row = 0
        for j in range(N):
            l = 1 if j == (i - 1) % N else 0
            c = 1 if j == i else 0
            h = 1 if j == (i + 1) % N else 0
            if rule_bit(rule, l, c, h):
                row |= 1 << j
        rows.append(row)
    return rows


def gf2_matmul(A, B):
    out = []
    for row_a in A:
        r = 0
        x = row_a
        while x:
            lsb = x & -x
            j = lsb.bit_length() - 1
            r ^= B[j]
            x ^= lsb
        out.append(r)
    return out


def gf2_matpow(A, exponent):
    n = len(A)
    result = [1 << i for i in range(n)]
    base = list(A)
    e = exponent
    while e:
        if e & 1:
            result = gf2_matmul(result, base)
        base = gf2_matmul(base, base)
        e >>= 1
    return result


def raw_periodic_map_rows(rule, N, t):
    return gf2_matpow(raw_periodic_step_rows(rule, N), t)


def frame_rows(F, r, s, N):
    """Rows of ``F_{r,s} = S^s R^r F`` with ``(S u)_i=u_{i+1}``, ``(R u)_i=u_{-i}``."""
    out = []
    for i in range(N):
        idx = ((i + s) if r == 0 else -(i + s)) % N
        out.append(F[idx])
    return out


def dependency_component_sizes(F, N):
    """Connected-component sizes of the bipartite input-output support graph."""
    parent = list(range(2 * N))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    for i in range(N):
        row = F[i]
        while row:
            lsb = row & -row
            j = lsb.bit_length() - 1
            row ^= lsb
            union(j, N + i)
    sizes = {}
    for v in range(2 * N):
        r = find(v)
        sizes[r] = sizes.get(r, 0) + 1
    return tuple(sorted(sizes.values()))


def frame_table(rule, N=9, t=3):
    """All 2N dihedral output frames for one rule, with stabilizer counts."""
    F = raw_periodic_map_rows(rule, N, t)
    rows = []
    for r in (0, 1):
        for s in range(N):
            Ff = frame_rows(F, r, s, N)
            counts = ca_families.graph_state_counts(Ff, N)
            # Report e in lane-10 order (e_AB, e_BC, e_CA).
            e_lane = (counts.e_AB, counts.e_BC, counts.e_AC)
            rows.append({
                "r": r,
                "s": s,
                "g": counts.g,
                "e_AB": e_lane[0],
                "e_BC": e_lane[1],
                "e_CA": e_lane[2],
                "s_A": counts.s_A,
                "s_B": counts.s_B,
                "s_C": counts.s_C,
                "l_A": counts.l_A,
                "l_B": counts.l_B,
                "l_C": counts.l_C,
                "map_rank": gf2.projection_dim(Ff, (1 << N) - 1),
                "components": dependency_component_sizes(Ff, N),
            })
    return rows


def party_cut_certificate(F, N, block_index, t):
    """Exact GF(2) cut data for one party block of a graph tensor."""
    C = linear_codes.graph_code_basis(F, N)
    coords = []
    for cell in range(block_index * t, (block_index + 1) * t):
        coords.append(cell)
        coords.append(N + cell)
    mask = 0
    for c in coords:
        mask |= 1 << c
    full = (1 << (2 * N)) - 1
    a = gf2.projection_dim(C, mask)
    b = gf2.projection_dim(C, full ^ mask)
    lam = a + b - N
    fl = linear_codes.flattening_support_matrix(C, mask, 2 * N)
    gf2_rank = gf2.rank(fl["packed_rows"])
    rational_rank = linear_codes.rational_rank_int_rows(
        fl["packed_rows"], fl["num_cols"]
    )
    flat = linear_codes.flat_spectrum_check(fl)
    return {
        "block": block_index,
        "dim_proj_party": a,
        "dim_proj_complement": b,
        "log2_rank": lam,
        "flattening_rank": 1 << lam,
        "distinct_rows": fl["distinct_rows"],
        "gf2_support_rank": gf2_rank,
        "rational_support_rank": rational_rank,
        "flat_spectrum": flat,
    }


def crosscheck_n9_t3():
    """Complete independent verification of lane 10's N=9,t=3 frame data."""
    out = {}
    for rule in (90, 102):
        F = raw_periodic_map_rows(rule, 9, 3)
        comps_original = dependency_component_sizes(F, 9)
        rows = frame_table(rule, 9, 3)
        assert all(row["components"] == (18,) for row in rows)
        assert comps_original == (18,)
        out[f"rule_{rule}"] = {
            "original_components": comps_original,
            "frames": rows,
            "min_max_s": min(max(row["s_A"], row["s_B"], row["s_C"]) for row in rows),
            "max_max_s": max(max(row["s_A"], row["s_B"], row["s_C"]) for row in rows),
        }
    # Special frame (0,4) of Rule 90.
    F90 = raw_periodic_map_rows(90, 9, 3)
    F94 = frame_rows(F90, 0, 4, 9)
    counts94 = ca_families.graph_state_counts(F94, 9)
    special = {
        "frame": [0, 4],
        "g": counts94.g,
        "e_AB": counts94.e_AB,
        "e_BC": counts94.e_BC,
        "e_CA": counts94.e_AC,
        "s": list(counts94.s_tuple),
        "l": list(counts94.l_tuple),
        "component_sizes": dependency_component_sizes(F94, 9),
        "cuts": [party_cut_certificate(F94, 9, p, 3) for p in range(3)],
    }
    out["rule_90_frame_0_4"] = special
    # Check all Rule-102 frames have max s = 6.
    rule102_rows = out["rule_102"]["frames"]
    assert all(max(row["s_A"], row["s_B"], row["s_C"]) == 6 for row in rule102_rows)
    assert out["rule_102"]["max_max_s"] == 6
    return out


# ---------------------------------------------------------------------------
# Part 2: symbolic characterization of periodic Rule-90 ordinary times
# ---------------------------------------------------------------------------


def _mat_inverse_gf2(A):
    n = len(A)
    aug = [A[i] | (1 << (n + i)) for i in range(n)]
    for col in range(n):
        sel = None
        for i in range(col, n):
            if (aug[i] >> col) & 1:
                sel = i
                break
        if sel is None:
            raise ValueError("singular GF(2) matrix")
        aug[col], aug[sel] = aug[sel], aug[col]
        piv = aug[col]
        for i in range(n):
            if i != col and ((aug[i] >> col) & 1):
                aug[i] ^= piv
    return [aug[i] >> n for i in range(n)]


def rule90_block_symbols(t):
    """q_k for 0<=k<t: q_k=1 iff k even and (k/2) is a binary submask of t."""
    return [1 if (k % 2 == 0 and ((k // 2) & ~t) == 0) else 0 for k in range(t)]


def rule90_block_matrix(t):
    """Lower triangular Toeplitz L with symbol q and M = L^{-1} L^T."""
    q = rule90_block_symbols(t)
    L = []
    LT = []
    for i in range(t):
        row = 0
        row_t = 0
        for j in range(t):
            if j <= i and q[i - j]:
                row |= 1 << j
            if j >= i and q[j - i]:
                row_t |= 1 << j
        L.append(row)
        LT.append(row_t)
    Linv = _mat_inverse_gf2(L)
    M = gf2_matmul(Linv, LT)
    return L, LT, M


def rule90_gamma_toeplitz(t):
    """gamma(t) = nullity(I + M^3); equals g(t)/2 for periodic Rule 90."""
    _, _, M = rule90_block_matrix(t)
    M2 = gf2_matmul(M, M)
    M3 = gf2_matmul(M2, M)
    IM3 = [(1 << i) ^ M3[i] for i in range(t)]
    return t - gf2.rank(IM3)


def rule90_ordinary_g_formula(t):
    return 2 * rule90_gamma_toeplitz(t)


def rule90_ordinary_data(max_t=32, direct_limit=16):
    rows = []
    for t in range(1, max_t + 1):
        gamma = rule90_gamma_toeplitz(t)
        g = 2 * gamma
        e = t - gamma
        row = {
            "t": t,
            "gamma": gamma,
            "g_formula": g,
            "e_each": e,
            "deviates_from_2t": g != 2 * t,
        }
        if t <= direct_limit:
            c = ca_families.periodic_graph_counts(3 * t, t, 90)
            assert c.g == g
            assert c.e_tuple == (e, e, e)
            assert c.s_tuple == (2 * t, 2 * t, 2 * t)
            row["direct_g"] = c.g
            row["direct_match"] = True
        rows.append(row)
    return rows


# ---------------------------------------------------------------------------
# Part 3: algebraic factorization assessment via exact stabilizer tensor products
# ---------------------------------------------------------------------------


def direct_sum_stabilizer(parts):
    """Direct sum of stabilizer spaces on disjoint qubit blocks.

    ``parts`` is a list of ``(basis, n_qubits, parties)`` with local x/z layout.
    Returns global ``(basis, parties, total_n_qubits)``.
    """
    total_n = sum(n for _, n, _ in parts)
    global_rows = []
    global_parties = [[], [], []]
    offset = 0
    for basis, n, parties in parts:
        for row in basis:
            x = row & ((1 << n) - 1)
            z = row >> n
            global_rows.append((x << offset) | (z << (total_n + offset)))
        for p_idx, party in enumerate(parties):
            global_parties[p_idx].extend(offset + q for q in party)
        offset += n
    return (
        gf2.rref_basis(global_rows),
        tuple(tuple(p) for p in global_parties),
        total_n,
    )


def _t1_graph_space(rule):
    F = raw_periodic_map_rows(rule, 3, 1)
    return ca_families.graph_stabilizer_space(F, 3)


def factorization_assessment_n9_t3():
    """Exact normal-form counts and bounded-factor decompositions at N=9,t=3."""
    F90 = raw_periodic_map_rows(90, 9, 3)
    F102 = raw_periodic_map_rows(102, 9, 3)
    F94 = frame_rows(F90, 0, 4, 9)
    F102_best = frame_rows(F102, 1, 1, 9)
    F102_03 = frame_rows(F102, 0, 3, 9)

    def counts(F):
        return ca_families.graph_state_counts(F, 9)

    c90lab = counts(F90)
    c90_04 = counts(F94)
    c102lab = counts(F102)
    c102best = counts(F102_best)
    c102_03 = counts(F102_03)

    # t=1 calibration blocks: Rule 90 has g=2; Rule 102/Rule 170 is the
    # EPR-triangle M2 (e=(1,1,1)).
    L90, p90, n90 = _t1_graph_space(90)
    L102, p102, n102 = _t1_graph_space(102)
    assert n90 == n102 == 6
    c90_t1 = stabilizer.tripartite_counts(L90, p90, n90)
    c102_t1 = stabilizer.tripartite_counts(L102, p102, n102)
    local_rec = stabilizer.reconstruct_normal_form(2, 2, 2, 0, 0, 0, 0)
    Llocal = local_rec["basis"]
    plocal = local_rec["party_qubits"]
    nlocal = local_rec["n_qubits"]
    clocal = stabilizer.tripartite_counts(Llocal, plocal, nlocal)

    # Literal tensor products of the bounded-size stabilizer spaces.
    Lcube90, pcube90, ncube = direct_sum_stabilizer(
        [(L90, n90, p90)] * 3
    )
    ccube90 = stabilizer.tripartite_counts(Lcube90, pcube90, ncube)
    Lcube102, pcube102, ncube = direct_sum_stabilizer(
        [(L102, n102, p102)] * 3
    )
    ccube102 = stabilizer.tripartite_counts(Lcube102, pcube102, ncube)
    Lmix, pmix, nmix = direct_sum_stabilizer([
        (L90, n90, p90),
        (L102, n102, p102),
        (Llocal, nlocal, plocal),
    ])
    cmix = stabilizer.tripartite_counts(Lmix, pmix, nmix)

    def sig(c):
        return (c.s_A, c.s_B, c.s_C, c.g, c.e_AB, c.e_AC, c.e_BC,
                c.l_A, c.l_B, c.l_C)

    assert sig(ccube90) == sig(c90lab)
    assert sig(ccube102) == sig(c102lab)
    assert sig(cmix) == sig(c90_04)
    assert sig(c102best) == sig(ccube90)
    Lm2, pm2, nm2 = direct_sum_stabilizer([
        (L90, n90, p90), (L102, n102, p102), (L102, n102, p102)
    ])
    cm2 = stabilizer.tripartite_counts(Lm2, pm2, nm2)
    assert sig(c102_03) == sig(cm2)

    return {
        "Rule90_lab": sig(c90lab),
        "Rule90_frame_0_4": sig(c90_04),
        "Rule102_lab": sig(c102lab),
        "Rule102_frame_1_1": sig(c102best),
        "Rule102_frame_0_3": sig(c102_03),
        "t1_Rule90": sig(c90_t1),
        "t1_Rule102": sig(c102_t1),
        "local_2_per_party": sig(clocal),
        "cube_Rule90_t1_matches_Rule90_lab": sig(ccube90) == sig(c90lab),
        "cube_Rule102_t1_matches_Rule102_lab": sig(ccube102) == sig(c102lab),
        "Rule90_t1_times_Rule102_t1_times_locals_matches_frame_0_4": (
            sig(cmix) == sig(c90_04)
        ),
        "cube_Rule90_t1_matches_Rule102_frame_1_1": sig(c102best) == sig(ccube90),
        "all_frames_counts_classes": _frame_count_classes(),
    }


def _frame_count_classes():
    classes = {}
    for rule in (90, 102):
        for row in frame_table(rule, 9, 3):
            key = (
                rule, row["g"], row["e_AB"], row["e_BC"], row["e_CA"],
                row["s_A"], row["s_B"], row["s_C"],
                row["l_A"], row["l_B"], row["l_C"],
            )
            classes.setdefault(key, []).append((row["r"], row["s"]))
    return [
        {
            "rule": key[0],
            "g": key[1],
            "e": list(key[2:5]),
            "s": list(key[5:8]),
            "l": list(key[8:11]),
            "frames_r_s": frames,
        }
        for key, frames in sorted(classes.items())
    ]


def run_all():
    return {
        "n9_t3_crosscheck": crosscheck_n9_t3(),
        "rule90_ordinary": rule90_ordinary_data(max_t=128, direct_limit=24),
        "factorization_n9_t3": factorization_assessment_n9_t3(),
    }


def main():
    print(json.dumps(run_all(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
