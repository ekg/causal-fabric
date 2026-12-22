"""Independent identical-cut-spectra gluing witness checker (Round 3, lane 7).

All ranks are exact over Q (Fraction Gaussian elimination); Gram
characteristic polynomials are exact integer/Fraction Faddeev-LeVerrier; the
3-tangle is exact integer arithmetic.  No floating point is used.

Witness conventions:
- ordered 3-party amplitude basis (000,001,010,011,100,101,110,111);
- parity neighbor N(C,D,E) supported on C xor D xor E = 0 with unit weights;
- gluing contracts one declared port of the block with port C of the neighbor.
"""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from itertools import product, permutations
from typing import Dict, Iterable, List, Mapping, Sequence, Tuple

BitKey = Tuple[int, ...]


def bit_tuples(n: int) -> List[BitKey]:
    return list(product((0, 1), repeat=n))


def rank_q(matrix: Sequence[Sequence[object]]) -> int:
    if not matrix:
        return 0
    rows = [[Fraction(x) for x in row] for row in matrix]
    nr = len(rows)
    nc = len(rows[0])
    rank = 0
    for c in range(nc):
        pivot = next((i for i in range(rank, nr) if rows[i][c] != 0), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        pv = rows[rank][c]
        rows[rank] = [x / pv for x in rows[rank]]
        for i in range(nr):
            if i != rank and rows[i][c] != 0:
                factor = rows[i][c]
                rows[i] = [rows[i][j] - factor * rows[rank][j] for j in range(nc)]
        rank += 1
        if rank == nr:
            break
    return rank


def charpoly_fraction(matrix: Sequence[Sequence[object]]) -> Tuple[Fraction, ...]:
    n = len(matrix)
    if n == 0:
        return (Fraction(1),)
    A = [[Fraction(x) for x in row] for row in matrix]
    I = [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]

    def matmul(X, Y):
        return [
            [sum(X[i][k] * Y[k][j] for k in range(n)) for j in range(n)]
            for i in range(n)
        ]

    B = I
    coeffs: List[Fraction] = [Fraction(1)]
    for k in range(1, n + 1):
        AB = matmul(A, B)
        tr = sum(AB[i][i] for i in range(n))
        ck = -tr / Fraction(k)
        coeffs.append(ck)
        B = [[AB[i][j] + ck * I[i][j] for j in range(n)] for i in range(n)]
    return tuple(coeffs)


def flatten_tensor(tensor: Mapping[BitKey, object], parties: Sequence[int]):
    n = len(next(iter(tensor))) if tensor else 0
    rest = [i for i in range(n) if i not in parties]
    pkeys = bit_tuples(len(parties))
    rkeys = bit_tuples(len(rest))
    pidx = {k: i for i, k in enumerate(pkeys)}
    ridx = {k: i for i, k in enumerate(rkeys)}
    M = [[0] * len(rkeys) for _ in range(len(pkeys))]
    for key, amp in tensor.items():
        M[pidx[tuple(key[i] for i in parties)]][
            ridx[tuple(key[i] for i in rest)]
        ] += amp
    return M


def cut_signature(tensor: Mapping[BitKey, object], parties: Sequence[int]):
    M = flatten_tensor(tensor, parties)
    d = len(M)
    r = len(M[0]) if M else 0
    G = [
        [sum(M[i][k] * M[j][k] for k in range(r)) for j in range(d)]
        for i in range(d)
    ]
    return {
        "rank": rank_q(M),
        "norm2": str(sum(a * a for a in tensor.values())),
        "gram_charpoly": [str(c) for c in charpoly_fraction(G)],
    }


def tensor3(amplitudes: Sequence[int]) -> Dict[BitKey, int]:
    return {
        key: amp
        for key, amp in zip(bit_tuples(3), amplitudes)
        if amp != 0
    }


def tangle_raw(amplitudes: Sequence[int]) -> int:
    a000, a001, a010, a011, a100, a101, a110, a111 = amplitudes
    d1 = (
        a000 ** 2 * a111 ** 2
        + a001 ** 2 * a110 ** 2
        + a010 ** 2 * a101 ** 2
        + a100 ** 2 * a011 ** 2
    )
    d2 = (
        a000 * a001 * a110 * a111
        + a000 * a010 * a101 * a111
        + a000 * a100 * a011 * a111
        + a001 * a010 * a101 * a110
        + a001 * a100 * a011 * a110
        + a010 * a100 * a011 * a101
    )
    d3 = a000 * a011 * a101 * a110 + a001 * a010 * a100 * a111
    return 4 * abs(d1 - 2 * d2 + 4 * d3)


def tangle_normalized(amplitudes: Sequence[int]) -> Fraction:
    norm2 = sum(a * a for a in amplitudes)
    if norm2 == 0:
        return Fraction(0)
    return Fraction(tangle_raw(amplitudes), norm2 * norm2)


def slocc_class(amplitudes: Sequence[int]) -> str:
    ranks = [cut_signature(tensor3(amplitudes), [i])["rank"] for i in range(3)]
    if any(r < 2 for r in ranks):
        return "not_genuine_tripartite"
    return "W" if tangle_raw(amplitudes) == 0 else "GHZ"


def neighbor_parity() -> Dict[BitKey, int]:
    return {(c, d, e): 1 for c, d, e in bit_tuples(3) if (c ^ d ^ e) == 0}


def neighbor_copy() -> Dict[BitKey, int]:
    return {(c, d, e): 1 for c, d, e in bit_tuples(3) if e == c}


def glue_on_port(
    tensor: Mapping[BitKey, object],
    neighbor: Mapping[BitKey, object],
    port_t: int,
    port_n: int = 0,
) -> Dict[BitKey, object]:
    """Contract tensor[port_t] with neighbor[port_n]; party order T-rest,N-rest."""
    out: Dict[BitKey, object] = defaultdict(int)
    t_keep = [i for i in range(3) if i != port_t]
    n_keep = [i for i in range(3) if i != port_n]
    for kt, at in tensor.items():
        for kn, an in neighbor.items():
            if kt[port_t] == kn[port_n]:
                key = tuple(kt[i] for i in t_keep) + tuple(kn[i] for i in n_keep)
                out[key] += at * an
    return {k: v for k, v in out.items() if v != 0}


CUTS4 = (
    ("single_0", (0,)),
    ("single_1", (1,)),
    ("single_2", (2,)),
    ("single_3", (3,)),
    ("pair_01", (0, 1)),
    ("pair_02", (0, 2)),
    ("pair_03", (0, 3)),
)


def gluing_profile(tensor: Mapping[BitKey, object], neighbor, port_t: int, port_n: int = 0):
    comp = glue_on_port(tensor, neighbor, port_t, port_n)
    return {
        label: cut_signature(comp, parties) for label, parties in CUTS4
    }


T1_AMPS = (0, 0, 1, 1, 1, 1, 0, 2)
T2_AMPS = (0, 1, 1, 0, 1, 0, 2, 1)
F1_AMPS = (0, 1, 1, 1, 1, 0, 0, 0)
F2_AMPS = (0, 1, 1, 0, 1, 0, 1, 0)


def main_witness():
    t1 = tensor3(T1_AMPS)
    t2 = tensor3(T2_AMPS)
    summary1 = [cut_signature(t1, [i]) for i in range(3)]
    summary2 = [cut_signature(t2, [i]) for i in range(3)]
    return {
        "T1_amplitudes": list(T1_AMPS),
        "T2_amplitudes": list(T2_AMPS),
        "summary_T1": summary1,
        "summary_T2": summary2,
        "summaries_equal": summary1 == summary2,
        "tangle_raw_T1": tangle_raw(T1_AMPS),
        "tangle_raw_T2": tangle_raw(T2_AMPS),
        "tangle_normalized_T1": str(tangle_normalized(T1_AMPS)),
        "tangle_normalized_T2": str(tangle_normalized(T2_AMPS)),
        "slocc_T1": slocc_class(T1_AMPS),
        "slocc_T2": slocc_class(T2_AMPS),
        "conventional_invariant_separates_before_gluing": (
            tangle_raw(T1_AMPS) != tangle_raw(T2_AMPS)
        ),
    }


def gluing_comparisons():
    t1 = tensor3(T1_AMPS)
    t2 = tensor3(T2_AMPS)
    parity = neighbor_parity()
    copy = neighbor_copy()
    port_results = {}
    for port_t in range(3):
        p1 = gluing_profile(t1, parity, port_t)
        p2 = gluing_profile(t2, parity, port_t)
        diffs = [
            {
                "cut": label,
                "T1": p1[label],
                "T2": p2[label],
            }
            for label, _ in CUTS4
            if p1[label] != p2[label]
        ]
        comp1 = glue_on_port(t1, parity, port_t)
        comp2 = glue_on_port(t2, parity, port_t)
        port_results[f"block_port_{port_t}"] = {
            "composite_party_order": (
                [i for i in range(3) if i != port_t] + ["D", "E"]
            ),
            "T1_profile": p1,
            "T2_profile": p2,
            "differing_cuts": diffs,
            "all_seven_cut_signatures_equal": len(diffs) == 0,
            "full_composites_equal": comp1 == comp2,
        }
    copy_profile_1 = gluing_profile(t1, copy, 2)
    copy_profile_2 = gluing_profile(t2, copy, 2)
    copy_equal = all(
        copy_profile_1[label] == copy_profile_2[label] for label, _ in CUTS4
    )
    # Explicit party-permutation check on the original blocked pairing:
    # relabeling T1 and T2 by the same party permutation keeps their summary
    # equal, while which original party is glued determines whether the
    # declared seven-cut profile separates them.
    perm_results = []
    for perm in permutations(range(3)):
        tp1 = {tuple(key[perm[i]] for i in range(3)): a for key, a in t1.items()}
        tp2 = {tuple(key[perm[i]] for i in range(3)): a for key, a in t2.items()}
        p1 = gluing_profile(tp1, parity, 2)
        p2 = gluing_profile(tp2, parity, 2)
        perm_results.append(
            {
                "permutation": list(perm),
                "glued_original_port": perm[2],
                "differing_cuts": [
                    label for label, _ in CUTS4 if p1[label] != p2[label]
                ],
            }
        )
    return {
        "parity_neighbor_by_block_port": port_results,
        "copy_neighbor_port_2_all_equal": copy_equal,
        "party_permutation_glue_port_2": perm_results,
        "note": (
            "The cut-profile separation appears only when the declared glued "
            "port is original party C (port 2). Gluing the same blocks on "
            "port A or B makes all seven declared four-party cut signatures "
            "identical (the full composite tensors still differ). Copy "
            "neighbor hides the difference on every cut. Thus the gluing "
            "cut-profile witness is port/frame-dependent."
        ),
    }


def support4_frame_witness():
    f1 = tensor3(F1_AMPS)
    f2 = tensor3(F2_AMPS)
    A0 = [[1, -1], [1, 1]]
    I2 = [[1, 0], [0, 1]]
    A2 = [[1, 1], [-1, 1]]

    def local_map(tensor, mats):
        out = defaultdict(int)
        for key, amp in tensor.items():
            for outb in bit_tuples(3):
                coeff = 1
                for party in range(3):
                    coeff *= mats[party][outb[party]][key[party]]
                if coeff:
                    out[outb] += amp * coeff
        return {k: v for k, v in out.items() if v != 0}

    def apply_party_matrix(tensor, party, mat):
        n = len(next(iter(tensor)))
        out = defaultdict(int)
        for key, amp in tensor.items():
            for outb in bit_tuples(n):
                coeff = 1
                for j in range(n):
                    if j == party:
                        coeff *= mat[outb[j]][key[j]]
                    else:
                        coeff *= 1 if outb[j] == key[j] else 0
                if coeff:
                    out[outb] += amp * coeff
        return {k: v for k, v in out.items() if v != 0}

    mapped = local_map(f1, [A0, I2, A2])
    scaled_f2 = {k: 2 * v for k, v in f2.items()}
    parity = neighbor_parity()
    comp_f1 = glue_on_port(f1, parity, 2)
    comp_f1_a0 = apply_party_matrix(comp_f1, 0, A0)
    A2_inv_t = [
        [Fraction(1, 2), Fraction(1, 2)],
        [Fraction(-1, 2), Fraction(1, 2)],
    ]
    corr_neighbor = apply_party_matrix(parity, 0, A2_inv_t)
    comp_mapped = glue_on_port(mapped, corr_neighbor, 2)
    return {
        "F1_amplitudes": list(F1_AMPS),
        "F2_amplitudes": list(F2_AMPS),
        "summary_F1": [cut_signature(f1, [i]) for i in range(3)],
        "summary_F2": [cut_signature(f2, [i]) for i in range(3)],
        "summaries_equal": [cut_signature(f1, [i]) for i in range(3)]
        == [cut_signature(f2, [i]) for i in range(3)],
        "local_matrices": {"A": A0, "B": I2, "C": A2},
        "local_map_F1_equals_2F2": mapped == scaled_f2,
        "interface_corrected_composite_equals_A0_image": comp_mapped
        == comp_f1_a0,
        "corrected_C_matrix": [[str(x) for x in row] for row in A2_inv_t],
        "note": (
            "The smaller support-4 equal-weight collision is local-frame "
            "equivalent: A0 (x) I (x) A2 maps F1 to 2*F2 exactly, and the "
            "opposite interface correction A2^{-T} on the neighbor port "
            "restores exact composite equality."
        ),
    }


def fast_summary3(amps: Sequence[int]):
    norm2 = sum(a * a for a in amps)
    basis = bit_tuples(3)
    out = []
    for party in range(3):
        rows = [[0] * 4 for _ in range(2)]
        for idx, bits in enumerate(basis):
            amp = amps[idx]
            if amp == 0:
                continue
            other = bits[:party] + bits[party + 1 :]
            col = (other[0] << 1) | other[1]
            rows[bits[party]][col] += amp
        g00 = sum(x * x for x in rows[0])
        g11 = sum(x * x for x in rows[1])
        g01 = sum(x * y for x, y in zip(rows[0], rows[1]))
        det = g00 * g11 - g01 * g01
        trace = g00 + g11
        if trace == 0:
            rank = 0
        elif g00 == 0 or g11 == 0:
            rank = 1
        else:
            rank = 2 if det > 0 else 1
        out.append((rank, norm2, trace, det))
    return tuple(out)


def minimal_slocc_collision_search():
    groups: Dict[tuple, List[Tuple[int, ...]]] = defaultdict(list)
    nonzero = 0
    for amps in product((0, 1, 2), repeat=8):
        if not any(amps):
            continue
        nonzero += 1
        groups[fast_summary3(amps)].append(amps)
    collision_min_support: Dict[int, int] = defaultdict(int)
    best = None
    for sig, members in groups.items():
        if len(members) < 2:
            continue
        min_sup = min(sum(1 for x in a if x != 0) for a in members)
        collision_min_support[min_sup] += 1
        by_class: Dict[str, List[Tuple[int, ...]]] = defaultdict(list)
        for a in members:
            by_class[slocc_class(a)].append(a)
        if len(by_class) < 2:
            continue
        keys = sorted(by_class)
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                for a in by_class[keys[i]]:
                    for b in by_class[keys[j]]:
                        ka = (sum(1 for x in a if x != 0), sum(a), max(a))
                        kb = (sum(1 for x in b if x != 0), sum(b), max(b))
                        order = (
                            ka[0] + kb[0],
                            ka[1] + kb[1],
                            max(ka[2], kb[2]),
                            tuple(sorted((ka, kb))),
                        )
                        if best is None or order < best[0]:
                            best = (order, a, b, keys[i], keys[j])
    _, a, b, ca, cb = best
    return {
        "domain": "{0,1,2}^8 minus zero",
        "nonzero_tensors": nonzero,
        "summary_classes": len(groups),
        "collision_classes": sum(1 for v in groups.values() if len(v) > 1),
        "collision_classes_by_min_support": {
            str(k): v for k, v in sorted(collision_min_support.items())
        },
        "minimum_total_support": best[0][0],
        "minimum_total_L1": best[0][1],
        "minimum_max_amplitude": best[0][2],
        "pair": {
            "first": list(a),
            "second": list(b),
            "first_slocc": ca,
            "second_slocc": cb,
        },
        "pair_matches_T1_T2": {tuple(a), tuple(b)}
        == {T1_AMPS, T2_AMPS},
        "note": (
            "Bounded exhaustive search reproduces lane 8's minimum: no pair "
            "with total support < 10 has different genuine SLOCC class, and "
            "the minimum pair is exactly T1/T2 (total support 5+5, L1 6+6)."
        ),
    }


def gluing_all():
    return {
        "main_witness": main_witness(),
        "gluing_comparisons": gluing_comparisons(),
        "support4_frame_witness": support4_frame_witness(),
        "minimal_slocc_collision_search": minimal_slocc_collision_search(),
    }
