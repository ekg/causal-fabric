"""Source ledger, novelty verdicts, clash register and check assembly for
round18_source_novelty2.

Committed sibling lanes and root documents are read only as text/JSON/TSV
(never imported, executed or edited).  All hashes are SHA-256 over declared
ASCII strings or committed file bytes.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE = "round18_source_novelty2"
OWNER = "round18-source-novelty2"
PREFIX = "R18SRC2-"

# ---------------------------------------------------------------------------
# startup searches and fetch records (this lane; my0z... ids)
# ---------------------------------------------------------------------------

SEARCHES = [
    {"response_id": "my0z1b3in17r97", "queries": [
        "subrank tensor four-party flattening rank bound Sylvester rank inequality",
        "exact subrank of matrix multiplication tensor Q(M_5) Q(M_4)",
        "quadratic bound exact subrank of matrix multiplication (a+1)bc/(b+c)"],
     "outcome": "Hexagon note and general subrank literature located; no prior match for crossing-cut Sylvester bound"},
    {"response_id": "my0z16oss260oo", "queries": [
        "arXiv 2503.22633 moment polytope of matrix multiplication is not maximal authors",
        "Wigderson Zuiddam asymptotic spectra theory applications extensions Bulletin AMS DOI",
        "Vrana Zuiddam asymptotic spectrum of tensors is connected arXiv 2611.34664"],
     "outcome": "2503.22633 six-author list; WZ25 Bull. AMS 63 (2026) 199-331 DOI 10.1090/bull/1880; VZ26 two authors"},
    {"response_id": "my0z1u5co3dpwe", "queries": [
        "subrank of tensor powers group algebra tensor T_trivial T_pauli 4^n coherent",
        "subrank of determinant tensor Alt_3 det_3 exact subrank 2",
        "asymptotic spectrum of bipartite tensors matrices consists only of rank"],
     "outcome": "no prior match for 4^n-2 bound; det_3 subrank pointers; bipartite spectral triviality context"},
    {"response_id": "my0z1u54hg40to", "queries": [
        "entanglement polytope moment polytope flat tensor maximally mixed majorization Schur",
        "Koszul flattenings border rank Landsberg Ottaviani equations secant varieties DOI",
        "Ilten Teitler product ranks 3x3 determinant permanent Theorem 3.1"],
     "outcome": "WDGC13 context; LO12 DOI; Ilten-Teilter Theorem 3.1 quote"},
    {"response_id": "my0z3ucmybqvp1", "queries": [
        "subrank determinant tensor 3x3 equals 2",
        "subrank det_3 OR determinant tensor exact value",
        "subrank alternating tensor OR Levi-Civita 2"],
     "outcome": "det_3 rank literature; GZ25 next-gap paper surfaced"},
    {"response_id": "my0z40nszn3mp9", "queries": [
        "four-party tensor subrank flattening rank Sylvester inequality bound 2r^2",
        "subrank tensor upper bound 2r^2 OR N^2/2 OR N/sqrt(2)",
        "subrank of 4-tensor balanced invertible flattening bound"],
     "outcome": "no prior source for the crossing-cut Sylvester bound; Sylvester-rank-method context (Wang-Seigal)"},
    {"response_id": "my0z4hrem4dd6o", "queries": [
        "determinant tensor subrank 2 OR subrank is 2",
        "det_3 subrank upper bound slices skew-symmetric",
        "Lampert Moshkovitz Slice Rank Partition Rank Determinant ITCS 2026"],
     "outcome": "slice/partition rank of determinant (Lampert-Moshkovitz ITCS 2026) distinct from subrank"},
    {"response_id": "my0z8rmuxotkx1", "queries": [
        "Hernandez Serrano Martin del Rey closed formula inverse reversible cellular automaton (2R+1)-cyclic rule Applied Mathematics Computation 357 2019",
        "Martin del Rey Note on the Reversibility Elementary Cellular Automaton 150 Periodic Boundary Conditions 2013",
        "Martin Odlyzko Wolfram Algebraic Properties of Cellular Automata Communications in Mathematical Physics 93 1984 DOI"],
     "outcome": "HSMR2019, del Rey 2013 and MOW1984 metadata/DOIs verified"},
    {"response_id": "my0z8yg8wc2f3o", "queries": [
        "Landsberg 111-algebra Rendiconti Istituto Matematica Universita Trieste 54 2022 DOI",
        "Derksen Makam On non-commutative rank and tensor rank maxrank ncrank Definition 1.3 Definition 1.9",
        "number of invertible circulant matrices over GF(2) unit group F_2[x]/(x^n-1) formula"],
     "outcome": "Landsberg survey DOI; DM18 Def 1.3/1.9; standard unit-count formula located"},
    {"response_id": "my0z96yrh7yxxw", "queries": [
        "Bremner Hu Kruskal theorem invariants 2x2x2 arrays arXiv 1106.5068",
        "1106.5068 Bremner Bickis Soltanifar Cayley hyperdeterminant",
        "cyclic code dual reciprocal polynomial generator decimation multiplier automorphism"],
     "outcome": "Bremner-Bickis-Soltanifar author mismatch confirmed; cyclic-code multiplier/dual background"},
    {"response_id": "my0z9lkmz714mn", "queries": [
        "Q(M_3) OR subrank of matrix multiplication 3x3 equals 6",
        "subrank matrix multiplication r(r+1)/2 upper bound exact subrank",
        "subrank tensor powers 4^n coherent trivial Pauli 4^n-2 bound"],
     "outcome": "no prior match for exact Q(M_3)=6 or 4^n-2; generic subrank literature distinct"},
    {"response_id": "my0zb8rx2l5u91", "queries": [
        "entanglement polytope three qubits W class inequality lambda_1+lambda_2+lambda_3 >= 2 Higuchi Sudbery Szulc",
        "111-algebra Landsberg survey secant varieties complexity matrix multiplication Definition 7.3 Theorem 7.4",
        "Secant varieties and the complexity of matrix multiplication Landsberg Trieste pdf 111-algebra"],
     "outcome": "W upper-pyramid inequality confirmed by secondary slides (not verbatim in WDGC13 main text); Landsberg22 Def 7.3/Thm 7.4"},
]

FETCH_RECORDS = [
    {"url": "https://export.arxiv.org/api/query?id_list=...25 ids...", "response_id": "my0z1ynag23h6z",
     "status": "fetched", "note": "authoritative arXiv atom metadata for 25 sources"},
    {"url": "https://arxiv.org/abs/2408.07550", "response_id": "my0z1yn1iosork",
     "status": "fetched", "note": "Pielasa-Safranek-Shatsila exact generic subrank (context)"},
    {"url": "https://arxiv.org/html/2611.34664v1", "response_id": "my0z2s48jgq50v",
     "status": "fetched", "note": "VZ26 full HTML: abstract k>=3 vs Theorem 1.1 k>=2; two authors; Strassen [Str88]"},
    {"url": "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
     "response_id": "my0z2tr5oospc5", "status": "fetched",
     "note": "WZ25 PDF: Definition 2.9, Example 2.21, Theorem 4.22 (Strassen [Str87])"},
    {"url": "https://r.jina.ai/https://hexagonmath.org/2612.04515v1", "response_id": "my0z3pa5kkicxr",
     "status": "fetched_via_mirror", "note": "Hexagon note landing page (AI-generated provenance)"},
    {"url": "https://arxiv.org/html/2503.22633v1", "response_id": "my0z3p9kyykzw0",
     "status": "fetched", "note": "2503.22633: Definition 1.1, Thm 1.2/1.4/1.6, p_4, Delta(U_m)=full m=2,3,4"},
    {"url": "https://drops.dagstuhl.de/storage/00lipics/lipics-vol234-ccc2022/LIPIcs.CCC.2022.9/LIPIcs.CCC.2022.9.pdf",
     "response_id": "my0z3w7mzff3kw", "status": "fetched",
     "note": "Derksen-Makam-Zuiddam generic subrank/jump context"},
    {"url": "https://export.arxiv.org/pdf/2503.17273", "response_id": "my0z41f0u1lf1n",
     "status": "fetched", "note": "Biaggi-Draisma-Eggleston real subrank; quaternion multiplication subrank 2"},
    {"url": "https://arxiv.org/pdf/2307.06115", "response_id": "my0z4vrc6vgkko",
     "status": "fetched", "note": "Gesmundo-Zuiddam: Lemma 2.5 Q~(D)=3; Theorem 2.6; Lemma 4.3"},
    {"url": "https://arxiv.org/html/1801.00496", "response_id": "my0z7lzmdxn3dq",
     "status": "fetched", "note": "Krishna-Makam arXiv version (Prop 3.3 numbering)"},
    {"url": "https://arxiv.org/abs/math/0307321", "response_id": "my0z7lnjn0pq39",
     "status": "fetched", "note": "Cohn-Umans abstract/FOCS metadata"},
    {"url": "https://www.ias.edu/sites/default/files/KrishnaMakam_On.pdf",
     "response_id": "my0z7sa2fqwnve", "status": "fetched",
     "note": "Krishna-Makam published ELA version: Theorem 1.3, Proposition 3.5, 5-term decomposition, skew structure tensor remark"},
    {"url": "https://arxiv.org/pdf/math/0307321", "response_id": "my0z7s694g7j71",
     "status": "fetched", "note": "Cohn-Umans PDF: Section 1.3 Wedderburn fact"},
    {"url": "https://arxiv.org/html/2002.09472v3", "response_id": "my0z9cvxract2n",
     "status": "fetched", "note": "KMZ20: Theorems 1,2,3, analytic-rank paragraph, CLVW m^2-m bound, algebraically closed field"},
    {"url": "https://ar5iv.labs.arxiv.org/html/1709.07851", "response_id": "my0za7mrjs2huz",
     "status": "fetched", "note": "CVZ18: Thm 1.1/3.24/3.30, Cor 3.31/5.7, Ex 1.4, Prop 1.6"},
    {"url": "https://ar5iv.labs.arxiv.org/html/1208.0365", "response_id": "my0za5n99aca2u",
     "status": "fetched", "note": "WDGC13: upper pyramid description, four-qubit W inequality"},
    {"url": "https://ar5iv.labs.arxiv.org/html/2208.00857", "response_id": "my0zbdpakcc0x6",
     "status": "fetched", "note": "Landsberg Trieste survey: Definition 7.3 / Theorem 7.4 (111-algebra, cites [32])"},
    {"url": "https://ar5iv.labs.arxiv.org/html/1606.06701", "response_id": "my0zd8w9b73jjd",
     "status": "fetched", "note": "DM18: Definition 1.3, 1.9, Example 1.6, Proposition 1.11"},
    {"url": "https://gredos.usal.es/bitstream/handle/10366/161854/06[HM]AMC.pdf?isAllowed=y&sequence=1",
     "response_id": "my0zdbspxbpbta", "status": "fetched",
     "note": "HSMR2019: abstract, Theorems 1-5, Theorem 4 D_k(x^3), Section 5.1 typo"},
    {"url": "https://www.romjist.ro/content/pdf/08-amdelrey.pdf", "response_id": "my0zdjnn28718u",
     "status": "fetched", "note": "del Rey 2013: Proposition 1, Theorem 2, Theorem 3, Corollary 4"},
    {"url": "https://r.jina.ai/https://hexagonmath.org/pdf/2612.04515v1", "response_id": "my0zk6fgb09ok8",
     "status": "fetched_via_mirror", "note": "Hexagon 7-page PDF text: Theorem 1/2, Eq (2), witnesses, AI disclosure, prior work"},
    {"url": "https://r.jina.ai/https://journals.uwyo.edu/index.php/ela/article/view/5107",
     "response_id": "my0zk97irnnyqk", "status": "fetched_via_mirror",
     "note": "ELA article landing page (abstract, June 10 2021; DOI not printed on page)"},
    {"url": "https://journals.uwyo.edu/index.php/ela/article/download/5107/5585",
     "response_id": None, "status": "fetch_failed", "note": "direct PDF download failed; IAS PDF used instead"},
]


def _quote(key: str, text: str) -> dict:
    return {"key": key, "text": text, "sha256": core.sha256_text(text)}


def _src(sid: str, authors, title, version, url, doi, venue, response_ids,
         fetch_status, theorem_labels, quotes, caveats) -> dict:
    return {
        "id": sid, "authors": authors, "title": title, "version": version,
        "url": url, "doi": doi, "venue": venue, "response_ids": response_ids,
        "fetch_status": fetch_status, "theorem_labels": theorem_labels,
        "quotes": quotes, "caveats": caveats,
        "verification": "fetched primary text / arXiv API metadata",
    }


def build_sources() -> list:
    return [
        _src("CVZ18", ["Matthias Christandl", "Peter Vrana", "Jeroen Zuiddam"],
             "Universal points in the asymptotic spectrum of tensors",
             "arXiv:1709.07851v3 (26 May 2018)",
             "https://arxiv.org/abs/1709.07851", "10.1090/jams/996",
             "J. Amer. Math. Soc. 36(1) (2023) 31-79",
             ["my0z1ynag23h6z", "my0za7mrjs2huz"], "fetched",
             ["Theorem 1.1", "Example 1.4", "Proposition 1.6", "Theorem 3.24",
              "Theorem 3.30", "Corollary 3.31", "Corollary 5.7", "Section 1.1 axioms (a)-(d)"],
             [_quote("axioms",
                     "Such maps are called spectral points. Here ... (a) monotone under restriction >= (b) multiplicative under tensor product (c) additive under direct sum (d) normalised to have value n at the unit tensor <n>."),
              _quote("prop16",
                     "Proposition 1.6. Let X subset T be a semiring. Let (Delta, phi) be an asymptotic spectrum of X. Let a in X. Then Q~(a) = min_{xi in Delta} phi(a)(xi) and R~(a) = max_{xi in Delta} phi(a)(xi)."),
              _quote("thm324",
                     "Theorem 3.24. Let theta in P(B). Then E^theta(t) >= E_theta(t)."),
              _quote("thm330",
                     "Theorem 3.30. Let theta in P_s(B). Then E^theta(t) = E_theta(t)."),
              _quote("cor331",
                     "Corollary 3.31. Let theta in P_s(B). Then F^theta = F_theta is a point in the asymptotic spectrum Delta(T), a universal spectral point."),
              _quote("cor57",
                     "Corollary 5.7. For complex tensors, asymptotic slice rank exists and equals the minimum value of the support functionals over theta in P([k]), SR~(t) := lim_{n->infty} slicerank(t tensor n)^{1/n} = min_{theta in P([k])} 2^{E^theta(t)}.")],
             "No Remark 1.7 in fetched ar5iv text; theorem numbers verified."),
        _src("KMZ20V3", ["Swastik Kopparty", "Guy Moshkovitz", "Jeroen Zuiddam"],
             "Geometric rank of tensors and subrank of matrix multiplication",
             "arXiv:2002.09472v3 (26 Apr 2023)",
             "https://arxiv.org/abs/2002.09472", "10.19086/da.73322",
             "Discrete Analysis 2023:1; CCC 2020 LIPIcs 169 Art. 35 DOI 10.4230/LIPIcs.CCC.2020.35",
             ["my0z1ynag23h6z", "my0z9cvxract2n"], "fetched",
             ["Theorem 1 / body Theorem 4.1", "Theorem 2 / body Theorem 5.1",
              "Theorem 3 / body Theorem 6.1", "Section 1.2 analytic rank paragraph"],
             [_quote("thm1", "Theorem 1. For any tensor T, Q(T) <= GR(T) <= SR(T)."),
              _quote("thm2", "Theorem 2. For any tensor T, Qbar(T) <= GR(T)."),
              _quote("thm3",
                     "Theorem 3. For any positive integers e <= h <= l, Qbar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) if e+h >= l, eh otherwise. In particular, ... Q(<m,m,m>) <= Qbar(<m,m,m>) = GR(<m,m,m>) = ceil(3m^2/4) for any m in N."),
              _quote("ar",
                     "Q(T) <= AR(T)/AR(I_1) <= R(T) where AR(I_1) = -log_p(1-(1-1/p)^2). The upper bound was proven in [BHH+20]. ... The lower bound is essentially by Lovett [Lov19]."),
              _quote("clvw",
                     "Our result improves the previously best known upper bound on the subrank of matrix multiplication of Christandl, Lucia, Vrana and Werner [CLVW20], which was Q(<m,m,m>) <= m^2 - m.")],
             "Field scope: algebraically closed field F (e.g. C); border/GR statements used over C; k=4 analytic-rank extension not proved in source."),
        _src("VZ26", ["Peter Vrana", "Jeroen Zuiddam"],
             "The asymptotic spectrum of tensors is connected",
             "arXiv:2611.34664v1 (25 Nov 2026; manuscript Nov 2 2026)",
             "https://arxiv.org/abs/2611.34664", "10.48550/arXiv.2611.34664",
             "unrefereed preprint", ["my0z16oss260oo", "my0z2s48jgq50v"], "fetched",
             ["Theorem 1.1 (= Theorem 3.1)", "Theorem 1.9 (= Theorem 6.8)", "Theorem 2.4",
              "Corollary 1.2"],
             [_quote("abstract",
                     "We prove path-connectedness of the asymptotic spectrum of complex tensors of every fixed order k >= 3: every spectral point is connected by a path to every one leg versus the rest flattening rank. In particular, the asymptotic spectrum evaluated at any fixed tensor is a closed interval, answering a question of Strassen."),
              _quote("thm11",
                     "Theorem 1.1 ([Theorem 3.1]). Let k >= 2, and let Delta be the asymptotic spectrum of complex k-tensors. For every i in [k] and every f in Delta, there is a path in Delta from f to R_i. ... Delta is contractible."),
              _quote("nonmult",
                     "for k >= 3, asymptotic rank and asymptotic subrank are themselves not in Delta_F, since they are not multiplicative (use <2,2,2> = <2,1,1> tensor <1,2,1> tensor <1,1,2> and R~(<2,2,2>) < 8, Q~(<2,2,2>) = 4, R~(<2,1,1>) = 2, Q~(<2,1,1>) = 1)"),
              _quote("strassen",
                     "Strassen [Str88, (1.3)] showed that the exponent omega satisfies 2^omega = R~(<2,2,2>).")],
             "unrefereed 2026 preprint; abstract k>=3 vs Theorem 1.1 k>=2 internal discrepancy; two authors."),
        _src("WZ25", ["Avi Wigderson", "Jeroen Zuiddam"],
             "Asymptotic spectra: theory, applications and extensions",
             "author final PDF 2025; Bull. Amer. Math. Soc. 63(2) (2026) 199-331",
             "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
             "10.1090/bull/1880", "Bull. Amer. Math. Soc. 63(2) (2026) 199-331",
             ["my0z16oss260oo", "my0z2tr5oospc5"], "fetched",
             ["Definition 2.9", "Example 2.21", "Theorem 4.22", "Example 4.7 recursion"],
             [_quote("thm422",
                     "Theorem 4.22 (Strassen [Str87]). For every m in N, Q~(MM_m) = m^2. In particular, Q~(MM_2) = 4."),
              _quote("def29",
                     "Definition 2.9 (Asymptotic subrank). For every a in R the asymptotic subrank Q~_P(a) is defined as the supremum of Q_P(a^n)^{1/n} over all n in N_{>=1}."),
              _quote("recursion",
                     "Recall from Example 2.21 that the matrix multiplication tensors MM_{a,b,c} have the recursive property that MM_{a,b,c} tensor MM_{d,e,f} = MM_{ad,be,cf}.")],
             "Published volume/DOI verified; author-final 2025 PDF fetched. Q~(MM_m)=m^2 attributed to Strassen [Str87]."),
        _src("HEXAGON2612", ["George Vengrovski (submitting contributor; AI-generated work)"],
             "A quadratic bound for the exact subrank of matrix multiplication",
             "hexagon:2612.04515v1, Version 1, 20 Dec 2026 (page submitted 19 Dec 2026), 7 pages",
             "https://hexagonmath.org/2612.04515v1", "no DOI (hexagon:2612.04515v1)",
             "HEX 1.0, unrefereed AI-generated work", ["my0z3pa5kkicxr", "my0zk6fgb09ok8"],
             "fetched_via_mirror",
             ["Theorem 1", "Theorem 2", "Lemma 3", "Eq (2)", "Lemmas 4-8", "Proposition 7"],
             [_quote("thm1",
                     "Theorem 1. For every field and all positive dimensions, Q(b, a, c) <= (a + 1) bc / (b + c), Q_r <= r(r + 1)/2. The rectangular bound also holds after either cyclic permutation."),
              _quote("thm2",
                     "Theorem 2. For positive r, equality Q_r = r(r + 1)/2 holds if and only if r in {1, 3}. In particular, (Q_1, Q_2, Q_3, Q_4) = (1, 2, 6, 9), 12 <= Q_5 <= 14."),
              _quote("ai",
                     "AI systems developed the mathematical arguments, drafted and revised the manuscript, wrote the Lean formalization and finite checks, and performed the mathematical and bibliographic reviews. ... No separate human verification is reported."),
              _quote("eq2", "sn <= b j(j + 1) + c(s - j)(s - j - 1)."),
              _quote("witness",
                     "For r = 1, 2 take the r diagonal triples. For r >= 3 choose a derangement pi of {1, ..., r - 1} and take (0, i, i), (i, 0, i), (i, pi(i), 0) (1 <= i < r)."),
              _quote("prior",
                     "The general value remains open. Theorem 1 also appeared in our earlier note on triangle-free matrices [T, Section 8].")],
             "Unrefereed AI-generated note; Lean 4.33.1 archive and earlier note [T] not fetched; no separate human verification; numeric id collides with unrelated arXiv:2612.04515."),
        _src("GESMUNDO_ZUIDDAM25", ["Fulvio Gesmundo", "Jeroen Zuiddam"],
             "The next gap in the subrank of 3-tensors",
             "arXiv:2307.06115v2 (12 May 2025), 9 pp",
             "https://arxiv.org/abs/2307.06115", "10.48550/arXiv.2307.06115",
             "unrefereed arXiv v2", ["my0z3ucmybqvp1", "my0z4vrc6vgkko"], "fetched",
             ["Lemma 2.5", "Theorem 2.6", "Lemma 2.4", "Theorem 2.3", "Lemma 4.3"],
             [_quote("D",
                     "Let D in K^3 tensor K^3 tensor K^3 be defined by D = e_1 tensor e_2 tensor e_3 - e_1 tensor e_3 tensor e_2 + e_2 tensor e_1 tensor e_3 - e_2 tensor e_3 tensor e_1 + e_3 tensor e_1 tensor e_2 - e_3 tensor e_2 tensor e_1. In other words, D is the unique up to rescaling fully skew-symmetric tensor e_1 ^ e_2 ^ e_3 in Lambda^3 K^3. As a trilinear map, it takes three vectors in K^3 to the determinant of the 3x3 matrix whose columns are the three vectors."),
              _quote("lem25",
                     "Lemma 2.5. Q~(D) = 3. Proof. The value of Q~(D) is at most 3 because the flattenings ranks of D are 3. The lower bound follows from a standard application of the support functional method of Strassen [Str91, Proposition 5.4]."),
              _quote("thm26",
                     "Theorem 2.6. For every nonzero T in K^{n_1} tensor K^{n_2} tensor K^{n_3}, exactly one of the following is true: (a) Q~(T) = 1; (b) Q~(T) = c_1 = 2 h(1/3) ~ 1.88988; (c) Q~(T) = 2; (d) Q~(T) >= c_2 ~ 2.68664."),
              _quote("lem43",
                     "Lemma 4.3. Suppose r_1, r_2, r_3 >= 3. ... If q_i, q_j = 2, then q_k = 2 and T is isomorphic to D."),
              _quote("prior",
                     "The value of Q~(D) was computed implicitly in [CW90] and more explicitly in [CGLV22].")],
             "Priority collision: Q~(Alt_3)=Q~(D)=3 is proved here (Lemma 2.5), contrary to R18MMD-10."),
        _src("KRISHNA_MAKAM21", ["Siddharth Krishna", "Visu Makam"],
             "On the tensor rank of the 3x3 permanent and determinant",
             "published version; Electron. J. Linear Algebra 37 (2021) 425-433",
             "https://www.ias.edu/sites/default/files/KrishnaMakam_On.pdf",
             "10.13001/ela.2021.5107 (lane-recorded; not printed on fetched page)",
             "Electron. J. Linear Algebra 37 (2021) 425-433",
             ["my0z7lzmdxn3dq", "my0z7sa2fqwnve", "my0zk97irnnyqk"], "fetched",
             ["Theorem 1.3", "Proposition 3.5", "Corollary 2.1", "Remark 2.2", "Problem 3.7"],
             [_quote("thm13",
                     "Theorem 1.3. For any field K, the tensor rank of det_3 is 5."),
              _quote("prop35",
                     "Proposition 3.5 ([9]). If char K != 2, then trk(det_3) = brk(det_3) = 5."),
              _quote("skew",
                     "the tensor det_3 is the structure tensor for the skew-symmetric matrix-vector product (up to a relabeling of coordinates) whose tensor rank was studied but not determined precisely [19, Proposition 12]."),
              _quote("decomp",
                     "det_3 = (e_2+e_3) tensor e_1 tensor e_2 - (e_1+e_3) tensor e_2 tensor e_1 - e_2 tensor (e_1+e_3) tensor (e_2+e_3) + (e_2-e_1) tensor e_3 tensor (e_1+e_2+e_3) + e_1 tensor (e_2+e_3) tensor (e_1+e_3).")],
             "Published numbering verified (Proposition 3.5); arXiv:1801.00496 numbered Proposition 3.3. DOI not printed on landing page."),
        _src("ILTEN_TEITLER16", ["Nathan Ilten", "Zach Teitler"],
             "Product ranks of the 3x3 determinant and permanent",
             "arXiv:1503.00822v2 (17 Mar 2015); Canad. Math. Bull. 59(2) (2016) 311-319",
             "https://arxiv.org/abs/1503.00822", "10.4153/CMB-2015-076-1",
             "Canad. Math. Bull. 59(2) (2016) 311-319",
             ["my0z1ynag23h6z", "my0z1u54hg40to"], "fetched",
             ["Theorem 3.1"],
             [_quote("thm31",
                     "Theorem 3.1. We have tr(det_3) = pr(det_3) = 5.")],
             "Characteristic-zero result; extended to all fields by Krishna-Makam."),
        _src("COHN_UMANS03", ["Henry Cohn", "Christopher Umans"],
             "A group-theoretic approach to fast matrix multiplication",
             "arXiv:math/0307321v2 (31 Oct 2003); FOCS 2003 pp. 438-449",
             "https://arxiv.org/abs/math/0307321", "10.1109/SFCS.2003.1238217",
             "FOCS 2003", ["my0z7lnjn0pq39", "my0z7s694g7j71"], "fetched",
             ["Section 1.3"],
             [_quote("wedderburn",
                     "the group algebra C[G] of a finite group G decomposes as the direct product C^{d_1 x d_1} x ... x C^{d_k x d_k} of matrix algebras of orders d_1, ..., d_k. ... It follows from computing the dimensions of both sides that |G| = sum_i d_i^2.")],
             "Section 1.3 statement verified verbatim."),
        _src("VBCLNWZ25",
             ["Maxim van den Berg", "Matthias Christandl", "Vladimir Lysikov",
              "Harold Nieuwboer", "Michael Walter", "Jeroen Zuiddam"],
             "The moment polytope of matrix multiplication is not maximal",
             "arXiv:2503.22633v1 (28 Mar 2025)",
             "https://arxiv.org/abs/2503.22633", "10.48550/arXiv.2503.22633",
             "unrefereed v1 preprint", ["my0z16oss260oo", "my0z3p9kyykzw0"], "fetched",
             ["Definition 1.1", "Theorem 1.2", "Theorem 1.4", "Theorem 1.6",
              "Corollary 1.7", "Theorem 1.9", "Proposition 2.7", "Example 4.4"],
             [_quote("thm12",
                     "Theorem 1.2 ([NM84], [Bri87], [WDGC13]). Let W subseteq C^a tensor C^b tensor C^c be an irreducible algebraic variety that is closed under the action of GL. Then Delta(W) is a (bounded convex) polytope with rational vertices."),
              _quote("thm14",
                     "Theorem 1.4. For every n in N, Delta(U_{n^2}) not subseteq Delta(M_n). More generally, for every c,n in N, if n^2 - n + 1 < c <= n^2, then Delta(U_c) not subseteq Delta(M_n). Namely, the point p_c := (u_2 | u_{c-1} | u_c) satisfies p_c in Delta(U_c) and p_c notin Delta(M_n)."),
              _quote("p4",
                     "p_4 = (1/2, 1/2, 0, 0 | 1/3, 1/3, 1/3, 0 | 1/4, 1/4, 1/4, 1/4) ... is not an element of Delta(M_2). Moreover, Delta(U_4) equals Delta(C^4 tensor C^4 tensor C^4)."),
              _quote("u_m",
                     "while it is known that Delta(C^m tensor C^m tensor C^m) = Delta(U_m) for every m in {2,3,4}, this equality is open for all larger m.")],
             "Six authors per arXiv API; unrefereed v1; p_4 non-membership external premiss."),
        _src("WDGC13", ["Michael Walter", "Brent Doran", "David Gross", "Matthias Christandl"],
             "Entanglement Polytopes: Multiparticle Entanglement from Single-Particle Information",
             "arXiv:1208.0365v4 (14 Nov 2014); Science 340(6137) (2013) 1205-1208",
             "https://arxiv.org/abs/1208.0365", "10.1126/science.1232957",
             "Science 340(6137) (2013) 1205-1208", ["my0z1ynag23h6z", "my0za5n99aca2u"],
             "fetched",
             ["W-class upper pyramid description", "four-qubit W inequality"],
             [_quote("pyramid",
                     "There are two full-dimensional polytopes [18]: one for the W class (the upper pyramid in Fig. 1) and the other for the GHZ class (the entire polytope, i.e., the union of both pyramids). The tip of the upper pyramid constitutes a polytope by itself, indicating a product state."),
              _quote("fourqubit",
                     "One example is the 4-qubit W class: in complete analogy to the previous case, its polytope is an upper pyramid of eigenvalues that fulfill lambda_max(1)+lambda_max(2)+lambda_max(3)+lambda_max(4) >= 3.")],
             "The explicit three-qubit inequality lambda_1+lambda_2+lambda_3 >= 2 is not verbatim in the fetched main text; it is the standard facet (secondary source my0zb8rx2l5u91) and the lane's optimization is conservative."),
        _src("DM18", ["Harm Derksen", "Visu Makam"],
             "On non-commutative rank and tensor rank",
             "arXiv:1606.06701v1 (21 Jun 2016); Linear Multilinear Algebra 66(6) (2018) 1069-1084",
             "https://arxiv.org/abs/1606.06701", "10.1080/03081087.2017.1337058",
             "Linear and Multilinear Algebra 66(6) (2018) 1069-1084",
             ["my0z1ynag23h6z", "my0z8yg8wc2f3o", "my0zd8w9b73jjd"], "fetched",
             ["Definition 1.3", "Definition 1.9", "Example 1.6", "Proposition 1.11"],
             [_quote("def13",
                     "Definition 1.3. We define the rank of a linear subspace X subseteq Mat_{p,q} to be the maximal rank among its members, and denote it by rk(X)."),
              _quote("def19",
                     "Definition 1.9. For a linear subspace of matrices X, define ncrk(X) = max rk(X^{d})/d = lim_{d->infty} rk(X^{d})/d."),
              _quote("ex16",
                     "Example 1.6. Let X denote the linear subspace of skew symmetric 3x3 matrices. The rank of this subspace is 2. ... has full rank 6, which is larger than 2*2 = 4."),
              _quote("prop111",
                     "Proposition 1.11. For any linear subspace X, we have ncrk(X) < 2 rk(X).")],
             "maxrank/ncrank are standard prior invariants; also used as slice-span max-rank in BCL+23/GZ25."),
        _src("IQS17", ["Gabor Ivanyos", "Youming Qiao", "K. V. Subrahmanyam"],
             "Constructive noncommutative rank computation is in deterministic polynomial time",
             "arXiv:1512.03531v6 (5 Feb 2018); ITCS 2017 LIPIcs 67",
             "https://arxiv.org/abs/1512.03531", "10.4230/LIPIcs.ITCS.2017.55",
             "ITCS 2017; Computational Complexity 27 (2018) 561-593",
             ["my0z1ynag23h6z"], "metadata_fetched",
             ["Definition 1.1", "Fortin-Reutenauer context"],
             [_quote("title",
                     "Constructive noncommutative rank computation is in deterministic polynomial time"),
              _quote("abstract",
                     "We extend our techniques developed in our earlier paper ... to obtain a deterministic polynomial time algorithm for computing the non-commutative rank together with certificates of linear spaces of matrices over sufficiently large base fields.")],
             "Metadata via arXiv API; abstract context only."),
        _src("LO12", ["J. M. Landsberg", "Giorgio Ottaviani"],
             "Equations for secant varieties of Veronese and other varieties",
             "arXiv:1111.4567v1 (19 Nov 2011); Ann. Mat. Pura Appl. 192 (2013) 569-606",
             "https://arxiv.org/abs/1111.4567", "10.1007/s10231-011-0238-6",
             "Ann. Mat. Pura Appl. 192 (2013) 569-606",
             ["my0z1ynag23h6z", "my0z1u54hg40to"], "metadata_fetched",
             ["Koszul flattenings context"],
             [_quote("title", "Equations for secant varieties of Veronese and other varieties")],
             "Metadata/DOI verified by search; Koszul flattening background."),
        _src("GUAN16", ["Yonghui Guan"],
             "Flattenings and Koszul Young flattenings arising in complexity theory",
             "arXiv:1510.00886v2 (3 Jun 2016)",
             "https://arxiv.org/abs/1510.00886", "10.48550/arXiv.1510.00886",
             "unrefereed preprint", ["my0z1ynag23h6z"], "metadata_fetched",
             ["flattenings and Koszul Young flattenings"],
             [_quote("title", "Flattenings and Koszul Young flattenings arising in complexity theory")],
             "Terminology/background source only."),
        _src("BREMMER12", ["Murray R. Bremner", "Mikelis G. Bickis", "Mohsen Soltanifar"],
             "Cayley's hyperdeterminant: a combinatorial approach via representation theory",
             "arXiv:1106.5068v1; Linear Algebra Appl. 437(1) (2012) 94-112",
             "https://arxiv.org/abs/1106.5068", "10.1016/j.laa.2012.01.037",
             "Linear Algebra and its Applications 437(1) (2012) 94-112",
             ["my0z1ynag23h6z", "my0z96yrh7yxxw"], "metadata_fetched",
             ["Cayley hyperdeterminant generates SL_2^3 invariants"],
             [_quote("title",
                     "Cayley's hyperdeterminant: a combinatorial approach via representation theory"),
              _quote("abstract",
                     "Cayley's hyperdeterminant is a homogeneous polynomial of degree 4 in the 8 entries of a 2 x 2 x 2 array. ... We then apply results from linear algebra to obtain a new proof that Cayley's hyperdeterminant generates all the invariants.")],
             "Collision: spectral_exotic2 records this arXiv id/DOI as 'Bremner-Hu, On Kruskal's theorem ...' (wrong authors/title)."),
        _src("LANDSBERG22", ["J. M. Landsberg"],
             "Secant varieties and the complexity of matrix multiplication",
             "arXiv:2208.00857; Rend. Istit. Mat. Univ. Trieste 54 (2022) Art. 11, 21 pp.",
             "https://arxiv.org/abs/2208.00857", "10.13137/2464-8728/34006",
             "Rend. Istit. Mat. Univ. Trieste 54 (2022) Art. 11",
             ["my0z1ynag23h6z", "my0z8yg8wc2f3o", "my0zbdpakcc0x6"], "fetched",
             ["Definition 7.3", "Theorem 7.4"],
             [_quote("def73",
                     "Definition 7.3. [32, Def. 1.9] Let T be a concise tensor. We say that a triple (X,Y,Z) in End(A) x End(B) x End(C) is compatible with T if X o_A T = Y o_B T = Z o_C T. The 111-algebra of T is the set of triples compatible with T."),
              _quote("thm74",
                     "Theorem 7.4. [32, Thm. 1.10] The 111-algebra of a concise tensor T in A tensor B tensor C is a commutative unital subalgebra of End(A) x End(B) x End(C) and its projection to any factor is injective.")],
             "Survey attributes definitions to [32] = Jelisiejew-Landsberg-Pal, Concise tensors of minimal border rank (Math. Ann. 2023, arXiv:2205.05713)."),
        _src("BCFLN26", ["Alonso Botero", "Matthias Christandl", "Thomas C. Fraser",
                          "Itai Leigh", "Harold Nieuwboer"],
             "On quantum functionals for higher-order tensors",
             "arXiv:2604.18283v2 (v2 18 Sep 2026; first 20 Apr 2026)",
             "https://arxiv.org/abs/2604.18283", "10.48550/arXiv.2604.18283",
             "unrefereed preprint", ["my0z1ynag23h6z"], "metadata_fetched",
             ["new spectral points via laminar quantum functionals"],
             [_quote("abstract",
                     "we show that upper and lower quantum functionals generally do not coincide, but that they anchor new spectral points. ... the set is shown to include embedded three-tensors and W-like states and concerns all laminar weightings")],
             "Context only; unrefereed."),
        _src("ALP26", ["Josh Alman", "Baitian Li", "Kevin Pratt"],
             "The edge of the asymptotic spectrum of tensors",
             "arXiv:2604.01386v2 (v2 27 Sep 2026), FOCS 2026",
             "https://arxiv.org/abs/2604.01386", "10.48550/arXiv.2604.01386",
             "FOCS 2026; unrefereed preprint", ["my0z1ynag23h6z"], "metadata_fetched",
             ["edge support functionals spectral points; higher-mode spectral points"],
             [_quote("abstract",
                     "We show that not only are these functionals spectral points, but that they are uniquely determined as spectral points by their behavior on matrix multiplication tensors. ... as another application of these tools, we prove the existence of spectral points for higher-mode tensors beyond those currently known.")],
             "Context only."),
        _src("SDW26", ["Keiya Sakabe", "Mahmut Levent Dogan", "Michael Walter"],
             "Strassen's support functionals coincide with the quantum functionals",
             "arXiv:2601.21553v2 (v2 2 Oct 2026), FOCS 2026",
             "https://arxiv.org/abs/2601.21553", "10.48550/arXiv.2601.21553",
             "FOCS 2026; unrefereed preprint", ["my0z1ynag23h6z"], "metadata_fetched",
             ["Theorem 1.1"],
             [_quote("abstract",
                     "we answer this question in the affirmative for tensors over complex numbers by proving that the support functionals coincide with the quantum functionals - universal spectral points that are defined via entropy optimization on entanglement polytopes.")],
             "Context only."),
        _src("VVWXZ24", ["Virginia Vassilevska Williams", "Yinzhan Xu", "Zixuan Xu", "Renfei Zhou"],
             "New Bounds for Matrix Multiplication: from Alpha to Omega",
             "arXiv:2307.07970v2 (4 Nov 2023); SODA 2024",
             "https://arxiv.org/abs/2307.07970", "10.1137/1.9781611977912.134",
             "SODA 2024", ["my0z1ynag23h6z"], "metadata_fetched",
             ["abstract omega bound"],
             [_quote("abstract",
                     "the new bound on omega is omega <= 2.371552 (improved from omega <= 2.371866). For the dual matrix multiplication exponent alpha ... alpha >= 0.321334.")],
             "omega <= 2371552/1000000 = 74111/31250; stale relative to 2026 omega <= 9/4 cited in VZ26."),
        _src("ALMAN_LI26", ["Josh Alman", "Baitian Li"],
             "Asymptotic Rank Speedup Theorems, Revisited",
             "arXiv:2605.21738v2 (23 Sep 2026), CCC 2026",
             "https://arxiv.org/abs/2605.21738", "10.48550/arXiv.2605.21738",
             "CCC 2026; unrefereed preprint", ["my0z1ynag23h6z"], "metadata_fetched",
             ["R~(cw_2) < 3.931"],
             [_quote("abstract",
                     "we prove the asymptotic rank of cw_2 is smaller than 3.931, improving on R~(cw_2) = 4.")],
             "Two authors (Alman and Li); context only."),
        _src("LANDSBERG06", ["Joseph M. Landsberg"],
             "The border rank of the multiplication of 2x2 matrices is seven",
             "arXiv:math/0407224v3 (5 Apr 2006); J. Amer. Math. Soc. 19(2) (2006) 447-459",
             "https://arxiv.org/abs/math/0407224", "10.1090/S0894-0347-05-00506-0",
             "J. Amer. Math. Soc. 19(2) (2006) 447-459",
             ["my0z1ynag23h6z"], "metadata_fetched",
             ["title theorem", "Theorem 4.1"],
             [_quote("thm41", "Theorem 4.1: for a simple k-algebra A, rank(M_A) >= 2 dim A - 1")],
             "Title theorem is border rank 7; exact rank 7 also classical (Strassen/Winograd)."),
        _src("STRASSEN69", ["Volker Strassen"],
             "Gaussian elimination is not optimal",
             "Numer. Math. 13 (1969) 354-356",
             "https://doi.org/10.1007/BF02165411", "10.1007/BF02165411",
             "Numerische Mathematik 13 (1969) 354-356", ["my0z1ynag23h6z"], "metadata_fetched",
             ["7-term M_2 algorithm"],
             [_quote("title", "Gaussian elimination is not optimal")],
             "7-term decomposition independently verified in-lane."),
        _src("STRASSEN87_88_91", ["Volker Strassen"],
             "Relative bilinear complexity and matrix multiplication (1987); The asymptotic spectrum of tensors (1988); Degeneration and complexity of bilinear maps (1991)",
             "Crelle 375/376 (1987) 406-443; Crelle 384 (1988) 102-152; Crelle 413 (1991) 127-180",
             "https://doi.org/10.1515/crll.1987.375-376.406",
             "10.1515/crll.1987.375-376.406; 10.1515/crll.1988.384.102; 10.1515/crll.1991.413.127",
             "J. Reine Angew. Math.", ["my0z2tr5oospc5", "my0z2s48jgq50v", "my0z4vrc6vgkko"],
             "metadata_via_citing_sources",
             ["Q~(MM_m)=m^2 [Str87]", "2^omega=R~(<2,2,2>) and [4,2^omega] [Str88]", "support functionals [Str91]"],
             [_quote("wz_attr", "Theorem 4.22 (Strassen [Str87]). For every m in N, Q~(MM_m) = m^2. In particular, Q~(MM_2) = 4."),
              _quote("vz_attr", "Strassen [Str88, (1.3)] showed that the exponent omega satisfies 2^omega = R~(<2,2,2>)."),
              _quote("gz_attr", "The value of Q~(D) was computed implicitly in [CW90] and more explicitly in [CGLV22].")],
             "Original papers not fetched directly; attribution verified via WZ25, VZ26 and GZ25 reference lists."),
        _src("CGLV22", ["Austin Conner", "Fulvio Gesmundo", "Joseph M. Landsberg", "Emanuele Ventura"],
             "Rank and border rank of Kronecker powers of tensors and Strassen's laser method",
             "computational complexity 31(1) (2022) 1-40",
             "https://doi.org/10.1007/s00037-021-00217-y", "10.1007/s00037-021-00217-y",
             "computational complexity 31 (2022)", ["my0z3ucmybqvp1", "my0z4vrc6vgkko"],
             "metadata_via_citing_sources",
             ["Q~(D)=3 explicit"],
             [_quote("ref", "The value of Q~(D) was computed implicitly in [CW90] and more explicitly in [CGLV22].")],
             "Metadata via search/GZ25 bibliography."),
        _src("HSMR2019", ["D. Hernandez Serrano", "A. Martin del Rey"],
             "A closed formula for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule",
             "Applied Mathematics and Computation 357 (2019) 23-34",
             "https://gredos.usal.es/bitstream/handle/10366/161854/06[HM]AMC.pdf",
             "10.1016/j.amc.2019.03.060", "Applied Mathematics and Computation 357 (2019) 23-34",
             ["my0z8rmuxotkx1", "my0zdbspxbpbta"], "fetched",
             ["Theorem 1", "Theorem 2", "Theorem 3", "Theorem 4", "Corollary 4", "Section 5.1"],
             [_quote("thm4",
                     "Theorem 4. When (n, 3) = 1, the transition dipolynomial corresponding to the inverse of a reversible cellular automaton with Rule 150 and periodic boundary conditions is given, mod x^n - 1, by: T~_n(x) = D_{(n-r)/3}(x^3) = D_k(x^3) = 1 + sum_{i=1}^k (x^{3i} + x^{-3i})."),
              _quote("abstract",
                     "we give a closed formula for the inverse rule of a reversible (2R+1)-cyclic cellular automaton with p.b.c. over the finite field F_2 for any value of the neighbourhood radius R."),
              _quote("typo",
                     "The reversibility problem for ECA 150 ... was solved in [11], it is reversible if and only if n == 0 (modulo 3).")],
             "Section 5.1 typo n == 0 (mod 3) contradicts abstract/Theorem 4; in-lane GF(2) checks confirm (n,3)=1."),
        _src("DELREY2013", ["Angel Martin del Rey"],
             "A Note on the Reversibility Of Elementary Cellular Automaton 150 With Periodic Boundary Conditions",
             "Romanian Journal of Information Science and Technology 16(4) (2013) 365-372",
             "https://www.romjist.ro/content/pdf/08-amdelrey.pdf", "no DOI recorded in fetched PDF",
             "Romanian Journal of Information Science and Technology 16(4) (2013) 365-372",
             ["my0z8rmuxotkx1", "my0zdjnn28718u"], "fetched",
             ["Proposition 1", "Theorem 2", "Theorem 3", "Corollary 4"],
             [_quote("prop1",
                     "Proposition 1. The ECA (150) is reversible if and only if n != 0 (mod 3).")],
             "Journal article without recorded DOI; 2007 attribution not fetched; background only."),
        _src("MOW1984", ["Olivier Martin", "Andrew M. Odlyzko", "Stephen Wolfram"],
             "Algebraic properties of cellular automata",
             "Comm. Math. Phys. 93(2) (1984) 219-258",
             "https://doi.org/10.1007/BF01223745", "10.1007/BF01223745",
             "Communications in Mathematical Physics 93(2) (1984) 219-258",
             ["my0z8rmuxotkx1"], "metadata_fetched",
             ["polynomial representation and gcd invertibility criterion"],
             [_quote("title", "Algebraic properties of cellular automata")],
             "Metadata verified; PDF exceeded fetch limit (Wave-4 record); statements re-proved in-lane."),
        _src("UNIT_COUNT_STD", ["Standard finite-field / coding-theory result (Handbook of Finite Fields; cyclic-code literature)"],
             "Unit count in F_2[x]/(x^n-1) and cyclic-code multiplier/dual background",
             "secondary search snippets / standard references",
             "https://jackgiffin.com/main/pdfs/Handbook-of-Finite-Fields-Gary-L-Mullen.pdf",
             "no DOI (textbook/secondary)", "Handbook of Finite Fields; cyclic code literature",
             ["my0z8yg8wc2f3o", "my0z96yrh7yxxw"], "secondary_snippet",
             ["unit count formula", "cyclic-code multiplier maps", "dual reciprocal polynomial"],
             [_quote("unit_count",
                     "the number of invertible n x n circulant matrices over F_2 - equivalently, the number of units in F_2[x]/(x^n - 1) - is prod_i (2^{d_i} - 1) 2^{d_i(2^s - 1)} = 2^{n - sum_i d_i} prod_i (2^{d_i} - 1)"),
              _quote("multiplier",
                     "For any s in Z_n^*, we have a permutation mu_s of Z_n such that mu_s(i) = s i mod n ... The multiplier M_a ... the image of a cyclic code by a multiplier is an equivalent cyclic code.")],
             "Secondary/standard; confirms ca_general's unit count and decimation/dual ingredients are classical."),
    ]


def _with_record_hash(src: dict) -> dict:
    payload = {k: v for k, v in src.items() if k != "record_sha256"}
    out = dict(src)
    out["record_sha256"] = core.sha256_text(
        json.dumps(payload, sort_keys=True, separators=(",", ":")))
    return out


def sources_with_hashes() -> list:
    return [_with_record_hash(s) for s in build_sources()]


# ---------------------------------------------------------------------------
# novelty verdict ledger
# ---------------------------------------------------------------------------

def novelty_verdicts() -> list:
    def v(vid, lane, target, verdict, prior, rationale, evidence):
        return {"id": vid, "lane": lane, "target": target, "verdict": verdict,
                "closest_prior_work": prior, "rationale": rationale,
                "evidence": evidence}
    return [
        v("NV-01", "round18_coherent_n6", "R18CN6-03 crossing-cut Sylvester bound 2r^2-r<=N^2",
          "no_prior_match_bounded", "elementary Sylvester rank inequality; tensor flattening literature",
          "Targeted searches (my0z1b3in17r97, my0z40nszn3mp9) found no prior four-party crossing-cut bound of this form; hypotheses (any field, nonzero phases) and proof re-checked.",
          ["SW-01", "C03"]),
        v("NV-02", "round18_coherent_n6", "R18CN6-04 trivial target 13/46 obstructions",
          "no_prior_match_bounded", "derived from R18CN6-03 + committed target arithmetic",
          "New exact obstructions follow from the bound; internal lane result supersedes earlier open statements.",
          ["SW-01", "SW-02"]),
        v("NV-03", "round18_coherent_n6", "R18CN6-05/06 class-structured and pair-class bounds",
          "no_prior_match_bounded", "CVZ/coherent lane context; elementary disjointness/rank arguments",
          "No literature match in targeted searches; scoped families explicitly declared.",
          ["SW-01", "SW-02"]),
        v("NV-04", "round18_coherent_group_algebra", "R18CGA-03 Q(T_trivial^{tensor n}) <= 4^n-2",
          "no_prior_match_bounded", "Fourier/Walsh transform and finite-field uncertainty principle (Donoho-Stark; WW2021)",
          "No prior source found for D-2 bound (my0z9lkmz714mn, my0z1u5co3dpwe); char!=2 hypothesis consistent with Fourier orthogonality; finite n=1 WHT identities verified.",
          ["SW-06", "C08"]),
        v("NV-05", "round18_coherent_group_algebra", "R18CGA-08 contraction no-go and Q~(M_{2^n})=4",
          "prior", "Strassen 1987 via WZ25 Theorem 4.22; WZ Example 2.21 MM product identity; Fekete/asymptotic definition",
          "Q~(MM_m)=m^2 and MM_{a,b,c} tensor product law are prior; lim Q(M_{2^n})^{1/n}=4 follows by definition.",
          ["SW-05", "SW-09", "SW-10"]),
        v("NV-06", "round18_coherent_group_algebra", "R18CGA-04/09 Fourier characterization and transform identities",
          "qualified", "standard WHT/Donoho-Stark; exact in-lane n=1/n=2 identities new",
          "No prior match for the exact four-party vectorized characterization; bit low/high convention differs by relabelling in CGA-09; n=2 counts combinatorial not dense.",
          ["SW-06", "C16"]),
        v("NV-07", "round18_coherent_group_algebra", "R18CGA-10/11 invariant blindness and analytic-rank scope",
          "prior", "KMZ20 Theorems 1-3 and Section 1.2; CVZ Corollary 5.7; Kempf-Ness",
          "Standard invariant facts and cited 3-tensor analytic-rank inequality; k=4 extension flagged; no new obstruction.",
          ["SW-02", "SW-08"]),
        v("NV-08", "round18_moment_asymptotic", "R18MAS-02/03/06 determination hierarchy, non-additivity, omega equivalence",
          "qualified", "CVZ18 Proposition 1.6/Theorem 3.30; VBCLNWZ25 Theorems 1.2/1.4/1.9; WDGC13 W pyramid; Strassen Q~(M_2)=4",
          "Structural non-additivity is new (no prior match) but rests on cited unrefereed VBCLNWZ25 and WDGC13; MAS-3 majorization sentence reversed (C02); MAS-1 compact separation standard.",
          ["SW-07", "SW-13", "SW-14", "C02"]),
        v("NV-09", "round18_moment_asymptotic", "R18MAS-07 exact p_4 certificate and R18MAS-11 n=2 completeness",
          "prior_or_concurrent_unrefereed", "VBCLNWZ25 Definition 1.1/Theorem 1.4/p_4 paragraph; bipartite spectral triviality",
          "p_4 non-membership is external unrefereed; membership weights exactly recomputed in-lane; n=2 forcing f(n)=n is standard elementary.",
          ["SW-14", "SW-13"]),
        v("NV-10", "round18_mm_rank_sandwich", "R18MMR-02/03/04/05 quadratic bound, Q(M_r) values, odd exclusion, rectangular table",
          "unrefereed_ai_generated_claim", "Hexagon 2612.04515v1 Theorems 1-2, Eq (2), derangement witnesses; KMZ/CLVW prior bounds",
          "The quadratic bound and equality exclusion stem from an unrefereed AI-generated note; lane re-derives and audits; our independent recomputation reproduces all 64 simple/integer-refinement uppers and derangement matchings.",
          ["SW-05", "SW-15", "C13"]),
        v("NV-11", "round18_mm_rank_sandwich", "R18MMR-01/08/09/10/11 slice block, Strassen/Landsberg, KMZ border, omega",
          "prior", "Strassen 1969; Landsberg 2006 Theorem 4.1; KMZ20 Theorem 3/6.1; Strassen [Str87]/[Str88]; VVWXZ24",
          "Classical rank bounds and KMZ formula are prior literature; in-lane exact certificates re-verified.",
          ["SW-05", "SW-08", "SW-09", "SW-10"]),
        v("NV-12", "round18_mm_decouple", "R18MMD-01/02/03/04/05/06 Wedderburn reduction and matched-spectrum template",
          "prior", "Cohn-Umans Section 1.3; CVZ18 Proposition 1.6/Theorem 3.30; VC17; CVZ_GRAPH; elementary linear algebra",
          "Wedderburn structure and matched-flat profile are classical; exact rational maps and degree-sum arithmetic re-verified; reduction conditional on omega>2 is elementary.",
          ["SW-11", "SW-07", "SW-16"]),
        v("NV-13", "round18_mm_decouple", "R18MMD-07/08 Alt_3=det_3: Q=2, R=Rbar=5, 5-term decomposition",
          "prior", "Krishna-Makam Theorem 1.3/Proposition 3.5 + skew structure tensor remark; Ilten-Teilten Theorem 3.1",
          "det_3 is identified with the skew structure tensor in Krishna-Makam; rank=5 all fields; concise rank 5 forces Q<=2 and box gives 2; 5-term decomposition verified exactly.",
          ["SW-12"]),
        v("NV-14", "round18_mm_decouple", "R18MMD-09/10 universal spectral separator template; Alt_3 asymptotic invariants",
          "collision_refutes_claim", "Gesmundo-Zuiddam arXiv:2307.06115v2 Lemma 2.5: Q~(D)=3 (D = Alt_3 = det_3)",
          "R18MMD-10 claims 2<=Q~(Alt_3)<=3 open and 'no primary source states exact Q~(Alt_3)'; GZ25 Lemma 2.5 proves Q~(D)=3. Separator criterion reduces to R~(Alt_3)>3.",
          ["SW-10"]),
        v("NV-15", "round18_mm_decouple", "R18MMD-11/12/13/14/15 k=4 pairs, geometric decoupling, resource ops, omega, graphs",
          "qualified", "VC17/CVZ_GRAPH; VBCLNWZ25 Theorem 1.4 (unrefereed); CVZ axes; VVWXZ24",
          "Mixed: prior graph/asymptotic facts, conditional unrefereed geometric separation, elementary resource no-decouple; no unconditional new spectral separator.",
          ["SW-14", "SW-16", "SW-10"]),
        v("NV-16", "round18_spectral_exotic2", "R18SPX2-03..07 Koszul K_p ranks, maxrank/ncrank, Cayley/111 no-gos",
          "qualified", "Derksen-Makam Def 1.3/1.9/Ex 1.6/Prop 1.11; Landsberg-Ottaviani; Guan; Bremner-Bickis-Soltanifar; Landsberg survey Def 7.3/Thm 7.4 (Jelisiejew-Landsberg-Pal)",
          "Tools/invariants prior; exact K_p ranks on the declared catalogue and no-go certificates are new bounded computations; BREMMER12 citation wrong (C06); 111-algebra original attribution omitted.",
          ["SW-17", "SW-18", "SW-19", "SW-18B", "C06", "C10"]),
        v("NV-17", "round18_spectral_monotones2", "R18SM2-02/06/07/09/10 rank-vector, minrank/sheaf, rank baseline, support-only no-gos",
          "no_prior_match_bounded", "CVZ gauge points; DM18; committed Y3/U3 rank results; elementary support/normalization witnesses",
          "Rank-vector classification and support-only no-go are elementary new no-gos (no prior match); minrank/sheaf refutations reproducible; Y3/U3 rank baseline prior/committed.",
          ["SW-17", "SW-18", "SW-07"]),
        v("NV-18", "round18_ca_general", "R18CAG-02/03 unit inverse theory, unit count, tau duality involution",
          "prior", "MOW1984 gcd criterion; standard finite-field unit count formula; cyclic-code reciprocal/multiplier equivalence; graph orthogonal complement",
          "Ingredients classical (UNIT_COUNT_STD, C11); exact census 13,824 units/538 fixed/6,643 pairs independently reproduced; packaged tau/layout formulation not found verbatim.",
          ["SW-20", "SW-21", "SW-22", "C11"]),
        v("NV-19", "round18_ca_general", "R18CAG-04..10 layout invariants, extensive separation, shared-layout no-go, power law, Frobenius, reachability, non-subadditivity",
          "no_prior_match_bounded", "HSMR2019 Theorem 4 and del Rey 2013 Prop 1 supply Rule-150 inverse; layout-minimized causal bridge is new declared coordinate",
          "Rule-150 inverse closed form is prior; layout-minimized radii/no-go theorems are new bounded statements; all 38 Rule-150 rows, 2611/183 reductions, witnesses and BFS reproduced exactly.",
          ["SW-20", "SW-21", "C12"]),
        v("NV-20", "round18_coherent_n2_exact", "R18CN2E-04/05/06 lemmas, D-1 bound, diagonal-slice no-go",
          "no_prior_match_bounded", "Donoho-Stark/WW2021 uncertainty principle; elementary linear algebra; committed coherent lane context",
          "Structural lemmas and scoped diagonal-slice N/2 no-go are new in-lane; D-1 bound elementary; n=2 boxes and targets reproduced exactly.",
          ["SW-06", "SW-23"]),
        v("NV-21", "round18_manuscript_audit", "Reconciliation / artifact audit claims",
          "qualified", "internal committed artifacts; primary bibliography sources",
          "Snapshot audit recorded real defects, but base commit d82f2b9 refreshed data leaving 3 failed checks while claims/manifest/tests assert pass; root docs stale (C03-C05).",
          ["SW-22", "SW-24", "C03", "C04", "C05", "C14"]),
    ]


# ---------------------------------------------------------------------------
# clash / finding register
# ---------------------------------------------------------------------------

def clash_register() -> list:
    def c(cid, severity, lanes, summary, detail, recommendation):
        return {"id": cid, "severity": severity, "lanes": lanes,
                "summary": summary, "detail": detail,
                "recommendation": recommendation}
    return [
        c("R18SRC2-C01", "major", ["round18_mm_decouple", "round18_spectral_exotic2", "round18_spectral_monotones2"],
          "Literature collision: Q~(Alt_3)=3 is proved in Gesmundo-Zuiddam Lemma 2.5",
          "R18MMD-10 states '2<=Q~(Alt_3)<=3 ... exact Q~(Alt_3) or R~(Alt_3) open' and 'no primary source states exact Q~(Alt_3) or R~(Alt_3)'. Gesmundo-Zuiddam arXiv:2307.06115v2 (12 May 2025) defines D = e1^e2^e3 = the same fully skew-symmetric/Levi-Civita 3-tensor (equivalent to det_3 by Krishna-Makam remark) and proves Q~(D)=3 in Lemma 2.5; the value was computed implicitly in CW90 and explicitly in CGLV22. R18MMD-09's separator criterion therefore reduces to R~(Alt_3)>3 (R~ in [3,5]).",
          "Amend R18MMD-09/10 to cite GZ25 Lemma 2.5 and set Q~(Alt_3)=3 (prior), leaving only R~(Alt_3) open in [3,5]."),
        c("R18SRC2-C02", "major", ["round18_moment_asymptotic"],
          "MAS-3 majorization direction inverted; literal proof sentence false",
          "R18MAS-04 states 'spec rho_b(gT) is a probability vector on at most r_b outcomes, hence is majorised by the flat spectrum (1/r_b,...,1/r_b)' and 'the flat profile mu* is the unique maximum of M(T) in the product majorisation order'. In standard majorization the flat vector is the unique minimum (every probability vector majorises it). Counterexample in-lane: Delta_4=<4>_3 is all-cuts-flat with flat (1/4,1/4,1/4,1/4); the filter diag(1,1,1,2) on party 0 yields party-0 spectrum (4/7,1/7,1/7,1/7), which is not majorised by flat (top-1 4/7 > 1/4), while flat is majorised by it. The conclusions (i)-(iii) survive since H is Schur-concave with unique maximum at flat and flat is attained; the general 'Schur-monotone sup/inf' wording must specify concavity direction.",
          "Replace 'majorised by the flat spectrum' with 'majorises the flat spectrum / is majorised by no non-flat vector' and 'unique minimum in majorization order'; state Schur-concave sup / Schur-convex inf explicitly."),
        c("R18SRC2-C03", "moderate", ["round18_manuscript_audit"],
          "Committed manuscript-audit snapshot is self-inconsistent at base d82f2b9 (3 failed checks, stale claims/manifest/tests)",
          "experiments/round18_manuscript_audit/data/results.json (refreshed in d82f2b9) records summary.all_checks_passed=false with failed_checks ['artifact_counts_consistency','manifest_hash_verification','manuscript_structure_and_bibliography']; artifact_consistency refreshed to 31 lanes/31 results hashes/405 source ok/16 stale audited_target hashes/286 test files/3485 static test functions. Claims R18MANA-10/11/12 remain status proved with old numbers (27 lanes, 4397 claims/387 R18, 282 test files, only five mismatches); manifest note says all pass; committed tests/test_round18_manuscript_audit.py asserts all_checks_passed is True and failed==[]. Refreshed lane list omits 7 present lanes (ca_general, coherent_group_algebra, coherent_n2_exact, mm_decouple, mm_rank_sandwich, spectral_exotic2, spectral_monotones2); current counts are 39 round18 dirs, 4557 global claims / 547 Round-18, 294 test files, 3602 def test_, 39 manifests.",
          "Refresh manuscript_audit claims/manifest/tests or mark snapshot historical; include the 7 missing lanes and current counts."),
        c("R18SRC2-C04", "moderate", ["root docs", "round18_manuscript_audit", "round18_coherent_n6", "round18_coherent_group_algebra", "round18_coherent_n2_exact"],
          "Root docs/report/manuscript not reconciled with wave-4/5/6 results and contain superseded coherent status",
          "STATUS.md/README.md/GOAL_SPEC.md/REFINEMENT.md/ASSUMPTIONS.md still declare 4,397 total/387 R18 (255/98/22/12) claims, 3,491 tests/282 files, 174 R18 hashes/27 manifests. report_round18.md section 1.3 says T_trivial^2 stays in [6,16] with target 13 open; manuscript_round18.md section 4.3/Appendix B.1 says T_trivial^{x2} in [6,16], crossing-cut upper 4^n-1 and n>=2 open. These contradict committed R18CN6-04 (Q(T_trivial^x2)<=11<13, Q(T_trivial^x3)<=45<46), R18CGA-03 (Q(T_trivial^{x n})<=4^n-2) and R18CN2E-03 supersession; none of the 7 newer lanes is reflected in the report/manuscript.",
          "Coordinator to refresh report/manuscript/root docs and snapshot counts from committed artifacts."),
        c("R18SRC2-C05", "moderate", ["claims.tsv"],
          "Stale strongest_objection cells contradict reconciled claim text",
          "R18CTN2-07 claim text says R18CN6-03/04 obstructs trivial target 13, while its strongest_objection says 'Target 13 for T_trivial is not obstructed by current proved bounds'. R18CGA-02 claim records R18CN6 supersession but its strongest_objection says 'Targets n>=2 for trivial ... are not excluded'. R18CN6-04/CN2E-03 claim texts are consistent.",
          "Update the two objection cells in the coordinator reconciliation."),
        c("R18SRC2-C06", "moderate", ["round18_spectral_exotic2"],
          "Wrong authors/title for arXiv:1106.5068v1 (BREMMER12)",
          "spectral_exotic2 results source record BREMMER12 cites 'A. Bremner, J. Hu, On Kruskal's theorem ... and invariants of 2x2x2 arrays, arXiv:1106.5068v1; LAA 437(1) (2012) 94-112' with DOI 10.1016/j.laa.2012.01.037 and verification 'committed provenance from round18_spectral_frontier'. The paper at that arXiv id/DOI is Murray R. Bremner, Mikelis G. Bickis, Mohsen Soltanifar, 'Cayley's hyperdeterminant: a combinatorial approach via representation theory', LAA 437(1) (2012) 94-112. The cited mathematical content (Cayley hyperdeterminant generates SL_2^3 invariants) matches the actual paper.",
          "Correct authors/title in spectral_exotic2 (and spectral_frontier if present); fetch primary metadata."),
        c("R18SRC2-C07", "minor", ["round18_moment_asymptotic", "round18_manuscript_audit", "round18_mm_rank_sandwich"],
          "Author-list omissions in 2503.22633v1 and 2611.34664v1 source records; VZ26 dates",
          "arXiv API gives six authors for 2503.22633v1 (van den Berg, Christandl, Lysikov, Nieuwboer, Walter, Zuiddam); moment_asymptotic primary_sources VBCLNWZ25 and manuscript_audit MP25 list five (omit Matthias Christandl), while mm_decouple lists all six. mm_rank_sandwich VZ26 records author 'Jeroen Zuiddam' only (omits Peter Vrana) and version '2 Nov 2026' (arXiv submission 25 Nov 2026; title-page manuscript dated Nov 2, 2026).",
          "Correct author lists; note VZ26 submission date."),
        c("R18SRC2-C08", "minor", ["round18_moment_asymptotic"],
          "Three-qubit W-pyramid inequality not verbatim in fetched WDGC13 main text",
          "WDGC13 main text states the W class is the upper pyramid and gives the four-qubit inequality lambda_max sum >= 3; the explicit three-qubit lambda_1+lambda_2+lambda_3 >= 2 facet was confirmed via secondary slides (my0zb8rx2l5u91) but not found verbatim in the fetched ar5iv main text. The lane's optimization over the relaxed region {sum>=2} cap [1/2,1]^3 attains its maximum at the feasible point (2/3,2/3,2/3), so the supremum over the true W polytope is unchanged.",
          "Record the facet as derived/secondary or cite WDGC13 supplementary text explicitly."),
        c("R18SRC2-C09", "minor", ["round18_mm_rank_sandwich", "round18_moment_asymptotic", "round18_mm_decouple"],
          "Strassen 1987/1988 attribution nuance",
          "WZ25 Theorem 4.22 attributes Q~(MM_m)=m^2 to Strassen [Str87] while VZ26 attributes 2^omega=R~(<2,2,2>) to Strassen [Str88,(1.3)] and [4,2^omega] to [Str88 Cor 6.7/6.8]. mm_rank_sandwich notes item 7 calls both '1987 results'; moment_asymptotic and mm_decouple split 1987/1988 correctly.",
          "Note the split attribution in mm_rank_sandwich."),
        c("R18SRC2-C10", "minor", ["round18_spectral_exotic2"],
          "111-algebra original attribution omitted",
          "Landsberg's Trieste survey Definition 7.3 / Theorem 7.4 explicitly cite [32] = Jelisiejew-Landsberg-Pal, 'Concise tensors of minimal border rank' (Math. Ann. 2023, arXiv:2205.05713). spectral_exotic2 cites only the survey with 'committed provenance', not the original paper; survey numbering is correct.",
          "Add the Jelisiejew-Landsberg-Pal original reference."),
        c("R18SRC2-C11", "minor", ["round18_ca_general"],
          "Unit-count formula and cyclic-code duality/decimation ingredients are standard prior art",
          "The count |U(F_2[x]/(x^n-1))| = 2^{(2^a-1)m} prod_i(2^{d_i}-1) is the standard finite-field unit count (equiv. invertible circulant matrices over F_2; Handbook of Finite Fields). Cyclic-code multiplier maps mu_s and reciprocal/dual generator relations are classical. The lane's packaged tau/layout theorems are new applications, but the ingredients should not be presented as not-in-literature.",
          "Record standard references; keep bounded novelty claim for the layout/tau package only."),
        c("R18SRC2-C12", "minor", ["round18_ca_general"],
          "Strict-reduction count 2611/183 depends on an unstated counting convention",
          "R18CAG-08 reports 183 strict reductions out of 2,611 linear-regime checks at n<=12 without stating that k=1 checks are included and regime uses 2*k*rho_circ(p)<n (not rho(p)). Our independent recomputation reproduces 2,611 and 183 exactly only with that convention; alternative natural conventions give 2450/58 or 93/58.",
          "State the counting convention in the claim text."),
        c("R18SRC2-C13", "minor", ["round18_mm_rank_sandwich", "Hexagon"],
          "Hexagon note is unrefereed AI-generated with unverified Lean/prior-note claims",
          "Hexagon page/PDF state OpenAI Codex/Codex prepared and verified the submission; no separate human verification; Lean 4.33.1 archive and earlier note [T, Section 8] (GitHub) were not fetched or verified; numeric id 2612.04515 collides with unrelated arXiv:2612.04515. The note itself says the general exact subrank remains open. mm_rank_sandwich records these caveats correctly.",
          "No change needed beyond keeping the caveat; do not cite Lean archive as independent evidence."),
        c("R18SRC2-C14", "minor", ["round18_manuscript_audit", "manuscript_round18.md"],
          "Manuscript-audit bibliography defects are historical; current manuscript already remediated",
          "R18MANA-13 lists defects (ref 5 K. Kopparty, ref 11 HSMR title/authors, missing CLVW20 entry, ref 17/18/21 metadata, arXiv:2404 placeholder, unterminated italic block). Current manuscript_round18.md (after f154ddd/88db547 merged in 655f15b) has ref 5 S. Kopparty, ref 18 correct HSMR, ref 14 CLVW20, ref 25 includes M. Christandl et al., ref 9 two VZ26 authors, ref 13 two Alman-Li authors, no placeholder, closed italic block. Claims should be read as snapshot defects.",
          "Annotate R18MANA-13 as remediated."),
        c("R18SRC2-C15", "informational", ["round18_coherent_group_algebra"],
          "Pauli Fourier high/low bit labels transposed under our independent bit convention",
          "CGA-09 states support (v^s^t)_high=0, (u^s^t)_low=0 and sign (-1)^{(u^s^t)_high (v^s^t)_low}. With bits per copy ordered low=bit0, high=bit1 our exact n=1 transform gives support (u^s^t)_high=0, (v^s^t)_low=0 and sign (-1)^{(u^s^t)_low (v^s^t)_high}, with identical 16/48/16 coefficient counts (+8/-8). This is an isomorphic relabelling of bit coordinates.",
          "Record bit convention explicitly."),
        c("R18SRC2-C16", "informational", ["round18_coherent_group_algebra"],
          "Theorem CGA-1 proof is symbolic with finite grid certificates, not machine-formalized",
          "Our structural read of Cases A/B found the rank/Sylvester/uncertainty-principle argument consistent for char != 2; the finite grids (support lemma, minors) are corroboration only. CGA-1 is asymptotically weak (D-2) and does not obstruct n>=2 targets.",
          "Keep caveat; recommend human/formal audit."),
    ]


# ---------------------------------------------------------------------------
# committed-file evidence (read-only hashes and markers)
# ---------------------------------------------------------------------------

TARGET_LANES = [
    "round18_coherent_n6", "round18_coherent_group_algebra",
    "round18_moment_asymptotic", "round18_mm_rank_sandwich",
    "round18_mm_decouple", "round18_spectral_exotic2",
    "round18_spectral_monotones2", "round18_ca_general",
    "round18_coherent_n2_exact", "round18_manuscript_audit",
]

COMMITTED_FILES = [
    "report_round18.md", "manuscript_round18.md", "STATUS.md", "README.md",
    "GOAL_SPEC.md", "REFINEMENT.md", "ASSUMPTIONS.md", "claims.tsv",
] + [f"experiments/{lane}/{name}" for lane in TARGET_LANES
     for name in ("notes.md", "claims.tsv", "data/results.json", "manifest.json",
                  "core.py", "sections.py")] + [
    "experiments/round18_source_novelty/data/results.json",
    "experiments/round18_source_novelty/notes.md",
    "experiments/round18_source_novelty/claims.tsv",
]


def _sha_file(rel: str) -> str:
    p = ROOT / rel
    return core.sha256_text(p.read_text(encoding="utf-8", errors="replace")) \
        if False else __import__("hashlib").sha256(p.read_bytes()).hexdigest()


def committed_evidence() -> dict:
    files = {}
    for rel in COMMITTED_FILES:
        p = ROOT / rel
        if p.exists():
            files[rel] = {
                "path": rel,
                "sha256": __import__("hashlib").sha256(p.read_bytes()).hexdigest(),
                "bytes": len(p.read_bytes()),
            }
        else:
            files[rel] = {"path": rel, "exists": False}
    return {"files": files}


def read_json(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def read_text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8", errors="replace")


# ---------------------------------------------------------------------------
# reconciliation / artifact-consistency measurements (read-only)
# ---------------------------------------------------------------------------

def reconciliation_report() -> dict:
    # current repository counts
    r18_dirs_all = sorted(p.name for p in (ROOT / "experiments").glob("round18_*")
                          if p.is_dir())
    r18_dirs = [d for d in r18_dirs_all if d != "round18_source_novelty2"]
    global_rows = list(csv.DictReader((ROOT / "claims.tsv").read_text(encoding="utf-8").splitlines(),
                                      delimiter="\t")) if False else None
    with open(ROOT / "claims.tsv", encoding="utf-8") as f:
        global_rows = list(csv.DictReader(f, delimiter="\t"))
    total_claims = len(global_rows)
    r18_rows = [r for r in global_rows if str(r.get("round")) == "18"]
    status_counts = {}
    for r in r18_rows:
        s = r.get("status", "?")
        status_counts[s] = status_counts.get(s, 0) + 1
    test_files_all = sorted((ROOT / "tests").glob("test_*.py"))
    test_files = [p for p in test_files_all
                  if p.name != "test_round18_source_novelty2.py"]
    def_test_count = sum(p.read_text(encoding="utf-8", errors="replace").count("def test_")
                         for p in test_files)
    manifests = [p for p in (ROOT / "experiments").glob("round18_*/manifest.json")
                 if "round18_source_novelty2" not in p.as_posix()]

    # docs declared snapshot
    docs_text = {name: read_text(name) for name in
                 ("STATUS.md", "README.md", "GOAL_SPEC.md", "REFINEMENT.md",
                  "ASSUMPTIONS.md", "report_round18.md", "manuscript_round18.md")}
    declared_markers = {
        "docs_4397": any("4,397" in t for t in docs_text.values()),
        "docs_387": any("387" in t for t in docs_text.values()),
        "docs_3491": any("3,491" in t for t in docs_text.values()),
        "docs_282_files": any("282" in t for t in docs_text.values()),
        "docs_27_manifests": any("27 R18 manifests" in t or "27 manifests" in t
                                 for t in docs_text.values()),
        "report_trivial_6_16_target13_open": (
            "`T_trivial^2` stays in `[6,16]` with target 13" in docs_text["report_round18.md"]
        ),
        "manuscript_trivial_6_16": (
            "T_trivial^{(x)2}` remains in `[6,16]`" in docs_text["manuscript_round18.md"]
        ),
        "manuscript_crossing_4n_minus_1_n2_open": (
            "`4^n-1` (target n=1 obstructed; n>=2 open)" in docs_text["manuscript_round18.md"]
        ),
        "docs_mention_4n_minus_2": any("4^n-2" in t for t in docs_text.values()),
        "docs_mention_cn6": any("coherent_n6" in t for t in docs_text.values()),
        "docs_mention_group_algebra_lane": any("coherent_group_algebra" in t
                                               for t in docs_text.values()),
    }

    # manuscript audit committed state
    ma = read_json("experiments/round18_manuscript_audit/data/results.json")
    ma_checks = {c["name"]: c["ok"] for c in ma["checks"]}
    ma_ac = ma["data"]["artifact_consistency"]
    ma_claims = []
    with open(ROOT / "experiments/round18_manuscript_audit/claims.tsv",
              encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            ma_claims.append(r)
    ma_claim_nums = {}
    for r in ma_claims:
        if r["id"] in ("R18MANA-10", "R18MANA-11", "R18MANA-12"):
            ma_claim_nums[r["id"]] = {
                "status": r["status"],
                "mentions_27_lanes": "27 round18_* lanes" in r["claim"] or "27 lanes" in r["claim"],
                "mentions_4397": "4,397" in r["claim"],
                "mentions_five_mismatches": "five mismatches" in r["claim"]
                or "only five" in r["claim"],
                "mentions_282": "282" in r["claim"],
            }
    ma_test_text = read_text("tests/test_round18_manuscript_audit.py")
    ma_test_asserts_all_pass = ("all_checks_passed\"] is True" in ma_test_text
                                or "all_checks_passed\"] is True" in ma_test_text.replace(" ", ""))
    # simpler deterministic checks on test text
    ma_test_expects_true = ('summary"]["all_checks_passed"] is True' in ma_test_text
                            or 'assert res["summary"]["all_checks_passed"] is True' in ma_test_text)
    ma_test_expects_empty_failed = ('failed_checks"] == []' in ma_test_text)

    # claims stale objections
    claim_rows = {r["id"]: r for r in global_rows}
    stale_obj = {
        "R18CTN2-07_stale_objection": (
            "not obstructed by current proved bounds" in claim_rows["R18CTN2-07"]["strongest_objection"]
        ),
        "R18CGA-02_stale_objection": (
            "not excluded" in claim_rows["R18CGA-02"]["strongest_objection"]
            and "n>=2" in claim_rows["R18CGA-02"]["strongest_objection"]
        ),
    }

    # target-specific committed comparisons
    # 1. coherent_n6 r_max table
    cn6 = read_json("experiments/round18_coherent_n6/data/results.json")
    cn6_text = json.dumps(cn6)
    cn6_markers = {
        "rmax_values_in_results": all(str(x) in cn6_text for x in
                                      [3, 11, 45, 181, 724, 2896, 11585, 46341]),
        "target_13_46_claims": ("11 < 13" in cn6_text or "11<13" in cn6_text
                                or "13" in cn6_text) and "46" in cn6_text,
    }
    # 2. group algebra D-2
    cga = read_json("experiments/round18_coherent_group_algebra/data/results.json")
    cga_text = json.dumps(cga)
    cga_markers = {
        "D_minus_2_present": ("4^n - 2" in cga_text or "4^n-2" in cga_text
                              or "D - 2" in cga_text or "d_minus_2" in cga_text.lower()),
        "char_not_2": ("char" in cga_text and "2" in cga_text),
    }
    # 3. moment asymptotic MAS-3 wording
    mas = read_json("experiments/round18_moment_asymptotic/data/results.json")
    mas_text = json.dumps(mas)
    mas_markers = {
        "mas3_majorised_by_flat_wording": "majorised by the flat spectrum" in mas_text,
    }
    # 4. mm_rank_sandwich rectangular table exact comparison
    mmr = read_json("experiments/round18_mm_rank_sandwich/data/results.json")
    rows = mmr["subrank_sandwiches"]["rectangular"]["rows"]
    recomputed = core.mm_sandwich_report()["table"]
    rect_match_simple = True
    rect_match_intref = True
    rect_upper_rule_ok = True
    rect_exact_flag_ok = True
    open_rows = []
    for row in rows:
        b, a, c = row["dims"]
        rec = recomputed[f"{b},{a},{c}"]
        if rec["simple_cyclic"] != row["upper_simple_cyclic"]:
            rect_match_simple = False
        if rec["integer_refinement"] != row["upper_integer_refinement"]:
            rect_match_intref = False
        base = min(row["upper_flattening"], rec["integer_refinement"], rec["simple_cyclic"])
        expected_final = base - 1 if (b == a == c and a % 2 == 1 and a >= 5) else base
        if expected_final != row["upper_final"]:
            rect_upper_rule_ok = False
        if row["exact"] != (row["lower_coordinate"] == row["upper_final"]):
            rect_exact_flag_ok = False
        if not row["exact"]:
            open_rows.append([b, a, c])
    mmr_markers = {
        "rect_rows": len(rows),
        "simple_matches_all": rect_match_simple,
        "intref_matches_all": rect_match_intref,
        "upper_rule_matches_all": rect_upper_rule_ok,
        "exact_flag_matches": rect_exact_flag_ok,
        "open_rows": open_rows,
        "exact_count": sum(1 for r in rows if r["exact"]),
    }
    # 5. mm_decouple collision marker
    mmd = read_json("experiments/round18_mm_decouple/data/results.json")
    mmd_text = json.dumps(mmd)
    mmd_claims_text = read_text("experiments/round18_mm_decouple/claims.tsv")
    mmd_markers = {
        "MMD10_open_Q_tilde_Alt3": "Q~ in [2,3]" in mmd_text and "R~ in [3,5]" in mmd_text,
        "MMD10_no_primary_source": "no primary source states exact Q~(Alt_3)" in mmd_claims_text
        or "no primary source" in mmd_claims_text.lower(),
    }
    # 6. spectral_exotic2 BREMMER citation and K1 values
    spx = read_json("experiments/round18_spectral_exotic2/data/results.json")
    spx_text = json.dumps(spx)
    spx_markers = {
        "bremner_wrong_authors": ("A. Bremner, J. Hu" in spx_text
                                  or "Bremner, J. Hu" in spx_text),
        "k1_ranks_present": all(str(x) in spx_text for x in (16, 12, 9, 8)),
    }
    # 7. ca_general counts
    cag = read_json("experiments/round18_ca_general/data/results.json")
    cag_text = json.dumps(cag)
    cag_markers = {
        "census_totals_present": all(s in cag_text for s in
                                     ("13824", "538", "6643")),
        "strict_2611_183": ("2611" in cag_text and "183" in cag_text),
        "rule_rows_38": len(cag_text) > 0 and "38" in cag_text,
    }
    # 8. coherent_n2_exact targets
    n2e = read_json("experiments/round18_coherent_n2_exact/data/results.json")
    n2e_text = json.dumps(n2e)
    n2e_markers = {"targets_present": "26483" in n2e_text and "7415" in n2e_text}

    checks = {
        "docs_declare_stale_4397_387": (
            declared_markers["docs_4397"] and declared_markers["docs_387"]
        ),
        "docs_stale_snapshot_vs_current": (
            docs_text and total_claims == 4557 and len(r18_rows) == 547
            and len(r18_dirs) == 39 and len(test_files) == 294
            and def_test_count == 3602 and len(manifests) == 39
        ),
        "superseded_coherent_phrases_present_in_docs": (
            declared_markers["report_trivial_6_16_target13_open"]
            and declared_markers["manuscript_trivial_6_16"]
            and declared_markers["manuscript_crossing_4n_minus_1_n2_open"]
        ),
        "docs_missing_new_wave456_results": (
            not declared_markers["docs_mention_4n_minus_2"]
            and not declared_markers["docs_mention_cn6"]
            and not declared_markers["docs_mention_group_algebra_lane"]
        ),
        "manuscript_audit_committed_failures": (
            ma["summary"]["all_checks_passed"] is False
            and ma["summary"]["failed_checks"] == [
                "artifact_counts_consistency", "manifest_hash_verification",
                "manuscript_structure_and_bibliography"]
            and ma_checks["artifact_counts_consistency"] is False
            and ma_checks["manifest_hash_verification"] is False
            and ma_checks["manuscript_structure_and_bibliography"] is False
        ),
        "manuscript_audit_claims_stale_vs_refreshed": (
            len(ma_ac["lanes"]) == 31 and ma_ac["claims"]["claims_total"] == 4397
            and ma_ac["source_hash_bad"] and len(ma_ac["source_hash_bad"]) == 16
            and ma_claim_nums["R18MANA-10"]["status"] == "proved"
            and ma_claim_nums["R18MANA-10"]["mentions_27_lanes"]
            and ma_claim_nums["R18MANA-10"]["mentions_4397"]
            and ma_claim_nums["R18MANA-11"]["mentions_five_mismatches"]
            and ma_test_expects_true and ma_test_expects_empty_failed
        ),
        "manuscript_audit_lane_list_incomplete": (
            len([d for d in r18_dirs
                 if d not in ma_ac["lanes"]
                 and d not in ("round18_manuscript_audit", "round18_source_novelty2")]) == 7
        ),
        "stale_objections": all(stale_obj.values()),
        "rect_table_recomputed": (
            rect_match_simple and rect_match_intref and rect_upper_rule_ok
            and rect_exact_flag_ok and mmr_markers["rect_rows"] == 64
            and mmr_markers["exact_count"] == 61
            and sorted(open_rows) == [[3, 4, 4], [4, 3, 4], [4, 4, 3]]
        ),
        "target_markers": (
            cn6_markers["rmax_values_in_results"] and cn6_markers["target_13_46_claims"]
            and cga_markers["char_not_2"]
            and mas_markers["mas3_majorised_by_flat_wording"]
            and mmd_markers["MMD10_open_Q_tilde_Alt3"]
            and mmd_markers["MMD10_no_primary_source"]
            and spx_markers["bremner_wrong_authors"]
            and spx_markers["k1_ranks_present"]
            and cag_markers["census_totals_present"]
            and cag_markers["strict_2611_183"]
            and n2e_markers["targets_present"]
        ),
    }
    return {
        "current": {
            "round18_dirs": len(r18_dirs),
            "round18_dir_names": r18_dirs,
            "claims_total": total_claims,
            "claims_round18": len(r18_rows),
            "status_counts_round18": status_counts,
            "test_files": len(test_files),
            "def_test_count": def_test_count,
            "round18_manifests": len(manifests),
        },
        "declared_doc_markers": declared_markers,
        "manuscript_audit": {
            "all_checks_passed": ma["summary"]["all_checks_passed"],
            "failed_checks": ma["summary"]["failed_checks"],
            "check_api": ma_checks,
            "refreshed_lanes": ma_ac["lanes"],
            "refreshed_claims": ma_ac["claims"],
            "source_hash_bad": len(ma_ac["source_hash_bad"]),
            "claim_checks": ma_claim_nums,
            "test_expects_all_pass": ma_test_expects_true,
        },
        "stale_objections": stale_obj,
        "rect_table": mmr_markers,
        "markers": {"cn6": cn6_markers, "cga": cga_markers, "mas": mas_markers,
                    "spx": spx_markers, "cag": cag_markers, "n2e": n2e_markers},
        "checks": checks,
        "all_ok": all(checks.values()),
    }


# ---------------------------------------------------------------------------
# checks assembly
# ---------------------------------------------------------------------------

def _ledger_check(sources: list, verdicts: list, clashes: list) -> dict:
    quote_ok = True
    for s in sources:
        for q in s["quotes"]:
            if q["sha256"] != core.sha256_text(q["text"]):
                quote_ok = False
        payload = {k: v for k, v in s.items() if k != "record_sha256"}
        if s["record_sha256"] != core.sha256_text(
                json.dumps(payload, sort_keys=True, separators=(",", ":"))):
            quote_ok = False
        for key in ("authors", "title", "version", "url", "doi", "response_ids",
                    "fetch_status", "theorem_labels"):
            if s[key] in (None, "", []):
                quote_ok = False
    verdict_ids = [v["id"] for v in verdicts]
    clash_ids = [c["id"] for c in clashes]
    ok = (quote_ok and len(sources) == 30 and len(verdicts) == 21
          and len(clashes) == 16
          and verdict_ids == ["NV-%02d" % i for i in range(1, 22)]
          and clash_ids == ["R18SRC2-C%02d" % i for i in range(1, 17)]
          and all(c["severity"] in {"minor", "moderate", "major", "informational"}
                  for c in clashes))
    return {"name": "source_ledger_quote_hashes_and_verdict_integrity",
            "ok": ok,
            "detail": {"sources": len(sources), "verdicts": len(verdicts),
                       "clashes": len(clashes), "quote_hashes_ok": quote_ok}}


def _startup_check() -> dict:
    ok = (len(SEARCHES) == 12 and all(s["response_id"].startswith("my0z")
                                       for s in SEARCHES)
          and len(FETCH_RECORDS) == 23
          and sum(1 for f in FETCH_RECORDS if f["status"] == "fetched") >= 18
          and any(f["status"] == "fetch_failed" for f in FETCH_RECORDS))
    return {"name": "startup_and_fetch_records", "ok": ok,
            "detail": {"searches": len(SEARCHES), "fetches": len(FETCH_RECORDS)}}


def _committed_check() -> dict:
    ev = committed_evidence()
    missing = [k for k, v in ev["files"].items() if not v.get("sha256")]
    ok = not missing and len(ev["files"]) == len(COMMITTED_FILES)
    return {"name": "committed_snapshot_hashes", "ok": ok,
            "detail": {"files": len(ev["files"]), "missing": missing}}


def build_all() -> dict:
    sources = sources_with_hashes()
    verdicts = novelty_verdicts()
    clashes = clash_register()

    target = core.target_and_rmax_report()
    cross = core.crossing_flattening_report()
    box = core.box_contraction_report()
    cls = core.class_structured_report()
    cga = core.cga_and_fourier_report()
    mom = core.moment_asymptotic_report()
    mmr = core.mm_sandwich_report()
    mmd = core.mm_decouple_report()
    spx = core.spectral_candidates_report()
    cag = core.ca_general_report()
    recon = reconciliation_report()

    checks = [
        _startup_check(),
        _ledger_check(sources, verdicts, clashes),
        {"name": "target_arithmetic_crossing_rmax", "ok": target["all_ok"],
         "detail": target["checks"]},
        {"name": "crossing_flattening_structural", "ok": cross["all_ok"],
         "detail": cross["checks"]},
        {"name": "box_contractions_and_lower_bounds", "ok": box["all_ok"],
         "detail": box["checks"]},
        {"name": "class_structured_pair_class_calg1", "ok": cls["all_ok"],
         "detail": cls["checks"]},
        {"name": "cga1_fourier_identities", "ok": cga["all_ok"],
         "detail": cga["checks"]},
        {"name": "moment_nonadditivity_flat_majorization", "ok": mom["all_ok"],
         "detail": mom["checks"]},
        {"name": "mm_rank_sandwich_exact_values", "ok": mmr["all_ok"],
         "detail": mmr["checks"]},
        {"name": "mm_decouple_wedderburn_alt3", "ok": mmd["all_ok"],
         "detail": mmd["checks"]},
        {"name": "spectral_slice_candidates", "ok": spx["all_ok"],
         "detail": spx["checks"]},
        {"name": "ca_general_unit_tau_census", "ok": cag["check_stats"] if False else cag["all_ok"],
         "detail": cag["checks"]},
        {"name": "reconciliation_and_manuscript_audit", "ok": recon["all_ok"],
         "detail": recon["checks"]},
        _committed_check(),
    ]

    # open ledger / residual risks
    open_ledger = [
        "OPEN-SRC2-1: exact priority of the crossing-cut Sylvester bound and class-structured/pair-class theorems remains search-bounded; no broad priority asserted.",
        "OPEN-SRC2-2: Hexagon 2612.04515v1 is unrefereed AI-generated; Lean archive and earlier note [T] not fetched; odd-side equality exclusion audited by hand/finite k=3 graph only.",
        "OPEN-SRC2-3: stat ks of VZ26/VBCLNWZ25/BCFLN26/SDW26/ALP26/ALMAN_LI26 are unrefereed 2026 preprints; theorem numbers refer to fetched versions.",
        "OPEN-SRC2-4: Strassen 1987/1988/1991 original papers not fetched; attributions taken from WZ25, VZ26 and GZ25 reference lists.",
        "OPEN-SRC2-5: exact Q~(Alt_3)=3 is prior (GZ25); R~(Alt_3) remains open in [3,5]; no spectral separator constructed.",
        "OPEN-SRC2-6: MAS-3 wording defect requires target-lane correction; mathematical conclusions survive.",
        "OPEN-SRC2-7: manuscript_audit base inconsistency and stale root docs require coordinator reconciliation; not edited in this lane.",
        "OPEN-SRC2-8: unit-count formula/cyclic-code duality are standard prior art; packaged layout/tau theorems are new bounded applications only.",
    ]
    residual_risks = [
        "Hexagon quadratic bound relies on an unrefereed AI-generated note; independent lane reproof audited structurally only.",
        "Moment-polytope p_4 non-membership and 2503.22633 Theorem 1.9/Example 4.4 are external unrefereed premisses.",
        "WDGC13 three-qubit W-pyramid facet lambda sum >= 2 not found verbatim in fetched main text; secondary confirmation used.",
        "GZ25 Lemma 2.5 is an unrefereed arXiv v2; Q~(D)=3 also attributed to CW90/CGLV22 which were not fetched directly.",
        "Manuscript-audit committed checks fail at base d82f2b9; our audit records this without editing the target lane.",
        "Root docs/report/manuscript retain superseded coherent target-13/46 and snapshot-count statements.",
        "Spectral_exotic2 BREMMER12 citation has wrong authors/title for arXiv:1106.5068v1.",
        "VBCLNWZ25 and VZ26 author omissions/stale dates in moment_asymptotic/manuscript_audit/mm_rank_sandwich records.",
        "No broad priority claim is made; absence of prior matches is bounded to executed searches.",
        "Bounded exact computations certify finite facts only.",
    ]

    summary = {
        "check_count": len(checks),
        "checks_passed": sum(1 for c in checks if c["ok"]),
        "checks_failed": sum(1 for c in checks if not c["ok"]),
        "failed_checks": [c["name"] for c in checks if not c["ok"]],
        "all_checks_passed": all(c["ok"] for c in checks),
        "source_count": len(sources),
        "clash_count": len(clashes),
        "clash_severity_counts": {
            sev: sum(1 for c in clashes if c["severity"] == sev)
            for sev in ("major", "moderate", "minor", "informational")
        },
        "novelty_verdict_count": len(verdicts),
        "novelty_verdict_counts": {
            k: sum(1 for v in verdicts if v["verdict"] == k)
            for k in sorted({v["verdict"] for v in verdicts})
        },
    }
    return {
        "definitions": {
            "field_scopes": {
                "crossing_sylvester": "any field F, nonzero phases omega; rank/Sylvester over F",
                "cga1": "any field F with char F != 2",
                "mm_banana_quadratic_hexagon": "every field (source note)",
                "kmz_border_geometric": "algebraically closed field (e.g. C)",
                "moment_polytopes": "complex tensors (CVZ/VBCLNWZ25)",
                "wedderburn": "C (semisimple group algebra, char 0)",
                "ca_general": "GF(2)[S]/(S^n+1)",
            },
            "quote_hash_convention": "sha256 over declared ASCII transcription (whitespace collapsed/transliterated), not over remote bytes; record_sha256 over canonical JSON without record_sha256",
            "caps": {"unit_census_n_max": 14, "rule150_n_range": [4, 60],
                     "rectangular_formats": 64, "tensor_power_n": 2,
                     "k1_flattening_dims": "<=96 columns", "no_floats_rng_clock": True},
        },
        "startup_searches": SEARCHES,
        "fetch_records": FETCH_RECORDS,
        "sources": sources,
        "novelty_verdicts": verdicts,
        "clash_register": clashes,
        "committed_evidence": committed_evidence(),
        "reconciliation": recon,
        "exact_results": {
            "target_and_rmax": target,
            "crossing_flattening": cross,
            "box_contractions": box,
            "class_structured": cls,
            "cga_fourier": cga,
            "moment_asymptotic": mom,
            "mm_sandwich": mmr,
            "mm_decouple": mmd,
            "spectral_candidates": spx,
            "ca_general": cag,
        },
        "checks": checks,
        "summary": summary,
        "open_ledger": open_ledger,
        "residual_risks": residual_risks,
    }
