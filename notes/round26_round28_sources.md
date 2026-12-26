# Round 28 Source and Novelty Audit

## Method

`web_search` (response `my3ocigyf4ofq2`) supplied primary-source metadata and
URLs. Two full PDFs were extracted with `fetch_content` (responses
`my3ocu9zc328jx` for GGMW10 and `my3ocu5oa7ueh2` for Bounded Synthesis), and
short exact abstract sentences were normalized and SHA-256 hashed. A parallel
literature scout independently queried Crossref API for DOIs and bibliographic
metadata. Page-verified theorem locations are available only for the two
fetched PDFs; other sources carry explicit metadata-only caveats. No quote was
fabricated.

## Primary records (15; details and hashes in source_validation.json)

1. **Zielonka 1987**, *Notes on finite asynchronous automata*, RAIRO ITA
   21(2):99–135, DOI 10.1051/ita/1987210200991 — finite asynchronous
   automata, distributed alphabet, regular trace language recognition.
2. **Zielonka 1989**, *Safe executions of recognizable trace languages by
   asynchronous automata*, MFCS 1989, DOI 10.1007/3-540-51237-3_22.
3. **Zielonka 1995**, *Asynchronous Automata*, in The Book of Traces, DOI
   10.1142/9789814261456_0007.
4. **Genest–Gimbert–Muscholl–Walukiewicz 2010**, *Optimal Zielonka-Type
   Construction of Deterministic Asynchronous Automata*, ICALP 2010, DOI
   10.1007/978-3-642-14162-1_5. Fetched PDF (`GGMW10.pdf`): Theorem 1 p.5
   (Zielonka existence), Definition 1–3 pp.3–5 (local processes, global
   product, locally rejecting), Theorem 2 p.6 (2^(n/4) lower bound), Theorem
   3 p.10 (upper bound). Quote: "A deep theorem due to Zielonka says that
   every regular trace language can be represented by a deterministic
   asynchronous automaton." (normalized extracted sentence; hash recorded).
5. **Mazurkiewicz 1987**, *Trace theory*, LNCS 255, DOI
   10.1007/3-540-17906-2_30 — independence alphabet and trace equivalence.
6. **Diekert–Métivier 1997**, *Partial Commutation and Traces*, DOI
   10.1007/978-3-642-59126-6_8 — trace-language syntactic congruence and
   recognizability.
7. **Pnueli–Rosner 1989**, *On the synthesis of a reactive module*, POPL,
   DOI 10.1145/75277.75293.
8. **Pnueli–Rosner 1989b**, *On the synthesis of an asynchronous reactive
   module*, ICALP, DOI 10.1007/bfb0035790.
9. **Pnueli–Rosner 1990**, *Distributed reactive systems are hard to
   synthesize*, FOCS, DOI 10.1109/FSCS.1990.89597 — general distributed
   synthesis undecidability/information forks.
10. **Finkbeiner–Schewe 2005**, *Uniform Distributed Synthesis*, LICS, DOI
    10.1109/LICS.2005.53 — architecture information-flow classification.
11. **Schewe–Finkbeiner 2007**, *Bounded Synthesis*, ATVA LNCS 4762, DOI
    10.1007/978-3-540-75596-8_33; journal STTT 15(5), 2012, DOI
    10.1007/s10009-012-0228-z. Fetched PDF: Theorem 1 p.6 (LTL to universal
    co-Büchi), Theorem 2 p.7 (annotation bound), Theorem 4 p.8 (bounded
    annotation safety automata), Corollary 1 p.7, distributed SAT constraints
    Sections 5–6 (Section 5 constraint system background; Section 6 distributed constraint system). Quote: "The bounded synthesis problem is to construct an
    implementation that satisfies a given temporal specification and a given
    bound on the number of states." (normalized extracted sentence; hash
    recorded).
12. **Madhusudan–Thiagarajan 2001**, *Distributed Controller Synthesis for
    Local Specifications*, CONCUR 2001, DOI 10.1007/3-540-48224-5_33.
13. **Brand–Zafiropulo 1983**, *On Communicating Finite-State Machines*, JACM
    30(2), DOI 10.1145/322374.322380 — channel model/undecidability boundary.
14. **Kupferman–Madhusudan–Thiagarajan–Vardi 2000**, *Open Systems in Reactive
    Environments: Control and Synthesis*, CONCUR 2000, DOI
    10.1007/3-540-44618-4_9.
15. **Cori–Métivier–Zielonka 1993**, *Asynchronous mappings and asynchronous
    cellular automata*, Information and Computation 106(2), DOI
    10.1006/inco.1993.1052.

## Conservative novelty boundary

| Round-28 concept | Classical prior | Round-28 scoped contribution |
|---|---|---|
| Finite local states, shared actions/participants, partial guards | Zielonka asynchronous automata; Mazurkiewicz traces; Diekert–Métivier | Exact finite two-component formulation with declared total disabled self-loop semantics and explicit resource separation |
| Deterministic observable specification realizability | Pnueli–Rosner, Finkbeiner–Schewe, Madhusudan–Thiagarajan | Bounded finite Moore-spec criterion; no general unbounded decidability claim |
| Bounded constructive synthesis | Schewe–Finkbeiner bounded synthesis; Zielonka constructions | Exact reachable-refinement abstraction criterion with explicit local-state bounds and Pareto profiles |
| Sound-and-complete reachable refinement abstraction | In spirit of reachable Zielonka configurations and trace syntactic congruences; no exact prior criterion located | Lean soundness/completeness/cardinality theorem showing non-injective refinement of residual classes |
| Separation from central residual count/naive product/direct quotient | Genest et al. state-complexity lower bounds; classical trace minimization | Explicit finite private-parity counterexample family with exhaustive exclusion digests and analytic private-owner necessity |
| Observation granularity/protocol comparison | Incomplete-information synthesis and observation projections | Exact availability/output/parity/silent recomputation without hidden cut access; residual 4→2→1, local bits (1,1)→(1,1)→(0,0) |
| Endogenous causal-net cross-check | Trace/pomset/poset semantics; Round 27 causal example | Explicit two-component local-guard encoding of six-event poset with shared message commitments; profile (7,7), 12 configs/downsets, protocol recount |

## Caveats

- General distributed synthesis is undecidable (Pnueli–Rosner 1990;
  Finkbeiner–Schewe 2005); all Round-28 feasibility claims are finite-bounded
  and signature-relative.
- Trace-closedness/independence constraints for arbitrary trace languages are
  classical; our specs are deterministic Moore behaviors over a fixed action
  alphabet and declared observation protocols, not general LTL.
- Metadata-only records lack page-level theorem verification; fetched-PDF
  quotes/locations are explicitly marked.
- Search-based absence of a prior exact criterion is not proof of novelty;
  most mathematical ingredients are classical.
- No priority, finished-theory, physical-spacetime, biological or agency
  claim is made.
