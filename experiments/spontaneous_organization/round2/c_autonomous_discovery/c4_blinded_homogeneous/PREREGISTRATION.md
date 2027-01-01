# C4 — Preregistered blinded homogeneous discovery (Round 2, Program C)

**Protocol version:** C4-R2-1.0. **Written (UTC):** 2027-01-01T08:04:59Z, before
world generation and before any query truth reveal. Machine-readable plan:
`prereg.json`. Roles: single `research-worker` operating functionally separated
`generate.py` / `observer.py` / `evaluate.py` (procedural blinding, not
independent human teams). No audit loop; validation only checks implementation
contracts.

## Orientation record (AGENTS.md)

1. **Question from DIRECTION.md.** Round 1 concluded that no preregistered,
   blinded, homogeneous, rootless, target-free discovery-world run existed
   (`SYNTHESIS_ROUND1.md` §6; `claims.tsv` SO-R1-02). This run asks whether a
   blind observer given only bounded exact behavior of homogeneous pair-event
   worlds can discover persistent non-consensus organization and transfer to
   held-out rule and topology families beyond null and matched-resource
   baselines. It addresses the orientation's "blinded discovery of organization
   without encoding its shape" and only the typical recurrent-organization
   level—not repair, self-maintenance or unbounded accumulation.
2. **Alternatives and assumptions.** Apparent discovery may be explained by
   majority base rates, supplied topology degree/action counts, initial active
   count, target-definition choice, horizon truncation, static frozen patterns,
   noisy active support, or label leakage. We separate supplied potential
   connectivity `E` from active dynamics; keep rules uniform and
   swap-equivariant with no roots, site indices, degrees, roles, encoded target
   or structure-installation action; randomize public site/action labels; and
   compare seven explicit organization targets, random-reset and static
   matched controls, label-shuffled learners, and exact public-observation
   ambiguity groups.
3. **Advance, boundary, failure.** Advance is an exact finite blinded benchmark
   with generator/observer/evaluator separation, preregistered pass/fail and
   sensitivity rules, held-out families, and compatible-set ambiguity. Boundary
   results include static/noisy/consensus worlds counted by a broad `ACTIVE`
   definition, horizon-dependent ambiguity, and topology/rule shift failures.
   Failure is declaring discovery from a scalar, from static/noisy behavior, or
   from a target that merely restates a public table property without surviving
   nulls and controls. H1 may fail or abstain; exact negatives are retained.
4. **Avoiding count/checklist progress.** The experiment is one conceptual test
   of blind discoverability and definition sensitivity in homogeneous worlds.
   Artifact counts, test counts and tamper checks are only scaffolding. No
   theorem/claim count is treated as progress; no physical lift is claimed.
5. **Unresolved/redirection.** Finite `n<=6`, two initial conditions, binary
   states, uniform edge selection, no decay/repair; public observation is
   bounded to depth `L<=3`. Whether organization discovered here is necessary
   for continued existence, self-maintaining under damage, generative beyond
   finite recurrence, or invariant under alternative event measures remains
   open and should redirect later programs.

## Registered design (summary; authoritative fields in `prereg.json`)

- **Worlds.** `U=(n,E,K,x0)`, `n in {4,5,6}`, binary sites, one swap-equivariant
  uniform pair kernel, supplied connected edge set, uniform event selection over
  `m=|E|`. No decay, damage, intervention or structure installation.
- **Train (108).** 9 rules (8 deterministic + `noisy_stay`) x
  `{cycle,complete}` x `n{4,5,6}` x `{allzero,one_active}`. Public training
  observations plus all seven target labels.
- **Held-out queries (216).** Axis A rule-shift (6 heldout rules on train
  topologies, 72 worlds); axis B topology-shift (6 train rules on
  `{path,star}` x n4-6 and `{grid2x3,K33}` at n6, 96 worlds); axis C both-shift
  (3 heldout rules on heldout topologies, 48 worlds). Held-out rules:
  `voter`, `split`, `biased_voter`, `noisy_copy1`, plus two seeded random
  structural kernels. Query truth sealed.
- **Matched nulls (432).** For every query, same `n,E,x0,m` with
  `random_reset` and `static_identity` kernels; public observations released,
  truth sealed.
- **Public data.** Horizon `L`: exact outcome distributions for every action
  from states reachable in `<L` events, plus states within `<=L`; action and site
  labels randomized per world; no rule/topology/edge/truth labels. Primary
  `L=2`, sensitivity `L in {1,2,3}`; separate public directories per horizon.
- **Targets (exact full-chain terminal SCCs from `x0`).** Primary `DYN`: exists
  reachable terminal SCC of size >1 all of whose states are mixed. Secondary:
  `FROZEN`, `PN`, `CORE`, `ACTIVE`, `GEN_INC`, `GEN_UNIFORM`.
- **Observer.** Stdlib-only; 16 permutation/action-invariant public features;
  greedy CART depth-2 threshold tree per target/horizon trained on the 108
  public train worlds; leaf tie = abstain; baselines majority and depth-1 stump;
  20 label-shuffled trees committed before reveal.
- **Primary decision rule (H1).** On `DYN`, `L=2`, all 216 queries: pass iff
  accuracy >= majority accuracy + 0.10 and balanced accuracy >= 0.60, provided
  each class has >=10 worlds; fail otherwise; abstain if either class <10.
- **Other preregistered hypotheses.** H2 axis accuracy ordering; H3 null
  truth/prediction behavior and label-shuffle null <= majority; H4 canonical
  public-observation opposite-label collision at L=2 and L1>=L2; H5 target
  non-identity/ACTIVE-vs-DYN divergence and horizon sensitivity.
- **Procedural blinding.** Generator writes public and sealed hidden separately.
  Observer reads one public horizon directory only and writes
  `predictions.json` + SHA256 `commitment.json`. Only after commitment does
  `reveal.py` copy hidden truth to `data/revealed/`; evaluator verifies hashes
  and scores everything. Single agent holds scripts; labelled
  blinded-procedural, not independent replication.
- **Trajectories/visualization.** Every query/null world retains exact shortest
  positive-probability witness paths to every reachable terminal SCC (all
  outcomes, not success-only). Frozen evaluator writes accessible SVG panels
  and hash-checked `visualizations/metadata.json`.
- **Literature anchors (primary sources consulted).** Aldous & Fill,
  *Reversible Markov Chains and Random Walks on Graphs*, Ch. 14 §§14.3-14.4
  (voter model consensus and antivoter Prop. 14.19; read online); Clifford &
  Sudbury, *Biometrika* 60(3):581-588 (1973), DOI 10.1093/biomet/60.3.581
  (metadata/abstract only; OUP full text blocked); Angluin, Aspnes, Eisenstat,
  Ruppert, "The computational power of population protocols",
  arXiv:cs/0608084 (abstract read); Yamashita & Kameda, "Computing on anonymous
  networks, Part I," IEEE TPDS 7(1):69-89 (1996) (PDF read: symmetry/view
  limits); Siepe et al. (2024), ADEMP-PreReg, DOI 10.1037/met0000695
  (template/README read). These are prior art/anchors, not results of this run.

## Honest qualifications fixed before results

- No novelty claim for pair dynamics, voter/anti-voter, population protocols or
  anonymous-network symmetry. The contribution is the preregistered finite
  benchmark, controls, ambiguity and sensitivity analysis.
- `DYN`/`PN` are operational recurrent-class predicates, not an ontology of
  organization; `ACTIVE` is deliberately broad and expected to overcount
  consensus/noise/static worlds.
- Finite scope only; supplied connectivity only; no damage/repair/generativity
  from nothing claim; no physical/quantum/gravity lift.
