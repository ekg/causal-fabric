"""Finite search for summary collisions, gluing witnesses, and interface maps."""

from fractions import Fraction
from itertools import product

from . import exact_tensor as et


def support_size(amplitudes):
    return sum(1 for a in amplitudes if a != 0)


def amplitude_key(amplitudes):
    return (support_size(amplitudes), sum(amplitudes), max(amplitudes))


def group_collisions(amplitude_values=(0, 1, 2)):
    """Group all nonzero amplitude vectors by the proposed party-cut summary."""
    groups = {}
    for amps in product(amplitude_values, repeat=8):
        if not any(amps):
            continue
        sig = et.fast_summary3_amplitudes(amps)
        groups.setdefault(sig, []).append(amps)
    return groups


def minimal_slocc_collision(groups):
    """Minimal pair with equal summary but different 3-qubit SLOCC class.

    Ordering key: total support, total L1 amplitude, maximum amplitude, then
    sorted individual amplitude keys. The search domain is the integer
    amplitude domain passed to group_collisions (default {0,1,2}^8).
    """
    best = None
    for sig, members in groups.items():
        if len(members) < 2:
            continue
        by_type = {}
        for amps in members:
            slocc = et.slocc_class3_amplitudes(amps)
            by_type.setdefault(slocc, []).append(amps)
        if len(by_type) < 2:
            continue
        types = sorted(by_type)
        for i in range(len(types)):
            for j in range(i + 1, len(types)):
                for a in by_type[types[i]]:
                    for b in by_type[types[j]]:
                        ka, kb = amplitude_key(a), amplitude_key(b)
                        key = (
                            ka[0] + kb[0],
                            ka[1] + kb[1],
                            max(ka[2], kb[2]),
                            tuple(sorted((ka, kb))),
                        )
                        if best is None or key < best[0]:
                            best = (
                                key,
                                a,
                                b,
                                sig,
                                types[i],
                                types[j],
                            )
    return best


def collision_support_profile(groups):
    """Counts of collision pairs by minimum support in the domain."""
    counts = {}
    for members in groups.values():
        if len(members) > 1:
            s = min(support_size(a) for a in members)
            counts[s] = counts.get(s, 0) + 1
    return dict(sorted(counts.items()))


def equal_weight_support4_classes():
    """Group all equal-weight {0,1} support-4 tensors by party-cut summary."""
    groups = {}
    for comb in product((0, 1), repeat=8):
        if support_size(comb) != 4:
            continue
        sig = et.fast_summary3_amplitudes(comb)
        groups.setdefault(sig, []).append(comb)
    return groups


def summary_table(amplitudes):
    tensor = et.tensor_from_amplitudes3(amplitudes)
    return et.tensor_summary_json(tensor)


CUTS4 = [
    ("A", [0]),
    ("B", [1]),
    ("D", [2]),
    ("E", [3]),
    ("AB", [0, 1]),
    ("AD", [0, 2]),
    ("AE", [0, 3]),
]


def gluing_table(amplitudes, neighbor_name="parity"):
    tensor = et.tensor_from_amplitudes3(amplitudes)
    if neighbor_name == "parity":
        neighbor = et.neighbor_parity_3party()
    elif neighbor_name == "copy":
        neighbor = et.neighbor_copy_3party()
    else:
        raise ValueError(f"unknown neighbor: {neighbor_name}")
    composite = et.glue_three_party_with_neighbor(tensor, neighbor)
    rows = {}
    for label, party in CUTS4:
        sig = et.party_cut_signature(composite, 4, party)
        rows[label] = {
            "rank": sig["rank"],
            "norm2": sig["norm2"],
            "gram_charpoly": [str(c) for c in sig["gram_charpoly"]],
        }
    return rows


def gluing_comparison(amps1, amps2, neighbor_name="parity"):
    t1 = gluing_table(amps1, neighbor_name)
    t2 = gluing_table(amps2, neighbor_name)
    return {
        label: {"T1": t1[label], "T2": t2[label], "same": t1[label] == t2[label]}
        for label, _ in CUTS4
    }


def local_frame_witness():
    """Support-4 equal-weight pair with equal summary and an exact local map."""
    amps1 = (0, 1, 1, 1, 1, 0, 0, 0)
    amps2 = (0, 1, 1, 0, 1, 0, 1, 0)
    t1 = et.tensor_from_amplitudes3(amps1)
    t2 = et.tensor_from_amplitudes3(amps2)
    # Local matrices A0 and A2 satisfy (A0 (x) I (x) A2) T1 = 2 T2.
    a0 = [[1, -1], [1, 1]]
    identity = [[1, 0], [0, 1]]
    a2 = [[1, 1], [-1, 1]]
    mapped = et.local_map_tensor(t1, [a0, identity, a2])
    scaled_t2 = {k: 2 * v for k, v in t2.items()}
    return {
        "amplitudes_T1": amps1,
        "amplitudes_T2": amps2,
        "summary_T1": summary_table(amps1),
        "summary_T2": summary_table(amps2),
        "local_map_matrices": {"A": a0, "B": identity, "C": a2},
        "local_map_scaled_equality": mapped == scaled_t2,
    }


def interface_map_correction():
    """Verify an interface map removes the support-4 frame discrepancy."""
    amps1 = (0, 1, 1, 1, 1, 0, 0, 0)
    amps2 = (0, 1, 1, 0, 1, 0, 1, 0)
    t1 = et.tensor_from_amplitudes3(amps1)
    t2 = et.tensor_from_amplitudes3(amps2)
    a0 = [[1, -1], [1, 1]]
    identity = [[1, 0], [0, 1]]
    a2 = [[1, 1], [-1, 1]]
    mapped_t1 = et.local_map_tensor(t1, [a0, identity, a2])
    # mapped_t1 = 2*T2 on individual amplitudes; local scaling cancels in
    # normalized cut spectra.
    neighbor = et.neighbor_parity_3party()
    # Correct the neighbor by A2^{-T} on its C port.
    a2_inv_t = [[et.matrix_inverse_2x2(a2)[j][i] for j in range(2)] for i in range(2)]
    corrected_neighbor = et.apply_matrix_on_party(neighbor, 0, a2_inv_t)
    composite_mapped = et.glue_three_party_with_neighbor(mapped_t1, corrected_neighbor)
    composite_t1 = et.glue_three_party_with_neighbor(t1, neighbor)
    composite_t1_a0 = et.local_map_tensor(composite_t1, [a0, identity, identity, identity])
    return {
        "corrected_composite_equals_local_A_image": composite_mapped == composite_t1_a0,
        "corrected_C_matrix": a2_inv_t,
        "corrected_neighbor_entries": {str(k): str(v) for k, v in corrected_neighbor.items()},
    }


def calibration_graph_table():
    rows = {}
    for rule in (90, 102, 170):
        summary = et.summary_graph_rule3(rule)
        g, s_values = et.graph_tensor_g3(rule)
        rows[str(rule)] = {
            "party_cut_summary": [
                {
                    "rank": sig["rank"],
                    "norm2": sig["norm2"],
                    "gram_charpoly": [str(c) for c in sig["gram_charpoly"]],
                }
                for sig in summary
            ],
            "g": g,
            "s_bits": s_values,
        }
    return rows
