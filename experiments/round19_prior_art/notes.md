# Round-19 R19AUD prior-art and adversarial audit (`round19_prior_art`)

Owner `round19-prior-art`, prefix `R19AUD-`. This lane owns only
`experiments/round19_prior_art/**` and `tests/test_round19_prior_art.py`.
`ROUND19_BRIEF.md`, `manuscript_cellular_spacetime.md` and committed root docs
are read **only as text**; sibling lanes are never imported, executed or edited.

Commands:

```bash
python3 -m experiments.round19_prior_art.run_all
python3 -m pytest -q tests/test_round19_prior_art.py
```

All arithmetic is exact (`int`, `bool`, finite-set partitions). No floats, RNG,
clock, third-party libraries or sibling imports occur in owned modules. Bounded
caps: `|X| <= 4`, 16 binary `2x2` matrices, partition lattices `Pi_3` and
`Pi_4`.

## Provenance counts

- **9** `web_search` response ids (recorded in `data/results.json["startup_searches"]`).
- **31** fetch records (22 primary PDF/abstract/HTML fetches, 6 background search
  batches, 3 failed/aborted fetches).
- **27** source records with URLs, versions, DOIs or explicit `not_retrieved`,
  authors, theorem labels, response ids, declared ASCII quote SHA-256 and
  canonical record SHA-256.
- **13** exact checks, all pass; **13** clash entries (4 major, 5 moderate,
  2 minor, 2 informational); **12** novelty verdicts; **12** coordinator
  recommendations.

Key primary texts fetched: Armstrong 1974 (FD axioms/Theorem 1/5), nLab partition
lattice (citing Birkhoff), Moore 1956, Willems 2007, Rutten 2000, Ashby 1958,
Conant-Ashby 1970, Ahlswede et al. 2000, Li-Yeung-Cai 2003, Appuswamy et al.
2011 (Definition I.4/I.5/Remark I.6, Theorem IV.7), Yang 2017 (arXiv v3),
Zhang-Yeung 1998, Koulgi et al. 2003, Lovasz 1979, Christandl-Vrana-Zuiddam
(arXiv v3/JAMS DOI), Hastad 1990, Zhuk 2017, Fagin-Kolaitis-Popa TODS 2005,
Denning 1976, Fong 2015, Spivak Poly v14. Metadata/secondary-only records:
Witsenhausen 1976, Korner 1973, Gacs-Korner 1973 (PDF text empty), Dougherty-
Freiling-Zeger 2005 (CiteseerX 404), Bulatov 2017 (PDF fetch aborted), Nerode
1958.

## Main audit findings

1. **Foundational local construction is classical.** The internal-vertex
   condition `exists g: m_e = g((m_i)_i)` iff
   `intersection_i ker(m_i) subset ker(m_e)` is the quotient-factorization lemma
   for finite sets; the joint kernel is the lattice meet of incoming partitions.
   Source/output conditions are the same factorization. This is Armstrong-1974
   functional-dependency vocabulary (`A -> B` iff `ker(A) subset ker(B)`), the
   partition/surjection factorization preorder, and deterministic one-way
   footprint/characteristic-graph theory (Witsenhausen 1976; Appuswamy et al.
   Definition I.4/Remark I.6; Koulgi et al. 2003).
2. **Global problem is a monotone partition-lattice CSP = deterministic network
   function computation.** With one global input `X`, fixed DAG and capacities,
   realizability is a constraint system over `Pi(X)` (meet containment plus
   cardinality caps). This is a finite deterministic zero-error special case of
   network coding for computing (Ahlswede et al. 2000; Li-Yeung-Cai 2003;
   Appuswamy et al. 2011), not a new algebraic theory.
3. **Organization gap is a familiar relaxation gap.** The min-cut bound can be
   arbitrarily loose (Appuswamy et al. Theorem IV.7), linear coding can be
   insufficient (DFE 2005, secondary here), two published cut-set bounds are
   invalid for general function computation (Yang 2017), and Shannon
   inequalities are incomplete for 4+ variables (Zhang-Yeung 1998). The BRIEF
   must not claim the gap phenomenon as new.
4. **Exact partition structure matters.** `Pi_3` is `M_3` (non-distributive) and
   `Pi_4` contains `N_5` (non-modular). Individual class counts `(2,2)` can give
   meet class count 4 or 2; `|out| <= |joint|` (2 <= 3) admits non-factorizations.
   Scalar class-count/cut/entropy relaxations are valid lower bounds only when
   proved, never equivalent characterizations.
5. **Hidden assumptions/specification faults.** (i) Empty incoming intersection
   is undefined: universal-relation (`top`) gives 2 constant binary maps on
   `|X|=2`, identity (`bottom`) gives 4 maps. (ii) Decoupled tail/head relaxation
   accounting is unspecified; cap-2 witness has local tail and head feasible but
   no global partition, while per-copy capacity charging can flip the sign of
   `Delta`. (iii) `log2 |image|` is non-integer for class counts 3,5,6,7,...
   (fixed-length wires need ceil). (iv) Fanout free-copy vs per-edge capacity is
   ambiguous. (v) fixed vs optimized topology/direct source-sink edge trivializes
   single-source/no-capacity cases. (vi) boundary sources/outputs/decoding are
   uncharged. (vii) unrestricted local gates are essential. (viii) acyclic DAG
   has no state/clock/feedback; "spacetime network" is misleading.
6. **Other literatures are analogies, not established special cases.**
   Automata/behavioral/coalgebraic theories (Moore 1956; Willems 2007; Rutten
   2000) require sequential state/trace semantics; categorical/operadic work
   (Fong 2015; Spivak 2022) is compositional syntax; cybernetics (Ashby 1958;
   Conant-Ashby 1970) needs regulator/goal/disturbance/probability declarations;
   tensor restriction (CVZ 2023; Hastad 1990) is linear/algebraic asymptotic
   leg restriction, not arbitrary finite deterministic edge maps; CSP dichotomy
   (Zhuk 2017; Bulatov 2017) fixes a finite template while `Pi(X)` grows with
   `|X|`.

## Required coordinator revisions

1. Declare finite partition conventions: **empty meet = universal relation
   (`top`)**; capacity/cost accounting (per-edge and per-copy); fanout charging;
   boundary resource charging; fixed vs optimized topology; local-gate class.
2. Reframe from "unification" to a declared **deterministic finite acyclic
   message-network** specialization with explicit relation to deterministic
   network function computation/one-way footprint/graph entropy.
3. Define local relaxation by a cost-preserving restriction map, prove every
   global realization induces a relaxed feasible object of equal declared cost,
   then define `Delta >= 0`.
4. Separate integer class-count capacities from fractional/ceil bit costs; never
   mix silently.
5. Add mandatory prior-art ledger/citations (Armstrong, Witsenhausen, Korner,
   Lovasz, Gacs-Korner, Koulgi et al., Ahlswede et al., Li-Yeung-Cai, Appuswamy
   et al., Yang, Zhang-Yeung, DFE, Moore, Willems, Rutten, Ashby,
   Conant-Ashby, Denning, Fagin-Kolaitis-Popa, CVZ, Hastad, Zhuk/Bulatov).
6. Rename "spacetime network" or add explicit time/state/feedback semantics and
   a time-unrolling theorem before comparing to CA spacetime/automata/behavioral
   systems.
7. Keep cybernetics, tensor restriction and categorical systems as motivation/
   context unless explicit functors/reductions/hypotheses are supplied; remove
   completed-unification claims.
8. State three scope tiers: trivial single-source/unlimited; bounded finite
   exact enumeration (`|X| <= 4/5`, declared caps); asymptotic families requiring
   analytic proofs. No finite check promoted.
9. Designate first theorems: T1 classical quotient-factorization/footprint
   (cited), T2 global equivalence to monotone `Pi(X)`-CSP (prove/folklore),
   T3 validity conditions for scalar/cut/entropy relaxations, T4 unbounded-gap
   transfer under explicit hypotheses, T5 bounded exact certificates, T6
   complexity hardness (open/conjecture), T7 minimal witness classification.
10. Coordinator must re-fetch DFE 2005, Bulatov 2017, Witsenhausen 1976, Korner
    1973 and Gacs-Korner 1973 primary texts before promoting theorem numbers
    from this lane's secondary records.

## Honest negative/qualified results

- No prior-art novelty is claimed for the foundational local/global construction
  or for the existence of a relaxation gap; the narrow possible contribution is
  at most a bounded exact finite atlas/witness classification plus complexity
  questions.
- Original Witsenhausen/Korner/Gacs-Korner/DFE/Bulatov texts were not all
  text-fetched; their records are marked accordingly.
- Root docs and manifests are coordinator-owned; this lane does not register
  itself in `tools/build_claims.py`, `tools/reproduce.sh` or
  `tools/verify_manifests.py`.

## Coordinator remediation record (Revision 2)

The coordinator applied the required revisions in `ROUND19_BRIEF.md`
(Revision 2): normative empty-meet `top`; integer class capacities and exact
ceil-bit accounting; free-fanout per-edge/copy and uncharged boundary/topology
conventions; relaxation-by-cost-preserving restriction with explicit shared-edge
charging; prior-art anchor ledger and scope tiers; rename/time-unrolling
semantics; and removal of unification/completed-theory overclaims. The
historical audit findings and qualified/required-revision rows above are
preserved as the audit-time record; the final independent audit lane will
verify the remediated integrated state.
