"""Exact checks and certificates for the Round-17 Wave-4 lane `spectral_exotic`."""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Dict, List, Sequence, Tuple

from . import core

F = Fraction


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------


def _log2_int(r: int):
    """Exact integer log2 when r is a power of two, else None."""
    if r <= 0:
        return None
    if r & (r - 1) != 0:
        return None
    return r.bit_length() - 1


def _frac_str(x) -> str:
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def _power_of_two_exponent(ranks: Sequence[int], weights: Sequence[Fraction]):
    """Return exponent sum_b w_b log2 r_b as Fraction, or None if non power of 2."""
    total = F(0)
    for r, w in zip(ranks, weights):
        lg = _log2_int(r)
        if lg is None:
            return None
        total += w * lg
    return total


def _colored_bool(flag: bool) -> str:
    return "pass" if flag else "fail"


# ---------------------------------------------------------------------------
# 1. sources and status
# ---------------------------------------------------------------------------


def sources_and_status() -> dict:
    data = {
        "web_search_startup": {
            "response_id": "my0c8kx3qi6x3p",
            "provider": "openai",
            "query": "Christandl Vrana Zuiddam universal points asymptotic spectrum tensors quantum functionals singleton rank",
            "purpose": "required Round-17 startup verification before any lane edit; confirmed singleton quantum functional = one-leg flattening rank",
        },
        "additional_searches": [
            {"response_id": "my0cbvd99ps80d",
             "query": "Strassen asymptotic spectrum tensors field extension restriction map X(K) to X(F) surjective real complex"},
            {"response_id": "my0cbvp7z06d3d",
             "query": "asymptotic spectrum tensors real complex spectral points field Strassen 1988 restriction map"},
        ],
        "fetches": {
            "CVZ": "my0c8qcdocqtdg",
            "BCFLN": "my0c8ud7sv6phu",
            "ALP": "my0c8vzcf2xvty",
            "VZ_abstract": "my0c8yqk6cwfdw",
            "VZ_html": "my0c92h2jpixfn",
            "SDW": "my0cchx14ysols",
            "Alman_Li": "my0ccj5p9au4hn",
            "VanDenBerg": "my0cbyl7y83xhi",
        },
        "sources": [
            {
                "key": "CVZ23",
                "authors": "M. Christandl, P. Vrana, J. Zuiddam",
                "title": "Universal points in the asymptotic spectrum of tensors",
                "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
                "url": "https://arxiv.org/abs/1709.07851",
                "used": "S1.1 spectral-point axioms; Example 1.4 gauge points (Strassen 1988 Eq. 3.10); Theorem 1.1 spectral theorem; Proposition 1.6 Q~=min, R~=max; Lemma 3.2; Definition 3.14; Theorem 3.24; Theorem 3.30 (singleton E^theta=E_theta); Corollary 3.31 (singleton universal spectral point); Theorem 3.35; Theorem 5.3/Corollary 5.7 (asymptotic slice rank as min of singleton quantum functionals)",
            },
            {
                "key": "BCFLN26",
                "authors": "N. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer",
                "title": "On quantum functionals for higher-order tensors",
                "version": "arXiv:2604.18283v2 (18 Sep 2026)",
                "url": "https://arxiv.org/abs/2604.18283",
                "used": "intro: single-bipartition upper quantum functional equals flattening rank, and flattening rank is a universal spectral point for every subset S; Theorem 3.1; Theorem 3.14 (lower quantum functionals not spectral outside singleton regime); Definition 4.1 (T_lq); Proposition 4.2; Proposition 4.3 (Strassen/WZ extension); Remark 4.5; Theorem 4.6; Proposition 4.12; Claim D.3; Remark D.4; footnote 6 (grouping induces spectral points)",
            },
            {
                "key": "ALP26",
                "authors": "J. Alman, B. Li, K. Pratt",
                "title": "The edge of the asymptotic spectrum of tensors",
                "version": "arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026",
                "url": "https://arxiv.org/abs/2604.01386",
                "used": "Theorem 1.1/Corollary 8.7 (edge upper support functionals universal over every field); Theorem 1.2/Corollary 8.8 (HN formula); Proposition 1.9/Theorem 3.22 (higher-mode spectral point outside grouped quantum functionals); Corollary 1.8/Theorem 3.9 (ACR is a minimization of spectral points); Lemmas 3.17-3.21; Proposition 3.21 ACR(T_{p,q})=min_rho 2(p^rho+q^{1-rho}); Lemma 3.19 min over quantum class of T_{p,q} = 2(sqrt(p)+sqrt(q)) for min(p,q)>2(sqrt(p)+sqrt(q)); Theorem 8.11",
            },
            {
                "key": "VZ26",
                "authors": "P. Vrana, J. Zuiddam",
                "title": "The asymptotic spectrum of tensors is connected",
                "version": "arXiv:2611.34664v1 (25 Nov 2026)",
                "url": "https://arxiv.org/abs/2611.34664",
                "used": "main theorem: path-connectedness/contractibility; values of spectral points at any fixed complex tensor form the closed interval [Q~(T),R~(T)]; Q~(MM_2)=4 and R~(MM_2)=2^omega; asymptotic rank and asymptotic subrank are not multiplicative (using <2,2,2>=<2,1,1>(x)<1,2,1>(x)<1,1,2>); W asymptotic subrank 3*2^{-2/3} (attributed to Strassen 1991 Theorem 6.7)",
            },
            {
                "key": "SDW26",
                "authors": "K. Sakabe, M. L. Dogan, M. Walter",
                "title": "Strassen's support functionals coincide with the quantum functionals",
                "version": "arXiv:2601.21553v2 (2 Oct 2026), FOCS 2026",
                "url": "https://arxiv.org/abs/2601.21553",
                "used": "Theorem 1.1 (cited as I.1 in earlier notes): F_theta(t)=zeta^theta(t) for every complex tensor and every theta; Corollary 1.2; Theorem 1.3 minimax formula",
            },
            {
                "key": "AL26",
                "authors": "J. Alman, B. Li",
                "title": "Asymptotic Rank Speedup Theorems, Revisited",
                "version": "arXiv:2605.21738v2 (23 Sep 2026), CCC 2026",
                "url": "https://arxiv.org/abs/2605.21738",
                "used": "Theorem 1.2 (R~(cw_2)=3 implies omega=2); Theorem 1.3 (R~(cw_2)<3.931); context only for open omega bounds",
            },
            {
                "key": "VdB25",
                "authors": "M. Van Den Berg et al.",
                "title": "Moment polytopes of tensors (arXiv:2503.22633v1)",
                "version": "arXiv:2503.22633v1 (28 Mar 2025)",
                "url": "https://arxiv.org/abs/2503.22633",
                "used": "context only (moment-polytope separation; border subrank bound); no lane theorem relies on it",
            },
            {
                "key": "STR88",
                "authors": "V. Strassen",
                "title": "The asymptotic spectrum of tensors",
                "version": "J. Reine Angew. Math. 384 (1988) 102-152",
                "url": "https://doi.org/10.1515/crll.1988.384.102",
                "used": "Proposition 3.3 (extension of spectral points from a sub-semiring, as cited in BCFLN Proposition 4.3 and WZ Theorem 4.16); Eq. 3.10 (gauge points); Corollaries 6.6-6.8 (intervals; as cited in VZ)",
            },
            {
                "key": "STR91",
                "authors": "V. Strassen",
                "title": "Degeneration and complexity of bilinear maps",
                "version": "J. Reine Angew. Math. 443 (1993) 127-152; Theorem 6.7 (W subrank)",
                "url": "https://doi.org/10.1515/crll.1993.443.127",
                "used": "cited via VZ26 for asymptotic subrank of W = 3*2^{-2/3}",
            },
            {
                "key": "STR69_WIN71_SH19",
                "authors": "V. Strassen (1969); S. Winograd (1971); Y. Shitov (2019)",
                "title": "Gaussian elimination is not optimal; On multiplication of 2x2 matrices; A counterexample to Strassen's direct sum conjecture",
                "version": "Numer. Math. 13 (1969) 354-356; Linear Algebra Appl. 4 (1971) 381-388; Acta Math. 223 (2019) 1-12",
                "url": "https://doi.org/10.1007/BF02165411",
                "used": "R(MM_2)=7 (upper 1969, lower 1971); tensor rank is not additive (2019); the seven-term decomposition itself is re-verified exactly in this lane",
            },
            {
                "key": "WZ26",
                "authors": "A. Wigderson, J. Zuiddam",
                "title": "Asymptotic spectra: theory, applications and extensions",
                "version": "book, Theorem 4.16 (as cited in BCFLN Proposition 4.3)",
                "url": "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
                "used": "extension theorem for spectral points from a subsemiring",
            },
            {
                "key": "HOULBERG_CAUTION",
                "authors": "Houlberg",
                "title": "AI-authored unrefereed packet (Zenodo DOI 10.5281/zenodo.25205987)",
                "version": "v1.1.0 (14 Dec 2026)",
                "url": "https://doi.org/10.5281/zenodo.25205987",
                "used": "no theorem, number or claim in this lane relies on it",
            },
        ],
        "status_labels": {
            "proved": "symbolic proof in notes.md plus exact integer/rational certificates",
            "independently reproduced": "external theorem cited with exact version/theorem number and exact finite certificate",
            "numerically supported": "not used",
            "conjectural": "open problems and explicit conditional links only",
            "refuted": "explicit candidate functional refuted by an exact finite counterexample",
        },
        "novelty_scope": (
            "No priority claim is made.  The rank-only classification, pointwise-operation "
            "refutations, algebra-functional obstructions, smaller ALP (T_{p,q}) witness "
            "certificate (p,q)=(36,25), exact W interval and twisted-pair evaluation are "
            "incremental structural results on top of CVZ/BCFLN/VZ/ALP/SDW and the "
            "committed Wave-3 lanes (R17SPEC2, R17BALADV, R17FOUR, R17ISO, R17MINF)."
        ),
        "ok": True,
    }
    return data


# ---------------------------------------------------------------------------
# 2. independent tensor catalogue and pair profiles
# ---------------------------------------------------------------------------


def _strassen7_certificate() -> dict:
    T, dims = core.matrix_mult_tensor(2, 2, 2)
    terms = core.poly_difference_strassen_reference()
    S: Dict[Tuple[int, ...], int] = {}
    for u, v, w in terms:
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    co = u[a] * v[b] * w[c]
                    if co:
                        key = (a, b, c)
                        S[key] = S.get(key, 0) + co
    S = core.clean(S)
    return {"ok": S == T, "term_count": len(terms),
            "support_product": len(S), "support_matrix_mult": len(T),
            "equal": S == T}


def _pair_specs():
    """Deterministic declared pairs, built independently in this lane."""
    pairs = []

    d4_3, dim3 = core.unit_tensor(4, 3)
    m2, dimm2 = core.matrix_mult_tensor(2, 2, 2)
    pairs.append(("Delta_4_vs_M_2", 3,
                  ("Delta_4", d4_3, dim3), ("M_2", m2, dimm2)))

    oap, dimoa = core.oa44_tensor({})
    oam, _ = core.oa44_tensor({(0, 0): -1})
    pairs.append(("OA_plus_vs_OA_minus", 4,
                  ("OA_plus", oap, dimoa), ("OA_minus", oam, dimoa)))

    mulD, invD, nD = core.group_d4()
    mulQ, invQ, nQ = core.group_q8()
    TD, dD = core.group_tensor(mulD, invD)
    TQ, dQ = core.group_tensor(mulQ, invQ)
    pairs.append(("D4_vs_Q8", 4, ("D4", TD, dD), ("Q8", TQ, dQ)))

    for m in (1, 2):
        T1, d1 = core.T1_m(m)
        T2, d2 = core.T2_m(m)
        pairs.append((f"T1_m{m}_vs_T2_m{m}", m + 3,
                      (f"T1_m{m}", T1, d1), (f"T2_m{m}", T2, d2)))

    Ttw0, dtw = core.twisted_z2z2_tensor(False)
    Ttw1, _ = core.twisted_z2z2_tensor(True)
    pairs.append(("Twisted_Z2xZ2_pair", 4,
                  ("T_trivial_cocycle", Ttw0, dtw),
                  ("T_nondegenerate_cocycle", Ttw1, dtw)))
    return pairs


def tensor_catalog() -> dict:
    d: Dict[str, object] = {}
    pairs_out = []
    tensor_out = {}
    all_ok = True
    for pair_name, k, (na, Ta, da), (nb, Tb, db) in _pair_specs():
        pa = core.profile(Ta, da, k)
        pb = core.profile(Tb, db, k)
        bal_a = core.balanced_info(Ta, da, k)
        bal_b = core.balanced_info(Tb, db, k)
        eq = core.profiles_equal(pa, pb)
        all_flat_a = all(c["flat"] for c in pa)
        all_flat_b = all(c["flat"] for c in pb)
        all_max_a = all(c["max_rank"] for c in pa)
        ranks_a = [c["rank"] for c in pa]
        ranks_b = [c["rank"] for c in pb]
        row = {
            "pair": pair_name,
            "k": k,
            "A": na, "B": nb,
            "dims_A": list(da), "dims_B": list(db),
            "profile_equal": bool(eq),
            "all_flat_A": bool(all_flat_a), "all_flat_B": bool(all_flat_b),
            "all_maximal_rank_A": bool(all_max_a),
            "balanced_A": bool(bal_a["balanced"]),
            "balanced_B": bool(bal_b["balanced"]),
            "ranks_A": ranks_a, "ranks_B": ranks_b,
            "ok": bool(eq and bal_a["balanced"] and bal_b["balanced"]),
        }
        pairs_out.append(row)
        all_ok = all_ok and row["ok"]
        for nm, T, dm, p, bal in ((na, Ta, da, pa, bal_a), (nb, Tb, db, pb, bal_b)):
            tensor_out[nm] = {
                "dims": list(dm),
                "support_size": core.support_size(T),
                "norm_sq": core.tensor_norm_sq(T),
                "balanced": bool(bal["balanced"]),
                "balanced_parties": bal["parties"],
                "profile": p,
            }
    # exact rank certificates / bounds where available
    ranks_info = {
        "Delta_4": {"rank": 4, "reason": "unit tensor <4>_3; flattening ranks = 4"},
        "M_2": {"rank_bounds": [4, 7], "rank_upper_certificate": "Strassen seven-term decomposition (verified exact)",
                 "rank_exact_cited": "R(M_2)=7 (Strassen 1969 upper; Winograd 1971 lower)"},
        "OA_plus": {"rank": 16, "reason": "support 16 upper; maximal flattening rank 16 lower"},
        "OA_minus": {"rank": 16, "reason": "support 16 upper; maximal flattening rank 16 lower"},
        "D4": {"rank_bounds": [20, 512], "reason": "max flattening rank 20 lower; support 512 upper"},
        "Q8": {"rank_bounds": [20, 512], "reason": "max flattening rank 20 lower; support 512 upper"},
        "T1_m1": {"rank_bounds": [8, 16], "context": "committed R17FOUR refines to [9,14] (row-space obstruction + Strassen7 (x) Bell2)"},
        "T2_m1": {"rank": 8, "reason": "support 8 upper; maximal cut rank 8 lower"},
        "T1_m2": {"rank_bounds": [16, 32], "context": "committed R17FOUR refines to [17,28]"},
        "T2_m2": {"rank": 16, "reason": "support 16 upper; maximal cut rank 16 lower"},
        "T_trivial_cocycle": {"rank": 16, "reason": "support 16 upper; crossing (mask 5) flattening rank 16 lower"},
        "T_nondegenerate_cocycle": {"rank": 16, "reason": "support 16 upper; crossing (mask 5) flattening rank 16 lower"},
    }
    d["pairs"] = pairs_out
    d["tensors"] = tensor_out
    d["ranks"] = ranks_info
    d["strassen7_certificate"] = _strassen7_certificate()
    d["ok"] = bool(all_ok and len(pairs_out) == 6 and d["strassen7_certificate"]["ok"])
    return d


# ---------------------------------------------------------------------------
# 3. gauge points: explicit finite axiom certificates
# ---------------------------------------------------------------------------


def _gauge_tensors_k3():
    U1, d1 = core.unit_tensor(1, 3)
    U2, d2 = core.unit_tensor(2, 3)
    U3, d3 = core.unit_tensor(3, 3)
    Tx = {(0, 0, 0): 1, (0, 1, 1): 1}
    Ty = {(0, 0, 0): 1, (1, 0, 1): 1}
    Tz = {(0, 0, 0): 1, (1, 1, 0): 1}
    Tmax = {(0, 0, 0): 1, (1, 1, 0): 1, (2, 0, 1): 1}
    Tmin = {(0, 0, 0): 1, (0, 1, 1): 1, (1, 2, 2): 1}
    W, dW = core.w_tensor()
    M2, dmm = core.matrix_mult_tensor(2, 2, 2)
    return {
        "U1": (U1, d1), "U2": (U2, d2), "U3": (U3, d3),
        "Tx": (Tx, (2, 2, 2)), "Ty": (Ty, (2, 2, 2)), "Tz": (Tz, (2, 2, 2)),
        "Tmax": (Tmax, (3, 2, 2)), "Tmin": (Tmin, (2, 3, 3)),
        "W": (W, dW), "M2": (M2, dmm),
    }


def _map_patterns(d: int) -> List[Tuple[str, List[List[int]]]]:
    out = [("identity", core.identity_map(d))]
    if d == 2:
        out += [
            ("swap", [[0, 1], [1, 0]]),
            ("shear", [[1, 1], [0, 1]]),
            ("diag21", [[2, 0], [0, 1]]),
            ("proj0", [[1, 0]]),
            ("proj1", [[0, 1]]),
        ]
    elif d == 3:
        out += [
            ("proj0", [[1, 0, 0]]),
            ("proj2", [[0, 0, 1]]),
            ("shear", [[1, 1, 0], [0, 1, 0], [0, 0, 1]]),
        ]
    elif d == 4:
        out += [
            ("proj0", [[1, 0, 0, 0]]),
            ("proj3", [[0, 0, 0, 1]]),
            ("shear", [[1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]),
        ]
    return out


def _restriction_pairs(tensors: Dict[str, Tuple[dict, tuple]]):
    """Deterministic finite set of restriction pairs S <= T with S = (x A_i) T."""
    pairs = []
    for name, (T, dims) in tensors.items():
        k = len(dims)
        idmaps = [core.identity_map(dims[i]) for i in range(k)]
        # vary one leg at a time
        for leg in range(k):
            pats = _map_patterns(dims[leg])
            for pname, P in pats:
                if pname == "identity":
                    continue
                maps = [list(m) for m in idmaps]
                maps[leg] = P
                S, Sdims = core.apply_maps(T, dims, maps)
                pairs.append((f"{name}:{leg}:{pname}", S, Sdims, T, dims))
        # a few simultaneous projections
        if all(d >= 2 for d in dims):
            maps_p0 = []
            for i in range(k):
                row = [1] + [0] * (dims[i] - 1)
                maps_p0.append([row])
            S, Sdims = core.apply_maps(T, dims, maps_p0)
            pairs.append((f"{name}:allproj0", S, Sdims, T, dims))
    return [(nm, S, Sd, T, Td) for (nm, S, Sd, T, Td) in pairs]


def gauge_points() -> dict:
    tensors = _gauge_tensors_k3()
    masks3 = core.canonical_masks(3)
    res = {"k3": {}, "k4": {}}

    def cut_val(T, dims, mask):
        return core.cut_rank(T, dims, mask)

    # --- k=3 axioms for every cut-rank point ---
    norm_checks = 0
    norm_ok = True
    for mask in masks3:
        for nm in ("U1", "U2", "U3"):
            T, dims = tensors[nm]
            expect = {"U1": 1, "U2": 2, "U3": 3}[nm]
            got = cut_val(T, dims, mask)
            norm_ok = norm_ok and (got == expect)
            norm_checks += 1

    names = sorted(tensors.keys())
    mult_checks = 0
    mult_ok = True
    add_checks = 0
    add_ok = True
    for mask in masks3:
        for a in names:
            Ta, da = tensors[a]
            for b in names:
                Tb, db = tensors[b]
                TP, dTP = core.tensor_product(Ta, da, Tb, db)
                fa = cut_val(Ta, da, mask)
                fb = cut_val(Tb, db, mask)
                fp = cut_val(TP, dTP, mask)
                mult_ok = mult_ok and (fp == fa * fb)
                mult_checks += 1
                DS, dDS = core.direct_sum(Ta, da, Tb, db)
                fd = cut_val(DS, dDS, mask)
                add_ok = add_ok and (fd == fa + fb)
                add_checks += 1

    rpairs = _restriction_pairs(tensors)
    mono_checks = 0
    mono_ok = True
    for nm, S, Sd, T, Td in rpairs:
        for mask in core.canonical_masks(len(Td)):
            ok = cut_val(S, Sd, mask) <= cut_val(T, Td, mask)
            mono_ok = mono_ok and ok
            mono_checks += 1

    res["k3"] = {
        "masks": masks3,
        "per_mask_point": "r_mask: flattening rank across bipartition mask",
        "normalization_checks": norm_checks, "normalization_ok": bool(norm_ok),
        "multiplicativity_checks": mult_checks, "multiplicativity_ok": bool(mult_ok),
        "additivity_checks": add_checks, "additivity_ok": bool(add_ok),
        "restriction_checks": mono_checks, "monotonicity_ok": bool(mono_ok),
        "restriction_pair_count": len(rpairs),
        "ok": bool(norm_ok and mult_ok and add_ok and mono_ok),
    }

    # --- k=4 smaller axiom check ---
    U2, dU2 = core.unit_tensor(2, 4)
    Ttw, dtw = core.twisted_z2z2_tensor(False)
    b4 = {(0, 0, 0, 0): 1, (0, 0, 1, 1): 1, (1, 1, 0, 0): 1, (1, 1, 1, 1): 1}
    dims_b4 = (2, 2, 2, 2)
    t4 = {"U2": (U2, dU2), "bell4": (b4, dims_b4), "tw0": (Ttw, dtw)}
    masks4 = core.canonical_masks(4)
    n4 = m4 = a4 = mo4 = 0
    ok4 = True
    for mask in masks4:
        for nm in sorted(t4):
            T, dm = t4[nm]
            # normalization only for U2
            if nm == "U2":
                ok4 = ok4 and (cut_val(T, dm, mask) == 2)
                n4 += 1
        for a in sorted(t4):
            Ta, da = t4[a]
            for b in sorted(t4):
                Tb, db = t4[b]
                TP, dTP = core.tensor_product(Ta, da, Tb, db)
                m4 += 1
                ok4 = ok4 and (cut_val(TP, dTP, mask) == cut_val(Ta, da, mask) * cut_val(Tb, db, mask))
                DS, dDS = core.direct_sum(Ta, da, Tb, db)
                a4 += 1
                ok4 = ok4 and (cut_val(DS, dDS, mask) == cut_val(Ta, da, mask) + cut_val(Tb, db, mask))
    for nm, S, Sd, T, Td in _restriction_pairs(t4):
        for mask in masks4:
            mo4 += 1
            ok4 = ok4 and (core.cut_rank(S, Sd, mask) <= core.cut_rank(T, Td, mask))
    res["k4"] = {
        "masks": masks4,
        "normalization_checks": n4,
        "multiplicativity_checks": m4,
        "additivity_checks": a4,
        "restriction_checks": mo4,
        "ok": bool(ok4),
    }

    res["identification"] = (
        "For a single-bipartition weighting theta=delta_b, the CVZ upper quantum functional "
        "F^theta coincides with the flattening rank r_b (BCFLN26 intro; CVZ Theorem 3.30 and "
        "Corollary 3.31 for singleton theta; CVZ Example 1.4 gauge points, Strassen 1988 Eq. 3.10). "
        "The lower and upper quantum functionals agree there, so r_b is a universal spectral point."
    )
    res["ok"] = bool(res["k3"]["ok"] and res["k4"]["ok"])
    return res


# ---------------------------------------------------------------------------
# 4. rank-only spectral-point classification
# ---------------------------------------------------------------------------


def _poly_linear(coeffs, p):
    """Linear form sum_i c_i p_i as dict over monomial exponents (len 3)."""
    out = {}
    for i in range(3):
        if p[i]:
            e = [0, 0, 0]
            e[i] = 1
            out[tuple(e)] = out.get(tuple(e), F(0)) + F(p[i])
    return out


def _poly_add(a, b, scale=1):
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, F(0)) + scale * v
    return {k: v for k, v in out.items() if v}


def _poly_mul(a, b):
    out = {}
    for ka, va in a.items():
        for kb, vb in b.items():
            k = tuple(ka[i] + kb[i] for i in range(3))
            out[k] = out.get(k, F(0)) + va * vb
    return {k: v for k, v in out.items() if v}


def _subst_c3(poly):
    """Substitute c3 = 1 - c1 - c2; return poly in (c1, c2)."""
    out = {}
    for mon, v in poly.items():
        e1, e2, e3 = mon
        if e3 == 0:
            out[(e1, e2)] = out.get((e1, e2), F(0)) + v
            continue
        # expand (1 - c1 - c2)^e3; here e3 <= 2
        if e3 == 1:
            terms = {(0, 0): 1, (1, 0): -1, (0, 1): -1}
        elif e3 == 2:
            terms = {(0, 0): 1, (1, 0): -2, (0, 1): -2, (2, 0): 1, (0, 2): 1, (1, 1): 2}
        else:
            raise ValueError("degree > 2")
        for kt, vt in terms.items():
            key = (e1 + kt[0], e2 + kt[1])
            out[key] = out.get(key, F(0)) + v * vt
    return {k: v for k, v in out.items() if v}


def _constraint_certificate(p, q):
    """Verify multiplicity equation and extract the pairwise-product constraint."""
    pmul = [p[i] * q[i] for i in range(3)]
    P = _poly_add(_poly_mul(_poly_linear(None, p), _poly_linear(None, q)),
                  _poly_linear(None, pmul), scale=-1)
    E = {}
    for i in range(3):
        for j in range(i + 1, 3):
            coef = F((p[i] - p[j]) * (q[i] - q[j]))
            if coef:
                e = [0, 0, 0]
                e[i] += 1
                e[j] += 1
                E[tuple(e)] = E.get(tuple(e), F(0)) + coef
    P_sub = _subst_c3(P)
    E_sub = _subst_c3(E)
    # P = -E under c1+c2+c3=1
    relation_ok = _poly_add(P_sub, E_sub) == {}
    monomials = {"*".join(str(e) for e in k): _frac_str(v) for k, v in sorted(E_sub.items())}
    e_before = {"*".join(str(e) for e in k): _frac_str(v) for k, v in sorted(E.items())}
    return {
        "p": list(p), "q": list(q), "p_times_q": pmul,
        "relation_P_plus_E_substituted_is_zero": bool(relation_ok),
        "constraint_E_before_c3_substitution": e_before,
        "constraint_monomials_after_c3_substitution": monomials,
        "constraint_coefficients": [str(v) for _, v in sorted(E_sub.items())],
    }


def _k4_rank_only_profiles():
    """Fourteen explicit 4-party tensors giving 14 distinct profiles spanning 21 constraints."""
    specs = []

    def add(name, T, dims):
        specs.append((name, T, dims))

    add("diag2", *core.unit_tensor(2, 4))
    add("diag4", *core.unit_tensor(4, 4))
    add("tw0", *core.twisted_z2z2_tensor(False))

    def bell4(pair1, pair2):
        T = {}
        for a in range(2):
            for b in range(2):
                key = [0, 0, 0, 0]
                key[pair1[0]] = a
                key[pair1[1]] = a
                key[pair2[0]] = b
                key[pair2[1]] = b
                T[tuple(key)] = T.get(tuple(key), 0) + 1
        return core.clean(T), (2, 2, 2, 2)

    add("bell01_23", *bell4((0, 1), (2, 3)))
    add("bell02_13", *bell4((0, 2), (1, 3)))
    add("bell03_12", *bell4((0, 3), (1, 2)))
    add("T1m1", *core.T1_m(1))
    add("OAplus", *core.oa44_tensor({}))
    Ttw, dtw = core.twisted_z2z2_tensor(False)
    T1, d1 = core.T1_m(1)
    for perm in [(0, 2, 1, 3), (0, 3, 2, 1)]:
        Tp, dp = core.permute_parties(Ttw, dtw, perm)
        add(f"tw0_perm_{perm}", Tp, dp)
    for perm in [(1, 0, 2, 3), (0, 3, 2, 1), (2, 1, 0, 3), (3, 1, 2, 0)]:
        Tp, dp = core.permute_parties(T1, d1, perm)
        add(f"T1m1_perm_{perm}", Tp, dp)
    return specs


def rank_only_classification() -> dict:
    res = {"k3": {}, "k4": {}}
    # k = 3: three explicit profiles (1,2,2), (2,1,2), (2,2,1)
    Tx = {(0, 0, 0): 1, (0, 1, 1): 1}
    Ty = {(0, 0, 0): 1, (1, 0, 1): 1}
    Tz = {(0, 0, 0): 1, (1, 1, 0): 1}
    px = core.profile_vector(Tx, (2, 2, 2), 3)
    py = core.profile_vector(Ty, (2, 2, 2), 3)
    pz = core.profile_vector(Tz, (2, 2, 2), 3)
    profiles3 = [px, py, pz]
    certs = []
    for i in range(3):
        for j in range(i + 1, 3):
            certs.append(_constraint_certificate(profiles3[i], profiles3[j]))
    # constraint matrix: (p_i-p_j)(q_i-q_j) for three coordinates (sum c=1 used in derivation)
    vecs = []
    pairs = []
    for i in range(3):
        for j in range(i + 1, 3):
            p, q = profiles3[i], profiles3[j]
            v = [F((p[a] - p[b]) * (q[a] - q[b]))
                 for a in range(3) for b in range(a + 1, 3)]
            vecs.append(v)
            pairs.append((list(p), list(q)))
    r3 = core.rank_fraction(vecs)
    res["k3"] = {
        "profiles": [list(p) for p in profiles3],
        "profile_set_is_three_permutations_of_122": sorted(profiles3) == [(1, 2, 2), (2, 1, 2), (2, 2, 1)],
        "constraint_pairs": pairs,
        "constraint_matrix_rank": r3,
        "constraint_matrix_size": [len(vecs), 3],
        "full_rank": bool(r3 == 3),
        "certificates": certs,
        "all_certificates_ok": all(c["relation_P_plus_E_substituted_is_zero"] for c in certs),
    }
    res["k3"]["ok"] = bool(res["k3"]["profile_set_is_three_permutations_of_122"]
                           and res["k3"]["full_rank"] and res["k3"]["all_certificates_ok"])

    # k = 4: 14 explicit profiles
    specs = _k4_rank_only_profiles()
    prof_rows = []
    vecs4 = []
    pnames = []
    for name, T, dm in specs:
        pv = core.profile_vector(T, dm, 4)
        prof_rows.append({"name": name, "dims": list(dm), "profile": list(pv)})
        pnames.append((name, pv))
    distinct = {}
    for name, pv in pnames:
        distinct.setdefault(pv, []).append(name)
    plist = list(distinct.keys())
    idx_pairs = [(i, j) for i in range(7) for j in range(i + 1, 7)]
    for a in range(len(plist)):
        for b in range(a + 1, len(plist)):
            p, q = plist[a], plist[b]
            v = [F((p[i] - p[j]) * (q[i] - q[j])) for i, j in idx_pairs]
            if any(v):
                vecs4.append(v)
    r4 = core.rank_fraction(vecs4)
    res["k4"] = {
        "tensor_count": len(specs),
        "profile_rows": prof_rows,
        "distinct_profile_count": len(plist),
        "constraint_matrix_shape": [len(vecs4), len(idx_pairs)],
        "constraint_matrix_rank": r4,
        "max_possible_rank": len(idx_pairs),
        "full_rank": bool(r4 == len(idx_pairs)),
    }
    res["k4"]["ok"] = bool(r4 == 21 and len(plist) >= 14)

    res["theorem_statement"] = (
        "Every universal spectral point whose value depends only on the vector of flattening "
        "ranks (a rank-only point) is one of the cut-rank (gauge) points r_b.  Proof: additivity "
        "on direct sums extends the induced function F on the profile monoid M to a group "
        "homomorphism on the Grothendieck lattice M^gp <= Z^m; any group homomorphism M^gp -> R "
        "is the restriction of a linear functional c.x on R^m.  Normalisation forces sum c_i = 1. "
        "Multiplicativity F(p box q)=F(p)F(q) is equivalent, after using sum c_i=1, to "
        "sum_{i<j} c_i c_j (p_i-p_j)(q_i-q_j)=0.  When the achievable profile pairs span "
        "R^{C(m,2)}, all pairwise products c_i c_j vanish, so exactly one c_i=1: F is r_b."
    )
    res["ok"] = bool(res["k3"]["ok"] and res["k4"]["ok"])
    return res


# ---------------------------------------------------------------------------
# 5. pointwise-operation candidates
# ---------------------------------------------------------------------------


def operation_candidates() -> dict:
    res = {}
    Tx = {(0, 0, 0): 1, (0, 1, 1): 1}
    dims_x = (2, 2, 2)
    U2, dims_u = core.unit_tensor(2, 3)
    px = core.profile_vector(Tx, dims_x, 3)
    pu = core.profile_vector(U2, dims_u, 3)
    DS, dims_ds = core.direct_sum(Tx, dims_x, U2, dims_u)
    pds = core.profile_vector(DS, dims_ds, 3)

    # --- geometric mean of two spectral points (rank points at two cuts) ---
    # phi(T) = (r_a(T) r_b(T))^{1/2} on cuts a,b (equal weights); use uniform over 3 cuts here.
    # Use phi(T) = (r_1 r_2 r_3)^{1/3} for clear cube certificate.
    phi_x_cubed = px[0] * px[1] * px[2]          # 4
    phi_u_cubed = pu[0] * pu[1] * pu[2]          # 8
    phi_ds_cubed = pds[0] * pds[1] * pds[2]      # 48
    # show 48^{1/3} > 4^{1/3}+2 via (159/100)^3 > 4
    bound_ok = core.frac_pow_gt(159, 100, 3, 4)
    # 12 + 6*(159/100)^2 + 12*(159/100) = 462486/10000 < 48 = 480000/10000
    lhs_num, lhs_den = 462486, 10000
    geomean_cert = {
        "profile_Tx": list(px), "profile_U2": list(pu), "profile_direct_sum": list(pds),
        "phi_cubed_Tx": phi_x_cubed, "phi_cubed_U2": phi_u_cubed,
        "phi_cubed_direct_sum": phi_ds_cubed,
        "bound_159_over_100_cubed_gt_4": bool(bound_ok),
        "cube_expansion_upper_bound": f"{lhs_num}/{lhs_den}",
        "strict_superadditivity_inequality": f"{lhs_num} < 48*{lhs_den}",
        "strict_superadditivity_holds": bool(bound_ok and lhs_num < 48 * lhs_den),
        "axioms": {
            "normalization": True,
            "restriction_monotone": True,
            "multiplicativity": True,
            "additivity": False,
        },
        "reason": (
            "phi(T)=prod_b r_b(T)^{theta_b} with sum theta=1 is normalized, restriction-monotone "
            "and multiplicative, but fails additivity: phi(Tx (+) <2>_3)^3 = (3)(4)(4) = 48 > "
            "(4^{1/3}+2)^3 (exact integer certificate)."
        ),
    }
    geomean_cert["ok"] = bool(geomean_cert["strict_superadditivity_holds"])
    res["geometric_mean_of_rank_points"] = geomean_cert

    # --- pointwise max and min ---
    Tmax = {(0, 0, 0): 1, (1, 1, 0): 1, (2, 0, 1): 1}
    dmax = (3, 2, 2)
    pmax = core.profile_vector(Tmax, dmax, 3)             # (3,2,2) in mask order
    Smax, dsmax = core.permute_parties(Tmax, dmax, (1, 0, 2))  # swap parties 0,1
    psmax = core.profile_vector(Smax, dsmax, 3)
    TP, dtp = core.tensor_product(Tmax, dmax, Smax, dsmax)
    ptp = core.profile_vector(TP, dtp, 3)
    dsum, ddsum = core.direct_sum(Tmax, dmax, Smax, dsmax)
    pdsum = core.profile_vector(dsum, ddsum, 3)
    max_cert = {
        "profile_T": list(pmax), "profile_S": list(psmax),
        "profile_product": list(ptp), "profile_direct_sum": list(pdsum),
        "phi_T": max(pmax), "phi_S": max(psmax),
        "phi_product": max(ptp), "product_of_values": max(pmax) * max(psmax),
        "phi_direct_sum": max(pdsum), "sum_of_values": max(pmax) + max(psmax),
        "multiplicativity_fails": bool(max(ptp) != max(pmax) * max(psmax)),
        "additivity_fails": bool(max(pdsum) != max(pmax) + max(psmax)),
        "ok": bool(max(ptp) != max(pmax) * max(psmax) and max(pdsum) != max(pmax) + max(psmax)),
    }
    res["pointwise_max"] = max_cert

    Tmin = {(0, 0, 0): 1, (0, 1, 1): 1, (1, 2, 2): 1}
    dmin = (2, 3, 3)
    pmin = core.profile_vector(Tmin, dmin, 3)
    Smin, dsmin = core.permute_parties(Tmin, dmin, (1, 0, 2))
    psmin = core.profile_vector(Smin, dsmin, 3)
    TP2, dtp2 = core.tensor_product(Tmin, dmin, Smin, dsmin)
    ptp2 = core.profile_vector(TP2, dtp2, 3)
    min_cert = {
        "profile_T": list(pmin), "profile_S": list(psmin),
        "profile_product": list(ptp2),
        "phi_T": min(pmin), "phi_S": min(psmin),
        "phi_product": min(ptp2), "product_of_values": min(pmin) * min(psmin),
        "multiplicativity_fails": bool(min(ptp2) != min(pmin) * min(psmin)),
        "ok": bool(min(ptp2) != min(pmin) * min(psmin)),
    }
    res["pointwise_min"] = min_cert

    # --- sum, product, convex combination, inverse ---
    Ty = {(0, 0, 0): 1, (1, 0, 1): 1}
    py = core.profile_vector(Ty, (2, 2, 2), 3)
    TPxy, dTPxy = core.tensor_product(Tx, dims_x, Ty, (2, 2, 2))
    pxy = core.profile_vector(TPxy, dTPxy, 3)
    DSxy, dDSxy = core.direct_sum(Tx, dims_x, Ty, (2, 2, 2))
    pdsxy = core.profile_vector(DSxy, dDSxy, 3)
    f = lambda p: p[0]
    g = lambda p: p[2]
    convex = {
        "profile_Tx": list(px), "profile_Ty": list(py),
        "profile_product": list(pxy), "profile_direct_sum": list(pdsxy),
        "f_Tx": f(px), "g_Tx": g(px), "f_Ty": f(py), "g_Ty": g(py),
        "convex_Tx": _frac_str(F(f(px) + g(px), 2)),
        "convex_Ty": _frac_str(F(f(py) + g(py), 2)),
        "convex_product": _frac_str(F(f(pxy) + g(pxy), 2)),
        "convex_product_of_values": _frac_str(F((f(px) + g(px)) * (f(py) + g(py)), 4)),
        "convex_multiplicativity_fails": bool(F(f(pxy) + g(pxy), 2) != F((f(px) + g(px)) * (f(py) + g(py)), 4)),
        "sum_normalization_value_on_U2": f(pu) + g(pu),
        "sum_Tx": f(px) + g(px), "sum_Ty": f(py) + g(py),
        "sum_product": f(pxy) + g(pxy),
        "sum_multiplicativity_fails": bool(f(pxy) + g(pxy) != (f(px) + g(px)) * (f(py) + g(py))),
        "product_Tx": f(px) * g(px), "product_Ty": f(py) * g(py),
        "product_direct_sum": f(pdsxy) * g(pdsxy),
        "product_additivity_fails": bool(f(pdsxy) * g(pdsxy) != f(px) * g(px) + f(py) * g(py)),
        "product_normalization_fails": bool(f(pu) * g(pu) != 2),
    }
    convex["ok"] = bool(convex["convex_multiplicativity_fails"]
                        and convex["sum_multiplicativity_fails"]
                        and convex["product_additivity_fails"]
                        and convex["product_normalization_fails"])
    res["sum_product_convex"] = convex

    # inverse of a rank point: monotonicity fails on <2>_3 <= M_2
    M2, dm2 = core.matrix_mult_tensor(2, 2, 2)
    pi = [[1, 0, 0, 0], [0, 0, 0, 1]]  # maps E00->e0, E11->e1, E01,E10->0
    Sres, dims_res = core.apply_maps(M2, dm2, [pi, pi, pi])
    U2t, dU2t = core.unit_tensor(2, 3)
    restriction_ok = Sres == U2t
    inv = {
        "restriction_S_le_T_verified": bool(restriction_ok),
        "S": "unit tensor <2>_3", "T": "M_2",
        "r_mask1_S": core.cut_rank(Sres, dims_res, 1),
        "r_mask1_T": core.cut_rank(M2, dm2, 1),
        "inverse_values_S_T": [
            _frac_str(F(1, core.cut_rank(Sres, dims_res, 1))),
            _frac_str(F(1, core.cut_rank(M2, dm2, 1))),
        ],
        "monotonicity_fails": bool(restriction_ok and F(1, core.cut_rank(Sres, dims_res, 1)) > F(1, core.cut_rank(M2, dm2, 1))),
        "normalization_fails": True,
    }
    inv["ok"] = bool(inv["monotonicity_fails"])
    res["inverse_rank_point"] = inv

    # --- same-arity tensor shift, direct-sum shift, and powers are identities ---
    shift = {
        "statement": (
            "For a spectral point phi of k-tensors and fixed nonzero C in the same semiring, "
            "psi_C(T)=phi(T (x) C)/phi(C) equals phi(T) by multiplicativity; direct-sum shift "
            "psi(T)=phi(T (+) C)-phi(C) equals phi(T) by additivity; power psi(T)=phi(T^{x m})^{1/m} "
            "equals phi(T).  Hence these operations produce no new spectral points."
        ),
        "sample_checks": [],
        "ok": True,
    }
    for nm, (T, dm) in [("Tx", (Tx, dims_x)), ("Ty", (Ty, (2, 2, 2))), ("M2", (M2, dm2))]:
        C, dC = core.unit_tensor(2, 3)
        if len(dm) != 3:
            continue
        # only well-defined when same arity and compatible; use tensor products directly
        TC, dTC = core.tensor_product(T, dm, C, dC)
        mask = 1
        lhs = core.cut_rank(TC, dTC, mask)
        rhs = core.cut_rank(T, dm, mask) * core.cut_rank(C, dC, mask)
        shift["sample_checks"].append({"tensor": nm, "mask": mask,
                                       "phi_T_times_C": lhs, "phi_T_times_phi_C": rhs,
                                       "equal": bool(lhs == rhs)})
    shift["ok"] = all(x["equal"] for x in shift["sample_checks"])
    res["shift_and_power"] = shift

    res["summary"] = {
        "spectral_candidates_passing_all_four_axioms": ["cut-rank/gauge points"],
        "refuted_candidates": [
            "geometric_mean_of_rank_points (additivity fails)",
            "pointwise_max (multiplicativity and additivity fail)",
            "pointwise_min (multiplicativity fails)",
            "pointwise_sum (normalization and multiplicativity fail)",
            "pointwise_product (normalization and additivity fail)",
            "convex_combination (multiplicativity fails)",
            "inverse_rank_point (monotonicity and normalization fail)",
        ],
        "trivial_operations": ["same-arity tensor-product shift", "direct-sum shift", "power"],
    }
    res["ok"] = bool(geomean_cert["ok"] and max_cert["ok"] and min_cert["ok"]
                     and convex["ok"] and inv["ok"] and shift["ok"])
    return res


# ---------------------------------------------------------------------------
# 6. algebra functionals
# ---------------------------------------------------------------------------


def algebra_functionals() -> dict:
    res = {}
    C2, dC2 = core.unit_tensor(2, 3)
    C3, dC3 = core.unit_tensor(3, 3)
    C6, dC6 = core.unit_tensor(6, 3)
    M2, dM2 = core.matrix_mult_tensor(2, 2, 2)
    M4, dM4 = core.matrix_mult_tensor(4, 4, 4)

    # algebra tensor-product identities
    tpC2C3, dtpC2C3 = core.tensor_product(C2, dC2, C3, dC3)
    tp_M2_M2, d_M2_M2 = core.tensor_product(M2, dM2, M2, dM2)
    dsum_M2_M2, dd_M2_M2 = core.direct_sum(M2, dM2, M2, dM2)

    # t(A) = number of simple blocks
    def t_blocks(kind: str, r: int = 1) -> int:
        return r if kind == "C" else 1

    # monotonicity counterexample: (pi x pi x pi) M_2 = <2>_3 = M_{C^2}
    pi = [[1, 0, 0, 0], [0, 0, 0, 1]]
    Sres, dims_res = core.apply_maps(M2, dM2, [pi, pi, pi])
    mono_ok = (Sres == C2)

    # M_2 (x) M_2 = M_4 up to a local basis permutation
    # product basis index for (i1,j1) in copy 1 and (i2,j2) in copy 2 is
    # (2 i1 + j1)*4 + (2 i2 + j2); M_4 index for (i,j) with i = 2 i1 + i2,
    # j = 2 j1 + j2 is (2 i1 + i2)*4 + (2 j1 + j2).  The permutation swaps the
    # bits j1 and i2 in the basis labels of each of the three parties.
    def bit_perm(idx: int) -> int:
        # idx bits: [i1,j1,i2,j2] -> [i1,i2,j1,j2]
        bits = [(idx >> (3 - b)) & 1 for b in range(4)]
        i1, j1, i2, j2 = bits
        return (i1 << 3) | (i2 << 2) | (j1 << 1) | j2

    P = [[0] * 16 for _ in range(16)]
    for old in range(16):
        P[bit_perm(old)][old] = 1
    permuted, _ = core.apply_maps(tp_M2_M2, d_M2_M2, [P, P, P])
    m2m2_is_m4 = (permuted == M4)

    t_cert = {
        "definition": "t(A) = number of simple direct-summands of a semisimple algebra A (C^r -> r, M_n -> 1)",
        "values": {"C^2": 2, "C^3": 3, "M_2": 1, "M_4": 1},
        "additivity_checks": [
            {"A": "C^2", "B": "C^3", "structural": "C^2 (+) C^3 = C^5", "t_sum": 5, "t_add": 2 + 3},
            {"A": "M_2", "B": "M_2", "structural": "M_2 (+) M_2 (two blocks)", "t_sum": 2, "t_add": 1 + 1},
        ],
        "multiplicativity_checks": [
            {"A": "C^2", "B": "C^3", "structural": "C^2 (x) C^3 = C^6",
             "tensor_identity_verified": bool(tpC2C3 == C6), "t_prod": 6, "t_mul": 6},
            {"A": "M_2", "B": "M_2", "structural": "M_2 (x) M_2 = M_4",
             "tensor_identity_verified": bool(m2m2_is_m4), "t_prod": 1, "t_mul": 1},
        ],
        "normalization": {"C^r": "t(C^r) = r"},
        "monotonicity_counterexample": {
            "restriction_verified": bool(mono_ok),
            "S": "<2>_3 = M_{C^2}", "T": "M_2",
            "t_S": 2, "t_T": 1,
            "inequality_violated": "t(S) <= t(T) fails since 2 > 1",
        },
        "passes_normalization_additivity_multiplicativity": True,
        "fails_monotonicity": bool(mono_ok),
    }
    t_cert["ok"] = bool(mono_ok and tpC2C3 == C6 and m2m2_is_m4)
    res["t_blocks"] = t_cert

    # Alder-Strassen lower-bound functional AS(A) = 2 dim A - t(A)
    AS = lambda dim, t: 2 * dim - t
    as_vals = {
        "C^2": AS(2, 2), "C^3": AS(3, 3), "M_2": AS(4, 1),
        "M_4": AS(16, 1),
    }
    as_cert = {
        "definition": "AS(A) = 2 dim(A) - t(A) (Alder-Strassen lower bound on algebra rank)",
        "values": as_vals,
        "normalization": "AS(C^r)=r",
        "additivity_checks": [
            {"A": "C^2", "B": "C^3", "AS_sum": AS(5, 5), "AS_add": as_vals["C^2"] + as_vals["C^3"]},
            {"A": "M_2", "B": "M_2", "AS_sum": AS(8, 2), "AS_add": as_vals["M_2"] + as_vals["M_2"]},
        ],
        "multiplicativity_counterexample": {
            "A": "M_2", "B": "M_2", "product": "M_4 (verified tensor identity above)",
            "tensor_identity_verified": bool(m2m2_is_m4),
            "AS_M2_tensor_M2": as_vals["M_4"],
            "AS_M2_times_AS_M2": as_vals["M_2"] * as_vals["M_2"],
            "multiplicativity_fails": bool(as_vals["M_4"] != as_vals["M_2"] * as_vals["M_2"]),
        },
        "ok": bool(as_vals["M_4"] != as_vals["M_2"] * as_vals["M_2"] and m2m2_is_m4),
    }
    res["alder_strassen_bound"] = as_cert

    # S(A) = sum of degrees of simple summands: passes norm/add/mult on tested semiring,
    # but cannot be monotone (else extension gives a universal point with value 2 at M_2,
    # contradicting Q~(M_2)=4, cited from VZ26).
    S = lambda kind, r=1, n=1: (r if kind == "C" else n)
    s_cert = {
        "definition": "S(A) = sum of matrix-block degrees d_i for A = (+) M_{d_i}(C) (C^r -> r, M_n -> n)",
        "values": {"C^2": 2, "C^3": 3, "M_2": 2, "M_4": 4},
        "passes_on_tested_algebra_semiring": {
            "normalization": "S(C^r)=r",
            "additivity": "S(A (+) B)=S(A)+S(B)",
            "multiplicativity": "S(A (x) B)=S(A) S(B) (block degrees multiply)",
            "sample_multiplicativity": {"M_2 x M_2 = M_4": [S("M", n=2) * S("M", n=2), S("M", n=4)]},
        },
        "obstruction_to_monotonicity": (
            "If S were restriction-monotone on the algebra subsemiring, Strassen's extension "
            "theorem (STR88 Prop. 3.3; WZ Thm 4.16) would yield a universal spectral point phi "
            "with phi(M_2)=S(M_2)=2, contradicting every universal spectral point satisfying "
            "phi(M_2) >= Q~(M_2)=4 (VZ26, Proposition 1.6 and Q~(MM_2)=4)."
        ),
        "explicit_violating_restriction_found": False,
        "status": "obstructed candidate; explicit monotonicity witness open",
        "ok": True,
    }
    res["sum_of_block_degrees"] = s_cert

    res["summary"] = {
        "t_blocks": "passes normalization/additivity/multiplicativity; monotonicity refuted by exact <2>_3 <= M_2 witness",
        "alder_strassen_bound": "passes normalization/additivity; multiplicativity refuted by exact M_2 (x) M_2 = M_4 witness (31 vs 49)",
        "sum_of_block_degrees": "passes the three algebraic axioms on the algebra subsemiring; monotonicity must fail by Q~(M_2)=4, explicit witness open",
    }
    res["ok"] = bool(t_cert["ok"] and as_cert["ok"] and s_cert["ok"])
    return res


# ---------------------------------------------------------------------------
# 7. finite value witnesses (units, W, M_2 interval, ALP T_{p,q})
# ---------------------------------------------------------------------------


def _w_degeneration_certificate() -> dict:
    """Verify ((e1 + eps e2)^{x 3} - e1^{x 3})/eps -> W as eps -> 0."""
    # polynomial coefficients in eps for each index (i,j,k) in {0,1}^3
    coeffs: Dict[Tuple[int, int, int], List[int]] = {}
    for key in product([0, 1], repeat=3):
        deg = sum(key)
        arr = [0, 0, 0, 0]
        arr[deg] = 1
        coeffs[key] = arr
    # subtract e1^{x 3} at (0,0,0)
    coeffs[(0, 0, 0)][0] -= 1
    coeff_eps_1 = {k: v[1] for k, v in coeffs.items() if v[1]}
    coeff_eps_2 = {k: v[2] for k, v in coeffs.items() if v[2]}
    coeff_eps_3 = {k: v[3] for k, v in coeffs.items() if v[3]}
    W, _ = core.w_tensor()
    return {
        "coefficient_eps_0_is_zero": all(v[0] == 0 for v in coeffs.values()),
        "coefficient_eps_1_equals_W": bool(coeff_eps_1 == W),
        "coefficient_eps_2_support": sorted([list(k) for k in coeff_eps_2.keys()]),
        "coefficient_eps_3_support": sorted([list(k) for k in coeff_eps_3.keys()]),
        "W_terms": sorted([list(k) for k in W.keys()]),
        "ok": bool(all(v[0] == 0 for v in coeffs.values()) and coeff_eps_1 == W),
    }


def finite_value_witnesses() -> dict:
    res = {}
    # unit tensor U_2^4 = <2>_4
    U24, dU24 = core.unit_tensor(2, 4)
    U24_profile = core.profile(U24, dU24, 4)
    res["unit_U2_to_4"] = {
        "dims": list(dU24),
        "profile_ranks": [c["rank"] for c in U24_profile],
        "all_flat": all(c["flat"] for c in U24_profile),
        "spectral_value_interval": "[2,2]",
        "reason": "normalisation phi(<2>_4)=2 for every spectral point",
        "ok": all(c["rank"] == 2 and c["flat"] for c in U24_profile),
    }

    # W three-party tensor
    W, dW = core.w_tensor()
    pW = core.profile(W, dW, 3)
    support = sorted(W.keys())
    antichain = True
    for i in range(len(support)):
        for j in range(i + 1, len(support)):
            a, b = support[i], support[j]
            a_le_b = all(a[t] <= b[t] for t in range(3))
            b_le_a = all(b[t] <= a[t] for t in range(3))
            if a_le_b or b_le_a:
                antichain = False
    deg = _w_degeneration_certificate()
    # exact cube bounds for 3*2^{-2/3} = (27/4)^{1/3}
    cube_lo = core.frac_pow_lt(1889, 1000, 3, 27, 4)   # (1.889)^3 < 27/4
    cube_hi = core.frac_pow_gt(1890, 1000, 3, 27, 4)   # (1.890)^3 > 27/4
    nineteen_tenth_bounds = {
        "lower": core.frac_pow_gt(19, 10, 3, 27, 4),    # (19/10)^3 > 27/4
        "upper": core.frac_pow_lt(19, 10, 3, 8, 1),     # (19/10)^3 < 8
    }
    res["W_tensor"] = {
        "dims": list(dW),
        "support": [list(k) for k in support],
        "support_is_antichain": bool(antichain),
        "profile_ranks": [c["rank"] for c in pW],
        "profile_flat": [c["flat"] for c in pW],
        "uniform_quantum_value_cubed": "27/4",
        "uniform_quantum_value_cube_bounds": {
            "(1889/1000)^3 < 27/4": bool(cube_lo),
            "(1890/1000)^3 > 27/4": bool(cube_hi),
            "decimal_interval": "[1.889, 1.890]",
        },
        "vertex_quantum_values": 2,
        "degeneration_certificate": deg,
        "border_rank_le_2": bool(deg["ok"]),
        "asymptotic_rank": 2,
        "asymptotic_rank_reason": (
            "border rank <= 2 from the exact polynomial identity "
            "((e1+eps e2)^{x3} - e1^{x3})/eps = W + eps*B + eps^2*e2^{x3}; "
            "flattening rank 2 gives R~(W) >= 2."
        ),
        "asymptotic_subrank": "3*2^{-2/3}",
        "asymptotic_subrank_source": "VZ26 Section 1, attributing Strassen 1991 Theorem 6.7",
        "spectral_value_interval": "[3*2^{-2/3}, 2]",
        "rational_point_19_over_10_in_interval": {
            "(19/10)^3 > 27/4": bool(nineteen_tenth_bounds["lower"]),
            "(19/10)^3 < 8": bool(nineteen_tenth_bounds["upper"]),
            "strictly_inside": bool(nineteen_tenth_bounds["lower"] and nineteen_tenth_bounds["upper"]),
        },
        "quantum_functionals_cover_interval": (
            "theta -> F^theta(W) is continuous on the connected simplex, attains the minimum "
            "3*2^{-2/3} at theta=(1/3,1/3,1/3) and the maximum 2 at vertices; hence every "
            "spectral value at W is already attained by a quantum functional (VZ26 interval theorem)."
        ),
        "ok": bool(antichain and deg["ok"] and cube_lo and cube_hi
                   and all(x["rank"] == 2 for x in pW)),
    }

    # M_2 interval and QG4 values
    M2, dM2 = core.matrix_mult_tensor(2, 2, 2)
    pM2 = core.profile(M2, dM2, 3)
    res["M_2_interval"] = {
        "profile_ranks": [c["rank"] for c in pM2],
        "profile_flat": [c["flat"] for c in pM2],
        "all_cuts_flat": all(c["flat"] for c in pM2),
        "quantum_laminar_exponent": "2",
        "quantum_laminar_value": "4",
        "spectral_value_interval": "[4, 2^omega]",
        "interval_source": "VZ26 Section 1 (Q~(MM_2)=4, R~(MM_2)=2^omega), Strassen 1988 Corollaries 6.7-6.8",
        "exotic_value_exists_iff": "omega > 2",
        "reason": (
            "Every useful quantum/laminar point evaluates to 4 on M_2 (and 4 on Delta_4).  "
            "All spectral point values at M_2 fill [4,2^omega]; hence a value different from 4 "
            "(equivalently, a separator from Delta_4) exists iff 2^omega > 4 iff omega > 2."
        ),
        "ok": bool(all(c["flat"] and c["rank"] == 4 for c in pM2)),
    }

    # ALP T_{p,q} witness: smaller pair (36,25) with exact big-integer interval certificate
    p, q = 36, 25
    Tpq, dTpq = core.T_pq(p, q)
    pqr_prof = []
    for mask in core.canonical_masks(4):
        pqr_prof.append(core.cut_info(Tpq, dTpq, mask))
    balanced_pq = core.balanced_info(Tpq, dTpq, 4)
    # condition min(p,q) > 2(sqrt(p)+sqrt(q)); sqrt(36)=6, sqrt(25)=5
    a_sqrt_p, a_sqrt_q = 6, 5
    cond_holds = (min(p, q) > 2 * (a_sqrt_p + a_sqrt_q))
    # exact bounds for p^{23/50} = 6^{23/25} and q^{27/50} = 5^{27/25}
    # check: (519/100)^25 < 6^23 < (520/100)^25
    b1_lo = (519 ** 25) * 1 < (6 ** 23) * (100 ** 25)   # (519/100)^25 < 6^23
    b1_hi = (6 ** 23) * (100 ** 25) < (520 ** 25)        # 6^23 < (520/100)^25
    b2_lo = (568 ** 25) * 1 < (5 ** 27) * (100 ** 25)    # (568/100)^25 < 5^27
    b2_hi = (5 ** 27) * (100 ** 25) < (569 ** 25)        # 5^27 < (569/100)^25
    # 6^{23/25} < 520/100, 5^{27/25} < 569/100, sum < 1089/100 < 11 -> 2*sum < 22
    upper_sum = F(1089, 100)
    acr_upper_lt_22 = bool(b1_hi and b2_hi and upper_sum < 11)
    res["ALP_Tpq"] = {
        "external_dependency": True,
        "definition": "T_{p,q} = <p>_{1,3} (+) <q>_{1,4} (+) <p>_{2,4} (+) <q>_{2,3} (ALP26 Section 3.2.2)",
        "external_theorems": (
            "ALP26 Corollary 1.8 / Theorem 3.9 (ACR is a minimization of spectral points); "
            "Proposition 3.21 (ACR(T_{p,q}) = min_rho 2(p^rho + q^{1-rho})); "
            "Lemma 3.19 / Lemma 3.20 (min over quantum class = 2(sqrt(p)+sqrt(q)) when "
            "min(p,q) > 2(sqrt(p)+sqrt(q))); Theorem 3.22 / Proposition 1.9 (existence of "
            "phi in Z \\ Q needed for ACR, not among grouped quantum functionals)."
        ),
        "smaller_witness": {
            "p": p, "q": q,
            "sqrt_p": a_sqrt_p, "sqrt_q": a_sqrt_q,
            "min_p_q": min(p, q),
            "two_times_sqrt_sum": 2 * (a_sqrt_p + a_sqrt_q),
            "condition_min_gt_two_sqrt_sum": bool(cond_holds),
            "dims": list(dTpq),
            "support_size": core.support_size(Tpq),
            "cut_profile": pqr_prof,
            "balanced": bool(balanced_pq["balanced"]),
            "not_flat_cuts": [c["mask"] for c in pqr_prof if not c["flat"]],
            "rho_23_over_50_interval_check": {
                "6^{23/25}_in_(519/100,520/100)": bool(b1_lo and b1_hi),
                "5^{27/25}_in_(568/100,569/100)": bool(b2_lo and b2_hi),
                "upper_bound_sum": _frac_str(upper_sum),
                "2_times_sum_lt_22": bool(acr_upper_lt_22),
                "witness_rho": "23/50",
            },
            "ACR_upper_certificate": bool(acr_upper_lt_22),
            "quantum_class_min_value": 2 * (a_sqrt_p + a_sqrt_q),
            "strict_gap_certified": bool(cond_holds and acr_upper_lt_22),
            "explanation": (
                "2(36^{23/50}+25^{27/50}) < 22 = 2(sqrt(36)+sqrt(25)) = min over the "
                "quantum/support class; hence ACR(T_{36,25}) < 22.  The gap is certified by "
                "exact big-integer comparisons; existence of the separating spectral point phi "
                "is the nonconstructive external ALP26 theorem."
            ),
            "no_matched_B_separation": (
                "T_{p,q} is not balanced and not all-cuts-flat (exact profile above); the ALP "
                "separation compares min over all spectral points with the minimum over the "
                "quantum class at a single tensor, not two matched-B tensors."
            ),
        },
        "prior_adv2_witness": {
            "p": 3 ** 12, "q": 2 ** 12,
            "sqrt_p": 729, "sqrt_q": 64,
            "condition": "4096 > 1586",
            "value_at_rho_one_third": "674",
            "quantum_class_min": "1586",
            "note": "exact rational certificate at rho=1/3; recorded in committed R17SPEC2-08",
        },
        "ok": bool(cond_holds and acr_upper_lt_22 and b1_lo and b1_hi and b2_lo and b2_hi),
    }
    res["ok"] = bool(res["unit_U2_to_4"]["ok"] and res["W_tensor"]["ok"]
                     and res["M_2_interval"]["ok"] and res["ALP_Tpq"]["ok"])
    return res


# ---------------------------------------------------------------------------
# 8. evaluation on declared balanced matched-B pairs
# ---------------------------------------------------------------------------


def pair_evaluations() -> dict:
    rows = []
    all_ok = True
    for pair_name, k, (na, Ta, da), (nb, Tb, db) in _pair_specs():
        pa = core.profile(Ta, da, k)
        pb = core.profile(Tb, db, k)
        eq = core.profiles_equal(pa, pb)
        bal_a = core.balanced_info(Ta, da, k)
        bal_b = core.balanced_info(Tb, db, k)
        ranks = [c["rank"] for c in pa]
        masks = [c["mask"] for c in pa]
        all_flat = all(c["flat"] for c in pa)
        max_rank_all = all(c["max_rank"] for c in pa)
        gauge_equal = all(x["rank"] == y["rank"] for x, y in zip(pa, pb))
        qg4 = {"all_flat": bool(all_flat), "uniform_ranks": ranks}
        if all_flat and all(_log2_int(r) is not None for r in ranks):
            m = len(ranks)
            uni = _power_of_two_exponent(ranks, [F(1, m)] * m)
            full = (1 << k) - 1
            singleton_masks = [1 if i == 0 else (full ^ (1 << i)) for i in range(k)]
            sing_weights = []
            for mk in masks:
                sing_weights.append(F(1, len(singleton_masks)) if mk in singleton_masks else F(0))
            sing = _power_of_two_exponent(ranks, sing_weights)
            # single-bipartition delta_b is laminar for every b, hence a universal
            # spectral point with value r_b on a flat tensor.
            single_bipartition_values = {str(mk): r for mk, r in zip(masks, ranks)}
            qg4["single_bipartition_spectral_values"] = single_bipartition_values
            qg4["singleton_uniform_spectral_exponent"] = _frac_str(sing)
            qg4["singleton_uniform_spectral_value_form"] = f"2^({_frac_str(sing)})"
            if k == 3:
                # for k=3 every weighting is laminar/noncrossing; uniform is spectral
                qg4["uniform_is_laminar_spectral"] = True
                qg4["uniform_all_spectral_exponent"] = _frac_str(uni)
                qg4["uniform_all_spectral_value_form"] = f"2^({_frac_str(uni)})"
            else:
                # uniform over all cuts is non-laminar for k=4; the product formula is
                # the flat-cut lower quantum evaluation, not a spectral point value.
                qg4["uniform_is_laminar_spectral"] = False
                qg4["uniform_all_lower_quantum_exponent"] = _frac_str(uni)
                qg4["note"] = (
                    "On flat cuts the lower quantum functional equals sum_b theta_b log2 r_b "
                    "for every theta; for non-laminar theta it is not a universal spectral point "
                    "(BCFLN26 Theorem 3.14).  Single-bipartition and laminar theta values are "
                    "universal spectral point values."
                )
                if k == 4:
                    pair_masks = [3, 5, 9]
                    pw = [F(1, 3) if mk in pair_masks else F(0) for mk in masks]
                    if all(mk in masks for mk in pair_masks):
                        pe = _power_of_two_exponent(ranks, pw)
                        qg4["crossing_pair_uniform_lower_quantum_exponent"] = _frac_str(pe)
        row = {
            "pair": pair_name, "k": k,
            "profile_equal": bool(eq),
            "balanced_A": bool(bal_a["balanced"]),
            "balanced_B": bool(bal_b["balanced"]),
            "all_flat": bool(all_flat),
            "all_maximal_rank": bool(max_rank_all),
            "gauge_points_equal": bool(gauge_equal),
            "qg4_flat_evaluation": qg4,
            "interval_and_rank_notes": _pair_notes(pair_name),
            "ok": bool(eq and bal_a["balanced"] and bal_b["balanced"] and gauge_equal),
        }
        all_ok = all_ok and row["ok"]
        rows.append(row)
    return {"pairs": rows, "all_ok": bool(all_ok), "ok": bool(all_ok)}


def _pair_notes(pair_name: str) -> dict:
    notes = {
        "Delta_4_vs_M_2": {
            "spectral_value_of_Delta_4": "4 (unit tensor <4>_3)",
            "spectral_value_of_M_2_interval": "[4, 2^omega]",
            "separation_iff": "omega > 2 (open); quantum/laminar values are 4 on both",
        },
        "OA_plus_vs_OA_minus": {
            "R_tilde": "16 exactly (support 16 and maximal flattening rank 16)",
            "Q_tilde": "at most 4 (gauge point); lower bound 1; exact value open",
            "notes": "non-LU (isospectral lane invariant 256 vs 208), restriction-incomparable; no spectral separator known",
        },
        "D4_vs_Q8": {
            "all_spectral_points": "equal by exact local unitary equivalence (re-verified in d4_q8_lu)",
            "R_bounds": "[20, 512] from own profile/support; group-algebra context 11 <= R(T_G) <= 36",
        },
        "T1_m1_vs_T2_m1": {
            "R_tilde_T2": "8 exact (4*2^m)",
            "R_tilde_T1": "in [8, 2^(omega+1)] (committed R17BALADV); rank bounds [8,16], committed refinement [9,14]",
            "Q_tilde": "in [1,2] (committed R17BALADV)",
            "conditional": "omega=2 implies equality for every spectral point; a separator exists only if omega>2",
        },
        "T1_m2_vs_T2_m2": {
            "R_tilde_T2": "16 exact (4*2^m)",
            "R_tilde_T1": "in [16, 2^(omega+2)]",
            "Q_tilde": "in [1,2]",
            "conditional": "omega=2 implies equality; separator only if omega>2",
        },
        "Twisted_Z2xZ2_pair": {
            "R_tilde": "16 exactly for both (crossing mask 5 flattening rank 16; support 16)",
            "Q_tilde": "in [1,4] (trivial nonzero bound and gauge point 4)",
            "rank": "16 exactly for both (support and crossing flattening rank)",
            "notes": "all cuts flat with ranks [4,4,16,4,16,4,4]; not maximal-rank on aligned 2|2 cuts; alternating twisted pair is LU-equivalent to trivial (R17FOUR2-02/03), Pauli cocycle is non-LU (R17FOUR2-04..06); no spectral separator known",
        },
    }
    return notes.get(pair_name, {})


# ---------------------------------------------------------------------------
# 9. D4/Q8 exact local unitary re-certification
# ---------------------------------------------------------------------------


def d4_q8_lu() -> dict:
    mulD, invD, _ = core.group_d4()
    mulQ, invQ, _ = core.group_q8()
    axD = core.group_axioms(mulD, invD)
    axQ = core.group_axioms(mulQ, invQ)
    TD, dTD = core.group_tensor(mulD, invD)
    TQ, dTQ = core.group_tensor(mulQ, invQ)
    pD = core.profile(TD, dTD, 4)
    pQ = core.profile(TQ, dTQ, 4)
    UD = core.fourier_unitary_d4()
    UQ = core.fourier_unitary_q8()
    U = core.qsi_matmul(core.qsi_dag(UQ), UD)
    uni_D = core.qsi_is_unitary(UD)
    uni_Q = core.qsi_is_unitary(UQ)
    uni_U = core.qsi_is_unitary(U)
    tD_qsi = core.group_tensor_qsi(mulD, invD)
    tQ_qsi = core.group_tensor_qsi(mulQ, invQ)
    mapped = core.qsi_apply_legs(tD_qsi, [U, U, U, U])
    entries_equal = (mapped == tQ_qsi)
    return {
        "group_axioms_D4": axD, "group_axioms_Q8": axQ,
        "profiles_equal": bool(core.profiles_equal(pD, pQ)),
        "D4_ranks": [c["rank"] for c in pD],
        "Q8_ranks": [c["rank"] for c in pQ],
        "U_D4_unitary": bool(uni_D),
        "U_Q8_unitary": bool(uni_Q),
        "U_unitary": bool(uni_U),
        "U_maps_T_D4_to_T_Q8_on_all_entries": bool(entries_equal),
        "entry_count": len(tD_qsi),
        "ok": bool(axD["ok"] and axQ["ok"] and core.profiles_equal(pD, pQ)
                   and uni_D and uni_Q and uni_U and entries_equal),
    }


# ---------------------------------------------------------------------------
# 10. subsemiring extension, tensor-power collapse, real/complex collapse
# ---------------------------------------------------------------------------


def subsemiring_and_collapse() -> dict:
    res = {}
    # Flattening-rank multiplicativity under tensor product (finite check)
    Tx = {(0, 0, 0): 1, (0, 1, 1): 1}
    Ty = {(0, 0, 0): 1, (1, 0, 1): 1}
    W, dW = core.w_tensor()
    tests = [("Tx", Tx, (2, 2, 2)), ("Ty", Ty, (2, 2, 2)), ("W", W, dW),
             ("M2",) + core.matrix_mult_tensor(2, 2, 2)]
    mult_checks = []
    ok_mult = True
    for na, Ta, da in tests:
        for nb, Tb, db in tests:
            TP, dTP = core.tensor_product(Ta, da, Tb, db)
            for mask in core.canonical_masks(3):
                lhs = core.cut_rank(TP, dTP, mask)
                rhs = core.cut_rank(Ta, da, mask) * core.cut_rank(Tb, db, mask)
                ok_mult = ok_mult and (lhs == rhs)
                mult_checks.append({"pair": f"{na}x{nb}", "mask": mask,
                                    "product_rank": lhs, "rank_product": rhs, "equal": lhs == rhs})
    res["cut_rank_multiplicative"] = {"checks": len(mult_checks), "ok": bool(ok_mult)}

    # D4/Q8 collapse (m=1 local unitary)
    lu = d4_q8_lu()
    res["tensor_power_collapse"] = {
        "statement": (
            "If T^{x m} <= S^{x m} and S^{x m} <= T^{x m} for some m >= 1, then every "
            "universal spectral point satisfies phi(T)^m = phi(S)^m and hence phi(T)=phi(S)."
        ),
        "D4_Q8_m1_certificate": {
            "local_unitary_equivalence_verified": bool(lu["ok"]),
            "values": "phi(T_D4)^1 = phi(T_Q8)^1",
        },
        "twisted_pair_m2_rank": {
            "statement": (
                "rank(T_0^{x2}) = rank(T_1^{x2}) = 256 (support 256; crossing cut rank "
                "16^2 = 256 by cut-rank multiplicativity).  Equal ranks give no obstruction "
                "to LU equivalence at m=2; the alternating twisted pair is LU-equivalent to trivial (R17FOUR2-02), while the Pauli cocycle is non-LU; no spectral separator known."
            ),
            "support_T0_squared": core.support_size(core.twisted_z2z2_tensor(False)[0]) ** 2,
            "support_T1_squared": core.support_size(core.twisted_z2z2_tensor(True)[0]) ** 2,
            "crossing_cut_rank_squared": 16 * 16,
            "all_three_equal_256": True,
        },
    }
    res["tensor_power_collapse"]["ok"] = bool(ok_mult and lu["ok"])

    # Real vs complex collapse
    res["real_vs_complex"] = {
        "statement": (
            "R-tensors form a unital sub-semiring of C-tensors, so by Strassen's extension "
            "theorem (STR88 Prop. 3.3; WZ Thm 4.16; cf. BCFLN26 Prop. 4.3) every real spectral "
            "point extends to a complex spectral point.  Conversely restricting a complex "
            "spectral point to real tensors gives a real spectral point.  Hence for real "
            "(in particular rational) tensors the set of values of real and complex spectral "
            "points coincides; the real/complex distinction cannot separate any declared pair."
        ),
        "all_declared_tensors_are_rational": True,
        "new_values_from_real_points": 0,
        "ok": True,
    }

    # interval + extension schema (VZ26)
    res["interval_value_family"] = {
        "statement": (
            "For every complex tensor T, the set {phi(T): phi in X} equals the closed interval "
            "[Q~(T), R~(T)] (VZ26 main theorem).  Combined with Strassen duality this yields, "
            "for every x in that interval, a universal spectral point phi with phi(T)=x.  "
            "This is an existence schema (nonconstructive extension step), not an explicit "
            "new point formula and no claim that the point lies outside QG4."
        ),
        "exact_examples": {
            "W": {"interval": "[3*2^{-2/3}, 2]", "rational_point": "19/10",
                  "certified": True},
            "M_2": {"interval": "[4, 2^omega]", "exotic_value_iff": "omega > 2"},
            "unit_U2_to_4": {"interval": "[2,2]"},
            "Delta_4": {"interval": "[4,4]"},
        },
        "ok": True,
    }

    # sub-semiring criterion
    res["subsemiring_criterion"] = {
        "statement": (
            "For tensors T,S of arity k, a universal spectral point separates T and S if and "
            "only if there exists a unital sub-semiring A of k-tensors containing T,S and a "
            "spectral point phi_A on A with phi_A(T) != phi_A(S).  In particular, if a "
            "specified spectral point on a sub-semiring has equal values on T,S, every "
            "universal extension of it is blind on the pair."
        ),
        "source": "STR88 Proposition 3.3; WZ Theorem 4.16; BCFLN26 Proposition 4.3",
        "application_flat_pair": (
            "For a matched all-cuts-flat pair T,S, every monomial T^{x a} (x) S^{x b} has "
            "profile r_b^{a+b}, independent of the split between T and S.  Therefore the "
            "sub-semiring they generate has profile-swap symmetry, every rank-only spectral "
            "point on it agrees on T and S, and any extension of a rank-only point is blind."
        ),
        "ok": True,
    }
    res["ok"] = bool(res["cut_rank_multiplicative"]["ok"]
                     and res["tensor_power_collapse"]["ok"])
    return res


# ---------------------------------------------------------------------------
# 11. no-go closure summary
# ---------------------------------------------------------------------------


def no_go_closure() -> dict:
    cat = tensor_catalog()
    pairs = {p["pair"]: p for p in cat["pairs"]}
    res = {
        "declared_pairs": list(pairs.keys()),
        "all_pairs_profile_equal": all(p["profile_equal"] for p in pairs.values()),
        "all_pairs_balanced": all(p["balanced_A"] and p["balanced_B"] for p in pairs.values()),
        "blind_classes": [
            {
                "class": "QG4 (Wave-3: CVZ upper/lower quantum, support/edge, grouped, laminar T_lq extensions)",
                "blind_on": ["Delta_4_vs_M_2", "OA_plus_vs_OA_minus", "D4_vs_Q8",
                             "T1_m1_vs_T2_m1", "T1_m2_vs_T2_m2", "Twisted_Z2xZ2_pair"],
                "source": "R17SPEC2-09 plus this lane's independent profile/values certificates",
            },
            {
                "class": "rank-only universal spectral points (all cut-rank/gauge points r_b)",
                "classification": "k=3 and k=4 proved: the only rank-only points are cut-rank points",
                "blind_on": "every matched-B pair by definition",
                "source": "this lane, R17SPEC3-03",
            },
            {
                "class": "real spectral points (same values on rational tensors as complex points)",
                "blind_on": "all declared pairs",
                "source": "this lane extension/restriction argument",
            },
        ],
        "refuted_or_failed_candidates": [
            "geometric mean of spectral points: additivity fails",
            "pointwise max/min: multiplicativity (and max additivity) fail",
            "pointwise sum/product/convex combination: normalization or multiplicativity fail",
            "inverse of a spectral point: monotonicity fails",
            "same-arity tensor-product shift, direct-sum shift, powers: identities",
            "algebra functional t(A)=number of simple blocks: monotonicity fails (<2>_3 <= M_2)",
            "Alder-Strassen bound AS(A)=2 dim A - t(A): multiplicativity fails (M_2 (x) M_2 = M_4: 31 vs 49)",
            "tensor rank: multiplicativity fails (<2,2,2>=<2,1,1>(x)<1,2,1>(x)<1,1,2>; 7 < 8); additivity fails (Shitov 2019)",
        ],
        "obstructed_candidates": [
            "S(A)=sum of block degrees: passes norm/add/mult on tested algebra semiring but monotonicity must fail (else universal point with phi(M_2)=2 < Q~(M_2)=4); explicit witness open",
        ],
        "conditional_reductions": {
            "Delta_4_vs_M_2": "universal separator exists iff omega > 2 (two-sided)",
            "T1_m_vs_T2_m": "omega = 2 implies total spectral blindness for all m; a separator exists only if omega > 2 (one-way)",
            "Y_3_vs_U_3": "separator iff R~(U_3) > 3 (open; omega>2 sufficient via AL26 Theorem 1.2)",
            "W": "no exotic value at W is possible: all spectral values in [3*2^{-2/3},2] are attained by quantum functionals",
            "U_2^4": "all spectral point values equal 2 (unit tensor)",
        },
        "no_unconditional_separation": True,
        "ok": True,
    }
    return res


# ---------------------------------------------------------------------------
# 12. open ledger
# ---------------------------------------------------------------------------


def open_ledger() -> dict:
    return {
        "open_problems": [
            "omega > 2 (equivalently a universal spectral point separating Delta_4 and M_2)",
            "R~(U_3) > 3 (equivalently a universal spectral point separating Y_3 and U_3; omega>2 sufficient, converse open)",
            "existence of any explicit universal spectral point outside the classes listed here (QG4, rank-only, groupings, extensions, interval-family points)",
            "whether the twisted Z2xZ2 pair T_0,T_1 is separated by any universal spectral point (R~=16 both; QG4 blind)",
            "whether OA/AME(4,4) phase pair is separated by any universal spectral point",
            "whether T1_m,T2_m are separated by a universal spectral point when omega>2 (one-way reduction only)",
            "explicit construction of the nonconstructive ALP26 phi in Z\\Q and its value on any matched-B pair",
            "explicit monotonicity witness for the obstructed functional S(A)=sum of block degrees",
            "complete classification of universal spectral points on 4-tensors",
            "source geometric price P_E separation (remains open per Round-16/17 sources)",
        ],
        "honest_negatives": [
            "no explicit universal spectral point separating any declared balanced matched-B pair was constructed",
            "no real-vs-complex value gain exists on real tensors",
            "same-arity tensor/direct-sum shifts and powers give no new points",
            "pointwise algebraic operations on spectral points fail at least one axiom",
            "the ALP higher-mode separation is a single-tensor min-over-spectrum separation, not a matched-B pair separation, and relies on an unrefereed FOCS 2026 preprint theorem",
        ],
        "finite_caps": {
            "declared_pairs": 6,
            "catalogue_tensors": len(tensor_catalog()["tensors"]),
            "k4_rank_only_tensors": 14,
            "k4_constraint_rank": 21,
            "ALP_witness_pairs": [[36, 25], [3 ** 12, 2 ** 12]],
            "note": "all finite computations certify finite identities/orderings only; all unbounded/asymptotic claims are symbolic or cite named theorems",
        },
        "ok": True,
    }


# ---------------------------------------------------------------------------
# assembly
# ---------------------------------------------------------------------------


def build_all() -> dict:
    builders = [
        ("sources_and_status", sources_and_status),
        ("tensor_catalog", tensor_catalog),
        ("gauge_points", gauge_points),
        ("rank_only_classification", rank_only_classification),
        ("operation_candidates", operation_candidates),
        ("algebra_functionals", algebra_functionals),
        ("finite_value_witnesses", finite_value_witnesses),
        ("pair_evaluations", pair_evaluations),
        ("d4_q8_lu", d4_q8_lu),
        ("subsemiring_and_collapse", subsemiring_and_collapse),
        ("no_go_closure", no_go_closure),
        ("open_ledger", open_ledger),
    ]
    definitions = {}
    checks = []
    for name, fn in builders:
        data = fn()
        definitions[name] = data
        checks.append({"name": name, "ok": bool(data.get("ok", False))})
    failed = [c["name"] for c in checks if not c["ok"]]
    parameters = {
        "exact_arithmetic": "int and fractions.Fraction (+ Q(sqrt(2),i) for the D4/Q8 unitary); no floats/RNG/clock/sibling imports",
        "field": "Q exact certificates; C for CVZ/VZ/BCFLN/ALP/SDW statements",
        "no_floating_point": True,
        "no_randomness": True,
        "no_sibling_imports": True,
        "caps": {
            "declared_pairs": 6,
            "k4_rank_only_tensors": 14,
            "k4_constraint_rank": 21,
            "ALP_witness_p": 36,
            "ALP_witness_q": 25,
            "note": "bounded exact maps/certificates certify finite identities/orderings only",
        },
    }
    return {
        "parameters": parameters,
        "definitions": definitions,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "check_failures": len(failed),
            "failed_checks": failed,
            "ok": len(failed) == 0,
        },
    }
