"""Machine-readable contract, coverage and obstruction records for H1/H110-ring.

H1 (Round-7 lane 7, Section 5.1) requires the Neary-Woods/Cook reduction to
produce, in time polynomial in ``|M| + |x| + log t``:

1. an initial-configuration description on the target light cone as a
   constant number of explicitly given periodic blocks (including zero
   padding) and one explicit seed, with block/seed lengths polynomial and
   repetition counts at most polynomial in ``|M|,|x|,t`` (given in binary);
2. binary integers ``i(t)`` and ``T_CA(t)`` with ``T_CA`` polynomial in
   ``t,|M|,|x|`` and computable from binary representations in
   polynomial bit operations;
3. the correctness identity ``Pred_110(W(t), i(t), T_CA(t)) = accept``.

The checks in this lane verify bounded components of these requirements.
They do not construct the Cook glider compiler or the cyclic-tag-system ->
Rule-110 embedding, so H1 and H110-ring remain unverified hypotheses.  This
module records exactly what was and was not covered.
"""

from __future__ import annotations

from math import gcd
from typing import Dict, List


H1_STATEMENT = (
    "For Rule 110 and a simulated TM M on input x, the Neary-Woods/Cook "
    "reduction is constructible in time polynomial in |M|+|x|+log t and "
    "yields (1) an initial-row description on the target cone as O(1) "
    "explicit periodic blocks plus one explicit seed, with binary repetition "
    "counts <= poly(|M|,|x|)*t; (2) binary i(t),T_CA(t) with T_CA polynomial "
    "in t,|M|,|x| and poly-time bit computability; (3) "
    "Pred_110(W(t),i(t),T_CA(t)) = M(x) accepts within t."
)

H110_RING_STATEMENT = (
    "Translation-invariant Rule-110 simulation of a polynomial-space TM on "
    "a finite ring of width polynomial in tape space (binary horizon T "
    "exponential), and an exponential-time TM via a seed in a periodic "
    "background with SLP seed+padding row."
)


def model_record() -> Dict:
    return {
        "lane": "B2",
        "rule_convention": "f_r(l,c,h) = (r >> (4*l+2*c+h)) & 1; Rule 110 = 110",
        "boundaries": {
            "ring": "periodic boundary on N cells",
            "window": "length-2T+1 slice with target T and shrinking-window recursion",
            "open": "zero-padded infinite line for comparison in Round-7 window lemma; this lane uses ring/window equivalence",
        },
        "slp_accounting": (
            "hash-consed binary-concatenation SLP; reachable nodes g counted; "
            "terminal 3 bits; cat node 2+2*max(1,ceil_log2(g)) bits; root ref "
            "max(1,ceil_log2(g)) bits; length header ceil_log2(N+1) bits"
        ),
        "ether": {
            "word": "00010011011111",
            "spatial_period": 14,
            "temporal_period": 7,
            "step_shift": 10,
            "phase_formula": "F^t(e)[i] = e[(i - 10*t) mod 14]",
        },
        "h1_statement": H1_STATEMENT,
        "h110_ring_statement": H110_RING_STATEMENT,
        "not_implemented": [
            "Cook glider collision library and A-L block compiler",
            "TM -> clockwise TM -> cyclic tag system reduction",
            "cyclic tag system -> Rule-110 glider embedding and target/output formulas",
            "explicit universal Rule-110 initial rows and output-cell/time formulas",
        ],
    }


def h1_coverage() -> List[Dict]:
    return [
        {
            "id": "H1-1-periodic-background",
            "requirement": "O(1) explicitly given periodic blocks (including zero padding)",
            "status": "bounded_component_verified",
            "evidence": (
                "Rule-110 periodic-background cycle census p<=14; 14-cell ether has "
                "spatial period 14, temporal period 7 and F(e)=shift_10(e); zero "
                "background p=1; periodic+seed SLP builder handles truncated "
                "periodic prefixes/suffixes with O(p+log N) nodes."
            ),
            "residual_gap": (
                "Actual Cook A-L periodic block tables are not implemented or "
                "verified; background census capped at p<=14."
            ),
        },
        {
            "id": "H1-1-seed",
            "requirement": "one explicit seed of polynomial length",
            "status": "bounded_component_verified",
            "evidence": (
                "SLP builder exhaustively checked for explicit seeds placed at "
                "arbitrary positions on small rows; bounded glider census finds "
                "16 rigid localized defect species on the ether from seeds of "
                "length <=8 at all 14 ether phases, including q=3,d=2 and q=7,d=0."
            ),
            "residual_gap": (
                "No TM/CTS construction of the actual seed is implemented; glider "
                "census is capped at seed length 8, horizon 60 (extended 120), "
                "ring 224 (extended 448)."
            ),
        },
        {
            "id": "H1-1-binary-repetition-counts",
            "requirement": "repetition counts in binary, polynomial in t",
            "status": "bounded_component_verified",
            "evidence": (
                "Binary-doubling repeat builder creates O(log k) nodes for k up to "
                "2^40+7 without expansion; huge rows with N up to 2^40+13 are "
                "queried exactly; periodic-block+seed rows at N=2T_CA+1 built "
                "for T_CA polynomial families in k<=32."
            ),
            "residual_gap": (
                "No actual reduction output row exists to inspect; count values "
                "checked are synthetic polynomial families, not Neary-Woods rows."
            ),
        },
        {
            "id": "H1-1-truncated-block-subtlety",
            "requirement": "constant number of periodic blocks covers the H1 ring window",
            "status": "refinement_recorded",
            "evidence": (
                "H1's canonical ring width N=2*T_CA+1 is always odd while the "
                "ether period is 14, so a strict full-14-block description "
                "cannot cover N with even fixed seed length; SLP builder uses a "
                "truncated periodic prefix/suffix segment (constant extra nodes), "
                "verified on small and huge N."
            ),
            "residual_gap": (
                "If H1's 'periodic blocks' is read strictly as full repetitions "
                "only, one truncated block or seed-absorbed remainder must be "
                "allowed; this is a representational convention, not a refutation "
                "of asymptotic polynomiality."
            ),
        },
        {
            "id": "H1-2-target-horizon-mapping",
            "requirement": "binary i(t), T_CA(t), T_CA polynomial in t; target/horizon mapping",
            "status": "bounded_component_verified",
            "evidence": (
                "Window lemma verified exhaustively for Rule 110 at T=0..4 and "
                "padding/flip checks up to ring width 13; canonical N=2T+1, "
                "target T has no backward-cone wrap and E=T^2, I=N; ether phase "
                "at target is (5*T_CA mod 14), a permutation so any of 14 phases "
                "is reachable with constant horizon adjustment; all bounded "
                "glider species obey phase lock d == 10*q (mod 14)."
            ),
            "residual_gap": (
                "The exact output cell/time formulas of Cook/Neary-Woods are not "
                "derived or checked against a simulated machine."
            ),
        },
        {
            "id": "H1-2-uniformity-arithmetic",
            "requirement": "parameters computable in poly(|M|,|x|,log t) bit operations",
            "status": "bounded_component_verified",
            "evidence": (
                "For t with k<=32 bits, degrees 1,2,4,6 and machine factors 1,2, "
                "T_CA=factor*t^d, N=2T_CA+1, i=T_CA: bit lengths equal analytic "
                "expressions, SLP node counts <= linear declared bound, query "
                "visits O(depth), builder created nodes O(log k)."
            ),
            "residual_gap": (
                "Finite arithmetic checks do not verify uniformity of the actual "
                "Cook reduction (identical repeated blocks, poly-time constructibility)."
            ),
        },
        {
            "id": "H1-3-simulation-correctness",
            "requirement": "Pred_110(W(t),i(t),T_CA(t)) = M(x) acceptance",
            "status": "not_verified",
            "evidence": (
                "Only toy periodic-block+seed rows (ether + bounded glider seeds) "
                "were checked for SLP/window/ring prediction equality; these are "
                "not encodings of Turing machines."
            ),
            "residual_gap": (
                "Requires the full glider collision/compiler library and a "
                "TM->CTS->Rule-110 simulation trace; exact obstruction recorded."
            ),
        },
        {
            "id": "H110-ring-translation-invariant-simulation",
            "requirement": "translation-invariant Ring-110 simulation with poly ring width/time",
            "status": "not_refuted_not_verified",
            "evidence": (
                "Bounded components consistent: periodic ether, localized gliders, "
                "window/ring mapping, phase lattice, SLP encoding; no bounded "
                "counterexample found to these necessary conditions."
            ),
            "residual_gap": (
                "No gadget library or ring-width/time overhead bound verified; "
                "H110-ring remains an external hypothesis."
            ),
        },
    ]


def obstruction_record() -> Dict:
    return {
        "full_construction_obstruction": (
            "The Cook/Neary-Woods Rule-110 simulation is a multi-glider collision "
            "compiler (ether background, glider phases, collision rules, cyclic tag "
            "system tables written as repeated blocks). It is far larger than the "
            "bounded components here. Implementing it faithfully would require the "
            "primary-source glider table/collision grammar and verification against "
            "small TM/CTS runs; that is outside this lane's bounded scope."
        ),
        "what_is_missing_for_H1": [
            "glider collision table and macro-rule verification for Cook's construction",
            "TM -> clockwise TM -> cyclic tag system -> repeated block reduction implementation",
            "operator/block tables A-L and exact phase alignment of every repeated block",
            "exact target cell i(t) and output time T_CA(t) formulas for the encoded machine",
            "uniformity proof that block descriptions and counts are computable in poly(|M|,|x|,log t)",
        ],
        "bounded_checks_cannot_replace_full_simulation": (
            "Finite component checks support local feasibility (background, gliders, "
            "window/ring mapping, SLP encoding, phase alignment) but cannot establish "
            "the H1 correctness identity for arbitrary Turing machines."
        ),
        "refutations_found": [],
    }


def phase_arithmetic() -> Dict:
    """Exact phase-lattice arithmetic relevant to target/horizon mapping.

    At time ``t`` the ether value at cell ``i`` is ``e[(i - 10t) mod 14]``.
    With the H1 canonical target ``i = T_CA``, the phase at the target is
    ``(-9*T_CA) mod 14 = (5*T_CA) mod 14``.  Since gcd(5,14)=1, any phase is
    reachable by adjusting ``T_CA`` by at most 13.  The ring width
    ``N=2*T_CA+1`` is odd and therefore never divisible by 14.
    """
    phase_table = []
    for t_ca in range(14):
        phase = (t_ca - 10 * t_ca) % 14
        phase_table.append({"T_CA_mod_14": t_ca, "target_phase": phase})
    phases = [row["target_phase"] for row in phase_table]
    is_permutation = sorted(phases) == list(range(14))
    adjustments = {}
    for desired in range(14):
        found = None
        for delta in range(14):
            if (5 * delta) % 14 == desired:
                found = delta
                break
        adjustments[str(desired)] = found
    ring_residues = {
        str(t_ca): (2 * t_ca + 1) % 14 for t_ca in range(14)
    }
    return {
        "phase_table": phase_table,
        "gcd_5_14": gcd(5, 14),
        "target_phase_is_permutation": is_permutation,
        "adjustment_delta_for_desired_phase": adjustments,
        "max_adjustment": max(v for v in adjustments.values() if v is not None),
        "ring_width_residues_mod_14": ring_residues,
        "ring_width_never_divisible_by_14": all(
            v != 0 for v in ring_residues.values()
        ),
        "all_residues_odd": all(v % 2 == 1 for v in ring_residues.values()),
    }
