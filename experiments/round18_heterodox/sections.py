"""Static sections, provenance and verdict tables for ``round18_heterodox``.

Owned paths: ``experiments/round18_heterodox/**`` and
``tests/test_round18_heterodox.py``.  No floating point, randomness, wall
clock, third-party library or sibling-lane import enters this module.  Committed
sibling lanes and root documents are treated only as hashed text artifacts.
"""

from __future__ import annotations

import hashlib
from typing import Any, Dict, List

from . import core

LANE = "round18_heterodox"
OWNER = "round18-heterodox"
PREFIX = "R18HET-"
ROUND = 18
AUDITED_BASE = "fe1be4a"
AUDITED_HEAD = "fe1be4a"
COMMAND = "python3 -m experiments.round18_heterodox.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_heterodox.py"

RESULTS_FILE = "experiments/round18_heterodox/data/results.json"
MANIFEST_FILE = "experiments/round18_heterodox/manifest.json"

# Web-search / fetch response ids obtained at lane startup (before any edit).
STARTUP_WEB_SEARCH: Dict[str, Any] = {
    "search_response_id": "my0rr66j0gdjzk",
    "fetch_response_id": "my0rr9k0n89mla",
    "cvz_html_get_content_response_id": "my0rrj3g99tt13",
    "queries": [
        "Christandl Vrana Zuiddam universal points asymptotic spectrum tensors quantum functionals GHZ W example",
        "Kleinberg nearly tight upper bound tri-colored sum-free sets characteristic 2 arXiv 1605.08416",
        "Coffman Kundu Wootters distributed entanglement 3-tangle GHZ W three qubits",
        "Acin Andrianov Costa Jane Tarrach 3-qubit pure states five entanglement invariants hyperdeterminant",
    ],
    "fetched_urls": [
        "https://arxiv.org/abs/1709.07851",
        "https://arxiv.org/html/1709.07851v3",
        "https://arxiv.org/abs/1605.08416v1",
        "https://arxiv.org/abs/quant-ph/0003050",
        "https://arxiv.org/abs/quant-ph/9907047",
    ],
}

# Primary sources actually fetched and read in this lane; exact URLs/versions
# and the verified theorem labels.  Quotes are short excerpts used only for
# identification; their SHA-256 is recorded for reproducibility.
_PRIMARY_SOURCE_DATA: List[Dict[str, Any]] = [
    {
        "id": "CVZ17",
        "citation": (
            "Matthias Christandl, Peter Vrana, Jeroen Zuiddam, "
            "'Universal points in the asymptotic spectrum of tensors', "
            "arXiv:1709.07851v3, J. Amer. Math. Soc. 36(1) (2023) 31-79"
        ),
        "url": "https://arxiv.org/abs/1709.07851",
        "html_url": "https://arxiv.org/html/1709.07851v3",
        "version": "v3 (26 May 2018)",
        "doi": "10.1090/jams/996; arXiv 10.48550/arXiv.1709.07851",
        "verified_labels": [
            "Example 1.4 (Gauge points: zeta_(i)(f)=dim V_i, universal spectral points)",
            "Proposition 1.6 (Q~(a)=min_xi xi(a), R~(a)=max_xi xi(a))",
            "Definition 3.32 (Quantum simplex)",
            "Theorem 3.30 (E^theta(t)=E_theta(t))",
            "Corollary 3.31 (F^theta=F_theta is a universal spectral point)",
            "Corollary 5.7 (asymptotic slice rank min_theta 2^{E^theta(t)})",
            "D_{(k-1,1)} encodes the (generalised) W state",
        ],
        "quote": (
            "Corollary 3.31. Let theta in P_s(B). Then F^theta = F_theta is a point "
            "in the asymptotic spectrum Delta(T), a universal spectral point."
        ),
        "status": "fetched_verified",
        "notes": (
            "Confirms the program's cited CVZ theorem numbers and that the quantum "
            "functionals are suprema over the entanglement polytope Delta_T = "
            "{(r_1(s),...,r_k(s)) : s in closure(G.t)}. The quantum functionals "
            "already separate GHZ from W in this framework."
        ),
    },
    {
        "id": "KLEINBERG16",
        "citation": (
            "Robert Kleinberg, 'A nearly tight upper bound on tri-colored sum-free "
            "sets in characteristic 2', arXiv:1605.08416v1 (single version, 26 May 2016)"
        ),
        "url": "https://arxiv.org/abs/1605.08416v1",
        "version": "v1 (26 May 2016), single version, no journal reference shown",
        "doi": "10.48550/arXiv.1605.08416",
        "verified_labels": [
            "Abstract & Theorem 1: upper bound 6*C(n, floor(n/3)) in F_2^n",
            "Abstract & Section 3: lower bound > C(n, floor(n/3))*2^{-sqrt(16n/3)} "
            "for all sufficiently large n",
        ],
        "quote": (
            "the size of any tri-colored sum-free set in F_2^n is bounded above by "
            "6 C(n, floor(n/3)) ... there exist tri-colored sum-free sets ... of size "
            "greater than C(n, floor(n/3)) * 2^{-sqrt(16 n / 3)} for all sufficiently large n."
        ),
        "status": "fetched_verified",
        "notes": (
            "Unrefereed v1 preprint; lower bound is asymptotic with an unspecified "
            "threshold. The rate gives 2^{H_2(1/3)} in F_2^m; the displayed-basis "
            "box connection uses m=2n and is a monomial quantity only."
        ),
    },
    {
        "id": "AAJT00",
        "citation": (
            "A. Acin, A. Andrianov, L. Costa, E. Jane, J. I. Latorre, R. Tarrach, "
            "'Generalized Schmidt decomposition and classification of three-quantum-bit "
            "states', arXiv:quant-ph/0003050v3, Phys. Rev. Lett. 85 (2000) 1560"
        ),
        "url": "https://arxiv.org/abs/quant-ph/0003050",
        "version": "v3 (20 Sep 2000)",
        "doi": "10.1103/PhysRevLett.85.1560",
        "verified_labels": [
            "Abstract: canonical form uniquely characterized by five entanglement "
            "parameters; complete classification of three-qubit states",
        ],
        "quote": (
            "It is uniquely characterized by the five entanglement parameters. "
            "It leads to a complete classification of the three-quantum-bit states."
        ),
        "status": "fetched_verified",
        "notes": (
            "The LU-moduli space of generic pure 3-qubit states is 5-dimensional, "
            "whereas B records only 3 marginal spectra; B is incomplete by construction."
        ),
    },
    {
        "id": "CKW00",
        "citation": (
            "Valerie Coffman, Joydip Kundu, William K. Wootters, 'Distributed "
            "Entanglement', arXiv:quant-ph/9907047v2, Phys. Rev. A 61 (2000) 052306"
        ),
        "url": "https://arxiv.org/abs/quant-ph/9907047",
        "version": "v2 (24 Jul 1999)",
        "doi": "10.1103/PhysRevA.61.052306",
        "verified_labels": [
            "Abstract: three-way tangle, invariant under qubit permutations; GHZ nonzero, W zero",
        ],
        "quote": (
            "Further exploration of this result leads to a definition of the "
            "'three-way tangle' of the system, which is invariant under permutations "
            "of the qubits."
        ),
        "status": "fetched_verified",
        "notes": (
            "Together with the Cayley hyperdeterminant (Det = +-4*three-tangle/4) "
            "this is the classical invariant distinguishing GHZ/D_2 from W."
        ),
    },
    {
        "id": "STRASSEN88_91",
        "citation": (
            "V. Strassen, 'The asymptotic spectrum of tensors' (1988) and "
            "'Degeneration and complexity of bilinear maps' (1991), as cited by CVZ17"
        ),
        "url": "cited via https://arxiv.org/abs/1709.07851",
        "version": "cited inside CVZ17 (not independently re-fetched in this lane)",
        "doi": "n/a",
        "verified_labels": [
            "Gauge points Eq. (3.10); support functionals; asymptotic spectrum",
        ],
        "quote": "cited in CVZ17 bibliography and main text",
        "status": "cited_not_refetched",
        "notes": "Honest provenance limit: only quoted through CVZ17 here.",
    },
    {
        "id": "R17_2026_PREPRINTS",
        "citation": (
            "VZ26 arXiv:2611.34664v1, ALP26 arXiv:2604.01386v2, BCFLN26 "
            "arXiv:2604.18283v2, SDW26 arXiv:2601.21553v2 and other 2026 sources "
            "cited by the program"
        ),
        "url": "recorded in committed Round-17 lanes",
        "version": "unrefereed 2026 preprints; not re-fetched in this lane",
        "doi": "n/a",
        "verified_labels": ["relied on for asymptotic rank/spectral-point statements"],
        "quote": "carried as program citations only",
        "status": "carried_unverified",
        "notes": (
            "Heterodox caution: several load-bearing statements (exotic spectral "
            "points, asymptotic-rank bounds) rest on unrefereed 2026 preprints whose "
            "claims are not independently verified here."
        ),
    },
]


def _quote_hash(q: str) -> str:
    return hashlib.sha256(q.encode("utf-8")).hexdigest()


PRIMARY_SOURCES: List[Dict[str, Any]] = []
for _entry in _PRIMARY_SOURCE_DATA:
    _e = dict(_entry)
    _e["quote_sha256"] = _quote_hash(_entry["quote"])
    PRIMARY_SOURCES.append(_e)

# Deterministic target artifacts hashed for audit binding (read-only).
TARGET_ARTIFACTS: List[str] = [
    "ROUND18_BRIEF.md",
    "ROUND17_BRIEF.md",
    "GOAL_SPEC.md",
    "report_round17.md",
    "manuscript_round17.md",
    "claims.tsv",
    "experiments/round17_pauli/claims.tsv",
    "experiments/round17_pauli/data/results.json",
    "experiments/round17_pauli/manifest.json",
    "experiments/round17_tcsf/claims.tsv",
    "experiments/round17_tcsf/data/results.json",
    "experiments/round17_tcsf/manifest.json",
    "experiments/round17_coherent/claims.tsv",
    "experiments/round17_coherent/data/results.json",
    "experiments/round17_coherent/manifest.json",
    "experiments/round17_balcon/claims.tsv",
    "experiments/round17_balcon/data/results.json",
    "experiments/round17_balcon/manifest.json",
    "experiments/round17_wave9_audit/claims.tsv",
    "experiments/round17_wave9_audit/data/results.json",
    "experiments/round17_wave9_audit/manifest.json",
    "experiments/round17_geoexist/claims.tsv",
    "experiments/round17_uncond/claims.tsv",
    "experiments/round17_ca/claims.tsv",
    "experiments/round17_ca_level5/claims.tsv",
]

# Prior-art / novelty mapping for the program's headline mechanisms.
NOVELTY_VERDICTS: List[Dict[str, str]] = [
    {
        "program_mechanism": "Unconditional B-matched separation D_2 vs W by CVZ F_theta",
        "prior_art": (
            "GHZ vs W SLOCC/LU classification: Cayley 2x2x2 hyperdeterminant (1845), "
            "CKW three-tangle (2000), Acin et al. 5-parameter classification (2000), "
            "Dur-Vidal-Cirac SLOCC classification (2000); CVZ quantum functionals "
            "(2017/2023) already separate GHZ from W."
        ),
        "heterodox_verdict": (
            "Not a new phenomenon: the separation is the classical GHZ/W dichotomy. "
            "The novelty is at most the exact finite-metric packaging."
        ),
    },
    {
        "program_mechanism": "Finite-metric geometric price P_theta (GP1-GP8) on star metrics",
        "prior_art": (
            "Exact identity H = L log2 F_theta shows P_theta is a scalar multiple of a "
            "single CVZ quantum functional; mean-width/star-metric geometry is elementary."
        ),
        "heterodox_verdict": (
            "Reducible to CVZ spectral point plus scale; no independent geometric content."
        ),
    },
    {
        "program_mechanism": "Wave-9 exact Q_M~ = 2^{2H_2(1/3)} = 9/2^{4/3}",
        "prior_art": (
            "Kleinberg arXiv:1605.08416v1 (2016) and KSS (2016/2018) tri-colored sum-free "
            "growth rate 2^{H_2(1/3)}; the box-to-TCSF reduction is elementary."
        ),
        "heterodox_verdict": (
            "Combinatorial prior art restated; basis-dependent monomial quantity, not "
            "the coherent asymptotic subrank Q~."
        ),
    },
    {
        "program_mechanism": "All-dimensional Conjecture-F theorem (f=W_2 under A1,A2,A5,TB+HL/A6)",
        "prior_art": (
            "Classical support-function / cosine-transform / Minkowski-additive convex "
            "geometry machinery (Strassen support functionals; classical integral geometry)."
        ),
        "heterodox_verdict": (
            "Modest packaging novelty; a rigidity/no-go result rather than a new family "
            "of geometric prices."
        ),
    },
    {
        "program_mechanism": "Q_M not GL-invariant; coherent counterexample (A^{x3})<2>_3",
        "prior_art": (
            "Elementary linear algebra: monomial/coordinate-subrank notions are "
            "basis-dependent by definition; Strassen/CVZ define Q via arbitrary local maps."
        ),
        "heterodox_verdict": "Elementary but useful; correctly scoped by R17COHER-04.",
    },
    {
        "program_mechanism": "Twisted group algebra C^4 vs M_2(C) for T_trivial vs T_pauli",
        "prior_art": (
            "Classical projective representations / Brauer group of Z_2 x Z_2; the "
            "Pauli cocycle gives M_2(C)."
        ),
        "heterodox_verdict": (
            "Classical; yields LU/GL orbit inequivalence, no monotone cost on this pair."
        ),
    },
]

# Residual risks of this audit lane itself; honest limits.
RESIDUAL_RISKS: List[str] = [
    "Primary 2026 preprints (VZ26/ALP26/BCFLN26/SDW26 etc.) were not re-fetched; statements resting on them are carried as program citations, not independently verified.",
    "Strassen 1988/1991 was verified only through CVZ17 citations, not re-fetched directly.",
    "The dimension count '3-dim B space vs 5-dim 3-qubit LU moduli' uses the AAJT classification statement (five entanglement parameters) rather than an explicit symbolic Jacobian rank computation in this lane.",
    "The audit does not refute the program's carefully scoped claims; its heterodox content is re-framing (gauge mismatch, rescaling, basis dependence, presentation relative cost) plus exact counterexamples; the program's own audited qualification language already anticipates several of these.",
    "The CA reconstruction checks N=5 only (1022 cuts, radius-one depths 1 vs 2); general-N statements are not re-proved here.",
    "The Clausen/CA depth result is finite; bounded searches certify finite facts only.",
    "The exact PT non-invariance witness uses a spectator-party filter; the program's own claims only assert LU invariance of PT rank and use balance/1-uniform rigidity for non-GL, so this is a clarification/strengthened caveat, not a refutation of R17PAULI-11.",
    "Q~ = [9/2^{4/3},4] remains open; omega>2 and R~(U_3)>3 remain open; no new separator is claimed by this lane.",
]

AUDIT_SCOPE: List[str] = [
    "ROUND18_BRIEF.md, GOAL_SPEC.md (G1-G13), report_round17.md, manuscript_round17.md, claims.tsv",
    "key lanes round17_pauli, round17_tcsf, round17_coherent, round17_balcon, round17_wave9_audit",
    "supporting lanes round17_geoexist, round17_uncond, round17_ca, round17_ca_level5, round17_fourparty_audit, round17_realize",
    "all Round-18 campaign directions 1-6 classified substantive vs vacuous/conditional",
    "primary literature verified: CVZ arXiv:1709.07851v3/JAMS 2023, Kleinberg arXiv:1605.08416v1, Acin et al. quant-ph/0003050v3/PRL 2000, CKW quant-ph/9907047v2/PRA 2000",
]

PARAMETERS: Dict[str, Any] = {
    "exact_arithmetic": "int, Fraction, Q(sqrt(2)), GF(2) bit masks, exact a+b*log2(3) lattice",
    "no_floating_point_in_lane_math": True,
    "no_randomness": True,
    "no_clock": True,
    "no_sibling_imports": True,
    "ca_check_N": 5,
    "ca_max_depth": 4,
    "ca_rules_enumerated": 256,
    "ca_cuts_checked": 1022,
    "d_identity_max": 60,
    "binomial_diagnostic_n_max": 12,
    "n2_witness_r": 6,
    "target_artifacts_hashed": len(TARGET_ARTIFACTS),
    "note": "Bounded searches certify finite facts only; no asymptotic claim is promoted from finite enumeration.",
}

# Re-exported structured tables defined in core (keep single source of truth).
DEFINITIONS_AUDIT = core.DEFINITIONS_AUDIT
HIDDEN_ASSUMPTIONS = core.HIDDEN_ASSUMPTIONS
CONFLATION_RISKS = core.CONFLATION_RISKS
CRITIQUE_ITEMS = core.CRITIQUE_ITEMS
CAMPAIGN_CLASSIFICATION = core.CAMPAIGN_CLASSIFICATION
REDIRECTED_QUESTIONS = core.REDIRECTED_QUESTIONS
VERDICT_ENTRIES = core.VERDICT_ENTRIES
