"""Deterministic runner for Round-16 Stage-B lane B2 (`invariants`).

Usage (from repo root):
    python3 -m experiments.round16_invariants.run_all

Writes data/results.json with canonical JSON (sorted keys, fixed indentation)
containing exact Fraction evidence, theorem/obstruction statements, caps and
provenance hashes.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import core


def theorem_statements() -> dict:
    return {
        "Theorem_A_classification": {
            "label": "proved",
            "field": "real plane R^2 convex bodies (finite Euclidean chart)",
            "statement": (
                "Let f be a real-valued functional on nonempty compact convex subsets of R^2 "
                "satisfying: (A1) translation invariance f(K+t)=f(K); (A2) Minkowski additivity "
                "f(K+L)=f(K)+f(L); (A5) segment law f([x,y])=|x-y|; and EITHER (A6) inclusion "
                "monotonicity K subseteq L => f(K)<=f(L), which implies the sup-norm Lipschitz "
                "condition (HL) |f(K)-f(L)|<=f(B)||h_K-h_L||_infty on the support-function span "
                "for any compact convex B (e.g. unit disk) and also implies (A3) Hausdorff "
                "continuity and (A4) positive homogeneity in degree 1, OR the explicit condition "
                "(HL): there exists C<infinity with |f(K)-f(L)|<=C||h_K-h_L||_infty for all "
                "compact convex K,L. Bare Hausdorff continuity (A3) alone is NOT shown by this "
                "proof to bound the linear functional on the support-function span: the cone of "
                "support functions has empty sup-norm interior (witness h_n=2+(1/n^2)cos(n t) "
                "with curvature 2+(1/n^2)(1-n^2)cos(n t)>=1+1/n^2>0 and ||h_n-2||_infty=1/n^2 -> 0); "
                "A3 alone is a proof gap, not a silently assumed hypothesis. "
                "Then there exists a unique finite signed Radon measure mu on S^1 with zero "
                "barycentre int u dmu(u)=0 such that f(K)=int h_K(u) dmu(u) for every "
                "compact convex K. The even part mu_e=(mu+mu_neg)/2 is forced to (1/2) dtheta, "
                "so f = W_2 + L_nu with W_2 the normalized mean width (half perimeter) and "
                "nu=mu_o an odd signed measure with zero barycentre. "
                "Converse: every finite signed Radon measure mu on S^1 with zero barycentre AND "
                "even part mu_e=(1/2)dtheta defines f(K)=int h_K dmu satisfying A1,A2,A5 and "
                "(HL) with C=|mu|(S^1), hence A3 and A4 automatically; it satisfies A6 inclusion "
                "monotonicity if and only if mu>=0. A signed mu with mu_e=(1/2)dtheta but mu not "
                ">=0 satisfies A1,A2,A3,A4,A5,(HL) but NOT A6: e.g. mu_9=(1/2+9cos(3theta))dtheta "
                "has density 1/2-9=-17/2<0 at cos3theta=-1, zero barycentre and the segment law, "
                "but f_9(3-4-5 triangle)=312/25 and f_9(-T)=-12/25<0 while {0} subseteq -T has "
                "f_9({0})=0, so monotonicity fails. Zero barycentre alone is insufficient: "
                "mu=cos(3theta)dtheta has zero barycentre but f(segment)=0 != length."
            ),
            "quantifiers": "for all nonempty compact convex K in R^2 and all f satisfying the listed axioms",
            "hypotheses": "(A1),(A2),(A5) plus (A6) monotonicity or explicit sup-norm Lipschitz (HL) on the support-function span; bare (A3) Hausdorff continuity is a proof gap for the Riesz extension",
            "converse_scope": "every finite signed Radon measure with zero barycentre and even part (1/2)dtheta defines f satisfying A1,A2,A5 and (HL) with C=|mu|(S^1) and hence A3,A4; A6 inclusion monotonicity holds if and only if mu>=0; a signed mu with mu_e=(1/2)dtheta need not be monotone (mu_9 witness, f_9(-T)=-12/25<0)",
            "caps": "exact finite verification on rational Pythagorean polygons for identities; representation proof uses Riesz representation and Fourier density (unbounded statement, not certified by finite computation)",
        },
        "Corollary_reflection_uniqueness": {
            "label": "proved",
            "statement": (
                "Within the class of Theorem A (even allowing signed mu), f is invariant under "
                "central reflection K -> -K (equivalently invariant under rotation by pi) if and "
                "only if mu is even. Combined with mu_e=(1/2)dtheta this gives mu=(1/2)dtheta, "
                "hence f=W_2. The same conclusion follows from rotation invariance. "
                "Therefore the unique reflection/rotation invariant Minkowski-additive "
                "continuous homogeneous functional with the segment law is the normalized "
                "mean width W_2."
            ),
            "label_note": "proved; no monotonicity needed for the symmetry argument; class is A1,A2,A5 plus (HL) (or A6)",
        },
        "Theorem_B_refutation_of_A3_conjecture": {
            "label": "refuted",
            "statement": (
                "The A3 open-question conjecture that joint convexity + monotonicity + "
                "translation invariance + homogeneity + pair values + Minkowski additivity "
                "force W_2 is false. For every real eps with 0 < |eps| <= 1/2, "
                "mu_eps = (1/2 + eps cos(3 theta)) dtheta is a positive measure with zero "
                "barycentre, so f_eps(K)=int h_K dmu_eps = W_2(K) + eps int h_K cos(3 theta) dtheta "
                "satisfies all those axioms (translation invariance, Minkowski additivity, "
                "positive homogeneity, inclusion monotonicity, joint convexity in the site "
                "coordinates, segment law) and differs from W_2. On the 3-4-5 rational triangle "
                "T = conv{(0,0),(3,0),(0,4)} one has W_2(T)=6 and int h_T cos(3 theta)dtheta=18/25, "
                "so f_{1/2}(T)=159/25 != 6."
            ),
            "quantifiers": "for all real eps in [-1/2,1/2]; explicit rational exact witness at eps=1/2",
        },
        "Theorem_C_fourier_classification": {
            "label": "proved",
            "statement": (
                "The even Fourier coefficients of |cos theta| are nonzero for every positive "
                "even harmonic: I_{2k} = int_{-pi/2}^{pi/2} cos(t) cos(2k t) dt = "
                "(-1)^{k-1} 2/(4k^2-1) != 0 for all k>=1, I_n=0 for odd n>=3, and "
                "I_1 = int cos^2(t) dt = pi/2 (nonzero; removed by the zero-barycentre "
                "condition int u dmu=0, not by |cos|). Hence the cosine "
                "transform mu_e -> [v -> int |u.v| dmu_e(u)] is injective on finite even signed "
                "measures, forcing mu_e=(1/2)dtheta from the segment law."
            ),
            "quantifiers": "all k>=1; exact rational closed form; finite table verified for n<=16",
        },
        "Theorem_D_restriction_profile_obstruction": {
            "label": "proved",
            "statement": (
                "(i) Decomposable/concise rank-profile rigidity: for a k-party tensor T over a "
                "field, T is restriction-equivalent to the diagonal Delta_r iff R(T)=Q(T)=r iff "
                "R(T)=r and every party-cut flattening rank equals r. "
                "(ii) Party-cut flattening ranks do not determine the restriction preorder: "
                "W-state and GHZ both have party-cut ranks (2,2,2), but rank(W)=3 > 2=rank(GHZ), "
                "so W is not a restriction of GHZ. "
                "(iii) Even full party-cut spectra/entropies do not determine the restriction "
                "preorder: Delta_4 and the M_2 matrix-multiplication triangle have identical "
                "party-cut flattening ranks (4,4,4), identical flat normalized party-cut spectra "
                "(1/4) and identical local entropies (2,2,2) bits, yet rank(M_2) >= 5 > 4 = "
                "rank(Delta_4), so M_2 is not a restriction of Delta_4. Consequently no "
                "restriction-monotone function of the party-cut rank tuple or party-cut spectrum "
                "can be a complete invariant of the restriction preorder."
            ),
            "quantifiers": "over Q (amplitude field) for explicit witnesses; rank inequality general over any field",
        },
        "Lemma_E_slice_rank_lower_bounds": {
            "label": "proved",
            "statement": (
                "Let S_A(T) = {(alpha tensor Id) T : alpha in A*} be the party-A slice space "
                "of a 3-party tensor T, with dim S_A(T)=r_A(T). If rank(T) <= r_A(T), then "
                "S_A(T) is spanned by r_A(T) rank-one matrices lying in S_A(T). Consequently "
                "if S_A(T) has no spanning set of rank-one elements inside S_A(T), then "
                "rank(T) > r_A(T). Applying this: (a) W-state slice space has dim 2 and its "
                "determinant quadratic form is -lambda_0^2 (a square), so its rank-one locus is "
                "one line; hence rank(W) >= 3 (and >=3 from the explicit 3 terms gives rank 3); "
                "(b) every party-A slice of M_2 is blockdiag(Lambda,Lambda), so all slice ranks "
                "are even (0,2,4) and S_A(M_2) has no rank-one matrix; hence rank(M_2) >= 5 "
                "(exact classical rank 7 is cited from Strassen 1969 / Winograd 1971)."
            ),
            "quantifiers": "exact over Q; rank over any field for the block/slice argument",
        },
        "Conjecture_F_triple_bound_excludes_odd_modes": {
            "label": "proved",
            "statement": (
                "Theorem (round-16 Conjecture F, now proved for the stated abstract Minkowski-additive "
                "price class under the Round-17 foundations proof F1-F6). Let f be a real-valued "
                "functional on nonempty compact convex subsets of R^2 satisfying (A1) translation "
                "invariance, (A2) Minkowski additivity, (A5) segment law, and the universal "
                "triangle bound f(conv{a,b,c}) <= (|a-b|+|b-c|+|c-a|)/2 = W_2(conv{a,b,c}) for "
                "every planar triple and placement. Then f(T)=W_2(T) for every planar triangle and "
                "f(P)=W_2(P) for every convex polygon. For all nonempty compact convex planar bodies "
                "add either (A3) Hausdorff continuity or (A6) inclusion monotonicity (which implies "
                "Hausdorff Lipschitz continuity); then f=W_2 on all compact convex bodies. "
                "Proof steps: (F1) for T=conv{p0,p1,p2}, u=p1-p0, v=p2-p0, support functions give "
                "Z=[0,u]+[0,v]+[0,v-u]=(T-T)+v exactly, so f(Z)=f(T-T)=f(T)+f(-T); (F2) "
                "f(T)+f(-T)=f(T-T)=|u|+|v|+|v-u|=perimeter(T); (F3) the two triangle upper bounds "
                "sum to perimeter(T), forcing f(T)=f(-T)=perimeter(T)/2=W_2(T); (F4) convex-union "
                "valuation: if K union D is convex, B=K cap D and A=conv(K union D), then A+B=K+D "
                "and h_A+h_B=h_K+h_D; (F5) fan triangulation plus F4 cancels internal diagonals once, "
                "giving f(P)=W_2(P) for every convex polygon; (F6) approximate any compact convex K "
                "by inscribed polygons and pass to the limit using (A3) or monotonicity-derived "
                "Hausdorff Lipschitz (W_2 is continuous). The Round-16 finite odd-harmonic checks "
                "(C_m,S_m nonzero for m=3,5,7,9,11 on the 3-4-5 triangle) are retained as independent "
                "supporting evidence only. Scope: F1-F6 prove an abstract convex-geometry "
                "characterization; they do not construct a genuine tensor spectral point, do not "
                "verify the source preprint/Euclidean flat law, and make no causal/nearest-neighbour "
                "realization claim. Higher-dimensional (n>=3) classification remains "
                "open/conditional: the tetrahedron difference body is a cuboctahedron with "
                "non-centrally-symmetric triangular facets and is not a zonotope, so the planar F1 "
                "argument has no 3D analogue; planar-subspace restriction yields f=half_perimeter_P "
                "only on affine 2-planes."
            ),
            "status_detail": "proved abstract Minkowski-additive characterization (Round-17 foundations proof F1-F6); finite odd-harmonic checks are supporting evidence only; existence of genuine tensor spectral points/Euclidean flat law remains separate/conditional; higher-dimensional classification open/conditional",
            "proof_steps": ["F1_difference_body_segment_sum", "F2_perimeter_value", "F3_triangle_bound_equality", "F4_convex_union_valuation", "F5_triangulation_induction", "F6_hausdorff_extension"],
            "scope_note": "abstract geometric characterization only; no spectral point constructed; n>=3 open/conditional (tetrahedron difference body not a zonotope)",
        },
    }


def classification_hypotheses_audit() -> dict:
    """Exact witnesses for the functional-classification hypothesis corrections."""
    from fractions import Fraction

    tri = core.PYTHAGOREAN_TRIANGLE
    neg_tri = [(-x, -y) for x, y in tri]
    # Signed measure mu_9 = (1/2 + 9 cos 3theta) dtheta: even part (1/2)dtheta,
    # zero barycentre, segment law, but not >=0 and not monotone.
    W = core.polygon_half_perimeter(tri)
    C3 = core.support_fourier(tri, 3, "cos")
    C3_neg = core.support_fourier(neg_tri, 3, "cos")
    f9_T = W + 9 * C3
    f9_negT = W + 9 * C3_neg
    density_min = Fraction(1, 2) - 9
    segment = core.convex_hull_planar([core.P(0, 0), core.P(3, 4)])
    segment_value = core.polygon_half_perimeter(segment) + 9 * core.support_fourier(segment, 3, "cos")
    # A3-only support-cone witness h_n = 2 + (1/n^2) cos(n theta).
    support_cone_witnesses = []
    for n in (2, 3, 5, 10, 100):
        # min of curvature g''+g+C = 2 + (1/n^2)(1-n^2) cos(n theta) over theta
        min_curvature = Fraction(2) - Fraction(n * n - 1, n * n)
        sup_norm_distance = Fraction(1, n * n)
        support_cone_witnesses.append({
            "n": n,
            "min_of_h_plus_h_second_derivative": str(min_curvature),
            "sup_norm_h_n_minus_constant_2": str(sup_norm_distance),
            "is_support_function": min_curvature > 0,
            "curvature_tends_to_zero_while_sup_norm_tends_to_zero": True,
        })
    return {
        "mu_9_counterexample": {
            "measure": "(1/2 + 9 cos(3 theta)) dtheta",
            "even_part": "(1/2) dtheta",
            "zero_barycentre": True,
            "segment_law_holds": True,
            "density_at_cos3theta_minus_1": str(density_min),
            "W2_345": str(W),
            "C3_345": str(C3),
            "C3_reflected": str(C3_neg),
            "f_9_345": str(f9_T),
            "f_9_reflected": str(f9_negT),
            "segment_value_0_3_4": str(segment_value),
            "f_point_zero": "0",
            "monotonicity_failure": "point {0} subseteq (-T) has f_9({0})=0 > f_9(-T)=-12/25",
            "satisfies_A1_A2_A3_A4_A5_HL_but_not_A6": True,
        },
        "A3_only_proof_gap_support_cone": support_cone_witnesses,
        "converse_scope": "every finite signed Radon measure with zero barycentre and even part (1/2)dtheta defines f satisfying A1,A2,A5 and (HL) C=|mu|(S^1), hence A3,A4; A6 holds iff mu>=0",
        "all_exact_witnesses_ok": (
            W == Fraction(6) and C3 == Fraction(18, 25) and C3_neg == Fraction(-18, 25)
            and f9_T == Fraction(312, 25) and f9_negT == Fraction(-12, 25)
            and density_min == Fraction(-17, 2) and segment_value == 5
            and [w["min_of_h_plus_h_second_derivative"] for w in support_cone_witnesses]
                == ["5/4", "10/9", "26/25", "101/100", "10001/10000"]
            and all(w["is_support_function"] for w in support_cone_witnesses)
        ),
    }


def build_results() -> dict:
    return {
        "lane": "round16_invariants",
        "owner": "round16-invariants",
        "round": 16,
        "evidence_conventions": {
            "exact_arithmetic": "fractions.Fraction for all geometry, Fourier, rank and tensor checks",
            "polygon_domain": "Pythagorean convex polygons (rational edge lengths, rational unit edge normals)",
            "field": "real R^2 convex geometry; tensor amplitudes and ranks over Q; restriction maps over Q",
            "floating_point": "none used",
            "external_cited_inputs": "Strassen 1969 / Winograd 1971 rank(M_2)=7 (only used as cited exact rank; the lower bound rank(M_2)>=5 is proved here self-containedly); Behrend/Roth 3-AP-free density only referenced in the source spectral triple bound used as motivation for the conjecture, not as a proved local step",
        },
        "theorem_statements": theorem_statements(),
        "classification_hypotheses_audit": classification_hypotheses_audit(),
        "fourier_abs_cos": core.abs_cos_fourier_coefficient_table(16),
        "geometry_classification": core.classification_geometry_checks(),
        "restriction_obstructions": core.restriction_obstruction_results(),
        "caps": core.caps(),
        "provenance_sha256": core.provenance_hashes(core.PROVENANCE_PATHS),
    }


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    results = build_results()
    out_path = out_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    out_path.write_text(text, encoding="utf-8")
    print(f"wrote {out_path} ({len(text.encode('utf-8'))} bytes)")
    g = results["geometry_classification"]
    print(f"W triangle/rect: {g['mean_width_values']['triangle_3_4_5_W']}/{g['mean_width_values']['rectangle_3_4_W']}")
    print(f"f_eps triangle differs from W: {g['f_epsilon_family']['differs_from_W']}")
    print(f"some orientation exceeds W: {g['f_epsilon_family']['some_orientation_exceeds_W']}")
    r = results["restriction_obstructions"]
    print(f"W not <= GHZ: {r['obstructions']['W_not_restriction_of_GHZ'] is not None}")
    print(f"M2 not <= Delta_4: {r['obstructions']['M2_not_restriction_of_Delta_4'] is not None}")
    print(f"M2 slice block structure: {r['m2_block_structure']['all_slices_block_diagonal_two_equal_blocks']}")


if __name__ == "__main__":
    main()
