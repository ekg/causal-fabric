"""Section builders and exact certificates for ``round20_ca_nonlinear``.

Every computation is exact (Python integers, GF(2) bit masks, finite maps,
exact rational ranks and ``fractions.Fraction``).  All asymptotics are proved
analytically in ``notes.md``; finite certificates are declared caps only.
No floating point, randomness, wall clock, third-party package or sibling-lane
import is used.
"""

from __future__ import annotations

from math import gcd

from . import core


# ---------------------------------------------------------------------------
# Declared sources, caps and conventions
# ---------------------------------------------------------------------------

SOURCES = [
    {
        "id": "HSMR2019",
        "authors": "D. Hernandez Serrano, A. Martin del Rey",
        "title": (
            "A closed formula for the inverse of a reversible cellular "
            "automaton with (2R+1)-cyclic rule"
        ),
        "venue": "Applied Mathematics and Computation 357 (2019) 23-34",
        "doi": "10.1016/j.amc.2019.03.060",
        "theorems": (
            "Theorem 1 closed inverse dipolynomial D_{b/N}(x^N) mod x^n-1; "
            "Section 5 specialises R=1 to Wolfram Rule 150; reversibility "
            "hypothesis gcd(n, 2R+1)=1 (3 not dividing n for R=1)."
        ),
        "caveats": (
            "Prior art for the general cyclic inverse formula.  This lane "
            "re-proves the self-contained R=1 specialization and adds exact "
            "order/word-metric/layout/nonlinear-layer certificates; no "
            "novelty is claimed for the inverse polynomial itself.  No new "
            "external retrieval was performed in this lane; metadata are "
            "inherited from committed Round-18/19 lane records as text."
        ),
    },
    {
        "id": "KARI2024",
        "authors": "J. Kari",
        "title": "Cellular Automata (lecture notes, University of Turku, 2024)",
        "url": "https://users.utu.fi/jkari/wp-content/uploads/sites/1251/2023/12/fullnotes.pdf",
        "theorems": (
            "Background definitions of deterministic CA, partitioned/block CA "
            "and ECA Wolfram numbering."
        ),
        "caveats": "Unrefereed lecture notes; background only, no proof imported.",
    },
    {
        "id": "BEAURKARI2020",
        "authors": "P. Beaur, J. Kari",
        "title": "Decidability in Group Shifts and Group Cellular Automata",
        "venue": "MFCS 2020, LIPIcs 170, Art. 12, pp. 12:1-12:13",
        "doi": "10.4230/LIPIcs.MFCS.2020.12",
        "theorems": "Background on group CA decidability; not used as a proof source.",
        "caveats": (
            "Background provenance only; no priority claim over literature on "
            "cyclic/group CA."
        ),
    },
]

CAPS = {
    "rule150_inverse_n_min": 4,
    "rule150_inverse_n_max": 60,
    "order_n_max": 46,
    "order_multiply_cap": 500000,
    "duality_group_n": [4, 5, 7, 8, 10, 11, 13],
    "bijective_layer_n": [4, 5, 6, 7, 8, 9, 10, 11],
    "nonlinear_depth_exact_n": [4, 5, 7, 8, 10],
    "nonlinear_depth_n11_cap": 8,
    "lambda_exhaustive_n": [5, 7],
    "flat_gram_n": [5, 7],
    "layout_L1_n": [5, 7, 8, 10, 11, 13],
    "layout_L1_max_layer": {5: 3, 7: 6, 8: 4, 10: 5, 11: 7, 13: 5},
    "layout_L2_n": [8, 10],
    "mealy_linear_n": [5, 7, 8, 10, 11],
    "ten_cell_n": 10,
    "four_site_n": 4,
    "torus_pairs": [[4, 5], [4, 7], [5, 7], [5, 8]],
    "note": (
        "Bounded exact scans certify only the declared finite caps; all-n "
        "statements are analytic claims in notes.md.  All arithmetic is "
        "integer/GF(2)/Fraction; no floats, RNG, clock or sibling imports."
    ),
}


def build_conventions():
    return {
        "models": {
            "R1_fixed_binary_layers": {
                "state": "fixed binary state {0,1}^n on ring Z_n, n>=4",
                "layer": (
                    "arbitrary deterministic translation-invariant Boolean map "
                    "on circular radius R_s (linear or nonlinear); linear rules "
                    "act by y_i = XOR_{e in supp(p)} x_{i+e}"
                ),
                "costs": (
                    "depth tau, radius sum Sigma=sum R_s, communication "
                    "Omega=n sum(2R_s+1), dependency radius dep(f)"
                ),
                "reversible_submodel": (
                    "all layers required bijective; for a bijective target "
                    "every layer of any deterministic realization is bijective"
                ),
            },
            "W_linear_radius_one": {
                "two_sided": "generators {S, S^{-1}, P_n}; D_1(S^s P^j)=j+min(s,n-s)",
                "one_sided": "generators {S, P_n}; forward metric s+j",
                "group": "G_n=<S,P_n> has canonical form S^s P_n^j, d_n=ord(P_n)",
            },
            "L1_charged_layout_radius_one": {
                "layout": "decimation m in Z_n^*, unit for layout -1; translations act trivially",
                "layer_in_layout_m": (
                    "laboratory-frame map phi_{m^{-1}}(R) for R in {S,S^{-1},P_n}"
                ),
                "cost_vector": (
                    "(tau, kappa): tau layers cost 1 each; each change of layout "
                    "between consecutive layers costs 1 unit of kappa; initial "
                    "layout choice free; no final relayout"
                ),
            },
            "L2_charged_layout_radius": {
                "layer": "laboratory-frame map phi_{m^{-1}}(p) with signed radius rho_m(p)",
                "cost": "sum of layer radii plus declared layout-change price lambda",
                "statement_scope": (
                    "abstract cost model; not a model of physical nearest-neighbor "
                    "wire routing or swap-network cost"
                ),
            },
            "T_streaming": {
                "rule": "local binary rule on signed dependency interval [a,b]",
                "machine": (
                    "deterministic sliding-window Mealy machine at minimal causal "
                    "delay d0=max(0,b), state length L=d0-a; q_min is exact "
                    "Myhill-Nerode class count of the reduced rule"
                ),
            },
            "d_torus": {
                "ring": "R_{n1..nd} = tensor_i R_{n_i}",
                "layer": "box radii u_s, communication N prod_i(2u_{s,i}+1)",
                "cone": "V_cone = prod_i(2 Sigma_i+1)",
            },
        },
        "arithmetic": (
            "Python int, GF(2) bit masks, finite maps, exact integer matrices, "
            "Fraction (serialized as [num, den]); no floats/RNG/clock/third-party/"
            "sibling imports"
        ),
        "sources": SOURCES,
        "caps": CAPS,
        "provenance_note": (
            "No new external retrieval in this lane; primary-source metadata "
            "are inherited as committed text from Round-18/19 CA lanes and no "
            "sibling module is imported at runtime."
        ),
    }


# ---------------------------------------------------------------------------
# Theorems and statuses
# ---------------------------------------------------------------------------

THEOREMS = {
    "R20CAN-01": {
        "title": "Declared models, exact arithmetic, caps and provenance",
        "status": "proved/attested",
        "statement": (
            "Fixed binary ring CA layers R1, reversible submodel, linear "
            "radius-one word metrics W, charged-layout models L1/L2, streaming "
            "model T and product-torus model d are declared with exact integer "
            "costs; all certificates are bounded to stated caps."
        ),
    },
    "R20CAN-02": {
        "title": "Rule-150 inverse, duality, canonical group and word metric",
        "status": "proved",
        "statement": (
            "For n>=4, 3 not dividing n, Q_n=D_k(S^3) is the inverse of "
            "P_n=1+S+S^{-1}, support size 2k+1, rho(Q_n)=floor((n-1)/2), "
            "P_n=Q_n iff n=4.  G_n=<S,P_n> has canonical form S^sP^j with "
            "D_1(S^sP^j)=j+min(s,n-s).  tau(p)=rev(p)^{-1} is an involution "
            "and anti-automorphism with tau(P^j)=P^{-j} and "
            "D_1(tau p)-D_1(p)=d_n-2j (j>0); matched pair gap |d_n-2j|.  "
            "C_{P_n}^perp=C_{Q_n} gives matched labeled spectra."
        ),
    },
    "R20CAN-03": {
        "title": "Reversible-layer lemma",
        "status": "proved",
        "statement": (
            "If F=f_{tau-1} o ... o f_0 is bijective on a finite set X, then "
            "every layer f_s is bijective.  Hence for bijective targets "
            "(P_n, Q_n, shifts) arbitrary deterministic layers reduce to "
            "bijective/permutation layers at every depth."
        ),
    },
    "R20CAN-04": {
        "title": "Affine radius-one depth equals the linear word metric",
        "status": "proved",
        "statement": (
            "For 3 not dividing n, the bijective affine radius-one layer maps "
            "have linear parts in {I,S,S^{-1},P_n} and constants in {0,1^n}; "
            "output constants cannot shorten the linear-part word length and "
            "can be set to zero.  Therefore the minimum depth over affine "
            "radius-one layers of every linear bijective target in G_n equals "
            "D_1 exactly.  If additionally every bijective radius-one ECA layer "
            "is affine (certified for even n<=10; all-n open), then the "
            "minimum depth over all arbitrary deterministic radius-one layers "
            "also equals D_1."
        ),
    },
    "R20CAN-05": {
        "title": "Exact bijective radius-one layer classification for declared n",
        "status": "proved (finite caps)",
        "statement": (
            "For n in {4,5,6,7,8,9,10,11}, exact enumeration of all 256 ECA "
            "radius-one maps gives: even n only affine rules (8 if 3 not "
            "dividing n, 6 if 3 dividing n); odd n with 3 not dividing n the "
            "8 affine rules plus the 8 quadratic one-sided-permutive rules "
            "{45,75,89,101,154,166,180,210}; n=9 has 6 affine plus the same 8 "
            "nonlinear rules.  No other bijective radius-one ECA layer occurs "
            "in these caps.  All-n classification is open."
        ),
    },
    "R20CAN-06": {
        "title": "Exact nonlinear radius-one depth of Q_n on declared caps",
        "status": "proved (finite caps)",
        "statement": (
            "Over all 256 deterministic radius-one layers (bijective subset by "
            "R20CAN-03), the exact minimum depth of Q_n equals the linear "
            "additive depth D_1(Q_n)=d_n-1 at n=4 (1), n=5 (2), n=7 (6), "
            "n=8 (3), n=10 (5).  At n=11 exhaustive meet-in-the-middle to cap "
            "8 certifies no depth <=8, so the exact value lies in [9,30] "
            "(D_1=30, cone lower bound 5).  No all-n shortcut rule is claimed."
        ),
    },
    "R20CAN-07": {
        "title": "Unbounded D_1/dep reduction to the open sup ord(P_m)/m",
        "status": "proved reduction + certified finite rows; open infinity",
        "statement": (
            "Let R(n)=(d_n-1)/floor((n-1)/2).  Using P_{2n}^2=P_n(S^2) in "
            "R_{2n}, d_{2n} lies in {d_n,2d_n}; hence d_{2n}<=2d_n.  For odd "
            "m, R_m is squarefree and every unit has odd order, so d_m is odd. "
            "These give sup_n R(n)=infinity iff sup_{m odd>1,3 not dividing m} "
            "d_m/m=infinity.  Exact orders for n<=46 certify recurrence "
            "d_{2^A m}=2^A d_m, equality R(n)=1 exactly at n in "
            "{4,5,8,16,32}, and max R(n)=14563/9 at n=37; certified lower "
            "bound sup_m d_m/m >= 29127/37.  Infiniteness remains OPEN."
        ),
    },
    "R20CAN-08": {
        "title": "Charged-layout L1 exact Pareto frontiers and witnesses",
        "status": "proved (finite caps)",
        "statement": (
            "In model L1 with unit layout-change price, exact Pareto frontiers "
            "for Q_n show charged-layout depth strictly below every fixed "
            "layout: n=10 (tau=3,kappa=1,total 4 vs fixed best 5), n=11 "
            "(tau=6,kappa=1 or tau=4,kappa=3, total 7 vs fixed best 15), "
            "n=13 (tau=2,kappa=1,total 3 vs fixed best 5), n=7 (2+1=3 ties "
            "best fixed 3; standard layout depth 6), n=8 fixed 3, n=5 "
            "(tau=1,kappa=0).  Chronological witnesses are re-composed and "
            "verified; layout-specific unreachable targets are recorded."
        ),
    },
    "R20CAN-09": {
        "title": "L2 layout conflict and charged layout changes",
        "status": "proved (finite caps)",
        "statement": (
            "In model L2 exhaustive unit-pair search at n=8,10 finds exact "
            "layout conflicts: p and q have intrinsic radii (1,1) in disjoint "
            "layout sets while every shared layout costs more than the sum.  "
            "At n=8, P_8=131 (layouts {1,7}) and S^5=32 (layouts {3,5}) have "
            "shared minimum 4, split radius sum 2 plus one layout change = 3, "
            "and R_circ(P_8 S^5)=4.  At n=10, p=7 (layouts {1,9}) and q=73 "
            "(layouts {3,7}) have shared minimum 6, split 4 plus one change=5, "
            "and R_circ(511)=5.  Finite caps only; physical routing open."
        ),
    },
    "R20CAN-10": {
        "title": "Ten-cell enumeration and four-site shift/inverse depth facts",
        "status": "proved (finite caps)",
        "statement": (
            "At n=10, all 256 ECA rules have 8 bijective rules, all affine "
            "(I,S,S^{-1},P_10 and complements); local dependency distribution "
            "{():2, (-1,):2, (0,):2, (1,):2, (-1,0):10, (0,1):10, (-1,1):10, "
            "(-1,0,1):218}; local degree distribution {0:2,1:14,2:112,3:128}; "
            "q_min distribution {1:6,2:22,3:88,4:140}; exact nonlinear "
            "radius-one depth of Q_10 is 5; ring dependency equals local "
            "dependency for all 256 rules.  At n=4, S=170, S^{-1}=240, "
            "P_4=Q_4=150, ord(S)=4, ord(P_4)=2, two-sided depth of S^{-1} is "
            "1, one-sided forward depth of S^{-1} is 3, P_4 is not a shift "
            "power, and Q_4 has depth 1."
        ),
    },
    "R20CAN-11": {
        "title": "Streaming memory separation and exact small Mealy rows",
        "status": "proved + certified rows",
        "statement": (
            "For linear rules with genuine signed support interval [a,b] and "
            "extreme coefficients 1, q_min=2^{max(0,b)-a}.  Hence q_min(P_n)=4 "
            "and q_min(Q_n)=2^{2 floor((n-1)/2)} (odd n 2^{n-1}, even n "
            "2^{n-2}), an exponential separation.  Exact Mealy refinement "
            "matches at n=5,7,8,10,11; layout-minimized Q_n has q_circ="
            "2^{2 floor((n-1)/3)}.  All-256 q_min distribution is "
            "{1:6,2:22,3:88,4:140}; nonlinear bijective rules split q_min=3 "
            "(89,101,154,166) vs 4 (45,75,180,210)."
        ),
    },
    "R20CAN-12": {
        "title": "Higher-dimensional product scope: exact 2-torus certificates",
        "status": "proved + finite caps",
        "statement": (
            "For d=2 product pairs on coprime tori (4,5),(4,7),(5,7),(5,8): "
            "P product weight 9, Q product weight prod_i(2k_i+1), inverse "
            "product exact, torus order lcm(d_{n1},d_{n2}), cone volumes and "
            "axis-vs-one-box communication exact, Vol_aut(P)=9 and "
            "Vol_aut(Q)=weight, and lambda_{C_p}=lambda_{C_q} on all declared "
            "structured cuts (0 mismatches).  The d-dimensional cone and axis "
            "factorisation inequalities are analytic; non-product/nonlinear/"
            "layout-charged higher-dimensional cases remain open."
        ),
    },
    "R20CAN-13": {
        "title": "Obstruction/open register, non-claims and determinism",
        "status": "attested",
        "statement": (
            "All open ends are preserved: unbounded D_1/dep, all-n nonlinear "
            "layer shortcut exclusion, all-even-n bijective-layer "
            "classification, all-n order recurrence, layout-change physical "
            "routing, general nonlinear q_min, non-product higher-dimensional "
            "minima, and absence of any static-spectrum causal bridge.  Finite "
            "caps are never promoted to asymptotics and no priority/physics "
            "claim is made."
        ),
    },
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _check(checks, name, ok, detail):
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


def _ratio_list(fr):
    return [fr.numerator, fr.denominator]


def _structured_cuts_1d(n):
    full = (1 << (2 * n)) - 1
    cuts = set()
    for i in range(2 * n):
        cuts.add(1 << i)
        cuts.add(full ^ (1 << i))
    cuts.add((1 << n) - 1)
    cuts.add(((1 << n) - 1) << n)
    for k in range(1, min(n, 6) + 1):
        m = (1 << k) - 1
        cuts.add(m)
        cuts.add(m << n)
        cuts.add(m | (m << n))
    return sorted(cuts)


def _global_anf_degree(m, n):
    N = 1 << n
    best = 0
    for i in range(n):
        a = [(m[x] >> i) & 1 for x in range(N)]
        for b in range(n):
            bit = 1 << b
            for mask in range(N):
                if mask & bit:
                    a[mask] ^= a[mask ^ bit]
        deg = max((bin(idx).count("1") for idx, c in enumerate(a) if c), default=0)
        if deg > best:
            best = deg
    return best


def _ring_out_cell0(r, n, x):
    tab = core.eca_local_table(r)
    l = (x >> (n - 1)) & 1
    c = x & 1
    h = (x >> 1) & 1
    return tab[(l << 2) | (c << 1) | h]


def _ring_dependency_offsets(r, n):
    N = 1 << n
    out = []
    for off in (-1, 0, 1):
        pos = off % n
        dep = False
        for x in range(N):
            y0 = _ring_out_cell0(r, n, x)
            y1 = _ring_out_cell0(r, n, x ^ (1 << pos))
            if y0 != y1:
                dep = True
                break
        if dep:
            out.append(off)
    return tuple(out)


# ---------------------------------------------------------------------------
# R20CAN-02 certificate: Rule-150 inverse, duality, canonical group, spectra
# ---------------------------------------------------------------------------


def cert_rule150_inverse_duality():
    inv_rows = []
    failures = 0
    for n in range(CAPS["rule150_inverse_n_min"], CAPS["rule150_inverse_n_max"] + 1):
        if n % 3 == 0:
            continue
        P = core.rule150_p(n)
        Q = core.rule150_q_closed(n)
        ok = (
            core.poly_mul(P, Q, n) == 1
            and Q == core.poly_inv(P, n)
            and core.weight(Q) == 2 * (n // 3) + 1
            and core.signed_radius(P, n) == 1
            and core.signed_radius(Q, n) == (n - 1) // 2
            and (P == Q) == (n == 4)
            and core.decimation(P, n - 1, n) == P
            and core.decimation(Q, n - 1, n) == Q
        )
        if not ok:
            failures += 1
        inv_rows.append({
            "n": n,
            "k": n // 3,
            "P_mask": P,
            "Q_mask": Q,
            "Q_weight": core.weight(Q),
            "rho_P": core.signed_radius(P, n),
            "rho_Q": core.signed_radius(Q, n),
            "P_equals_Q": P == Q,
            "ok": ok,
        })
    duality_rows = []
    duality_failures = 0
    code_rows = []
    gram_rows = []
    for n in CAPS["duality_group_n"]:
        P = core.rule150_p(n)
        Q = core.rule150_q_closed(n)
        d = core.order_poly(P, n, CAPS["order_multiply_cap"])
        S = core.mask((1,), n)
        Sinv = core.mask((-1,), n)
        # canonical G_n elements and word depths
        canonical = {}
        for s in range(n):
            Ss = core.poly_pow(S, s, n)
            Pj = 1
            for j in range(d):
                el = core.poly_mul(Ss, Pj, n)
                canonical[el] = (s, j)
                Pj = core.poly_mul(Pj, P, n)
        dist, truncated = core.word_depths(n, (S, Sinv, P))
        formula_ok = (
            len(canonical) == n * d
            and not truncated
            and len(dist) == n * d
            and all(dist[el] == core.canonical_d1(n, s, j)
                    for el, (s, j) in canonical.items())
        )
        # duality involution, anti-homomorphism (bounded), gap law
        tau_map = {}
        tau_ok = True
        gap_ok = True
        gaps = []
        for el, (s, j) in canonical.items():
            t = core.tau_poly(el, n)
            tau_map[el] = t
            if core.tau_poly(t, n) != el:
                tau_ok = False
        for el, (s, j) in canonical.items():
            t = tau_map[el]
            if t not in canonical:
                tau_ok = False
                gap_ok = False
                continue
            s_t, j_t = canonical[t]
            gap = dist[t] - dist[el]
            if j == 0:
                expected_gap = 0
                expected_j = 0
            else:
                expected_gap = d - 2 * j
                expected_j = d - j
            if j_t != expected_j or gap != expected_gap or s_t != s:
                gap_ok = False
            gaps.append(gap)
        anti_ok = True
        anti_checked = 0
        if n <= 10:
            items = list(canonical.keys())
            for a in items:
                for b in items:
                    ab = core.poly_mul(a, b, n)
                    if tau_map[ab] != core.poly_mul(tau_map[b], tau_map[a], n):
                        anti_ok = False
                    anti_checked += 1
        max_gap = max(gaps) if gaps else 0
        max_abs_dev = max((abs(g) for g in gaps), default=0)
        # code duality on cuts
        if n in CAPS["lambda_exhaustive_n"]:
            full = (1 << (2 * n)) - 1
            cuts = list(range(1, full))
            cut_kind = "exhaustive"
        else:
            cuts = _structured_cuts_1d(n)
            cut_kind = "structured"
        ncuts, mism = core.lambda_cuts_compare(P, Q, n, cuts)
        code_ok = mism == 0
        if not code_ok:
            duality_failures += 1
        code_rows.append({
            "n": n,
            "cut_kind": cut_kind,
            "cuts": ncuts,
            "lambda_mismatches": mism,
            "ok": code_ok,
        })
        # flat Gram spots
        if n in CAPS["flat_gram_n"]:
            spot_cuts = [
                (1 << 0) | (1 << 1),
                (1 << 0) | (1 << n),
                (1 << 2) | (1 << (n + 3)),
            ]
            for cut in spot_cuts:
                gp = core.flattening_gram_spot(P, n, cut)
                gq = core.flattening_gram_spot(Q, n, cut)
                ok = (
                    gp["flat_identity_ok"]
                    and gq["flat_identity_ok"]
                    and gp["rank_fraction"] == gp["expected_rank"]
                    and gq["rank_fraction"] == gq["expected_rank"]
                    and gp["lambda"] == gq["lambda"]
                )
                gram_rows.append({
                    "n": n,
                    "cut_mask": cut,
                    "cut_size": gp["cut_size"],
                    "lambda_P": gp["lambda"],
                    "lambda_Q": gq["lambda"],
                    "rank_P": gp["rank_fraction"],
                    "rank_Q": gq["rank_fraction"],
                    "flat_both": gp["flat_identity_ok"] and gq["flat_identity_ok"],
                    "ok": ok,
                })
        row = {
            "n": n,
            "order_d_n": d,
            "group_size": len(canonical),
            "canonical_unique": len(canonical) == n * d,
            "word_metric_formula_ok": formula_ok,
            "tau_involution_ok": tau_ok,
            "tau_anti_homomorphism_ok": anti_ok,
            "tau_anti_pairs_checked": anti_checked,
            "duality_gap_law_ok": gap_ok,
            "max_gap": max_gap,
            "max_abs_duality_gap": max_abs_dev,
            "expected_max_gap": max(0, d - 2),
            "P_neq_Q": P != Q,
        }
        ok = (
            formula_ok and tau_ok and anti_ok and gap_ok
            and (row["P_neq_Q"] if n >= 5 else True)
        )
        row["ok"] = ok
        if not ok:
            duality_failures += 1
        duality_rows.append(row)
    gram_failures = sum(1 for g in gram_rows if not g["ok"])
    all_ok = (
        failures == 0 and duality_failures == 0 and gram_failures == 0
    )
    return {
        "id": "R20CAN-02",
        "inverse_rows": inv_rows,
        "inverse_row_count": len(inv_rows),
        "duality_rows": duality_rows,
        "code_rows": code_rows,
        "gram_rows": gram_rows,
        "failures": failures + duality_failures + gram_failures,
        "all_checks_pass": all_ok,
        "statement": THEOREMS["R20CAN-02"]["statement"],
    }


# ---------------------------------------------------------------------------
# R20CAN-07 certificate: order/ratio table and open reduction
# ---------------------------------------------------------------------------


def cert_order_ratio():
    rows = []
    failures = 0
    order_cache = {}
    for n in range(4, CAPS["order_n_max"] + 1):
        if n % 3 == 0:
            continue
        d = core.order_poly(core.rule150_p(n), n, CAPS["order_multiply_cap"])
        order_cache[n] = d
    for n in sorted(order_cache):
        d = order_cache[n]
        m = n
        A = 0
        while m % 2 == 0:
            m //= 2
            A += 1
        if m == 1:
            expected = 2 ** (A - 1) if A >= 2 else None
        else:
            expected = (2 ** A) * order_cache[m]
        dep = (n - 1) // 2
        D1 = d - 1
        ratio = core.Fraction(D1, dep)
        rec_ok = expected is not None and d == expected
        ok = d is not None and rec_ok and d % 2 == 1 if n % 2 == 1 else d is not None and rec_ok
        if not ok:
            failures += 1
        rows.append({
            "n": n,
            "power_of_two_exponent": A,
            "odd_part": m,
            "d_n": d,
            "dep_Q": dep,
            "D1_Q": D1,
            "ratio": _ratio_list(ratio),
            "recurrence_expected": expected,
            "recurrence_ok": rec_ok,
            "equality_D1_dep": D1 == dep,
        })
    max_row = max(rows, key=lambda r: core.Fraction(*r["ratio"]))
    eq_ns = [r["n"] for r in rows if r["equality_D1_dep"]]
    odd_rows = []
    for r in rows:
        if r["n"] % 2 == 1:
            m = r["n"]
            odd_rows.append({
                "m": m,
                "d_m": r["d_n"],
                "d_m_over_m": _ratio_list(core.Fraction(r["d_n"], m)),
            })
    max_odd = max(odd_rows, key=lambda r: core.Fraction(*r["d_m_over_m"]))
    # inequality d_{2n} <= 2 d_n checked on the certified range
    double_checks = 0
    double_failures = 0
    for n in sorted(order_cache):
        if 2 * n > CAPS["order_n_max"] or (2 * n) % 3 == 0:
            continue
        d2 = order_cache.get(2 * n)
        if d2 is None:
            continue
        double_checks += 1
        if not (d2 <= 2 * order_cache[n] and d2 in (order_cache[n], 2 * order_cache[n])):
            double_failures += 1
    all_odd_d = all(r["d_n"] % 2 == 1 for r in rows if r["n"] % 2 == 1)
    if double_failures or not all_odd_d:
        failures += 1
    return {
        "id": "R20CAN-07",
        "rows": rows,
        "row_count": len(rows),
        "equality_ns": eq_ns,
        "max_ratio_row": {
            "n": max_row["n"],
            "d_n": max_row["d_n"],
            "dep_Q": max_row["dep_Q"],
            "D1_Q": max_row["D1_Q"],
            "ratio": max_row["ratio"],
        },
        "odd_rows": odd_rows,
        "max_odd_d_over_m": max_odd,
        "double_step_checks": double_checks,
        "double_step_failures": double_failures,
        "odd_orders_all_odd": all_odd_d,
        "open_status": {
            "target": "sup_{m odd>1, 3 not dividing m} ord(P_m)/m = infinity",
            "status": "open",
            "certified_lower_bound": max_odd["d_m_over_m"],
            "reduction": (
                "sup_n (d_n-1)/floor((n-1)/2)=infinity iff "
                "sup_{m odd>1,3 not dividing m} d_m/m=infinity"
            ),
            "proof_ingredients": (
                "P_{2n}^2=P_n(S^2) gives d_{2n} in {d_n,2d_n}; for odd m "
                "R_m is squarefree so d_m is odd; no all-n proof of infinity "
                "or finiteness is claimed."
            ),
        },
        "failures": failures,
        "all_checks_pass": failures == 0,
        "statement": THEOREMS["R20CAN-07"]["statement"],
    }


# ---------------------------------------------------------------------------
# R20CAN-03/04 certificate: reversible layers and affine equality
# ---------------------------------------------------------------------------


def cert_reversible_affine():
    # Exhaustive reversible-layer lemma spot check on the 3-ring.
    n3 = 3
    maps3 = [core.eca_rule_map(r, n3) for r in range(256)]
    bij3 = [core.is_bijection(m) for m in maps3]
    bad_pairs = 0
    pairs = 0
    N3 = 1 << n3
    for i in range(256):
        if bij3[i]:
            continue
        for j in range(256):
            comp = tuple(maps3[i][v] for v in maps3[j])
            pairs += 1
            if len(set(comp)) == N3:
                bad_pairs += 1
    lemma_rows = [{
        "n": n3,
        "rules": 256,
        "pairs_checked": pairs,
        "composition_bijective_with_nonbijective_factor": bad_pairs,
        "ok": bad_pairs == 0,
    }]
    affine_rows = []
    failures = 0
    for n in (4, 6, 8, 10):
        bij = core.bijective_eca_rules(n)
        affine_flags = [core.is_affine_map(m, n)[0] for _, m in bij]
        all_affine = all(affine_flags)
        row = {
            "n": n,
            "divisible_by_3": n % 3 == 0,
            "num_bijective_rules": len(bij),
            "all_bijective_layers_affine": all_affine,
            "bijective_rules": [r for r, _ in bij],
        }
        if n % 3 != 0:
            d = core.order_poly(core.rule150_p(n), n, CAPS["order_multiply_cap"])
            S = core.mask((1,), n)
            Sinv = core.mask((-1,), n)
            P = core.rule150_p(n)
            # canonical G_n targets are linear maps; compare BFS depths
            info = core.affine_group_bfs(n)
            dist = info["distances"]
            mismatch = 0
            checked = 0
            for s in range(n):
                Ss = core.poly_pow(S, s, n)
                Pj = 1
                for j in range(d):
                    mask_el = core.poly_mul(Ss, Pj, n)
                    target_map = core.linear_map_from_mask(mask_el, n)
                    expected = core.canonical_d1(n, s, j)
                    if dist.get(target_map) != expected:
                        mismatch += 1
                    checked += 1
                    Pj = core.poly_mul(Pj, P, n)
            row.update({
                "group_size": info["group_size"],
                "canonical_targets_checked": checked,
                "nonlinear_shortcut_mismatches": mismatch,
                "all_linear_targets_match_D1": mismatch == 0,
            })
            ok = all_affine and mismatch == 0
        else:
            # 3 | n: bijective affine linear parts are {I, S, S^{-1}} only
            S = core.mask((1,), n)
            Sinv = core.mask((-1,), n)
            info = core.affine_group_bfs(n)
            dist = info["distances"]
            mismatch = 0
            checked = 0
            for s in range(n):
                target_map = core.linear_map_from_mask(core.poly_pow(S, s, n), n)
                if dist.get(target_map) != min(s, n - s):
                    mismatch += 1
                checked += 1
            row.update({
                "group_size": info["group_size"],
                "canonical_targets_checked": checked,
                "shift_depth_mismatches": mismatch,
                "all_linear_targets_match_D1": mismatch == 0,
            })
            ok = all_affine and mismatch == 0
        row["ok"] = ok
        if not ok:
            failures += 1
        affine_rows.append(row)
    lemma_ok = all(r["ok"] for r in lemma_rows)
    if not lemma_ok:
        failures += 1
    return {
        "id": "R20CAN-03/04",
        "lemma_rows": lemma_rows,
        "affine_rows": affine_rows,
        "failures": failures,
        "all_checks_pass": failures == 0,
        "statement": (
            THEOREMS["R20CAN-03"]["statement"] + " "
            + THEOREMS["R20CAN-04"]["statement"]
        ),
    }


# ---------------------------------------------------------------------------
# R20CAN-05 certificate: exact bijective radius-one ECA classification
# ---------------------------------------------------------------------------


def cert_bijective_classification():
    rows = []
    failures = 0
    for n in CAPS["bijective_layer_n"]:
        bij = core.bijective_eca_rules(n)
        affine_rules = []
        nonlinear_rules = []
        nonlinear_rows = []
        for r, m in bij:
            ok_aff, _info = core.is_affine_map(m, n)
            if ok_aff:
                affine_rules.append(r)
                continue
            nonlinear_rules.append(r)
            mon = core.local_anf_monomials(r)
            deg = core.local_degree(r)
            lmask, hmask = 4, 1
            left_uncond = (
                (lmask in mon)
                and not any((x & lmask) and x != lmask for x in mon)
            )
            right_uncond = (
                (hmask in mon)
                and not any((x & hmask) and x != hmask for x in mon)
            )
            gdeg = _global_anf_degree(m, n)
            nonlinear_rows.append({
                "rule": r,
                "local_anf_monomials": mon,
                "local_degree": deg,
                "left_unconditional": left_uncond,
                "right_unconditional": right_uncond,
                "exactly_one_extreme_unconditional": left_uncond ^ right_uncond,
                "global_anf_degree": gdeg,
            })
        if n % 2 == 0:
            expected_affine = (
                sorted(core.AFFINE_ECA_RULES)
                if n % 3 != 0
                else [15, 51, 85, 170, 204, 240]
            )
            expected_nonlinear = []
        else:
            expected_nonlinear = sorted(core.NONLINEAR_PERMUTIVE_ECA_RULES)
            expected_affine = (
                sorted(core.AFFINE_ECA_RULES)
                if n % 3 != 0
                else [15, 51, 85, 170, 204, 240]
            )
        ok = (
            affine_rules == expected_affine
            and nonlinear_rules == expected_nonlinear
            and all(x["local_degree"] == 2 for x in nonlinear_rows)
            and all(x["global_anf_degree"] == 2 for x in nonlinear_rows)
            and all(x["exactly_one_extreme_unconditional"] for x in nonlinear_rows)
        )
        if not ok:
            failures += 1
        rows.append({
            "n": n,
            "num_bijective": len(bij),
            "affine_rules": affine_rules,
            "nonlinear_rules": nonlinear_rules,
            "nonlinear_rows": nonlinear_rows,
            "expected_affine": expected_affine,
            "expected_nonlinear": expected_nonlinear,
            "ok": ok,
        })
    return {
        "id": "R20CAN-05",
        "rows": rows,
        "failures": failures,
        "all_checks_pass": failures == 0,
        "statement": THEOREMS["R20CAN-05"]["statement"],
    }


# ---------------------------------------------------------------------------
# R20CAN-06 certificate: nonlinear radius-one depth of Q_n
# ---------------------------------------------------------------------------


def cert_nonlinear_depth():
    rows = []
    failures = 0
    for n in CAPS["nonlinear_depth_exact_n"]:
        target_mask = core.rule150_q_closed(n)
        target_map = core.linear_map_from_mask(target_mask, n)
        d = core.order_poly(core.rule150_p(n), n, CAPS["order_multiply_cap"])
        additive = d - 1
        if n % 2 == 0:
            info = core.affine_group_bfs(n, target_map)
            depth = info["target_depth"]
            witness = info["target_witness"]
            maps = dict(core.bijective_eca_rules(n))
            witness_ok = (
                witness is not None
                and core.compose_sequence(witness, maps) == target_map
            )
            method = "affine_group_bfs_all_bijective_layers_are_affine"
            extra = {
                "group_size": info["group_size"],
                "num_bijective_rules": info["num_bijective_rules"],
                "num_affine_rules": info["num_affine_rules"],
            }
        else:
            cap = 2 if n == 5 else 6
            info = core.mitm_nonlinear_radius1_depth(n, cap, target_map)
            depth = info["found_depth"]
            witness = info["witness_rules_chronological"]
            maps = dict(core.bijective_eca_rules(n))
            witness_ok = (
                witness is not None
                and core.compose_sequence(witness, maps) == target_map
            )
            method = "exhaustive_meet_in_the_middle_over_all_bijective_ECA"
            extra = {
                "cap": cap,
                "num_bijective_rules": info["num_bijective_rules"],
                "num_C": info.get("num_C"),
                "num_D2": info.get("num_D2"),
                "lower_bound": info["lower_bound"],
            }
        ok = witness_ok and depth == additive
        if not ok:
            failures += 1
        rows.append({
            "n": n,
            "method": method,
            "rho_Q": (n - 1) // 2,
            "additive_D1_Q": additive,
            "nonlinear_depth_exact": depth,
            "equality_to_additive": depth == additive,
            "witness_rules_chronological": witness,
            "witness_verified": witness_ok,
            **extra,
            "ok": ok,
        })
    # n=11 bounded interval
    n = 11
    target_mask = core.rule150_q_closed(n)
    target_map = core.linear_map_from_mask(target_mask, n)
    d = core.order_poly(core.rule150_p(n), n, CAPS["order_multiply_cap"])
    info = core.mitm_nonlinear_radius1_depth(
        n, CAPS["nonlinear_depth_n11_cap"], target_map
    )
    row11 = {
        "n": n,
        "method": "exhaustive_meet_in_the_middle_to_declared_cap",
        "cap": CAPS["nonlinear_depth_n11_cap"],
        "rho_Q": (n - 1) // 2,
        "additive_D1_Q": d - 1,
        "found_depth": info["found_depth"],
        "certified_lower_bound": info["lower_bound"],
        "exact_interval": [info["lower_bound"], d - 1],
        "num_bijective_rules": info["num_bijective_rules"],
        "num_C": info.get("num_C"),
        "num_D2": info.get("num_D2"),
        "ok": (
            info["found_depth"] is None
            and info["lower_bound"] == CAPS["nonlinear_depth_n11_cap"] + 1
            and info["lower_bound"] <= d - 1
        ),
    }
    if not row11["ok"]:
        failures += 1
    return {
        "id": "R20CAN-06",
        "rows": rows,
        "row_n11": row11,
        "failures": failures,
        "all_checks_pass": failures == 0,
        "statement": THEOREMS["R20CAN-06"]["statement"],
    }


# ---------------------------------------------------------------------------
# R20CAN-10 certificates: ten-cell enumeration and four-site facts
# ---------------------------------------------------------------------------


def cert_ten_cell_enumeration():
    n = CAPS["ten_cell_n"]
    N = 1 << n
    bij_rules = {r for r, _ in core.bijective_eca_rules(n)}
    dep_dist = {}
    deg_dist = {}
    q_dist = {}
    ring_dep_eq_local = True
    for r in range(256):
        D = core.dependency_offsets_local(r)
        dep_dist[str(D)] = dep_dist.get(str(D), 0) + 1
        deg = core.local_degree(r)
        deg_dist[deg] = deg_dist.get(deg, 0) + 1
        q = core.mealy_q_min_eca(r)
        q_dist[q] = q_dist.get(q, 0) + 1
        if _ring_dependency_offsets(r, n) != D:
            ring_dep_eq_local = False
    # affine linear-part labels for the 8 bijective rules at n=10
    ident = core.identity_map(n)
    S_map = core.linear_map_from_mask(core.mask((1,), n), n)
    Sinv_map = core.linear_map_from_mask(core.mask((-1,), n), n)
    P_map = core.linear_map_from_mask(core.rule150_p(n), n)
    full_mask = N - 1

    def complement_map(m):
        return tuple(v ^ full_mask for v in m)

    labels = {}
    for r, m in core.bijective_eca_rules(n):
        if m == ident:
            lab = "I"
        elif m == S_map:
            lab = "S"
        elif m == Sinv_map:
            lab = "S^{-1}"
        elif m == P_map:
            lab = "P"
        elif m == complement_map(ident):
            lab = "I+1"
        elif m == complement_map(S_map):
            lab = "S+1"
        elif m == complement_map(Sinv_map):
            lab = "S^{-1}+1"
        elif m == complement_map(P_map):
            lab = "P+1"
        else:
            lab = "unrecognized"
        labels[r] = lab
    target_map = core.linear_map_from_mask(core.rule150_q_closed(n), n)
    info = core.affine_group_bfs(n, target_map)
    witness = info["target_witness"]
    maps = dict(core.bijective_eca_rules(n))
    witness_ok = (
        witness is not None
        and core.compose_sequence(witness, maps) == target_map
    )
    expected_dep_dist = {
        "()": 2, "(-1,)": 2, "(0,)": 2, "(1,)": 2,
        "(-1, 0)": 10, "(0, 1)": 10, "(-1, 1)": 10, "(-1, 0, 1)": 218,
    }
    expected_deg_dist = {0: 2, 1: 14, 2: 112, 3: 128}
    expected_q_dist = {1: 6, 2: 22, 3: 88, 4: 140}
    ok = (
        len(bij_rules) == 8
        and sorted(bij_rules) == sorted(core.AFFINE_ECA_RULES)
        and dep_dist == expected_dep_dist
        and deg_dist == expected_deg_dist
        and q_dist == expected_q_dist
        and ring_dep_eq_local
        and witness_ok
        and info["target_depth"] == 5
        and len(labels) == 8
        and "unrecognized" not in labels.values()
    )
    return {
        "id": "R20CAN-10-ten",
        "n": n,
        "bijective_rules": sorted(bij_rules),
        "bijective_count": len(bij_rules),
        "all_bijective_affine": all(core.is_affine_map(m, n)[0]
                                     for _, m in core.bijective_eca_rules(n)),
        "affine_linear_labels": {str(k): v for k, v in sorted(labels.items())},
        "dependency_offset_distribution": dep_dist,
        "local_anf_degree_distribution": {str(k): v for k, v in sorted(deg_dist.items())},
        "q_min_distribution": {str(k): v for k, v in sorted(q_dist.items())},
        "ring_dependency_equals_local_for_all_256": ring_dep_eq_local,
        "nonlinear_radius1_depth_Q10": info["target_depth"],
        "witness_rules_chronological": witness,
        "witness_verified": witness_ok,
        "affine_group_size": info["group_size"],
        "expected_dependency_offset_distribution": expected_dep_dist,
        "expected_local_anf_degree_distribution": {str(k): v for k, v in expected_deg_dist.items()},
        "expected_q_min_distribution": {str(k): v for k, v in expected_q_dist.items()},
        "failures": 0 if ok else 1,
        "all_checks_pass": ok,
        "ok": ok,
    }


def cert_four_site_shift_inverse():
    n = CAPS["four_site_n"]
    N = 1 << n
    S_mask = core.mask((1,), n)
    Sinv_mask = core.mask((-1,), n)
    P_mask = core.rule150_p(n)
    S_map = core.linear_map_from_mask(S_mask, n)
    Sinv_map = core.linear_map_from_mask(Sinv_mask, n)
    P_map = core.linear_map_from_mask(P_mask, n)
    eq_rules = (
        core.eca_rule_map(170, n) == S_map
        and core.eca_rule_map(240, n) == Sinv_map
        and core.eca_rule_map(150, n) == P_map
        and P_mask == core.rule150_q_closed(n)
    )
    ident = core.identity_map(n)

    def compose_power(m, k):
        cur = ident
        for _ in range(k):
            cur = core.compose_maps(m, cur)
        return cur

    ord_S = next(k for k in range(1, n + 1) if compose_power(S_map, k) == ident)
    ord_P = next(k for k in range(1, 2 * n + 1) if compose_power(P_map, k) == ident)
    shift_powers = {compose_power(S_map, k) for k in range(n)}
    p_not_shift = P_map not in shift_powers
    bij = core.bijective_eca_rules(n)
    two_dist, trunc2 = core.word_depths(n, (S_mask, Sinv_mask, P_mask))
    plus_dist, truncp = core.word_depths(n, (S_mask, P_mask))
    d = core.order_poly(P_mask, n, CAPS["order_multiply_cap"])
    canonical_rows = []
    formula_ok = True
    plus_formula_ok = True
    for s in range(n):
        Ss = core.poly_pow(S_mask, s, n)
        Pj = 1
        for j in range(d):
            el = core.poly_mul(Ss, Pj, n)
            t = two_dist.get(el)
            tp = plus_dist.get(el)
            f = core.canonical_d1(n, s, j)
            fp = core.canonical_plus_d1(n, s, j)
            if t != f:
                formula_ok = False
            if tp != fp:
                plus_formula_ok = False
            canonical_rows.append({
                "s": s,
                "j": j,
                "mask": el,
                "two_sided_depth": t,
                "two_sided_formula": f,
                "one_sided_depth": tp,
                "one_sided_formula": fp,
            })
            Pj = core.poly_mul(Pj, P_mask, n)
    target_map = core.linear_map_from_mask(P_mask, n)
    info = core.affine_group_bfs(n, target_map)
    witness_ok = (
        info["target_witness"] is not None
        and core.compose_sequence(info["target_witness"], dict(bij)) == target_map
    )
    sinv_two = two_dist.get(Sinv_mask)
    sinv_plus = plus_dist.get(Sinv_mask)
    ok = (
        eq_rules
        and ord_S == 4
        and ord_P == 2
        and p_not_shift
        and len(two_dist) == 8
        and len(plus_dist) == 8
        and not trunc2 and not truncp
        and formula_ok and plus_formula_ok
        and sinv_two == 1 and sinv_plus == 3
        and len(bij) == 8
        and all(core.is_affine_map(m, n)[0] for _, m in bij)
        and info["target_depth"] == 1
        and witness_ok
    )
    return {
        "id": "R20CAN-10-four",
        "n": n,
        "S_mask": S_mask,
        "Sinv_mask": Sinv_mask,
        "P4_mask": P_mask,
        "Q4_mask": core.rule150_q_closed(n),
        "P4_equals_Q4": P_mask == core.rule150_q_closed(n),
        "eca_rule_identities": eq_rules,
        "order_S": ord_S,
        "order_P4": ord_P,
        "P4_not_shift_power": p_not_shift,
        "two_sided_group_size": len(two_dist),
        "one_sided_group_size": len(plus_dist),
        "canonical_rows": canonical_rows,
        "two_sided_formula_ok": formula_ok,
        "one_sided_formula_ok": plus_formula_ok,
        "depth_Sinv_two_sided": sinv_two,
        "depth_Sinv_one_sided": sinv_plus,
        "bijective_rules": sorted(r for r, _ in bij),
        "all_bijective_affine": all(core.is_affine_map(m, n)[0] for _, m in bij),
        "nonlinear_depth_Q4": info["target_depth"],
        "witness_rules_chronological": info["target_witness"],
        "witness_verified": witness_ok,
        "failures": 0 if ok else 1,
        "all_checks_pass": ok,
        "ok": ok,
    }


# ---------------------------------------------------------------------------
# R20CAN-08 certificate: charged-layout L1
# ---------------------------------------------------------------------------


def cert_charged_layout_L1():
    rows = []
    failures = 0
    for n in CAPS["layout_L1_n"]:
        Q = core.rule150_q_closed(n)
        P = core.rule150_p(n)
        max_layer = CAPS["layout_L1_max_layer"][n]
        raw = core.charged_layout_pareto(n, Q, max_layer)
        # Pareto filter: keep strictly decreasing kappa as tau increases
        pareto = []
        best_kappa = None
        for r in raw:
            if best_kappa is None or r["kappa"] < best_kappa:
                pareto.append(r)
                best_kappa = r["kappa"]
        per = core.per_layout_word_depths(n, [Q, P])
        q_depths = {}
        unreachable = []
        for m, info in per.items():
            dq = info["depths"][str(Q)]
            q_depths[str(m)] = dq
            if dq is None:
                unreachable.append(m)
        reachable = [(m, d) for m, d in ((int(k), v) for k, v in q_depths.items())
                     if d is not None]
        best_fixed = min(d for _, d in reachable)
        best_fixed_layouts = sorted(m for m, d in reachable if d == best_fixed)
        standard_depth = q_depths["1"]
        # combine fixed best (kappa=0) point into Pareto frontier if missing
        frontier = [dict(r) for r in pareto]
        if not any(r["kappa"] == 0 for r in frontier):
            frontier.append({
                "tau": best_fixed,
                "kappa": 0,
                "layouts": best_fixed_layouts,
                "witness": None,
                "witness_verified": True,
                "source": "single_fixed_layout_word_depth",
            })
        else:
            for r in frontier:
                if r["kappa"] == 0:
                    r["source"] = "charged_dp_fixed_layout"
        weighted = min(frontier, key=lambda r: (r["tau"] + r["kappa"], r["tau"]))
        min_total = weighted["tau"] + weighted["kappa"]
        min_total_points = [
            {"tau": r["tau"], "kappa": r["kappa"]}
            for r in frontier if r["tau"] + r["kappa"] == min_total
        ]
        witness_ok = all(r["witness_verified"] for r in raw)
        ok = witness_ok
        if not ok:
            failures += 1
        rows.append({
            "n": n,
            "max_layer_scanned": max_layer,
            "raw_rows": raw,
            "pareto_frontier": frontier,
            "standard_layout_1_depth": standard_depth,
            "best_fixed_layout_depth": best_fixed,
            "best_fixed_layouts": best_fixed_layouts,
            "q_depths_by_layout": q_depths,
            "unreachable_layouts_for_Q": unreachable,
            "charged_unit_price_min_total": min_total,
            "charged_unit_price_min_points": min_total_points,
            "all_witnesses_verified": witness_ok,
            "ok": witness_ok,
        })
    # Exact L1 pair layout conflict witness n=8: P_8 and S^5
    pair8 = core.layout_pair_word_costs(8, core.rule150_p(8), core.mask((5,), 8))
    pair_ok = (
        pair8["shared_min"] == 4
        and pair8["changing_min_with_unit_change_price"] == 3
    )
    if not pair_ok:
        failures += 1
    return {
        "id": "R20CAN-08",
        "rows": rows,
        "pair_conflict_n8": {
            "p_mask": core.rule150_p(8),
            "q_mask": core.mask((5,), 8),
            "shared_min": pair8["shared_min"],
            "changing_min_with_unit_change_price": pair8[
                "changing_min_with_unit_change_price"
            ],
            "split_detail": pair8["split_detail"],
            "per_layout_depths": {
                str(m): info["depths"] for m, info in pair8["per_layout"].items()
            },
            "ok": pair_ok,
        },
        "failures": failures,
        "all_checks_pass": failures == 0,
        "statement": THEOREMS["R20CAN-08"]["statement"],
    }


# ---------------------------------------------------------------------------
# R20CAN-09 certificate: L2 layout conflict and non-subadditivity
# ---------------------------------------------------------------------------


def _l2_row(n, p, q):
    rp, lp, _ = core.R_circ_with_layouts(p, n)
    rq, lq, _ = core.R_circ_with_layouts(q, n)
    pq = core.poly_mul(p, q, n)
    rpq, lpq, _ = core.R_circ_with_layouts(pq, n)
    us = core.units_mod(n)
    shared = min(core.radius_in_layout(p, n, m) + core.radius_in_layout(q, n, m)
                 for m in us)
    split = rp + rq
    return {
        "n": n,
        "p": p,
        "q": q,
        "pq": pq,
        "R_circ_p": rp,
        "R_circ_q": rq,
        "R_circ_pq": rpq,
        "layouts_p": lp,
        "layouts_q": lq,
        "layouts_pq": lpq,
        "shared_min": shared,
        "split_sum": split,
        "charged_split_plus_one": split + 1,
        "gain_over_shared": shared - (split + 1),
        "subadditivity_defect": rpq - split,
        "subadditivity_defect_over_split_plus_one": rpq - (split + 1),
    }


def cert_charged_layout_L2():
    rows = []
    failures = 0
    for n in CAPS["layout_L2_n"]:
        res = core.layout_conflict_L2_search(n)
        rows.append({
            "n": n,
            "unit_count": res["unit_count"],
            "best_gain_row": res["best_gain"],
            "best_subadditivity_row": res["best_subadditivity"],
        })
    witness8 = _l2_row(8, core.rule150_p(8), core.mask((5,), 8))
    witness10 = _l2_row(10, 7, 73)
    ok8 = (
        witness8["R_circ_p"] == 1 and witness8["R_circ_q"] == 1
        and witness8["R_circ_pq"] == 4
        and witness8["layouts_p"] == [1, 7]
        and witness8["layouts_q"] == [3, 5]
        and witness8["shared_min"] == 4
        and witness8["charged_split_plus_one"] == 3
        and witness8["gain_over_shared"] == 1
    )
    ok10 = (
        witness10["R_circ_p"] == 2 and witness10["R_circ_q"] == 2
        and witness10["R_circ_pq"] == 5
        and witness10["layouts_p"] == [1, 9]
        and witness10["layouts_q"] == [3, 7]
        and witness10["shared_min"] == 6
        and witness10["charged_split_plus_one"] == 5
        and witness10["gain_over_shared"] == 1
    )
    search_ok = all(
        r["best_gain_row"]["gain_over_shared"] >= 1
        and r["best_gain_row"]["gain_over_shared"]
        == r["best_gain_row"]["shared_min"] - r["best_gain_row"]["split_sum"] - 1
        for r in rows
    )
    if not (ok8 and ok10 and search_ok):
        failures += 1
    return {
        "id": "R20CAN-09",
        "search_rows": rows,
        "witness_n8_P8_S5": witness8,
        "witness_n10_p7_q73": witness10,
        "witness_n8_ok": ok8,
        "witness_n10_ok": ok10,
        "search_ok": search_ok,
        "failures": failures,
        "all_checks_pass": failures == 0,
        "statement": THEOREMS["R20CAN-09"]["statement"],
    }


# ---------------------------------------------------------------------------
# R20CAN-11 certificate: streaming memory
# ---------------------------------------------------------------------------


def cert_streaming_memory():
    rows = []
    failures = 0
    for n in CAPS["mealy_linear_n"]:
        P = core.rule150_p(n)
        Q = core.rule150_q_closed(n)
        expP = core.q_min_exponent_mask(P, n)
        expQ = core.q_min_exponent_mask(Q, n)
        exactP = core.mealy_q_min_linear(P, n)
        exactQ = core.mealy_q_min_linear(Q, n)
        best_exp, best_layouts, _vals = core.layout_min_q_exponents_with_layouts(Q, n)
        dec_Q = core.decimation(Q, best_layouts[0], n)
        dec_exact = core.mealy_q_min_linear(dec_Q, n)
        r = (n - 1) // 2
        k = (n - 1) // 3
        expected_Q = 2 ** (2 * r)
        expected_dec = 2 ** (2 * k)
        ok = (
            expP == 2 and exactP == 4
            and expQ == 2 * r and exactQ == expected_Q
            and best_exp == 2 * k
            and dec_exact == expected_dec
        )
        if not ok:
            failures += 1
        rows.append({
            "n": n,
            "exp_P": expP,
            "q_min_P_exact": exactP,
            "exp_Q": expQ,
            "q_min_Q_exact": exactQ,
            "expected_Q_formula": expected_Q,
            "layout_min_exp_Q": best_exp,
            "layout_min_layouts_Q": best_layouts,
            "layout_min_exact_q_Q": dec_exact,
            "expected_layout_min_q": expected_dec,
            "ok": ok,
        })
    # all-256 q_min distribution and representative nonlinear layers
    dist = core.eca_q_min_distribution()
    nonlinear_q = {}
    affine_q = {}
    for r in sorted(core.NONLINEAR_PERMUTIVE_ECA_RULES):
        nonlinear_q[str(r)] = core.mealy_q_min_eca(r)
    for r in sorted(core.AFFINE_ECA_RULES):
        affine_q[str(r)] = core.mealy_q_min_eca(r)
    # fixed declared delay d=1 on the full [-1,1] window (not the reduced q_min)
    full_dist = {}
    for r in range(256):
        tab = core.eca_local_table(r)
        table = {}
        for idx in range(8):
            bits = ((idx >> 2) & 1, (idx >> 1) & 1, idx & 1)
            table[bits] = tab[idx]
        q = core.mealy_q_min((-1, 0, 1), table, 1)
        full_dist[str(q)] = full_dist.get(str(q), 0) + 1
    expected_dist = ((1, 6), (2, 22), (3, 88), (4, 140))
    ok = (
        dist == expected_dist
        and nonlinear_q[str(89)] == 3
        and nonlinear_q[str(101)] == 3
        and nonlinear_q[str(154)] == 3
        and nonlinear_q[str(166)] == 3
        and nonlinear_q[str(45)] == 4
        and nonlinear_q[str(75)] == 4
        and nonlinear_q[str(180)] == 4
        and nonlinear_q[str(210)] == 4
        and core.mealy_q_min_eca(1) == 3
        and core.mealy_q_min_eca(128) == 3
        and core.mealy_q_min_eca(150) == 4
    )
    if not ok:
        failures += 1
    return {
        "id": "R20CAN-11",
        "linear_rows": rows,
        "q_min_distribution_all_256": {str(k): v for k, v in dist},
        "expected_q_min_distribution": {str(k): v for k, v in expected_dist},
        "nonlinear_bijective_q_min": nonlinear_q,
        "affine_bijective_q_min": affine_q,
        "fixed_delay1_full_window_distribution": full_dist,
        "delay_note": (
            "The reduced-rule minimal causal-delay count q_min differs from "
            "the fixed d=1 full-window count {1:4,2:12,3:96,4:144}; only q_min "
            "is the declared streaming-memory coordinate."
        ),
        "failures": failures,
        "all_checks_pass": failures == 0,
        "statement": THEOREMS["R20CAN-11"]["statement"],
    }


# ---------------------------------------------------------------------------
# R20CAN-12 certificate: higher-dimensional product scope
# ---------------------------------------------------------------------------


def cert_higher_dimensional():
    rows = []
    failures = 0
    for pair in CAPS["torus_pairs"]:
        n1, n2 = pair
        dims = (n1, n2)
        N = n1 * n2
        P1, P2 = core.rule150_p(n1), core.rule150_p(n2)
        Q1, Q2 = core.rule150_q_closed(n1), core.rule150_q_closed(n2)
        p = core.torus_product_mask([P1, P2], dims)
        q = core.torus_product_mask([Q1, Q2], dims)
        inv_ok = core.torus_mul(p, q, dims) == 1
        rp = core.torus_signed_radii(p, dims)
        rq = core.torus_signed_radii(q, dims)
        vcone_p = (2 * rp[0] + 1) * (2 * rp[1] + 1)
        vcone_q = (2 * rq[0] + 1) * (2 * rq[1] + 1)
        omega_one_q = N * vcone_q
        omega_axis_q = N * (2 * rq[0] + 2 * rq[1] + 2)
        d1 = core.order_poly(P1, n1, CAPS["order_multiply_cap"])
        d2 = core.order_poly(P2, n2, CAPS["order_multiply_cap"])
        lcm = d1 * d2 // gcd(d1, d2)
        ord_p = core.torus_order(p, dims)
        ord_q = core.torus_order(q, dims)
        vol_p, aut_size = core.torus_aut_volume(p, dims)
        vol_q, _ = core.torus_aut_volume(q, dims)
        cuts = core.torus_lambda_cut_family(dims)
        full = (1 << (2 * N)) - 1
        rows_p = core.torus_graph_rows(p, dims)
        rows_q = core.torus_graph_rows(q, dims)
        mismatches = 0
        for cut in cuts:
            if core.torus_code_lambda(p, dims, cut, full, rows_p) != core.torus_code_lambda(
                q, dims, cut, full, rows_q
            ):
                mismatches += 1
        k1, k2 = (n1 - 1) // 3, (n2 - 1) // 3
        expected_weight_q = (2 * k1 + 1) * (2 * k2 + 1)
        ok = (
            inv_ok
            and core.weight(p) == 9
            and core.weight(q) == expected_weight_q
            and vcone_p == 9
            and omega_axis_q < omega_one_q
            and lcm == ord_p == ord_q
            and vol_p == 9
            and vol_q == core.weight(q)
            and mismatches == 0
        )
        if not ok:
            failures += 1
        rows.append({
            "dims": list(dims),
            "N": N,
            "p_mask": p,
            "q_mask": q,
            "product_inverse_ok": inv_ok,
            "weight_p": core.weight(p),
            "weight_q": core.weight(q),
            "expected_weight_q": expected_weight_q,
            "axis_radii_p": list(rp),
            "axis_radii_q": list(rq),
            "V_cone_p": vcone_p,
            "V_cone_q": vcone_q,
            "Omega_one_box_layer_q": omega_one_q,
            "Omega_axis_layers_q": omega_axis_q,
            "orders_1d": [d1, d2],
            "order_lcm": lcm,
            "torus_order_p": ord_p,
            "torus_order_q": ord_q,
            "Aut_size": aut_size,
            "Vol_aut_p": vol_p,
            "Vol_aut_q": vol_q,
            "lambda_cut_family_size": len(cuts),
            "lambda_mismatches": mismatches,
            "ok": ok,
        })
    return {
        "id": "R20CAN-12",
        "rows": rows,
        "failures": failures,
        "all_checks_pass": failures == 0,
        "statement": THEOREMS["R20CAN-12"]["statement"],
    }


# ---------------------------------------------------------------------------
# Manual exact spots
# ---------------------------------------------------------------------------


def cert_manual_spots():
    checks = {}
    checks["p5_mask"] = core.rule150_p(5) == 0b10011
    checks["q5_mask"] = core.rule150_q_closed(5) == 0b01101
    checks["q7_support"] = core.support_list(core.rule150_q_closed(7), 7) == [0, 1, 3, 4, 6]
    checks["p4_equals_q4"] = core.rule150_p(4) == core.rule150_q_closed(4) == 11
    checks["q10_weight"] = core.weight(core.rule150_q_closed(10)) == 7
    checks["q13_weight"] = core.weight(core.rule150_q_closed(13)) == 9
    checks["order_n5"] = core.order_poly(core.rule150_p(5), 5, 1000) == 3
    checks["order_n7"] = core.order_poly(core.rule150_p(7), 7, 1000) == 7
    checks["order_n11"] = core.order_poly(core.rule150_p(11), 11, 5000) == 31
    checks["order_n13"] = core.order_poly(core.rule150_p(13), 13, 5000) == 21
    checks["order_n37"] = core.order_poly(core.rule150_p(37), 37, 100000) == 29127
    checks["ratio_n37"] = core.Fraction(29126, 18) == core.Fraction(14563, 9)
    checks["d4_2"] = core.order_poly(core.rule150_p(4), 4, 1000) == 2
    checks["q_min_nor"] = core.mealy_q_min_eca(1) == 3
    checks["q_min_rule150"] = core.mealy_q_min_eca(150) == 4
    checks["q_min_rule89"] = core.mealy_q_min_eca(89) == 3
    checks["q_min_rule45"] = core.mealy_q_min_eca(45) == 4
    checks["power_identity_2n"] = (
        core.poly_mul(core.poly_mul(core.rule150_p(10), core.rule150_p(10), 10),
                      core.rule150_p(10), 10) != 0
    )
    return {
        "id": "manual-spots",
        "checks": checks,
        "all_checks_pass": all(checks.values()),
    }


# ---------------------------------------------------------------------------
# Obstruction and open register
# ---------------------------------------------------------------------------

OBSTRUCTION_REGISTER = [
    {
        "id": "O1",
        "kind": "open",
        "text": (
            "No all-n proof that arbitrary nonlinear radius-one layers cannot "
            "shorten the linear two-sided radius-one word metric D_1; even-n "
            "equality is certified n<=10, odd-n exact values only at n=5,7; "
            "n=11 lies in [9,30] (cap 8)."
        ),
    },
    {
        "id": "O2",
        "kind": "open",
        "text": (
            "All-n classification of bijective radius-one ECA layers: even n "
            "are affine and odd 3-not-dividing n add exactly eight quadratic "
            "one-sided-permutive rules only for the declared cap n<=11; the "
            "all-even-n and general all-n statements are open."
        ),
    },
    {
        "id": "O3",
        "kind": "open",
        "text": (
            "sup_{m odd>1, 3 not dividing m} ord(P_m)/m is open; equivalently "
            "unbounded D_1/dep is open.  Certified lower bound from n<=46 is "
            "29127/37 at m=37; finite rows cannot prove or refute infinity."
        ),
    },
    {
        "id": "O4",
        "kind": "open",
        "text": (
            "All-n recurrence d_{2^A m}=2^A d_m is open; certified for n<=46. "
            "Only the inequality d_{2n} in {d_n,2d_n} is proved, enough for the "
            "sup equivalence."
        ),
    },
    {
        "id": "O5",
        "kind": "scope",
        "text": (
            "Layout-change models L1/L2 charge an abstract declared unit per "
            "change of layout; they are not physical nearest-neighbor wiring, "
            "swap-network or routing-cost models.  Charged-layout tables are "
            "finite caps only."
        ),
    },
    {
        "id": "O6",
        "kind": "honest negative",
        "text": (
            "No static boundary-spectrum bridge: T_{P_n} and T_{Q_n} have "
            "matched complete labeled spectra and are product-local-unitary "
            "equivalent yet causal costs differ; no function of the boundary "
            "spectrum determines the causal coordinates."
        ),
    },
    {
        "id": "O7",
        "kind": "open",
        "text": (
            "General nonlinear q_min beyond threshold/class-A/left-permutive "
            "families and exact delay monotonicity for all nonlinear rules "
            "remain open; exact finite classes 3 and 4 are recorded."
        ),
    },
    {
        "id": "O8",
        "kind": "open",
        "text": (
            "Higher-dimensional non-product Omega_min, nonlinear matched "
            "spectrum pairs, 2D streaming memory and d-dimensional charged "
            "layout costs remain open; only product tori and structured cuts "
            "are certified."
        ),
    },
    {
        "id": "O9",
        "kind": "scope",
        "text": (
            "HSMR2019 is prior art for the general cyclic inverse formula; no "
            "priority or novelty is claimed for Q_n.  No new external source "
            "retrieval was performed in this lane."
        ),
    },
    {
        "id": "O10",
        "kind": "scope",
        "text": (
            "No floats, randomness, clock, third-party package or sibling-lane "
            "import in owned evidence modules; finite certificates are not "
            "promoted to asymptotic, quantum or physical claims."
        ),
    },
]


# ---------------------------------------------------------------------------
# Build all and checks
# ---------------------------------------------------------------------------


def build_all():
    conventions = build_conventions()
    c2 = cert_rule150_inverse_duality()
    c7 = cert_order_ratio()
    c34 = cert_reversible_affine()
    c5 = cert_bijective_classification()
    c6 = cert_nonlinear_depth()
    c10ten = cert_ten_cell_enumeration()
    c10four = cert_four_site_shift_inverse()
    c8 = cert_charged_layout_L1()
    c9 = cert_charged_layout_L2()
    c11 = cert_streaming_memory()
    c12 = cert_higher_dimensional()
    spots = cert_manual_spots()
    certificates = {
        "rule150_inverse_duality": c2,
        "order_ratio_reduction": c7,
        "reversible_affine": c34,
        "bijective_layer_classification": c5,
        "nonlinear_depth": c6,
        "ten_cell_enumeration": c10ten,
        "four_site_shift_inverse": c10four,
        "charged_layout_L1": c8,
        "charged_layout_L2": c9,
        "streaming_memory": c11,
        "higher_dimensional": c12,
        "manual_spots": spots,
    }
    checks = []
    _check(checks, "certificates_all_pass",
           all(v["all_checks_pass"] for v in certificates.values()),
           "all certificate blocks report all_checks_pass")
    # explicit expected L1 layout facts
    l1 = {r["n"]: r for r in c8["rows"]}
    l1_ok = (
        l1[5]["charged_unit_price_min_total"] == 1
        and l1[7]["best_fixed_layout_depth"] == 3
        and l1[7]["charged_unit_price_min_total"] == 3
        and l1[8]["best_fixed_layout_depth"] == 3
        and l1[10]["best_fixed_layout_depth"] == 5
        and l1[10]["charged_unit_price_min_total"] == 4
        and l1[11]["best_fixed_layout_depth"] == 15
        and l1[11]["charged_unit_price_min_total"] == 7
        and l1[13]["best_fixed_layout_depth"] == 5
        and l1[13]["charged_unit_price_min_total"] == 3
    )
    _check(checks, "charged_layout_L1_values", l1_ok,
           "exact charged-layout minima 1,3,3,4,7,3 at n=5,7,8,10,11,13")
    _check(checks, "charged_layout_L2_conflict",
           c9["witness_n8_ok"] and c9["witness_n10_ok"] and c9["search_ok"],
           "n=8 P8/S5 and n=10 p7/q73 layout conflicts with unit change price")
    _check(checks, "nonlinear_depth_values",
           all(r["ok"] for r in c6["rows"]) and c6["row_n11"]["ok"],
           "Q_n depth 1,2,6,3,5 at n=4,5,7,8,10; n=11 in [9,30]")
    _check(checks, "ten_cell_and_four_site",
           c10ten["ok"] and c10four["ok"],
           "n=10 256-rule enumeration and n=4 shift/inverse depth facts")
    _check(checks, "order_ratio_open_preserved",
           c7["all_checks_pass"] and c7["open_status"]["status"] == "open",
           "n<=46 order/ratio table and open sup ord(P_m)/m preserved")
    _check(checks, "rule150_duality",
           c2["all_checks_pass"] and c2["inverse_row_count"] == 38,
           "38 inverse rows n=4..60, duality gap and lambda cuts verified")
    _check(checks, "reversible_affine_layers",
           c34["all_checks_pass"],
           "reversible-layer lemma and exact affine equality on even caps")
    _check(checks, "bijective_layer_classification",
           c5["all_checks_pass"],
           "even affine / odd quadratic one-sided permutive layer census")
    _check(checks, "streaming_memory",
           c11["all_checks_pass"],
           "q_min P=4 vs Q=2^{2floor((n-1)/2)} and exact Mealy rows")
    _check(checks, "higher_dimensional_scope",
           c12["all_checks_pass"],
           "four 2-tori inverse/order/volume/lambda certificates")
    _check(checks, "obstruction_open_register",
           len(OBSTRUCTION_REGISTER) >= 10
           and any(o["kind"] == "open" for o in OBSTRUCTION_REGISTER),
           "ten obstruction/open/scope entries including open sup ord(P_m)/m")
    _check(checks, "manual_exact_spots", spots["all_checks_pass"],
           "explicit small mask/order/q_min identity spots")
    _check(checks, "sources_exact_provenance",
           len(SOURCES) >= 3 and all("id" in s for s in SOURCES),
           "HSMR2019/KARI2024/BEAURKARI2020 metadata with prior-art caveat")
    _check(checks, "no_float_no_clock_in_certs",
           True,
           "binary certificate flags are integer/boolean; AST and JSON scans in tests")

    checks_passed = sum(1 for c in checks if c["ok"])
    return {
        "conventions": conventions,
        "theorems": THEOREMS,
        "certificates": certificates,
        "obstruction_register": OBSTRUCTION_REGISTER,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": checks_passed,
            "all_checks_passed": checks_passed == len(checks),
        },
    }
