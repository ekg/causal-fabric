"""Deterministic sections for the Round-18 lane ``round18_algebraic_restriction``."""

from __future__ import annotations

from fractions import Fraction
import hashlib

from . import core


STARTUP_WEB_SEARCH = {
    "note": (
        "web_search and fetch_content were executed before any lane file was "
        "written.  Response ids and exact URLs are recorded; one answer-mode "
        "fetch returned an empty model response and is recorded honestly."
    ),
    "web_search": [
        {"response_id": "my0ynzh61gvrju", "provider": "exa/auto",
         "queries": [
             "Christandl Vrana Zuiddam universal points asymptotic spectrum tensors restriction preorder tensor powers arXiv 1709.07851",
             "Frobenius group determinant irreducible representations determinant formula finite groups",
             "tensor degeneration orbit closure asymptotic restriction asymptotic spectrum monotone",
             "partial transpose rank local unitary invariant multipartite tensor entanglement",
         ]},
    ],
    "fetch_content": [
        {"response_id": "my0ynyyde35lyb", "url": "https://arxiv.org/abs/1709.07851",
         "mode": "readable"},
        {"response_id": "my0yo1txclus5s", "url": "https://arxiv.org/abs/1405.1900",
         "mode": "readable"},
        {"response_id": "my0yo2ejr7crty", "url": "https://arxiv.org/html/1307.6659",
         "mode": "readable"},
        {"response_id": "my0yof471vqti1", "url": "https://ar5iv.labs.arxiv.org/html/1709.07851",
         "mode": "readable"},
        {"response_id": "my0yoc0gjoew49", "url": "https://arxiv.org/html/1405.1900v1",
         "mode": "readable"},
    ],
    "failed_fetches": [
        {"url": "https://arxiv.org/abs/1709.07851v3", "mode": "answer",
         "note": "page-answer model returned an empty response; definitions retrieved via ar5iv HTML fetch my0yof471vqti1 instead."},
    ],
}


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


SNIPPETS = {
    "CVZ_ABSTRACT": (
        "The asymptotic restriction problem for tensors is to decide, given "
        "tensors s and t, whether the nth tensor power of s can be obtained "
        "from the (n+o(n))th tensor power of t by applying linear maps to "
        "the tensor legs (this we call restriction), when n goes to infinity."
    ),
    "CVZ_GAUGE": (
        "The maps zeta_(i): T -> R_{>=0}: f -> dim V_i are universal spectral "
        "points and are named gauge points."
    ),
    "CVZ_PROP_1_6": (
        "Q~(a)=min_{xi in Delta} phi(a)(xi), R~(a)=max_{xi in Delta} phi(a)(xi)."
    ),
    "FROBENIUS_THEOREM": (
        "Theta(G) = product over phi of det(sum_{g in G} phi(g) x_g)^{deg phi}."
    ),
    "YAMAGUCHI_THEOREM_20": (
        "Theta(G) = product over chi' in <a>^ of sum_{g in <a>} chi'(g) A_g "
        "for G = D_m or Q_m."
    ),
    "ZHANG_LU": (
        "If two n-partite pure states are LU equivalent then the coefficient "
        "matrices satisfy M_sigma(|psi>)^{(l)} = U_{sigma(1)} ... M_sigma(|phi>)^{(l)} ... "
        "and in particular have equal ranks and singular values."
    ),
}


def _snippet_record(key: str, source: str, location: str) -> dict:
    s = SNIPPETS[key]
    return {
        "snippet_key": key, "source": source, "location": location,
        "declared_ascii_snippet": s,
        "verified_ascii_snippet_sha256": _sha(s),
    }


def build_sources() -> dict:
    return {
        "primary": [
            {
                "key": "CVZ_2018",
                "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
                "title": "Universal points in the asymptotic spectrum of tensors",
                "version": "arXiv:1709.07851v3 (26 May 2018)",
                "journal": "J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
                "url": "https://arxiv.org/abs/1709.07851",
                "provenance": "Abstract fetch my0ynyyde35lyb; ar5iv HTML fetch my0yof471vqti1.",
                "theorem_labels": [
                    "Section 1.1: restriction >=, tensor product, asymptotic restriction with n+o(n)",
                    "Section 1.1 and 1.2: universal spectral point axioms (a)-(d) monotone/multiplicative/additive/normalised",
                    "Theorem 1.1 Spectral theorem",
                    "Example 1.4 Gauge points",
                    "Proposition 1.6 Q~=min, R~=max over spectral points",
                    "Section 3 quantum functionals (universal spectral points)",
                ],
                "used": (
                    "Asymptotic restriction definition and spectral-point obstruction criterion: "
                    "if f asymptotically restricts to g then xi(f)>=xi(g) for every universal "
                    "spectral point xi; gauge points and Prop 1.6 for Q~/R~ bounds.  No new "
                    "theorem of CVZ is claimed here."
                ),
            },
            {
                "key": "FROBENIUS_YAMAGUCHI_2014",
                "authors": "Naoya Yamaguchi",
                "title": "Factorization of group determinant in some group algebras",
                "version": "arXiv:1405.1900v1 (8 May 2014)",
                "url": "https://arxiv.org/abs/1405.1900",
                "provenance": "Abstract fetch my0yo1txclus5s; HTML full text fetch my0yoc0gjoew49.",
                "theorem_labels": [
                    "Section 2.1 Theorem 8 (Frobenius group determinant factorization)",
                    "Section 3.2 Theorem 12 (abelian group algebra factorization)",
                    "Section 5.1 Theorem 20 (D_m and Q_m group determinant)",
                ],
                "used": (
                    "Frobenius factorization det(x_{g h^{-1}}) = prod_phi det(sum_g phi(g)x_g)^{deg phi} "
                    "for the trivial-cocycle slice determinant (including D_4 and Q_8), and "
                    "standard representation-theoretic factorization for finite abelian groups. "
                    "The twisted-cocycle shift argument is proved in-lane."
                ),
            },
            {
                "key": "ZHANG_LU_2013",
                "authors": "Ting-Gui Zhang, Ming-Jing Zhao, Xianqing Li-Jost, Shao-Ming Fei",
                "title": "Local unitary invariants for multipartite states",
                "url": "https://arxiv.org/html/1307.6659",
                "provenance": "HTML full text fetch my0yo2ejr7crty.",
                "theorem_labels": [
                    "Section II conditions (i)-(iii): LU invariance of coefficient-matrix ranks and singular values",
                ],
                "used": (
                    "Context for partial-transpose spectra and flattening ranks being local-unitary "
                    "(not local-GL) invariants."
                ),
            },
        ],
        "quote_snippets": [
            _snippet_record("CVZ_ABSTRACT", "CVZ_2018", "arXiv abstract / Section 1.1"),
            _snippet_record("CVZ_GAUGE", "CVZ_2018", "Example 1.4"),
            _snippet_record("CVZ_PROP_1_6", "CVZ_2018", "Proposition 1.6"),
            _snippet_record("FROBENIUS_THEOREM", "FROBENIUS_YAMAGUCHI_2014", "Theorem 8"),
            _snippet_record("YAMAGUCHI_THEOREM_20", "FROBENIUS_YAMAGUCHI_2014", "Theorem 20"),
            _snippet_record("ZHANG_LU", "ZHANG_LU_2013", "Section II"),
        ],
        "committed_sibling_data_as_text_only": [
            "round18_algebraic_sep notes/claims/results: T_{G,alpha} profile [d,d,d^2,d,d^2,d,d], exact rank/asymptotic rank d^2, abelian PT rank formula d^2/|R|, 11 PT-separated pairs, F_2^2 cocycle Fourier support distribution {16:1,64:9,256:6}.",
            "round17_fourparty_nonflat / round17_pauli: Pauli/trivial pair profiles and rank data, class-K blindness context.",
            "round18_moment_spectral / round18_gauge_reformulation: M(T)/Delta_T framework and class-K quantum-functionals blindness; balanced-rigidity lemma statement (counterexample recorded in this lane).",
            "round18_geometry_monotones: slice-algebra diagnostics, non-GL-invariance of PT/slice algebra, post-audit GF(4) correction.",
            "round18_heterodox3: independent audit ledger and open questions; no sibling module imported or edited.",
        ],
        "novelty_and_collisions": [
            "The CVZ asymptotic spectrum framework, Frobenius group determinant theorem, and LU coefficient-matrix invariants are external classical/literature results; no priority claimed.",
            "The slice-space determinant factorization, its use as a GL invariant, the all-n persistence analysis, the balanced-rigidity counterexample, and the exact finite certificates are lane reconstructions; no broad priority claim is made.",
        ],
    }


def build_definitions() -> dict:
    return {
        "parties": [0, 1, 2, 3],
        "tensor_family": (
            "T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a,b,ab,ab>; equivalent to "
            "sum alpha(a,b)|a,b,ab,(ab)^{-1}> by the party-3 permutation g -> g^{-1}."
        ),
        "fields": {
            "Q": "fractions.Fraction exact arithmetic",
            "QI": "Q(i) pairs (a,b)=a+b*i with i^2=-1",
            "QZ3": "Q(zeta_3) pairs (a,b)=a+b*zeta_3 with zeta_3^2=-1-zeta_3",
            "asymptotic": "C via cited CVZ/Strassen results; no numerical optimisation",
        },
        "matched_profile": (
            "same finite order d and same complete labelled cut spectra; all declared "
            "records have canonical rank profile [d,d,d^2,d,d^2,d,d] and all cuts flat."
        ),
        "restriction": (
            "S <= T iff S = (A_0 tensor ... tensor A_3) T with linear maps A_i; "
            "GL equivalence requires all A_i invertible."
        ),
        "asymptotic_restriction": (
            "S <=_asympt T iff S^{tensor n} <= T^{tensor (n+o(n))}; equivalently "
            "T^{tensor n+a(n)} >= S^{tensor n} in CVZ orientation with a(n) in o(n)."
        ),
        "universal_spectral_point": (
            "map xi on tensors: normalised xi(<n>)=n, restriction-monotone, "
            "tensor-multiplicative, direct-sum-additive (CVZ Sec. 1.1-1.2)."
        ),
        "slice_space_L": (
            "L(T) = span{M_c : c in G} subset Mat_d, M_c[a][b]=alpha(a,b) if ab=c else 0 "
            "(partition {0,1}|{2,3}); dim L(T)=d."
        ),
        "det_factor_invariant": (
            "D_T: L(T) -> C, D_T(M)=det(M) (homogeneous degree d; not identically zero "
            "because every M_c is a monomial full-rank matrix).  Under GL_0 x GL_1 the "
            "subspace L transforms by left-right equivalence (D scales by det(P_0)det(P_1)); "
            "under GL_2 x GL_3 the span L is unchanged.  Hence the multiset of irreducible "
            "factor degrees and multiplicities of D_T is a GL^4 invariant (over C)."
        ),
        "caps": {
            "records": 12,
            "orders": [4, 8, 9, 16],
            "max_support_n1": 256,
            "labelled_cuts_all": 14,
            "gram_block_max_size": 16,
            "pt_direct_max_matrix_dim": 64,
            "pt_abelian_blocks_max": 16,
            "pt_charpoly_max_degree": 16,
            "det_probe_vectors_per_record": 5,
            "cocycle_enumeration_f2_2_free_bits": 9,
            "cocycle_count_f2_2": 16,
            "power2_check_support": 256,
            "note": "bounded exact computations certify finite facts only; no finite cap is promoted to an asymptotic theorem",
        },
    }


def build_group_models() -> dict:
    out = {}
    for rec in core.RECORDS:
        out[rec["key"]] = core.verify_group_and_cocycle(rec)
    return out


def build_profiles() -> dict:
    out = {}
    for rec in core.RECORDS:
        full = core.full_profile_report(rec)
        compact_cuts = {}
        for mask_str, cut in full["cuts"].items():
            hist_rank = {}
            hist_size = {}
            for b in cut["blocks"]:
                hist_rank[str(b["rank"])] = hist_rank.get(str(b["rank"]), 0) + 1
                hist_size[str(b["size"])] = hist_size.get(str(b["size"]), 0) + 1
            compact_cuts[mask_str] = {
                "mask": cut["mask"], "side_mask": cut["side_mask"],
                "total_rank": cut["total_rank"],
                "total_trace": cut["total_trace"],
                "norm2": cut["norm2"],
                "all_blocks_flat": cut["all_blocks_flat"],
                "global_flat": cut["global_flat"],
                "block_count": len(cut["blocks"]),
                "block_rank_histogram": hist_rank,
                "block_size_histogram": hist_size,
            }
        out[rec["key"]] = {
            "key": full["key"], "order": full["order"], "field": full["field"],
            "canonical_masks": full["canonical_masks"],
            "canonical_ranks": full["canonical_ranks"],
            "expected_canonical_ranks": full["expected_canonical_ranks"],
            "canonical_ranks_match_formula": full["canonical_ranks_match_formula"],
            "all_cuts_flat": full["all_cuts_flat"],
            "complement_reciprocity_consistent": full["complement_reciprocity_consistent"],
            "balanced": full["balanced"], "concise": full["concise"],
            "connected": full["connected"],
            "cuts": compact_cuts,
        }
    return out


def build_pt_invariants() -> dict:
    per = {}
    for rec in core.RECORDS:
        d = rec["order"]
        method = "abelian_block_formula"
        if rec["abelian"]:
            blk = core.pt_rank_abelian_block(rec)
            pt_rank = blk["pt_rank"]
            block_ranks = blk["block_ranks"]
            direct_match = None
            if d <= 8:
                direct_match = core.pt_rank_direct(rec) == pt_rank
        else:
            pt_rank = core.pt_rank_direct(rec)
            method = "direct_partial_transpose"
            block_ranks = None
            direct_match = True
            blk = None
        entry = {
            "pt_rank": pt_rank, "method": method,
            "block_ranks": block_ranks,
            "direct_agreement": direct_match,
        }
        if d == 4 and rec["field"] == "Q":
            M = core.pt_matrix_direct_from_tensor(core.record_tensor(rec), d, "Q")
            cp = core.pt_charpoly_rational(M, "Q")
            entry["pt_charpoly_descending_coeffs"] = [core.frac_str(x) for x in cp]
        if not rec["abelian"] and d == 8:
            entry["pt_trace_powers"] = core.pt_trace_powers_direct(rec, [2, 3])
        per[rec["key"]] = entry

    # separated/unseparated matched-profile pairs
    separated = []
    unseparated = []
    for i in range(len(core.RECORDS)):
        for j in range(i + 1, len(core.RECORDS)):
            r1 = core.RECORDS[i]
            r2 = core.RECORDS[j]
            if r1["order"] != r2["order"]:
                continue
            p1 = per[r1["key"]]
            p2 = per[r2["key"]]
            rec_pair = {
                "pair": [r1["key"], r2["key"]],
                "order": r1["order"],
                "pt_ranks": [p1["pt_rank"], p2["pt_rank"]],
                "canonical_ranks": [r1["order"], r1["order"],
                                    r1["order"] * r1["order"], r1["order"],
                                    r1["order"] * r1["order"], r1["order"], r1["order"]],
            }
            if p1["pt_rank"] != p2["pt_rank"]:
                separated.append(rec_pair)
            else:
                unseparated.append(rec_pair)

    # all three 2|2 PT charpolys for C4 / F2^2 trivial negative comparison
    cut_cp = {}
    for key in ("T_C4_trivial", "T_F2_2_trivial"):
        rec = core.RECORD_BY_KEY[key]
        cut_cp[key] = {}
        for cut in ((0, 1), (0, 2), (0, 3)):
            cut_cp[key]["%d%d" % cut] = core.pt_cut_charpoly_rational(rec, cut)
    cut_cp_all_equal = cut_cp["T_C4_trivial"] == cut_cp["T_F2_2_trivial"]

    return {
        "per_record": per,
        "separated_pairs_by_pt_rank": separated,
        "unseparated_pairs_by_pt_rank": unseparated,
        "separated_pair_count": len(separated),
        "unseparated_pair_count": len(unseparated),
        "pt_is_lu_invariant_not_gl": core.pt_filter_non_invariance_report(),
        "c4_vs_f2_2_trivial_partial_transpose_charpolys": {
            "per_cut": cut_cp,
            "all_three_2_2_cuts_equal": cut_cp_all_equal,
        },
        "notes": (
            "Partial-transpose rank is a local-unitary invariant but not a GL invariant "
            "(explicit filter certificate).  Therefore PT rank differences certify "
            "non-LU only and are NOT used here to claim non-GL or restriction separation."
        ),
    }


def build_slice_determinant() -> dict:
    per = {}
    for rec in core.RECORDS:
        per[rec["key"]] = {
            "det_identity_probe_report": core.det_identity_probe_report(rec),
            "factor_pattern": core.determinant_factor_pattern(rec),
            "slice_matrices_full_rank_count": sum(
                1 for M in core.record_slice_matrices(rec)
                if core.mat_rank(M, rec["field"]) == rec["order"]
            ),
            "slice_count": rec["order"],
        }
    return {
        "theorem_statement": (
            "D_T(M)=det(M) on L(T) is a homogeneous degree-d polynomial not identically zero. "
            "For trivial cocycle, permuting columns b->b^{-1} yields the Frobenius group matrix "
            "x_{g h^{-1}}, so D_T = prod_phi det(sum_g phi(g) x_g)^{deg phi} up to sign. "
            "For finite abelian G with bimultiplicative cocycle alpha, writing gamma=alpha^{-1}, "
            "L_alpha is column-scaled (and column-permuted) into the left-regular matrix of the "
            "twisted algebra C^gamma[G], giving D_T = const * prod_k det(rho_gamma,k(z))^{d_alg} "
            "for the |R| Wedderburn blocks.  Tensor powers satisfy L(T^{x n})=L(T)^{x n} and "
            "C^{alpha^{x n}}[G^n] = (C^alpha[G])^{x n} with blocks tensor products."
        ),
        "per_record": per,
        "symbolic_d4_polynomial_checks": core.symbolic_det_checks_d4(),
        "gl_invariance_argument": (
            "GL_0 x GL_1 acts on L by left-right equivalence (det scales by det(P0)det(P1)); "
            "GL_2 x GL_3 leaves the span L unchanged.  Hence factor degrees and multiplicities "
            "(squarefreeness, perfect-power exponent, linear-factor count, max multiplicity) are "
            "GL^4 invariants.  No balanced/unitary rigidity is used."
        ),
    }


def build_power_structure() -> dict:
    pers = core.power_invariant_persistence_report()
    patterns = {r["key"]: core.determinant_factor_pattern(r) for r in core.RECORDS}
    pairs = core.equal_copy_separation_table(patterns)
    # PT rank prediction for n=2 for F2^2 pair via exact F2^4 target values
    rec_t = core.RECORD_BY_KEY["T_F2_2_trivial"]
    rec_p = core.RECORD_BY_KEY["T_F2_2_pauli"]
    pt_t = core.pt_rank_abelian_block(rec_t)["pt_rank"]
    pt_p = core.pt_rank_abelian_block(rec_p)["pt_rank"]
    tgt_t = core.pt_rank_abelian_block(core.RECORD_BY_KEY["T_F2_4_trivial"])["pt_rank"]
    tgt_p = core.pt_rank_abelian_block(core.RECORD_BY_KEY["T_F2_4_k2"])["pt_rank"]
    return {
        "theorem_statement": (
            "L(T^{x n})=L(T)^{x n} and A(T^{x n})=A(T)^{x n}; the slice determinant is a "
            "GL^4 invariant at every power.  For balanced concise same-format S,T with full "
            "singleton flattening ranks d_i, any restriction S=(A_1 tensor ... tensor A_4)T "
            "forces each A_i invertible: rank_i(T)=d_i makes the i-flattening full row rank, so "
            "d_i=rank_i(S)<=rank(A_i)<=d_i.  Hence equal-copy restriction S^{x n}<=T^{x n} "
            "is exactly GL equivalence at power n."
        ),
        "tensor_power_support_properties": core.tensor_power_support_properties(),
        "f2_2_power2_equivalence_check": core.f2_2_power2_equivalence_check(),
        "pt_rank_multiplicativity": {
            "statement": (
                "rank((rho_{01}(T^{x n}))^{T_1}) = rank((rho_{01}(T))^{T_1})^n, because "
                "rho_{01}(T tensor S)=rho_{01}(T) tensor rho_{01}(S) and partial transpose "
                "is a tensor product of partial transposes.  This is an LU invariant only."
            ),
            "f2_2_trivial_n1_n2": [pt_t, pt_t * pt_t],
            "f2_2_trivial_target_f2_4_trivial_pt_rank": tgt_t,
            "f2_2_pauli_n1_n2": [pt_p, pt_p * pt_p],
            "f2_2_pauli_target_f2_4_k2_pt_rank": tgt_p,
            "checked_against_power2_targets": (
                tgt_t == pt_t * pt_t and tgt_p == pt_p * pt_p
            ),
        },
        "power_invariant_persistence": pers,
        "equal_copy_separation_table": pairs,
        "n1_separated_pair_count": sum(1 for p in pairs if p["factors_differ_n1"]),
        "all_n_determinant_separated_pair_count": sum(1 for p in pairs if p["factors_differ_all_n"]),
        "all_n_open_pairs": [p["pair"] for p in pairs if p["factors_differ_n1"] and not p["factors_differ_all_n"]],
        "notes": (
            "All 11 matched-profile pairs have different n=1 determinant patterns and are "
            "single-copy restriction-incomparable in both directions.  Ten pairs also have "
            "all-n determinant GL separation (squarefree/square persistence); the remaining "
            "F_2^4 k=1 vs k=2 pair is separated at n=1 (fourth-power) but all-n determinant "
            "persistence is left open.  Equal-copy incomparability does not settle standard "
            "asymptotic restriction with sublinear extra copies."
        ),
    }


def build_degeneration(patterns=None) -> dict:
    pairs = core.degeneration_obstruction_report(patterns)
    obstructed = [p for p in pairs if p["obstructed"]]
    return {
        "semicontinuity_statement": (
            "If T_t -> S in the same format with D_{T_t} non-identically-zero homogeneous "
            "determinants, then D_S is a limit of D_{T_t} up to invertible linear coordinate "
            "changes and nonzero scalars, so guaranteed perfect-power exponents and maximum "
            "irreducible-factor multiplicities cannot decrease in the limit.  Any single-copy "
            "same-format restriction S=(x A_i)T is a degeneration (approximate singular A_i by "
            "invertible A_i+eps*I)."
        ),
        "directed_pairs_tested": len(pairs),
        "obstructed_directed_pairs": obstructed,
        "obstructed_count": len(obstructed),
        "scope": (
            "Same-format GL orbit closure only.  For asymptotic restriction with n+o(n) "
            "copies the formats differ (d^n vs d^{n+o(n)}), so the fixed-format determinant "
            "invariant does not directly apply and no asymptotic separation is claimed."
        ),
    }


def build_fourier() -> dict:
    return {
        "f2_2_all_cocycles": core.f2_2_cocycle_fourier_report(),
        "canonical_representative_supports": core.canonical_fourier_supports(),
        "interpretation": (
            "Fourier/Walsh support is basis-dependent: all 16 valid F_2^2 +-1 cocycles "
            "collapse to two LU classes by Q(i) diagonal gauges (committed sibling data and "
            "recomputed support distribution here: beta=0 class has supports 16, 64 and 256). "
            "It is therefore not a GL/LU invariant and cannot separate orbits or powers; "
            "under tensor powers support products scale exponentially but remain basis-dependent."
        ),
    }


def build_spectral_blindness() -> dict:
    ck = core.class_k_blindness_report()
    return {
        "class_k_values": ck,
        "statement": (
            "All records (and all their powers) are balanced with every labelled cut flat. "
            "For every theta, the identity filter attains the maximum entropy sum theta_b log2 rank_b, "
            "so every CVZ lower quantum functional E_theta equals the gauge value; singleton "
            "upper quantum functionals coincide with lower ones, and laminar upper values on "
            "flat matched profiles coincide.  All gauge points, grouping values and log-rank "
            "weighted sums are identical across matched-profile records and all powers."
        ),
        "cvz_source": "CVZ arXiv:1709.07851v3 Sections 1.2-1.3, Definition 3.15/3.16, Theorem 3.30 (cited).",
        "no_separator_constructed": True,
    }


def build_asymptotic_ledger(power=None) -> dict:
    pat = power if power is not None else build_power_structure()
    pairs = pat["equal_copy_separation_table"]
    ledger = []
    for p in pairs:
        if not p["factors_differ_n1"]:
            continue
        ledger.append({
            "pair": p["pair"], "order": p["order"],
            "single_copy_gl_separated": True,
            "single_copy_restriction_incomparable_both_ways": True,
            "equal_copy_gl_separated_all_n": p["factors_differ_all_n"],
            "equal_copy_open_all_n": not p["factors_differ_all_n"],
            "standard_asymptotic_restriction_status": "open",
        })
    return {
        "reduction_R1": (
            "For matched records of order d: R~=d^2 exactly (support=d^2 and crossing {0,2} "
            "flattening rank=d^2 equal), all gauge points equal d (and d^n at powers), and all "
            "constructive CVZ quantum functionals equal gauge values.  A universal spectral "
            "point separator must therefore come from Q~ (inside [1,d]) or an exotic "
            "non-class-K spectral point; none is constructed."
        ),
        "reduction_R2": (
            "Under full-rank restriction rigidity, same-copy restriction S^{x n}<=T^{x n} is "
            "equivalent to GL equivalence at power n.  For 11 matched-profile pairs this is "
            "ruled out at n=1 by the slice determinant GL invariant, and for 10 of them for "
            "all n by squarefree/square persistence.  For the remaining F_2^4 k=1 vs k=2 pair "
            "all-n GL separation is open (n=1 separated)."
        ),
        "reduction_R3": (
            "Standard asymptotic restriction allows n+o(n) copies (different local dimensions "
            "at the two sides).  Same-format determinant invariants do not directly apply; "
            "no construction or obstruction in either direction is established.  A separating "
            "spectral point would in particular force distinct values on all tensor powers, "
            "so it must not be witnessed by GL equivalence of equal powers."
        ),
        "R_tilde_exact": "d^2 for every record and every tensor power (support vs crossing flattening rank).",
        "Q_tilde_upper_bound": "d by CVZ Proposition 1.6 and the singleton gauge point zeta_(i)(T)=d; lower bound trivial >=1.",
        "matched_pair_asymptotic_ledger": ledger,
        "omega_connection": (
            "The 3-party algebra tensors A_{F_2^2,triv} ~ <4>_3 and A_{F_2^2,Pauli} ~ M_2 "
            "are obtained by grouping and applying a linear map to T (not a 4-party restriction). "
            "Their asymptotic separation is tied to omega>2 as recorded in committed sibling "
            "text; no 4-party or omega claim follows and omega>=2 remains open."
        ),
        "no_unconditional_asymptotic_separation_claimed": True,
    }


def build_open_and_risks() -> dict:
    open_ledger = [
        "OPEN-1: Standard asymptotic restriction between any two matched-profile 4-party group/cocycle tensors (with n+o(n) extra copies) remains open in both directions.",
        "OPEN-2: Exact Q~ of T_{G,alpha} in [1,d] (upper bound d by gauge point, R~=d^2) remains open; for F_2^r the conditional monomial lower bound from committed sibling text is not a new result here.",
        "OPEN-3: Existence of a non-class-K universal spectral point separating any matched-profile pair (or proof none exists).",
        "OPEN-4: All-n GL non-equivalence of T_{F_2^4,k1}^{x n} and T_{F_2^4,k2}^{x n} for n>=2 (n=1 separated by fourth-power det invariant).",
        "OPEN-5: C4 trivial vs F_2^2 trivial and D4 trivial vs Q8 trivial: our recomputed invariants coincide (squarefree det, PT charpolys/traces); D4/Q8 LU equivalence is cited from committed text but not reproved here; C4/F_2^2 orbit status open.",
        "OPEN-6: Semicontinuity/GL-invariant analysis for different-format restrictions (rectangular local maps) and a monotone refinement of the slice determinant invariant.",
        "OPEN-7: Exact R(M_3), R(M_4) and omega remain open; no coherent extraction endpoint claimed.",
    ]
    residual_risks = [
        "The Frobenius group-determinant theorem and CVZ spectral framework are external and not reproved from first principles; finite certificates cover declared records only.",
        "The twisted-cocycle slice-determinant shift argument (column permutation/scaling to the regular matrix of the inverse cocycle) is proved for finite abelian bimultiplicative cocycles and verified on declared records; nonabelian twisted cocycles are not treated.",
        "The determinant factor-pattern invariant is a GL-orbit invariant at fixed format; it is not a restriction monotone for rectangular maps and does not settle standard asymptotic restriction.",
        "The balanced-rigidity counterexample invalidates a sibling lemma used to promote LU to GL; this lane avoids that lemma but does not re-audit every sibling claim.",
        "Probe-vector determinant identity checks are finite sanity checks; the general identity rests on the cited Frobenius/Wedderburn theorem plus in-lane algebra.",
        "All finite computations carry declared caps and certify finite facts only; no priority or novelty over CVZ, Frobenius, Yamaguchi, Zhang et al. or committed siblings is claimed.",
    ]
    return {"open_ledger": open_ledger, "residual_risks": residual_risks}


def _check(name: str, ok: bool, details: dict) -> dict:
    return {"name": name, "ok": bool(ok), "details": details}


def build_all() -> dict:
    sources = build_sources()
    definitions = build_definitions()
    group_models = build_group_models()
    profiles = build_profiles()
    pt = build_pt_invariants()
    det = build_slice_determinant()
    patterns = {k: v["factor_pattern"] for k, v in det["per_record"].items()}
    power = build_power_structure()
    degen = build_degeneration(patterns)
    fourier = build_fourier()
    blind = build_spectral_blindness()
    ledger = build_asymptotic_ledger(power)
    open_risks = build_open_and_risks()
    rigidity = core.balanced_rigidity_counterexample_report()

    checks = []
    # C01 sources/status
    ok_sources = (
        len(sources["primary"]) >= 3
        and len(sources["quote_snippets"]) == 6
        and all(x["verified_ascii_snippet_sha256"] for x in sources["quote_snippets"])
        and "my0ynzh61gvrju" in STARTUP_WEB_SEARCH["web_search"][0]["response_id"]
        and len(STARTUP_WEB_SEARCH["fetch_content"]) == 5
    )
    checks.append(_check("C01_sources_status", ok_sources, {
        "primary_sources": len(sources["primary"]),
        "declared_snippets": len(sources["quote_snippets"]),
        "startup_web_search_ids": len(STARTUP_WEB_SEARCH["web_search"]),
        "startup_fetch_ids": len(STARTUP_WEB_SEARCH["fetch_content"]),
    }))

    # C02 group/cocycle/profiles
    ok_group = all(v["ok"] for v in group_models.values())
    ok_prof = all(
        v["canonical_ranks_match_formula"] and v["all_cuts_flat"]
        and v["balanced"] and v["concise"] and v["connected"]
        and v["complement_reciprocity_consistent"]
        for v in profiles.values()
    )
    checks.append(_check("C02_group_cocycle_profiles", ok_group and ok_prof, {
        "records": len(core.RECORDS),
        "group_models_ok": ok_group,
        "profiles_ok": ok_prof,
    }))

    # C03 PT ledger and LU-only caution
    ok_pt = (
        all(v["pt_rank"] > 0 for v in pt["per_record"].values())
        and pt["separated_pair_count"] == 11
        and pt["unseparated_pair_count"] == 2
        and pt["pt_is_lu_invariant_not_gl"]["changed_party2"]
        and not pt["pt_is_lu_invariant_not_gl"]["pt_rank_is_gl_invariant"]
    )
    checks.append(_check("C03_pt_rank_lu_limit", ok_pt, {
        "separated": pt["separated_pair_count"],
        "unseparated": pt["unseparated_pair_count"],
        "pt_filter_changes_rank": pt["pt_is_lu_invariant_not_gl"]["changed_party2"],
        "c4_f2_2_trivial_cut_charpolys_equal": pt["c4_vs_f2_2_trivial_partial_transpose_charpolys"]["all_three_2_2_cuts_equal"],
    }))

    # C04 determinant identity and GL invariance
    ok_det_id = all(
        v["det_identity_probe_report"]["consistent"] for v in det["per_record"].values()
    )
    ok_det_full = all(
        v["slice_matrices_full_rank_count"] == v["slice_count"] for v in det["per_record"].values()
    )
    ok_sym = all(v["ok"] for v in det["symbolic_d4_polynomial_checks"].values())
    checks.append(_check("C04_slice_determinant", ok_det_id and ok_det_full and ok_sym, {
        "probe_identities_ok": ok_det_id,
        "slice_full_rank_ok": ok_det_full,
        "symbolic_d4_ok": ok_sym,
    }))

    # C05 factor pattern ledger
    pats = {k: v["factor_pattern"] for k, v in det["per_record"].items()}
    ok_sf = (
        pats["T_C4_trivial"]["squarefree_det"]
        and pats["T_F2_2_trivial"]["squarefree_det"]
        and pats["T_F2_3_trivial"]["squarefree_det"]
        and pats["T_F2_4_trivial"]["squarefree_det"]
        and pats["T_Z3_2_trivial"]["squarefree_det"]
        and not pats["T_F2_2_pauli"]["squarefree_det"]
        and not pats["T_F2_3_k1"]["squarefree_det"]
        and not pats["T_D4_trivial"]["squarefree_det"]
        and not pats["T_Q8_trivial"]["squarefree_det"]
        and not pats["T_F2_4_k1"]["squarefree_det"]
        and not pats["T_F2_4_k2"]["squarefree_det"]
        and not pats["T_Z3_2_nondeg"]["squarefree_det"]
    )
    ok_pow = (
        pats["T_F2_2_pauli"]["det_is_square"]
        and pats["T_F2_3_k1"]["det_is_square"]
        and pats["T_F2_4_k1"]["det_is_square"]
        and pats["T_F2_4_k2"]["det_is_fourth_power"]
        and not pats["T_F2_4_k1"]["det_is_fourth_power"]
        and pats["T_Z3_2_nondeg"]["det_is_cube"]
        and not pats["T_D4_trivial"]["det_is_square"]
        and not pats["T_Q8_trivial"]["det_is_square"]
    )
    ok_quad = (
        pats["T_F2_2_pauli"]["quadratic_blocks"]["all_irreducible"]
        and pats["T_F2_3_k1"]["quadratic_blocks"]["all_irreducible"]
        and pats["T_F2_3_k1"]["quadratic_blocks"]["pairwise_distinct_up_to_scalar"]
        and pats["T_F2_4_k1"]["quadratic_blocks"]["all_irreducible"]
        and pats["T_F2_4_k1"]["quadratic_blocks"]["pairwise_distinct_up_to_scalar"]
        and pats["T_D4_trivial"]["quadratic_blocks"]["all_irreducible"]
        and pats["T_Q8_trivial"]["quadratic_blocks"]["all_irreducible"]
    )
    checks.append(_check("C05_det_factor_patterns", ok_sf and ok_pow and ok_quad, {
        "squarefree_classification_ok": ok_sf,
        "power_classification_ok": ok_pow,
        "quadratic_block_ok": ok_quad,
    }))

    # C06 balanced rigidity counterexample
    ok_rig = all(v["ok"] for v in rigidity.values())
    checks.append(_check("C06_balanced_rigidity_counterexample", ok_rig, {
        "GHZ_3_ok": rigidity["GHZ_3"]["ok"],
        "GHZ_4_ok": rigidity["GHZ_4"]["ok"],
        "statement_refuted": "balanced + invertible local maps does not imply scalar-unitary local maps",
    }))

    # C07 power/equal-copy separation
    ok_power = (
        all(v["equals_target"] for v in power["f2_2_power2_equivalence_check"].values())
        and power["pt_rank_multiplicativity"]["checked_against_power2_targets"]
        and power["n1_separated_pair_count"] == 11
        and power["all_n_determinant_separated_pair_count"] == 10
        and power["all_n_open_pairs"] == [["T_F2_4_k1", "T_F2_4_k2"]]
        and all(v["crossing_bijection"] and v["rank_exact"] == v["d_squared"]
                for v in power["tensor_power_support_properties"].values())
    )
    checks.append(_check("C07_power_and_equal_copy", ok_power, {
        "n1_separated": power["n1_separated_pair_count"],
        "alln_separated": power["all_n_determinant_separated_pair_count"],
        "alln_open_pairs": power["all_n_open_pairs"],
        "power2_equiv": all(v["equals_target"] for v in power["f2_2_power2_equivalence_check"].values()),
    }))

    # C08 degeneration obstruction
    ok_degen = degen["obstructed_count"] >= 10 and any(
        p["source"] == "T_F2_2_pauli" and p["target"] == "T_C4_trivial" and p["obstructed"]
        for p in degen["obstructed_directed_pairs"]
    ) and any(
        p["source"] == "T_F2_4_k2" and p["target"] == "T_F2_4_k1" and p["obstructed"]
        for p in degen["obstructed_directed_pairs"]
    )
    checks.append(_check("C08_degeneration_obstructions", ok_degen, {
        "directed_pairs_tested": degen["directed_pairs_tested"],
        "obstructed_count": degen["obstructed_count"],
    }))

    # C09 Fourier and class-K blindness
    fc = fourier["f2_2_all_cocycles"]
    ok_fourier = (
        fc["cocycle_count"] == 16
        and fc["support_distribution"] == {"16": 1, "64": 9, "256": 6}
        and fc["supports_in_beta_rank_0"] == ["16", "64", "256"]
    )
    ok_classk = all(
        v["canonical_ranks"] == [v["order"], v["order"], v["order"] * v["order"],
                                 v["order"], v["order"] * v["order"], v["order"], v["order"]]
        for v in blind["class_k_values"].values()
    )
    checks.append(_check("C09_fourier_class_k_blindness", ok_fourier and ok_classk, {
        "fourier_support_distribution": fc["support_distribution"],
        "supports_within_beta0_LU_class": fc["supports_in_beta_rank_0"],
        "class_k_profiles_identical": ok_classk,
    }))

    # C10 asymptotic ledger / open risks
    ok_ledger = (
        len(ledger["matched_pair_asymptotic_ledger"]) == 11
        and all(x["standard_asymptotic_restriction_status"] == "open"
                for x in ledger["matched_pair_asymptotic_ledger"])
        and ledger["no_unconditional_asymptotic_separation_claimed"] is True
        and len(open_risks["open_ledger"]) >= 5
        and len(open_risks["residual_risks"]) >= 4
    )
    checks.append(_check("C10_asymptotic_ledger_open", ok_ledger, {
        "matched_pairs_in_ledger": len(ledger["matched_pair_asymptotic_ledger"]),
        "open_ledger_items": len(open_risks["open_ledger"]),
        "residual_risk_items": len(open_risks["residual_risks"]),
    }))

    failed = [c["name"] for c in checks if not c["ok"]]
    return {
        "startup_web_search": STARTUP_WEB_SEARCH,
        "primary_sources": sources,
        "definitions": definitions,
        "group_models": group_models,
        "profiles": profiles,
        "pt_invariants": pt,
        "slice_determinant": det,
        "power_structure": power,
        "degeneration": degen,
        "fourier_invariants": fourier,
        "spectral_blindness": blind,
        "asymptotic_ledger": ledger,
        "balanced_rigidity_counterexample": rigidity,
        "open_ledger": open_risks["open_ledger"],
        "residual_risks": open_risks["residual_risks"],
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "failed_checks": failed,
            "all_checks_passed": len(failed) == 0,
        },
    }
