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
                "satisfying: (A1) translation invariance; (A2) Minkowski additivity "
                "f(K+L)=f(K)+f(L); (A6) inclusion monotonicity (which implies Hausdorff "
                "continuity (A3) and positive homogeneity (A4) in degree 1); and (A5) segment "
                "law f([x,y])=|x-y|. (Equivalently one may assume (A1),(A2),(A5) plus a "
                "Lipschitz/Hausdorff-continuous homogeneous extension to the support-function "
                "span; the monotone form is the one used for the conjecture refutation.) "
                "Then there exists a unique signed Radon measure mu on S^1 with zero "
                "barycentre int u dmu(u)=0 such that f(K)=int h_K(u) dmu(u) for every "
                "compact convex K. Conversely every signed Radon measure mu with zero barycentre "
                "AND even part mu_e=(1/2)dtheta (equivalently mu=(1/2)dtheta+nu with nu odd "
                "zero-barycentre) defines such an f; zero barycentre alone is insufficient "
                "(e.g. mu=cos(3theta)dtheta has f(segment)=0 != length). "
                "The even part mu_e=(mu+mu_neg)/2 is forced to be (1/2) dtheta (uniform), "
                "so f = W_2 + L_nu with W_2 the normalized mean width (half perimeter) "
                "and nu=mu_o an odd signed measure with zero barycentre. "
                "Inclusion monotonicity of f is equivalent to mu >= 0."
            ),
            "quantifiers": "for all nonempty compact convex K in R^2 and all f satisfying the listed axioms",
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
            "label_note": "proved; no monotonicity needed for the symmetry argument",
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
            "label": "conjectural",
            "statement": (
                "Among monotone Minkowski-additive translation-invariant segment-matching "
                "functionals f on planar convex bodies, the universal spectral-space triple "
                "upper bound f({a,b,c}) <= (|a-b|+|b-c|+|c-a|)/2 = W_2({a,b,c}) for every triple "
                "and every placement forces f=W_2. Equivalently, the only Minkowski-additive "
                "marginal of the Euclidean tensor price family that can be realized by a "
                "spectral price on a Euclidean chart is the normalized mean width. "
                "Proof progress: f=W_2+L_nu with nu odd zero-barycentre; if the bound holds for "
                "all rotations of all triangles then the rotation average forces "
                "int h_T dnu=0 for all triangles T; reducing to nu=0 requires nonvanishing of "
                "every odd triangle harmonic, verified exactly on the 3-4-5 triangle for "
                "m=3,5,7,9,11."
            ),
            "status_detail": "evidence: exact violation of the triple bound by every nonzero Fourier-3 mode on some orientation; reduction to a single Fourier nonvanishing/density lemma",
        },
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
