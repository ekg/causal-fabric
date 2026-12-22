"""Exact multiplicity statistics and classical entropy profiles.

Entropies for nonlinear rules are numerical evaluations of exact finite
multiplicity counts; for affine rules they are exact integer GF(2) matroid
ranks (bits).
"""

from collections import Counter
import math

import numpy as np

from .gf2 import gf2_rank

SUBSET_LABELS = ("A", "B", "C", "AB", "AC", "BC", "ABC")
SUBSET_MASKS = (1, 2, 4, 3, 5, 6, 7)


def _entropy_from_counts(counts, total):
    if total <= 0:
        return 0.0
    if len(counts) == 0:
        return 0.0
    val = math.log2(total) - sum(c * math.log2(c) for c in counts) / total
    if abs(val) < 1e-14:
        return 0.0
    return val


def _projected_entropy(values, positions):
    """Entropy of the projection of integer values onto bit positions."""
    if not positions:
        return 0.0, 1
    arr = np.asarray(values, dtype=np.int64)
    code = np.zeros(len(arr), dtype=np.int64)
    for k, pos in enumerate(positions):
        code |= ((arr >> pos) & 1) << k
    counts = Counter(code.tolist())
    support = len(counts)
    return _entropy_from_counts(counts.values(), len(arr)), support


def _output_positions(out_blocks, mask):
    sites = []
    for p in range(3):
        if (mask >> p) & 1:
            sites.extend(out_blocks[p])
    return sites


def _party_positions(in_blocks, out_blocks, mask, n):
    coords = []
    for p in range(3):
        if (mask >> p) & 1:
            coords.extend(in_blocks[p])
            coords.extend([n + j for j in out_blocks[p]])
    return coords


def output_interval_profile(y_values, n):
    """H(Y_0..Y_{L-1}) for L=1..n (translation invariance makes start irrelevant)."""
    ys = np.asarray(y_values, dtype=np.int64)
    entropies = []
    supports = []
    for length in range(1, n + 1):
        code = np.zeros(len(ys), dtype=np.int64)
        for pos in range(length):
            code |= ((ys >> pos) & 1) << pos
        counts = Counter(code.tolist())
        supports.append(len(counts))
        entropies.append(_entropy_from_counts(counts.values(), len(ys)))
    return entropies, supports


def classical_stats_from_table(ys, n, in_blocks, out_blocks):
    """Exact image/multiplicity counts plus entropy profiles for a table map."""
    ys = np.asarray(ys, dtype=np.int64)
    m = 1 << n
    counts = Counter(ys.tolist())
    image_size = len(counts)
    multiplicity_histogram = Counter(counts.values())
    mults = list(counts.values())
    output_entropy = _entropy_from_counts(mults, m)

    output_sub_ent = {}
    output_sub_support = {}
    for label, mask in zip(SUBSET_LABELS, SUBSET_MASKS):
        positions = _output_positions(out_blocks, mask)
        ent, sup = _projected_entropy(ys, positions)
        output_sub_ent[label] = ent
        output_sub_support[label] = sup

    # Global configuration integer: bit i is x_i, bit n+i is y_i.
    glob = np.arange(m, dtype=np.int64) | (ys << n)
    party_sub_ent = {}
    party_sub_support = {}
    for label, mask in zip(SUBSET_LABELS, SUBSET_MASKS):
        positions = _party_positions(in_blocks, out_blocks, mask, n)
        ent, sup = _projected_entropy(glob, positions)
        party_sub_ent[label] = ent
        party_sub_support[label] = sup

    single_y_ent = []
    single_y_support = []
    for i in range(n):
        ent, sup = _projected_entropy(ys, [i])
        single_y_ent.append(ent)
        single_y_support.append(sup)
    single_xy_ent = []
    single_xy_support = []
    for i in range(n):
        ent, sup = _projected_entropy(glob, [i, n + i])
        single_xy_ent.append(ent)
        single_xy_support.append(sup)

    interval_ent, interval_sup = output_interval_profile(ys, n)

    # Exact exponent only when image is a power of two and multiplicity is flat.
    exp = int(round(math.log2(image_size))) if image_size > 0 else None
    power_of_two = exp is not None and (1 << exp) == image_size
    uniform_mult = len(multiplicity_histogram) == 1 and power_of_two
    integer_entropy = None
    if uniform_mult:
        mult = next(iter(multiplicity_histogram))
        if mult > 0 and (mult & (mult - 1)) == 0:
            integer_entropy = int(round(math.log2(image_size)))

    return {
        "image_size": int(image_size),
        "image_size_power_of_two": bool(power_of_two),
        "image_size_exponent": int(exp) if power_of_two else None,
        "preimage_multiplicity_histogram": {
            str(k): int(v) for k, v in sorted(multiplicity_histogram.items())
        },
        "preimage_min": int(min(mults)),
        "preimage_max": int(max(mults)),
        "preimage_mean": float(m / image_size),
        "output_entropy_bits": float(output_entropy),
        "output_entropy_integer_exact": integer_entropy,
        "output_entropy_evidence": "numerical_from_exact_multiplicities",
        "uniform_preimage_multiplicity": bool(uniform_mult),
        "output_subset_entropies": output_sub_ent,
        "output_subset_support_sizes": output_sub_support,
        "party_subset_entropies": party_sub_ent,
        "party_subset_support_sizes": party_sub_support,
        "single_site_output_entropies": single_y_ent,
        "single_site_output_support_sizes": single_y_support,
        "single_site_xy_entropies": single_xy_ent,
        "single_site_xy_support_sizes": single_xy_support,
        "output_interval_entropies": interval_ent,
        "output_interval_support_sizes": interval_sup,
    }


def classical_stats_affine(f_rows, n, in_blocks, out_blocks):
    """Exact integer entropy ranks for an affine map's linear part f_rows."""
    total_rank = gf2_rank(f_rows)
    image_size = 1 << total_rank
    mult = 1 << (n - total_rank)

    output_sub_ent = {}
    output_sub_support = {}
    for label, mask in zip(SUBSET_LABELS, SUBSET_MASKS):
        sites = _output_positions(out_blocks, mask)
        rk = gf2_rank([f_rows[i] for i in sites])
        output_sub_ent[label] = float(rk)
        output_sub_support[label] = 1 << rk

    # Matroid observation rows from [I; F]; bit coordinates are x_i then y_i.
    party_sub_ent = {}
    party_sub_support = {}
    for label, mask in zip(SUBSET_LABELS, SUBSET_MASKS):
        obs = []
        for p in range(3):
            if (mask >> p) & 1:
                for i in in_blocks[p]:
                    obs.append(1 << i)
                for j in out_blocks[p]:
                    obs.append(f_rows[j])
        rk = gf2_rank(obs)
        party_sub_ent[label] = float(rk)
        party_sub_support[label] = 1 << rk

    single_y_ent = []
    single_y_support = []
    single_xy_ent = []
    single_xy_support = []
    for i in range(n):
        ry = gf2_rank([f_rows[i]])
        single_y_ent.append(float(ry))
        single_y_support.append(1 << ry)
        rxy = gf2_rank([1 << i, f_rows[i]])
        single_xy_ent.append(float(rxy))
        single_xy_support.append(1 << rxy)

    interval_ent = []
    interval_sup = []
    for length in range(1, n + 1):
        rk = gf2_rank([f_rows[i] for i in range(length)])
        interval_ent.append(float(rk))
        interval_sup.append(1 << rk)

    return {
        "image_size": int(image_size),
        "image_size_power_of_two": True,
        "image_size_exponent": int(total_rank),
        "preimage_multiplicity_histogram": {str(mult): int(image_size)},
        "preimage_min": int(mult),
        "preimage_max": int(mult),
        "preimage_mean": float(mult),
        "output_entropy_bits": float(total_rank),
        "output_entropy_integer_exact": int(total_rank),
        "output_entropy_evidence": "exact_gf2_matroid_rank",
        "uniform_preimage_multiplicity": True,
        "output_subset_entropies": output_sub_ent,
        "output_subset_support_sizes": output_sub_support,
        "party_subset_entropies": party_sub_ent,
        "party_subset_support_sizes": party_sub_support,
        "single_site_output_entropies": single_y_ent,
        "single_site_output_support_sizes": single_y_support,
        "single_site_xy_entropies": single_xy_ent,
        "single_site_xy_support_sizes": single_xy_support,
        "output_interval_entropies": interval_ent,
        "output_interval_support_sizes": interval_sup,
    }
