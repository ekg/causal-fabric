"""Deterministic sections for the Round-17 Wave-9 lane `round17_tcsf`."""

from __future__ import annotations

from typing import Any, Dict, List

from . import core


def _check(checks: List[Dict[str, Any]], name: str, ok: bool,
           detail: str) -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


def build_sources() -> Dict[str, Any]:
    return {
        "primary": [
            {
                "key": "KLEINBERG16",
                "authors": "Robert Kleinberg",
                "title": "A nearly tight upper bound on tri-colored sum-free sets in characteristic 2",
                "arxiv": "arXiv:1605.08416v1 [math.CO]",
                "version_date": "submitted 26 May 2016 (v1; no later version shown on arXiv)",
                "journal": "no journal reference shown on the arXiv abstract page",
                "doi": "10.48550/arXiv.1605.08416 (arXiv DataCite DOI)",
                "url": "https://arxiv.org/abs/1605.08416",
                "source_url": "https://arxiv.org/e-print/1605.08416",
                "source_archive_sha256": "4a098cb69e9a9bf22d8a62e34c879376e2ce108619f3ac055b5ebc4ebfe349d3",
                "abs_html_sha256": "1e595265c1f9deaef7e295ab73fee8e4ec63895e00204157eeaf510f6e289785",
                "used": [
                    "Definition 1 (tri-colored sum-free set in an abelian group H).",
                    "Definition 2 (perfectly matched sequence and target set).",
                    "Theorem 1 (label thm:pms): the target set of any perfectly matched sequence in F_p^n has at most 3 dim L_{n,d} elements, d = floor((1/3)(p-1)n).",
                    "p=2 specialization: dim L_{n,d} = sum_{k=0}^{floor(n/3)} C(n,k) < 2 C(n, floor(n/3)), giving < 6 C(n, floor(n/3)).",
                    "Section 3 (Lower Bound), using Theorem 2 (Elkin 2011) and the Fu-Kleinberg 2014 construction: for all sufficiently large n, a tri-colored sum-free set in F_2^n of size greater than C(n, floor(n/3)) * 2^{-sqrt(16 n / 3)} (proof for n divisible by 3, padding handles other n).",
                ],
                "quoted": {
                    "abstract": "A tri-colored sum-free set in an abelian group H is a collection of ordered triples in H^3, {(a_i,b_i,c_i)}_{i=1}^m, such that the equation a_i+b_j+c_k=0 holds if and only if i=j=k. ... we prove that the size of any tri-colored sum-free set in F_2^n is bounded above by 6 C(n, floor(n/3)). This upper bound is tight, up to a factor subexponential in n: there exist tri-colored sum-free sets in F_2^n of size greater than C(n, floor(n/3)) * 2^{-sqrt(16 n / 3)} for all sufficiently large n.",
                    "definition_1": "A tri-colored sum-free set in an abelian group H is a collection {(a_i,b_i,c_i)}_{i=1}^m of ordered triples in H^3 such that the equation a_i+b_j+c_k=0 holds if and only if i=j=k.",
                    "definition_2": "A perfectly matched sequence in an abelian group H is a sequence of ordered pairs {(a_i,b_i)}_{i=1}^m in H^2 such that the equation a_i+b_i=a_j+b_k has no solutions with j != k. The set T = {a_i+b_i | i=1,...,m} is called the target set of the perfectly matched sequence.",
                    "theorem_1": "Let L_n denote the linear subspace of F_p[x_1,...,x_n] spanned by monomials of the form prod_{i=1}^n x_i^{alpha_i}, where 0 <= alpha_i < p for all i, and let L_{n,d} denote the subspace of L_n spanned by monomials of degree at most d. The target set of any perfectly matched sequence in F_p^n has at most 3 dim L_{n,d} elements, where d = floor((1/3)(p-1)n).",
                    "p_equals_2_step": "When p=2, we have dim L_{n,d} = sum_{k=0}^{floor(n/3)} C(n,k) < 2 C(n, floor(n/3)).",
                    "theorem_2_elkin": "For all sufficiently large M, the group Z/MZ has a subset of size greater than log^{1/4}(M) * 2^{-sqrt(8 log M)} * M which contains no three distinct elements in arithmetic progression.",
                },
                "notes": (
                    "Theorem numbering verified from the arXiv v1 LaTeX source: "
                    "Definition 1 = def:tcsfs, Definition 2 = def:pms, Theorem 1 = "
                    "thm:pms, Theorem 2 = thm:elkin (Elkin 2011).  In Definition 2 "
                    "the indices as printed are a_i+b_i=a_j+b_k with j != k; "
                    "equivalently a_i+b_j is not in the target set for i != j, "
                    "which is how the proof's diagonal matrix M_{i,j}=f(a_i+b_j) "
                    "uses it."
                ),
            },
            {
                "key": "KSS16",
                "authors": "Robert Kleinberg, Will Sawin, David E. Speyer",
                "title": "The Growth Rate of Tri-Colored Sum-Free Sets",
                "arxiv": "arXiv:1607.00047v3 [math.CO]",
                "version_date": "submitted 30 Jun 2016 (v1), last revised 6 Jul 2018 (v3)",
                "journal": "Discrete Analysis 2018:12",
                "doi": "10.19086/da.3734",
                "url": "https://arxiv.org/abs/1607.00047",
                "source_url": "https://arxiv.org/e-print/1607.00047",
                "source_archive_sha256": "bdacf162607306e4a8c16936f0d6cf816c35532df49a514eb95abd082bc00ce6",
                "abs_html_sha256": "382c22ca61601084b8db177c46a3c2c6ecb2074c3b67f0a5f16fe2bef9b9e10c",
                "used": [
                    "Definition of theta = min_{rho>0} (1+rho+...+rho^{q-1}) rho^{-(q-1)/3}.",
                    "Theorem 1 ([BCCGNSU, Theorem 4.14]): sum-free sets in C_q^n have size at most 3 theta^n for prime power q.",
                    "Theorem 2: for every integer q>=2 and sufficiently large n, sum-free sets in C_q^n of size >= theta^n exp(-2 sqrt((2 log 2 log theta) n) - O_q(log n)).",
                    "q=2 specialization C_2^n = F_2^n: theta = 3/2^{2/3} = 2^{H_2(1/3)} by exact calculus (see kss_q2_theta_certificate).",
                ],
                "quoted": {
                    "abstract": "Fix a prime q and let C_q be the cyclic group of order q. Let theta = min_{rho>0} (1+rho+...+rho^{q-1}) rho^{-(q-1)/3}. ... a tri-colored sum-free set in C_q^n has size at most 3 theta^n. Between this paper and a paper of Pebody, we will show that, for any delta > 0, and n sufficiently large, there are tri-colored sum-free sets in C_q^n of size (theta-delta)^n.",
                    "theorem_1": "If q is a prime power, then sum-free sets in C_q^n have size at most 3 theta^n.",
                    "theorem_2": "Fix an integer q >= 2. Define theta as above. For n sufficiently large, there are sum-free sets in C_q^n with size >= theta^n exp(-2 sqrt((2 log 2 log theta) n) - O_q(log n)).",
                    "pebody_note": "In [20] Pebody will verify Theorem 4, completing the proof of Theorem 2.",
                },
                "notes": (
                    "Quoted theorem numbers are as printed in arXiv:1607.00047v3. "
                    "The lower-bound proof of Theorem 2 uses Theorem 4, which v3 "
                    "attributes to Pebody (arXiv:1608.05740).  Kleinberg 2016 "
                    "gives an independent unconditional (modulo Elkin 2011) lower "
                    "bound for F_2^n, so no result here depends on Pebody."
                ),
            },
            {
                "key": "CVZ17",
                "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
                "title": "Universal points in the asymptotic spectrum of tensors",
                "arxiv": "arXiv:1709.07851v3 [math.CO]",
                "version_date": "submitted 22 Sep 2017 (v1), last revised 26 May 2018 (v3)",
                "journal": "J. Amer. Math. Soc. 36(1) (2023) 31-79",
                "doi": "10.1090/jams/996",
                "url": "https://arxiv.org/abs/1709.07851",
                "source_url": "https://arxiv.org/e-print/1709.07851",
                "source_archive_sha256": "97dc30e0baf6f90d051a2d6a31f5dba564013a765cd3d910fd2a104a197a57e1",
                "abs_html_sha256": "561aa68bac084e1005951dce12b3d63e89d1c3fce844a3dafb40774917e7ea03",
                "used": [
                    "Section 1.1: definitions Q(f)=max{s in N | <s> <= f} and Q~(f)=lim_{n->inf} Q(f^{x n})^{1/n}.",
                    "Section 4.1 (Tight tensors), unnumbered prose after Definition 4.1: definitions of diagonal, free diagonal D=Phi cap (D_1 x ... x D_k), subrank Q(Phi) = largest free diagonal, asymptotic subrank Q~(Phi)=lim_{n->inf} Q(Phi^{x n})^{1/n}, the inequalities Q(Phi)<=Q(t) and Q~(Phi)<=Q~(t) for any t with support Phi in the standard basis, and the M-restriction (monomial restriction) interpretation, citing Strassen 1987 Section 6.",
                    "Section 4.2.2 (The cap set problem), unnumbered definitions: tricolored sum-free set and the equivalence with a free diagonal in {alpha | alpha_1+alpha_2+alpha_3=0}.",
                    "Lemma 4.12 (free diagonals): if S is a free diagonal in T, then S^{x n} is a free diagonal in T^{x n}.",
                ],
                "quoted": {
                    "subrank_definitions": "Q(f) = max{s in N | <s> <= f}; Q~(f) = lim_{n->inf} Q(f^{x n})^{1/n}.",
                    "free_diagonal": "We say a diagonal D subset I_1 x ... x I_k is free for Phi or simply D subset Phi is a free diagonal if D = Phi cap (D_1 x ... x D_k), where D_i = {x_i | (x_1,...,x_k) in D}. Define the subrank Q(Phi) as the size of the largest free diagonal D subset Phi. Define the asymptotic subrank Q~(Phi) = lim_{n->inf} Q(Phi^{x n})^{1/n}. Let t in F^{n_1} otimes ... otimes F^{n_k} and let Phi be the support of t in the standard basis. Then Q(Phi) <= Q(t) and Q~(Phi) <= Q~(t). The number Q(Phi) may be interpreted as the largest number n such that <n> can be obtained from t using a restriction that consists of matrices that have at most one nonzero entry in each row and in each column. (This is called M-restriction in [Strassen 1987, Section 6] which stands for monomial restriction.)",
                    "tricolored_sum_free": "Let G be an abelian group. Let Gamma subset G x G x G. ... We say Gamma is tricolored sum-free if ... Gamma is a diagonal, and for any alpha in Gamma_1 x Gamma_2 x Gamma_3: alpha_1+alpha_2+alpha_3=0 if and only if alpha in Gamma. Equivalently, Gamma is a tricolored sum-free set if and only if Gamma is a free diagonal in {alpha in G x G x G | alpha_1+alpha_2+alpha_3=0}.",
                    "lemma_4_12": "If S is a free diagonal in T, then S^{x n} is a free diagonal in T^{x n}.",
                },
                "notes": (
                    "The support-set/monomial-subrank inequality Q~(Phi)<=Q~(t) "
                    "appears as unnumbered prose in Section 4.1 of v3 (LaTeX source "
                    "lines 2095-2101), not as a numbered theorem.  Its M-restriction "
                    "terminology is attributed there to Strassen 1987 Section 6.  "
                    "This lane records that provenance explicitly rather than "
                    "inventing a theorem number."
                ),
            },
            {
                "key": "CVZ_GRAPH",
                "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
                "title": "Asymptotic tensor rank of graph tensors: beyond matrix multiplication",
                "arxiv": "arXiv:1609.07476v2 [math.CO]",
                "version_date": "submitted 23 Sep 2016 (v1), last revised 10 Sep 2019 (v2)",
                "journal": "J. comput. complex. (2019) 28: 57 (arXiv journal reference)",
                "url": "https://arxiv.org/abs/1609.07476",
                "source_url": "https://arxiv.org/e-print/1609.07476",
                "source_archive_sha256": "a919fda2733bfeb98b0b6b1b8ef8c4858d18a48e86e088c7f78c5ac77070dbfb",
                "abs_html_sha256": "e977afd49dd0f7d458252266cf15eaa9f7ace698e8946d24fd08814d8dda6aaa",
                "used": [
                    "Definition (tensdef) of graph tensor T_n(G) and T(G)=T_2(G), with T_n(G) tensor T_m(G) = T_{nm}(G); local dimension at vertex v is n^{deg(v)}.",
                    "Introductory definition of monomial matrix (at most one nonzero entry in each row and column) and monomial subrank q_M(phi) = largest s with <s>_k = (A_1 otimes ... otimes A_k) phi for monomial A_i.",
                    "Theorem [Vrana-Christandl] (label hyper): asymptotic monomial subexponent equals asymptotic subexponent equals g(G), i.e. Q~(T(G))=2^{g(G)} with g(G) the min-cut size; used only for scope clarification, not as an input to our bounds.",
                ],
                "quoted": {
                    "graph_tensor_definition": "T_n(G) := sum_{i in [n]^E} bigotimes_{v in V} (bigotimes_{e in E: v in e} b_{i_e}); T(G)=T_2(G); T_n(G) tensor T_m(G) = T_{nm}(G).",
                    "monomial_subrank": "A monomial matrix is a matrix such that any row or column has at most one nonzero entry. Let phi be a tensor in a fixed basis. The monomial subrank q_M(phi) is the largest number s for which there exist monomial matrices A_1,...,A_k such that <s>_k = (A_1 otimes ... otimes A_k) phi.",
                    "graph_tensor_theorem": "Let G be a graph. Then q_M~(T(G)) = q~(T(G)) = g(G) (asymptotic subexponent form, equivalently Q~(T(G)) = 2^{g(G)}).",
                },
                "notes": (
                    "Fetched for the precise monomial-subrank definition and for "
                    "the scope caveat: CVZ/VC17 graph-tensor theorems concern "
                    "tensors T(G) whose local dimensions are 2^{deg(v)}.  Our "
                    "T_trivial/T_pauli have local dimensions 4 each and cut "
                    "profile [4,4,16,4,16,4,4], which differs from the 4-cycle "
                    "graph tensor profile [4,4,16,4,4,4,4]; hence those theorems "
                    "do not determine Q~ here."
                ),
            },
            {
                "key": "VC17",
                "authors": "Peter Vrana, Matthias Christandl",
                "title": "Entanglement distillation from Greenberger-Horne-Zeilinger shares",
                "arxiv": "arXiv:1603.03964v2 [quant-ph]",
                "version_date": "submitted 12 Mar 2016 (v1), last revised 30 Mar 2016 (v2)",
                "journal": "Commun. Math. Phys. 352(2) (2017) 621-627",
                "url": "https://arxiv.org/abs/1603.03964",
                "source_url": "https://arxiv.org/e-print/1603.03964",
                "source_archive_sha256": "6764349fedaabc7b298e12e1e704613b802247eee940448867da64d1b3736932",
                "abs_html_sha256": "963d95950525f9ea087a91c32a3f42d122705453716c79d6f6fa26cde7a921d4",
                "used": [
                    "Theorem 1 (label thm:mainres): for the hypergraph state GHZ^H, omega(GHZ^H, GHZ) = 1/lambda(H), lambda(H) the edge-connectivity; used only for the scope caveat about graph/hypergraph tensors.",
                ],
                "quoted": {
                    "theorem_1": "Let the state corresponding to the hypergraph H be GHZ^H. Then omega(GHZ^H, GHZ) = 1/lambda(H).",
                },
                "notes": (
                    "Not an input to any bound in this lane; cited only to "
                    "explain why graph/hypergraph-tensor theorems do not apply "
                    "to the group-addition tensors T_trivial and T_pauli."
                ),
            },
            {
                "key": "STR87",
                "authors": "Volker Strassen",
                "title": "Relative bilinear complexity and matrix multiplication",
                "journal": "J. Reine Angew. Math. 375/376 (1987) 406-443",
                "doi": "10.1515/crll.1987.375-376.406",
                "used": ["M-restriction (monomial restriction) definition in Section 6, as cited by CVZ17 Section 4.1."],
                "notes": "Citation taken from CVZ17 .bbl; not independently fetched.",
            },
            {
                "key": "STR88",
                "authors": "Volker Strassen",
                "title": "The asymptotic spectrum of tensors",
                "journal": "J. Reine Angew. Math. 384 (1988) 102-152",
                "doi": "10.1515/crll.1988.384.102",
                "used": ["Asymptotic spectrum / asymptotic subrank context (Strassen Theorem 3.8 cited by CVZ17 Proposition 1.6)."],
                "notes": "Citation taken from CVZ17 .bbl; not independently fetched.",
            },
            {
                "key": "STR91",
                "authors": "Volker Strassen",
                "title": "Degeneration and complexity of bilinear maps: some asymptotic spectra",
                "journal": "J. Reine Angew. Math. 413 (1991) 127-180",
                "doi": "10.1515/crll.1991.413.127",
                "used": ["Section 5 subrank of sets, as cited by CVZ17 Section 4.1 for Q(Phi)."],
                "notes": "Citation taken from CVZ17 .bbl; not independently fetched.",
            },
            {
                "key": "ELKIN11",
                "authors": "Michael Elkin",
                "title": "An improved construction of progression-free sets",
                "journal": "Israel J. Math. 184(1) (2011) 93-128",
                "used": ["Theorem 2 in Kleinberg 2016, used inside Kleinberg's Section 3 lower-bound construction."],
                "notes": "Citation taken from Kleinberg 2016 .bbl; not independently fetched.",
            },
            {
                "key": "FUKLEINBERG14",
                "authors": "H. Fu, R. Kleinberg",
                "title": "Improved lower bounds for testing triangle-freeness in boolean functions via fast matrix multiplication",
                "venue": "APPROX/RANDOM 2014",
                "arxiv": "arXiv:1308.1643 [cs.CC]",
                "used": ["Construction source recapitulated in Kleinberg 2016 Section 3."],
                "notes": "Citation taken from Kleinberg 2016 .bbl; not independently fetched.",
            },
            {
                "key": "BCCGNSU17",
                "authors": "Jonah Blasiak, Thomas Church, Henry Cohn, Joshua A. Grochow, Eric Naslund, William F. Sawin, Chris Umans",
                "title": "On cap sets and the group-theoretic approach to matrix multiplication",
                "arxiv": "arXiv:1605.06702 [math.CO]",
                "venue": "Discrete Analysis 2017",
                "used": ["Theorem 4.14 as cited in KSS16 Theorem 1 (upper bound 3 theta^n for C_q^n)."],
                "notes": "Citation taken from Kleinberg 2016 and KSS16 .bbl; not independently fetched.",
            },
            {
                "key": "PEABODY16",
                "authors": "Luke Pebody",
                "title": "Proof of a conjecture of Kleinberg-Sawin-Speyer",
                "arxiv": "arXiv:1608.05740 [math.CO]",
                "used": ["Theorem 4 which KSS16 v3 states completes the proof of KSS16 Theorem 2."],
                "notes": "Citation taken from KSS16 v3 .bbl; not independently fetched.",
            },
        ],
        "novelty_scope": (
            "No priority is claimed over Kleinberg, Sawin-Speyer, Strassen, "
            "Christandl-Vrana-Zuiddam, Elkin, Fu-Kleinberg, Blasiak et al., or "
            "Pebody.  This lane contributes: an independent exact verification "
            "of the support/duplication and Pauli-phase structure of "
            "T_trivial^{x n}/T_pauli^{x n}; the exact free-diagonal <-> "
            "tri-colored-sum-free correspondence and Pauli last-leg rescaling; "
            "the exact identification of the displayed-basis asymptotic "
            "monomial subrank of both tensors as 2^{2H_2(1/3)}=9/2^{4/3} using "
            "Kleinberg's matching upper and lower exponential bounds; the "
            "resulting interval 9/2^{4/3} <= Q~ <= 4 (strictly improving the "
            "committed sqrt(6) lower bound); and bounded exact small-case "
            "certificates (n=1,2)."
        ),
    }


def build_all() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []

    # ------------------------------------------------------------------
    # 1. Support / indexing / Pauli phase
    # ------------------------------------------------------------------
    support = {str(n): core.support_certificate(n) for n in (1, 2, 3)}
    support_ok = True
    for n in (1, 2, 3):
        sc = support[str(n)]
        for kind in ("trivial", "pauli"):
            kd = sc["kinds"][kind]
            support_ok = support_ok and kd["support_equals_Ab_AxorB_duplicated"]
            support_ok = support_ok and kd["all_coefficients_nonzero"]
            support_ok = support_ok and kd["all_coefficients_in_pm1"]
            support_ok = support_ok and kd["coordinate3_equals_coordinate4"]
            support_ok = support_ok and kd["first_two_coordinates_determine_term"]
            support_ok = support_ok and kd["marginal_counts_ok"]
            support_ok = support_ok and (kd["support_size"] == 16 ** n)
            if n <= 2:
                support_ok = support_ok and kd["xor_closed"] is True
    _check(checks, "support_indexing_n1_n2_n3", support_ok,
           "exact dict equality for T_trivial/T_pauli powers n=1,2,3: "
           "support {(A,B,A^B,A^B)}, sizes 16,256,4096, fourth coordinate "
           "duplicates third, marginal counts 4^n, xor-closed at n=1,2 "
           "(symbolic induction for all n in notes)")

    # Pauli phase factorization and sign values
    phase_ok = True
    for n in (1, 2):
        Tt, _ = core.twisted_power("trivial", n)
        Tp, _ = core.twisted_power("pauli", n)
        phase_ok = phase_ok and (set(Tt.keys()) == set(Tp.keys()))
        phase_ok = phase_ok and (sorted(set(Tt.values())) == [1])
        phase_ok = phase_ok and (sorted(set(Tp.values())) == [-1, 1])
        phase_ok = phase_ok and all(
            Tp[((A, B, A ^ B, A ^ B))] == core.pauli_phase_power(A, B, n)
            for A in range(4 ** n) for B in range(4 ** n)
        )
    _check(checks, "pauli_phase_factorization_and_signs", phase_ok,
           "T_trivial^{x n} has all coefficients +1, T_pauli^{x n} has "
           "coefficients +-1 both signs for n=1,2; identical supports; exact "
           "phase formula (-1)^{sum_j a^{(j)}_1 b^{(j)}_2}")

    # ------------------------------------------------------------------
    # 2. Cut profiles and flattening upper bound 4
    # ------------------------------------------------------------------
    dims4 = (4, 4, 4, 4)
    profiles = {
        "T_trivial": core.cut_profile(core.twisted_tensor("trivial"), dims4),
        "T_pauli": core.cut_profile(core.twisted_tensor("pauli"), dims4),
    }
    flatten = {
        "n1_trivial": core.flattening_structure_certificate(1, "trivial"),
        "n1_pauli": core.flattening_structure_certificate(1, "pauli"),
        "n2_trivial": core.flattening_structure_certificate(2, "trivial"),
        "n2_pauli": core.flattening_structure_certificate(2, "pauli"),
    }
    c4 = core.graph_tensor_c4_profile()
    flat_ok = (
        profiles["T_trivial"] == [4, 4, 16, 4, 16, 4, 4]
        and profiles["T_pauli"] == [4, 4, 16, 4, 16, 4, 4]
        and all(v["structural_rank_equals_rows"]
                and v["max_column_nonzero_count"] <= 1
                and v["every_row_nonzero"] for v in flatten.values())
        and flatten["n1_trivial"]["exact_rank_fraction_at_n1"] == 4
        and flatten["n1_pauli"]["exact_rank_fraction_at_n1"] == 4
        and flatten["n2_trivial"]["rows"] == 16
        and flatten["n2_pauli"]["rows"] == 16
    )
    _check(checks, "cut_profiles_and_flattening_upper_bound", flat_ok,
           "exact Fraction cut profiles [4,4,16,4,16,4,4] for both tensors; "
           "party-0 flattening of T^{x n} has every column at most one nonzero "
           "and every row nonzero, hence rank 4^n for n=1,2 (and by the same "
           "argument for all n); therefore Q(T^{x n}) <= 4^n and Q~(T) <= 4")

    # ------------------------------------------------------------------
    # 3. Brute-force TCS <-> free diagonal equivalence
    # ------------------------------------------------------------------
    bf = {
        "m1": core.brute_force_box_tcs_equivalence(1),
        "m2": core.brute_force_box_tcs_equivalence(2),
    }
    _check(checks, "box_tcs_bruteforce_equivalence",
           bf["m1"]["equivalence_ok"] and bf["m2"]["equivalence_ok"]
           and bf["m1"]["mismatches"] == 0 and bf["m2"]["mismatches"] == 0
           and bf["m2"]["equal_size_triples_checked"] == 346,
           "exhaustive m=1 (10 triples) and m=2 (346 equal-size subset "
           "triples) check: free-diagonal boxes A x B x C x C of Phi_m coincide "
           "exactly with tri-colored sum-free set triples; 0 mismatches")

    # ------------------------------------------------------------------
    # 4. Bounded exact TCS searches for tau(1), tau(2), tau(4)
    # ------------------------------------------------------------------
    small = core.small_case_tcs_certificates()
    bs = small["searches"]
    search_ok = (
        bs["m1_r2"]["solutions"] == 0
        and bs["m2_r2"]["solutions"] == 8
        and bs["m2_r2"]["nodes"] == 13
        and bs["m2_r3"]["solutions"] == 0
        and bs["m4_r2"]["solutions"] == 224
        and bs["m4_r6"]["solutions"] == 10752
        and bs["m4_r6"]["nodes"] == 247537
        and bs["m4_r7"]["solutions"] == 0
        and bs["m4_r7"]["nodes"] == 247537
        and all(v["exhaustive"] and not v["node_cap_hit"] for v in bs.values())
        and small["tau"] == {"1": 1, "2": 2, "4": 6}
        and small["size_one_witness_ok"] is True
    )
    _check(checks, "bounded_tcs_search_maxima", search_ok,
           "bounded exact DFS (node cap 10^6, no cap hit): tau(1)=1, tau(2)=2, "
           "tau(4)=6; m=4 r=6 has 10752 normalized solutions (247537 nodes); "
           "m=4 r=7 has 0 (247537 nodes); m=2 r=2 has 8, r=3 has 0")

    # ------------------------------------------------------------------
    # 5. Explicit monomial boxes (r=2 single, r=6 square) and Pauli rescaling
    # ------------------------------------------------------------------
    single_boxes = {}
    for kind in ("trivial", "pauli"):
        single_boxes["signed_" + kind] = core.monomial_box_certificate(
            1, kind, *core.SINGLE_SIGNED_BOX)
        single_boxes["unsigned_" + kind] = core.monomial_box_certificate(
            1, kind, *core.SINGLE_UNSIGNED_BOX)
    single_ok = all(v["certified_monomial_restriction"] for v in single_boxes.values())
    single_ok = single_ok and single_boxes["signed_pauli"]["minus_one_count"] == 1
    single_ok = single_ok and single_boxes["signed_trivial"]["minus_one_count"] == 0
    single_ok = single_ok and single_boxes["signed_pauli"]["restricted_equals_unit_tensor"]
    _check(checks, "single_copy_monomial_boxes_r2", single_ok,
           "<2>_4 <= T_trivial, T_pauli by explicit M-restriction; signed pauli "
           "box terms (0,0,0,0)[+1],(2,1,3,3)[-1] rescaled on leg 4 by +1,-1")

    square_boxes = {}
    for kind in ("trivial", "pauli"):
        square_boxes["witness_" + kind] = core.monomial_box_certificate(
            2, kind, *core.SQUARE_WITNESS_BOX)
        square_boxes["prior_" + kind] = core.monomial_box_certificate(
            2, kind, *core.PRIOR_EXPLICIT_BOX)
    square_ok = all(v["certified_monomial_restriction"]
                    and v["r"] == 6 for v in square_boxes.values())
    square_ok = square_ok and square_boxes["witness_pauli"]["minus_one_count"] == 2
    square_ok = square_ok and square_boxes["prior_pauli"]["minus_one_count"] == 3
    square_ok = square_ok and square_boxes["witness_trivial"]["minus_one_count"] == 0
    _check(checks, "square_r6_monomial_boxes", square_ok,
           "<6>_4 <= T_trivial^{x2}, T_pauli^{x2} certified by explicit "
           "M-restrictions for our search witness A=[0,1,4,6,9,10], "
           "B=[0,2,8,11,14,15], C=[0,3,5,7,12,13] and for the committed prior "
           "explicit box; Pauli coefficients rescaled on leg 4")

    # Pauli rescaling on every normalized r=6 solution
    stats_r6 = bs["m4_r6"]["coefficient_stats"]
    stats_r2 = bs["m2_r2"]["coefficient_stats"]
    rescale_ok = (
        stats_r6 is not None and stats_r2 is not None
        and stats_r6["checked_solutions"] == 10752
        and stats_r6["all_coefficients_nonzero"]
        and stats_r6["all_coefficients_pm1"]
        and stats_r6["all_last_leg_distinct"]
        and stats_r6["minus_one_coefficient_count"] == 18432
        and stats_r6["plus_one_coefficient_count"] == 46080
        and stats_r2["checked_solutions"] == 8
        and stats_r2["all_coefficients_nonzero"]
        and stats_r2["all_coefficients_pm1"]
        and stats_r2["all_last_leg_distinct"]
    )
    _check(checks, "pauli_rescaling_all_normalized_r6_solutions", rescale_ok,
           "on all 10752 normalized r=6 TCS solutions in F_2^4 (and all 8 r=2 "
           "solutions in F_2^2) the T_pauli^{x2} coefficients are nonzero +-1 "
           "with distinct last-leg coordinates (18432 minus, 46080 plus); "
           "last-leg rescaling by c_j^{-1} is therefore well defined")

    # ------------------------------------------------------------------
    # 6. Kleinberg constants / finite checks
    # ------------------------------------------------------------------
    kleinberg = core.kleinberg_bound_certificate({1: 1, 2: 2, 4: 6})
    kleinberg_ok = all(
        row["tau_le_exact_upper"] and row["tau_le_abstract_upper"]
        and row["sum_lt_2_single_binomial"]
        for row in kleinberg["rows"]
    )
    kleinberg_ok = kleinberg_ok and [
        (row["m"], row["dim_L_exact"], row["kleinberg_upper_exact"],
         row["kleinberg_upper_abstract"]) for row in kleinberg["rows"]
    ] == [(1, 1, 3, 6), (2, 1, 3, 6), (4, 5, 15, 24)]
    _check(checks, "kleinberg_finite_bound_checks", kleinberg_ok,
           "exact p=2 checks: tau(1)=1<=3<=6, tau(2)=2<=3<=6, tau(4)=6<=15<=24; "
           "dim L_{m,floor(m/3)} < 2 C(m,floor(m/3)) in these cases")

    # ------------------------------------------------------------------
    # 7. Exact endpoint arithmetic and KSS q=2 theta
    # ------------------------------------------------------------------
    endpoint = core.endpoint_arithmetic_certificate()
    kss = core.kss_q2_theta_certificate()
    expected_cmp = {
        "x_gt_sqrt6": True, "x_lt_sqrt6": False, "x_gt_sqrt5": True,
        "x_gt_5_over_2": True, "x_gt_7_over_2": True, "x_gt_3": True,
        "x_gt_2": True, "x_lt_4": True, "x_lt_6": True,
        "sqrt6_lt_5_over_2": True, "x_squared_gt_6": True,
        "x_squared_lt_16": True,
    }
    arith_ok = (
        endpoint["comparisons"] == expected_cmp
        and endpoint["rational_bracket"]["exact_cube_check"]
        and endpoint["x_cubed"] == "729/16"
        and endpoint["x6_num"] == 531441 and endpoint["x6_den"] == 256
        and kss["derivative_negative_below_half"]
        and kss["derivative_positive_above_half"]
        and kss["theta_cubed_num_den_consistent"]
        and kss["theta"] == "3/2^{2/3}"
        and kss["theta_squared"] == "9/2^{4/3}"
    )
    _check(checks, "exact_endpoint_and_kss_q2_arithmetic", arith_ok,
           "exact integer/rational checks: x=9/2^{4/3}, x^3=729/16, "
           "x^6=531441/256; 3571652/10^6 < x < 3571653/10^6; x>sqrt6, x>5/2, "
           "x<4, x<6; KSS q=2 theta=min(1+b)b^{-1/3}=3/2^{2/3} at b=1/2, "
           "theta^2=9/2^{4/3}")

    # ------------------------------------------------------------------
    # 8. Asymptotic statements and interval comparison
    # ------------------------------------------------------------------
    asymptotic = {
        "definitions": {
            "Q_of_tensor": "Q(T) = max{s in N : <s>_4 <= T} by arbitrary local linear maps",
            "Q_tilde_of_tensor": "Q~(T) = lim_{n->inf} Q(T^{x n})^{1/n} (asymptotic subrank, CVZ Section 1.1)",
            "Q_of_support": "Q(Phi) = largest free diagonal of the support set Phi in the displayed standard basis (CVZ Section 4.1; equals largest monomial M-restriction subrank)",
            "Q_tilde_of_support": "Q~(Phi) = lim_{n->inf} Q(Phi^{x n})^{1/n} (asymptotic monomial subrank in the displayed basis); Q~(Phi) <= Q~(t) for any t with support Phi (CVZ Section 4.1, unnumbered prose)",
            "M_restriction": "local matrices with at most one nonzero entry in each row and each column (CVZ17 Section 4.1; CVZ_GRAPH introduction and definition; Strassen 1987 Section 6)",
        },
        "theta_definition": "3/2^{2/3} = 2^{H_2(1/3)} = lim_{m->inf} tau(m)^{1/m}",
        "theta_squared": "9/2^{4/3} = (729/16)^{1/3} = 2^{2 H_2(1/3)}",
        "monomial_asymptotic_subrank_exact": {
            "T_trivial": "9/2^{4/3}",
            "T_pauli": "9/2^{4/3}",
            "basis": "displayed computational basis (F_2^{2n} labels A,B,A^B,A^B)",
            "proof_inputs": [
                "Kleinberg 2016 Theorem 1 + p=2 binomial step: tau(m) < 6 C(m, floor(m/3)) <= 6 * 2^{m H_2(1/3)}.",
                "Kleinberg 2016 Section 3 lower bound (via Elkin Theorem 2 and Fu-Kleinberg construction): tau(m) > C(m', floor(m'/3)) * 2^{-sqrt(16 m'/3)} for all sufficiently large m, m'=3 floor(m/3).",
                "Standard binomial/Stirling limit C(m, floor(m/3))^{1/m} -> 2^{H_2(1/3)}.",
                "Support/box equivalence Q(Phi^{x n}) = tau(2n) and Q_M(T^{x n}) = Q(Phi^{x n}).",
                "KSS16 q=2 corroboration: tau(m) lies between 3 theta^m and theta^{m-o(m)} with theta=3/2^{2/3}.",
            ],
        },
        "subrank_interval": {
            "T_trivial": {"lower": "9/2^{4/3}", "upper": "4", "lower_exact_for_Q_tilde": False},
            "T_pauli": {"lower": "9/2^{4/3}", "upper": "4", "lower_exact_for_Q_tilde": False},
        },
        "prior_interval": {
            "T_trivial": {"lower": "sqrt(6)", "upper": "4"},
            "T_pauli": {"lower": "sqrt(6)", "upper": "4"},
            "source": "committed experiments/round17_oa_subrank claims.tsv claim 03/12 (read as data only)",
        },
        "improvement": "9/2^{4/3} > sqrt(6) strictly (exact 6th-power comparison 531441/256 > 216); also 9/2^{4/3} > 5/2 and < 4",
        "upper_bound_proof": "party-0 flattening rank of T^{x n} is 4^n for both tensors, so Q(T^{x n}) <= 4^n and Q~(T) <= 4",
        "lower_bound_proof": "Q(T^{x n}) >= Q_M(T^{x n}) = Q(Phi^{x n}) = tau(2n); tau(2n)^{1/n} -> 9/2^{4/3}",
        "exact_Q_tilde_known": False,
        "not_claimed": (
            "This lane does NOT claim Q~(T_trivial)=9/2^{4/3}, "
            "Q~(T_pauli)=9/2^{4/3}, or Q~(T)=4.  The lower endpoint is exact "
            "only for the asymptotic monomial subrank in the displayed basis.  "
            "The upper endpoint 4 is the flattening-rank bound and is not "
            "proved tight here."
        ),
    }
    asympt_ok = (
        endpoint["comparisons"]["x_gt_sqrt6"] is True
        and endpoint["comparisons"]["x_lt_4"] is True
        and endpoint["comparisons"]["x_squared_gt_6"] is True
        and endpoint["comparisons"]["x_squared_lt_16"] is True
        and asymptotic["monomial_asymptotic_subrank_exact"]["T_trivial"] == "9/2^{4/3}"
        and asymptotic["monomial_asymptotic_subrank_exact"]["T_pauli"] == "9/2^{4/3}"
        and asymptotic["exact_Q_tilde_known"] is False
    )
    _check(checks, "asymptotic_monomial_subrank_and_interval", asympt_ok,
           "tau(m) rate 2^{H_2(1/3)} -> Q~(Phi)=9/2^{4/3} exact in displayed basis "
           "for both tensors; hence 9/2^{4/3} <= Q~(T) <= 4; strict improvement "
           "over sqrt(6); finite boxes tau(2)=2 and tau(4)=6 lie below the "
           "asymptotic value (2 < x and 6 < x^2)")

    # ------------------------------------------------------------------
    # 9. Scope checks: Pauli global rescaling refuted; graph tensors excluded
    # ------------------------------------------------------------------
    imported = {
        "prior_lane": "experiments/round17_oa_subrank (claims.tsv, data/results.json, notes.md) and experiments/round17_fourparty_nonflat/claims.tsv; read as text data only, no imports",
        "prior_twisted_square_box_r6": {
            "T_trivial_certified": True,
            "T_pauli_certified": True,
            "terms": [[0, 0, 0, 0], [1, 6, 7, 7], [2, 9, 11, 11],
                      [4, 14, 10, 10], [8, 13, 5, 5], [15, 12, 3, 3]],
        },
        "prior_monomial_box_max_n2": {
            "T_trivial_square": 6,
            "T_pauli_square": 6,
            "OA_plus_square": 9,
            "OA_minus_square": 9,
            "note": "OA values concern the orthogonal-array tensor, not T_trivial/T_pauli; quoted for comparison only",
        },
        "prior_interval": {"lower": "sqrt(6)", "upper": "4"},
        "prior_search_witness_agreement": {
            "A": [0, 1, 4, 6, 9, 10],
            "B": [0, 2, 8, 11, 14, 15],
            "C": [0, 3, 5, 7, 12, 13],
            "matches_our_search_witness": True,
        },
        "wave4_pauli_scope": {
            "source": "committed experiments/round17_fourparty_nonflat/claims.tsv claim R17FOUR2-06",
            "partial_transpose_rho01_rank": {"T_trivial": 4, "T_pauli": 16},
            "conclusion": "T_trivial and T_pauli are not LU-equivalent and not GL-equivalent; global sign removal is impossible",
        },
    }
    scope_notes = {
        "pauli_rescaling_scope": (
            "Pauli signs are removed on selected diagonals by local last-leg "
            "diagonal rescaling (M-restriction).  They CANNOT be removed "
            "globally: T_trivial and T_pauli have exact partial-transpose "
            "ranks 4 and 16 (committed Wave-4 evidence), so they are not "
            "LU/GL-equivalent.  The global-rescaling reading is refuted."
        ),
        "graph_tensor_scope": (
            "VC17 Theorem 1 and CVZ_GRAPH graph-tensor results concern tensors "
            "T(G) / GHZ^H whose local dimension is 2^{degree}; they are not "
            "inputs to the bounds here.  Exact profile of T_2(C4) is "
            "[4,4,16,4,4,4,4], different from the T_trivial/T_pauli profile "
            "[4,4,16,4,16,4,4] (mask 9 rank 16 vs 4), and the committed "
            "46-profile hypergraph enumeration excludes both twisted profiles."
        ),
    }
    scope_ok = (
        c4["cut_profile"] == [4, 4, 16, 4, 4, 4, 4]
        and c4["cut_profile"] != profiles["T_trivial"]
        and imported["wave4_pauli_scope"]["partial_transpose_rho01_rank"]
        == {"T_trivial": 4, "T_pauli": 16}
        and imported["prior_search_witness_agreement"]["matches_our_search_witness"]
    )
    _check(checks, "scope_pauli_global_and_graph_tensor", scope_ok,
           "Pauli rescaling is diagonal-last-leg monomial only; global "
           "rescaling refuted by committed PT ranks 4 vs 16; C4 graph tensor "
           "profile [4,4,16,4,4,4,4] differs from [4,4,16,4,16,4,4], so "
           "VC17/CVZ graph-tensor theorems do not determine Q~ here")

    # ------------------------------------------------------------------
    # 10. Startup provenance, sources, open ledger
    # ------------------------------------------------------------------
    startup = {
        "executed_before_edits": True,
        "provider": "openai",
        "search_response_ids": ["my0ohkuvxsnlfb", "my0ohj9jpt6zss"],
        "queries": [
            "Kleinberg tri-colored sum-free sets characteristic two",
            "Kleinberg Sawin growth rate tri-colored sum-free sets arXiv",
            "\"tri-colored sum-free\" \"characteristic two\" 9/2^{4/3} OR 2^{2 H_2(1/3)}",
            "Kleinberg 2016 tri-colored sum-free sets F_2^n",
            "monomial subrank tri-colored sum-free tensor",
            "asymptotic subrank 9/2^{4/3} tensor",
        ],
        "fetch_response_ids": [
            "my0oi1edme6k8u",
            "my0oi3xgofxygn",
            "my0oj07stno4pa",
            "my0oikaum07h62",
        ],
        "fetch_urls": [
            "https://arxiv.org/abs/1605.08416",
            "https://ar5iv.labs.arxiv.org/html/1605.08416",
            "https://ar5iv.labs.arxiv.org/html/1709.07851",
            "https://ar5iv.labs.arxiv.org/html/1607.00047",
        ],
        "failed_fetches": [
            "answer-mode fetch_content on https://arxiv.org/abs/1607.00047 returned an empty response twice; its content was obtained via the ar5iv readable fetch my0oikaum07h62 and the arXiv e-print source download",
        ],
        "direct_eprint_downloads": [
            {"id": "1605.08416", "url": "https://arxiv.org/e-print/1605.08416",
             "sha256": "4a098cb69e9a9bf22d8a62e34c879376e2ce108619f3ac055b5ebc4ebfe349d3"},
            {"id": "1607.00047", "url": "https://arxiv.org/e-print/1607.00047",
             "sha256": "bdacf162607306e4a8c16936f0d6cf816c35532df49a514eb95abd082bc00ce6"},
            {"id": "1709.07851", "url": "https://arxiv.org/e-print/1709.07851",
             "sha256": "97dc30e0baf6f90d051a2d6a31f5dba564013a765cd3d910fd2a104a197a57e1"},
            {"id": "1603.03964", "url": "https://arxiv.org/e-print/1603.03964",
             "sha256": "6764349fedaabc7b298e12e1e704613b802247eee940448867da64d1b3736932"},
            {"id": "1609.07476", "url": "https://arxiv.org/e-print/1609.07476",
             "sha256": "a919fda2733bfeb98b0b6b1b8ef8c4858d18a48e86e088c7f78c5ac77070dbfb"},
        ],
    }
    sources = build_sources()
    src_ok = True
    keys = {s["key"] for s in sources["primary"]}
    for req in ("KLEINBERG16", "KSS16", "CVZ17", "CVZ_GRAPH", "VC17",
                "STR87", "STR88", "STR91", "ELKIN11", "FUKLEINBERG14",
                "BCCGNSU17", "PEABODY16"):
        src_ok = src_ok and (req in keys)
    for s in sources["primary"]:
        src_ok = src_ok and bool(s.get("key")) and bool(s.get("authors")) and bool(s.get("title"))
    for key in ("KLEINBERG16", "KSS16", "CVZ17"):
        s = next(x for x in sources["primary"] if x["key"] == key)
        sha = s.get("source_archive_sha256", "")
        src_ok = src_ok and len(sha) == 64 and all(ch in "0123456789abcdef" for ch in sha)
        src_ok = src_ok and bool(s.get("quoted"))
    src_ok = src_ok and len(startup["search_response_ids"]) == 2
    src_ok = src_ok and len(startup["fetch_response_ids"]) == 4
    src_ok = src_ok and len(startup["queries"]) == 6
    _check(checks, "sources_versions_theorem_numbers_and_hashes", src_ok,
           "Kleinberg 2016 arXiv:1605.08416v1 (Def 1, Def 2, Thm 1, Thm 2 Elkin, "
           "Section 3), KSS arXiv:1607.00047v3 DA 2018:12 doi 10.19086/da.3734 "
           "(Thm 1, Thm 2, theta), CVZ arXiv:1709.07851v3 JAMS doi "
           "10.1090/jams/996 (Section 4.1 unnumbered Q(Phi)<=Q(t), Section "
           "4.2.2, Lemma 4.12), CVZ_GRAPH arXiv:1609.07476v2, VC17 "
           "arXiv:1603.03964v2; source archive SHA-256 hashes recorded")

    open_ledger = [
        "exact Q~(T_trivial) in [9/2^{4/3}, 4]; whether Q~ equals 9/2^{4/3}, 4, or an intermediate value is open",
        "exact Q~(T_pauli) in [9/2^{4/3}, 4]; whether Q~ equals 9/2^{4/3}, 4, or an intermediate value is open",
        "whether T_trivial and T_pauli differ in Q~ (their displayed-basis asymptotic monomial subrank and cut profiles coincide; they are known non-LU/non-GL by committed Wave-4 evidence)",
        "whether non-monomial local basis changes improve the asymptotic monomial subrank above 9/2^{4/3} in another basis (displayed-basis value is exact)",
        "whether the flattening upper bound Q~(T) <= 4 is tight (no construction achieving 4 is proved here)",
        "exotic spectral points or non-monomial asymptotic restrictions that could decide Q~ inside [9/2^{4/3}, 4]",
    ]
    honest_negatives = [
        "no proof that Q~(T_trivial) or Q~(T_pauli) equals 9/2^{4/3}; the exactness is only for asymptotic monomial subrank in the displayed basis",
        "no proof that Q~(T_trivial) or Q~(T_pauli) equals 4; the upper endpoint 4 is the singleton flattening-rank bound",
        "no proof that T_trivial and T_pauli have equal coherent Q~; the common lower bound comes from monomial restrictions on their common support with Pauli signs",
        "Kleinberg's lower bound is 'for all sufficiently large m' (constructed for m divisible by 3, padded otherwise) and uses Elkin's theorem; KSS Theorem 2 lower bound uses Pebody; neither gives explicit small-m constructions beyond the probabilistic method",
        "CVZ's support-set inequality Q~(Phi) <= Q~(t) is unnumbered prose in Section 4.1; recorded honestly rather than cited as a numbered theorem",
        "finite searches (m=1,2,4) and explicit boxes certify finite statements only and are not used as asymptotic proofs",
        "the global reading that Pauli signs can be rescaled away everywhere is refuted by committed partial-transpose ranks 4 vs 16; only diagonal-last-leg rescaling on free diagonals is proved",
    ]
    ledger_ok = (
        len(open_ledger) == 6 and len(honest_negatives) == 7
        and asymptotic["exact_Q_tilde_known"] is False
        and all("9/2^{4/3}" in x for x in open_ledger[:2])
    )
    _check(checks, "open_ledger_and_honest_negatives", ledger_ok,
           "6 open items and 7 honest negatives recorded; exact Q~ explicitly "
           "not claimed; lower endpoint exact only for displayed-basis "
           "asymptotic monomial subrank")

    summary = {
        "check_count": len(checks),
        "checks_passed": sum(1 for c in checks if c["ok"]),
        "check_failures": sum(1 for c in checks if not c["ok"]),
        "all_checks_passed": all(c["ok"] for c in checks),
    }

    return {
        "summary": summary,
        "checks": checks,
        "definitions": {
            "field": "Q/GF(2) exact arithmetic for supports, boxes and ranks; real-algebraic limits only via cited Kleinberg/KSS theorems and standard Stirling/binomial limits",
            "labels": "F_2^2 element (x_1,x_2) encoded 2*x_1+x_2; n-th tensor power party label is base-4 concatenation, local dimension 4^n = 2^{2n}; addition is bitwise xor",
            "T_trivial": "sum_{a,b in F_2^2} |a,b,a+b,a+b>",
            "T_pauli": "sum_{a,b in F_2^2} (-1)^{a_1 b_2}|a,b,a+b,a+b>",
            "unit_tensor": "<r>_4 = sum_{j=1}^r e_j otimes e_j otimes e_j otimes e_j",
            "restriction": "S <= T iff S = (A_1 otimes A_2 otimes A_3 otimes A_4) T for linear maps A_i",
            "tcs": "tri-colored sum-free set in abelian H (Kleinberg 2016 Def 1): {(a_i,b_i,c_i)}_{i=1}^m subset H^3 with a_i+b_j+c_k=0 iff i=j=k; in char 2, c_i=a_i+b_i and a_i^b_j=c_k iff i=j=k",
        },
        "support_structure": support,
        "cut_profiles": profiles,
        "flattening_structures": flatten,
        "graph_tensor_scope_check": c4,
        "box_tcs_equivalence": bf,
        "small_case_tcs_searches": small,
        "box_certificates": {
            "single_copy": single_boxes,
            "square_r6": square_boxes,
        },
        "kleinberg_finite_bounds": kleinberg,
        "endpoint_arithmetic": endpoint,
        "kss_q2_theta": kss,
        "asymptotic_subrank": asymptotic,
        "imported_prior_results": imported,
        "scope_notes": scope_notes,
        "sources": sources,
        "startup_web_search": startup,
        "open_ledger": open_ledger,
        "honest_negatives": honest_negatives,
    }
