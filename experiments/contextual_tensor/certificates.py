"""Exact certificates for lane-3 linear and CA-rectangle witnesses.

Every certificate is recomputed with exact integer/Fraction arithmetic and
contains the rank profiles, Gram characteristic polynomials, boundary-closure
profiles, neighbor-gluing comparisons, and explicit local-frame maps used in
the audit.  Nothing here uses numerical SVD or floating point.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from typing import Dict, List

from . import ca_blocks, linear_context
from .exact_linalg import rank_fraction, rank_gf2_rows


# ---------------------------------------------------------------------------
# Explicit party-local basis permutations found by the audit
# ---------------------------------------------------------------------------
# Each entry is [P_left, P_right, P_bottom, P_top] acting on party basis
# states (old -> new) with basis order left = L | (LT << h), right =
# R | (RT << h), bottom = I, top = F.  They are verified by direct support
# mapping in the certificate functions below.

LOCAL_FRAME_MAPS = {
    ("1->2", 1, 1): [
        [0, 1, 2, 3],
        [1, 0, 2, 3],
        [0, 1],
        [0, 1],
    ],
    ("90->150", 2, 1): [
        [0, 1, 3, 2],
        [0, 1, 3, 2],
        [0, 1, 2, 3],
        [0, 1, 2, 3],
    ],
    ("5->6", 1, 2): [
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
        [3, 2, 1, 0, 6, 7, 4, 5, 9, 8, 11, 10, 12, 13, 14, 15],
        [0, 1],
        [0, 1],
    ],
    ("22->26", 1, 2): [
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
        [0, 1, 2, 3, 5, 4, 7, 6, 10, 11, 8, 9, 15, 12, 13, 14],
        [0, 1],
        [0, 1],
    ],
}


@lru_cache(maxsize=None)
def _all_seven_spectra(rule: int, w: int, h: int) -> str:
    # Cache as JSON text so lru_cache can hash the arguments.
    return json.dumps(ca_blocks.all_seven_spectra(rule, w, h), sort_keys=True)


def cached_seven_spectra(rule: int, w: int, h: int) -> dict:
    return json.loads(_all_seven_spectra(rule, w, h))


def _spectra_equal(ra: int, rb: int, w: int, h: int) -> bool:
    return ca_blocks.spectra_equal(
        cached_seven_spectra(ra, w, h),
        cached_seven_spectra(rb, w, h),
    )


def _spectra_digest(spec: dict) -> str:
    return hashlib.sha256(
        json.dumps(spec, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _vector_digest(vec) -> str:
    return hashlib.sha256(
        json.dumps(list(vec), separators=(",", ":")).encode()
    ).hexdigest()


def _verify_local_map(rule_a: int, rule_b: int, key: str, w: int, h: int) -> dict:
    perm = LOCAL_FRAME_MAPS[(key, w, h)]
    sa = ca_blocks.party_basis_support(rule_a, w, h)
    sb = ca_blocks.party_basis_support(rule_b, w, h)
    img = ca_blocks.apply_party_permutations(sa, perm)
    return {
        "key": key,
        "shape": [w, h],
        "maps_a_to_b": img == sb,
        "permutations": perm,
    }


def _causal_quotient_summary(rule: int, w: int, h: int, final_interior: bool,
                             alphabet=(0, 1, 2, 3)) -> dict:
    # Imported lazily from the repository baseline to keep this lane's core
    # tensor code independent of the Mealy implementation.
    from experiments.transducer.benchmark import build_quotient

    q = build_quotient(
        rule, w, h,
        init_mode="all",
        final_interior=final_interior,
        input_alphabet=alphabet,
    )
    return {
        "class_counts": q["class_counts"],
        "persistent_bits": q["persistent_bits"],
        "reachable_counts": q["reachable_counts"],
    }


# ---------------------------------------------------------------------------
# Linear theorem examples
# ---------------------------------------------------------------------------

def linear_theorem_certificate() -> dict:
    return {
        "gf2_exhaustive": linear_context.exhaustive_gf2_theorem_check(),
        "monotonicity": linear_context.monotonicity_check_q(),
        "sparse_diagonal": linear_context.sparse_diagonal_counterexample(),
        "linear_map_identical_cut_spectra": linear_context.linear_cut_rank_example(),
        "w_state_tensor_rank": linear_context.w_state_certificate(),
        "arbitrary_tensor_preimage": linear_context.arbitrary_tensor_preimage_example(),
        "nonlinear_observation": linear_context.nonlinear_observation_gf2_check(),
    }


def linear_ca_context_certificate() -> dict:
    """Rules 90 and 150 at (w,h)=(2,1): identical exact cut spectra, different
    linear contextual rank under U={L=R=0}, W=observe F."""
    w, h = 2, 1
    ra, rb = 90, 150
    spec_a = cached_seven_spectra(ra, w, h)
    spec_b = cached_seven_spectra(rb, w, h)
    ctx_a = ca_blocks.contextual_rank_ca_interior_observe_F(ra, w, h)
    ctx_b = ca_blocks.contextual_rank_ca_interior_observe_F(rb, w, h)
    frame = _verify_local_map(ra, rb, "90->150", w, h)
    return {
        "shape": [w, h],
        "rules": [ra, rb],
        "spectra_equal": ca_blocks.spectra_equal(spec_a, spec_b),
        "cut_ranks": {
            str(ra): [spec_a[n]["rank"] for n in ca_blocks.FOUR_PARTY_CUTS],
            str(rb): [spec_b[n]["rank"] for n in ca_blocks.FOUR_PARTY_CUTS],
        },
        "spectra_sha256": {
            str(ra): _spectra_digest(spec_a),
            str(rb): _spectra_digest(spec_b),
        },
        "context_definition": {
            "U": "input subspace with external L_t=R_t=0 (interior I free)",
            "W": "projection onto final interior F bits (ignore LT,RT)",
            "field": "GF(2)",
        },
        "contextual_rank": {
            str(ra): ctx_a["contextual_rank"],
            str(rb): ctx_b["contextual_rank"],
        },
        "full_transfer_rank": {
            str(ra): ctx_a["full_transfer_rank"],
            str(rb): ctx_b["full_transfer_rank"],
        },
        "context_matrices": {"90_A_rows": ctx_a["A_rows"], "150_A_rows": ctx_b["A_rows"]},
        "local_frame_map": frame,
        "note": (
            "The pair has identical all-seven exact cut spectra and the same full "
            "transfer rank; contextual ranks differ 2 vs 1 under the fixed context. "
            "The explicit party-local basis permutation maps the tensors to each "
            "other, so the separation is fixed-context frame alignment."
        ),
    }


# ---------------------------------------------------------------------------
# CA-rectangle witness certificates
# ---------------------------------------------------------------------------

def minimal_shape_certificate() -> dict:
    """Shape (1,1), rules 1 and 2: first shape with coupling difference; frame artifact."""
    w, h = 1, 1
    ra, rb = 1, 2
    spec_a = cached_seven_spectra(ra, w, h)
    spec_b = cached_seven_spectra(rb, w, h)
    va = ca_blocks.all_port_cut_rank_vector(ra, w, h)
    vb = ca_blocks.all_port_cut_rank_vector(rb, w, h)
    closures = {}
    for fn in ca_blocks.CLOSURE_FNS:
        pa = ca_blocks.closure_profile(ra, w, h, fn)
        pb = ca_blocks.closure_profile(rb, w, h, fn)
        ba = ca_blocks.closure_behavior_signature(ra, w, h, fn)
        bb = ca_blocks.closure_behavior_signature(rb, w, h, fn)
        closures[fn] = {
            "profiles": [pa, pb],
            "profile_equal": pa == pb,
            "behavior_equal": ba == bb,
        }
    frame = _verify_local_map(ra, rb, "1->2", w, h)
    return {
        "shape": [w, h],
        "rules": [ra, rb],
        "spectra_equal": ca_blocks.spectra_equal(spec_a, spec_b),
        "spectra_sha256": {
            str(ra): _spectra_digest(spec_a),
            str(rb): _spectra_digest(spec_b),
        },
        "all_port_cut_vector_length": len(va),
        "all_port_cut_vectors_equal": va == vb,
        "closure_comparison": closures,
        "local_frame_map": frame,
        "coordinate_frame_equiv": ca_blocks.coordinate_frame_equiv(
            ca_blocks.party_basis_support(ra, w, h),
            ca_blocks.party_basis_support(rb, w, h),
            [2, 2, 1, 1],
        ),
        "note": "Smallest nontrivial open rectangle; difference is removable by a party-local basis permutation.",
    }


def profile_separating_witness_5_6() -> dict:
    """Shape (1,2), rules 5 and 6: exact 7-cut spectra equal; composite profile differs."""
    w, h = 1, 2
    ra, rb = 5, 6
    spec_a = cached_seven_spectra(ra, w, h)
    spec_b = cached_seven_spectra(rb, w, h)
    va = ca_blocks.all_port_cut_rank_vector(ra, w, h)
    vb = ca_blocks.all_port_cut_rank_vector(rb, w, h)
    closure = {}
    for fn in ca_blocks.CLOSURE_FNS:
        pa = ca_blocks.closure_profile(ra, w, h, fn)
        pb = ca_blocks.closure_profile(rb, w, h, fn)
        ba = ca_blocks.closure_behavior_signature(ra, w, h, fn)
        bb = ca_blocks.closure_behavior_signature(rb, w, h, fn)
        closure[fn] = {
            "profile_5": pa,
            "profile_6": pb,
            "profile_equal": pa == pb,
            "behavior_equal": ba == bb,
            "behavior_diff_count": sum(1 for x, y in zip(ba, bb) if x != y),
        }
    neighbors = {}
    for N in (0, 204, 90):
        pa = ca_blocks.neighbor_rank_profile(ra, N, w, h)
        pb = ca_blocks.neighbor_rank_profile(rb, N, w, h)
        sig_a = ca_blocks.relation_signature([ra, N], 2, h)
        sig_b = ca_blocks.relation_signature([rb, N], 2, h)
        neighbors[str(N)] = {
            "profile_5": pa,
            "profile_6": pb,
            "profile_diffs": [k for k in ca_blocks.FOUR_PARTY_CUTS if pa[k] != pb[k]],
            "behavior_diff_count": sum(1 for x, y in zip(sig_a, sig_b) if x != y),
            "behavior_entry_count": len(sig_a),
        }
    frame = _verify_local_map(ra, rb, "5->6", w, h)
    return {
        "shape": [w, h],
        "rules": [ra, rb],
        "spectra_equal": ca_blocks.spectra_equal(spec_a, spec_b),
        "cut_ranks": {
            str(ra): [spec_a[n]["rank"] for n in ca_blocks.FOUR_PARTY_CUTS],
            str(rb): [spec_b[n]["rank"] for n in ca_blocks.FOUR_PARTY_CUTS],
        },
        "spectra_sha256": {
            str(ra): _spectra_digest(spec_a),
            str(rb): _spectra_digest(spec_b),
        },
        "all_port_cut_vector_length": len(va),
        "all_port_vectors_equal": va == vb,
        "all_port_rank_diff_count": sum(1 for x, y in zip(va, vb) if x != y),
        "all_port_vector_sha256": {
            str(ra): _vector_digest(va),
            str(rb): _vector_digest(vb),
        },
        "closure_comparison": closure,
        "neighbor_comparison": neighbors,
        "local_frame_map": frame,
        "coordinate_frame_equiv": ca_blocks.coordinate_frame_equiv(
            ca_blocks.party_basis_support(ra, w, h),
            ca_blocks.party_basis_support(rb, w, h),
            [4, 4, 1, 1],
        ),
        "conventional_invariants": {
            "weight": [ca_blocks.rule_weight(ra), ca_blocks.rule_weight(rb)],
            "image_size": [ca_blocks.rule_image_size(ra, w, h), ca_blocks.rule_image_size(rb, w, h)],
            "affine": [ca_blocks.rule_is_affine(ra), ca_blocks.rule_is_affine(rb)],
            "agl_representative": [
                ca_blocks.rule_agl_representative(ra),
                ca_blocks.rule_agl_representative(rb),
            ],
        },
        "causal_quotient": {
            "rule5_finalF": _causal_quotient_summary(ra, w, h, False),
            "rule6_finalF": _causal_quotient_summary(rb, w, h, False),
            "rule5_finalT": _causal_quotient_summary(ra, w, h, True),
            "rule6_finalT": _causal_quotient_summary(rb, w, h, True),
        },
        "note": (
            "Exact all-seven spectra equal; composite cut profile separates under "
            "E_zero and neighbor rule 0/204.  However 122 of the 511 individual-port "
            "cuts already separate the isolated blocks, and an explicit party-local "
            "basis permutation on the right wall maps rule 5's tensor to rule 6's."
        ),
    }


def robust_behavior_witness_22_26() -> dict:
    """Shape (1,2), rules 22 and 26: all-port cut ranks equal, exact 7 spectra equal,
    coupled behavior differs; composite cut ranks stay equal."""
    w, h = 1, 2
    ra, rb = 22, 26
    spec_a = cached_seven_spectra(ra, w, h)
    spec_b = cached_seven_spectra(rb, w, h)
    va = ca_blocks.all_port_cut_rank_vector(ra, w, h)
    vb = ca_blocks.all_port_cut_rank_vector(rb, w, h)
    closure = {}
    for fn in ca_blocks.CLOSURE_FNS:
        pa = ca_blocks.closure_profile(ra, w, h, fn)
        pb = ca_blocks.closure_profile(rb, w, h, fn)
        ba = ca_blocks.closure_behavior_signature(ra, w, h, fn)
        bb = ca_blocks.closure_behavior_signature(rb, w, h, fn)
        closure[fn] = {
            "profile_equal": pa == pb,
            "profile": pa,
            "behavior_equal": ba == bb,
            "behavior_diff_count": sum(1 for x, y in zip(ba, bb) if x != y),
            "behavior_support": [len(ba), len(bb)],
        }
    neighbors = {}
    for N in (0, 204, 90, 51, 170):
        pa = ca_blocks.neighbor_rank_profile(ra, N, w, h)
        pb = ca_blocks.neighbor_rank_profile(rb, N, w, h)
        sig_a = ca_blocks.relation_signature([ra, N], 2, h)
        sig_b = ca_blocks.relation_signature([rb, N], 2, h)
        neighbors[str(N)] = {
            "profile_equal": pa == pb,
            "profile_diffs": [k for k in ca_blocks.FOUR_PARTY_CUTS if pa[k] != pb[k]],
            "behavior_diff_count": sum(1 for x, y in zip(sig_a, sig_b) if x != y),
            "behavior_entry_count": len(sig_a),
        }
    frame = _verify_local_map(ra, rb, "22->26", w, h)
    return {
        "shape": [w, h],
        "rules": [ra, rb],
        "spectra_equal": ca_blocks.spectra_equal(spec_a, spec_b),
        "cut_ranks": {
            str(ra): [spec_a[n]["rank"] for n in ca_blocks.FOUR_PARTY_CUTS],
            str(rb): [spec_b[n]["rank"] for n in ca_blocks.FOUR_PARTY_CUTS],
        },
        "spectra_sha256": {
            str(ra): _spectra_digest(spec_a),
            str(rb): _spectra_digest(spec_b),
        },
        "all_port_cut_vector_length": len(va),
        "all_port_vectors_equal": va == vb,
        "all_port_rank_diff_count": sum(1 for x, y in zip(va, vb) if x != y),
        "all_port_vector_sha256": {
            str(ra): _vector_digest(va),
            str(rb): _vector_digest(vb),
        },
        "closure_comparison": closure,
        "neighbor_comparison": neighbors,
        "local_frame_map": frame,
        "coordinate_frame_equiv": ca_blocks.coordinate_frame_equiv(
            ca_blocks.party_basis_support(ra, w, h),
            ca_blocks.party_basis_support(rb, w, h),
            [4, 4, 1, 1],
        ),
        "conventional_invariants": {
            "weight": [ca_blocks.rule_weight(ra), ca_blocks.rule_weight(rb)],
            "image_size": [ca_blocks.rule_image_size(ra, w, h), ca_blocks.rule_image_size(rb, w, h)],
            "affine": [ca_blocks.rule_is_affine(ra), ca_blocks.rule_is_affine(rb)],
            "agl_representative": [
                ca_blocks.rule_agl_representative(ra),
                ca_blocks.rule_agl_representative(rb),
            ],
            "slice_rank_multisets_equal": (
                ca_blocks.slice_rank_multisets(ra, w, h)
                == ca_blocks.slice_rank_multisets(rb, w, h)
            ),
        },
        "causal_quotient": {
            "rule22_finalF": _causal_quotient_summary(ra, w, h, False),
            "rule26_finalF": _causal_quotient_summary(rb, w, h, False),
            "rule22_finalT": _causal_quotient_summary(ra, w, h, True),
            "rule26_finalT": _causal_quotient_summary(rb, w, h, True),
        },
        "note": (
            "All 511 individual-port bipartition ranks and all seven geometric "
            "Gram spectra agree; coupled behavior differs under every tested "
            "boundary closure and neighbor while composite cut ranks remain equal. "
            "An explicit party-local basis permutation on the right wall maps rule "
            "22's tensor to rule 26's, so the fixed-environment behavior difference "
            "is frame alignment rather than SLOCC separation."
        ),
    }


def rank_profile_nonperm_witness_7_11() -> dict:
    """Shape (2,1), rules 7 and 11: all 7 cut ranks equal, exact spectra differ,
    coupling profiles differ, and no party-local basis permutation relates them."""
    w, h = 2, 1
    ra, rb = 7, 11
    spec_a = cached_seven_spectra(ra, w, h)
    spec_b = cached_seven_spectra(rb, w, h)
    rank_equal = all(
        spec_a[n]["rank"] == spec_b[n]["rank"] for n in ca_blocks.FOUR_PARTY_CUTS
    )
    spectra_diff = [
        n for n in ca_blocks.FOUR_PARTY_CUTS if spec_a[n] != spec_b[n]
    ]
    closure = {}
    for fn in ca_blocks.CLOSURE_FNS:
        pa = ca_blocks.closure_profile(ra, w, h, fn)
        pb = ca_blocks.closure_profile(rb, w, h, fn)
        ba = ca_blocks.closure_behavior_signature(ra, w, h, fn)
        bb = ca_blocks.closure_behavior_signature(rb, w, h, fn)
        closure[fn] = {
            "profile_7": pa,
            "profile_11": pb,
            "profile_equal": pa == pb,
            "behavior_equal": ba == bb,
            "behavior_diff_count": sum(1 for x, y in zip(ba, bb) if x != y),
        }
    neighbors = {}
    for N in (0, 204, 90, 51, 170):
        pa = ca_blocks.neighbor_rank_profile(ra, N, w, h)
        pb = ca_blocks.neighbor_rank_profile(rb, N, w, h)
        sig_a = ca_blocks.relation_signature([ra, ra, N], 3, h)
        sig_b = ca_blocks.relation_signature([rb, rb, N], 3, h)
        neighbors[str(N)] = {
            "profile_7": pa,
            "profile_11": pb,
            "profile_diffs": [k for k in ca_blocks.FOUR_PARTY_CUTS if pa[k] != pb[k]],
            "behavior_diff_count": sum(1 for x, y in zip(sig_a, sig_b) if x != y),
            "behavior_entry_count": len(sig_a),
        }
    support_a = ca_blocks.party_basis_support(ra, w, h)
    support_b = ca_blocks.party_basis_support(rb, w, h)
    return {
        "shape": [w, h],
        "rules": [ra, rb],
        "cut_ranks_equal": rank_equal,
        "cut_ranks": {
            str(ra): [spec_a[n]["rank"] for n in ca_blocks.FOUR_PARTY_CUTS],
            str(rb): [spec_b[n]["rank"] for n in ca_blocks.FOUR_PARTY_CUTS],
        },
        "exact_spectra_equal": ca_blocks.spectra_equal(spec_a, spec_b),
        "spectra_differing_cuts": spectra_diff,
        "closure_comparison": closure,
        "neighbor_comparison": neighbors,
        "party_basis_permutation_equiv": ca_blocks.small_party_basis_perm_equiv(
            support_a, support_b, [4, 4, 4, 4]
        ),
        "coordinate_frame_equiv": ca_blocks.coordinate_frame_equiv(
            support_a, support_b, [2, 2, 2, 2]
        ),
        "conventional_invariants": {
            "weight": [ca_blocks.rule_weight(ra), ca_blocks.rule_weight(rb)],
            "image_size": [ca_blocks.rule_image_size(ra, w, h), ca_blocks.rule_image_size(rb, w, h)],
            "affine": [ca_blocks.rule_is_affine(ra), ca_blocks.rule_is_affine(rb)],
            "agl_representative": [
                ca_blocks.rule_agl_representative(ra),
                ca_blocks.rule_agl_representative(rb),
            ],
            "slice_rank_multisets_equal": (
                ca_blocks.slice_rank_multisets(ra, w, h)
                == ca_blocks.slice_rank_multisets(rb, w, h)
            ),
        },
        "causal_quotient": {
            "rule7_finalF": _causal_quotient_summary(ra, w, h, False),
            "rule11_finalF": _causal_quotient_summary(rb, w, h, False),
        },
        "note": (
            "Exact cut spectra differ, so this pair satisfies the weaker "
            "identical-cut-rank declaration only.  It is not party-basis-permutation "
            "equivalent; arbitrary party-local GL equivalence remains unchecked."
        ),
    }


def composition_nonca_reference() -> dict:
    """Compare with the existing abstract non-CA T1/T2 witness (lane 8)."""
    from experiments.composition import exact_tensor as et

    amps1 = (0, 0, 1, 1, 1, 1, 0, 2)
    amps2 = (0, 1, 1, 0, 1, 0, 2, 1)
    t1 = et.tensor_from_amplitudes3(amps1)
    t2 = et.tensor_from_amplitudes3(amps2)
    neighbor = et.neighbor_parity_3party()
    glue1 = et.glue_three_party_with_neighbor(t1, neighbor)
    glue2 = et.glue_three_party_with_neighbor(t2, neighbor)
    # AD|BE and AE|BD cuts of the four-party composites.
    cut_ad_1 = et.rank_rational(et.flatten_matrix(glue1, 4, [0, 2]))
    cut_ad_2 = et.rank_rational(et.flatten_matrix(glue2, 4, [0, 2]))
    return {
        "amplitudes": [list(amps1), list(amps2)],
        "summary_equal": et.tripartite_summary(t1) == et.tripartite_summary(t2),
        "slocc_classes": [et.slocc_class3_amplitudes(amps1), et.slocc_class3_amplitudes(amps2)],
        "tangle_normalized": [
            str(et.tangle_normalized_amplitudes(amps1)),
            str(et.tangle_normalized_amplitudes(amps2)),
        ],
        "composite_AD_rank": [cut_ad_1, cut_ad_2],
        "is_ca_rectangle": False,
    }


def full_certificate() -> dict:
    return {
        "linear_theorem": linear_theorem_certificate(),
        "linear_ca_context": linear_ca_context_certificate(),
        "minimal_shape_1_2": minimal_shape_certificate(),
        "profile_separating_5_6": profile_separating_witness_5_6(),
        "robust_behavior_22_26": robust_behavior_witness_22_26(),
        "rank_profile_nonperm_7_11": rank_profile_nonperm_witness_7_11(),
        "non_ca_reference": composition_nonca_reference(),
    }
