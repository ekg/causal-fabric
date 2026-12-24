"""Deterministic sections for the Round-18 lane `round18_ca_spacetime`.

Assembles the declared model, theorems, exact certificates, no-go statements,
obstruction register, primary-source provenance and check registry.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict, List

from . import core


def _check(checks: List[dict], name: str, ok: bool, detail: str) -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


# ---------------------------------------------------------------------------
# Primary-source records
# ---------------------------------------------------------------------------

SOURCES = [
    {
        "key": "HSMR2019",
        "authors": "D. Hernandez Serrano, A. Martin del Rey",
        "title": "A closed formula for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule",
        "venue": "Applied Mathematics and Computation 357 (2019) 23-34",
        "doi": "10.1016/j.amc.2019.03.060",
        "url": "https://gredos.usal.es/bitstream/handle/10366/161854/06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1",
        "response_id": "my0rslyprs3506",
        "used": (
            "Primary source for the closed-form inverse of reversible (2R+1)-cyclic "
            "binary CA on finite rings. Theorem 1 (inverse transition dipolynomial "
            "D_b/N(x^N)), Theorem 2, Theorem 3, Corollary 4, and Theorem 4: for "
            "Rule 150 with n=3k+r, r in {1,2} (i.e. 3 does not divide n), the "
            "inverse dipolynomial is D_k(x^3)=1+sum_{i=1}^k (x^{3i}+x^{-3i}) mod "
            "x^n-1, with local rule sum_{l=-k}^k s_{i+3l}; Table 2 lists explicit "
            "formulas n=4,5,7,8,10,11,16,17 and Example 2 gives n=10."
        ),
        "caveat": (
            "Peer-reviewed journal article; the fetched PDF is the University of "
            "Salamanca repository copy. The R=1 original formula is attributed "
            "therein to Encinas and del Rey (2007), not independently fetched here."
        ),
    },
    {
        "key": "MOW1984",
        "authors": "O. Martin, A. M. Odlyzko, S. Wolfram",
        "title": "Algebraic Properties of Cellular Automata",
        "venue": "Communications in Mathematical Physics 93(2) (1984) 219-258",
        "doi": "10.1007/BF01223745",
        "url": "https://content.wolfram.com/sw-publications/2020/07/algebraic-properties-cellular-automata.pdf",
        "response_id": "my0rwsni875jxe",
        "used": (
            "Background for additive binary CA polynomial representation in "
            "GF(2)[x]/(x^n-1), the Rule-150 update polynomial T(x)=x+1+x^{-1}, "
            "and the invertibility criterion gcd(T(x),x^n-1)=1."
        ),
        "caveat": (
            "Metadata and statements verified from search snippets (the PDF "
            "exceeds the fetch size limit); no theorem number is claimed and our "
            "explicit identity is proved self-containedly in this lane."
        ),
    },
    {
        "key": "PIROLI2020",
        "authors": "L. Piroli, J. I. Cirac",
        "title": "Quantum Cellular Automata, Tensor Networks, and Area Laws",
        "venue": "Physical Review Letters 125, 190402 (2020)",
        "doi": "10.1103/PhysRevLett.125.190402",
        "url": "https://arxiv.org/abs/2007.15371v3",
        "response_id": "my0rx0vhuiak7n",
        "used": (
            "Background context only: local cellular maps are identified with "
            "tensor-network (PEPU) realizations whose bond dimension need not "
            "depend on system size, and area-law behaviour; motivates asking "
            "whether tensor-network bond costs can separate matched spectra."
        ),
        "caveat": (
            "Quantum/unitary setting; cited as background, never as a claim about "
            "our classical deterministic binary CA or as a quantum/SR/physics result."
        ),
    },
    {
        "key": "SHIDUANVIDAL2006",
        "authors": "Y. Shi, L.-M. Duan, G. Vidal",
        "title": "Classical simulation of quantum many-body systems with a tree tensor network",
        "venue": "Physical Review A 74, 022320 (2006)",
        "doi": "10.1103/PhysRevA.74.022320",
        "url": "https://arxiv.org/abs/quant-ph/0511070",
        "response_id": "my0rs3jb7gpyy5",
        "used": (
            "Background: canonical tree tensor networks have bond dimension on an "
            "edge equal to the bipartite Schmidt rank (flattening rank), hence "
            "fixed-layout exact tree-network bond costs are spectral/cut-rank data."
        ),
        "caveat": (
            "Quantum many-body context; only the standard rank-across-a-cut fact "
            "is used, and our no-go for fixed-order tensor-network bond costs "
            "follows from the exact rank formula certified in this lane."
        ),
    },
    {
        "key": "HEDLUND1969",
        "authors": "G. A. Hedlund",
        "title": "Endomorphisms and automorphisms of the shift dynamical system",
        "venue": "Mathematical Systems Theory 3(4) (1969) 320-375",
        "doi": "10.1007/BF01691062",
        "url": "https://doi.org/10.1007/BF01691062",
        "response_id": "my0rwsni875jxe",
        "used": (
            "Background (Curtis-Hedlund-Lyndon): reversible cellular automata are "
            "shift-commuting homeomorphisms with finite-radius inverse."
        ),
        "caveat": (
            "Infinite-line symbolic-dynamics setting; our finite periodic ring "
            "Rule-150 inverse radius growing with n is a finite-ring phenomenon."
        ),
    },
    {
        "key": "WOLFRAM1984",
        "authors": "S. Wolfram",
        "title": "Universality and Complexity in Cellular Automata",
        "venue": "Physica D 10(1-2) (1984) 1-35",
        "doi": "10.1016/0167-2789(84)90245-8",
        "url": "https://www.sciencedirect.com/science/article/pii/0167278984902458",
        "response_id": "my0rrwuu8istqy",
        "used": "Background for elementary cellular automaton numbering (Rule 150).",
        "caveat": "Context only; no theorem of this paper is used as a premise.",
    },
    {
        "key": "WOLFRAM_NKS_INVERSE",
        "authors": "S. Wolfram",
        "title": "Inverse [cellular automaton] rules (A New Kind of Science online note)",
        "venue": "wolframscience.com online note 9.2",
        "doi": None,
        "url": "https://wolframscience.com/nks/notes-9-2--inverse-cellular-automaton-rules/",
        "response_id": "my0rsi9tvygysn",
        "used": (
            "Background: inverses of reversible CA can require larger neighbourhoods; "
            "for k=2, r=1 the reversible rules on the infinite line have neighbourhood "
            "size s=1, illustrating that our growing ring inverse radius is a "
            "periodic-ring effect (Rule 150 is not reversible on the infinite line)."
        ),
        "caveat": "Not peer-reviewed; used only as qualitative context.",
    },
]


# ---------------------------------------------------------------------------
# Conventions and declarations
# ---------------------------------------------------------------------------


def conventions_section() -> dict:
    return {
        "model_G_axioms": {
            "G1_lattice": (
                "periodic ring Z_n of n >= 2 binary cells; cell i carries x_i in "
                "{0,1}; indices modulo n"
            ),
            "G2_layers": (
                "a presentation C=(n; R_0,...,R_{tau-1}; f_0,...,f_{tau-1}), "
                "tau >= 0 synchronous layers; layer s applies a deterministic "
                "Boolean map f_s on the circular interval {i-R_s,...,i+R_s} mod n "
                "at every cell (translation-invariant layer); R_s integers "
                "0 <= R_s <= floor(n/2)"
            ),
            "G3_boundary": (
                "T(C) = sum_{x in {0,1}^n} |x>_{x_0..x_{n-1}} tensor "
                "|Phi_C(x)>_{y_0..y_{n-1}}, amplitudes 1 over Q, where "
                "Phi_C = f_{tau-1} o ... o f_0; the empty (tau=0) presentation "
                "is the identity map"
            ),
            "G4_graph_tensors": (
                "for P in M_n(F_2), the graph tensor T_P is T(C) for the function "
                "Phi(x)=Px (over GF(2)); graph code C_P={(x,Px)}; P circulant "
                "corresponds to a linear ring CA with transfer polynomial in "
                "GF(2)[S]/(S^n-1)"
            ),
            "G5_cost_coordinates": (
                "exact integers for a presentation C: depth tau; max radius "
                "R(C)=max_s R_s; radius sum Sigma(C)=sum_s R_s; causal area "
                "A(C)=R(C)*tau; communication volume Omega(C)=n*sum_s(2R_s+1) "
                "= n*(2*Sigma(C)+tau); spacetime volume V(C)=n*tau; peak "
                "interlayer memory M_peak(C)= n if tau>=2 else 0; cumulative "
                "interlayer storage M_cum(C)=n*max(tau-1,0)"
            ),
            "G6_minima": (
                "A_min(T)=min_C A(C); Omega_min(T)=min_C Omega(C); one-layer "
                "minimum radius = min{R(C): tau(C)=1}; D_R0(T)=min{tau(C): "
                "R(C)<=R0}; minima over all declared deterministic presentations "
                "(additive or nonlinear as explicitly qualified)"
            ),
            "G7_symmetry_and_labeling": (
                "boundary legs are labeled x_0..x_{n-1}, y_0..y_{n-1}; dihedral "
                "cell relabeling and simultaneous cyclic shift of x,y transport "
                "the presentation and its cost; B(T) is labeled by leg subsets "
                "and invariant under complement (pure-state symmetry)"
            ),
        },
        "fields": {
            "rules_and_codes": "GF(2) (bit masks, cyclic polynomials)",
            "amplitudes_and_spectra": "Q (rational eigenvalues, integer Gram matrices/charpolys)",
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_lane_import": True,
        },
        "rule_convention": (
            "polynomial bit e is the coefficient of S^e in GF(2)[S]/(S^n-1); "
            "S^n=1; circulant matrix P has row i bit j iff p_{(j-i) mod n}=1; "
            "Rule-150 transfer polynomial is P_n=1+S+S^{-1} (bits 0,1,n-1); "
            "3 does not divide n is necessary and sufficient for P_n invertible"
        ),
        "boundary_readout_gauge": (
            "boundary readout is the pair (input register x_0..x_{n-1}, output "
            "register y_0..y_{n-1}); cuts are all nonempty proper labeled subsets "
            "A of the 2n legs; spectra are normalized rho_A(T)="
            "Tr_{A^c}|T><T|/<T,T> over Q; <T,T>=2^n for a graph tensor; "
            "gauge is the exact labeled leg identity, no quotient by shifts"
        ),
        "definitions": {
            "lambda": (
                "for a binary linear code C <= GF(2)^E, "
                "lambda_C(A)=r_C(A)+r_C(A^c)-r_C(E), r_C(S)=dim proj_S C"
            ),
            "B_T": (
                "B(T) = family over all nonempty proper labeled leg subsets A of "
                "the eigenvalue multiset of rho_A(T), including zero eigenvalues "
                "and multiplicities, exact over Q"
            ),
            "rho": (
                "rho(p)=max_e min(e,n-e) over exponents e in the support of the "
                "circulant polynomial p (0 for the identity polynomial); equals "
                "the causal dependency radius dep(P) of the graph tensor T_P"
            ),
            "causal_dependency_radius": (
                "dep(T_P)=max circular distance between an output cell i and an "
                "input cell j with P_{ij}=1; determined by the tensor support"
            ),
        },
        "caps": {
            "rho_formula_N_min": core.RHO_FORMULA_N_MIN,
            "rho_formula_N_max": core.RHO_FORMULA_N_MAX,
            "spectrum_exhaustive_N": list(core.SPECTRUM_EXHAUSTIVE_N),
            "spectrum_sampled_N": list(core.SPECTRUM_SAMPLED_N),
            "spectrum_sample_max_small_side": core.SPECTRUM_SAMPLE_MAX_SMALL_SIDE,
            "gram_spot_N": list(core.GRAM_SPOT_N),
            "gram_spot_small_side": core.GRAM_SPOT_SMALL_SIDE,
            "gram_spot_large_side": core.GRAM_SPOT_LARGE_SIDE,
            "gram_spot_large_count_per_n": core.GRAM_SPOT_LARGE_COUNT,
            "bfs_depth_N": list(core.BFS_DEPTH_N),
            "resource_table_N": list(core.RESOURCE_TABLE_N),
            "range_caps": list(core.RANGE_CAPS),
            "note": (
                "bounded exact computations certify only the declared finite caps; "
                "the all-n statements R18CA-02/03/04/05/06/10 are proved analytically"
            ),
        },
        "status_labels": [
            "proved", "independently reproduced", "numerically supported",
            "conjectural", "refuted",
        ],
        "web_search_startup_response_ids": [
            "my0rrwuu8istqy", "my0rs0n5scrtxh",
        ],
        "web_search_followup_response_ids": [
            "my0rsfgect3x5f", "my0rwsni875jxe", "my0rww7yuicaq9",
        ],
        "source_fetch_response_ids": [
            "my0rs3droq5ixb", "my0rs3jb7gpyy5", "my0rslyprs3506",
            "my0rsi9tvygysn", "my0rx0vhuiak7n",
        ],
    }


def theorems_section() -> dict:
    return {
        "R18CA-01": {
            "title": "Declared model G for deterministic cellular-spacetime presentations",
            "status": "proved (declaration)",
            "summary": (
                "Seven named axioms G1-G7, exact integer cost coordinates (depth, "
                "max radius, radius sum, causal area, communication volume, "
                "spacetime volume, peak/cumulative memory), labeled boundary "
                "spectrum B(T), and graph tensors T_P with dependency radius rho."
            ),
        },
        "R18CA-02": {
            "title": "All-n closed form, support and causal radius of the Rule-150 inverse",
            "status": "proved",
            "statement": (
                "Let n>=4 with 3 not dividing n, n=3k+r (r in {1,2}), and "
                "P_n=1+S+S^{-1} in R_n=GF(2)[S]/(S^n-1). Then P_n is a unit, "
                "P_n^{-1}=D_k(S^3)=1+sum_{i=1}^k(S^{3i}+S^{-3i}), "
                "supp(P_n^{-1})={e in [0,n-1]: e mod 3 in {0,n mod 3}} of size "
                "2k+1, rho(P_n)=1, rho(P_n^{-1})=floor((n-1)/2), and "
                "P_n != P_n^{-1} for n>=5 (P_4=P_4^{-1})."
            ),
            "proof_ref": "notes.md sec.2",
            "all_n": True,
        },
        "R18CA-03": {
            "title": "All-n matched complete labeled boundary spectra via graph-code duality",
            "status": "proved",
            "statement": (
                "For every n>=4 with 3 not dividing n, the graph codes C_{P_n} "
                "and C_{Q_n} with Q_n=P_n^{-1} satisfy C_{P_n}^perp=C_{Q_n} and "
                "lambda_{P_n}(A)=lambda_{Q_n}(A) on every nonempty proper labeled "
                "leg subset A of the 2n boundary legs; both complete labeled "
                "spectra B(T_{P_n}) and B(T_{Q_n}) are flat with rank 2^{lambda(A)} "
                "and nonzero eigenvalue 2^{-lambda(A)} on every cut, hence are "
                "identical. The boundary tensors are distinct for n>=5."
            ),
            "proof_ref": "notes.md sec.3",
            "all_n": True,
        },
        "R18CA-04": {
            "title": "Dependency-cone resource bridge for all deterministic presentations",
            "status": "proved",
            "statement": (
                "For any circulant P (graph tensor T_P, rho(P)=dep(P)) and any "
                "deterministic layered presentation C in model G computing T_P "
                "pointwise (additive or nonlinear layers), "
                "sum_s R_s >= rho(P), max_s R_s * tau >= rho(P), "
                "tau >= ceil(rho(P)/R0) if every R_s <= R0, "
                "max_s R_s >= ceil(rho(P)/tau0) if tau <= tau0, and "
                "Omega(C)=n*sum_s(2R_s+1) >= n*(2*rho(P)+1) for P!=1 or tau>=1; for the identity P=1 the empty tau=0 presentation has Omega=0<n."
            ),
            "proof_ref": "notes.md sec.4",
            "all_n": True,
        },
        "R18CA-05": {
            "title": "Exact causal area/communication/one-layer-radius and extensive separation",
            "status": "proved",
            "statement": (
                "For every graph tensor T_P, A_min(T_P)=rho(P), the minimum "
                "one-layer radius is rho(P), and Omega_min(T_P)=n*(2rho(P)+1) for P!=1 "
                "(Omega_min(T_1)=0 via empty presentation). For the distinct matched pair "
                "(P_n,Q_n), n>=5, 3 not dividing n (n=4 has P_4=Q_4 self-inverse): "
                "A_min=1 vs floor((n-1)/2); one-layer min radius 1 vs "
                "floor((n-1)/2); D_R0(P_n)=1 vs D_R0(Q_n)>=ceil(floor((n-1)/2)/R0) "
                "for every fixed R0>=1; Omega_min=3n vs "
                "n*(2floor((n-1)/2)+1). The area ratio, range-capped depth ratio "
                "and communication volume ratio are unbounded as n grows. "
                "Without a range cap spacetime volume and peak memory tie."
            ),
            "proof_ref": "notes.md sec.5",
            "all_n": True,
        },
        "R18CA-06": {
            "title": "Scoped spectral-blindness no-go (quantitative)",
            "status": "proved",
            "statement": (
                "No function of the complete labeled boundary spectrum B(T) can "
                "separate T_{P_n} from T_{Q_n}, whose causal area, range-capped "
                "depth, minimum one-layer radius and communication volume differ. "
                "Quantitatively, any B-based lower bound valid for all T in the "
                "class is <=1 on the shared B while A_min(Q_n)=floor((n-1)/2); "
                "any B-based upper bound is >=floor((n-1)/2). All flattening "
                "entropies lambda(A), cut-determined prices sum_U a_U lambda(U) "
                "with a_U>=0, CVZ functionals on additive tensors and fixed-order "
                "exact tensor-network bond costs 2^{max prefix lambda} are "
                "functions of B and therefore matched. Scope: no claim about "
                "arbitrary invariants or non-classical models; rho is a "
                "tensor-level non-spectral bridge."
            ),
            "proof_ref": "notes.md sec.6",
            "all_n": True,
        },
        "R18CA-07": {
            "title": "Bounded exact closed-form inverse/support/radius certificates",
            "status": "proved (bounded exact cap n<=60)",
            "statement": (
                "For all 38 declared n in [4,60] with 3 not dividing n, exact "
                "GF(2) convolution verifies P_n*Q_n=1, the support equals the "
                "predicted residue set of size 2k+1, rho(P_n)=1, "
                "rho(Q_n)=floor((n-1)/2), symmetry, and distinctness for n>=5."
            ),
            "proof_ref": "data/results.json rho_formula_certificates",
        },
        "R18CA-08": {
            "title": "Exact complete-spectrum and Gram/charpoly certificates",
            "status": "independently reproduced (bounded caps)",
            "statement": (
                "Exhaustive transfer-formula comparison on all 1022 cuts at n=5 "
                "and all 16382 cuts at n=7 (0 mismatches), deterministic small-side "
                "samples for n in {8,10,11,13,14,16} (0 mismatches), and exact "
                "rational Gram/flat-identity/integer-charpoly checks on 172 "
                "declared cuts at n=5,7 (0 discrepancies)."
            ),
            "proof_ref": "data/results.json spectrum_certificates, gram_spot_checks",
        },
        "R18CA-09": {
            "title": "Exact additive radius-one depth BFS certificates and pinned all-deterministic cases",
            "status": "proved (bounded exact caps declared)",
            "statement": (
                "Exact BFS in the unit subgroup of R_n yields additive radius-one "
                "depth 1 for P_n and d(n)-1 for Q_n on the declared n list "
                "(including n=11 depth 30, n=13 depth 20, n=31 depth 30, n=32 "
                "depth 15, n=64 depth 31). Every depth is >=rho(Q_n). For "
                "n in {5,8,16,32,64} the additive depth equals rho(Q_n), pinning "
                "the all-deterministic radius-one minimum depth exactly to rho(Q_n)."
            ),
            "proof_ref": "data/results.json depth_certificates",
        },
        "R18CA-10": {
            "title": "Composition and repeated execution: subadditivity and exact linear area growth",
            "status": "proved",
            "statement": (
                "For circulant polynomials, rho(AB)<=rho(A)+rho(B). For P_n and "
                "1<=k<=floor((n-1)/2), rho(P_n^k)=k, so A_min(T_{P_n^k})=k is "
                "exactly linear under k-fold repeated execution, while the dual "
                "(P_n^k)^{-1}=Q_n^k gives matched complete labeled spectra at "
                "every k. No closed form is claimed for rho(Q_n^k) for k>1."
            ),
            "proof_ref": "notes.md sec.7",
            "all_n": True,
        },
        "R18CA-11": {
            "title": "Honest ties, nonlinear scope and non-claims",
            "status": "proved (scope/negative)",
            "statement": (
                "Without a range cap, spacetime volume n*tau and peak interlayer "
                "memory tie between the matched pair (both attained at depth 1). "
                "The lower bound rho applies to all deterministic presentations, "
                "but the exact BFS depths are exact within additive GF(2)-linear "
                "radius-one layers; nonlinear layers might in principle be shorter "
                "than additive depth while never below rho. No geometric-price "
                "separation, no asymptotic claim beyond proved identities, and no "
                "quantum/SR/physics claim is made."
            ),
            "proof_ref": "notes.md sec.8",
        },
    }


# ---------------------------------------------------------------------------
# No-go and obstruction register
# ---------------------------------------------------------------------------


def no_go_section() -> dict:
    return {
        "id": "R18CA-06",
        "status": "proved",
        "statement": (
            "Let B(T) be the complete labeled boundary spectrum. If F(T)=f(B(T)) "
            "for any function f, then F(T_{P_n})=F(T_{Q_n}) for all n>=4 with "
            "3 not dividing n, although A_min, minimum one-layer radius, "
            "range-capped depth and communication volume differ exactly."
        ),
        "quantitative_bounds_on_shared_B": {
            "any_spectral_lower_bound_on_causal_area": "<= 1 (while A_min(Q_n)=floor((n-1)/2))",
            "any_spectral_upper_bound_on_causal_area": ">= floor((n-1)/2)",
            "any_spectral_lower_bound_on_depth_at_range_cap_R0": (
                "<= 1 (while D_R0(Q_n) >= ceil(floor((n-1)/2)/R0))"
            ),
            "any_spectral_lower_bound_on_communication_volume": (
                "<= 3n (while Omega_min(Q_n)=n*(2*floor((n-1)/2)+1))"
            ),
        },
        "matched_spectral_resources": [
            "all flattening entropies H(A)=lambda(A) bits",
            "all cut-determined prices sum_U a_U lambda(U) with a_U>=0",
            "all CVZ quantum functionals on additive tensors (inherited R17REG-09)",
            "all exact fixed-order tensor-network/MPS bond exponents "
            "max_k log_2 rank_{prefix_k}=max_k lambda(prefix_k)",
            "all cut-LP lower bounds determined by flattening ranks",
        ],
        "scope_note": (
            "This is a scoped no-go for functions of the complete labeled boundary "
            "spectrum on the declared deterministic ring-CA class. It does not "
            "assert that causal costs are uncomputable, that no non-spectral "
            "invariant exists (rho is such an invariant), or anything about "
            "models outside the declared class. Static restriction obstructions "
            "are never identified with causal complexity."
        ),
        "cut_determined_price_note": (
            "A non-cut-determined geometric price separator on matched-spectrum "
            "CA pairs remains open; every separation proved here is a declared "
            "causal/resource separation."
        ),
    }


def obstruction_register_section() -> dict:
    return {
        "register": [
            {
                "id": "O1",
                "kind": "proved scoped no-go",
                "content": (
                    "No function of the complete labeled boundary spectrum B(T) "
                    "can witness the causal-area/depth/communication separation on "
                    "the all-n matched pair; sharp quantitative bounds on what a "
                    "spectral lower/upper bound can certify are given in R18CA-06."
                ),
            },
            {
                "id": "O2",
                "kind": "proved resource bridge",
                "content": (
                    "R18CA-04 gives an explicit causal-cone bridge from the "
                    "tensor-level dependency support invariant rho to exact lower "
                    "bounds on sum of radii, causal area, range-capped depth and "
                    "communication volume for ALL deterministic presentations "
                    "(additive or nonlinear). The bridge is not through B(T)."
                ),
            },
            {
                "id": "O3",
                "kind": "honest tie",
                "content": (
                    "Without a range cap, spacetime volume V_min=n*tau and peak "
                    "interlayer memory tie (both attained at depth 1, radius rho). "
                    "Only radius-parameterised or communication-volume costs "
                    "separate extensively."
                ),
            },
            {
                "id": "O4",
                "kind": "honest gap",
                "content": (
                    "The lower bound rho holds for all deterministic layers, but "
                    "the exact radius-one depth BFS is exact only within additive "
                    "GF(2)-linear layers. For n where additive depth > rho (e.g. "
                    "n=7: rho=3, additive 6; n=11: rho=5, additive 30), the "
                    "all-deterministic exact minimum lies in [rho, additive depth] "
                    "and nonlinear shorter presentations are not excluded."
                ),
            },
            {
                "id": "O5",
                "kind": "bounded caps",
                "content": (
                    "Finite computations certify declared caps only: rho formula "
                    "n<=60; exhaustive cuts n=5,7; small-side sampled cuts n<=16; "
                    "Gram spot checks 172 cuts; BFS n<=64. No bounded scan is "
                    "promoted to an unbounded statement; all-n results are proved."
                ),
            },
            {
                "id": "O6",
                "kind": "open generalisation",
                "content": (
                    "No closed form is proved for rho(Q_n^k) for k>1; no general "
                    "separation theorem for nonlinear/partitioned CA or finite-state "
                    "transducers is proved; whether non-additive matched pairs can "
                    "have smaller additive lower bounds is open."
                ),
            },
            {
                "id": "O7",
                "kind": "scope warning",
                "content": (
                    "rho is a tensor-level dependency support invariant, NOT a "
                    "spectral/entanglement obstruction. Static restriction "
                    "obstructions are never identified with causal complexity; "
                    "here the bridge is explicit causal-cone containment."
                ),
            },
            {
                "id": "O8",
                "kind": "external/conditional scope",
                "content": (
                    "Quantum tensor-network/CQA literature is background context "
                    "only; no quantum, special-relativity or physics claim is made. "
                    "Euclidean/GP geometric prices are not evaluated in this lane."
                ),
            },
        ],
        "open_questions": [
            "Does a non-cut-determined geometric price separate any matched-spectrum CA pair?",
            "Can nonlinear or partitioned layers realize T_{Q_n} at radius-one depth below the additive BFS value while respecting the proved lower bound rho(Q_n)=floor((n-1)/2)?",
            "What is rho(P_n^{-k}) for k>1, and is there an all-k closed form?",
            "Are there matched-spectrum pairs with equal tensor rank and different causal area, or with communication-volume gaps larger than the linear-in-n factor proved here?",
            "Does an analogous all-n dependency-radius inequality hold for non-abelian or higher-dimensional partitioned cellular processes?",
        ],
    }


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------


def provenance_hashes(paths: List[str]) -> dict:
    root = Path(__file__).resolve().parents[2]
    out = {}
    for rel in paths:
        p = root / rel
        if p.exists():
            out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def build_all() -> dict:
    checks: List[dict] = []

    rho_cert = core.rho_formula_certificates()
    _check(
        checks, "rho_formula_certificates",
        rho_cert["all_checks_pass"] and rho_cert["n_checked"] == 38,
        f"n_checked={rho_cert['n_checked']} failures={rho_cert['failures']}",
    )

    spec = core.spectrum_certificates()
    ex5 = next(x for x in spec["exhaustive"] if x["n"] == 5)
    ex7 = next(x for x in spec["exhaustive"] if x["n"] == 7)
    _check(
        checks, "spectrum_exhaustive_n5_n7",
        spec["total_lambda_mismatches"] == 0
        and ex5["cuts_checked"] == 1022
        and ex7["cuts_checked"] == 16382,
        f"total_cuts={spec['total_cuts_checked']} mismatches={spec['total_lambda_mismatches']}",
    )

    gram = core.gram_spot_checks()
    _check(
        checks, "gram_spot_checks",
        gram["all_checks_pass"] and gram["cuts_checked"] == 172,
        f"cuts={gram['cuts_checked']} lambda_mism={gram['lambda_mismatches']} "
        f"flat_fail={gram['flat_failures']} rank_fail={gram['rank_failures']}",
    )

    depth = core.depth_certificates()
    depth_by_n = {r["n"]: r for r in depth["rows"]}
    _check(
        checks, "depth_certificates",
        depth["all_checks_pass"]
        and depth_by_n[5]["min_depth_Q_additive_radius1"] == 2
        and depth_by_n[7]["min_depth_Q_additive_radius1"] == 6
        and depth_by_n[8]["min_depth_Q_additive_radius1"] == 3
        and depth_by_n[11]["min_depth_Q_additive_radius1"] == 30
        and depth_by_n[13]["min_depth_Q_additive_radius1"] == 20
        and depth_by_n[32]["min_depth_Q_additive_radius1"] == 15
        and depth_by_n[64]["min_depth_Q_additive_radius1"] == 31,
        f"rows={len(depth['rows'])} pinned={depth['pinned_all_deterministic_n']}",
    )

    resource = core.resource_separation_table()
    r5 = next(r for r in resource["rows"] if r["n"] == 5)
    r64 = next(r for r in resource["rows"] if r["n"] == 64)
    _check(
        checks, "resource_separation_exact_values",
        r5["rho_Q"] == 2
        and r5["causal_area_min_Q"] == 2
        and r5["communication_volume_min_P"] == 15
        and r5["communication_volume_min_Q"] == 25
        and r64["rho_Q"] == 31
        and r64["communication_volume_min_P"] == 192
        and r64["communication_volume_min_Q"] == 64 * 63
        and r5["spacetime_volume_unbounded_range_tie"] is True
        and r5["peak_interlayer_memory_unbounded_range_tie"] is True,
        f"rows={len(resource['rows'])}; n=5 vs n=64 exact values checked",
    )

    power = core.power_execution_certificates()
    _check(
        checks, "power_execution_certificates",
        power["all_checks_pass"],
        f"failures={power['failures']} rows={len(power['rows'])}",
    )

    # Manual exact arithmetic spot checks independent of the loop builders.
    p5 = core.rule150_polynomial(5)
    q5 = core.inverse_rule150_closed_form(5)
    p7 = core.rule150_polynomial(7)
    q7 = core.inverse_rule150_closed_form(7)
    manual_ok = (
        core.poly_mul_gf2(p5, q5, 5) == 1
        and core.poly_mul_gf2(p7, q7, 7) == 1
        and q5 == core.predicted_inverse_support_mask(5)
        and q7 == core.predicted_inverse_support_mask(7)
        and core.signed_radius(q5, 5) == 2
        and core.signed_radius(q7, 7) == 3
        and core.signed_radius(p5, 5) == 1
    )
    _check(checks, "manual_arithmetic_spots", manual_ok, "n=5,7 inverse identity and radii")

    _check(
        checks, "theorem_statuses",
        all(
            theorems_section()[tid]["status"].startswith(("proved", "independently reproduced"))
            for tid in ("R18CA-01", "R18CA-02", "R18CA-03", "R18CA-04",
                        "R18CA-05", "R18CA-06", "R18CA-10")
        ),
        "analytic theorems marked proved",
    )

    _check(
        checks, "obstruction_register_complete",
        [o["id"] for o in obstruction_register_section()["register"]]
        == [f"O{i}" for i in range(1, 9)]
        and len(obstruction_register_section()["open_questions"]) >= 4,
        "O1-O8 with open questions present",
    )

    _check(
        checks, "sources_exact_provenance",
        any(s["key"] == "HSMR2019" and s["doi"] == "10.1016/j.amc.2019.03.060"
            and "Theorem 4" in s["used"] for s in SOURCES)
        and any(s["key"] == "MOW1984" and s["doi"] == "10.1007/BF01223745"
                for s in SOURCES)
        and any(s["key"] == "PIROLI2020" and "2007.15371" in s["url"]
                for s in SOURCES)
        and all(s.get("response_id") for s in SOURCES),
        f"{len(SOURCES)} source records with URLs/DOIs/response ids",
    )

    checks_passed = sum(1 for c in checks if c["ok"])

    return {
        "lane": "round18_ca_spacetime",
        "owner": "round18-ca-spacetime",
        "round": 18,
        "claim_prefix": "R18CA-",
        "conventions": conventions_section(),
        "theorems": theorems_section(),
        "rho_formula_certificates": rho_cert,
        "spectrum_certificates": spec,
        "gram_spot_checks": gram,
        "depth_certificates": depth,
        "resource_separation_table": resource,
        "power_execution_certificates": power,
        "no_go": no_go_section(),
        "obstruction_register": obstruction_register_section(),
        "sources": SOURCES,
        "provenance_sha256": provenance_hashes([
            "ROUND18_BRIEF.md",
            "experiments/round17_ca/notes.md",
            "experiments/round17_inverse/notes.md",
            "experiments/round17_ca_level5/notes.md",
            "tools/build_claims.py",
        ]),
        "summary": {
            "check_count": len(checks),
            "checks_passed": checks_passed,
            "all_checks_passed": checks_passed == len(checks),
            "checks": checks,
        },
    }
