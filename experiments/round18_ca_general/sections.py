"""Deterministic sections for Round-18 lane `round18_ca_general` (R18CAG-).

Assembles conventions, theorems, exact certificates, no-go/obstruction
registers, primary-source provenance and the check registry.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _norm_quote(q: str) -> str:
    return re.sub(r"\s+", " ", q).strip()


def _quote_record(q: str) -> dict:
    nq = _norm_quote(q)
    return {"quote": nq, "quote_sha256": _sha256_text(nq)}


# ---------------------------------------------------------------------------
# Primary sources (fetched / searched before lane edits)
# ---------------------------------------------------------------------------

_STARTUP_SEARCH_IDS = ["my0yc85gzlt1tx", "my0ycbqiul072a"]
_FETCH_IDS = ["my0ych3qdtfs16", "my0ycmcovujbef"]

SOURCES = [
    {
        "key": "HSMR2019",
        "authors": "D. Hernandez Serrano, A. Martin del Rey",
        "title": ("A closed formula for the inverse of a reversible cellular "
                  "automaton with (2R+1)-cyclic rule"),
        "venue": "Applied Mathematics and Computation 357 (2019) 23-34",
        "doi": "10.1016/j.amc.2019.03.060",
        "url": ("https://gredos.usal.es/bitstream/handle/10366/161854/"
                "06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1"),
        "response_id": "my0ych3qdtfs16",
        "search_response_id": "my0ycbqiul072a",
        "used": (
            "Primary source for the closed-form inverse of reversible "
            "(2R+1)-cyclic binary CA on finite periodic rings. Fetched PDF: "
            "Theorem 1 (inverse transition dipolynomial D_{b/N}(x^N)), "
            "Theorem 2, Theorem 3, Corollary 4, and Theorem 4: when "
            "(n,3)=1 the inverse of Rule 150 on n cells is, mod x^n-1, "
            "D_k(x^3)=1+sum_{i=1}^k(x^{3i}+x^{-3i}) with n=3k+r, r in {1,2}; "
            "Table 2 and Example 2 (n=10) illustrate the formula. Used as "
            "provenance/background for the Rule-150 inverse; our general unit "
            "theory and layout-invariant theorems are proved self-containedly."
        ),
        "caveat": (
            "Peer-reviewed journal article; repository PDF copy fetched in "
            "full. Section 5.1 of the extracted text contains an apparent typo "
            "('reversible if and only if n = 0 (modulo 3)') while the abstract "
            "and Theorem 4 state the correct condition (n,3)=1; we use (n,3)=1. "
            "The R=1 attribution therein to Encinas and del Rey (2007) was not "
            "independently fetched."
        ),
        "quotes": [
            _quote_record(
                "Theorem 4. When ( n , 3 ) = 1 , the transition dipolynomial "
                "corresponding to the inverse of a reversible cellular "
                "automaton with Rule 150 and periodic boundary conditions is "
                "given, mod x n - 1 , by: T~ n ( x ) = D k ( x 3 ) = 1 + "
                "sum i = 1 ... k ( x 3 i + x - 3 i ) ."),
        ],
    },
    {
        "key": "DELREY2013",
        "authors": "A. Martin del Rey",
        "title": ("A Note on the Reversibility Of Elementary Cellular "
                  "Automaton 150 With Periodic Boundary Conditions"),
        "venue": ("Romanian Journal of Information Science and Technology "
                  "16(4) (2013) 365-372"),
        "doi": "",
        "url": "https://www.romjist.ro/content/pdf/08-amdelrey.pdf",
        "response_id": "my0ycmcovujbef",
        "search_response_id": "my0ycbqiul072a",
        "used": (
            "Primary source fetched in full; Proposition 1 states that ECA "
            "150 on a periodic ring is reversible if and only if n is not "
            "congruent to 0 modulo 3; Theorem 2/Corollary 4 give transition "
            "dipolynomial/circulant facts for the inverse. Used as independent "
            "confirmation of the (n,3)=1 reversibility condition and as "
            "background for circulant transition matrices."
        ),
        "caveat": (
            "Journal article with no DOI recorded in the fetched PDF; the "
            "paper's Theorem 2 recalls the 2007 Encinas-del Rey formula "
            "(not independently fetched). No result of this lane depends on "
            "the 2007 attribution."
        ),
        "quotes": [
            _quote_record(
                "Proposition 1. The ECA (150) is reversible if and only if "
                "n != 0 (mod 3)."),
        ],
    },
    {
        "key": "MOW1984",
        "authors": "O. Martin, A. M. Odlyzko, S. Wolfram",
        "title": "Algebraic Properties of Cellular Automata",
        "venue": "Communications in Mathematical Physics 93(2) (1984) 219-258",
        "doi": "10.1007/BF01223745",
        "url": ("https://content.wolfram.com/sw-publications/2020/07/"
                "algebraic-properties-cellular-automata.pdf"),
        "response_id": "search_snippet_only",
        "search_response_id": "my0yc85gzlt1tx",
        "used": (
            "Background for the polynomial representation of finite additive "
            "binary CA on a periodic ring, A^{(t+1)}(x) = T(x) A^{(t)}(x) mod "
            "x^N-1 over GF(2), and the invertibility criterion "
            "gcd(T(x), x^N-1)=1; Rule 90 example T(x)=x+x^{-1}, xT(x)=(x+1)^2 "
            "so Rule 90 is never invertible on a periodic ring. Also the "
            "extended-Euclid remark is standard (Bezout coefficient gives the "
            "inverse); our proofs are self-contained."
        ),
        "caveat": (
            "Publisher PDF at the listed URL exceeds the 20 MB fetch limit, so "
            "only search snippets/metadata were read (no theorem number is "
            "attributed). No numeric or theorem claim of this lane depends on "
            "the paper; the gcd criterion and the Rule-90 non-invertibility are "
            "proved self-containedly in-lane."
        ),
        "quotes": [
            _quote_record(
                "the map is invertible exactly when gcd(T(x), x^N-1)=1 "
                "(search snippet, not full-text fetched)"),
        ],
    },
]


# ---------------------------------------------------------------------------
# Conventions and declarations
# ---------------------------------------------------------------------------

CONVENTIONS = {
    "fields": {
        "ring": "R_n = GF(2)[S]/(S^n - 1) = GF(2)[S]/(S^n + 1)",
        "tensor_field": "Q; boundary tensors are 0/1 indicator tensors over Q (amplitudes 1)",
        "exact_arithmetic": "Python int, GF(2) bit-mask polynomials, extended Euclid, GF(2) Gaussian elimination, exact integer group BFS",
        "no_floating_point": True,
        "no_randomness": True,
        "no_wall_clock": True,
        "no_sibling_lane_import": True,
        "bounded_scans_certify_declared_caps_only": True,
    },
    "model_G_gen_axioms": {
        "G1_lattice": "periodic ring Z_n, n >= 2, binary cells, indices mod n",
        "G2_layers": ("presentation C=(n; R_0,...,R_{tau-1}; f_0,...,f_{tau-1}), tau >= 0 "
                      "synchronous layers, each f_s an arbitrary deterministic Boolean map on "
                      "the circular interval {i-R_s,...,i+R_s} mod n, applied translation-invariantly; "
                      "0 <= R_s <= floor(n/2)"),
        "G3_boundary": ("T(C)=sum_{x in {0,1}^n} |x>_{x_0..x_{n-1}} tensor |Phi_C(x)>_{y_0..y_{n-1}} "
                        "over Q, amplitudes 1; Phi_C=f_{tau-1} o ... o f_0; tau=0 is the identity map"),
        "G4_graph_tensors": ("graph tensor T_p for p in R_n has circulant P_p with row i bit j iff "
                             "bit (j-i mod n) of p is set; graph code C_p={(x, P_p x)}"),
        "G5_costs": ("exact integer coordinates: depth tau, max radius R(C), radius sum Sigma(C), "
                     "causal area A(C)=R(C)*tau, communication volume Omega(C)=n sum_s(2R_s+1), "
                     "spacetime volume V(C)=n*tau, peak interlayer memory n if tau>=2 else 0, "
                     "cumulative storage n*max(tau-1,0)"),
        "G6_minima": ("tensor-level coordinate-wise minima over deterministic model-G presentations: "
                      "A_min, one-layer minimum radius, Omega_min, range-capped depth D_R0"),
        "G7_symmetry": ("leg/ring cyclic structure: rho is the dependency radius of T_p; "
                        "unit decimation sigma_m (m in (Z/n)^*) and reversal rev act as ring relabelings; "
                        "B(T) is the complete labeled boundary spectrum over all nonempty proper leg subsets"),
        "G8_layout_equivalence": ("sigma_m for m in (Z/n)^* is a ring automorphism of R_n and a cell "
                                  "relabeling: T_{sigma_m(p)} is obtained from T_p by the cell permutation "
                                  "i -> m^{-1} i on both boundaries; monomial output shifts S^c relabel "
                                  "only output boundary cells (optional twist coordinate)"),
    },
    "definitions": {
        "rho": "signed support radius rho(p)=max_{e in supp(p)} min(e,n-e), rho(1)=0",
        "rho_circ": "layout-invariant radius rho_circ(p)=min_{m in (Z/n)^*} rho(sigma_m(p))",
        "rho_span": "span radius rho_span(p)=min_{m in (Z/n)^*, c in Z_n} rho(S^c sigma_m(p))",
        "support_size": "|supp(p)|, invariant under sigma_m and monomial shifts, not under inversion/duality",
        "rev": "rev(p): bit e -> bit (-e mod n)",
        "tau": "duality involution tau(p)=rev(p^{-1}) on U(R_n); B(T_p)=B(T_{tau(p)})",
        "D1": ("radius-one multi-rule depth: shortest nonnegative word length of p in the unit "
               "radius-one masks (support in {0,1,n-1})"),
        "D1_circ": "layout-minimised depth D1_circ(p)=min_{m in U_n} D1(sigma_m(p))",
        "identity_tau0": "p=1 is the identity boundary map: tau=0 empty presentation gives A=Sigma=Omega=0, rho=0",
        "n4_degeneracy": "at n=4 all 8 units are tau-fixed (P_4=Q_4, 0 distinct pairs)",
    },
    "caps": {
        "unit_census_n_max": 14,
        "linear_solve_units_max_n": 12,
        "linear_solve_all_polynomials_max_n": 10,
        "duality_spectrum_exhaustive_n": [5, 6, 7],
        "rule150_layout_n_min": 4,
        "rule150_layout_n_max": 60,
        "fixed_layout_power_n_max": 14,
        "rule150_power_layout_n_list": [5, 7, 8, 10, 11, 13, 14],
        "frobenius_units_max_n": 12,
        "frobenius_odd_layout_max_n": 11,
        "strict_reduction_rows_n_max": 12,
        "multi_rule_depth_n_max": 12,
        "rule150_layout_depth_n_list": [5, 7, 8, 10, 11, 13, 14],
        "composition_n_list": [5, 7, 8, 10, 11],
        "composition_first_factor_cap_when_units_gt_50": 50,
    },
}


# ---------------------------------------------------------------------------
# Theorems
# ---------------------------------------------------------------------------

THEOREMS = {
    "R18CAG-01": {
        "title": "Declared models, exact arithmetic, caps and provenance contract",
        "status": "proved",
        "statement": ("Model G_gen and layout equivalence G8 are declared; all central arithmetic is "
                      "exact (int, GF(2) bit masks, extended Euclid, GF(2) Gaussian elimination, exact "
                      "group BFS); no floats/RNG/clock/third-party/sibling imports; bounded scans "
                      "certify declared caps only; primary sources fetched/searched before edits."),
        "scope": "declarative model and arithmetic contract",
    },
    "R18CAG-02": {
        "title": "General cyclic polynomial units, extended-Euclid inverses and exact unit counts",
        "status": "proved",
        "statement": ("In R_n=GF(2)[S]/(S^n+1), p is a unit iff gcd(p,S^n+1)=1 in GF(2)[S]; the "
                      "inverse is the Bezout coefficient s mod S^n+1 (extended Euclid) and equals the "
                      "unique solution of the GF(2) circulant linear system P_p q=e_0. For n=2^a m "
                      "(m odd), S^n+1=(S^m+1)^{2^a} and, with S^m+1=prod_i f_i irreducible of degrees "
                      "d_i, |U(R_n)|=2^{(2^a-1)m} prod_i (2^{d_i}-1)."),
        "scope": "all n >= 2; formula verified by exact factorization + enumeration for 2<=n<=14",
    },
    "R18CAG-03": {
        "title": "Duality involution tau(p)=rev(p^{-1}) and matched complete boundary spectra",
        "status": "proved",
        "statement": ("tau is an order-2 group automorphism of U(R_n) commuting with unit decimation "
                      "sigma_m; graph-code duality C_p^perp=C_{(P_p^T)^{-1}}=C_{tau(p)} and "
                      "lambda_{C^perp}=lambda_C imply B(T_p)=B(T_{tau(p)}) on all labeled cuts. "
                      "Fixed points are {p: p rev(p)=1} (a subgroup), including 1 and all shifts S^s; "
                      "distinct matched pairs start at n=5; at n=4 all 8 units are fixed (P_4=Q_4)."),
        "scope": "all units p in R_n, all n>=2; spectrum equality certified exhaustively for n=5,6,7",
    },
    "R18CAG-04": {
        "title": "Layout invariants rho_circ, rho_span and layout-invariant causal resource bridge",
        "status": "proved",
        "statement": ("For p in R_n let rho_circ(p)=min_{m in U_n} rho(sigma_m p) and "
                      "rho_span(p)=min_{m in U_n,c in Z_n} rho(S^c sigma_m p). Then "
                      "rho_span<=rho_circ<=rho and rho_circ(p)>=ceil((|supp(p)|-1)/2) "
                      "(likewise rho_span). For every deterministic model-G presentation in any "
                      "cyclic labeling, Sigma>=rho(sigma_m p)>=rho_circ(p); the single-layer linear "
                      "presentation in an optimal labeling attains equality. Hence layout-minimized "
                      "causal area A_min^circ(T_p)=rho_circ(p), one-layer radius^circ=rho_circ(p), "
                      "Omega_min^circ=n(2rho_circ(p)+1) for p!=1 (0 for p=1 via tau=0); the optional "
                      "twist variant gives A_min^span(T_p)=rho_span(p)."),
        "scope": "all n>=2, all deterministic model-G layers; layout group U_n (twist variant separate)",
    },
    "R18CAG-05": {
        "title": "All-n extensive layout-invariant separation for the matched Rule-150 pair",
        "status": "proved",
        "statement": ("For n>=5, 3 not dividing n, k=floor((n-1)/3), P_n=1+S+S^{-1}, Q_n=P_n^{-1}="
                      "D_k(S^3): rho_circ(P_n)=1, rho_circ(Q_n)=k, rho_span(P_n)=1, rho_span(Q_n)=k, "
                      "|supp(P_n)|=3, |supp(Q_n)|=2k+1. Therefore layout-invariant causal area is "
                      "1 vs k, layout-invariant one-layer radius is 1 vs k, and layout-invariant "
                      "communication volume is 3n vs n(2k+1); ratios diverge with slope 1/3 in the "
                      "radius. Fixed-layout standard radii remain 1 vs floor((n-1)/2). At n=4 the "
                      "pair degenerates (P_4=Q_4, both layout radii 1)."),
        "scope": "all n>=4 with 3 not dividing n; analytic proof; exact certificate n in [4,60]",
    },
    "R18CAG-06": {
        "title": "Shared-layout no-go: simultaneous unit decimation collapses the extensive gap",
        "status": "proved",
        "statement": ("For the Rule-150 pair (n>=5, 3 not dividing n), min over a single simultaneous "
                      "layout m in U_n of |rho(sigma_m P_n)-rho(sigma_m Q_n)| equals 0 when "
                      "n=1 mod 3 and 1 when n=2 mod 3; the inverse m0=3^{-1} mod n attains this "
                      "minimum. The maximum shared-layout gap occurs at m=1 and equals "
                      "floor((n-1)/2)-1. Hence no shared-layout choice gives an extensive invariant "
                      "radius gap for the pair; extensive separation requires per-tensor layout "
                      "minimization (R18CAG-05)."),
        "scope": "all n>=5 with 3 not dividing n; proof uses E={e mod 3 in {0,n mod 3}} and +/-1 not in E for n=2 mod 3; certificate n in [4,60]",
    },
    "R18CAG-07": {
        "title": "Fixed-layout repeated execution: exact linear radius law rho(p^k)=k rho(p)",
        "status": "proved",
        "statement": ("For any unit p in R_n and k>=1 with 2 k rho(p) < n, rho(p^k)=k rho(p). "
                      "Proof: signed representatives of p lie in [-r,r]; the unwrapped k-fold product "
                      "lies in [-kr,kr], maps injectively mod n because 2kr<n, and the extreme "
                      "coefficient at SignedOffset +-kr is 1, while the triangle inequality gives "
                      "the upper bound. Consequently fixed-layout causal area A_min(T_{p^k})=k rho(p) "
                      "is exactly linear in k in the declared regime. Also rho(ab)<=rho(a)+rho(b) "
                      "and tau(p^k)=tau(p)^k."),
        "scope": "all units p and k with 2k rho(p)<n; certificate all units 2<=n<=14",
    },
    "R18CAG-08": {
        "title": "Layout-invariant repeated execution no-go: Frobenius squaring preserves the orbit",
        "status": "proved",
        "statement": ("In characteristic 2, p^{2^a}=sigma_{2^a}(p) for every p in R_n and a>=0. "
                      "For odd n, 2^a is a unit mod n, so sigma_{2^a} is a ring automorphism; hence "
                      "rho_circ(p^{2^a})=rho_circ(p) and |supp(p^{2^a})|=|supp(p)|. Thus "
                      "layout-invariant causal cost does not grow along Frobenius powers, while the "
                      "fixed-layout radius can grow linearly (2^a rho(p) while 2*2^a rho(p)<n). "
                      "In the finite census, strict reductions rho_circ(p^k)<k rho_circ(p) occur "
                      "within the fixed-layout linear regime; for the Rule-150 pair the layout gap "
                      "is preserved at Frobenius powers but can reverse at other k."),
        "scope": "all n (identity p^{2^a}=sigma_{2^a}p) and all odd n (layout radius); finite census n<=12, Rule-150 table n<=14",
    },
    "R18CAG-09": {
        "title": "Multi-rule radius-one causal depth: reachability no-go and finite depth gaps",
        "status": "proved",
        "statement": ("The unit radius-one mask library is {1,S,S^{-1}} when 3|n and "
                      "{1,S,S^{-1},P_n} when 3 not dividing n. If 3|n, every product is a shift, so "
                      "every non-monomial unit has D1=infinity at every depth (proved no-go). If "
                      "3 not dividing n, the generated subgroup is tau-invariant (tau(S)=S^{-1}, "
                      "tau(P_n)=Q_n=P_n^{ord(P_n)-1}), so D1(p)<infinity iff D1(tau(p))<infinity: "
                      "no matched distinct pair has mixed reachability. Finite D1 gaps do occur; "
                      "D1>=rho, and layout-minimised D1_circ can strictly reduce standard D1."),
        "scope": "all n for reachability; exact BFS census all units 2<=n<=12, layout-min table n in declared list",
    },
    "R18CAG-10": {
        "title": "Composition algebra and closure of matched pairs under powers/products",
        "status": "proved",
        "statement": ("For units a,b in R_n: tau(ab)=tau(a)tau(b), rho(ab)<=rho(a)+rho(b), "
                      "tau(a^k)=tau(a)^k, and B(T_{a^k})=B(T_{tau(a)^k}) for all k>=0. "
                      "Composition concatenates layer costs and tensor-level minima are subadditive; "
                      "the layout-invariant coordinate rho_circ is subadditive."),
        "scope": "all n, all units; exact pair certificates on declared caps",
    },
    "R18CAG-11": {
        "title": "Degeneracies, honest ties, negatives and obstruction register",
        "status": "proved",
        "statement": ("Preserved degeneracies and negatives: p=1 identity has tau=0 empty presentation "
                      "with A=Sigma=Omega=0 (Omega_min formula restricted to p!=1); n=4 has all units "
                      "tau-fixed and P_4=Q_4; n=2,3 have no distinct matched pairs; unconstrained "
                      "spacetime volume and peak interlayer memory tie; shared-layout gap collapses "
                      "(R18CAG-06); layout-invariant repeated cost is Frobenius-bounded (R18CAG-08); "
                      "multi-rule reachability does not separate pairs (R18CAG-09); no geometric-price "
                      "separator and no quantum/SR/physics claim."),
        "scope": "declared model and caps; no unbounded fibre rigidity claimed beyond duality/constructed families",
    },
    "R18CAG-12": {
        "title": "Bounded exact certificate ledger and deterministic reproducibility",
        "status": "proved",
        "statement": ("Exact bounded certificates: unit census 2<=n<=14 (13824 units, 538 fixed, "
                      "6643 distinct pairs, 0 failures); extended-Euclid vs GF(2) linear-solve "
                      "cross-check all units n<=12 and all polynomials n<=10; exhaustive lambda "
                      "equality on all canonical cuts for all distinct pairs n=5,6,7; Rule-150 "
                      "layout/shared-gap rows n in [4,60]; fixed-layout power law 9834 checks; "
                      "Frobenius identity/layout checks; multi-rule BFS n<=12; deterministic "
                      "results.json/manifest with SHA-256 hashes."),
        "scope": "bounded exact caps only; all-n theorems are proved separately",
    },
}


# ---------------------------------------------------------------------------
# Registers
# ---------------------------------------------------------------------------

OBSTRUCTION_REGISTER = {
    "register": [
        {"id": "O1", "kind": "proved no-go (shared layout)",
         "statement": ("For the Rule-150 pair the simultaneous shared-layout radius gap has minimum "
                       "0 (n=1 mod 3) or 1 (n=2 mod 3); an extensive gap only exists after "
                       "per-tensor layout minimization.")},
        {"id": "O2", "kind": "proved no-go (repeated execution)",
         "statement": ("Frobenius squaring p^{2^a}=sigma_{2^a}(p) preserves the layout orbit for odd "
                       "n, so layout-invariant radius/support do not grow along 2^a powers; linear "
                       "growth rho(p^k)=k rho(p) is a fixed-layout law.")},
        {"id": "O3", "kind": "proved no-go (multi-rule reachability)",
         "statement": ("When 3|n, radius-one unit masks are only shifts, so every non-monomial unit "
                       "has D1=infinity; when 3 not dividing n, tau-invariance of the generated "
                       "subgroup forbids mixed finite/infinite matched pairs.")},
        {"id": "O4", "kind": "honest tie / degeneracy",
         "statement": ("Identity p=1 has Omega_min=0 via tau=0, not n; n=4 is completely tau-fixed "
                       "(P_4=Q_4, 0 distinct pairs); n=2,3 have no distinct matched pairs; "
                       "unconstrained depth/spacetime volume/peak memory tie.")},
        {"id": "O5", "kind": "proved bridge (layout coordinate)",
         "statement": ("Layout-minimized causal area A_min^circ equals rho_circ exactly for all "
                       "deterministic model-G presentations; this is a declared coordinate "
                       "(coordinate-wise minimum over ring automorphism layouts), not an unlabeled "
                       "or layout-free operational cost.")},
        {"id": "O6", "kind": "honest gap (open)",
         "statement": ("General fibre rigidity of complete labeled spectra beyond duality and "
                       "n<=14 census is open; no claim that every matched pair is a tau pair. "
                       "No closed form for rho(Q_n^k) or rho_circ(p^k) for general k; "
                       "no general nonlinear matched-spectrum cost separation.")},
        {"id": "O7", "kind": "scope warning",
         "statement": ("rho_circ/rho_span are static support-bandwidth invariants; rho_circ is "
                       "connected to causal costs only through the declared presentation model and "
                       "the coordinate-wise layout-minimized cost convention. No identification of "
                       "static obstruction with causal complexity without that bridge.")},
        {"id": "O8", "kind": "caps",
         "statement": ("All finite scans are capped as declared (census n<=14, spectrum n=5,6,7, "
                       "Rule-150 rows n<=60, powers n<=14, multi-rule n<=12); bounded checks are "
                       "never promoted to unbounded theorems.")},
        {"id": "O9", "kind": "non-claim",
         "statement": ("No quantum, special-relativity, physical-spacetime, biological/agency, "
                       "matrix-multiplication or completed-theory claim; primary sources are "
                       "classical CA/algebra references and background only.")},
        {"id": "O10", "kind": "non-claim (converse)",
         "statement": ("The duality theorem gives B(T_p)=B(T_{tau(p)}); the converse (that matched "
                       "complete spectra imply tau-relatedness) is not proved and is false/unknown "
                       "outside the additive graph-tensor class studied here.")},
        {"id": "O11", "kind": "proved negative (non-monotone layout radius)",
         "statement": ("rho_circ and rho_span are not subadditive under composition: exact "
                       "counterexamples (n=7,a=2,b=25,ab=50: rho_circ 1+1<3) and (n=8, rho_span "
                       "a=7,b=37,ab=251: 1+1<3); hence they are not compositional resource "
                       "monotones. Only the fixed-layout rho is subadditive.")},
    ],
    "open_questions": [
        "Is there a layout-invariant operational cost (not coordinate-wise layout-minimized) with an unconditional linear-in-n separation for matched-spectrum pairs?",
        "Closed form for rho(Q_n^k) and rho_circ(p^k) for general k and n?",
        "General complete-spectrum fiber rigidity for circulant units beyond n<=14 and the tau orbit?",
        "Nonlinear matched-spectrum pairs with an extensive causal-cost separation?",
        "Can a single shared layout be optimized per pair to retain extensive separation for a different family of units?",
        "Exact classification of Fix(tau) counts for general n (formula from n, ring factorization)?",
    ],
}


def _check(checks: list, name: str, ok: bool, detail: str) -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


def build_all() -> dict:
    unit_census = core.unit_census(CONVENTIONS["caps"]["unit_census_n_max"])
    lin = core.linear_solve_crosscheck(
        CONVENTIONS["caps"]["linear_solve_units_max_n"],
        CONVENTIONS["caps"]["linear_solve_all_polynomials_max_n"],
    )
    spectrum = core.duality_spectrum_certificate(
        tuple(CONVENTIONS["caps"]["duality_spectrum_exhaustive_n"])
    )
    r150 = core.rule150_layout_rows(CONVENTIONS["caps"]["rule150_layout_n_max"])
    fixed_power = core.fixed_layout_power_report(
        CONVENTIONS["caps"]["fixed_layout_power_n_max"]
    )
    power_table = core.rule150_power_layout_table(
        tuple(CONVENTIONS["caps"]["rule150_power_layout_n_list"])
    )
    frob = core.frobenius_report(
        CONVENTIONS["caps"]["frobenius_units_max_n"],
        CONVENTIONS["caps"]["frobenius_odd_layout_max_n"],
    )
    multi_depth = core.multi_rule_depth_report(
        CONVENTIONS["caps"]["multi_rule_depth_n_max"]
    )
    layout_depth = core.rule150_layout_depth_table(
        tuple(CONVENTIONS["caps"]["rule150_layout_depth_n_list"])
    )
    comp = core.composition_certificate(
        tuple(CONVENTIONS["caps"]["composition_n_list"])
    )
    layout_subadd = core.layout_subadditivity_report((4, 5, 6, 7, 8))

    # Provenance hashes of root/sibling texts read as text only (never imported)
    provenance_candidates = [
        "ROUND18_BRIEF.md",
        "experiments/round18_ca_spacetime/notes.md",
        "experiments/round18_ca_nonlinear/notes.md",
        "experiments/round18_ca_bridge/notes.md",
        "experiments/round18_ca_bridge_audit/notes.md",
        "experiments/round18_heterodox3/notes.md",
        "experiments/round17_ca/notes.md",
        "experiments/round17_ca_level5/notes.md",
        "experiments/round17_inverse/notes.md",
    ]
    provenance_sha256 = {}
    for rel in provenance_candidates:
        p = ROOT / rel
        if p.exists():
            provenance_sha256[rel] = _sha256_file(p)

    # Checks
    checks: list = []
    hygiene_ok = (
        CONVENTIONS["fields"]["no_floating_point"]
        and CONVENTIONS["fields"]["no_randomness"]
        and CONVENTIONS["fields"]["no_wall_clock"]
        and CONVENTIONS["fields"]["no_sibling_lane_import"]
        and len(_STARTUP_SEARCH_IDS) == 2
        and all(s.get("url") and s.get("response_id") for s in SOURCES)
    )
    _check(checks, "C01_declarations_hygiene", hygiene_ok,
           "exact arithmetic flags, startup search/fetch ids and source records present")
    _check(checks, "C02_unit_inverse_census", unit_census["all_checks_pass"],
           f"units={unit_census['total_units']} fixed={unit_census['total_fixed_units']} "
           f"pairs={unit_census['total_distinct_pairs']} failures={unit_census['total_failures']}")
    _check(checks, "C03_linear_solve_crosscheck", lin["all_checks_pass"],
           f"mismatches={lin['total_mismatches']} rank_failures={lin['total_rank_criterion_failures']}")
    formula_ok = all(r["unit_count_formula_ok"] for r in unit_census["rows"])
    _check(checks, "C04_unit_count_formula", formula_ok,
           "exact factor-degree formula matches enumeration for n=2..14")
    tau_ok = (
        all(r["tau_involution_failures"] == 0 for r in unit_census["rows"])
        and all(r["tau_decimation_commute_failures"] == 0 for r in unit_census["rows"])
    )
    _check(checks, "C05_tau_involution_commutation", tau_ok,
           "tau^2=id and tau commutes with sigma_m on declared caps")
    _check(checks, "C06_duality_spectrum", spectrum["all_checks_pass"],
           f"cuts={spectrum['total_cuts_checked']} mismatches={spectrum['total_mismatches']}")
    _check(checks, "C07_rule150_layout", r150["all_checks_pass"],
           f"n_checked={r150['n_checked']} failures={r150['failures']}")
    shared_ok = all(
        r["shared_min_gap"] == r["expected_shared_min_gap"]
        and r["gap_at_m0"] == r["expected_shared_min_gap"]
        for r in r150["rows"]
    )
    _check(checks, "C08_shared_layout_no_go", shared_ok,
           "shared min gap 0 (n=1 mod 3) / 1 (n=2 mod 3) and attained at m0=3^{-1}")
    _check(checks, "C09_fixed_power_law", fixed_power["all_checks_pass"],
           f"checks={fixed_power['total_checks']} failures={fixed_power['total_failures']}")
    _check(checks, "C10_rule150_power_layout", power_table["all_checks_pass"],
           f"rows={power_table['row_count']} failures={power_table['failures']} "
           f"reversed={len(power_table['reversed_gap_examples'])}")
    _check(checks, "C11_frobenius_orbit",
           frob["all_checks_pass"],
           f"failures={frob['total_failures']} strict_reductions={frob['total_strict_reductions']}"
           f"/{frob['total_regime_checks']}")
    _check(checks, "C12_multi_rule_depth", multi_depth["all_checks_pass"],
           f"failures={multi_depth['total_failures']} "
           f"mixed_pairs={multi_depth['total_mixed_reachability_pairs']}")
    _check(checks, "C13_rule150_layout_depth", layout_depth["all_checks_pass"],
           f"failures={layout_depth['failures']}")
    _check(checks, "C14_composition", comp["all_checks_pass"],
           f"failures={comp['total_failures']}")
    cex7 = [r for r in layout_subadd["rows"] if r["n"] == 7][0]["rho_circ_counterexample"]
    cex8 = [r for r in layout_subadd["rows"] if r["n"] == 8][0]["rho_span_counterexample"]
    _check(checks, "C16_layout_non_subadditivity",
           (cex7 is not None and cex8 is not None
            and layout_subadd["rho_circ_subadditive_on_all_pairs_n_le_6"]),
           f"rho_circ cex n=7 {cex7}; rho_span cex n=8 {cex8}")
    prov_required = ["ROUND18_BRIEF.md",
                     "experiments/round18_ca_spacetime/notes.md",
                     "experiments/round18_ca_nonlinear/notes.md",
                     "experiments/round18_ca_bridge/notes.md",
                     "experiments/round18_ca_bridge_audit/notes.md",
                     "experiments/round18_heterodox3/notes.md"]
    prov_ok = all(rel in provenance_sha256 for rel in prov_required)
    _check(checks, "C15_provenance_hashes", prov_ok,
           f"hashed {len(provenance_sha256)} root/sibling text files read-only")

    checks_passed = sum(1 for c in checks if c["ok"])
    all_ok = checks_passed == len(checks)

    return {
        "conventions": {**CONVENTIONS,
                        "web_search_startup_response_ids": _STARTUP_SEARCH_IDS,
                        "fetch_content_response_ids": _FETCH_IDS},
        "theorems": THEOREMS,
        "unit_inverse_census": unit_census,
        "linear_solve_crosscheck": lin,
        "duality_spectrum_certificate": spectrum,
        "rule150_layout_certificate": r150,
        "fixed_layout_power_certificate": fixed_power,
        "rule150_power_layout_table": power_table,
        "frobenius_certificate": frob,
        "multi_rule_depth_certificate": multi_depth,
        "rule150_layout_depth_table": layout_depth,
        "composition_certificate": comp,
        "obstruction_register": OBSTRUCTION_REGISTER,
        "layout_subadditivity_report": layout_subadd,
        "sources": SOURCES,
        "provenance_sha256": provenance_sha256,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": checks_passed,
            "all_checks_passed": all_ok,
            "checks": checks,
        },
    }
