# Round-18 research brief: irreducible structure invisible to bipartite information

Goal id: `my0rmxio-n1hkoc`. Base commit: `a660db8` (Round-17 Wave-9 complete).

## Research objective

Run a sustained, multi-wave program (eight-hour minimum horizon; automatic
continuation, no premature completion while productive avenues remain) to
develop the irreducible computational/geometric structure of cellular
spacetime invisible to complete bipartite information. Treat these as
independent campaigns, not simultaneous mandatory deliverables; substantive
independently verified theorems, constructions, counterexamples, sharp bounds,
equivalences and rigorous impossibility results all count as advances.

1. **Coherent tensor extraction / immediate Pauli single-copy target.**
   Independently attack and verify or refute the proposed proof of
   `Q(T_pauli)=2` using the slice space equivalent to `M_2(C)⊗I_2` and the
   rank-3 diagonal-restriction compression case analysis. Also pursue
   `Q~(T_pauli)>9/2^{4/3}` and `Q~(T_trivial)>9/2^{4/3}`. Sufficient finite
   witness targets for powers 2/3/4/5 are diagonal subranks
   `13/46/163/582`; attack via algebraic constructions, structured coherent
   basis changes, representation theory, numerical optimization followed by
   exact reconstruction, and degenerations.
2. **Algebraic separation.** Find connected balanced tensors with identical
   complete bipartite spectra but distinct asymptotic restriction classes;
   study the Pauli pair `C^4` vs `M_2(C)` and generalize across finite groups,
   projective representations, cocycles and twisted group algebras. Ask
   whether noncommutativity itself creates a measurable resource cost.
3. **New tensor geometry.** Construct monotones/geometric invariants/spectral
   points detecting information invisible to entropy/flattening: noncommutative
   operator algebras of tensor slices, simultaneous compression geometry,
   commutator/polynomial-identity constraints, invariant theory under tensor
   powers, sheaves/incidence geometry of low-rank slice loci, matroids from
   contraction families, regularized geometric invariants and duality. Verify
   monotonicity and composition laws exactly; a valid new spectral point or a
   rigorous no-go is high-value.
4. **Cellular spacetime.** Construct physically local cellular processes with
   identical boundary information spectra and provably different realization
   costs (minimum depth, communication volume, spacetime volume, persistent
   memory, interaction range, cost under composition/repeated execution),
   across reversible/linear/nonlinear/partitioned CA, finite-state transducers
   and tensor-network realizations; seek an extensive separation theorem or a
   rigorous scoped no-go/resource bridge. Never identify static obstruction
   with causal complexity without a bridge.
5. **Matrix multiplication connection.** Small independent subgroup may pursue
   `omega>2` (never claim without proof), and investigate whether geometric
   separation can be decoupled from `omega>2` by changing tensor family, party
   count, admissible geometry or resource model; rigorous equivalences between
   physical realization questions and algebraic complexity conjectures are
   valuable.
6. **Independent heterodox audit.** A standing independent agent continuously
   challenges whether the program asks the wrong question, tests definitions/
   assumptions/scope, seeks simplest established-math explanations and
   counterexamples, and independently verifies promoted claims and primary
   provenance.

## Mandatory discipline

- Each lane owns only `experiments/round18_<lane>/**` and
  `tests/test_round18_<lane>.py`; read sibling lanes only as committed text
  (`notes.md`, `claims.tsv`, `data/results.json`), never import or edit them.
- Declare field/ring, definitions, quantifiers, hypotheses, asymptotic regime,
  exact computational caps and status (`proved`, `independently reproduced`,
  `conjectural`, `refuted`, or explicit open/conditional) in every claim.
- Central arithmetic exact: `Fraction`, `Q(i)/cyclotomic`, finite fields,
  integer matrices/symbolic identities; floats/numpy/scipy only labelled
  exploration and never lane evidence. Bounded scans certify finite facts only;
  no finite search promoted to an asymptotic theorem.
- Primary sources fetched with `web_search`/`fetch_content` before assertions:
  exact URLs, versions/DOIs, theorem/lemma numbers, quote hashes; record
  collisions/unrefereed/preprint caveats.
- Every research worker must have `web_search` enabled (agent
  `round18-worker` exposes it); verify and record startup response ids.
- Independent adversarial proof/source/novelty audit is required before
  promoting a result; preserve all negative/obstruction/gap/no-go findings and
  open problems; no unsupported priority/novelty overclaims; no quantum/SR/
  physics, biological/agency or completed-theory claims.
- Lane-local runner and pytest only; do not run full `tests/`, large exact
  charpolys or unbounded scans inside lanes. Coordinator handles integration,
  claims/manifests rebuild, `REPRO_JOBS=16 bash tools/reproduce.sh --quick`,
  docs and pushes to `origin/main`.
- Follow mathematical opportunity across campaigns; when a route hits a barrier,
  establish its precise scope and redirect rather than declaring impossibility.

## Coordination

- Coordinator registers each lane prefix in `tools/build_claims.py`, adds
  `tools/reproduce.sh` runner lines, runs independent wave audits, refreshes
  docs/manuscripts and pushes clean commits.
- Suggested Wave-1 lanes: `q2_proof`, `q2_adv`, `coherent_construction`,
  `coherent_obstruction`, `algebraic_sep`, `geometry_monotones`,
  `geometry_compression`, `ca_spacetime`, `ca_bridge`, `mm_connection`,
  `heterodox`. Additional lanes/audits are added after results or when a
  genuinely independent direction appears.
