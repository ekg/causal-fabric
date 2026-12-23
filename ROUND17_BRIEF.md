# Round 17 — Beyond bipartite information (tensor geometry of intrinsic computational complexity)

Active goal: `my00tti9-z7em1j`. This round asks whether the complete collection
of labeled bipartition singular-value spectra of a tensor determines its
geometric tensor prices, and whether genuinely multipartite structure invisible
to every bipartite observation imposes provable constraints on computational
geometry and realization cost. Cellular-automaton spacetime is the principal
exact laboratory.

## First: complete and correct Round 16 (`report_round16.md`, `experiments/round16_*`, `sources/round16_*`, adversarial reviews)

1. **Conjecture F:** independently verify or refute every step of the proposed
   difference-body + convex-union support-function proof:
   `f(T)+f(-T)=f(T+(-T))=|u|+|v|+|v-u|=perimeter(T)`, triangle bound summing to
   force `f(T)=f(-T)=perimeter(T)/2`, convex-union support identity
   `h_A+h_B=h_K+h_D` / `A+B=K+D`, triangulation induction, and Hausdorff
   continuity extension. Prove the minimum-support-function identity carefully.
   Formalize in Lean where feasible; identify weakest sufficient hypotheses;
   determine whether planar-subspace restrictions/triangle bounds generalize to
   higher-dimensional convex bodies and force the relevant higher-dimensional
   spectral geometry; audit classical convex valuation/mixed-volume/support-
   function/cosine-transform priority; distinguish geometric characterization
   from existence of genuine tensor spectral points.
2. **Correct the `d=25` overclaim everywhere:** `d^3>27(d-1)^2` is only a
   sufficient inequality for the Round-16 upper bound, with exact threshold
   d=25 for that inequality; it does not prove the actual first tensor-price
   separation threshold. Correct every claim/theorem/report/spec/ledger entry
   and investigate the actual threshold, including d=3 where normalized
   bipartite spectra coincide.
3. **Correct entropy statements:** for d=2, `U_2` has normalized squared
   Schmidt spectrum `(1/3,2/3)` with entropy ~0.918296 bits < 1 bit of `Y_2`;
   uniform spectra maximize entropy at fixed dimension; audit all remaining
   entropy comparisons/normalization.
4. **Audit functional classification:** reconcile arbitrary continuous
   Minkowski-additive functionals with the stronger monotonicity/support-
   function-span Lipschitz assumptions in the underlying proof; determine
   exactly when a signed Radon measure representation follows; never weaken
   hypotheses silently.

## Central Round-17 problem

For nonzero complex tensors `T,S ∈ V_1⊗…⊗V_n` with identical labeled local
dimensions, define `ρ_A(T)=Tr_{A^c}|T><T|/<T,T>` and complete labeled
bipartition spectral profile `B(T)=(Spec ρ_A(T))_{∅≠A⊊[n]}` including
multiplicities, zero eigenvalues, and labeled-cut identity. Determine whether
`B(T)=B(S)` implies `P_X(T;x_1,…,x_n)=P_X(S;x_1,…,x_n)` for every admissible
geometric tensor price, placement and geometry. Principal positive target:
`B(T)=B(S)` and `P_X(T)≠P_X(S)`, specifying construction of `P_X`, existence
theorem, field, and transformation preorder; unconditional first, conditional
with explicit dependencies preserved.

### Levels I–V

- **I Exact structural:** identical complete bipartition spectra, different
  tensor rank/border rank/subrank/orbit closures/restriction relations/network
  realization cost.
- **II Asymptotic:** differences surviving powers and asymptotically
  negligible overhead in asymptotic rank/subrank/restriction rates/genuine
  asymptotic-spectrum points.
- **III Geometric:** difference under a genuine geometric tensor price;
  Euclidean vs curved/branching/CAT(0)/graph geometry.
- **IV Intrinsic:** identical maximally mixed single-party marginals and every
  labeled bipartition spectrum; no local-invertible explanation; robust under
  port relabeling/geometric symmetries; extensive scaling; genuinely
  multipartite connected nonfactorizable structure.
- **V Computational spacetime:** natural CA/translationally invariant local
  dynamics realizing the separation with an explicit resource consequence and
  proved causal bridge (never equate static restriction obstruction with
  causal complexity).

### Immediate candidate — audit first

`D_d=√(d-1)|000>+√2 Σ_{j=1}^{d-1}|jjj>` has one-party Gram matrices
`diag(d-1,2,…,2)`, matching `U_d=Σ_{j=1}^{d-1}(|0,j,j>+|j,0,j>+|j,j,0>)`.
Verify all hypotheses/normalizations/fields/preorders: `B(D_d)=B(U_d)`,
`D_d` locally invertible equivalent to `Y_d`, `P(D_d)=P(Y_d)`, and
`P_E(D_d)>P_E(U_d)` where the Round-16 Euclidean argument is valid. Record it,
then proceed immediately to stronger formulations (do not stop at the local
filtering loophole).

### Stronger targets

- Balanced representatives `ρ_i(T)=ρ_i(S)=I_{d_i}/d_i` at every party
  (GIT/Kempf–Ness/moment polytopes); can two balanced tensors with identical
  bipartition spectra have distinct geometric prices?
- Complete locally filtered spectral regions
  `M(T)=closure{B((A_1⊗…⊗A_n)T): A_i∈GL(V_i)}` and marginal projections;
  relation to entanglement polytopes, quantum functionals, asymptotic
  restriction; regularized tensor-power regions; which asymptotic-spectrum
  elements they determine.
- Connected four-or-more-party isospectral families with all nontrivial cuts
  matched (no independent product-factor padding).

### Directions

Small Coppersmith–Winograd tensors (identify U_d equivalence, rank/border/
asymptotic rank/subrank/tightness/support/quantum/laser/balanced d=3/ordinary-
sum tightness and prior literature); stabilizer/graph-state/CSS/linear-code/
matroid/perfect/holographic tensors and extension of cut-collapse; isospectral
families (marginal fibers, local-unitary/invertible invariants, AME, Latin
squares/orthogonal arrays/designs/group tensors/continuous deformations); new
geometric spectral functionals (axioms/additivity/multiplicativity/normalization/
monotonicity, convex duality, hierarchy beyond bipartite data, logarithmic vs
exponentiated conventions); inverse computational geometry lower bounds on
spatial dimension/range/communication volume/congestion/depth/spacetime
volume/memory/bond resources compared rigorously to cut/treewidth/branchwidth/
matroid/communication/tensor-network baselines; analytic infinite CA-spacetime
families with matched complete cut spectra but differing realization
geometries under blocking/coarse-graining/frame/boundary-port regrouping/
composition/reversible-irreversible dynamics.

## Standards

- Exact fields/rings (`R/Euclidean`, `Q`, `F_p`, `GF(2)`, number/cyclotomic
  fields), declared leg/basis ordering, restriction preorder `S≤T` iff
  `S=(⊗ local linear maps)T`, exact/border/asymptotic rank distinction,
  spectral points/support/quantum functionals, Euclidean mean-width
  normalization, arithmetic places/norms, CA rule/boundary/readout/gauge.
- Every claim declares field, definitions, quantifiers, hypotheses, asymptotic
  regime and exact caps; labels `proved`, `independently reproduced`,
  `numerically supported`, `conjectural`, `refuted`; exact symbolic/rational/
  algebraic arithmetic for central claims; floating point labelled support
  only; bounded scans never prove unbounded/asymptotic statements; preserve
  negative/obstruction/gap results; no quantum/SR/physics, agency/biological,
  physical-constant, completed-theory or unsupported priority overclaims.
- Source discipline: primary/current sources with exact URLs/versions/theorem
  numbers/hypotheses; separate established literature, independently
  reconstructed, conditional, and original; every research subagent has
  `web_search` available and coordinator verifies this at startup.
- Scientific quality: definition is not discovery; immediate consequences
  proportionate; verification volume is not importance; finite enumeration
  discovers conjectures/certifies finite witnesses only; identify constructions
  encoding conclusions in assumptions; upper bound cannot establish exact
  threshold without matching lower bound; retain restrictions in summaries;
  failed search is not impossibility; formalizing a known theorem is not
  novelty; externally conditional results stay conditional; sustained failure
  permitted and preserved with sharpened questions/obstructions.
- Swarm: isolated worktree lanes owning only listed paths; commit owned files;
  after first wave concentrate on strongest unresolved obstruction; avoid lanes
  merely for utilization; independent proof/disproof efforts; adversarial
  simplest-explanation audit before promoting any result.

## Deliverables (experimental lanes)

Deterministic exact core + `run_all.py` writing `data/results.json`, canonical
`manifest.json` (`results_file`, `results_sha256`, `results_bytes`,
`source_sha256`, `command`, `test_command`, `lane`, `parameters`/caps),
`notes.md`, exact 9-column `claims.tsv` (`id claim status evidence source
assumptions strongest_objection owner round`), passing
`tests/test_<lane>.py`; manifest hashes match committed files; deterministic
rerun; clean commit on branch; report branch/commit/changed files/tests/key
mathematical results/gaps/open risks.
