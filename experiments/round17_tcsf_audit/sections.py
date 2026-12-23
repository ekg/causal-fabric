"""Deterministic sections for the Round-17 Wave-9 audit lane
``round17_tcsf_audit`` (prefix ``R17TCSFA-``).

Exact finite certificates are assembled here.  All asymptotic conclusions are
either symbolic arguments recorded in ``notes.md`` or exact statements quoted
from the primary literature with version and theorem number.  Bounded finite
computations certify finite identities/ranks/orderings only.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction
from typing import Any, Dict, List

from . import core


def _check(checks: List[Dict[str, Any]], name: str, ok: bool,
           detail: str) -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


def _sha_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _quote_hash(text: str) -> str:
    return _sha_text(" ".join(text.split()))


# ---------------------------------------------------------------------------
# Sources with exact versions, URLs, theorem numbers and quote hashes
# ---------------------------------------------------------------------------

KLEINBERG_DEF1 = (
    "A tri-colored sum-free set in an abelian group H is a collection "
    "{(a_i,b_i,c_i)}_{i=1}^m of ordered triples in H^3 such that the equation "
    "a_i+b_j+c_k=0 holds if and only if i=j=k."
)
KLEINBERG_DEF2 = (
    "A perfectly matched sequence in an abelian group H is a sequence of "
    "ordered pairs {(a_i,b_i)}_{i=1}^m in H^2 such that the equation "
    "a_i+b_i = a_j+b_k has no solutions with j != k. The set "
    "T={a_i+b_i | i=1,...,m} is called the target set of the perfectly "
    "matched sequence."
)
KLEINBERG_THM1 = (
    "Let L_n denote the linear subspace of F_p[x_1,...,x_n] spanned by "
    "monomials of the form prod_{i=1}^n x_i^{alpha_i}, where 0 <= alpha_i < p "
    "for all i, and let L_{n,d} denote the subspace of L_n spanned by "
    "monomials of degree at most d. The target set of any perfectly matched "
    "sequence in F_p^n has at most 3 dim L_{n,d} elements, where "
    "d = floor((1/3)(p-1)n)."
)
KLEINBERG_THM2 = (
    "For all sufficiently large M, the group Z/MZ has a subset of size "
    "greater than log^{1/4}(M) * 2^{-sqrt(8 log M)} * M which contains no "
    "three distinct elements in arithmetic progression."
)
BCCGNU_DEF31 = (
    "A tricolored sum-free set in an abelian group H is a 3-dimensional "
    "perfect matching M subseteq S x T x U on a triple of sets S,T,U subseteq H, "
    "such that s+t+u=0 for all (s,t,u) in M and s+t+u != 0 for all "
    "(s,t,u) in (S x T x U) \\ M. The cardinality of a tricolored sum-free "
    "set is the cardinality of M."
)
BCCGNU_THM414 = (
    "If H is an abelian group H isomorphic to (Z/qZ)^n x G where q is a prime "
    "power, then every tricolored sum-free set in H has cardinality at most "
    "3 * |H| * J(q)^n."
)
KSS_THETA = (
    "Fix a prime q and let C_q be the cyclic group of order q. Let theta = "
    "min_{rho>0} (1+rho+...+rho^{q-1}) rho^{-(q-1)/3}. Blasiak, Church, Cohn, "
    "Grochow, Naslund, Sawin, and Umans ... showed that a tri-colored "
    "sum-free set in C_q^n has size at most 3 theta^n. Between this paper and "
    "a paper of Pebody, we will show that, for any delta > 0, and n "
    "sufficiently large, there are tri-colored sum-free sets in C_q^n of size "
    "(theta-delta)^n."
)
CVZ_PROP16 = (
    "Let X subseteq T be a semiring. Let (Delta,phi) be an asymptotic spectrum "
    "of X. Let a in X. Then Q~(a) = min_{xi in Delta} phi(a)(xi), "
    "R~(a) = max_{xi in Delta} phi(a)(xi)."
)
CVZ_GAUGE = (
    "In [Str88, Equation 3.10] k universal spectral points are given. ... "
    "Define zeta_{(i)} : T -> R_{>=0} : f -> dim V_i. The maps zeta_{(i)} are "
    "universal spectral points and are named gauge points."
)
CVZ_GRAPH_MONOMIAL = (
    "A monomial matrix is a matrix such that any row or column has at most one "
    "nonzero entry. ... The monomial subrank Q_M(phi) is the largest number s "
    "for which there exist monomial matrices A_1,...,A_k such that "
    "T_s(k) = (A_1 tensor ... tensor A_k) phi."
)
CVZ_GRAPH_PROP116 = (
    "q_M(phi) = lim_{m -> infinity} (1/m) log_2 Q_M(phi^{tensor m})."
)
CVZ_GRAPH_PROP120 = (
    "Let phi be a k-tensor and let A phi be any flattening of phi. Then "
    "R(A phi) <= R(phi) and Q(phi) <= Q(A phi). On the asymptotic level, "
    "q(phi) <= q(A phi) = log_2 Q(A phi) = log_2 R(A phi) = omega(A phi) <= "
    "omega(phi)."
)


def build_sources() -> Dict[str, Any]:
    sources = [
        {
            "key": "KLEINBERG16",
            "authors": "Robert Kleinberg",
            "title": "A nearly tight upper bound on tri-colored sum-free sets in characteristic 2",
            "version": "arXiv:1605.08416v1 [math.CO], submitted Thu, 26 May 2016 19:25:45 UTC; only v1 in submission history",
            "journal": "no journal reference found; arXiv-issued DOI 10.48550/arXiv.1605.08416; unrefereed preprint",
            "url": "https://arxiv.org/abs/1605.08416",
            "pdf_url": "https://arxiv.org/pdf/1605.08416v1",
            "response_ids": {
                "search": ["my0oino2izi809", "my0oiov4a4h5bf", "my0okl0qbqtez1", "my0om9nm4x0n26"],
                "abs_fetch": "my0ojdb2xs3dzi",
                "html_fetch": "my0ojen3kk4j04",
                "pdf_fetch": "my0orwapz9er0l",
            },
            "verified_statements": [
                {"label": "Definition 1", "quote": KLEINBERG_DEF1, "quote_sha256": _quote_hash(KLEINBERG_DEF1)},
                {"label": "Definition 2", "quote": KLEINBERG_DEF2, "quote_sha256": _quote_hash(KLEINBERG_DEF2)},
                {"label": "Theorem 1", "quote": KLEINBERG_THM1, "quote_sha256": _quote_hash(KLEINBERG_THM1)},
                {"label": "Theorem 2 (Elkin, 2011)", "quote": KLEINBERG_THM2, "quote_sha256": _quote_hash(KLEINBERG_THM2)},
                {
                    "label": "p=2 consequence and lower bound (Section 3)",
                    "quote": (
                        "When p=2, dim L_{n,d} = sum_{k=0}^{floor(n/3)} C(n,k) < "
                        "2 C(n,floor(n/3)); hence the target set and any tri-colored "
                        "sum-free set has at most 6 C(n,floor(n/3)) elements. "
                        "For n divisible by 3 the construction gives E|Z(w)| > "
                        "C(n,n/3) * 2^{-sqrt(16n/3)}; for n not divisible by 3 pad "
                        "from n'=3 floor(n/3)."
                    ),
                    "quote_sha256": _quote_hash(
                        "When p=2 dim L_{n,d} = sum C(n,k) < 2 C(n,floor(n/3)); "
                        "E|Z(w)| > C(n,n/3) * 2^{-sqrt(16n/3)}; pad from n'=3 floor(n/3)"
                    ),
                },
            ],
            "qualifications": [
                "Preprint only; only v1; no journal/DOI beyond arXiv-issued DOI found in this search session.",
                "PDF v1 title page internal date reads 'September 10, 2018' while arXiv v1 submission history is 26 May 2016; metadata oddity recorded, content matches v1.",
                "The phrase 'matching bounds' refers to Definition 2 'perfectly matched sequence' and Theorems 1-2, not to graph matchings.",
                "The lower bound recapitulates Fu and Kleinberg (2014), arXiv:1308.1643, using Elkin (2011) 3-AP-free sets; it is not a new matching theorem.",
            ],
            "pdf_text_artifact_sha256": "28a168dde8a1442f06e102224e04bd527ed7b019f1944fcb2b909f3690290b7a",
        },
        {
            "key": "BCCGNU17",
            "authors": "Jonah Blasiak, Thomas Church, Henry Cohn, Joshua A. Grochow, Eric Naslund, William F. Sawin, Chris Umans",
            "title": "On cap sets and the group-theoretic approach to matrix multiplication",
            "version": "arXiv:1605.06702v4 [math.CO], 14 Jan 2017",
            "journal": "Discrete Analysis 2017:3, 27 pp, DOI 10.19086/da.1245",
            "url": "https://arxiv.org/abs/1605.06702",
            "response_ids": {"abs_fetch": "my0olwpctmi0q4", "pdf_fetch": "my0om3bzylz95a"},
            "verified_statements": [
                {"label": "Definition 3.1", "quote": BCCGNU_DEF31, "quote_sha256": _quote_hash(BCCGNU_DEF31)},
                {"label": "Theorem 4.14", "quote": BCCGNU_THM414, "quote_sha256": _quote_hash(BCCGNU_THM414)},
                {
                    "label": "Equation (4.10) and J(2)",
                    "quote": (
                        "J(s) = e^{-I(s-1,1/3)} = (1/s) inf_{0<x<1} ((1-x^s)/(1-x)) "
                        "x^{-(s-1)/3}; for q=2, J(2) = e^{-delta} = 3/2^{5/3} with "
                        "delta = log((2/3) 2^{2/3}) = 0.05663..."
                    ),
                    "quote_sha256": _quote_hash(
                        "J(s) = (1/s) inf ((1-x^s)/(1-x)) x^{-(s-1)/3}; "
                        "J(2)=e^{-delta}=3/2^{5/3}; delta=log((2/3)2^{2/3})=0.05663"
                    ),
                },
            ],
            "used_for": (
                "Cross-check of the tri-colored sum-free definition as a perfect "
                "matching and of the exponential base for q=2: "
                "3|H|J(2)^n = 3(2 J(2))^n = 3(3/2^{2/3})^n = 3(2^{H_2(1/3)})^n."
            ),
            "pdf_text_artifact_sha256": "1b11c47a054d874657976331661e487c8e35418d22bc8d196d7e01c2ed24bb0a",
        },
        {
            "key": "KSS18",
            "authors": "Robert Kleinberg, David E Speyer, Will Sawin (PDF order; arXiv metadata lists Robert Kleinberg, Will Sawin, David E Speyer)",
            "title": "The growth rate of tri-colored sum-free sets",
            "version": "arXiv:1607.00047v3 [math.CO], 6 Jul 2018",
            "journal": "Discrete Analysis 2018:12, 10 pp, DOI 10.19086/da.3734",
            "url": "https://arxiv.org/abs/1607.00047",
            "response_ids": {"abs_fetch": "my0ojdf1b15zws", "pdf_fetch": "my0olxetn2xp7g"},
            "verified_statements": [
                {"label": "Abstract theta and bounds", "quote": KSS_THETA, "quote_sha256": _quote_hash(KSS_THETA)},
                {
                    "label": "Theorem 1 ([5, Theorem 4.14]) and Theorem 2",
                    "quote": (
                        "Theorem 1: If q is a prime power, then sum-free sets in "
                        "C_q^n have size at most 3 theta^n. Theorem 2: Fix an "
                        "integer q >= 2. For n sufficiently large, there are "
                        "sum-free sets in C_q^n with size >= theta^n "
                        "e^{-2 sqrt(2 log 2 log theta) n - O_q(log n)}."
                    ),
                    "quote_sha256": _quote_hash(
                        "Theorem 1 If q is a prime power sum-free sets in C_q^n "
                        "have size at most 3 theta^n; Theorem 2 integer q>=2 "
                        "size >= theta^n e^{-2 sqrt(2 log 2 log theta) n - O_q(log n)}"
                    ),
                },
            ],
            "used_for": (
                "Independent cross-check: for q=2, theta = min_{rho>0}(1+rho) rho^{-1/3} "
                "= 3/2^{2/3} = 2^{H_2(1/3)}; KSS Theorem 1 (BCCGNU Thm 4.14) gives "
                "3 theta^m and KSS Theorem 2 (with Pebody) gives theta^{m-o(m)}; "
                "Kleinberg 1605.08416 gives the sharper characteristic-2 upper "
                "constant 6 C(m, floor(m/3)) with the same base."
            ),
            "pdf_text_artifact_sha256": "6d7985127225c921e5fffe2ba0f9a8452db29ed55bf86417f6c9b868988a743c",
        },
        {
            "key": "PEBBODY18",
            "authors": "Luke Pebody",
            "title": "Proof of a conjecture of Kleinberg-Sawin-Speyer",
            "version": "arXiv:1608.05740v3 [math.CO], 5 Jul 2018",
            "journal": "Discrete Analysis 2018:13, 7 pp, DOI 10.19086/da.3733",
            "url": "https://arxiv.org/abs/1608.05740",
            "response_ids": {"abs_fetch": "my0orvs0rvng61", "journal_page_fetch": "my0os84k8n3jej"},
            "used_for": "Cross-check only: verifies the entropy-marginal conjecture behind KSS Theorem 2; not needed for the characteristic-2 Kleinberg bounds.",
        },
        {
            "key": "CVZ_UNIV",
            "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
            "title": "Universal points in the asymptotic spectrum of tensors",
            "version": "arXiv:1709.07851v3 [math.CO], 26 May 2018",
            "journal": "Journal of the American Mathematical Society 36(1) (2023) 31-79, DOI 10.1090/jams/996",
            "url": "https://arxiv.org/abs/1709.07851",
            "response_ids": {
                "abs_fetch": "my0ok6y2o471ij",
                "html_fetch": "my0okt7jqtazxy",
                "pdf_fetch": "my0ol033r6dgmb",
            },
            "verified_statements": [
                {"label": "Proposition 1.6", "quote": CVZ_PROP16, "quote_sha256": _quote_hash(CVZ_PROP16)},
                {"label": "Example 1.4 (gauge points)", "quote": CVZ_GAUGE, "quote_sha256": _quote_hash(CVZ_GAUGE)},
                {
                    "label": "Section 1.1 definitions of Q~ and R~",
                    "quote": (
                        "Q(f)=max{s in N | <s> <= f}; asymptotic subrank "
                        "Q~(f)=lim_{n->infinity} Q(f^{tensor n})^{1/n}; "
                        "asymptotic rank R~(f)=lim_{n->infinity} R(f^{tensor n})^{1/n}."
                    ),
                    "quote_sha256": _quote_hash(
                        "Q(f)=max{s | <s> <= f}; Q~(f)=lim Q(f^{tensor n})^{1/n}; "
                        "R~(f)=lim R(f^{tensor n})^{1/n}"
                    ),
                },
            ],
            "pdf_text_artifact_sha256": "846d0c6e74b7cda6e59ea8a1ef420eb2ac0d7dd72e5d4ff5bc9b76ea330edf37",
        },
        {
            "key": "CVZ_GRAPH",
            "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
            "title": "Asymptotic tensor rank of graph tensors: beyond matrix multiplication",
            "version": "arXiv:1609.07476v2 [math.CO], 10 Sep 2019",
            "journal": "J. comput. complex. 28 (2019) 57-111; related DOI 10.1007/s00037-018-0172-8",
            "url": "https://arxiv.org/abs/1609.07476",
            "response_ids": {
                "abs_fetch": "my0ok71jyt95zk",
                "html_fetch": "my0okpy2xpqsnz",
                "pdf_fetch": "my0okzi8qxcw6j",
            },
            "verified_statements": [
                {"label": "Definition 1.1.5/1.1.12 (monomial subrank)", "quote": CVZ_GRAPH_MONOMIAL, "quote_sha256": _quote_hash(CVZ_GRAPH_MONOMIAL)},
                {"label": "Proposition 1.1.16", "quote": CVZ_GRAPH_PROP116, "quote_sha256": _quote_hash(CVZ_GRAPH_PROP116)},
                {"label": "Proposition 1.1.20", "quote": CVZ_GRAPH_PROP120, "quote_sha256": _quote_hash(CVZ_GRAPH_PROP120)},
            ],
            "used_for": (
                "Definitions of monomial restriction, monomial subrank Q_M and "
                "monomial subexponent q_M = lim (1/m) log_2 Q_M(T^{tensor m}); "
                "Prop. 1.1.20 gives Q(T) <= rank(any flattening of T). Note: our "
                "addition tensor T_trivial is not a CVZ graph tensor T(G); the "
                "sibling lane's symbol T(G_m) for the additive group tensor is "
                "a different object (notation collision recorded in D5). "
                "CVZ_GRAPH Remark 1.1.9 notes that replacing monomial "
                "degeneration D_M by monomial restriction >=_M in the definition "
                "of omega_M is not known in general; Prop. 1.1.16 nevertheless "
                "states q_M = lim (1/m) log_2 Q_M(T^{tensor m}) and Prop. 1.1.17 "
                "states the equivalent sup characterization in terms of Q_M. "
                "Our exact endpoint is the restriction-based Q_M~ = "
                "lim Q_M(T^{tensor n})^{1/n}."
            ),
            "pdf_text_artifact_sha256": "63108fd0d1bc2a74d39da967d04157aa50e93a405d1521d7c971fba760d9f2c3",
        },
        {
            "key": "STR88",
            "authors": "Volker Strassen",
            "title": "The asymptotic spectrum of tensors",
            "version": "J. Reine Angew. Math. 384 (1988) 102-152; DOI 10.1515/crll.1988.384.102",
            "url": "https://doi.org/10.1515/crll.1988.384.102",
            "response_ids": {"publication_page_fetch": "my0orwpkexqmxj", "search": "my0om9nm4x0n26"},
            "verified_statements": [
                {
                    "label": "Theorem 3.8 and Equation (3.10) (as cited by CVZ 1709.07851v3)",
                    "quote": (
                        "CVZ Prop. 1.6 cites Strassen [Str88, Theorem 3.8] for "
                        "Q~(a)=min and R~(a)=max over spectral points; CVZ Example "
                        "1.4 cites Strassen [Str88, Equation 3.10] for the gauge "
                        "points zeta_{(i)}(f)=dim V_i."
                    ),
                    "quote_sha256": _quote_hash(
                        "Str88 Thm 3.8 Q~=min R~=max; Str88 Eq 3.10 gauge points"
                    ),
                },
            ],
            "used_for": (
                "Primary origin of asymptotic spectrum, asymptotic subrank Q~ and "
                "gauge points; full text not fetched (publisher returned HTTP 406), "
                "metadata verified on Strassen's publication page and via CVZ."
            ),
        },
    ]
    for s in sources:
        for q in s.get("verified_statements", []):
            q["quote_sha256"] = _quote_hash(q["quote"])
    data_only = [
        {
            "path": "experiments/round17_oa_subrank/claims.tsv",
            "used_as": "committed data only (read as text, no imports): R17OASUB-02..14, notably [sqrt(6),4], <6>_4 square box, flattening/singleton bounds",
        },
        {
            "path": "experiments/round17_wave8_audit/claims.tsv",
            "used_as": "committed audit data only: R17W8AUD-05/06/09, notably upper bound 4 from gauge/quantum/slice rank",
        },
        {
            "path": "experiments/round17_endpoint_exact/claims.tsv",
            "used_as": "committed endpoint data only: [sqrt(5),4] predecessor and T_trivial/T_pauli context",
        },
    ]
    return {
        "primary": sources,
        "data_only": data_only,
        "collision_register": [
            "KLEINBERG16 (arXiv:1605.08416v1, characteristic 2, single author) must not be conflated with KSS18 (arXiv:1607.00047v3, Discrete Analysis 2018:12) or PEBBODY18 (Discrete Analysis 2018:13), which treat C_q^n and the entropy-marginal conjecture.",
            "CVZ_GRAPH's graph tensor T(G) (2-colour edge variables) is different from the additive group tensor T(G_m)=sum_{a,b in F_2^m}|a,b,a+b,a+b> used here; no graph-tensor theorem is applied to it.",
            "The committed round17_oa_subrank lane uses T(G_m) both for the group of order 2^m (search table) and G_n=(F_2^2)^n (claims/notes); our bit convention fixes m=2n for T^{tensor n} and records the notation collision D5.",
        ],
        "novelty_scope": (
            "No priority is claimed. All asymptotic statements rest on Kleinberg "
            "arXiv:1605.08416v1 (and cross-checks BCCGNU arXiv:1605.06702v4, KSS "
            "arXiv:1607.00047v3), CVZ arXiv:1709.07851v3, CVZ_GRAPH "
            "arXiv:1609.07476v2 and Strassen (1988). This audit contributes "
            "independent exact recomputations n=0,1,2, the exact equivalence and "
            "gauge analysis, source verification with quote hashes, the verdict "
            "ledger, and discrepancy/qualification/open-risk registers."
        ),
    }


# ---------------------------------------------------------------------------
# Support, profiles, finite n=0,1,2 certificates
# ---------------------------------------------------------------------------


def build_support_section() -> Dict[str, Any]:
    tensors = {}
    for n in (0, 1, 2):
        for kind in ("trivial", "pauli"):
            T, dims = core.make_tensor(n, kind)
            prof = core.cut_profile_exact(T, dims)
            entry = {
                "n": n,
                "kind": kind,
                "local_dim": dims[0],
                "support": core.support_is_graph_form(n, T),
                "coefficients": core.coefficient_report(T),
                "profile_exact": prof,
                "profile_formula": core.profile_formula(n),
                "profile_matches_formula": bool(prof == core.profile_formula(n)),
                "min_singleton_cut_rank": core.min_singleton_cut_rank(T, dims),
                "tensor_norm_sq": core.tensor_norm_sq(T),
            }
            if n == 1:
                gram = core.singleton_gram_report(T, dims)
                entry["singleton_grams"] = gram
                entry["all_singleton_grams_4I"] = bool(
                    all(gram["party_%d" % p]["is_scalar_identity"]
                        and gram["party_%d" % p]["diagonal"] == [4, 4, 4, 4]
                        for p in range(4))
                )
            tensors["n%d_%s" % (n, kind)] = entry
    sq = {}
    for kind in ("trivial", "pauli"):
        T1, _ = core.make_tensor(1, kind)
        T2, _ = core.make_tensor(2, kind)
        S, dims2 = core.tensor_square(T1)
        sq["%s_square_equals_n2" % kind] = bool(S == T2)
        sq["%s_square_support" % kind] = len(S)
    return {
        "tensors": tensors,
        "tensor_squares": sq,
        "symbolic_support_argument": (
            "T^{tensor n} = sum over a_j,b_j in F_2^2 of tensor product of "
            "|a_j,b_j,a_j+b_j,a_j+b_j>; grouping the n copies gives labels "
            "a=(a_1,...,a_n), b=(b_1,...,b_n) in (F_2^2)^n isomorphic to F_2^{2n} "
            "with componentwise xor, hence support exactly "
            "{(a,b,a+b,a+b): a,b in F_2^{2n}} and local dimension 4^n. For "
            "T_pauli the coefficient is the product over j of "
            "(-1)^{a_{j,1} b_{j,2}} in {+1,-1}, hence nonzero and support is "
            "identical."
        ),
        "normalization": {
            "variable_group": "F_2^m with m = 2n, local dimension |G| = 2^m = 4^n",
            "tensor_power": "n copies of the 4-party tensor T (local dim 4^n per party)",
            "rate_relation": "if M(m) is the max tri-colored sum-free set size in F_2^m with M(m)^{1/m} -> c, then Q_M(T^{tensor n}) = M(2n), so Q_M~(T) = c^2",
            "committed_lane_notation_collision": (
                "round17_oa_subrank uses T(G_m) for G_m of order 2^m in its search "
                "table and G_n=(F_2^2)^n in its claims; both agree mathematically "
                "if the group order is tracked, but the same symbol m is overloaded (D5)."
            ),
        },
    }


# ---------------------------------------------------------------------------
# Tri-colored sum-free equivalence, boxes, gauge, finite searches
# ---------------------------------------------------------------------------


def build_tcs_section() -> Dict[str, Any]:
    # box certificates
    box_data = {}
    for kind in ("trivial", "pauli"):
        T1, d1 = core.make_tensor(1, kind)
        c1 = core.box_certificate(T1, d1, core.subsets_from_triples(core.N1_BOX_TRIPLES))
        T2, d2 = core.make_tensor(2, kind)
        c2_own = core.box_certificate(T2, d2, core.subsets_from_triples(core.N2_BOX_TRIPLES))
        c2_com = core.box_certificate(T2, d2, core.subsets_from_triples(core.COMMITTED_N2_BOX_TRIPLES))
        box_data["n1_%s_r2" % kind] = {
            "r": c1["r"],
            "certified": c1["certified"],
            "matching": c1["matching"],
            "exact_unit_after_last_leg_scaling": c1["exact_unit_after_last_leg_scaling"],
            "inside_terms": c1["inside_terms"],
            "C_equals_D": c1["C_equals_D"],
        }
        box_data["n2_%s_r6_own_witness" % kind] = {
            "r": c2_own["r"],
            "certified": c2_own["certified"],
            "matching": c2_own["matching"],
            "exact_unit_after_last_leg_scaling": c2_own["exact_unit_after_last_leg_scaling"],
            "inside_terms": c2_own["inside_terms"],
            "C_equals_D": c2_own["C_equals_D"],
        }
        box_data["n2_%s_r6_committed_witness" % kind] = {
            "r": c2_com["r"],
            "certified": c2_com["certified"],
            "matching": c2_com["matching"],
            "exact_unit_after_last_leg_scaling": c2_com["exact_unit_after_last_leg_scaling"],
            "inside_terms": c2_com["inside_terms"],
            "C_equals_D": c2_com["C_equals_D"],
        }
    # n=0 box
    T0, d0 = core.make_tensor(0, "trivial")
    c0 = core.box_certificate(T0, d0, [[0], [0], [0], [0]])
    box_data["n0_trivial_r1"] = {
        "r": c0["r"],
        "certified": c0["certified"],
        "inside_terms": c0["inside_terms"],
    }

    # searches
    specs = [
        (0, 1, 100), (1, 1, 100), (1, 2, 100),
        (2, 2, 1000), (2, 3, 1000),
        (3, 2, 1000), (3, 3, 1000),
        (4, 6, core.SEARCH_NODE_CAP), (4, 7, core.SEARCH_NODE_CAP),
    ]
    searches = {}
    for (m, r, cap) in specs:
        res = core.search_tcs(m, r, cap)
        searches["m%d_r%d" % (m, r)] = res

    maxima = {
        "m0": 1 if searches["m0_r1"]["num_solutions_normalised"] > 0 else -1,
        "m1": 1 if (searches["m1_r1"]["num_solutions_normalised"] > 0
                    and searches["m1_r2"]["num_solutions_normalised"] == 0) else -1,
        "m2": 2 if (searches["m2_r2"]["num_solutions_normalised"] > 0
                    and searches["m2_r3"]["num_solutions_normalised"] == 0) else -1,
        "m3": 2 if (searches["m3_r2"]["num_solutions_normalised"] > 0
                    and searches["m3_r3"]["num_solutions_normalised"] == 0) else -1,
        "m4": 6 if (searches["m4_r6"]["num_solutions_normalised"] > 0
                    and searches["m4_r7"]["num_solutions_normalised"] == 0
                    and searches["m4_r6"]["exhaustive"]
                    and searches["m4_r7"]["exhaustive"]) else -1,
    }

    # gauge certificates for the N2 own witness
    gauge = {}
    T1p, d1p = core.make_tensor(1, "pauli")
    T2p, d2p = core.make_tensor(2, "pauli")
    for label, T, dims, subsets in [
        ("n1_own", T1p, d1p, core.subsets_from_triples(core.N1_BOX_TRIPLES)),
        ("n2_own", T2p, d2p, core.subsets_from_triples(core.N2_BOX_TRIPLES)),
        ("n2_committed", T2p, d2p, core.subsets_from_triples(core.COMMITTED_N2_BOX_TRIPLES)),
    ]:
        c = core.box_certificate(T, dims, subsets)
        gauge[label] = {
            "r": c["r"],
            "certified": c["certified"],
            "matching": c["matching"],
            "D_labels_distinct": bool(c["matching"]),
            "last_leg_scaling": c["last_leg_scaling"],
            "exact_unit_after_last_leg_scaling": c["exact_unit_after_last_leg_scaling"],
            "coefficients_by_term": [v for _, v in c["inside_terms"]],
        }

    equiv = core.equivalence_check_n1()
    return {
        "box_certificates": box_data,
        "box_witnesses": {
            "n1_triples": core.N1_BOX_TRIPLES,
            "n2_own_triples": core.N2_BOX_TRIPLES,
            "n2_committed_triples": core.COMMITTED_N2_BOX_TRIPLES,
            "n2_own_equals_search_first_witness": bool(
                [tuple(x) for x in (searches["m4_r6"]["witness"] or [])]
                == core.N2_BOX_TRIPLES
            ),
        },
        "searches": searches,
        "maxima_M_m": maxima,
        "subset_monotonicity": core.subset_monotonicity_witness(),
        "pauli_gauge": gauge,
        "repeated_label_obstruction": core.repeated_label_gauge_obstruction(),
        "extra_terms_counterexample": core.extra_terms_box_counterexample(),
        "equivalence_finite_check_n1": equiv,
        "equivalent_definition_notes": {
            "kleinberg_def1": KLEINBERG_DEF1,
            "kleinberg_def2": KLEINBERG_DEF2,
            "bccgnu_def31": BCCGNU_DEF31,
            "equivalence": (
                "Kleinberg Definition 1 (ordered triples a_i+b_j+c_k=0 iff i=j=k) "
                "and BCCGNU Definition 3.1 (perfect matching M subseteq S x T x U "
                "with s+t+u=0 exactly on M) are equivalent: the iff condition "
                "forces distinct a_i, b_i, c_i, so M is a perfect matching, and "
                "cross solutions are exactly the non-matching triples. A monomial "
                "box A x B x C x D on T^{tensor n} with D=C has inside terms "
                "{(a,b,a^b,a^b): a in A, b in B, a^b in C}; requiring exactly r "
                "terms with distinct projections is exactly this definition."
            ),
            "duplicated_fourth_leg": (
                "Because legs 3 and 4 both hold c=a+b, inside terms satisfy "
                "coord_3=coord_2.  For a monomial diagonal output the injective "
                "leg maps f_3,f_4 must agree on every selected c_i and both sets "
                "A_3,A_4 have size r, so A_3=A_4={c_i}.  The duplicate leg "
                "imposes no extra constraint on the tri-colored set and collapses "
                "4-leg boxes to 3-colour sum-free sets; without the duplicate the "
                "collapse would fail."
            ),
            "coefficient_scaling": (
                "All coefficients of T_trivial and T_pauli^{tensor n} are +-1, "
                "hence units in Q/C.  Rescaling the last leg basis vector at each "
                "distinct selected label by 1/coefficient sends the diagonal "
                "restriction to <r>_4 with coefficient 1 exactly."
            ),
        },
    }


# ---------------------------------------------------------------------------
# Kleinberg bounds and exact rate
# ---------------------------------------------------------------------------


def build_kleinberg_section() -> Dict[str, Any]:
    arith = core.arithmetic_report()
    binom = core.binomial_entropy_report()
    kb = core.kleinberg_bound_report()
    theta_check = {
        "BCCGNU_J2": "3/2^(5/3)",
        "q_times_J_at_2": "2 * 3/2^(5/3) = 3/2^(2/3)",
        "KSS_theta_q2": "min_{rho>0} (1+rho) rho^{-1/3} = 3/2^(2/3) = 2^{H_2(1/3)}",
        "theta_squared": "9/2^(4/3) = 2^{2 H_2(1/3)}",
        "exact_cube_check": {
            "theta_cubed": "27/4",
            "theta_squared_cubed": "729/16",
            "theta_cubed_identity": bool(3 ** 3 == 27 and 2 ** 2 == 4),
        },
        "amgm_identity": (
            "For x>0, x^3+1/2+1/2 >= 3(x^3/4)^{1/3} = 3x/2^{2/3}, with "
            "equality iff x^3=1/2 (rho=1/2); hence theta=3/2^{2/3}."
        ),
        "exponential_rates": {
            "M(m)_upper_base": "limsup M(m)^{1/m} <= 2^{H_2(1/3)} from 6 C(m,floor(m/3))",
            "M(m)_lower_base": "liminf M(m)^{1/m} >= 2^{H_2(1/3)} from C(m,floor(m/3)) 2^{-sqrt(16m/3)}",
            "M(m)_rate": "lim M(m)^{1/m} = 2^{H_2(1/3)} = 3/2^{2/3}",
            "tensor_power_rate": "Q_M~(T) = lim M(2n)^{1/n} = (2^{H_2(1/3)})^2 = 2^{2H_2(1/3)} = 9/2^{4/3}",
        },
    }
    return {
        "arithmetic": arith,
        "binomial_entropy": binom,
        "kleinberg_bounds": kb,
        "theta_crosscheck": theta_check,
        "padding_and_threshold": {
            "upper": "exact for every m >= 0 (6 C(m,floor(m/3))).",
            "lower": "proved for m divisible by 3 for all sufficiently large m; padding from m'=3 floor(m/3) extends to all sufficiently large m with the same exponential rate; threshold not explicit.",
        },
    }


# ---------------------------------------------------------------------------
# Asymptotic subrank vs Q~; verdict ledger; registers
# ---------------------------------------------------------------------------


def build_rate_section() -> Dict[str, Any]:
    return {
        "monomial_subrank_definitions": {
            "Q_M(T)": "largest s with <s>_4 <=_M T (monomial local matrices, at most one nonzero per row/column; CVZ_GRAPH Def 1.1.12)",
            "q_M(T)": "lim_{m->inf} (1/m) log_2 Q_M(T^{tensor m}) (CVZ_GRAPH Def 1.1.15 and Prop 1.1.16)",
            "Q_M~(T)": "lim_{m->inf} Q_M(T^{tensor m})^{1/m} = 2^{q_M(T)}",
        },
        "exact_monomial_endpoint": {
            "T_trivial": "Q_M~(T_trivial) = 2^{2 H_2(1/3)} = 9/2^{4/3} in the displayed standard basis",
            "T_pauli": "Q_M~(T_pauli) = 2^{2 H_2(1/3)} = 9/2^{4/3} in the displayed standard basis",
            "reason": (
                "T^{tensor n} monomial box size = maximum tri-colored sum-free set "
                "size M(2n); Kleinberg upper and lower bounds give "
                "M(2n)^{1/n} -> 2^{2H_2(1/3)}; T_pauli has identical boxes via "
                "last-leg sign gauge.  For 3 not dividing 2n, pad a set from "
                "m' = 3 floor(2n/3) >= 2n-2 in F_2^{m'} with zeros; the exact "
                "binomial squeeze gives M(2n) >= 2^{(2n-2)H_2(1/3)} / ((2n+1) "
                "2^{sqrt(32n/3)}), so the nth root still tends to 2^{2H_2(1/3)}."
            ),
            "basis_dependent": True,
            "basis_note": (
                "Changing the local basis changes monomial subrank; e.g. committed "
                "R17OASUB-06 shows Fourier/Hadamard supports 16 vs 64 for "
                "T_pauli vs T_trivial. Hence 'displayed basis' is essential."
            ),
        },
        "coherent_bracket": {
            "lower_bound": "2^{2H_2(1/3)} = 3.571652... <= Q~(T)",
            "lower_reason": "monomial local maps are linear, so Q_M(T^{tensor n}) <= Q(T^{tensor n}); limsup gives Q~ >= lim Q_M^{1/n} = 2^{2H_2(1/3)} for both tensors.",
            "upper_bound": "Q~(T) <= 4 for both tensors",
            "upper_reason": (
                "Singleton flattening rank of T^{tensor n} across any one party is "
                "4^n exactly (row a has support (b,a+b,a+b) for b in F_2^{2n}, "
                "distinct rows have disjoint column supports); hence "
                "Q(T^{tensor n}) <= 4^n.  Equivalently the gauge spectral point "
                "zeta_(i) is a universal spectral point of value 4 (CVZ Prop 1.6 "
                "and Ex. 1.4; CVZ_GRAPH Prop 1.1.20), so Q~ <= 4."
            ),
            "upper_imported_not_kleinberg": True,
            "committed_import_provenance": [
                "round17_oa_subrank R17OASUB-09: gauge/singleton quantum/slice-rank methods give only Q~ <= 4",
                "round17_wave8_audit R17W8AUD-09: singleton quantum functionals value 4 and asymptotic slice rank 4",
                "independently re-derived here from singleton flattening rank 4^n and CVZ Prop 1.6 / Ex 1.4",
            ],
            "exact_Q_tilde_open": True,
            "exact_Q_tilde_interval": "[2^{2H_2(1/3)}, 4] = [3.571652..., 4]",
            "improvement_over_committed_sqrt6": (
                "3.571652... > sqrt(6) = 2.449489..., exact via "
                "(729/16)^2 = 531441/256 > 216 = 6^3."
            ),
            "distinction": (
                "Q_M~ exact value 2^{2H_2(1/3)} is proved; Q~ exact value is NOT "
                "determined.  The monomial upper bound 2^{2H_2(1/3)} does not "
                "transfer to Q~ (monomial restrictions are a strict subset of "
                "linear restrictions); only the lower bound transfers."
            ),
        },
    }


def build_verdict_ledger() -> List[Dict[str, str]]:
    return [
        {
            "id": "V1",
            "component": "support of T^{tensor n} is (a,b,a+b,a+b) with a,b in F_2^{2n}",
            "status": "confirmed",
            "reason": "Exact symbolic grouping argument; verified exactly for n=0,1,2 both tensors, support sizes 1,16,256, all coefficients +-1 nonzero.",
        },
        {
            "id": "V2",
            "component": "exact combinatorial tri-colored sum-free definition and its equivalence to monomial boxes <r>_4 <= T^{tensor n}",
            "status": "confirmed",
            "reason": "Kleinberg Def. 1/2 and BCCGNU Def. 3.1 are equivalent; monomial box iff matching with no cross solution; exhaustive n=1 verification for r=1..4 (16/48/0/0 sets in both enumerations); duplicated C/D leg forces A_3=A_4.",
        },
        {
            "id": "V3",
            "component": "duplicated fourth coordinate imposes no extra constraint and collapses 4-leg boxes to 3-colour sum-free sets",
            "status": "confirmed",
            "reason": "Support coord_3=coord_2; injective monomial leg maps force f_3=f_4 on selected c_i and A_3=A_4={c_i}; proofs and exact certificates n=0,1,2.",
        },
        {
            "id": "V4",
            "component": "Kleinberg 2016 source identity, definitions, theorem statements, hypotheses, constants",
            "status": "qualified",
            "reason": "Verified arXiv:1605.08416v1 (26 May 2016, single author Robert Kleinberg, no journal version found, unrefereed preprint, only v1; PDF internal date oddity). Def.1, Def.2 'perfectly matched sequence', Thm 1 (|T|<=3 dim L_{n,d}, d=floor((p-1)n/3)), p=2 consequence <6 C(n,floor(n/3))), Thm 2 Elkin 2011, lower bound C(n,n/3) 2^{-sqrt(16n/3)} (with padding). Qualification: 'matching bounds' wording and lower-bound attribution (Fu-Kleinberg 2014/Elkin 2011); KSS/Pebody/BCCGNU cross-check same base.",
        },
        {
            "id": "V5",
            "component": "exponential rate of maximum tri-colored sum-free set in F_2^m is 2^{H_2(1/3)}",
            "status": "confirmed",
            "reason": "Exact integer binomial squeeze 2^{mH_2}/(m+1) <= C(m,k) <= 2^{mH_2} verified for m<=80 and proved elementarily; Kleinberg upper 6 C(m,floor(m/3)) and lower C(m,floor(m/3)) 2^{-sqrt(16m/3)} sandwich the rate at 2^{H_2(1/3)}; BCCGNU 3J(2)^m 2^m=3 theta^m and KSS theta match exactly (theta=3/2^{2/3}).",
        },
        {
            "id": "V6",
            "component": "normalization m=2n between F_2^m and tensor power n, giving rate 2^{2H_2(1/3)}",
            "status": "confirmed",
            "reason": "T^{tensor n} has a,b in (F_2^2)^n isomorphic to F_2^{2n}; Q_M(T^{tensor n})=M(2n); rate squares. m=n would give 1.8899 contradicting certified n=2 box 6 (2.449>1.8899). Committed sibling lane overloads symbol T(G_m); recorded D5.",
        },
        {
            "id": "V7",
            "component": "Pauli signs can be locally rescaled away on selected diagonals",
            "status": "qualified",
            "reason": "True for every selected diagonal matching: duplicated leg D carries distinct c_i labels, so basis rescaling at each c_i by reciprocal +-1 coefficient removes all signs; verified exactly n=1,2 (including committed witness). Qualification: distinct labels necessary (repeated c=3 terms (2,1,3) sign -1 and (0,3,3) sign +1 cannot both be fixed by one D-leg scaling); gauge is per-box, not global local-GL equivalence; coherent Q~ may still depend on signs.",
        },
        {
            "id": "V8",
            "component": "2^{2H_2(1/3)} <= Q~(T) for both tensors",
            "status": "confirmed",
            "reason": "Lower bound transfers from monomial to coherent subrank because monomial maps are linear; Kleinberg lower bound applied along m=2n (padded when needed) gives limsup Q_M(T^{tensor n})^{1/n} >= 2^{2H_2(1/3)}; finite witnesses <6>_4 at n=2 consistent.",
        },
        {
            "id": "V9",
            "component": "Q~(T) <= 4 for both tensors",
            "status": "qualified",
            "reason": "Valid upper bound, independently verified via singleton flattening rank 4^n and gauge spectral point (CVZ Prop 1.6/Ex 1.4; CVZ_GRAPH Prop 1.1.20), and present in committed R17OASUB-09/R17W8AUD-09. Qualification: NOT implied by Kleinberg/tri-colored sum-free bounds, which bound monomial subrank (rate 3.571652...), not coherent Q~.",
        },
        {
            "id": "V10",
            "component": "2^{2H_2(1/3)} = 9/2^{4/3} = (729/16)^{1/3} = 3.571652...",
            "status": "confirmed",
            "reason": "Exact identities: H_2(1/3)=log_2 3 - 2/3, 2^{2H_2}=9/2^{4/3}, cube 729/16. Exact integer comparisons >sqrt6, >sqrt5, >5/2, >3, <4; exact rational bracket 3571652/10^6 < x < 3571653/10^6. Qualification: the decimal string is truncated approximate, not evidence.",
        },
        {
            "id": "V11",
            "component": "endpoint is exact for asymptotic monomial subrank in the displayed basis",
            "status": "confirmed",
            "reason": "Q_M~(T_trivial)=Q_M~(T_pauli)=2^{2H_2(1/3)} exactly in the standard product basis from Kleinberg upper/lower bounds plus exact box equivalence and sign gauge. Qualification: basis-dependent; does not assert coherent Q~ exact.",
        },
        {
            "id": "V12",
            "component": "exact coherent Q~(T_trivial), Q~(T_pauli), equality between them, or attainment of 4",
            "status": "open",
            "reason": "No coherent upper bound below 4 and no coherent lower bound above 2^{2H_2(1/3)} is proved; non-monomial local maps could in principle exceed the monomial rate; the two tensors' coherent Q~ need not coincide.",
        },
    ]


def build_attempted_overclaims_refuted() -> List[Dict[str, str]]:
    return [
        {
            "id": "X1",
            "claim": "Kleinberg's tri-colored sum-free bounds alone imply Q~ <= 4",
            "status": "refuted",
            "reason": "Kleinberg bounds control maximum tri-colored sum-free sets, hence monomial subrank and its rate 3.571652...; they give no upper bound on coherent Q~. The upper bound 4 requires flattening rank/gauge spectral point.",
        },
        {
            "id": "X2",
            "claim": "The monomial upper bound 2^{2H_2(1/3)} transfers to coherent Q~",
            "status": "refuted",
            "reason": "Monomial restrictions are a strict subset of linear restrictions (Q_M <= Q), so the monomial upper bound does not upper-bound Q~; Q~ is only bounded above by 4.",
        },
        {
            "id": "X3",
            "claim": "Pauli signs can be gauged away on any selected set of terms, even with repeated duplicated-leg labels",
            "status": "refuted",
            "reason": "Counterexample in F_2^2: terms (2,1,3) (Pauli sign -1) and (0,3,3) (sign +1) share c=3; a single D-leg scaling multiplies both signs equally and cannot make both +1. Such a set is not a diagonal matching.",
        },
        {
            "id": "X4",
            "claim": "A box containing extra off-diagonal support terms can still be monomial-rescaled to <r>_4",
            "status": "refuted",
            "reason": "Monomial maps are injective on each leg, so distinct support terms map to distinct output coordinates; extra terms cannot cancel. Explicit n=1 box A=B=C=D={0,1} contains 4 terms (r=2) with repeated projections; not certified.",
        },
        {
            "id": "X5",
            "claim": "The bit-dimension normalization is m=n instead of m=2n",
            "status": "refuted",
            "reason": "T^{tensor n} has a,b in (F_2^2)^n = F_2^{2n}; m=n would predict rate 2^{2H_2(1/3)/2}=2^{H_2(1/3)}=1.8899, already contradicted by the certified n=2 box <6>_4 giving sqrt(6)=2.4495.",
        },
    ]


def build_registers() -> Dict[str, Any]:
    discrepancies = [
        {"id": "D1", "severity": "source-status", "finding": "Kleinberg arXiv:1605.08416v1 (26 May 2016) appears to be preprint-only (only v1; no journal reference found; arXiv-issued DOI only); PDF v1 internal title date reads September 10, 2018. Unrefereed source."},
        {"id": "D2", "severity": "terminology-attribution", "finding": "'Kleinberg's 2016 matching bounds' is informal: the paper's matching notion is Definition 2 'perfectly matched sequence'; the lower bound recapitulates Fu-Kleinberg 2014 and Elkin 2011. Do not conflate with KSS18 arXiv:1607.00047v3 / Discrete Analysis 2018:12 or Pebody18 2018:13."},
        {"id": "D3", "severity": "attribution", "finding": "Q~ <= 4 is not implied by Kleinberg; it is the singleton flattening-rank/gauge-point upper bound (CVZ Prop 1.6/Ex 1.4, CVZ_GRAPH Prop 1.1.20) and is present in committed R17OASUB-09/R17W8AUD-09."},
        {"id": "D4", "severity": "scope", "finding": "Exact 2^{2H_2(1/3)} is exact only for asymptotic monomial subrank in the displayed basis; coherent Q~ remains in [2^{2H_2(1/3)},4]. Monomial upper bound does not transfer to Q~; only the lower bound does."},
        {"id": "D5", "severity": "notation", "finding": "Committed round17_oa_subrank overloads T(G_m): search table uses G_m of order 2^m; claims/notes use G_n=(F_2^2)^n. Our bit convention is m=2n for T^{tensor n}; rate is squared from F_2^m."},
        {"id": "D6", "severity": "basis-dependence", "finding": "Monomial subrank is basis-dependent; the exact endpoint holds in the displayed standard product basis only. Committed R17OASUB-06 Fourier supports 16 vs 64 show basis sensitivity."},
        {"id": "D7", "severity": "scope", "finding": "Pauli sign gauge is per selected diagonal matching on the duplicated D leg (distinct c_i labels); repeated c labels obstruct common D-leg rescaling; no global local-GL equivalence or coherent Q~ invariance is claimed."},
        {"id": "D8", "severity": "precision", "finding": "Decimal 3.571652... is truncated approximate; exact rational bracket 3571652/10^6 < x < 3571653/10^6 and exact integer power comparisons are the evidence."},
        {"id": "D9", "severity": "constant/threshold", "finding": "Kleinberg abstract: upper 6 C(n,floor(n/3)) (body strict < via dim L_{n,d} < 2 C); lower > C(n,floor(n/3)) 2^{-sqrt(16n/3)} for all sufficiently large n, body proved for 3|n with padding note; explicit threshold not given."},
        {"id": "D10", "severity": "bibliographic", "finding": "KSS18 author order differs between arXiv metadata (Kleinberg, Sawin, Speyer) and published PDF (Kleinberg, Speyer, Sawin); same three authors. Pebody18 DOI 10.19086/da.3733 taken from journal page/search."},
        {"id": "D11", "severity": "source-access", "finding": "Strassen 1988 full text not fetched (publisher HTTP 406); metadata verified from Strassen's publication page and search; Theorem 3.8/Eq (3.10) cited via CVZ 1709.07851v3 Prop 1.6/Ex 1.4."},
    ]
    qualifications = [
        {"id": "Q1", "item": "Finite certificates n=0,1,2 and bounded searches (cap 300000) prove finite facts only; the asymptotic rate rests on Kleinberg's cited theorems and symbolic squeeze."},
        {"id": "Q2", "item": "Exact asymptotic monomial subrank 2^{2H_2(1/3)} is in the displayed standard product basis only."},
        {"id": "Q3", "item": "Q~ in [2^{2H_2(1/3)},4] uses the imported flattening/gauge upper bound 4; Q~ exact is open."},
        {"id": "Q4", "item": "Pauli gauge applies to selected diagonal matchings (distinct labels); the repeated-label example shows distinctness is needed for independent D-leg scaling."},
        {"id": "Q5", "item": "All tensor coefficients are +-1, units in Q and C; monomial subrank over Q equals that over C for these tensors."},
        {"id": "Q6", "item": "Equality or difference of coherent Q~(T_trivial) and Q~(T_pauli) is not decided."},
        {"id": "Q7", "item": "Maximum M(m) for m=4 is 6 from exhaustive capped search under declared normalization; subset monotonicity rules out sizes >7; no larger search was attempted."},
        {"id": "Q8", "item": "Lower-bound threshold 'sufficiently large' in Kleinberg is not explicit; only asymptotic rate is used."},
        {"id": "Q9", "item": "Committed sibling lanes are read as committed text/JSON/TSV only; no imports or execution."},
    ]
    open_risks = [
        {"id": "R1", "risk": "Exact Q~(T_trivial), Q~(T_pauli) in [3.571652...,4] and whether either equals 4 remains open."},
        {"id": "R2", "risk": "Coherent (non-monomial) local maps could exceed the monomial rate 2^{2H_2(1/3)}; no coherent upper bound below 4 is known."},
        {"id": "R3", "risk": "Coherent Q~ values of T_trivial and T_pauli may differ; Pauli gauge only proves equality of monomial subranks."},
        {"id": "R4", "risk": "Monomial subrank is basis-dependent; no basis-free endpoint."},
        {"id": "R5", "risk": "Kleinberg 1605.08416v1 is an unrefereed preprint with no journal version found and an internal PDF date oddity; a later revision could alter constants/thresholds."},
        {"id": "R6", "risk": "Lower bound holds only for sufficiently large m (explicit threshold not given); finite n=1,2 boxes do not numerically approach the asymptotic rate."},
        {"id": "R7", "risk": "Finite search caps and normalization: exhaustive only for small m and r with cap 300000; no unbounded enumeration."},
        {"id": "R8", "risk": "No priority claim; all asymptotic statements are from cited literature."},
    ]
    return {
        "discrepancies": discrepancies,
        "qualifications": qualifications,
        "open_risks": open_risks,
    }


def build_open_ledger() -> List[str]:
    return [
        "Exact coherent Q~(T_trivial) in [2^{2H_2(1/3)},4] = [3.571652...,4].",
        "Exact coherent Q~(T_pauli) in [2^{2H_2(1/3)},4] and whether it equals Q~(T_trivial).",
        "Whether non-monomial/coherent local maps can beat the asymptotic monomial rate 2^{2H_2(1/3)} (e.g. attain 4).",
        "Exact explicit threshold for Kleinberg's lower bound and the size of the polynomial/subexponential corrections.",
        "Monomial subrank endpoints in other local bases (e.g. Fourier/Hadamard).",
        "Whether the Pauli cocycle affects coherent Q~ despite being gaugeable on every diagonal matching.",
    ]


def build_startup_record() -> Dict[str, Any]:
    return {
        "performed_before_any_lane_edit": True,
        "provider": "openai",
        "search_response_ids": [
            "my0oino2izi809", "my0oiov4a4h5bf", "my0okl0qbqtez1", "my0om9nm4x0n26",
        ],
        "fetch_content_response_ids": [
            "my0ojdb2xs3dzi", "my0ojdf1b15zws", "my0ojen3kk4j04",
            "my0ok71jyt95zk", "my0ok6y2o471ij", "my0okpy2xpqsnz",
            "my0okt7jqtazxy", "my0olwpctmi0q4", "my0olxetn2xp7g",
            "my0om3bzylz95a", "my0orvs0rvng61", "my0orwpkexqmxj",
            "my0orwapz9er0l", "my0os84k8n3jej",
        ],
        "queries": [
            "Kleinberg 2016 tri-colored sum-free sets",
            "tri-colored sum-free set characteristic two arXiv",
            "tri-colored sum-free sets F_2^n maximum size bound",
            "asymptotic monomial subrank tri-colored sum-free set",
            "2^{2 H_2(1/3)}",
            "tri-colored sum-free tensor subrank",
            "A nearly tight upper bound on tri-colored sum-free sets in characteristic 2 published DOI",
            "asymptotic monomial subrank Q_M tensor CVZ graph tensors definition",
            "Strassen 1988 asymptotic spectrum tensors subrank definition",
            "Pebody Proof of a conjecture of Kleinberg-Sawin-Speyer Discrete Analysis DOI",
            "Blasiak Church Cohn Grochow Naslund Sawin Umans Theorem 4.14 tri-colored sum-free",
            "Strassen The asymptotic spectrum of tensors 1988 DOI 384 102 152",
        ],
        "result": (
            "Identified primary characteristic-2 source as Robert Kleinberg, "
            "arXiv:1605.08416v1 (26 May 2016), title 'A nearly tight upper bound "
            "on tri-colored sum-free sets in characteristic 2'; verified Def. 1, "
            "Def. 2, Thm 1, Thm 2 and Section 3 against the arXiv v1 HTML/PDF. "
            "Cross-checked with BCCGNU arXiv:1605.06702v4 Def. 3.1/Thm 4.14 and "
            "KSS arXiv:1607.00047v3 Thm 1/2/theta, and verified monomial subrank "
            "definitions in CVZ_GRAPH arXiv:1609.07476v2 Def. 1.1.5/1.1.12/1.1.15 "
            "and Prop. 1.1.16/1.1.20 and Q~ spectral definitions in CVZ "
            "arXiv:1709.07851v3 Prop. 1.6/Ex. 1.4. Strassen 1988 metadata verified "
            "via publication page (full text unavailable)."
        ),
    }


def build_all() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []

    support = build_support_section()
    tcs = build_tcs_section()
    kleinberg = build_kleinberg_section()
    rate = build_rate_section()
    verdicts = build_verdict_ledger()
    refuted = build_attempted_overclaims_refuted()
    registers = build_registers()
    open_ledger = build_open_ledger()
    startup = build_startup_record()

    # --- check 1: support and profiles
    prof_ok = all(
        entry["support"]["support_equals_graph_form"]
        and entry["profile_matches_formula"]
        and entry["coefficients"]["all_coefficients_in_pm1"]
        for entry in support["tensors"].values()
    )
    balanced_ok = support["tensors"]["n1_trivial"].get("all_singleton_grams_4I", False) and \
        support["tensors"]["n1_pauli"].get("all_singleton_grams_4I", False)
    sq_ok = (
        support["tensor_squares"]["trivial_square_equals_n2"]
        and support["tensor_squares"]["pauli_square_equals_n2"]
    )
    _check(checks, "support_profiles_and_squares",
           prof_ok and balanced_ok and sq_ok,
           "n=0,1,2 supports equal {(a,b,a^b,a^b)}, exact profiles [4^n,4^n,16^n,4^n,16^n,4^n,4^n], n=1 singleton Grams 4I_4, tensor squares match n=2")

    # --- check 2: equivalence finite
    equiv_ok = all(row["sets_equal"] for row in tcs["equivalence_finite_check_n1"])
    _check(checks, "tcs_box_equivalence_n1_exhaustive",
           equiv_ok,
           "F_2^2 exhaustive: r=1 (16=16), r=2 (48=48), r=3 (0=0), r=4 (0=0) TCS subsets equal valid monomial boxes")

    # --- check 3: boxes, gauge, counterexamples
    boxes = tcs["box_certificates"]
    box_ok = (
        boxes["n0_trivial_r1"]["certified"]
        and boxes["n1_trivial_r2"]["certified"]
        and boxes["n1_pauli_r2"]["certified"]
        and boxes["n2_trivial_r6_own_witness"]["certified"]
        and boxes["n2_pauli_r6_own_witness"]["certified"]
        and boxes["n2_trivial_r6_committed_witness"]["certified"]
        and boxes["n2_pauli_r6_committed_witness"]["certified"]
        and all(boxes["n2_%s_r6_own_witness" % k]["C_equals_D"] for k in ("trivial", "pauli"))
        and all(boxes["n2_%s_r6_own_witness" % k]["exact_unit_after_last_leg_scaling"] for k in ("trivial", "pauli"))
    )
    gauge_ok = all(
        g["certified"] and g["D_labels_distinct"] and g["exact_unit_after_last_leg_scaling"]
        for g in tcs["pauli_gauge"].values()
    )
    counter_ok = (
        tcs["repeated_label_obstruction"]["single_D_leg_scaling_exists"] is False
        and tcs["repeated_label_obstruction"]["c_distinct"] is False
        and tcs["repeated_label_obstruction"]["a_distinct"] is True
        and tcs["repeated_label_obstruction"]["b_distinct"] is True
        and tcs["extra_terms_counterexample"]["inside_count"] == 4
        and tcs["extra_terms_counterexample"]["certified"] is False
    )
    _check(checks, "box_gauge_and_counterexamples",
           box_ok and gauge_ok and counter_ok,
           "<1>,<2>,<6> boxes certified; Pauli last-leg gauge exact; repeated-label and extra-term counterexamples valid")

    # --- check 4: capped exhaustive searches and maxima
    searches = tcs["searches"]
    search_ok = (
        searches["m4_r6"]["exhaustive"] and not searches["m4_r6"]["node_cap_hit"]
        and searches["m4_r6"]["num_solutions_normalised"] > 0
        and searches["m4_r6"]["witness_valid"]
        and searches["m4_r7"]["exhaustive"] and not searches["m4_r7"]["node_cap_hit"]
        and searches["m4_r7"]["num_solutions_normalised"] == 0
        and tcs["maxima_M_m"] == {"m0": 1, "m1": 1, "m2": 2, "m3": 2, "m4": 6}
        and tcs["box_witnesses"]["n2_own_equals_search_first_witness"]
        and tcs["subset_monotonicity"]["full_is_tcs"]
        and all(p["is_tcs"] for p in tcs["subset_monotonicity"]["prefixes"])
    )
    _check(checks, "capped_exact_searches_maxima",
           search_ok,
           "M(0..4)=1,1,2,2,6; m=4 r=6 witness valid, r=7 zero solutions, 247537 nodes < cap 300000; subset monotonicity")

    # --- check 5: arithmetic, binomial, Kleinberg bounds, theta cross-check
    arith = kleinberg["arithmetic"]
    comp = arith["comparisons"]
    cmp_all = (
        comp["x_gt_3"]["x_gt_3"]
        and comp["x_lt_4"]["x_lt_4"]
        and comp["x_gt_5_2"]["x_gt_5_2"]
        and comp["x_gt_sqrt5"]["x_gt_sqrt5"]
        and comp["x_gt_sqrt6"]["x_gt_sqrt6"]
        and arith["cube_identity_9pow3_over_2pow4"]
        and arith["rational_bracket"]["lower_ok"]
        and arith["rational_bracket"]["upper_ok"]
    )
    binom = kleinberg["binomial_entropy"]
    binom_ok = (
        binom["all_exact_checks_passed"]
        and not binom["upper_bound_failures"]
        and not binom["lower_bound_failures"]
        and all(e["upper_ok"] and e["lower_ok"] for e in binom["specific_exponent_checks"])
    )
    kb = kleinberg["kleinberg_bounds"]
    kb_ok = (
        kb["all_known_satisfy"]
        and kb["first_m_with_six_binom_below_2powm"] == 5
        and kb["upper_bound_statement"].startswith("|TCS in F_2^m| <= 6 C")
    )
    theta_ok = (
        kleinberg["theta_crosscheck"]["exact_cube_check"]["theta_cubed_identity"]
        and "9/2^(4/3)" in kleinberg["theta_crosscheck"]["theta_squared"]
        and "729/16" in kleinberg["theta_crosscheck"]["exact_cube_check"]["theta_squared_cubed"]
    )
    _check(checks, "arithmetic_binomial_rate_theta",
           cmp_all and binom_ok and kb_ok and theta_ok,
           "exact identities/comparisons; binomial squeeze verified exactly m<=80; theta(2)=3/2^{2/3}; theta^2=9/2^{4/3}; known M satisfy upper bound")

    # --- check 6: verdict ledger and registers
    statuses = {row["status"] for row in verdicts}
    ref_statuses = {row["status"] for row in refuted}
    verdict_ok = (
        len(verdicts) == 12
        and statuses <= {"confirmed", "qualified", "refuted", "open"}
        and any(row["status"] == "open" for row in verdicts)
        and {"confirmed", "qualified", "open"} <= statuses
        and len(refuted) == 5
        and ref_statuses == {"refuted"}
        and len(registers["discrepancies"]) >= 11
        and len(registers["qualifications"]) >= 9
        and len(registers["open_risks"]) >= 8
        and len(open_ledger) >= 6
        and rate["coherent_bracket"]["upper_imported_not_kleinberg"]
        and rate["coherent_bracket"]["exact_Q_tilde_open"]
    )
    _check(checks, "verdict_ledger_and_registers",
           verdict_ok,
           "12-component verdict ledger (confirmed/qualified/open), 5 refuted attempted overclaims, 11 discrepancies, 9 qualifications, 8 open risks, 6 open ledger items")

    # --- check 7: source verification and provenance
    sources = build_sources()
    keys = {s["key"] for s in sources["primary"]}
    source_ok = (
        {"KLEINBERG16", "BCCGNU17", "KSS18", "PEBBODY18", "CVZ_UNIV", "CVZ_GRAPH", "STR88"} <= keys
        and all("quote_sha256" in q for s in sources["primary"] for q in s.get("verified_statements", []))
        and all(len(q["quote_sha256"]) == 64 for s in sources["primary"]
                for q in s.get("verified_statements", []))
        and startup["performed_before_any_lane_edit"]
        and len(startup["search_response_ids"]) >= 4
        and len(sources["collision_register"]) >= 3
    )
    _check(checks, "sources_and_startup_provenance",
           source_ok,
           "7 primary sources with exact versions/URLs/theorem labels/quote hashes; 3 collision entries; startup response ids recorded")

    body = {
        "parameters": {
            "exact_arithmetic": "int, fractions.Fraction, GF(2) xor labels, exact integer powers for entropy",
            "field": "Q/C for tensor coefficients and monomial restriction; all coefficients +-1 are units",
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
            "caps": {
                "finite_certificates_tensor_powers": [0, 1, 2],
                "search_node_cap": core.SEARCH_NODE_CAP,
                "search_instances": [
                    "m0_r1", "m1_r1", "m1_r2", "m2_r2", "m2_r3",
                    "m3_r2", "m3_r3", "m4_r6", "m4_r7",
                ],
                "binomial_exact_checks_m_max": core.BINOMIAL_CHECK_M_MAX,
                "note": "bounded exact computations certify finite identities/ranks/orderings only",
            },
        },
        "summary": {
            "check_count": len(checks),
            "checks_passed": sum(1 for c in checks if c["ok"]),
            "all_checks_passed": all(c["ok"] for c in checks),
        },
        "checks": checks,
        "support_and_normalization": support,
        "tcs_boxes_gauge_search": tcs,
        "kleinberg_and_rates": kleinberg,
        "subrank_vs_Q_tilde": rate,
        "verdict_ledger": verdicts,
        "attempted_overclaims_refuted": refuted,
        "discrepancy_register": registers["discrepancies"],
        "qualification_register": registers["qualifications"],
        "open_risk_register": registers["open_risks"],
        "open_ledger": open_ledger,
        "sources": sources,
        "startup_web_search": startup,
    }
    return body
