"""Independent Wave-1 adversarial audit: assembly, verdict ledger and checks.

Reads committed target lanes only as text/JSON/TSV for hashing and evidence
cross-reference; never imports or edits them.  No floats in the output.
"""

from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)

TARGET_LANES = [
    "round18_heterodox",
    "round18_coherent_obstruction",
    "round18_algebraic_sep",
    "round18_ca_spacetime",
    "round18_mm_connection",
    "round18_geometry_compression",
    "round18_q2_proof",
    "round18_q2_adv",
]

TARGET_FILES = ["claims.tsv", "notes.md", "data/results.json"]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audited_target_hashes() -> Dict[str, str]:
    out: Dict[str, str] = {}
    for lane in TARGET_LANES:
        for rel in TARGET_FILES:
            p = ROOT / "experiments" / lane / rel
            if p.exists():
                out["experiments/%s/%s" % (lane, rel)] = _sha256(p)
        tp = ROOT / "tests" / ("test_%s.py" % lane)
        if tp.exists():
            out["tests/test_%s.py" % lane] = _sha256(tp)
    return out


PRIMARY_SOURCES = [
    {
        "id": "CVZ",
        "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors",
        "url": "https://arxiv.org/abs/1709.07851",
        "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79",
        "doi": "10.1090/jams/996",
        "theorems_used": [
            "Theorem 1.1 (spectral theorem)",
            "Example 1.4 (gauge points)",
            "Definition 1.5 / Proposition 1.6 (Q~=min_phi, R~=max_phi)",
            "Theorem 3.30 (E^theta = E_theta over entanglement polytope)",
            "Corollary 3.31 (F^theta = F_theta universal spectral point)",
            "Corollary 5.7 (asymptotic slice rank = min_theta 2^{E^theta})",
            "Example 4.8 (type/tight tensors; W value h(1/3))",
        ],
        "fetched": "arxiv HTML v3 fetch response my0smksfybu0a1; search id my0skene55xnky",
    },
    {
        "id": "KMZ",
        "citation": "S. Kopparty, G. Moshkovitz, J. Zuiddam, Geometric Rank of Tensors and Subrank of Matrix Multiplication",
        "url": "https://arxiv.org/abs/2002.09472",
        "version": "arXiv:2002.09472v3 (26 Apr 2023); Discrete Analysis 2023:1, 25 pp.",
        "doi": "10.19086/da.73322",
        "theorems_used": [
            "Theorem 1 (Q <= GR <= SR)",
            "Theorem 2 (border subrank Q_bar <= GR)",
            "Theorem 3 (Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) for e+h>=l; m case ceil(3m^2/4))",
            "Theorem 5 / Section 1.5 (higher-order geometric rank extension)",
        ],
        "caveat": (
            "The coherent_obstruction lane cites the CCC 2020 version "
            "(LIPIcs 169, Article 35, DOI 10.4230/LIPIcs.CCC.2020.35) with "
            "Theorem numbers 1/6, 12, 17; the final published Discrete "
            "Analysis 2023 version renumbers the same facts as Theorems 1, 2, 3, 5."
        ),
        "fetched": "PDF fetch response my0skirxlp5eje",
    },
    {
        "id": "Kleinberg",
        "citation": "R. Kleinberg, A nearly tight upper bound on tri-colored sum-free sets in characteristic 2",
        "url": "https://arxiv.org/abs/1605.08416",
        "version": "arXiv:1605.08416v1 (26 May 2016), single version; unrefereed preprint",
        "theorems_used": ["Theorem 1: upper bound 6*C(n, floor(n/3)) for F_2^n"],
        "caveat": "lower-order constants; only the asymptotic rate 2^{H_2(1/3)} is used; conditional premiss for monomial subrank",
        "fetched": "web search id my0smcl2vwh0m5",
    },
    {
        "id": "Landsberg",
        "citation": "J. M. Landsberg, The border rank of the multiplication of 2x2 matrices is seven",
        "url": "https://arxiv.org/abs/math/0407224",
        "version": "arXiv:math/0407224v3; J. Amer. Math. Soc. 19(2) (2006) 447-459",
        "doi": "10.1090/S0894-0347-05-00506-0",
        "theorems_used": ["main theorem: border rank of 2x2 matrix multiplication = 7"],
        "caveat": "rank lower bound 7 quoted classically (Alder-Strassen/Strassen-Winograd); not reproved here",
        "fetched": "web search id my0smrfhzwu7hr",
    },
    {
        "id": "VVWXZ24",
        "citation": "V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou, New Bounds for Matrix Multiplication: from Alpha to Omega",
        "url": "https://arxiv.org/abs/2307.07970",
        "version": "arXiv:2307.07970 (2023); SODA 2024, DOI 10.1137/1.9781611977912.134",
        "theorems_used": ["omega < 2.371552"],
        "caveat": ("a newer 2025 SODA result reports omega < 2.371339 (superseding upper "
                   "only; bracket 2 <= omega < 3 and 2^omega < 8 unchanged)"),
        "fetched": "web search id my0sn3yt6yjzn8",
    },
    {
        "id": "WZ",
        "citation": "A. Wigderson, J. Zuiddam, Asymptotic Spectra: Theory, Applications and Extensions",
        "url": "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
        "version": "Bulletin AMS (2026), DOI 10.1090/bull/1880; Theorem 4.22",
        "theorems_used": ["Theorem 4.22: Q~(MM_m) = m^2 for all m (quoting Strassen 1987)"],
        "caveat": "Strassen 1987 DOI 10.1515/crll.1987.375-376.406 not directly fetched",
        "fetched": "web search id my0smeom1h5xb3 (page 60)",
    },
    {
        "id": "CVZ_GRAPH",
        "citation": "M. Christandl, P. Vrana, J. Zuiddam, Asymptotic tensor rank of graph tensors: beyond matrix multiplication",
        "url": "https://arxiv.org/abs/1609.07476",
        "version": "arXiv:1609.07476",
        "theorems_used": ["q(T(G)) = mincut(G) asymptotic subrank identity; maxcut rank bound"],
        "caveat": "used by mm_connection lanes for graph endpoints; not reproved here",
        "fetched": "web search id my0sn7ffqnbimm",
    },
    {
        "id": "AAJT_CKW",
        "citation": "Acín et al. quant-ph/0003050v3 (PRL 85 1560); Coffman-Kundu-Wootters quant-ph/9907047v2 (PRA 61 052306); Cayley 1845 hyperdeterminant",
        "url": "https://arxiv.org/abs/quant-ph/0003050 ; https://arxiv.org/abs/quant-ph/9907047",
        "version": "as cited by committed round18_heterodox lane",
        "theorems_used": ["5-dimensional 3-qubit LU moduli count; three-tangle/GHZ-W SLOCC classes"],
        "caveat": "metadata accepted from committed lane; not directly refetched in this audit",
        "fetched": "not fetched in this lane (qualified)",
    },
]


VERDICT_ENTRIES = [
    # --- round18_heterodox ---
    ("R18HET-02", "round18_heterodox", "confirmed", "definitions audit + PT non-GL witness",
     "B is G_U invariant only while restriction-monotone points are G_GL invariant; PT rank witness confirms the gauge mismatch."),
    ("R18HET-03", "round18_heterodox", "qualified", "profile_3qubit + AAJT citation",
     "D2/W matched 3-qubit B profiles recomputed; 5-dim LU moduli count is cited from AAJT (not refetched)."),
    ("R18HET-04", "round18_heterodox", "confirmed", "heterodox/hyperdeterminant_ranks",
     "Det(GHZ)=1, Det(W)=0, Det(D2)=2; tangles 1,0,8/9; R(D2)=2 vs R(W)=3 recomputed."),
    ("R18HET-05", "round18_heterodox", "confirmed", "heterodox/p_theta_rescaling",
     "Exact LogF values/gaps and delta_X(S)=L e_S on 7 subsets x 4 metrics recomputed; rescaling to one CVZ point is a reframing."),
    ("R18HET-07", "round18_heterodox", "confirmed", "heterodox/coherent_counterexample",
     "(A^{x3})<2>_3 values [2,3,3,3,5,5,5,9], Q_M=1, coherent Q=2 recomputed; Q_M not GL-invariant/non-monotone."),
    ("R18HET-08", "round18_heterodox", "confirmed", "heterodox/wave9_constants + n2_tricolored_witness",
     "c=9/2^{4/3} brackets/cubes, binomial n<=12, n=2 witness and Pauli signs recomputed; Kleinberg v1 unrefereed premiss."),
    ("R18HET-09", "round18_heterodox", "confirmed", "heterodox/twisted_pair",
     "PT01 rank 4 (trivial) vs 16 (pauli); spectator filters diag(1,2,1,1),(1,1,3,1) change trivial PT rank 4->16."),
    ("R18HET-10", "round18_heterodox", "confirmed", "heterodox/twisted_pair",
     "Identical 14-cut profile [4,4,16,4,16,4,4], balanced 4I, rho01 rank 4 trace 16, PT ranks 4 vs 16."),
    ("R18HET-12", "round18_heterodox", "confirmed", "heterodox/ca_n5_static_causal",
     "CA N=5: P order 3, 1022 cuts lambda-equal, supports 32, 256-rule radius-one depth 1 vs 2 (cap 4 not hit)."),
    ("R18HET-13", "round18_heterodox", "confirmed", "ca_spacetime dualities",
     "Additive ring-CA B is equivalent to labeled matroid connectivity lambda; no static-to-causal bridge in lane."),
    ("R18HET-14", "round18_heterodox", "qualified", "evaluative judgement",
     "Campaign substantiveness classification is a strategic judgment, not a theorem; recorded as such."),
    ("R18HET-15", "round18_heterodox", "qualified", "primary source audit",
     "CVZ v3, Kleinberg v1, KMZ, Landsberg, VVWXZ verified via fetch/search; AAJT/CKW metadata not refetched."),
    ("R18HET-16", "round18_heterodox", "qualified", "source-bounded novelty verdict",
     "Prior-art mechanisms confirmed (Cayley, GHZ/W SLOCC, CVZ, Kleinberg); verdict bounded to sources checked."),
    ("R18HET-18", "round18_heterodox", "qualified", "central subset re-audited",
     "Cannot re-audit all 23 Round-17 target claims here; the central subset I recomputed has 0 refutations."),
    # --- round18_coherent_obstruction ---
    ("R18COBS-01", "round18_coherent_obstruction", "confirmed", "coherent_obstruction/target_table",
     "Finite-witness equivalence and target_n = min{r:16^n r^3 > 729^n} verified exact."),
    ("R18COBS-02", "round18_coherent_obstruction", "confirmed", "coherent_obstruction/target_table",
     "targets n=1..8 = 4,13,46,163,582,2076,7415,26483; 27*1024^n > 64*729^n for n=3..8."),
    ("R18COBS-03", "round18_coherent_obstruction", "confirmed", "coherent_obstruction/contraction",
     "Contraction lemma proof audited; n=1 contraction gives S; S_trivial Fourier=16<4>_3; S_pauli iso M_2 verified."),
    ("R18COBS-04", "round18_coherent_obstruction", "qualified", "contraction + KMZ provenance",
     "n=2 Pauli bound 12<13 confirmed; cited Theorem numbers 17/12 belong to CCC 2020 version, DA 2023 renumbers (Thm 2,3)."),
    ("R18COBS-05", "round18_coherent_obstruction", "confirmed", "coherent_obstruction/profiles_and_invariants",
     "Profile [4,4,16,4,16,4,4], singleton 4I, crossing cut rank 16 = support -> rank=border rank=16^n."),
    ("R18COBS-07", "round18_coherent_obstruction", "confirmed", "coherent_obstruction/geometric_rank",
     "GR_4 n=1 = 4 (trivial) and 3 (Pauli) independently by dimension stratification; all-n count verified/symbolic."),
    ("R18COBS-08", "round18_coherent_obstruction", "confirmed", "coherent_obstruction/contraction",
     "Explicit Pauli representation and center dims 1 (Pauli) vs 4 (trivial); associativity exact; general n by induction."),
    ("R18COBS-09", "round18_coherent_obstruction", "confirmed", "coherent_obstruction/profiles_and_invariants",
     "PT ranks 4 vs 16; Walsh supports 16 (all coeff 16) and 64 (+8 x48, -8 x16) recomputed."),
    ("R18COBS-10", "round18_coherent_obstruction", "qualified", "balancedness recomputed; GIT external",
     "Balancedness exact; polystability uses external Kempf-Ness theorem not reproved in lane or here."),
    ("R18COBS-12", "round18_coherent_obstruction", "qualified", "target verdicts + cross-lane resolution",
     "n=2 Pauli obstructed and n>=3 open confirmed; open item Q(T_pauli) in {2,3} is now resolved to 2 by R18MM-03 + Lemma 2 and other lanes."),
    ("R18COBS-13", "round18_coherent_obstruction", "qualified", "open ledger",
     "Most open items remain open; Q(T_pauli)=2 no longer open; Q(T_trivial)=2 imported from committed text."),
    # --- round18_algebraic_sep ---
    ("R18ALSEP-02", "round18_algebraic_sep", "confirmed", "algebraic_sep/group_profiles",
     "Universal profile [d,d,d^2,d,d^2,d,d] and all-cuts flat/balanced recomputed for 12 group models d<=16."),
    ("R18ALSEP-03", "round18_algebraic_sep", "confirmed", "support + crossing-cut rank",
     "Rank = border rank = asymptotic rank d^2 by support upper and crossing flattening rank d^2 lower."),
    ("R18ALSEP-04", "round18_algebraic_sep", "confirmed", "group_profiles + machine algebra checks",
     "Associativity and center/rank tables for declared small twisted group algebras recomputed; general Wedderburn cited standard."),
    ("R18ALSEP-05", "round18_algebraic_sep", "confirmed", "algebraic_sep/pt_invariants",
     "Abelian PT block formula rank d^2/|R| with block rank d/|R| recomputed for C4/F2^2/F2^3/F2^4/Z3^2; D4/Q8 PT=20 direct."),
    ("R18ALSEP-06", "round18_algebraic_sep", "confirmed", "algebraic_sep/pt_invariants",
     "11 same-order/same-profile pairs with distinct PT rank recomputed; trivial PT charpoly first coeffs 1,-16,96,-256,256 and Pauli distinct."),
    ("R18ALSEP-07", "round18_algebraic_sep", "confirmed", "algebraic_sep/cocycle_classification",
     "GF(2) cocycle dims 4/10/21, beta ranks 1/3/6, kernels 8/128/32768, form and cocycle count tables recomputed."),
    ("R18ALSEP-08", "round18_algebraic_sep", "confirmed", "algebraic_sep/cocycle_classification",
     "All 16 F2^2 +-1 cocycles reduced by Q(i) diagonal unitaries, 8/8 split by beta rank, 16/16 solved."),
    ("R18ALSEP-09", "round18_algebraic_sep", "confirmed", "algebraic_sep/cocycle_classification",
     "Walsh support distribution {16:1,64:9,256:6}; all beta=0 cocycles LU-equivalent to trivial yet supports {16,64,256}."),
    ("R18ALSEP-10", "round18_algebraic_sep", "confirmed", "algebraic_sep/three_party_algebras",
     "3-party profiles [d,d,d]; rank windows C^d=d, M_2^{oplus m}=7m exact, C^4+M_2=11, M_3 [17,27], M_4 [31,49] arithmetic confirmed."),
    ("R18ALSEP-11", "round18_algebraic_sep", "qualified", "algebraic_sep conditional monomial",
     "Box maxima F2^1=1,F2^2=2 and constants confirmed; asymptotic rate conditional on unrefereed Kleinberg v1, monomial only."),
    ("R18ALSEP-12", "round18_algebraic_sep", "confirmed", "algebraic_sep/class_k_log_sums",
     "R~=d^2 exact; no unconditional distinct asymptotic restriction class; reverse restriction to trivial implies omega=2 (omega open)."),
    ("R18ALSEP-13", "round18_algebraic_sep", "confirmed", "algebraic_sep/class_k_log_sums",
     "Uniform log2 sums 9r/7 (bipartitions), 5r/3 (2|2), r (singletons); class-K blindness from flat profiles."),
    ("R18ALSEP-14", "round18_algebraic_sep", "qualified", "cost ledger",
     "Internal multiplication-rank cost confirmed; zero cost in 4-party spectra/rank/monomial subrank; exotic points open."),
    ("R18ALSEP-15", "round18_algebraic_sep", "confirmed", "scope/negatives",
     "D4/Q8 PT 20 not separating, C4/F2^2 not claimed equivalent, nonabelian outside PT formula; negatives preserved."),
    # --- round18_ca_spacetime ---
    ("R18CA-01", "round18_ca_spacetime", "confirmed", "model declaration",
     "Declared deterministic ring-CA model and exact integer cost definitions; no ambiguity found."),
    ("R18CA-02", "round18_ca_spacetime", "confirmed", "ca_spacetime/formula",
     "n=4..60 3 not dividing n (38 values): P_n*Q_n=1, support 2k+1, rho(P)=1, rho(Q)=floor((n-1)/2), P4=P4^{-1}."),
    ("R18CA-03", "round18_ca_spacetime", "confirmed", "ca_spacetime/spectrum",
     "lambda_P=lambda_Q on all 1022 cuts n=5 and all 16382 cuts n=7; flat Gram rank/eigenvalue checks on 172 cuts."),
    ("R18CA-04", "round18_ca_spacetime", "confirmed", "causal cone induction",
     "Resource bridge lower bounds sum R_s >= rho(P), area, communication volume follow from cone containment."),
    ("R18CA-05", "round18_ca_spacetime", "confirmed", "ca_spacetime/resource_and_depth",
     "Extensive separation A_min 1 vs floor((n-1)/2), Omega 3n vs n(2 floor+1); ties without range cap preserved."),
    ("R18CA-06", "round18_ca_spacetime", "confirmed", "B equality",
     "Any B-factorizable F is equal on matched pair; scoped spectral-blindness no-go."),
    ("R18CA-07", "round18_ca_spacetime", "confirmed", "ca_spacetime/formula",
     "Bounded exact formula certificates recomputed for all 38 admissible n in [4,60]."),
    ("R18CA-08", "round18_ca_spacetime", "confirmed", "ca_spacetime/spectrum",
     "172 declared Gram spot cuts: rank=2^lambda, G^2=2^{n-lambda}G, identical charpolys; 0 failures."),
    ("R18CA-09", "round18_ca_spacetime", "qualified", "ca_spacetime/resource_and_depth",
     "Exact BFS depths recomputed (11:30, 13:20, 31:30, 32:15, 64:31; pinned {5,8,16,32,64}); exact only in additive-linear radius-one class."),
    ("R18CA-10", "round18_ca_spacetime", "confirmed", "ca_spacetime/resource_and_depth",
     "rho(P_n^k)=k checked for k<=min(6, floor((n-1)/2)) on declared n; power duality symbolic."),
    ("R18CA-11", "round18_ca_spacetime", "confirmed", "scope/negatives",
     "Ties in spacetime volume and memory without range cap honestly retained; no quantum/SR claim."),
    # --- round18_mm_connection ---
    ("R18MM-01", "round18_mm_connection", "confirmed", "mm_connection/identities",
     "M_2=T_2(C_3) up to local maps, K_4=T_2(C_4) up to party-0 swap, M_2 x M_2=M_4 exact; support 8, flattening ranks [4,4,4]."),
    ("R18MM-02", "round18_mm_connection", "confirmed", "mm_connection/bounds_and_profiles",
     "Slice block identity blockdiag(N,N), rank=2 rank(N), nonzero slice ranks 2 or 4 -> R(M_2)>=5."),
    ("R18MM-03", "round18_mm_connection", "confirmed", "mm_connection/bounds_and_profiles + proof audit",
     "Q(M_2)=2: <2> box, exhaustive 3375 monomial boxes max 2 (16 optima), rank-one slice proof valid; Q_bar=3 cited KMZ."),
    ("R18MM-04", "round18_mm_connection", "qualified", "Strassen identity verified; lower bounds cited",
     "7-term decomposition equals M_2 exact (R<=7); rank lower bound 7 and border rank 7 cited (Alder-Strassen/Winograd/Landsberg)."),
    ("R18MM-05", "round18_mm_connection", "qualified", "endpoints cited",
     "Q~(M_2)=4 and R~(M_2)=2^omega cited (CVZ_GRAPH/VC17/Strassen); VZ26 interval form unrefereed."),
    ("R18MM-06", "round18_mm_connection", "confirmed", "omega bracket",
     "2 <= 74111/31250 < 3 and 2^omega < 8 verified; VVWXZ24 omega<2.371552 confirmed via search (newer 2025 upper strengthens only)."),
    ("R18MM-07", "round18_mm_connection", "confirmed", "rectangular factorization",
     "M_2 = <2,1,1> x <1,2,1> x <1,1,2> after party-2 bit swap; multiplicativity failures Q 2>1, Q~ 4>1, R 7<8, R~ 2^omega<8."),
    ("R18MM-08", "round18_mm_connection", "confirmed", "conditional equivalence",
     "Spectral/GP1-GP7 separator for Delta_4 vs M_2 iff omega>2, conditional on cited Q~ endpoints and committed realization theorems; omega open."),
    ("R18MM-09", "round18_mm_connection", "confirmed", "single-copy separators",
     "Q(Delta_4)=4>2=Q(M_2), R(Delta_4)=4<7=R(M_2), border ranks 4<7 unconditional."),
    ("R18MM-10", "round18_mm_connection", "confirmed", "padding profile",
     "M_2 x <1> and Delta_4 x <1> both profile [4,4,4,1,4,4,4]; supports 8 vs 4; normalized profile matched."),
    ("R18MM-11", "round18_mm_connection", "confirmed", "GP8 perimeter/class-K",
     "e_ab=2/3, perimeter sum 2; uniform quantum value 4 blind on both; GP8 separator existence open."),
    ("R18MM-12", "round18_mm_connection", "confirmed", "class K blindness",
     "Gauge ranks [4,4,4], log2 exponents [2,2,2], uniform quantum value 4 on both; no class-K separator."),
    ("R18MM-13", "round18_mm_connection", "open", "open route",
     "k=4 matched all-flat pairs OA_plus/OA_minus and T_trivial/T_pauli remain open; no separator known."),
    ("R18MM-14", "round18_mm_connection", "confirmed", "mm_connection/graphs_and_groups",
     "Rank_S(T_2(G))=2^{#cut edges} on 6 small graphs; mincut/maxcut/bipartite; C4 [4,16], P4/star Q~=2,R~=8; triangle strictness iff omega>2."),
    ("R18MM-15", "round18_mm_connection", "qualified", "interval arithmetic",
     "Delta(Y_3)=[3,3] vs Delta(M_2)=[4,2^omega] disjoint; W_3 interval disjoint; W_3 value cited from committed text."),
    ("R18MM-16", "round18_mm_connection", "qualified", "cited endpoints + unrefereed preprint",
     "Y_3/U_3 single-copy Q=3>2, R=3<4; spectral equivalence iff R~(U_3)>3 open; Alman-Li v2 preprint unrefereed."),
    ("R18MM-17", "round18_mm_connection", "confirmed", "mm_connection/graphs_and_groups",
     "K_4 profile [4,4,16,4,4,4,4]; D4/Q8 profile [8,8,20,8,8,8,8], support 512; group axioms."),
    ("R18MM-18", "round18_mm_connection", "confirmed", "primary source + own Q(M_2)=2",
     "Non-primary search summary claiming Q(M_2)=3 refuted: KMZ gives Q_bar(M_2)=3 and Q<=3; lane proves Q(M_2)=2."),
    # --- round18_geometry_compression ---
    ("R18COMP-02", "round18_geometry_compression", "confirmed", "geometry_compression/slice_and_symbolic",
     "W_pauli/W_triv/W_alt/W_std dim 4 and all basis elements rank 4."),
    ("R18COMP-03", "round18_geometry_compression", "confirmed", "geometry_compression/slice_and_symbolic",
     "det P=-4; P^{-1}M_a P=I_2 x rho_a; det B=det X^2; 8 nonzero 3x3 minors divisible by det X; four cross-block squares; ranks only 2/4."),
    ("R18COMP-04", "round18_geometry_compression", "confirmed", "geometry_compression/slice_and_symbolic",
     "F=H_2 x H_2 diagonalises W_triv; ranks 1,2,3,4; explicit rank-one element in W_triv."),
    ("R18COMP-05", "round18_geometry_compression", "confirmed", "geometry_compression/slice_and_symbolic",
     "M_a^alt = s(a) D P_a D and W_alt = D W_triv D exact."),
    ("R18COMP-06", "round18_geometry_compression", "confirmed", "symbolic proof audit + GF3 corroboration",
     "No rank-three diagonal compression: Case A/B proof audited line by line (char != 2); GF3 exhaustive 1600 classes corroborates."),
    ("R18COMP-07", "round18_geometry_compression", "confirmed", "geometry_compression/gf3_compression",
     "1600 projective classes: image dim {3:64,4:1536}; max indep rank-one {0:576,1:768,2:256}; D_3-type count 0."),
    ("R18COMP-08", "round18_geometry_compression", "qualified", "not recomputed",
     "Rational negative-control (dim 4, three independent rank-one with factor rank 2) accepted from target exact certificate; not repeated here."),
    ("R18COMP-09", "round18_geometry_compression", "confirmed", "geometry_compression + cross-lane",
     "Q(T_pauli)=2: <2>_4 box verified; upper via rank forcing + compression theorem; agrees with mm contraction/Q(M_2)=2 and q2 lanes."),
    ("R18COMP-10", "round18_geometry_compression", "confirmed", "geometry_compression/rank_loci_minor",
     "p=3,5,7 rank counts match #rank0=1, #rank2=(p-1)(p+1)^2, #rank4=p^4-1-that; trivial/alt C(4,k)(p-1)^k."),
    ("R18COMP-11", "round18_geometry_compression", "confirmed", "geometry_compression/rank_loci_minor",
     "Minor constraint systems GF(3),GF(5): 1 global section for W_pauli/W_std, 1+4(p-1) trivial/alt, 1+3(p-1) D3; form ranks 10 vs 6 at GF3."),
    ("R18COMP-12", "round18_geometry_compression", "confirmed", "geometry_compression/matroids_subspaces",
     "Matroid contraction identity exhaustive: 6561 pairs W_std, 6561 W_triv, 729 D3, all hold."),
    ("R18COMP-13", "round18_geometry_compression", "confirmed", "geometry_compression/matroids_subspaces",
     "Eval matroid catalogue types match (0/8/12 loops; class sizes); rank generating formula brute-verified on [2,2]+4 and [4,4]."),
    ("R18COMP-14", "round18_geometry_compression", "confirmed", "geometry_compression/matroids_subspaces",
     "All 212 subspaces of M_2(F3) (40/130/40/1 nonzero), 25 invariant rows, dual involution holds on all nonzero subspaces."),
    ("R18COMP-15", "round18_geometry_compression", "qualified", "minrank table recomputed; complement witnesses not",
     "minrank/maxrank table 2/4,1/4,1/4,2/4,1/3,1/4 recomputed via rank spectra; orthogonal-complement rank witnesses accepted from target."),
    ("R18COMP-16", "round18_geometry_compression", "confirmed", "geometry_compression/minrank_powers",
     "W_std^{x2} span = {I_4 x M_4} after factor reorder, basis ranks 4; W_triv^{x2} Fourier-diagonal 16-dim; minrank 2^n vs 1; nu=2 vs 1."),
    ("R18COMP-17", "round18_geometry_compression", "qualified", "local maps verified; Q~ cited",
     "(S^{-1},S^T,S^T) M_2 = A_pauli and (F,F,F) A_triv = 16<4>_3 verified; Q~(MM_m)=m^2 cited WZ Thm 4.22 / Strassen 1987."),
    ("R18COMP-18", "round18_geometry_compression", "confirmed", "geometry_compression/minrank_powers",
     "Minrank non-monotone witness minrank 1 -> 3; normalization fails on D_r; no new spectral point delivered."),
    # --- Q2 cross-check ---
    ("R18Q2P-04/R18Q2A-03", "round18_q2_proof+round18_q2_adv", "confirmed", "q2_crosscheck",
     "Q0^T S_c Q1s = 2(X_c x I_2) exact for all c; det Q0, det Q1s nonzero; slice normal form valid."),
    ("R18Q2P-07/R18Q2A-08", "round18_q2_proof+round18_q2_adv", "confirmed", "three independent routes + box",
     "Q(T_pauli)=2 over C: box <2>_4 verified; geometry-compression theorem + mm contraction/Q(M_2)=2 + q2 slice proofs agree."),
    ("R18Q2A-09", "round18_q2_proof+round18_q2_adv", "confirmed", "q2_crosscheck",
     "Naive singular-span inference refuted: A0,A1,A2 rank 1 each, independent, sum det -1."),
    ("R18Q2A-12", "round18_q2_proof+round18_q2_adv", "qualified", "discrepancy register reconciliation",
     "D1 (q2_proof uncommitted) and D4 (Q(M_2) search summary) reconciled now: q2_proof committed and agrees; Q(M_2)=2 proved."),
]


DISCREPANCY_REGISTER = [
    {
        "id": "D1",
        "target": "R18COBS-04, R18COBS-07, R18COBS-14",
        "kind": "provenance/version numbering",
        "detail": (
            "coherent_obstruction cites KMZ20 CCC 2020 (LIPIcs 169, Article 35, "
            "DOI 10.4230/LIPIcs.CCC.2020.35) Theorem 17/12/1-6; the final "
            "published version is Discrete Analysis 2023:1 (arXiv:2002.09472v3, "
            "DOI 10.19086/da.73322), where the same facts are Theorem 3 "
            "(border subrank formula), Theorem 2 (Q_bar<=GR), Theorem 1 "
            "(Q<=GR), Theorem 5 (k-tensors). The inequality is confirmed; only "
            "the theorem numbering is version-dependent."
        ),
    },
    {
        "id": "D2",
        "target": "R18COBS-12, R18COBS-13 vs R18MM-03/R18COMP-09/R18Q2*",
        "kind": "cross-lane resolution",
        "detail": (
            "coherent_obstruction lists Q(T_pauli) in {2,3} as open. "
            "mm_connection proves Q(M_2)=2, and coherent_obstruction's own "
            "Lemma 2 contraction then gives Q(T_pauli)<=Q(M_2)=2; the box gives "
            ">=2. geometry_compression and both q2 lanes independently prove "
            "Q(T_pauli)=2. Consistent; open item resolved in the integrated wave."
        ),
    },
    {
        "id": "D3",
        "target": "R18Q2A-12 (D1, D4)",
        "kind": "reconciliation",
        "detail": (
            "q2_adv recorded the sibling q2_proof text as uncommitted and a "
            "search summary claiming subrank 3 for M_2. Both are now resolved: "
            "q2_proof is committed and agrees on Q(T_pauli)=2; mm_connection "
            "proves Q(M_2)=2 (and KMZ only gives Q_bar(M_2)=3 and Q<=3)."
        ),
    },
    {
        "id": "D4",
        "target": "R18MM-01 vs R18COMP-01/R18COMP-17",
        "kind": "convention difference",
        "detail": (
            "M_2 uses third-party label 2k+i in mm_connection but 2i+k in "
            "geometry_compression (strassen_m2_tensor). The map E_ik <-> E_ki "
            "is an invertible local transpose/permutation on party 2, so the "
            "tensors are GL^3-equivalent; ranks, profiles and subrank agree. "
            "This audit used each lane's own convention for its checks."
        ),
    },
    {
        "id": "D5",
        "target": "R18MM-06",
        "kind": "freshness note",
        "detail": (
            "omega < 2.371552 (VVWXZ24) confirmed; a newer 2025 SODA result "
            "reports omega < 2.371339, superseding the numerical upper bound. "
            "The bracket 2 <= omega < 3 and 2^omega < 8 is unaffected."
        ),
    },
    {
        "id": "D6",
        "target": "R18COMP-17",
        "kind": "external-source dependency",
        "detail": (
            "Q~(MM_m)=m^2 is cited to Wigderson-Zuiddam Theorem 4.22 (verified "
            "by search at page 60 of the author PDF; Bulletin AMS DOI "
            "10.1090/bull/1880), quoting Strassen 1987 DOI "
            "10.1515/crll.1987.375-376.406; the original Strassen paper was "
            "not directly fetched in this audit."
        ),
    },
    {
        "id": "D7",
        "target": "R18COMP-14",
        "kind": "field-normalisation caveat",
        "detail": (
            "The 25-row invariant tally reproduces exactly only when the "
            "evaluation-matroid parallel classes are normalised projectively "
            "over F_3; rational proportionality gives a different count. "
            "The target lane's gf_normalize_line does this correctly."
        ),
    },
    {
        "id": "D8",
        "target": "R18ALSEP-11, R18HET-08/15",
        "kind": "unrefereed premiss",
        "detail": (
            "Kleinberg arXiv:1605.08416v1 is a single unrefereed version titled "
            "'...tri-colored sum-free sets in characteristic 2' (not general "
            "p-groups). The monomial rate used by algebraic_sep and heterodox "
            "is conditional on this premiss."
        ),
    },
    {
        "id": "D9",
        "target": "R18MM-05, R18COBS-11, R18MM-16",
        "kind": "unrefereed preprints",
        "detail": (
            "VZ26 arXiv:2611.34664v1 and Alman-Li arXiv:2605.21738v2 are "
            "unrefereed 2026 preprints; claimed in target lanes as interval "
            "context or bounds only and not adjudicated here."
        ),
    },
    {
        "id": "D10",
        "target": "R18ALSEP-03",
        "kind": "scope of finite checks",
        "detail": (
            "Asymptotic rank d^2 is proved by support/flattening argument; the "
            "target's finite d=4 tensor-power support checks were not repeated "
            "here beyond the symbolic argument and d<=16 single-copy profiles."
        ),
    },
]


OPEN_RISKS = [
    "Symbolic proofs (geometry_compression rank-three compression case analysis, q2_proof Case A/B, q2_adv 72-case coset, coherent all-n geometric rank, algebraic_sep general Wedderburn, CA all-n duality) were audited by reading and by finite certificate recomputation, not formalized in a proof assistant.",
    "External theorems are relied upon and not reproved here: KMZ geometric rank/border subrank, Strassen/VC17/CVZ_GRAPH asymptotic endpoints Q~(M_2)=4 and R~(M_2)=2^omega, Alder-Strassen/Winograd/Strassen rank bounds, Landsberg border rank 7, WZ/Strassen Q~(MM_m)=m^2, CVZ quantum functionals, Kleinberg tri-colored sum-free rate (unrefereed v1), VVWXZ omega upper bound, VZ26 interval.",
    "Q(T_pauli)=2 now has four converging routes (q2_proof, q2_adv, geometry_compression, mm_connection+contraction) and exact small certificates agree, but the symbolic proofs still merit independent human mathematical review.",
    "Unrefereed 2026 preprints and search-index summaries were not adjudicated; one non-primary search summary claiming Q(M_2)=3 (and another claiming 4) is refuted by the primary KMZ statement plus the Q(M_2)=2 proof.",
    "Bounded exact computations certify finite facts only (caps: groups d<=16; GF(3) 1600 compression classes; 212 M_2(F3) subspaces; CA exhaustive spectra only n=5,7 and BFS n<=64; p=3,5,7 rank loci; n<=8 target table).",
    "Some target claims were not independently recomputed and are marked qualified: R18COMP-08 rational negative control, R18COMP-15 orthogonal-complement rank witnesses, R18HET-03 AAJT/CKW metadata, R18HET-18 all 23 Round-17 claims, R18MM-15/16 cited endpoints, R18ALSEP-03 d=4 power-support checks, R18COBS-10 Kempf-Ness polystability.",
    "No committed Wave-1 target claim was refuted by this audit; discrepancies found are provenance version-numbering (KMZ vertex), cross-lane open-item resolution (Q(T_pauli)), convention differences (M_2 third-party label), and freshness notes (omega).",
]


def build_checks(reports: Dict[str, Any], verdict_counts: Dict[str, int],
                 target_hashes: Dict[str, str]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    def add(name: str, ok: bool, detail: str):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    def walk(prefix: str, d: Dict[str, Any]):
        for k, v in d.items():
            if isinstance(v, dict) and "ok" in v:
                add(prefix + "_" + k, bool(v["ok"]), "recomputed exact certificate")
            elif isinstance(v, dict):
                walk(prefix + "_" + k, v)

    walk("audit", reports)
    add("audited_target_hashes_recorded",
        len(target_hashes) >= 8 and all(len(h) == 64 for h in target_hashes.values()),
        "target files hashed as text: %d files" % len(target_hashes))
    add("verdict_ledger_nonempty",
        len(VERDICT_ENTRIES) == sum(verdict_counts.values()) and
        all(v in ("confirmed", "qualified", "refuted", "open")
            for _, _, v, _, _ in VERDICT_ENTRIES),
        "entries=%d counts=%s" % (len(VERDICT_ENTRIES), verdict_counts))
    add("no_committed_target_claim_refuted",
        verdict_counts.get("refuted", 0) == 0,
        "0 refuted committed target claims; non-primary summaries refuted as recorded")
    add("discrepancy_register_present",
        len(DISCREPANCY_REGISTER) >= 8,
        "%d discrepancies/qualifications" % len(DISCREPANCY_REGISTER))
    add("open_risks_present",
        len(OPEN_RISKS) >= 5,
        "%d residual risk statements" % len(OPEN_RISKS))
    add("primary_sources_recorded",
        len(PRIMARY_SOURCES) >= 6 and all(
            s.get("url") and s.get("theorems_used") for s in PRIMARY_SOURCES),
        "%d primary-source records" % len(PRIMARY_SOURCES))
    return checks


def build_all() -> Dict[str, Any]:
    reports = core.build_all_reports()
    verdict_counts: Dict[str, int] = {"confirmed": 0, "qualified": 0,
                                      "refuted": 0, "open": 0}
    ledger = []
    for tid, lane, verdict, evidence, note in VERDICT_ENTRIES:
        verdict_counts[verdict] += 1
        ledger.append({
            "target_id": tid,
            "lane": lane,
            "verdict": verdict,
            "evidence": evidence,
            "note": note,
        })
    target_hashes = audited_target_hashes()
    checks = build_checks(reports, verdict_counts, target_hashes)
    return {
        "audited_base_commit": "2bbe63a",
        "audited_target_sha256": target_hashes,
        "parameters": {
            "exact_arithmetic": (
                "int, fractions.Fraction (Q), GF(2) bit masks, GF(3)/GF(5)/GF(7) "
                "residues, Q(sqrt2) pairs, Q(zeta_3) pairs, exact LogF lattice "
                "a+b*log2(3); no floats, RNG, clock or sibling imports"
            ),
            "caps": core.CAPS,
        },
        "audit_reports": reports,
        "primary_sources": PRIMARY_SOURCES,
        "verdict_ledger": {
            "entries": ledger,
            "counts": verdict_counts,
            "total": len(ledger),
        },
        "discrepancy_register": DISCREPANCY_REGISTER,
        "open_risks": OPEN_RISKS,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_total": len(checks),
            "checks_passed": sum(1 for c in checks if c["ok"]),
            "checks_failed": sum(1 for c in checks if not c["ok"]),
            "all_checks_passed": all(c["ok"] for c in checks),
            "verdict_counts": verdict_counts,
            "verdict_total": len(ledger),
            "audited_lanes": TARGET_LANES,
            "target_files_hashed": len(target_hashes),
        },
    }
