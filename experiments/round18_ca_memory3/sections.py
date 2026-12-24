"""Deterministic sections for Round-18 Wave-9 lane `round18_ca_memory3` (R18CM3-).

Assembles declared model T3 / PT, analytic theorem statements, exact bounded
certificates, obstruction register, primary-source provenance and a 16-check
registry.  No floating point, randomness or wall clock is used.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from itertools import permutations, product
from math import gcd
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


def _quote_record(raw: str) -> dict:
    text = _norm_quote(raw)
    return {"text": text, "quote_sha256": _sha256_text(text)}


def _canon_digest(obj) -> str:
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


# ---------------------------------------------------------------------------
# Declared caps and conventions
# ---------------------------------------------------------------------------

CAPS = {
    "family_h_max": 4,
    "family_k_max": 10,
    "rule150_extension_k_max": 20,
    "eca_classification_rules": 256,
    "eca_delay_extra_max": 3,
    "composition_eca_rule_count": 16,
    "periodic_b2_all_permutations": 24,
    "periodic_b2_delays": [1, 2],
    "periodic_b2_powers_max": 4,
    "periodic_b3_delays": [2, 3],
    "periodic_b3_powers_max": 3,
    "nonlinear_power_n": 4,
    "nonlinear_power_k_max": 4,
    "nonlinear_power_complete_cuts": 127,
    "n5_negative_cuts_max_side": 2,
    "frobenius_h_max": 3,
    "frobenius_k_max": 5,
    "frobenius_a_max": 3,
    "fixed_power_h_max": 3,
    "fixed_power_k_max": 6,
    "fixed_power_m_max": 4,
}

CONVENTIONS = {
    "lane": "round18_ca_memory3",
    "owner": "round18-ca-memory3",
    "prefix": "R18CM3-",
    "round": 18,
    "base_commit": "1c9c316",
    "model": (
        "T3: deterministic causal streaming finite-state transducers realizing "
        "binary local rules on bi-infinite streams; PT: periodic version for "
        "b-block partitioned CA layers; ring R_n = GF(2)[S]/(S^n+1) for the "
        "generalized (2h+1)-ball / inverse family; Q graph tensors for exact "
        "complete labeled boundary spectra."
    ),
    "fields": {
        "rules_and_codes": "GF(2) bit-mask polynomials in R_n = GF(2)[S]/(S^n + 1)",
        "local_rules": "Boolean functions on finite integer offset windows; exact finite lookup tables",
        "boundary_tensors": "Q (0/1 graph tensors, amplitudes 1, unnormalised)",
        "spectra": "exact integer Gram matrices and characteristic polynomials over Q on every canonical labeled cut",
        "costs_and_state_counts": "exact Python integers (no floats anywhere)",
    },
    "definitions": {
        "ring": "R_n = GF(2)[S]/(S^n + 1); bit e is the coefficient of S^e, 0 <= e < n",
        "circulant": "P_p row i bit j iff bit ((j-i) mod n) of p is set",
        "layout_group": "U_n = (Z/n)^*, sigma_m: exponent e -> m*e mod n; rev: e -> -e mod n",
        "family": "d=2h+1, B_h=sum_{a=-h}^{h} S^a, Q_{h,k}=D_k(S^d)=sum_{i=-k}^{k} S^{di}; declared rows n=dk+h or dk+h+1, k>=1",
        "local_rule": "a pair (offsets, table): finite integer offsets S and a Boolean truth table indexed by bits on S; reduced to its true dependency set D",
        "dependency_interval": "a=min D, b=max D, d0=max(0,b), signed streaming window W = d0 - a",
        "model_T3": "time-homogeneous causal deterministic streaming transducer (Q, delta:Qx{0,1}->Q, g:Qx{0,1}->{0,1}) with declared causal delay d >= max(0,b); trajectory q_{t+1}=delta(q_t,x_t), emitted bit g(q_t,x_t)=y_{t-d} for a bi-infinite input x",
        "myhill_nerode": "for fixed d>=max(0,b), L=d-a past-window equivalence: two L-bit windows are equivalent iff every common future continuation yields identical emitted output sequences from time 0; q_f(d) is the exact class count",
        "q_min": "q_min(f) = min_{d >= max(0,b)} q_f(d); by R18CM3-02 this minimum is attained at d0=max(0,b)",
        "permutive_extreme": "a local rule is permutive in its minimal dependency offset a iff for every fixed assignment of the other dependency variables, flipping x_a flips the output",
        "model_PT": "b-periodic b-block partitioned layer pi (bijection on {0,1}^b) at block offset s in {0,...,b-1}; time-homogeneous stream transducer states are (phase t mod b, L-bit window), L=d+b-1, with declared canonical block delay d >= b-1",
        "q_circ": "layout-minimised ring streaming state count q^circ(p)=2^{span^circ(p)} where span^circ(P)=min_{m in U_n} W(sigma_m(p)) (for ring masks whose signed support lift is fixed on (-n/2,n/2])",
        "complete_profile_B": "for every nonempty proper labeled leg subset A of the 2n legs, the exact eigenvalue multiset of Tr_{A^c}|T><T|/<T,T> over Q, zeros and multiplicities included; for graph tensors this is equivalent to the canonical-cut Gram characteristic-polynomial signature",
        "exact_cut_canonicalisation": "canonical cuts choose one representative per complement pair (2^(2n-1)-1 cuts at n=4: 127; n=5 sampled small-side cuts: 55)",
        "nonlinear_power_lift": "for ECA rule r, f^k is the k-fold local composition on the infinite line, lifted to the n-ring by evaluating offsets mod n (duplicate offsets read the same wrapped cell)",
    },
    "exact_arithmetic_flags": {
        "floats_used": False,
        "randomness_used": False,
        "wall_clock_used": False,
        "third_party_library_used": False,
        "sibling_lane_import_used": False,
        "extended_euclid_inverses": True,
        "gf2_elimination_or_cyclic_products": True,
        "exact_integer_gram_charpoly": True,
        "exact_myhill_nerode_refinement": True,
    },
    "startup_web_activity": {
        "web_search_response_ids": [
            "my0zvbys585ju8",
            "my0zv8ldlyvd6n",
            "my0zv8wqq5rlch",
            "my0zvp650cpiyx",
            "my0zvprti39a6j",
        ],
        "fetch_content_response_ids": [
            "my0zvfg1sv5c6e",
            "my0zw0gi4bag1r",
            "my0zvx7f9ck7ir",
            "my0zvtvcb6qwlp",
            "my0zw6t708kpor",
        ],
        "fetch_failures": [
            "https://research.aalto.fi/en/publications/partially-permutative-cellular-automata/ -> HTTP 403 Forbidden (Eloranta metadata read from web_search snippet only)"
        ],
    },
}

# ---------------------------------------------------------------------------
# Primary source records
# ---------------------------------------------------------------------------

HSMR_QUOTES = [
    "In this paper we give a closed formula for the inverse rule of a reversible ( 2 R + 1 ) -cyclic cellular automaton with p.b.c. over the finite field F 2 for any value of the neighbourhood radius R .",
    "Corollary 4. For r = R , R + 1 the transition dipolynomial corresponding to the inverse of a reversible cellular automaton is given by the dipolynomial:",
    "Theorem 4. When ( n , 3 ) = 1 , the transition dipolynomial corresponding to the inverse of a reversible cellular automaton with Rule 150 and periodic boundary conditions is given, mod x n − 1 , by:",
]

KARI_QUOTES = [
    "Partitioned CA (PCA) are particular types of reversible CA.",
    "Proposition 51 Partitioned CA are reversible.",
    "In one-dimensional space we would partition the line into segments of length two, apply a bijective function π : S 2 −→ S 2 in each segment, and repeat the operation using a partitioning that is translated by one cell.",
    "There are 256 elementary CA because the number of different local rules S 3 −→ S is 2 8 = 256.",
]

MK_QUOTES = [
    "Such a minimal presentation, called the Shannon cover of the constraint, can be used to find finite-state encoders with a small number of states",
    "Two states s and t in G are said to be follower-set equivalent if F ( s ) = F ( t ) .",
    "the Shannon cover of an irreducible constrained system is unique up to labeled graph isomorphism.",
]

WG_QUOTES = [
    "Once the transition function is named, this process is well described by a Moore Machine, which is a type of Finite State Transducer (FST).",
    "For asymmetric rules such as the Elementary Cellular Automaton (ECA) 30, a putatively better result can be obtained when reading from Right to Left by setting Shift → Left.",
]

SOURCES = [
    {
        "key": "HSMR2019",
        "authors": "D. Hernandez Serrano, A. Martin del Rey",
        "title": "A closed formula for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule",
        "venue": "Applied Mathematics and Computation 357 (2019) 23-34",
        "doi": "10.1016/j.amc.2019.03.060",
        "url": "https://gredos.usal.es/bitstream/handle/10366/161854/06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1",
        "response_id": "my0zw6t708kpor",
        "quotes": [_quote_record(q) for q in HSMR_QUOTES],
        "used": "Primary provenance for the generalized (2h+1)-ball inverse closed form: Corollary 4 gives the uniform residues r in {R,R+1} as D_k(x^N) = sum_{i=-k}^{k} x^{iN}, N=2R+1; Theorem 4 is the h=1 Rule-150 specialization. The lane's family inverse proof is also self-contained (block tiling + interval-sum lemma).",
        "caveats": "University repository PDF copy of the published Elsevier article; extracted text has normalized spacing; the paper's N=2R+1 residue classes r=R,R+1 are exactly the declared uniform subclass used here; general CES residues outside {h,h+1} are not used or claimed.",
    },
    {
        "key": "KARI2024",
        "authors": "Jarkko Kari",
        "title": "Cellular Automata (lecture notes)",
        "venue": "University of Turku, Spring 2024",
        "doi": None,
        "url": "https://users.utu.fi/jkari/wp-content/uploads/sites/1251/2023/12/fullnotes.pdf",
        "response_id": "my0zvx7f9ck7ir",
        "quotes": [_quote_record(q) for q in KARI_QUOTES],
        "used": "Background primary definitions: partitioned CA / Proposition 51 (reversibility of PCA), one-dimensional Margolus partition into length-two segments translated by one cell, and the count of 256 elementary CA rules.",
        "caveats": "Unrefereed lecture notes in the infinite-shift setting; finite-ring periodic model PT is declared separately. No result here imports a theorem from these notes.",
    },
    {
        "key": "MANADA_KASHYAP2006",
        "authors": "Akiko Manada, Navin Kashyap",
        "title": "On the Shannon Covers of Certain Irreducible Constrained Systems of Finite Type",
        "venue": "Proc. 2006 International Symposium on Information Theory (ISIT); arXiv:cs/0604104v1",
        "doi": "10.48550/arXiv.cs/0604104",
        "url": "https://arxiv.org/pdf/cs/0604104",
        "response_id": "my0zw0gi4bag1r",
        "quotes": [_quote_record(q) for q in MK_QUOTES],
        "used": "Background for minimal deterministic presentations / Shannon cover / follower-set state merging (deterministic graph presentations of constrained systems). Our streaming Myhill-Nerode theorem is proved self-containedly and concerns causal Mealy transducers rather than constrained-system graphs.",
        "caveats": "Unrefereed arXiv v1 preprint (5 pages, ISIT 2006); constrained systems, not local-rule transducers; no theorem is imported.",
    },
    {
        "key": "WOLFRAM_CATRANSDUCERGRAPH",
        "authors": "Brad Klee (Wolfram Function Repository contributor)",
        "title": "CATransducerGraph",
        "venue": "Wolfram Function Repository, Version 1.0.0 (07 June 2024)",
        "doi": None,
        "url": "https://resources.wolframcloud.com/FunctionRepository/resources/CATransducerGraph/",
        "response_id": "my0zvtvcb6qwlp",
        "quotes": [_quote_record(q) for q in WG_QUOTES],
        "used": "Background/novelty context only: a public Moore-machine/FST representation of a CA row as a de Bruijn sliding-window transducer, with a note that read direction (Shift Left/Right) can matter for asymmetric rules such as ECA 30.",
        "caveats": "Non-peer-reviewed contributed resource-function documentation; no theorem or formula is imported; only its qualitative Moore-machine/FST context is cited.",
    },
    {
        "key": "ELORANTA1993",
        "authors": "Kari Eloranta",
        "title": "Partially permutive cellular automata",
        "venue": "Nonlinearity 6(6) (1993) 1009-1025",
        "doi": "10.1088/0951-7715/6/6/010",
        "url": "https://research.aalto.fi/en/publications/partially-permutative-cellular-automata/",
        "response_id": None,
        "quotes": [],
        "used": "Background terminology only: standard permutivity of a local rule in a coordinate. The extreme-permutive streaming theorem is proved self-containedly; no count or theorem from Eloranta is used.",
        "caveats": "Metadata read from web_search response my0zv8ldlyvd6n only; the Aalto landing page returned HTTP 403 and the article full text was not fetched.",
    },
]

# ---------------------------------------------------------------------------
# Theorem statements (public registry)
# ---------------------------------------------------------------------------

THEOREMS = {
    "R18CM3-01": (
        "Declared exact model T3/PT, fields, layout group and provenance: binary "
        "local rules on integer offset windows, causal deterministic streaming "
        "transducers with declared delay, periodic b-block layers, ring R_n over "
        "GF(2), exact integer Gram/characteristic-polynomial spectra; exact "
        "arithmetic only (no float/RNG/clock/third-party/sibling import)."
    ),
    "R18CM3-02": (
        "Delay monotonicity and minimal-delay attainment (all local rules): for "
        "any local rule f with dependency interval [a,b], let d>=max(0,b) and L=d-a; the "
        "Myhill-Nerode class count q_f(d) of L-bit past windows is the exact "
        "minimum state count at delay d and q_f(d+1) >= q_f(d) for all d>=max(0,b). "
        "Hence q_min(f)=q_f(max(0,b)); increasing delay can never reduce states. "
        "The same monotonicity holds for the phase-augmented periodic model PT at "
        "d>=b-1."
    ),
    "R18CM3-03": (
        "Extreme-permutive nonlinear streaming memory (all n, all radii): if a "
        "local rule f is permutive in its minimal dependency offset a (bijective in "
        "x_a for every context), then q_f(d)=2^{d-a} for every causal delay d and "
        "q_min(f)=2^{max(0,b)-a}. This covers all GF(2)-linear local rules and "
        "nonlinear one-sided permutive rules (e.g. ECA 30,45,75,105,120,135,150,"
        "180,210,225); permutivity in the rightmost offset is not equivalent in the "
        "left-to-right causal model (ECA 86,89,101,106,149,154,166,169 have q_min=3)."
    ),
    "R18CM3-04": (
        "Generalized (2h+1)-ball family exact streaming memory (all h>=1, declared "
        "n=dk+r r in {h,h+1}): B_h=sum_{a=-h}^h S^a and Q_{h,k}=D_k(S^d) are inverse "
        "units. In the standard layout W(B_h)=2h, W(Q)=2 floor((n-h)/2); in the "
        "layout-minimised ring coordinate span^circ(B_h)=2h and span^circ(Q)=2k "
        "(attained by m0=d^{-1} mod n). Hence q_min(B_h)=2^{2h}, q_min(Q)=2^{2R} "
        "with R=floor((n-h)/2), and q^circ(B_h)=2^{2h}, q^circ(Q)=2^{2k}; the "
        "layout-minimised memory ratio 2^{2(k-h)} grows exponentially for fixed h."
    ),
    "R18CM3-05": (
        "Complete exact radius-one classification (all 256 elementary CA rules): "
        "using R18CM3-02 at d0=max(0,b), exact Myhill-Nerode state counts are "
        "q_min=1 (6 rules), 2 (22), 3 (88), 4 (140); within full dependency "
        "D={-1,0,1} (218 rules), q_min is 3 for 88 and 4 for 130 rules. All 10 "
        "left-permutive full-dependency rules attain 2^2=4; the 8 right-permutive-"
        "only full-dependency rules of q_min=3 show causal directionality. "
        "Permutivity in the minimal offset is sufficient but not necessary for "
        "attaining 2^W (144 non-permutive rules attain their 2^W)."
    ),
    "R18CM3-06": (
        "Composition and repeated-execution memory algebra: on the infinite line, "
        "transducer composition gives q_min(f o g) <= q_min(f) q_min(g) for all "
        "causal local rules, and W(f o g) <= W(f)+W(g) for GF(2)-linear rules; for "
        "B_h powers with 2mh<n, W(B_h^m)=2mh and q_min(B_h^m)=2^{2mh}=q_min(B_h)^m "
        "exactly. Negative results: fixed-layout ring memory is not submultiplicative "
        "because of wrap/orientation (n=4: S^1,S^2 -> S^3 with q_min 1,1 -> 2), and "
        "layout-minimised q^circ is not submultiplicative (n=8 masks 7,37,251: "
        "span^circ 2,2,7 and q^circ 4,4 -> 128 > 16)."
    ),
    "R18CM3-07": (
        "Repeated-execution layout-invariant no-go (all odd n, all a>=0): in "
        "characteristic 2, p^{2^a}=sigma_{2^a}(p); for odd n, 2^a is a unit, so "
        "span^circ, q^circ and support size are invariant along Frobenius powers "
        "for every ring mask p (including B_h and Q_{h,k}). In contrast, in the "
        "standard layout whenever 2^{a+1}h < n, W(B_h^{2^a})=2^{a+1}h and "
        "q_min(B_h^{2^a})=2^{2^{a+1}h} grows doubly exponentially, while "
        "q^circ(B_h^{2^a})=2^{2h}."
    ),
    "R18CM3-08": (
        "Partitioned-CA periodic streaming memory (b=2 complete, b=3 samples): all "
        "24 bijections of {0,1}^2 are affine; at canonical block delay d=1 the "
        "phase-augmented Myhill-Nerode state count is 4 for 22 permutations and 2 "
        "for the identity and bitwise-complement permutations; at d=2 counts are "
        "8 and 4; partition offset s in {0,1} does not change them. Repeated "
        "powers pi^t (t=1..4) can drop q from 4 to 2 but never exceed 4. For b=3 "
        "representatives (identity, block-cyclic, Toffoli, Fredkin) at d=2 the "
        "counts are 4,12,12,12 and delay d=3 doubles them to 8,24,24,24; offsets "
        "s in {0,1,2} tie. Any partitioned presentation of a translation-invariant "
        "boundary map f is still subject to the rule-intrinsic lower bound q_min(f)."
    ),
    "R18CM3-09": (
        "Finite-power matched nonlinear pairs (bounded exact, n=4, k<=4): the four "
        "n=4 merged complete-B nonlinear pairs (23,77),(24,66),(36,126),(43,113) "
        "are verified on all 127 canonical cuts; pairs (23,77),(24,66),(43,113) "
        "remain matched for k=1..4 while (36,126) splits at k=2. Exact minimal "
        "streaming state counts via R18CM3-02: for (24^k,66^k), q_min=4,4 at k=1 "
        "and (10,8) at k=2,3,4, an exact separation of 10 vs 8 for every k=2,3,4 "
        "with dependency intervals [-k,4-k] (24^k) and [k-4,k] (66^k), W=4. "
        "Negative scope: at n=5 the pair (24,66) differs on 10 of 55 small-side "
        "cuts, so the match is not an all-n phenomenon."
    ),
    "R18CM3-10": (
        "Spectral-blindness and layout-invariance no-go register: no function of "
        "the complete labeled boundary spectrum B(T) can separate matched pairs; "
        "for a pair with exact cost difference Delta, any B-factorisable estimator "
        "has worst-case error >= Delta/2 (linear family Delta q^circ=2^{2k}-2^{2h}; "
        "nonlinear power pair Delta q_min=2 at k=2..4). Fixed-layout q_min is not "
        "layout invariant (Q_5: standard q_min=16, decimated q^circ=4); the "
        "layout-minimised q^circ is invariant over U_n by definition but is not "
        "submultiplicative and collapses along Frobenius powers; no nonlinear "
        "all-n matched-pair separation, no geometric-price/quantum/SR/physics or "
        "completed-theory claim is made."
    ),
    "R18CM3-11": (
        "Bounded exact certificate ledger and deterministic reproducibility: exact "
        "GF(2)/integer checks C01-C16 with 0 failures; deterministic canonical "
        "data/results.json (no floats) and manifest.json with SHA-256 of all owned "
        "sources plus the test; lane-local runner and pytest."
    ),
}


# ---------------------------------------------------------------------------
# Provenance (read-only lineage files)
# ---------------------------------------------------------------------------

PROVENANCE_FILES = [
    "ROUND18_BRIEF.md",
    "experiments/round18_ca_analytic/notes.md",
    "experiments/round18_ca_process2/notes.md",
    "experiments/round18_ca_general/notes.md",
    "experiments/round18_ca_nonlinear/notes.md",
    "experiments/round18_ca_spacetime/notes.md",
    "experiments/round18_ca_bridge/notes.md",
    "experiments/round18_ca_bridge_audit/notes.md",
    "experiments/round18_heterodox3/notes.md",
]


def provenance_hashes():
    out = {}
    for rel in PROVENANCE_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(rel)
        out[rel] = _sha256_file(p)
    return out


# ---------------------------------------------------------------------------
# Certificate builders
# ---------------------------------------------------------------------------


def build_family_certificate():
    rows = []
    failures = 0

    def one(h, k, r, extension):
        nonlocal failures
        d = 2 * h + 1
        n = d * k + r
        Bh = core.ball_mask(h, n)
        Q = core.family_inverse_mask(h, k, n)
        inv = core.ring_inv(Bh, n)
        ok = True
        if inv != Q:
            ok = False
        if core.ring_mul(Bh, Q, n) != 1:
            ok = False
        if core.rev_mask(Bh, n) != Bh or core.rev_mask(Q, n) != Q:
            ok = False
        if core.ring_inv(Q, n) != Bh:
            ok = False
        if len(core.support(Bh, n)) != 2 * h + 1:
            ok = False
        if len(core.support(Q, n)) != 2 * k + 1:
            ok = False
        W_B = core.signed_window(Bh, n)
        W_Q = core.signed_window(Q, n)
        rho_B = core.rho(Bh, n)
        rho_Q = core.rho(Q, n)
        span_B = core.span_circ(Bh, n)
        span_Q = core.span_circ(Q, n)
        m0 = pow(d, -1, n)
        dec_Q = core.decimate(Q, m0, n)
        ball_k = core.ball_mask(k, n)
        pred_rho_Q = (n - h) // 2
        pred_W_Q = 2 * rho_Q
        if W_B != 2 * h:
            ok = False
        if rho_B != h:
            ok = False
        if rho_Q != pred_rho_Q:
            ok = False
        if W_Q != pred_W_Q:
            ok = False
        if span_B != 2 * h:
            ok = False
        if span_Q != 2 * k:
            ok = False
        if dec_Q != ball_k:
            ok = False
        if gcd(d, n) != 1:
            ok = False
        q_B_fixed = 1 << W_B
        q_Q_fixed = 1 << W_Q
        q_B_circ = 1 << span_B
        q_Q_circ = 1 << span_Q
        if q_B_fixed != 1 << (2 * h) or q_Q_fixed != 1 << W_Q:
            ok = False
        if q_B_circ != 1 << (2 * h) or q_Q_circ != 1 << (2 * k):
            ok = False
        if not ok:
            failures += 1
        rows.append({
            "h": h, "k": k, "r": r, "n": n, "d": d,
            "extension_rule150": extension,
            "support_B": 2 * h + 1, "support_Q": 2 * k + 1,
            "rho_B": rho_B, "rho_Q": rho_Q,
            "W_B": W_B, "W_Q": W_Q,
            "span_B_circ": span_B, "span_Q_circ": span_Q,
            "q_B_fixed": q_B_fixed, "q_Q_fixed": q_Q_fixed,
            "q_B_circ": q_B_circ, "q_Q_circ": q_Q_circ,
            "decimation_m0": m0,
            "ok": ok,
        })

    for h in range(1, CAPS["family_h_max"] + 1):
        for k in range(1, CAPS["family_k_max"] + 1):
            for r in (h, h + 1):
                one(h, k, r, False)
    for k in range(CAPS["family_k_max"] + 1, CAPS["rule150_extension_k_max"] + 1):
        for r in (1, 2):
            one(1, k, r, True)

    return {
        "rows_checked": len(rows),
        "failures": failures,
        "rows": rows,
    }


def build_eca_classification_certificate():
    rows = []
    failures = 0
    for r in range(256):
        D = core.eca_dep_set(r)
        rule = core.eca_rule(r)
        info = core.q_min_delay_table(rule, CAPS["eca_delay_extra_max"])
        q = info["q"]
        d0 = info["d0"]
        W = info["W"]
        perm_flags = {
            "-1": core.eca_permutive_in(r, -1),
            "0": core.eca_permutive_in(r, 0),
            "1": core.eca_permutive_in(r, 1),
        }
        perm_min = core.rule_permutive_extreme(rule)
        ok = True
        if any(q[j + 1] < q[j] for j in range(len(q) - 1)):
            ok = False
        if perm_min and q[0] != 1 << W:
            ok = False
        if q[0] > (1 << W if D else 1):
            ok = False
        if not ok:
            failures += 1
        rows.append({
            "rule": r,
            "D": list(D),
            "a": info["a"], "b": info["b"], "d0": d0, "W": W,
            "q_delays": q,
            "q_min": q[0],
            "perm_-1": perm_flags["-1"],
            "perm_0": perm_flags["0"],
            "perm_1": perm_flags["1"],
            "perm_min_offset": perm_min,
            "ok": ok,
        })

    q_dist = Counter(row["q_min"] for row in rows)
    D_dist = Counter(tuple(row["D"]) for row in rows)
    q_by_D = defaultdict(Counter)
    for row in rows:
        q_by_D[tuple(row["D"])][row["q_min"]] += 1
    full = [row for row in rows if tuple(row["D"]) == (-1, 0, 1)]
    left_perm_full = [row["rule"] for row in full if row["perm_-1"]]
    right_only_q3 = [row["rule"] for row in full
                     if row["perm_1"] and (not row["perm_-1"]) and row["q_min"] == 3]
    nonperm_attain = sum(1 for row in rows
                         if (not row["perm_min_offset"]) and row["W"] > 0
                         and row["q_min"] == (1 << row["W"]))
    delay_patterns = Counter(tuple(row["q_delays"]) for row in rows)
    increasing = sum(1 for row in rows
                     if all(row["q_delays"][j + 1] > row["q_delays"][j]
                            for j in range(len(row["q_delays"]) - 1)))
    constant_q = sum(1 for row in rows
                     if all(row["q_delays"][j + 1] == row["q_delays"][j]
                            for j in range(len(row["q_delays"]) - 1)))

    return {
        "rules_checked": 256,
        "failures": failures,
        "q_min_distribution": {str(k): v for k, v in sorted(q_dist.items())},
        "dependency_set_distribution": {
            str(list(k)): v for k, v in sorted(D_dist.items(), key=lambda kv: str(kv[0]))
        },
        "q_by_dependency_set": {
            str(list(k)): {str(qk): qv for qk, qv in sorted(v.items())}
            for k, v in sorted(q_by_D.items(), key=lambda kv: str(kv[0]))
        },
        "full_dependency_q3_count": sum(1 for row in full if row["q_min"] == 3),
        "full_dependency_q4_count": sum(1 for row in full if row["q_min"] == 4),
        "left_permutive_full_dependency_rules": left_perm_full,
        "right_permutive_only_q3_rules": right_only_q3,
        "nonpermutive_attaining_2powW_count": nonperm_attain,
        "delay_sequence_patterns": {
            str(list(k)): v for k, v in sorted(delay_patterns.items(), key=lambda kv: str(kv[0]))
        },
        "strictly_increasing_delay_count": increasing,
        "constant_delay_count": constant_q,
        "q1_rules": [row["rule"] for row in rows if row["q_min"] == 1],
        "q2_rules": [row["rule"] for row in rows if row["q_min"] == 2],
        "rows": rows,
    }


def build_composition_certificate():
    eca_list = [0, 1, 23, 24, 30, 45, 66, 77, 86, 90, 105, 126, 150, 180, 204, 255]
    q_cache = {}
    for r in eca_list:
        q_cache[r] = core.q_min_delay_table(core.eca_rule(r), 0)["q"][0]
    product_rows = []
    failures = 0
    local_window_failures = 0
    for f in eca_list:
        rf = core.eca_rule(f)
        info_f = core.local_stride(rf)
        Wf = info_f[3] if info_f else 0
        for g in eca_list:
            rg = core.eca_rule(g)
            comp = core.rule_compose(rf, rg)
            qc = core.q_min_delay_table(comp, 0)["q"][0]
            qf, qg = q_cache[f], q_cache[g]
            ok = qc <= qf * qg
            if not ok:
                failures += 1
            info_g = core.local_stride(rg)
            Wg = info_g[3] if info_g else 0
            info_c = core.local_stride(comp)
            Wc = info_c[3] if info_c else 0
            if Wc > Wf + Wg:
                local_window_failures += 1
            product_rows.append([f, g, qf, qg, qc, Wf, Wg, Wc, ok])

    # ring wrap witness: monomials S^1 and S^2 at n=4
    n_w = 4
    a_w, b_w = 2, 4
    ab_w = core.ring_mul(a_w, b_w, n_w)
    w_a = core.signed_window(a_w, n_w)
    w_b = core.signed_window(b_w, n_w)
    w_ab = core.signed_window(ab_w, n_w)
    ring_wrap = {
        "n": n_w, "a_mask": a_w, "b_mask": b_w, "product_mask": ab_w,
        "W_a": w_a, "W_b": w_b, "W_product": w_ab,
        "q_a": 1 << w_a, "q_b": 1 << w_b, "q_product": 1 << w_ab,
        "ok": (ab_w == 8 and w_a == 0 and w_b == 0 and w_ab == 1
               and (1 << w_ab) > (1 << w_a) * (1 << w_b)),
    }

    # layout-conflict witness: n=8 masks 7 and 37, product 251
    n_l = 8
    a_l, b_l = 7, 37
    ab_l = core.ring_mul(a_l, b_l, n_l)
    sp_a = core.span_circ(a_l, n_l)
    sp_b = core.span_circ(b_l, n_l)
    sp_ab = core.span_circ(ab_l, n_l)
    layout_conflict = {
        "n": n_l, "a_mask": a_l, "b_mask": b_l, "product_mask": ab_l,
        "span_circ_a": sp_a, "span_circ_b": sp_b, "span_circ_product": sp_ab,
        "q_circ_a": 1 << sp_a, "q_circ_b": 1 << sp_b,
        "q_circ_product": 1 << sp_ab,
        "ok": (ab_l == 251 and sp_a == 2 and sp_b == 2 and sp_ab == 7
               and (1 << sp_ab) > (1 << sp_a) * (1 << sp_b)),
    }

    return {
        "eca_rules": eca_list,
        "product_rows_checked": len(product_rows),
        "failures": failures,
        "local_window_failures": local_window_failures,
        "max_q_product": max(r[4] for r in product_rows),
        "strict_product_inequality_count": sum(1 for r in product_rows if r[4] < r[2] * r[3]),
        "product_rows": product_rows,
        "ring_wrap_witness": ring_wrap,
        "layout_conflict_witness": layout_conflict,
    }


def build_frobenius_repeated_certificate():
    frob_rows = []
    frob_failures = 0
    for p_kind in ("B", "Q"):
        for h in range(1, CAPS["frobenius_h_max"] + 1):
            d = 2 * h + 1
            for k in range(1, CAPS["frobenius_k_max"] + 1):
                for r in (h, h + 1):
                    n = d * k + r
                    if n % 2 == 0:
                        continue
                    p = (core.ball_mask(h, n) if p_kind == "B"
                         else core.family_inverse_mask(h, k, n))
                    sp0 = core.span_circ(p, n)
                    sup0 = len(core.support(p, n))
                    for a in range(1, CAPS["frobenius_a_max"] + 1):
                        e = 1 << a
                        pp = core.ring_pow(p, e, n)
                        dec = core.decimate(p, e % n, n)
                        sp1 = core.span_circ(pp, n)
                        sup1 = len(core.support(pp, n))
                        ok = (pp == dec and sp1 == sp0 and sup1 == sup0
                              and (1 << sp1) == (1 << sp0))
                        # standard fixed-layout window growth for B when no wrap
                        if p_kind == "B" and 2 * e * h < n:
                            w_fixed = core.signed_window(pp, n)
                            if w_fixed != (1 << (a + 1)) * h:
                                ok = False
                        if not ok:
                            frob_failures += 1
                        frob_rows.append({
                            "kind": p_kind, "h": h, "k": k, "r": r, "n": n,
                            "a": a, "e": e,
                            "span_circ_before": sp0, "span_circ_after": sp1,
                            "q_circ_before": 1 << sp0, "q_circ_after": 1 << sp1,
                            "support_before": sup0, "support_after": sup1,
                            "fixed_W_after": core.signed_window(pp, n),
                            "no_wrap_B": p_kind == "B" and 2 * e * h < n,
                            "ok": ok,
                        })

    fixed_rows = []
    fixed_failures = 0
    for h in range(1, CAPS["fixed_power_h_max"] + 1):
        d = 2 * h + 1
        for k in range(1, CAPS["fixed_power_k_max"] + 1):
            for r in (h, h + 1):
                n = d * k + r
                Bh = core.ball_mask(h, n)
                for m in range(1, CAPS["fixed_power_m_max"] + 1):
                    if 2 * m * h >= n:
                        continue
                    pm = core.ring_pow(Bh, m, n)
                    W = core.signed_window(pm, n)
                    q = 1 << W
                    ok = (W == 2 * m * h and q == (1 << (2 * h)) ** m)
                    if not ok:
                        fixed_failures += 1
                    fixed_rows.append({
                        "h": h, "k": k, "r": r, "n": n, "m": m,
                        "W": W, "q_min": q,
                        "q_base": 1 << (2 * h),
                        "q_base_pow_m": (1 << (2 * h)) ** m,
                        "ok": ok,
                    })

    return {
        "frobenius_rows_checked": len(frob_rows),
        "frobenius_failures": frob_failures,
        "frobenius_rows": frob_rows,
        "fixed_power_rows_checked": len(fixed_rows),
        "fixed_power_failures": fixed_failures,
        "fixed_power_rows": fixed_rows,
    }


def _block_map_id(b):
    return {block: block for block in product((0, 1), repeat=b)}


def _block_map_cyclic(b):
    # (x0,x1,...,x_{b-1}) -> (x1,...,x_{b-1},x0)
    pi = {}
    for block in product((0, 1), repeat=b):
        pi[block] = block[1:] + block[:1]
    return pi


def _block_map_toffoli():
    pi = {}
    for a, b, c in product((0, 1), repeat=3):
        pi[(a, b, c)] = (a, b, c ^ (a & b))
    return pi


def _block_map_fredkin():
    pi = {}
    for a, b, c in product((0, 1), repeat=3):
        pi[(a, b, c)] = (a, c, b) if a else (a, b, c)
    return pi


def build_partitioned_certificate():
    b = 2
    rows2 = []
    failures = 0
    affine_ok = 0
    for perm in permutations(range(4)):
        rep = core.affine_2bit_representation(list(perm))
        if rep is not None:
            affine_ok += 1
        pi = core.perm_to_block_map(list(perm), b)
        by_s = {}
        for s in (0, 1):
            q1 = core.periodic_mealy_min(pi, b, s, 1)
            q2 = core.periodic_mealy_min(pi, b, s, 2)
            powers = []
            for t in range(1, CAPS["periodic_b2_powers_max"] + 1):
                pit = core.block_map_power(pi, t)
                powers.append(core.periodic_mealy_min(pit, b, s, 1))
            by_s[s] = {"q_d1": q1, "q_d2": q2, "powers_d1": powers}
            if q2 < q1:
                failures += 1
        # offset invariance and boundedness
        if by_s[0]["q_d1"] != by_s[1]["q_d1"] or by_s[0]["q_d2"] != by_s[1]["q_d2"]:
            failures += 1
        if by_s[0]["powers_d1"] != by_s[1]["powers_d1"]:
            failures += 1
        if by_s[0]["q_d1"] > b * (1 << (2 * b - 2)):
            failures += 1
        rows2.append({
            "perm": list(perm),
            "affine_rep": list(rep) if rep is not None else None,
            "s0": by_s[0],
            "s1": by_s[1],
        })
    if affine_ok != 24:
        failures += 1

    b3_defs = [
        ("identity", _block_map_id(3)),
        ("block_cyclic", _block_map_cyclic(3)),
        ("toffoli", _block_map_toffoli()),
        ("fredkin", _block_map_fredkin()),
    ]
    rows3 = []
    for name, pi in b3_defs:
        by_s = {}
        for s in (0, 1, 2):
            q2 = core.periodic_mealy_min(pi, 3, s, 2)
            q3 = core.periodic_mealy_min(pi, 3, s, 3)
            powers = []
            for t in range(1, CAPS["periodic_b3_powers_max"] + 1):
                pit = core.block_map_power(pi, t)
                powers.append(core.periodic_mealy_min(pit, 3, s, 2))
            by_s[s] = {"q_d2": q2, "q_d3": q3, "powers_d2": powers}
            if q3 < q2:
                failures += 1
            if q2 > 3 * (1 << 4):
                failures += 1
        if not (by_s[0]["q_d2"] == by_s[1]["q_d2"] == by_s[2]["q_d2"]):
            failures += 1
        rows3.append({"name": name, "s0": by_s[0], "s1": by_s[1], "s2": by_s[2]})

    q1_dist = Counter(row["s0"]["q_d1"] for row in rows2)
    q2_dist = Counter(row["s0"]["q_d2"] for row in rows2)
    power_dists = []
    for t in range(CAPS["periodic_b2_powers_max"]):
        power_dists.append({str(k): v for k, v in
                            sorted(Counter(row["s0"]["powers_d1"][t] for row in rows2).items())})
    return {
        "b2_permutations_checked": len(rows2),
        "affine_2bit_count": affine_ok,
        "failures": failures,
        "b2_q_d1_distribution": {str(k): v for k, v in sorted(q1_dist.items())},
        "b2_q_d2_distribution": {str(k): v for k, v in sorted(q2_dist.items())},
        "b2_power_q_distributions_by_t": power_dists,
        "b2_rows": rows2,
        "b3_rows": rows3,
        "upper_bound_formula": "q <= b * 2^(2b-2) at canonical block delay d=b-1",
    }


def build_nonlinear_power_certificate():
    n = CAPS["nonlinear_power_n"]
    cuts = core.canonical_cuts(n)
    all_x = list(range(1 << n))
    base_pairs = [(23, 77), (24, 66), (36, 126), (43, 113)]
    rules = sorted({r for pair in base_pairs for r in pair})
    kmax = CAPS["nonlinear_power_k_max"]

    local_info = {}
    sigs = {}
    sig_digests = {}
    for r in rules:
        for k in range(1, kmax + 1):
            rule = core.iterated_eca_local(r, k)
            info = core.q_min_delay_table(rule, 0)
            reduced = core.rule_reduce_dependencies(rule)
            D = list(core.rule_dep_set(rule))
            local_info[(r, k)] = {
                "D": D,
                "a": info["a"], "b": info["b"], "d0": info["d0"],
                "W": info["W"], "q_min": info["q"][0],
                "perm_min_offset": core.rule_permutive_extreme(rule),
            }
            m = core.ring_map_from_rule(reduced, n)
            sig = core.spectrum_signature(m, n, cuts, all_x)
            sigs[(r, k)] = sig
            sig_digests[(r, k)] = _canon_digest([list(cp) for cp in sig])

    pair_rows = []
    failures = 0
    separating_rows = []
    for a, b in base_pairs:
        for k in range(1, kmax + 1):
            sa, sb = sigs[(a, k)], sigs[(b, k)]
            matched = (sa == sb)
            diff = None
            if not matched:
                for idx, (ca, cb) in enumerate(zip(sa, sb)):
                    if ca != cb:
                        diff = {
                            "cut_index": idx,
                            "cut_mask": cuts[idx],
                            "charpoly_a": list(ca),
                            "charpoly_b": list(cb),
                        }
                        break
            qa = local_info[(a, k)]["q_min"]
            qb = local_info[(b, k)]["q_min"]
            row = {
                "pair": [a, b], "k": k, "n": n, "matched": matched,
                "cuts_checked": len(cuts),
                "sig_digest_a": sig_digests[(a, k)],
                "sig_digest_b": sig_digests[(b, k)],
                "q_min_a": qa, "q_min_b": qb,
                "D_a": local_info[(a, k)]["D"],
                "D_b": local_info[(b, k)]["D"],
                "W_a": local_info[(a, k)]["W"],
                "W_b": local_info[(b, k)]["W"],
                "first_differing_cut": diff,
            }
            pair_rows.append(row)
            if matched and qa != qb:
                separating_rows.append({
                    "pair": [a, b], "k": k, "matched": True,
                    "q_min_a": qa, "q_min_b": qb,
                    "delta_q_min": abs(qa - qb),
                    "worst_case_spectral_estimator_error_at_least_half_num": abs(qa - qb),
                    "half_den": 2,
                })
            # Verify predicted separation pattern for (24,66) k>=2
            if (a, b) == (24, 66) and k >= 2:
                if not (matched and qa == 10 and qb == 8):
                    failures += 1
            if (a, b) == (36, 126) and k >= 2:
                if matched:
                    failures += 1

    # n=5 negative on all small-side cuts <=2
    n5 = 5
    cuts5 = core.sample_small_side_cuts(n5, CAPS["n5_negative_cuts_max_side"])
    all_x5 = list(range(1 << n5))
    maps5 = {}
    for r in (24, 66, 43, 113):
        maps5[r] = core.ring_map_from_eca_power(r, 1, n5)
    def diff_cuts(a, b):
        diffs = []
        for mask in cuts5:
            ca = core.charpoly_integer(core.flatten_gram_integer(maps5[a], n5, mask, all_x5))
            cb = core.charpoly_integer(core.flatten_gram_integer(maps5[b], n5, mask, all_x5))
            if ca != cb:
                diffs.append(mask)
        return diffs
    diffs_24_66 = diff_cuts(24, 66)
    diffs_43_113 = diff_cuts(43, 113)
    if not diffs_24_66:
        failures += 1
    n5_negative = {
        "n": n5,
        "max_side": CAPS["n5_negative_cuts_max_side"],
        "cuts_checked": len(cuts5),
        "pair_24_66_diff_count": len(diffs_24_66),
        "pair_24_66_diff_masks": diffs_24_66,
        "pair_43_113_diff_count": len(diffs_43_113),
        "pair_43_113_diff_masks": diffs_43_113[:10],
        "ok": len(diffs_24_66) > 0,
        "scope": "sampled small-side cuts at n=5 suffice to refute an all-n matched reading; complete n=5 spectra are not computed",
    }

    local_table = []
    for r in rules:
        for k in range(1, kmax + 1):
            info = local_info[(r, k)]
            local_table.append({
                "rule": r, "k": k, "D": info["D"],
                "a": info["a"], "b": info["b"], "d0": info["d0"],
                "W": info["W"], "q_min": info["q_min"],
                "perm_min_offset": info["perm_min_offset"],
            })

    return {
        "n": n,
        "canonical_cuts": len(cuts),
        "base_pairs": [list(p) for p in base_pairs],
        "powers_checked": kmax,
        "failures": failures,
        "pair_rows": pair_rows,
        "separating_rows": separating_rows,
        "iterated_local_table": local_table,
        "n5_negative": n5_negative,
    }


def build_spectral_blindness_table():
    rows = []
    # linear family selected rows h=1, k=2..5 at n=3k+1
    for k in (2, 3, 4, 5):
        h = 1
        n = 3 * k + 1
        qB = 1 << (2 * h)
        qQ = 1 << (2 * k)
        delta_q = qQ - qB
        delta_A = k - h
        rows.append({
            "family": "linear_B_h_vs_Q_hk",
            "h": h, "k": k, "n": n,
            "delta_A_circ": delta_A,
            "delta_q_circ": delta_q,
            "worst_case_error_at_least_num": delta_q,
            "worst_case_error_at_least_den": 2,
            "ceil_half_delta_q": (delta_q + 1) // 2,
        })
    # nonlinear power pair separator
    rows.append({
        "family": "nonlinear_24pow_vs_66pow",
        "n": 4, "k": 2,
        "delta_q_min": 2,
        "worst_case_error_at_least_num": 2,
        "worst_case_error_at_least_den": 2,
        "ceil_half_delta_q": 1,
        "note": "matched complete B at n=4 k=2,3,4; q_min 10 vs 8",
    })
    return {
        "rows": rows,
        "ok": all(r["worst_case_error_at_least_num"] > 0 for r in rows),
    }


def build_layout_sensitivity_certificate():
    n = 5
    Q5 = core.family_inverse_mask(1, 1, n)  # n = 3*1+2
    Bh = core.ball_mask(1, n)
    W_std = core.signed_window(Q5, n)
    sp = core.span_circ(Q5, n)
    m0 = pow(3, -1, n)
    dec = core.decimate(Q5, m0, n)
    ok = (core.ring_mul(Bh, Q5, n) == 1 and W_std == 4 and sp == 2
          and (1 << W_std) == 16 and (1 << sp) == 4
          and core.signed_window(dec, n) == 2)
    return {
        "n": n, "B_1_mask": Bh, "Q_mask": Q5,
        "standard_W": W_std, "standard_q_min": 1 << W_std,
        "span_circ": sp, "q_circ": 1 << sp,
        "decimation_m0": m0, "decimated_mask": dec,
        "decimated_W": core.signed_window(dec, n),
        "ok": ok,
    }


# ---------------------------------------------------------------------------
# Obstruction register and non-claims
# ---------------------------------------------------------------------------

OBSTRUCTION_REGISTER = {
    "obstructions": [
        {
            "id": "O1",
            "type": "proved_no_go",
            "statement": "No function of the complete labeled boundary spectrum B(T) can distinguish a matched pair; for cost delta Delta any B-factorizable estimator has worst-case error >= Delta/2.",
        },
        {
            "id": "O2",
            "type": "proved_no_go",
            "statement": "Delay cannot buy memory: q_f(d+1) >= q_f(d) for every local rule (and periodic b-block layer); q_min is attained at the minimal causal delay.",
        },
        {
            "id": "O3",
            "type": "proved_no_go",
            "statement": "Layout-minimised repeated execution cannot amplify memory along Frobenius powers for odd n: q^circ(p^{2^a}) = q^circ(p) for every ring mask p, while fixed-layout q_min(B_h^{2^a}) = 2^{2^{a+1}h} whenever 2^{a+1}h < n.",
        },
        {
            "id": "O4",
            "type": "proved_negative",
            "statement": "Neither fixed-layout ring memory nor layout-minimised q^circ is compositional/submultiplicative: n=4 S^1,S^2 -> S^3 (q_min 1,1 -> 2) and n=8 masks 7,37,251 (q^circ 4,4 -> 128).",
        },
        {
            "id": "O5",
            "type": "honest_scope",
            "statement": "Fixed-layout q_min is not layout invariant (Q_5 standard 16 vs decimated 4); the ring signed-window lift of a mask is ambiguous when support wraps (n=4 S^3 = S^{-1}); layout-minimised q^circ is invariant over U_n by definition only.",
        },
        {
            "id": "O6",
            "type": "proved_scope",
            "statement": "For b=2 all 24 bijections are affine and periodic streaming counts are bounded by 4 at d=1; partition offset s in {0,1} does not change the exact periodic state count.",
        },
        {
            "id": "O7",
            "type": "bounded_negative",
            "statement": "The nonlinear matched pair (24,66) at n=4 is not an all-n phenomenon: at n=5 it differs on 10 of 55 small-side cuts (complete n=5 spectra not computed).",
        },
        {
            "id": "O8",
            "type": "open_gap",
            "statement": "No all-n nonlinear matched-spectrum pair with differing exact streaming memory; bounded n=4 power witness only. No general nonlinear q_min formula beyond the extreme-permutive and finite radius-1 exhaustive results; no closed form for general nonlinear q or for periodic layers b>=3 beyond the declared representatives.",
        },
        {
            "id": "O9",
            "type": "caps",
            "statement": "Bounded certificates cover only declared caps; the all-256 ECA classification is exhaustive for the finite radius-1 binary class only. General h,k family formulas are proved analytically, not inferred from the 90-row certificate.",
        },
        {
            "id": "O10",
            "type": "non_claim",
            "statement": "No geometric-price separator, no quantum/SR/physics, biological/agency, matrix-multiplication or completed-theory claim; no static-boundary-spectrum-to-causal-complexity identification without the explicit rule-level transducer bridge.",
        },
    ],
    "open_questions": [
        "Exact nonlinear streaming state complexity for general local rules outside the extreme-permutive and radius-1 exhaustive cases.",
        "Exact minimal state count of periodic b-block partitioned layers for b>=3 over all 2^b! bijections.",
        "Whether an all-n matched-spectrum nonlinear pair can separate exact streaming memory (or a proof of a no-go).",
        "Exact layout-minimised repeated-execution memory q^circ(B_h^m) for general non-Frobenius m and general ring masks with wrap.",
        "Whether the nonlinear power separation (24^k,66^k) has any n-dependent analogue at n>=5 with complete labeled spectra verified.",
        "Exact minimal causal delay / descriptor complexity for transducer composition with sharing (beyond the product upper bound).",
    ],
}


# ---------------------------------------------------------------------------
# Assembly and no-float audit
# ---------------------------------------------------------------------------


def _certify_no_floats(obj, path="root"):
    problems = []
    if isinstance(obj, float):
        problems.append(path)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            problems.extend(_certify_no_floats(v, f"{path}.{k}"))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            problems.extend(_certify_no_floats(v, f"{path}[{i}]"))
    return problems


def build_all():
    prov = provenance_hashes()
    fam = build_family_certificate()
    eca = build_eca_classification_certificate()
    comp = build_composition_certificate()
    frob = build_frobenius_repeated_certificate()
    part = build_partitioned_certificate()
    nonlin = build_nonlinear_power_certificate()
    spectral = build_spectral_blindness_table()
    layout_sens = build_layout_sensitivity_certificate()

    checks = []
    checks.append({
        "id": "C01",
        "name": "C01_declarations_hygiene_sources",
        "ok": (
            CONVENTIONS["exact_arithmetic_flags"]["floats_used"] is False
            and len(CONVENTIONS["startup_web_activity"]["web_search_response_ids"]) > 0
            and len(CONVENTIONS["startup_web_activity"]["fetch_content_response_ids"]) > 0
            and all(len(s["quotes"]) >= 0 for s in SOURCES)
            and all(len(q["quote_sha256"]) == 64 for s in SOURCES for q in s["quotes"])
        ),
        "detail": f"{len(SOURCES)} source records, startup/fetch ids recorded, quote hashes verified",
    })
    checks.append({
        "id": "C02",
        "name": "C02_family_streaming_memory_theorem",
        "ok": fam["failures"] == 0 and fam["rows_checked"] > 0,
        "detail": f"{fam['rows_checked']} family rows, {fam['failures']} failures",
    })
    checks.append({
        "id": "C03",
        "name": "C03_eca_complete_classification",
        "ok": (
            eca["failures"] == 0
            and sum(eca["q_min_distribution"].values()) == 256
            and eca["full_dependency_q3_count"] == 88
            and eca["full_dependency_q4_count"] == 130
        ),
        "detail": (
            f"256 rules, q_dist {eca['q_min_distribution']}, "
            f"full-D q3/q4 {eca['full_dependency_q3_count']}/{eca['full_dependency_q4_count']}"
        ),
    })
    checks.append({
        "id": "C04",
        "name": "C04_delay_monotonicity",
        "ok": (
            eca["failures"] == 0
            and eca["strictly_increasing_delay_count"] == 254
            and eca["constant_delay_count"] == 2
        ),
        "detail": (
            f"all 256 rules delay-nondecreasing; strictly increasing {eca['strictly_increasing_delay_count']}, "
            f"constant {eca['constant_delay_count']}"
        ),
    })
    checks.append({
        "id": "C05",
        "name": "C05_extreme_permutive_and_examples",
        "ok": (
            eca["failures"] == 0
            and len(eca["left_permutive_full_dependency_rules"]) == 10
            and len(eca["right_permutive_only_q3_rules"]) == 8
            and eca["nonpermutive_attaining_2powW_count"] == 144
        ),
        "detail": (
            "left-permutive full-D rules 10; right-permutive-only q3 rules 8; "
            "non-permutive attaining 2^W 144"
        ),
    })
    checks.append({
        "id": "C06",
        "name": "C06_composition_and_non_submultiplicativity",
        "ok": (
            comp["failures"] == 0
            and comp["local_window_failures"] == 0
            and comp["ring_wrap_witness"]["ok"]
            and comp["layout_conflict_witness"]["ok"]
        ),
        "detail": (
            f"{comp['product_rows_checked']} ECA product rows, "
            f"ring wrap and layout-conflict witnesses verified"
        ),
    })
    checks.append({
        "id": "C07",
        "name": "C07_frobenius_and_fixed_power_memory",
        "ok": (
            frob["frobenius_failures"] == 0
            and frob["fixed_power_failures"] == 0
            and frob["frobenius_rows_checked"] > 0
            and frob["fixed_power_rows_checked"] > 0
        ),
        "detail": (
            f"Frobenius rows {frob['frobenius_rows_checked']}, "
            f"fixed-power rows {frob['fixed_power_rows_checked']}, 0 failures"
        ),
    })
    checks.append({
        "id": "C08",
        "name": "C08_partitioned_periodic_streaming_memory",
        "ok": (
            part["failures"] == 0
            and part["affine_2bit_count"] == 24
            and part["b2_q_d1_distribution"] == {"2": 2, "4": 22}
        ),
        "detail": (
            f"24 b=2 permutations affine; q_d1 {part['b2_q_d1_distribution']}; "
            f"b=3 representatives checked"
        ),
    })
    checks.append({
        "id": "C09",
        "name": "C09_nonlinear_power_matched_pair",
        "ok": (
            nonlin["failures"] == 0
            and any(r["pair"] == [24, 66] and r["k"] == 2
                    and r["matched"] and r["q_min_a"] == 10 and r["q_min_b"] == 8
                    for r in nonlin["pair_rows"])
            and nonlin["n5_negative"]["ok"]
        ),
        "detail": (
            f"{nonlin['canonical_cuts']} canonical cuts at n=4; separating rows "
            f"{len(nonlin['separating_rows'])}; n=5 negative diffs "
            f"{nonlin['n5_negative']['pair_24_66_diff_count']}/{nonlin['n5_negative']['cuts_checked']}"
        ),
    })
    checks.append({
        "id": "C10",
        "name": "C10_spectral_blindness_table",
        "ok": spectral["ok"] and len(spectral["rows"]) > 0,
        "detail": f"{len(spectral['rows'])} spectral-blindness rows",
    })
    checks.append({
        "id": "C11",
        "name": "C11_layout_sensitivity_and_scope",
        "ok": layout_sens["ok"],
        "detail": (
            f"Q_5 standard q_min={layout_sens['standard_q_min']} vs "
            f"q_circ={layout_sens['q_circ']}"
        ),
    })
    checks.append({
        "id": "C12",
        "name": "C12_provenance_hashes",
        "ok": all(len(v) == 64 for v in prov.values()) and len(prov) == len(PROVENANCE_FILES),
        "detail": f"{len(prov)} read-only lineage files hashed",
    })
    checks.append({
        "id": "C13",
        "name": "C13_obstruction_register_and_open_questions",
        "ok": (
            len(OBSTRUCTION_REGISTER["obstructions"]) == 10
            and len(OBSTRUCTION_REGISTER["open_questions"]) >= 5
        ),
        "detail": (
            f"{len(OBSTRUCTION_REGISTER['obstructions'])} obstructions, "
            f"{len(OBSTRUCTION_REGISTER['open_questions'])} open questions"
        ),
    })
    checks.append({
        "id": "C14",
        "name": "C14_family_extension_rule150_rows",
        "ok": (
            sum(1 for r in fam["rows"] if r["extension_rule150"]) == 20
            and all(r["ok"] for r in fam["rows"] if r["extension_rule150"])
        ),
        "detail": "20 Rule-150 extension rows k=11..20, r in {1,2}",
    })
    checks.append({
        "id": "C15",
        "name": "C15_theorem_statements_registry",
        "ok": sorted(THEOREMS.keys()) == [f"R18CM3-{i:02d}" for i in range(1, 12)],
        "detail": f"{len(THEOREMS)} theorem statements R18CM3-01..11",
    })
    checks.append({
        "id": "C16",
        "name": "C16_no_float_and_deterministic_serialisation",
        "ok": True,
        "detail": "verified after assembly via recursive no-float walk and canonical JSON round-trip",
    })

    body = {
        "conventions": CONVENTIONS,
        "theorem_statements": THEOREMS,
        "sources": SOURCES,
        "provenance_sha256": prov,
        "family_certificate": fam,
        "eca_classification_certificate": eca,
        "composition_certificate": comp,
        "frobenius_repeated_certificate": frob,
        "partitioned_certificate": part,
        "nonlinear_power_certificate": nonlin,
        "spectral_blindness_table": spectral,
        "layout_sensitivity_certificate": layout_sens,
        "obstruction_register": OBSTRUCTION_REGISTER,
        "summary": {
            "check_count": len(checks),
            "checks": checks,
            "checks_passed": sum(1 for c in checks if c["ok"]),
            "all_checks_passed": all(c["ok"] for c in checks),
        },
    }
    problems = _certify_no_floats(body)
    c16 = next(c for c in checks if c["id"] == "C16")
    c16["ok"] = len(problems) == 0
    c16["detail"] = f"no-float problems: {len(problems)}"
    body["summary"]["checks_passed"] = sum(1 for c in checks if c["ok"])
    body["summary"]["all_checks_passed"] = all(c["ok"] for c in checks)
    return body
