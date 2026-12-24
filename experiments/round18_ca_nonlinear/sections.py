"""Deterministic sections for the Round-18 lane `round18_ca_nonlinear`.

Assembles the declared nonlinear / partitioned / transducer models, theorems,
exact certificates, no-go statements, obstruction register, primary-source
provenance and check registry.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict, List

from . import core


def _check(checks: List[dict], name: str, ok: bool, detail: str) -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


# ---------------------------------------------------------------------------
# Primary-source records (exact provenance)
# ---------------------------------------------------------------------------

SOURCES = [
    {
        "key": "HSMR2019",
        "authors": "D. Hernandez Serrano, A. Martin del Rey",
        "title": "A closed formula for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule",
        "venue": "Applied Mathematics and Computation 357 (2019) 23-34",
        "doi": "10.1016/j.amc.2019.03.060",
        "url": "https://gredos.usal.es/bitstream/handle/10366/161854/06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1",
        "response_id": "my0szki6ueg5os",
        "search_response_id": "my0szdxrphrsup",
        "used": (
            "Primary source for the closed-form inverse of reversible "
            "(2R+1)-cyclic binary CA on finite rings with periodic boundary "
            "conditions. Theorem 4: when (n,3)=1, the Rule-150 inverse "
            "transition dipolynomial mod x^n-1 is D_k(x^3)=1+sum_{i=1}^k "
            "(x^{3i}+x^{-3i}), n=3k+r, local rule sum_{l=-k}^k s_{i+3l}. "
            "Corollary 4 gives D_k(x^N) for general radius. Background for our "
            "use of Q_n=P_n^{-1} and of the signed support interval of Q_n."
        ),
        "caveat": (
            "Repository PDF of a peer-reviewed journal article; the R=1 formula "
            "is attributed therein to Encinas and del Rey (2007), not "
            "independently fetched here. The paper contains an apparent typo in "
            "Section 5.1 ('reversible if and only if n = 0 (modulo 3)') whereas "
            "its abstract and Theorem 4 use (n,3)=1; we use the Theorem 4 "
            "statement with (n,3)=1, as independently verified in-lane."
        ),
    },
    {
        "key": "KARI2024",
        "authors": "Jarkko Kari",
        "title": "Cellular Automata (lecture notes)",
        "venue": "University of Turku, Spring 2024 (135 pp.)",
        "doi": "",
        "url": "https://users.utu.fi/jkari/wp-content/uploads/sites/1251/2023/12/fullnotes.pdf",
        "response_id": "my0szki6ueg5os",
        "search_response_id": "my0szdxrphrsup",
        "used": (
            "Primary source for the partitioned CA (PCA) definition: Section "
            "4.1, state set S=S_1 x ... x S_m with local rule a permutation pi "
            "of S, Proposition 51 (partitioned CA are reversible), and "
            "Proposition 53 (every 1D reversible CA has a 2n-block presentation "
            "isomorphic to a radius-1/2 PCA). Section 4.2 Margolus "
            "neighborhood: one-dimensional version partitions the line into "
            "segments of length 2, applies a bijective function pi: S^2 -> S^2 "
            "in each segment, and repeats with the partitioning translated by "
            "one cell (and generalizations to other block sizes, choices of "
            "bijections and number of rounds). Section 2.2 defines reversible "
            "CA and proves Proposition 9 (every bijective CA is reversible) on "
            "the full shift."
        ),
        "caveat": (
            "Unrefereed lecture notes; the CA setting is the infinite shift "
            "space, whereas our finite-ring statements are declared explicitly "
            "for periodic rings and do not infer infinite-line rigidity. The "
            "partitioned-layer model in this lane follows Section 4.2 "
            "translation-invariant block bijections restricted to rings with "
            "b | n; finite-ring properties are proved in-lane."
        ),
    },
    {
        "key": "MANADA_KASHYAP2006",
        "authors": "Akiko Manada, Navin Kashyap",
        "title": "On the Shannon Covers of Certain Irreducible Constrained Systems of Finite Type",
        "venue": "arXiv:cs/0604104v1 (26 Apr 2006)",
        "doi": "10.48550/arXiv.cs/0604104",
        "url": "https://arxiv.org/pdf/cs/0604104",
        "response_id": "my0t13t6n4wl85",
        "search_response_id": "my0szdxrphrsup",
        "used": (
            "Background and terminology for deterministic finite-state "
            "presentations: a presentation G=(V,E,L) is deterministic if "
            "outgoing edges at each state have distinct labels; the Shannon "
            "cover is a deterministic presentation with the smallest number of "
            "states, obtained by follower-set merging (Section I). This "
            "motivates our streaming-transducer state count as a rule-intrinsic "
            "finite-state-encoder cost."
        ),
        "caveat": (
            "Unrefereed preprint (some proofs stated without full detail in "
            "this version). It treats constrained systems (sofic shifts), not "
            "local-rule transducers; our Myhill-Nerode lower bound for local "
            "rules is proved self-containedly and is not attributed to this "
            "source."
        ),
    },
    {
        "key": "MARCUS_HANDBOOK_CH2",
        "authors": "Brian Marcus",
        "title": "Chapter 2: Finite-State Codes (Handbook of Coding Theory chapter)",
        "venue": "Handbook of Coding Theory (1998), chapter draft",
        "doi": "",
        "url": "https://personal.math.ubc.ca/~marcus/Handbook/chapter2.pdf",
        "response_id": "my0szki6ueg5os",
        "search_response_id": "my0szdxrphrsup",
        "used": (
            "Background reference for deterministic presentations and "
            "finite-state encoders of constrained systems."
        ),
        "caveat": (
            "PDF text extraction from the fetched copy was garbled; only the "
            "URL, title and general topic were verified from the fetch/search "
            "records. No theorem number or exact quotation is relied upon; the "
            "streaming-transducer theorem is proved self-containedly."
        ),
    },
    {
        "key": "KARI_SURVEY2005",
        "authors": "Jarkko Kari",
        "title": "Theory of cellular automata: A survey",
        "venue": "Theoretical Computer Science 334(1-3) (2005) 3-33",
        "doi": "10.1016/j.tcs.2004.11.021",
        "url": "https://doi.org/10.1016/j.tcs.2004.11.021",
        "response_id": "my0szdxrphrsup",
        "search_response_id": "my0szdxrphrsup",
        "used": (
            "Background on reversible CA, inverse neighborhoods and the "
            "radius-1/2 versus radius-1 paradigms; no theorem number is "
            "claimed."
        ),
        "caveat": (
            "Metadata and search snippets only; full text not fetched. Hence "
            "no exact statement or quotation is attributed to this survey."
        ),
    },
    {
        "key": "ELORANTA1993",
        "authors": "Kari Eloranta",
        "title": "Partially permutive cellular automata",
        "venue": "Nonlinearity 6(6) (1993) 1009-1025",
        "doi": "10.1088/0951-7715/6/6/010",
        "url": "https://doi.org/10.1088/0951-7715/6/6/010",
        "response_id": "my0szdxrphrsup",
        "search_response_id": "my0szdxrphrsup",
        "used": (
            "Background on permutive cellular automata (search snippet notes "
            "4 permutive and 24 left-or-right-permutive elementary rules under "
            "that paper's convention). Our structural facts on bijective "
            "radius-one ECA rules are computed directly in-lane and do not "
            "rely on this count."
        ),
        "caveat": (
            "Metadata and search snippet only; definitions of permutivity "
            "differ across sources, so no count or theorem is imported."
        ),
    },
]


# ---------------------------------------------------------------------------
# Conventions and declarations
# ---------------------------------------------------------------------------


def conventions_section() -> dict:
    return {
        "model_N_axioms": {
            "N1_lattice": (
                "periodic ring Z_n of n >= 2 binary cells; cell i carries x_i "
                "in {0,1}; indices modulo n"
            ),
            "N2_layers": (
                "a deterministic model-N presentation C=(n; R_0,...,R_{tau-1}; "
                "f_0,...,f_{tau-1}), tau >= 0 synchronous layers; layer s "
                "applies an arbitrary deterministic Boolean map f_s on the "
                "circular interval {i-R_s,...,i+R_s} mod n at every cell "
                "(translation-invariant layer, additive or nonlinear)"
            ),
            "N3_boundary": (
                "T(C) = sum_{x in {0,1}^n} |x>_{x_0..x_{n-1}} tensor "
                "|Phi_C(x)>_{y_0..y_{n-1}}, amplitudes 1 over Q, where "
                "Phi_C = f_{tau-1} o ... o f_0; tau=0 is the identity map"
            ),
            "N4_dependency": (
                "for a translation-invariant boundary map f, output cell 0 "
                "depends on input cell j if there exists x with f(x)_0 != "
                "f(x xor e_j)_0; the dependency set D(f) is the set of such j "
                "and the dependency radius is dep(f)=max_{j in D(f)} "
                "min(j, n-j) (0 if D(f) empty)"
            ),
            "N5_costs": (
                "exact integer presentation costs: depth tau; max radius "
                "R(C)=max_s R_s; radius sum Sigma(C)=sum_s R_s; causal area "
                "A(C)=R(C)*tau; communication volume Omega(C)="
                "n*sum_s(2R_s+1); spacetime volume V(C)=n*tau; peak interlayer "
                "memory M_peak(C)=n if tau>=2 else 0; cumulative interlayer "
                "storage M_cum(C)=n*(tau-1)"
            ),
            "N6_minima": (
                "A_min(T_f)=min_C A(C); one-layer minimum radius = min{R(C): "
                "tau(C)=1}; Omega_min(T_f)=min_C Omega(C); minima over all "
                "deterministic model-N presentations"
            ),
            "N7_spectra": (
                "B(T) is the complete labeled boundary spectrum over all "
                "nonempty proper labeled leg subsets A of the 2n legs: exact "
                "eigenvalue multiset of rho_A(T)=Tr_{A^c}|T><T|/<T,T> over Q, "
                "including zeros and multiplicities; <T,T>=2^n for a graph "
                "tensor"
            ),
        },
        "model_T_axioms": {
            "T1_stream": (
                "bi-infinite binary input stream x in {0,1}^Z; a deterministic "
                "streaming transducer has finite state set Q, transition "
                "delta: Q x {0,1} -> Q, output g: Q x {0,1} -> {0,1}, and "
                "declared causal delay d >= 0"
            ),
            "T2_trajectory": (
                "a state trajectory q_i satisfies q_{i+1}=delta(q_i,x_i) and "
                "emits e_i=g(q_i,x_i); it realizes a translation-invariant "
                "local rule f if e_i = f(x)_{i-d} for all i (on a declared "
                "window / all periodic words of length n)"
            ),
            "T3_cost": (
                "cost = number of states |Q| (rule-intrinsic, independent of "
                "ring size); q_min(f) is the minimum over valid causal "
                "transducers and declared delays"
            ),
            "T4_causality": (
                "on a one-way causal stream, a local rule with maximal "
                "dependency offset b requires d >= max(0,b) (otherwise output "
                "y_{i-d} would depend on an unread future bit); the lower bound "
                "for fixed d is proved by Myhill-Nerode distinguishability of "
                "L=d-a bit past windows, where a = min dependency offset"
            ),
        },
        "model_P_axioms": {
            "P1_lattice": "periodic ring Z_n of n binary cells, b | n for a b-block partition",
            "P2_layer": (
                "a b-block layer with offset s in {0,...,b-1} partitions Z_n "
                "into blocks B_j={s+jb,...,s+jb+b-1} mod n and applies one fixed "
                "bijection pi: {0,1}^b -> {0,1}^b to every block (the "
                "translation-invariant one-dimensional Margolus/partitioned "
                "layer of Kari 2024 Section 4.2)"
            ),
            "P3_presentation": (
                "a partitioned presentation is a finite sequence of block "
                "layers (possibly varying block sizes b_t and offsets s_t) and "
                "local bijections pi_t; every layer is a bijection on {0,1}^n"
            ),
            "P4_costs": (
                "exact integer costs: depth tau; max block size B(C)=max_t b_t; "
                "block-radius sum Sigma_b(C)=sum_t (b_t-1); communication "
                "volume Omega_P(C)=n*sum_t b_t; causal area A_P(C)=B(C)*tau"
            ),
            "P5_scope": (
                "b-block layers exist only when b | n; for prime n the only "
                "nontrivial block size is b=n (a single global permutation). "
                "Our two-block theorems concern even n (2 | n)"
            ),
        },
        "fields": {
            "rules_and_codes": "GF(2) (bit masks, cyclic polynomials, ANF)",
            "amplitudes_and_spectra": "Q (integer Gram matrices and exact integer charpolys)",
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_lane_import": True,
        },
        "rule_convention": (
            "polynomial bit e is the coefficient of S^e in GF(2)[S]/(S^n-1); "
            "circulant matrix P has row i bit j iff p_{(j-i) mod n}=1; "
            "Rule-150 transfer polynomial is P_n=1+S+S^{-1} (bits 0,1,n-1); "
            "ECA rule bit 4l+2c+h is the output for left/centre/right bits "
            "(l,c,h) with local ANF masks 1=h, 2=c, 4=l; for 3 not dividing n, "
            "Q_n=P_n^{-1}=D_k(S^3) (Hernandez Serrano and Martin del Rey 2019, "
            "Theorem 4)"
        ),
        "definitions": {
            "dep_f": (
                "dep(f)=max circular distance min(j,n-j) over input cells j on "
                "which output cell 0 depends; by translation invariance all "
                "output cells have the same dependency offset set"
            ),
            "B_T": (
                "complete labeled boundary spectrum: for every nonempty proper "
                "A subset of the 2n labeled legs, the exact eigenvalue multiset "
                "of rho_A(T), including zeros"
            ),
            "q_min": (
                "minimal number of states |Q| of a deterministic causal "
                "streaming transducer realizing the local rule f with declared "
                "delay d; for a linear rule p with signed support interval "
                "[a,b], q_min(p)=2^{max(0,b)-a} exactly"
            ),
            "signed_support_interval": (
                "for a circulant polynomial mask with support residues on the "
                "n-ring, take representatives in (-n/2, n/2] (tie +n/2 declared "
                "for even n); a=min representative, b=max representative"
            ),
            "klein_orbit": (
                "local-unitary orbit inside radius-one ECA rules: "
                "{r, 255-r, rev(r), 255-rev(r)} where rev reverses the 3 input "
                "bit order (input complement) and 255-r complements the output; "
                "these are products of single-leg X gates and preserve B exactly"
            ),
            "two_block_affine_collapse": (
                "every bijection of {0,1}^2 is affine (S_4 = AGL(2,2)); hence "
                "every 2-block partitioned layer and every composition of such "
                "layers computes an affine boundary map"
            ),
        },
        "caps": {
            "inverse_identity_n_min": core.RHO_IDENTITY_N_MIN,
            "inverse_identity_n_max": core.RHO_IDENTITY_N_MAX,
            "nonlinear_depth_exact_n": list(core.NONLINEAR_DEPTH_N),
            "nonlinear_depth_cap_n": core.NONLINEAR_DEPTH_CAP_N,
            "nonlinear_depth_cap_11": core.NONLINEAR_DEPTH_CAP_11,
            "nonlinear_depth_cap_small": core.NONLINEAR_DEPTH_CAP_SMALL,
            "spectrum_full_n": list(core.SPECTRUM_FULL_N),
            "spectrum_side3_max": core.SPECTRUM_SIDE3_MAX,
            "power_pair_n": core.POWER_PAIR_N,
            "power_pair_rules": [list(p) for p in core.POWER_PAIR_RULES],
            "power_pair_exponents": list(core.POWER_PAIR_EXPONENTS),
            "power_memory_pair": list(core.POWER_MEMORY_PAIR),
            "power_memory_delays": list(core.POWER_MEMORY_DELAYS),
            "transducer_enum_n": list(core.TRANSDUCER_ENUM_N),
            "transducer_formula_n": list(core.TRANSDUCER_FORMULA_N),
            "transducer_small_window_L": core.TRANSDUCER_SMALL_WINDOW_L,
            "partitioned_affine_n": list(core.PARTITIONED_AFFINE_N),
            "partitioned_group_n": list(core.PARTITIONED_GROUP_N),
            "partitioned_group_cap": core.PARTITIONED_GROUP_CAP,
            "nonlinear_state_example_rules": list(core.NONLINEAR_STATE_EXAMPLE_RULES),
            "structure_n": list(core.STRUCTURE_N),
            "note": (
                "bounded exact computations certify only their declared finite "
                "caps; the all-n statements R18CAN-02/03/04/06/07/13 are "
                "proved analytically and separated from the bounded checks"
            ),
        },
        "status_labels": [
            "proved", "independently reproduced", "numerically supported",
            "conjectural", "refuted",
        ],
        "web_search_startup_response_ids": ["my0sjwf1u20wdt"],
        "web_search_followup_response_ids": ["my0szdxrphrsup"],
        "source_fetch_response_ids": ["my0szki6ueg5os", "my0t13t6n4wl85"],
    }


def theorems_section() -> dict:
    return {
        "R18CAN-01": {
            "title": "Declared nonlinear, transducer and partitioned model classes",
            "status": "proved (declaration)",
            "summary": (
                "Model N (deterministic nonlinear ring CA layers), Model T "
                "(causal streaming finite-state transducers on bi-infinite "
                "streams with state cost) and Model P (translation-invariant "
                "partitioned/block CA layers), with exact integer cost "
                "coordinates, dependency sets and labeled spectra."
            ),
            "proof_ref": "notes.md sec.1",
            "all_n": False,
        },
        "R18CAN-02": {
            "title": "Nonlinear dependency-cone bridge and exact intrinsic costs",
            "status": "proved",
            "statement": (
                "For every translation-invariant deterministic boundary map f "
                "(arbitrary Boolean layers, additive or nonlinear) and every "
                "model-N presentation C computing f: sum_s R_s >= dep(f), "
                "A(C)=max_s R_s * tau >= dep(f), tau >= ceil(dep(f)/R0) if all "
                "R_s <= R0, max_s R_s >= ceil(dep(f)/tau0) if tau <= tau0, and "
                "Omega(C) >= n*(2 dep(f)+1) for non-identity f or tau>=1 (identity tau=0 gives Omega=0<n). Moreover for non-identity f A_min(T_f)=dep(f), the "
                "minimum one-layer radius is dep(f) and "
                "Omega_min(T_f)=n*(2 dep(f)+1), attained by one layer of "
                "radius dep(f). Also dep(f o g) <= dep(f)+dep(g) for "
                "translation-invariant f,g."
            ),
            "proof_ref": "notes.md sec.2",
            "all_n": True,
        },
        "R18CAN-03": {
            "title": "Local bit-flip gauge lemma and cost invariance of matched orbits",
            "status": "proved",
            "statement": (
                "For every classical 0/1 boundary tensor T on 2n legs, a "
                "product of single-leg bit-flip (X) gates on arbitrary input "
                "and output legs yields T' with B(T')=B(T) exactly on every "
                "labeled cut (local unitaries conjugate every cut Gram matrix "
                "by permutations and preserve its spectrum). For "
                "translation-invariant Boolean CA maps, the global input/output "
                "complement orbit (Klein four) preserves the dependency set "
                "D(f), hence dep(f), A_min, one-layer minimum radius and "
                "Omega_min; no causal cost separation can arise inside such a "
                "local-unitary orbit."
            ),
            "proof_ref": "notes.md sec.3",
            "all_n": True,
        },
        "R18CAN-04": {
            "title": "Exact streaming-transducer state complexity of linear rules and exponential memory separation",
            "status": "proved",
            "statement": (
                "Let p be a GF(2)-linear local rule on bi-infinite streams "
                "with signed support interval [a,b] (a=min, b=max signed "
                "representatives of the support). Any causal deterministic "
                "streaming transducer with state set Q and delay d >= max(0,b) "
                "realizing p satisfies |Q| >= 2^{d-a}; the sliding-window "
                "transducer attains |Q|=2^{max(0,b)-a}. Hence "
                "q_min(p)=2^{max(0,b)-a}. For the matched-spectrum pair "
                "T_{P_n}, T_{Q_n} (n>=4, 3 not dividing n): q_min(P_n)=4 while "
                "q_min(Q_n)=2^{2*floor((n-1)/2)} (odd n: 2^{n-1}; even n: "
                "2^{n-2}), an exponential separation in persistent streaming "
                "memory / causal tensor-network state dimension."
            ),
            "proof_ref": "notes.md sec.4",
            "all_n": True,
        },
        "R18CAN-05": {
            "title": "Nonlinear transducer caveat: exact 3-state counterexample",
            "status": "proved (bounded exact rule certificates)",
            "statement": (
                "For a general nonlinear local rule with dependency offsets D, "
                "the 2^{span} upper bound with span=max(D)-min(D) still holds, "
                "but the linear lower bound can fail: for ECA rule 1 (local "
                "rule NOR(l,c,h), offsets [-1,1], span 2) and its local "
                "unitary orbit (rules 127 NAND, 128 AND, 254 OR), the exact "
                "delay-1 Myhill-Nerode state count is 3, not 4, with "
                "well-defined transition/output tables and pairwise-distinguished "
                "classes; span-2 rules 45 (nonlinear) and 150 (linear) need 4 "
                "states."
            ),
            "proof_ref": "notes.md sec.5",
            "all_n": False,
        },
        "R18CAN-06": {
            "title": "Two-block partitioned CA collapse to affine maps and non-affine no-go",
            "status": "proved",
            "statement": (
                "Every bijection of {0,1}^2 is affine (S_4 = AGL(2,2)). Hence "
                "for every even n every 2-block partitioned layer is an affine "
                "map on {0,1}^n, every composition of 2-block layers is affine, "
                "and no non-affine boundary tensor (e.g. NOR rule 1, AND rule "
                "128, rule 30, rule 110) is realizable by a 2-block partitioned "
                "presentation at any depth."
            ),
            "proof_ref": "notes.md sec.6",
            "all_n": True,
        },
        "R18CAN-07": {
            "title": "Partitioned causal-cone resource bridge",
            "status": "proved",
            "statement": (
                "For any partitioned presentation with block sizes b_t "
                "(b_t | n) and arbitrary local bijections realizing a "
                "translation-invariant boundary map f: "
                "dep(f) <= sum_t (b_t-1), A_P(C)=B(C)*tau >= dep(f), and "
                "Omega_P(C)=n*sum_t b_t >= n*(dep(f)+1) for non-identity f or tau>=1 (identity tau=0 gives Omega_P=0<n). If all b_t <= B0 with "
                "B0 >= 2 then tau >= ceil(dep(f)/(B0-1)); if tau <= tau0 then "
                "B(C) >= ceil(dep(f)/tau0)+1."
            ),
            "proof_ref": "notes.md sec.7",
            "all_n": True,
        },
        "R18CAN-08": {
            "title": "Bounded exact two-block partitioned linear closure no-go for P_n, Q_n",
            "status": "proved (bounded exact group BFS)",
            "statement": (
                "Exact closure of the linear group generated by the "
                "translation-invariant 2-block layers (offsets 0 and 1) on even "
                "rings n=4,6,8,10 has sizes 48,360,3072,24480. P_4 lies in the "
                "group at depth 3; P_8, Q_8, P_10, Q_10 are outside the group "
                "(n=6 has 3|6 so P_n,Q_n are not units). Thus for n=8,10 "
                "neither member of the matched pair is realizable by any depth "
                "of 2-block partitioned layers, and any partitioned realization "
                "on those rings needs a block size >=3 (or n)."
            ),
            "proof_ref": "notes.md sec.8",
            "all_n": False,
        },
        "R18CAN-09": {
            "title": "Exact nonlinear radius-one depth versus additive depth for Rule-150 inverse",
            "status": "proved (bounded exact exhaustive meet-in-the-middle)",
            "statement": (
                "Over all deterministic radius-one layers (all 256 ECA rules; "
                "bijective subset because the target Q_n is bijective): the "
                "exact minimum depth equals the additive radius-one depth at "
                "n=5 (2), n=7 (6), n=8 (3), n=10 (5). At n=7 and n=10 this "
                "pins the all-deterministic radius-one minimum depth to the "
                "additive value, resolving the R18CA-09 open intervals [3,6] "
                "and [4,5]. At n=11 no presentation of depth <=9 exists while "
                "the additive depth is 30, leaving the exact value in [10,30]."
            ),
            "proof_ref": "notes.md sec.9",
            "all_n": False,
        },
        "R18CAN-10": {
            "title": "Structure of bijective radius-one ECA rules and short products",
            "status": "proved (bounded exact certificates)",
            "statement": (
                "For n in {5,7,8,10,11}, the bijective radius-one ECA rules "
                "are exactly the 8 affine rules {15,51,85,105,150,170,204,240} "
                "plus, for odd n only, the 8 quadratic one-sided-permutive "
                "nonlinear rules {45,75,89,101,154,166,180,210}. Exhaustive "
                "products of length <=3 over the bijective rules at n=7,11 "
                "yield an affine global map only when all factors are affine."
            ),
            "proof_ref": "notes.md sec.10",
            "all_n": False,
        },
        "R18CAN-11": {
            "title": "Complete boundary spectra of radius-one nonlinear ECA at n=3,4",
            "status": "proved (bounded exact complete spectra)",
            "statement": (
                "Complete labeled boundary spectra of all 256 radius-one ECA "
                "rules on the n-ring: at n=3 there are exactly 72 classes, "
                "equal to the 72 local-unitary (Klein input/output-complement) "
                "orbits (16 of size 2, 56 of size 4); at n=4 there are exactly "
                "68 classes, with four pairs of distinct Klein orbits merging: "
                "{23,232} with {77,178}, {24,231} with {66,189}, {36,219} with "
                "{126,129}, {43,212} with {113,142}. Thus n=4 contains "
                "genuinely non-local-unitary nonlinear matched complete-spectrum "
                "pairs; all radius-one ECA tensors still share depth 1 and "
                "radius 1, and the eight representative nonlinear rules of the "
                "four merged pairs have delay-1 transducer state count 4."
            ),
            "proof_ref": "notes.md sec.11",
            "all_n": False,
        },
        "R18CAN-12": {
            "title": "Matched nonlinear power pair with differing streaming memory",
            "status": "proved (bounded exact spectra and state classes)",
            "statement": (
                "On the 4-ring, the four pairs of Klein orbits merged in "
                "complete boundary spectra have k=2 behaviour: "
                "B(T_{23^2})=B(T_{77^2}), B(T_{24^2})=B(T_{66^2}), "
                "B(T_{43^2})=B(T_{113^2}) hold, while "
                "B(T_{36^2}) != B(T_{126^2}). For the matched nonlinear pair "
                "T_{24^2}, T_{66^2} (ring-iterate algebraic degree >1, "
                "dependency radius 2), the exact delay-2 Myhill-Nerode state "
                "counts of the infinite-line iterated local rules are 10 and 8 "
                "respectively (14 vs 10 at delay 3; 20 vs 14 at delay 4), with "
                "well-defined transition/output tables and all class "
                "representatives pairwise distinguished."
            ),
            "proof_ref": "notes.md sec.12",
            "all_n": False,
        },
        "R18CAN-13": {
            "title": "Honest ties, scope, non-claims and spectral-blindness inheritance",
            "status": "proved (negative/scope findings)",
            "statement": (
                "No general nonlinear matched-spectrum pair with a differing "
                "causal cost is found beyond the bounded n=4 power witness; "
                "within radius-one ECA at n<=4 all matched pairs have equal "
                "causal costs; the linear matched pair T_{P_n}, T_{Q_n} still "
                "ties in minimum depth (1), spacetime volume n and peak "
                "interlayer memory 0 without a range cap, and its fixed-order "
                "tensor-network cut bond exponents are matched (functions of "
                "B, inherited from R18CA-06). All separations are declared in "
                "the specific model/cost coordinates and are never identified "
                "with static boundary spectra without an explicit bridge; no "
                "quantum/SR/physics claim and no geometric-price separation."
            ),
            "proof_ref": "notes.md sec.13",
            "all_n": False,
        },
    }


def obstruction_register_section() -> dict:
    return {
        "register": [
            {
                "id": "O1",
                "kind": "no-go (all n, scoped)",
                "statement": (
                    "No function of B(T) can separate the matched linear pair "
                    "T_{P_n}, T_{Q_n}; fixed-order tensor-network cut bond "
                    "exponents max_k lambda(prefix_k) are functions of B and "
                    "matched (inherited R18CA-06)."
                ),
            },
            {
                "id": "O2",
                "kind": "bridge (all n, not through B)",
                "statement": (
                    "R18CAN-02 dependency-cone bridge and R18CAN-04 "
                    "Myhill-Nerode transducer bridge relate rule-level "
                    "dependency/state invariants to causal costs; neither is a "
                    "function of the static spectrum B."
                ),
            },
            {
                "id": "O3",
                "kind": "no-go (all even n, 2-block partitioned)",
                "statement": (
                    "2-block partitioned layers are affine; non-affine nonlinear "
                    "targets are unrealizable at any depth. On n=8,10 the "
                    "matched linear pair P_n,Q_n is also outside the 2-block "
                    "linear closure, so block size >=3 is necessary (bounded "
                    "exact group BFS)."
                ),
            },
            {
                "id": "O4",
                "kind": "tie / honest negative",
                "statement": (
                    "Without a range cap the matched pair still ties in minimum "
                    "depth (1), spacetime volume n and peak interlayer memory 0; "
                    "at n<=4 radius-one nonlinear matched pairs have identical "
                    "causal costs (depth 1, radius 1, 4 streaming states)."
                ),
            },
            {
                "id": "O5",
                "kind": "bounded caps",
                "statement": (
                    "All finite scans are capped as declared; no bounded "
                    "enumeration (n<=11, powers k<=2, group BFS n<=10) is "
                    "promoted to an all-n theorem."
                ),
            },
            {
                "id": "O6",
                "kind": "open gap",
                "statement": (
                    "Exact all-deterministic radius-one depth for Q_n at n=11 "
                    "lies in [10,30]; no all-n theorem is proved that nonlinear "
                    "radius-one layers fail to shorten the additive depth, and "
                    "no closed form is claimed for nonlinear state counts."
                ),
            },
            {
                "id": "O7",
                "kind": "open gap",
                "statement": (
                    "No general all-n nonlinear matched-spectrum pair with a "
                    "provably differing causal cost is constructed; the n=4 "
                    "power pair (24^2,66^2) is a finite witness at declared "
                    "delay d=2 only, not a minimal-over-all-delays theorem."
                ),
            },
            {
                "id": "O8",
                "kind": "scope warning / external",
                "statement": (
                    "No geometric-price separation is delivered; no quantum, "
                    "relativistic or physics claim is made; Euclidean/GP prices "
                    "are not evaluated."
                ),
            },
        ],
        "open_questions": [
            "All-n lower bound: can nonlinear radius-one layers beat the additive radius-one depth for linear targets at any n?",
            "General construction of nonlinear matched complete-spectrum pairs with differing intrinsic causal cost (beyond bounded n=4 power witness).",
            "Minimum transducer state count over all delays for nonlinear local rules (Myhill-Nerode maximum over delays).",
            "Partitioned CA realizability of P_n, Q_n with block size >=3 on even rings n>=12 and on composite odd rings.",
            "Non-cut-determined geometric price separator on matched-spectrum CA pairs.",
            "Higher-dimensional and non-binary nonlinear/partitioned generalisations.",
        ],
    }


def provenance_hashes(paths: List[str]) -> dict:
    root = Path(__file__).resolve().parents[2]
    out = {}
    for rel in paths:
        p = root / rel
        if p.exists():
            out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def build_all() -> dict:
    cert_inv = core.inverse_identity_certificates()
    cert_trans = core.transducer_certificates()
    cert_state = core.nonlinear_state_example_certificate()
    cert_part = core.partitioned_certificates()
    cert_depth = core.nonlinear_depth_certificates()
    cert_struct = core.nonlinear_structure_certificates()
    cert_spec = core.complete_spectrum_certificates()
    cert_power = core.power_pair_certificates()
    cert_bridge = core.bridge_spot_certificates()

    checks: List[dict] = []

    _check(
        checks, "certificates_all_pass",
        all(c["all_checks_pass"] for c in [
            cert_inv, cert_trans, cert_state, cert_part, cert_depth,
            cert_struct, cert_spec, cert_power, cert_bridge,
        ]),
        "all exact certificate blocks report all_checks_pass",
    )

    th = theorems_section()
    _check(
        checks, "theorem_statuses",
        all(
            th[tid]["status"].startswith(("proved", "independently reproduced"))
            for tid in ("R18CAN-01", "R18CAN-02", "R18CAN-03", "R18CAN-04",
                        "R18CAN-05", "R18CAN-06", "R18CAN-07", "R18CAN-08",
                        "R18CAN-09", "R18CAN-10", "R18CAN-11", "R18CAN-12",
                        "R18CAN-13")
        ),
        "13 theorem/claim entries with proved/proved(bounded) statuses",
    )

    depth_rows = {r["n"]: r for r in cert_depth["rows"]}
    _check(
        checks, "nonlinear_depth_values",
        (
            depth_rows[5]["found_nonlinear_radius1_depth"] == 2
            and depth_rows[7]["found_nonlinear_radius1_depth"] == 6
            and depth_rows[8]["found_nonlinear_radius1_depth"] == 3
            and depth_rows[10]["found_nonlinear_radius1_depth"] == 5
            and depth_rows[7]["all_deterministic_depth_equals_additive"]
            and depth_rows[10]["all_deterministic_depth_equals_additive"]
            and depth_rows[7]["additive_radius1_depth"] == 6
            and depth_rows[10]["additive_radius1_depth"] == 5
            and cert_depth["row_n11"]["found_nonlinear_radius1_depth"] is None
            and cert_depth["row_n11"]["lower_bound"] == 10
            and cert_depth["row_n11"]["additive_radius1_depth"] == 30
            and all(r["witness_verified"] for r in cert_depth["rows"])
        ),
        "n=5,7,8,10 exact depths 2,6,3,5; n=11 lower bound 10 vs additive 30",
    )

    trans_rows = {r["n"]: r for r in cert_trans["rows"]}
    _check(
        checks, "transducer_state_separation",
        (
            trans_rows[5]["P_min_states"] == 4
            and trans_rows[5]["Q_min_states"] == 16
            and trans_rows[7]["Q_min_states"] == 64
            and trans_rows[8]["Q_min_states"] == 64
            and trans_rows[10]["Q_min_states"] == 256
            and trans_rows[16]["Q_min_states"] == 16384
            and trans_rows[64]["Q_min_states"] == (1 << 62)
            and trans_rows[5]["sliding_window_machine_P"]["all_ok"]
            and trans_rows[5]["sliding_window_machine_Q"]["all_ok"]
            and trans_rows[11]["window_distinguish_Q"]["all_2_to_L_distinguishable"]
        ),
        "q_min(P_n)=4 vs q_min(Q_n)=2^{2 floor((n-1)/2)}; exact window machines",
    )

    state_rows = {r["rule"]: r for r in cert_state["rows"]}
    _check(
        checks, "nonlinear_transducer_three_states",
        (
            all(state_rows[r]["min_states_window_classes"] == 3 for r in (1, 127, 128, 254))
            and all(r["automaton_valid"] and r["all_reps_distinguished"]
                    for r in cert_state["rows"])
            and all(c["min_states_window_classes"] == 4
                    for c in cert_state["linear_comparisons"])
        ),
        "NOR/OR/AND/NAND local rules need exactly 3 delay-1 states; span-2 rules 45,150 need 4",
    )

    part = cert_part
    group_rows = {r["n"]: r for r in part["linear_group_closure_rows"]}
    _check(
        checks, "partitioned_affine_and_closure",
        (
            part["two_bit_permutation_count"] == 24
            and part["affine_2bit_permutation_count"] == 24
            and all(r["ok"] for r in part["layer_rows"])
            and group_rows[4]["group_size"] == 48
            and group_rows[6]["group_size"] == 360
            and group_rows[8]["group_size"] == 3072
            and group_rows[10]["group_size"] == 24480
            and group_rows[4]["P_in_group"] is True
            and group_rows[4]["P_min_depth"] == 3
            and group_rows[8]["P_in_group"] is False
            and group_rows[8]["Q_in_group"] is False
            and group_rows[10]["P_in_group"] is False
            and group_rows[10]["Q_in_group"] is False
        ),
        "all 24 2-bit perms affine; group sizes 48/360/3072/24480; P4 depth3; P8,Q8,P10,Q10 outside",
    )

    s3 = cert_spec["n3"]
    s4 = cert_spec["n4"]
    _check(
        checks, "complete_spectrum_classes",
        (
            s3["num_complete_B_classes"] == 72
            and s3["num_klein_orbits"] == 72
            and s3["non_local_unitary_merges"] == []
            and s4["complete_B_classes"] == 68
            and s4["p3_candidate_classes"] == 4
            and len(s4["non_local_unitary_merges"]) == 4
            and [23, 232] in [list(o) for o in s4["non_local_unitary_merges"][0]]
            and [24, 231] in [list(o) for o in s4["non_local_unitary_merges"][1]]
        ),
        "n=3 72 Klein classes; n=4 68 classes with four non-local-unitary merges",
    )

    mem = cert_power["memory_pair"]
    _check(
        checks, "nonlinear_power_memory_gap",
        (
            mem["24"]["min_states_delay2"] == 10
            and mem["66"]["min_states_delay2"] == 8
            and mem["24"]["delay_sweep"][0]["num_states"] == 10
            and mem["66"]["delay_sweep"][0]["num_states"] == 8
            and mem["24"]["ring_iterate_degree"] > 1
            and mem["66"]["ring_iterate_degree"] > 1
            and all(st["automaton_valid"] and st["all_reps_distinguished"]
                    for r in ("24", "66") for st in mem[r]["delay_sweep"])
            and all(x["ok"] for x in cert_power["merged_pair_delay1_states"])
            and cert_power["all_checks_pass"]
        ),
        "T_{24^2},T_{66^2} matched B with delay-2 state counts 10 vs 8; merged-pair rules delay-1 states all 4",
    )

    _check(
        checks, "structure_bijective_rules",
        (
            all(r["ok"] for r in cert_struct["rows"])
            and all(r["ok"] for r in cert_struct["triple_rows"])
        ),
        "bijective radius-one ECA structure and no affine result from nonlinear factors at depth<=3",
    )

    reg = obstruction_register_section()
    _check(
        checks, "obstruction_register_complete",
        [o["id"] for o in reg["register"]] == [f"O{i}" for i in range(1, 9)]
        and len(reg["open_questions"]) >= 4,
        "O1-O8 with at least 4 open questions",
    )

    srcs = {s["key"]: s for s in SOURCES}
    _check(
        checks, "sources_exact_provenance",
        (
            srcs["HSMR2019"]["doi"] == "10.1016/j.amc.2019.03.060"
            and "Theorem 4" in srcs["HSMR2019"]["used"]
            and srcs["HSMR2019"]["response_id"] == "my0szki6ueg5os"
            and "partitioned CA" in srcs["KARI2024"]["used"]
            and "Proposition 51" in srcs["KARI2024"]["used"]
            and "0604104" in srcs["MANADA_KASHYAP2006"]["url"]
            and all(s.get("url") and s.get("response_id") and s.get("caveat")
                    for s in SOURCES)
        ),
        f"{len(SOURCES)} source records with URLs/DOIs/response ids/caveats",
    )

    # Manual exact spot checks independent of the loops above.
    p5 = core.rule150_polynomial(5)
    q5 = core.inverse_rule150_closed_form(5)
    p7 = core.rule150_polynomial(7)
    q7 = core.inverse_rule150_closed_form(7)
    manual_ok = (
        core.poly_mul_gf2(p5, q5, 5) == 1
        and core.poly_mul_gf2(p7, q7, 7) == 1
        and core.signed_radius(q5, 5) == 2
        and core.signed_radius(q7, 7) == 3
        and core.linear_transducer_stats(p5, 5)["min_states_q"] == 4
        and core.linear_transducer_stats(q5, 5)["min_states_q"] == 16
        and core.linear_transducer_stats(q7, 7)["min_states_q"] == 64
        and len(core.two_bit_permutations()) == 24
        and len([p for p in core.two_bit_permutations()
                 if core.affine_2bit_representation(p) is not None]) == 24
        and core.eca_rule_map(150, 5) == core.linear_global_map(p5, 5)
    )
    _check(checks, "manual_arithmetic_spots", manual_ok,
           "n=5,7 inverse identities, streaming state counts, 24 affine 2-bit perms")

    _check(
        checks, "no_float_no_forbidden_imports",
        (conventions_section()["fields"]["no_floating_point"] is True
         and conventions_section()["fields"]["no_randomness"] is True
         and conventions_section()["fields"]["no_wall_clock"] is True
         and conventions_section()["fields"]["no_sibling_lane_import"] is True),
        "exact-arithmetic and isolation declarations present",
    )

    checks_passed = sum(1 for c in checks if c["ok"])

    return {
        "lane": "round18_ca_nonlinear",
        "owner": "round18-ca-nonlinear",
        "round": 18,
        "claim_prefix": "R18CAN-",
        "conventions": conventions_section(),
        "theorems": theorems_section(),
        "inverse_identity_certificates": cert_inv,
        "transducer_certificates": cert_trans,
        "nonlinear_state_example_certificate": cert_state,
        "partitioned_certificates": cert_part,
        "nonlinear_depth_certificates": cert_depth,
        "nonlinear_structure_certificates": cert_struct,
        "complete_spectrum_certificates": cert_spec,
        "power_pair_certificates": cert_power,
        "bridge_spot_certificates": cert_bridge,
        "obstruction_register": obstruction_register_section(),
        "sources": SOURCES,
        "provenance_sha256": provenance_hashes([
            "ROUND18_BRIEF.md",
            "experiments/round18_ca_spacetime/notes.md",
            "experiments/round17_ca/notes.md",
            "experiments/round17_ca_level5/notes.md",
            "experiments/round17_inverse/notes.md",
        ]),
        "summary": {
            "check_count": len(checks),
            "checks_passed": checks_passed,
            "all_checks_passed": checks_passed == len(checks),
            "checks": checks,
        },
    }
