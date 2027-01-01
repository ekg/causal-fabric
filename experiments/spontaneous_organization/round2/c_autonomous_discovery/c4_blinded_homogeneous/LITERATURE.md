# Literature and prior-art record (C4 blinded homogeneous discovery)

Search/read date: 2027-01-01. Purpose: check prior art and anchor terminology;
no novelty or priority is claimed for pair dynamics, voter/anti-voter models,
population protocols, anonymous networks, or simulation preregistration.

## Primary sources consulted

1. **David Aldous and James Fill, *Reversible Markov Chains and Random Walks on
   Graphs*, Chapter 14 "Interacting Particles on Finite Graphs" (online book
   chapters, dated March 10, 1994).**
   - Section 14.3 voter model (read online): single-site neighbor-copy rule;
     total number of opinions decreases to consensus.
     URL: https://www.stat.berkeley.edu/~aldous/RWG/Book_Ralph/Ch14.S3.html
   - Section 14.4 antivoter model (read online), Proposition 14.19: for the
     single-site neighbor-opposite update, if G is neither bipartite nor the
     n-cycle, all 2^n - 2 non-unanimous configurations form one irreducible
     recurrent class; on a bipartite graph the two alternating configurations
     are absorbing with stationary probability 1/2 each.
     URL: https://www.stat.berkeley.edu/~aldous/RWG/Book_Ralph/Ch14.S4.html
   - Use in this run: prior-art anchor for consensus (voter) and
     anti-correlated recurrent classes. Our `voter` is a pair-event consensus
     kernel (mixed pair -> uniform consensus), not the single-site neighbor
     voter; our `split` is a pair-event rule (equal pair splits randomly,
     mixed stays), not Aldous's single-site antivoter; our `swap` on one active
     site is a conserved single-particle walk. We computed all recurrent
     classes exactly for our own kernels; no equivalence is asserted.

2. **Peter Clifford and Aidan Sudbury, "A model for spatial conflict",
   *Biometrika* 60(3):581-588 (1973), DOI 10.1093/biomet/60.3.581.**
   - Crossref metadata verified: title, authors, volume/issue/pages/DOI.
   - OUP full text returned HTTP 403; only metadata/abstract summary accessible.
   - Use: historical origin/terminology for voter-type spatial conflict; not
     relied on for any theorem in this run beyond attribution.

3. **Dana Angluin, James Aspnes, David Eisenstat, Eric Ruppert, "The
   computational power of population protocols", arXiv:cs/0608084 (2006),
   combined OPODIS 2005/PODC 2006 version.**
   - arXiv API metadata and abstract read:
     https://export.arxiv.org/api/query?id_list=cs/0608084
   - Abstract: anonymous finite-state agents interact in pairs; stably
     computable predicates in the all-pairs two-way model are exactly the
     semilinear predicates (with global fairness), plus one-way variants.
   - Use: prior art for anonymous finite-state pair-interaction models; our
     pair-event worlds are much simpler finite Markov kernels with supplied
     topology, not a population-protocol computation result.

4. **Masafumi Yamashita and Tsunehiko Kameda, "Computing on Anonymous
   Networks, Part I: Characterizing the Solvable Cases", IEEE Transactions on
   Parallel and Distributed Systems 7(1):69-89 (1996).**
   - PDF read: https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf
   - Anonymous processors run the same deterministic algorithm; views,
     symmetricity, and 1-/2-factors characterize leader/edge/topology
     solvability; symmetry limits what can be distinguished.
   - Use: conceptual anchor for anonymous symmetry and why public site/action
     relabeling plus canonical compatible-set ambiguity matter here. Our
     finite bounded-horizon observation model is not their asynchronous
     message-passing model.

5. **Björn S. Siepe, František Bartoš, Tim P. Morris, Anne-Laure Boulesteix,
   Daniel W. Heck, Samuel Pawel (2024), "Simulation Studies for Methodological
   Research in Psychology: A Standardized Template for Planning,
   Preregistration, and Reporting", *Psychological Methods*,
   DOI 10.1037/met0000695; ADEMP-PreReg template.**
   - Repository/README read: https://github.com/bsiepe/ADEMP-PreReg
   - Use: preregistration/planning template inspiration (aims, data-generating
     mechanism, estimands/targets, methods, performance measures); this run
     follows the lab's `notes/spontaneous_organization/protocol.md` fields and
     does not claim full ADEMP-PreReg compliance.

## Internal prior art

- Round 1 Lane A (`experiments/spontaneous_organization/lanes/a_homogeneous/`)
  enumerated 36 binary swap-equivariant structural pair kernels (G36) on
  K_n/C_n; it reported many static/frozen/noisy regimes and no
  self-maintenance/accumulation. Our 9 training rules are a subset of G36 plus
  `noisy_stay`; the two random heldout structural kernels are sampled from the
  remaining G36 pool. This run is a preregistered blinded discovery benchmark
  with heldout families, nulls, matched controls and sensitivity—not a novel
  discovery of those dynamics.
- Round 1 synthesis `notes/spontaneous_organization/SYNTHESIS_ROUND1.md` §6 and
  `claims.tsv` SO-R1-02 record that no preregistered blinded homogeneous
  discovery-world run existed in Round 1; this experiment addresses that gap
  within its declared finite scope.
- `notes/spontaneous_organization/protocol.md` §1-§8 supplied the role
  separation, preregistration, calibration-vs-discovery, controls, negative
  examples, measurement-sensitivity, trajectories/SVG and exact-reporting
  conventions followed here (with the explicit single-agent procedural-blinding
  limitation recorded in results/manifest).
