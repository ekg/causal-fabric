# Lane D — Tensor geometry and information organization (Dialectic II, Stage 1)

Baseline: `a60a979`. Scope: stage-1 research direction memo only; no new
certified claim. Labels used: proved / certified finite / supported / open /
prior art. All repo references are read-only; exact arithmetic only.

## 1. Exact links between admissible tensor factorizations and causal architecture

Keep four objects separate: (i) static behavior tensor `T` on boundary ports;
(ii) causal presentation `P` (components, local states, support families,
guards, transition tables, reachability); (iii) resources `ρ(P)`; (iv) static
invariants `I(T)`. Discreteness of links:

1. **Flattening rank = mandatory bond dimension.** For any tensor network with
   bond dimensions `e_f` on factor edges, any cut `B|L\B` satisfies
   `rank(flatten_B T) ≤ ∏_{f∈δ(B)} e_f`. Thus a bounding bond dimension lower-
   bounds every cut. Fixed-order MPS/TT with contiguous cuts is tight: minimal
   bond ranks equal exact flattening ranks (repo baseline). For linear support
   codes `C_F`, `rank_Q(flatten_B)=2^{λ_M(B)}` with matroid connectivity
   `λ_M(B)=r_M(B)+r_M(L\B)-r_M(L)`; graph states give cut-rank
   `ρ_G(B)=rank_F2 A[B,L\B]=log2 Schmidt rank`. This link is **proved/certified**
   for linear codes and graph states, but it is a lower bound, not a realization
   theorem for constrained causal networks.
2. **Branch/tree decomposition = contraction geometry.** Minimizing worst cut
   over contraction orders gives treewidth/branchwidth-type widths; treewidth
   `tw` gives `T^{O(1)} exp(O(tw))` simulation (Markov–Shi), branchwidth gives
   `Ω(n^{bw(P)})` arithmetic lower bounds for multilinear maps (Austrin–Kaski–
   Kubjas), and edge congestion is within a constant of branchwidth of a line
   graph (O'Gorman). A causal architecture graph is **directed/time-respecting**
   with declared action participants; ordinary contraction width bounds space/
   communication but not causal radius, memory distribution, or update order.
3. **Communication = rank/rectangle/partition geometry.** Deterministic
   communication `D(f) ≥ log2 rank(M_f)`; one-way deterministic CC is exactly
   `ceil(log2 #distinct rows)`; nondeterministic CC is governed by rectangle
   covers, and partition bound/nonnegative rank give stronger LP/LR lower bounds
   (Jain–Klauck; Faenza–Fiorini). For a cut bond of dimension `D`, any protocol
   message must have at least `D` values. Local support intersections in
   Round-32 are precisely the marginal projections that lose the conditioned
   joint residual relation.
4. **Fiber indicator tensors = relational factorization.** For reachable fiber
   `E_q ⊆ ∏_i S_i`, its indicator tensor has Boolean/nonnegative rank 1 iff
   `E_q` is a Cartesian box `∏_i π_i(E_q)`. Round-33 proves `box(E_q)=E_q` iff
   `s∈E_q ↔ ∀i ∃t∈E_q: t_i=s_i` (join dependency `⋈[Q S_1...S_k]`), with
   `r`-wise closure hierarchy `E⊆J_2⊆J_1` and parity family `E_k` having loss
   `2^{k-1}` for every `r<k` and exact depth `k`. This is a **static relational
   factorization** condition; operational losslessness additionally requires
   transition/guard/reachability equations (Round-34).
5. **Lossless join / acyclic hypergraph / running intersection.** The product
   factorization above is the finite-relation specialization of classical
   lossless join and acyclic database schemes: acyclic hypergraphs admit join
   trees; non-box fibers are corner/gluing obstructions. Round-32 certifies that
   marginal intersection is not the conditioned relation: `q=5` fiber is the
   L-shape `{(1,1),(1,2),(2,1)}` (loss 1, Boolean rank 2), and local pair `(2,2)`
   has marginal intersection `{5,6}` but realized residual `6` only.
6. **Entropy/matroid constraints are outer relaxations.** For uniform linear
   codes, entropy equals matroid connectivity; for general sources entropy is a
   polymatroid satisfying Ingleton-type linear rank inequalities (representable
   matroids) and non-Shannon inequalities (Zhang–Yeung; Matúš non-polyhedrality
   for `n≥4`). Vámos is neither representable nor almost entropic; matroidal
   networks show non-Shannon capacity effects (Dougherty–Freiling–Zeger). But
   entropy functions of per-residual observations do not encode successor
   relations: TA-P2 finds Round-32's static shadow Ingleton/ZY-satisfying while
   TA-P2c/round33/34 show memory gaps `SSR 5 < operational 6 < lossless 9`.
7. **Multi-time process tensor is the strongest static object.** Process tensors
   and combs (Pollock et al.; Chiribella–D'Ariano–Perinotti) carry multi-time
   rank structure; causal order becomes a labeling/factorization choice, with
   indefinite-order fibers (Oreshkov–Costa–Brukner). This is the natural tensor
   home for "temporal geometry", not a single snapshots' cut ranks.

## 2. Hypotheses to make geometric necessity meaningful

- **H1 (bounded resources block serialization/centralization).** Fix local
  dimension/state bound, bounded action participation/degree, and bounded causal
  dilation; then cut-rank/branchwidth lower bounds force growing separator,
  communication, volume, or dimension. Without such bounds a 2D CA can be
  serialized into 1D (with overhead), and centralization makes geometry
  unnecessary. Necessity is always relative to these bounds.
- **H2 (bundling discipline).** Either fix and charge the interface grouping, or
  require invariants under arbitrary port rebundling `S_n × GL`. Round-5B shows
  all free rebundling collapses cut-rank/CP-rank gaps (singleton peel; Rule
  90/102 become port-permutation equivalent); TA-P1 shows equal mask weight/read
  count at `n=5` yet radius `1` vs `2`. Geometry of wiring, not amount, can
  survive only under a declared frame.
- **H3 (simultaneous local compatibility).** Require one local-state family to
  realize all residuals, actions and observations simultaneously with bounded
  local memory. Projection loss `L_r`/Boolean rank measures incompatibility.
  Round-32/34 gives an exact finite case where unrestricted correlated memory
  `(3,3)` and lossless product memory `(6,3)/(3,6)` differ by `+3` states; a
  growing family would make organizational necessity extensive.
- **H4 (dynamics is part of the contract).** Require exact transition tables,
  reachability, and multi-time behavior. Static cut ranks/entropies are blind to
  successors; without H4 the SSRt relaxation undercounts (`5` vs operational
  `6`). With H4, causal order becomes testable as factorization fiber.
- **H5 (asymptotic families, not scans).** Geometric necessity requires an
  infinite family with growing extensive separation, matched constructions and
  lower bounds, and kept-separate exact/border/asymptotic rank. A finite
  counterexample settles a universal claim but a small-size fit is not an
  exponent.
- **H6 (stop rule / no repackaged baseline).** If a claimed "new geometric
  price" is algebraically determined by flattening ranks, class counts, or
  matroid connectivity (e.g. Round-16 Euclidean cut-span collapse on shared
  labels; tripod price `s_A+s_B+s_C-g/3`), record the determinacy and do not
  benchmark it as an independent predictor.
- **H7 (explicit spatial/temporal assumptions).** Do not assume a global grid,
  synchronous clock, or preferred foliation. Label geometry as supplied by
  presentation, recoverable, necessary under H1–H4, or asymptotically emergent;
  charge synchronization/translation explicitly if declared.

## 3. Infinite-family and separation proposals

- **S1 — Round-32/34 L-shape lift family.** Construct two-component all-shared
  availability specs on `R=2m+1` residuals with all fibers boxes except one
  size-3 L-shape, tuned so unrestricted minimum stays low while lossless minimum
  grows with `m`. Exact synthesis for `m=1..4` (`R=7,9,11,13`) with declared
  caps; report unrestricted/lossless profiles, Boolean rank of fibers, and
  whether premium grows. Honest caveat: may fail or reduce to nonminimal
  presentations; either outcome is informative.
- **S2 — Parity/join-dependency family.** `E_k` even parity has Boolean rank
  `2^{k-1}`, loss `2^{k-1}` for every `r<k`, depth `k`. Round-33 parity networks
  have constant spec with lossless `(1,1)` and are nonminimal, so not yet a
  Pareto separation. Augment outputs/masks/actions so parity classes are
  residual-distinct; compare correlated network (small local states) vs lossless
  product memory for `k=3,4,5` exactly. Goal: exponential lossless-vs-correlated
  separation, or proof that spec constraints force both to grow alike.
- **S3 — Matroid-duality no-go family.** Rule-150 `p/q` pairs on `Z_n`
  (`3∤n`): `C_q=C_p^⊥`, so all labeled cut spectra/`λ` coincide for all `n`;
  all GL-invariant/asymptotic spectral points also coincide, yet fixed-layout
  radius `1` vs `floor((n-1)/2)`, layout-invariant `ρ_circ` `1` vs
  `floor((n-1)/3)` (separation at `n=7`), `Ω` `3n` vs `Θ(n²)`, streaming memory
  `4` vs `2^{2floor((n-1)/2)}`. Purpose: prove static tensor invariants are
  blind to a family of causal costs; also test whether rank-width/branchwidth of
  the cut function is duality-invariant. Caveats: keep GF(2) support vs Q
  flat-spectrum levels separate; `n=5` `ρ_circ` ties.
- **S4 — Boolean/communication rank family.** Use relations with high
  Boolean/nonnegative rank or rectangle/partition complexity but bounded
  marginal projections (parity, disjointness, fooling-set matrices, IP-like
  constructions); test exact small instances against causal memory and lossless
  box covers. Prior art: Boolean/nonnegative rank vs communication is classical,
  not a new theory; the new question is causal-synthesis relevance.
- **S5 — 1D vs 2D tensor branchwidth.** For small 2D/1D blocks (`2×2`, `2×3`,
  `3×3` cells, `t` steps) compute exact flattening ranks on all cuts and the
  minimum branchwidth over factorizations; compare a 2D-local decomposition with
  any 1D ordering. Under H1 (bounded dilation/local state) a growing separator
  width is necessary; unbounded dilation serializes. Check port-rebundling
  invariance before claiming dimension.
- **S6 — Ingleton/non-Shannon causal embedding.** Embed the Round-19 8-point
  Ingleton-violating class-count partition (or Vámos) into an availability spec;
  compute exact Shannon vs Zhang–Yeung/Makarychev–Makarychev LP bounds and exact
  operational minima. Prior art says non-Shannon can tighten causal entropic
  outer bounds (Weilenmann–Colbeck) but not always; TA-P2 warns the certified
  Round-32 shadow is silent and class-count units are not entropy units.
- **S7 — Process-tensor order fiber.** Enumerate classical `K=2,3`-slot process
  tables and all definite-order factorizations; compare order fibers with tensor
  rank across slot cuts. Smallest table with empty definite order vs nonempty
  indefinite/mixed order gives an algebraic "architecture from factorization"
  separation; distinct from metric geometry and not a physical claim.

## 4. Proposed concrete finite calculations

- **C1 (exact Boolean rank / box covers).** For every reachable fiber in the
  Round-32 witness and Round-34 unrestricted/lossless witnesses, compute exact
  Boolean/nonnegative rank, minimal box cover, `r`-wise closure losses and
  minimal star sizes; verify `q=5` L-shape rank 2; compare with state premium.
- **C2 (spec census).** Enumerate small two-component all-shared-action specs
  (declared cap, e.g. `R≤4, A≤3`) and tabulate exact
  `(min_unrestricted, min_lossless, max Boolean rank, max projection loss,
  max decomposable depth)`; find smallest premium `≥2/≥3` and any avoiding
  L-shape/large-Boolean-rank pattern. Deterministic exact search; record caps.
- **C3 (lift family exact synthesis).** Run Round-34's complete transition search
  and necessary-lossless filters on `R=9,11,13` lift specs (profile caps set
  explicitly); report witnesses/exclusion certificates; no scan to theorem.
- **C4 (duality vs widths).** Compute exact rank-width/branchwidth of the
  cut-rank function for Rule-150 `p/q` at `n=5,7,9` (if exhaustive ternary-tree
  feasible) and check equality under `p↔q`; compare to `ρ`, `ρ_circ`, `Ω`.
- **C5 (small 2D CA ranks).** Exact GF(2)/Q flattening ranks and optimal
  branchwidth lower bounds for small 2D grid blocks and 1D orderings; compare to
  exact contiguous MPO baseline and port-rebundled variants.
- **C6 (entropy LP with dynamics).** Exact rational LP over Shannon cone on
  Round-32 static shadow (TA-P2 already reports no ZY/Ingleton violations) and
  on a version adding successor indicators; then add Zhang–Yeung and
  Makarychev–Makarychev inequalities. Report whether any bound strictly
  increases vs exact operational minima; include exact `Fraction` certificates.
- **C7 (relation communication table).** For `E_3,E_4` parity and Round-32
  `E_5`, compute exact deterministic one-way CC (`#distinct rows`), `rank`
  lower bound, nondeterministic rectangle cover/partition number, and nonnegative
  rank; align columns with box-cover lossless factorization.
- **C8 (classical process tensors).** Enumerate `K=2,3` binary deterministic
  tables; exact order-fiber histogram and tensor ranks across slot cuts.

## 5. Findings

- Two distinguishable tensor geometries coexist in the repo: **linear/matroid
  cut-rank geometry** (flat spectra, duality, exact rank identities) and
  **relational fiber geometry** (lossless join/box criterion, projection loss,
  Boolean rank). Neither subsumes the other; static cut data does not see the
  Round-32 fiber loss, and fiber data does not see the Rule-150 wiring radius.
- **Static tensor invariants are blind to causal architecture in certified
  cases.** Rule-150 duality matches all labeled cut spectra (and all GL-invariant
  spectral points) while radius/communication/streaming memory diverge; the
  Round-32 entropic shadow is Ingleton/ZY-satisfying while memory gaps are
  dynamical (`SSR 5`, operational `6`, lossless `9`).
- **Round-32/34 is an exact finite organizational separation, not yet
  geometric.** Unrestricted min total 6 at `(3,3)`; lossless min total 9 at
  `(6,3)/(3,6)`; premium `+3` states, `+1` bit, `+21` table entries, `+84` table
  bits; `{3,4,5}²` exhausted with zero filtered lossless layouts and Lean
  necessary filters. It separates correlated fibers from rank-1 box
  factorizations, not 1D from 2D geometry.
- **Unbounded loss exists but not yet extensive Pareto memory premium.** Parity
  `E_k` loss `2^{k-1}` and diagonal `(m,m)` loss `m²−m` are certified; the
  constant/trivial specs make those presentations nonminimal, so a genuine
  growing memory separation needs an augmented nontrivial family (S1/S2).
- **Classical baselines dominate naive bounds.** Flattening rank, treewidth/
  branchwidth, log-rank/rectangle/partition bounds and lossless-join theory
  already supply exact lower bounds; causal novelty must live in constrained
  layered/local-memory/multi-time factorizations.
- **Entropy/non-Shannon machinery is not currently load-bearing.** Round-32
  static data has class-count Ingleton violation (`216<240`, before/after in
  TA-P2) and 729/25650 submodularity failures in `log2` class-count units, but
  zero entropic Ingleton/ZY violations; entropy remains a relaxation, not a
  characterization.

## 6. Surprises

- The Round-32 `q=5` L-shape has static loss only 1, yet the operational
  lossless premium is `+3` states total (`+3/+0` or `+0/+3`); static SSR minimum
  `(2,3)` total 5 drops to `(3,3)` total 6 with step dynamics, then `(6,3)` total
  9 with losslessness. Layer-by-layer destruction is sharp.
- The entropic shadow of the certified witness is almost degenerate: only 3
  informative variables, `H = log2 7 − 4/7`, 0 Ingleton/ZY violations; all
  decisive structure is in the step table/correlated fibers.
- Inversion is matroid duality (`C_q=C_p^⊥`) giving an all-`n` one-line proof of
  complete binary cut blindness, yet the three-way GHZ count `g` and wiring
  radius differ; GHZ² vs Bell triangle share every block/cut rank (`4,4,4`,
  `6,6,6`) but `g=2` vs `0`.
- At `n=5`, the Rule-150 pair has equal mask weight (3) and equal per-cell reads
  (15) while fixed-layout radius is `1` vs `2`: geometry of wiring, not amount.
- Round-5B's port-rebundling collapse means some apparent "geometry" gaps are
  labeling artifacts; this complements, rather than contradicts, the certified
  Round-32 correlation premium.

## 7. Open questions

- Does an infinite family with an extensive lossless-vs-correlated memory premium
  exist, and is minimal lossless profile characterized by Boolean rank, box
  cover number, join-tree/hypertree width, or none of these?
- Can any bundling-invariant static tensor invariant determine a causal resource
  uniformly on a family, or is the fiber spread `Δ_I(ρ)` unbounded generally
  (a no-go for static tensor geometry)?
- Under the weakest bounded local-memory/communication/dilation assumptions,
  does cut-rank/branchwidth force a 2D (or higher) separator geometry, and
  which invariant detects dimension rather than volume?
- Can non-Shannon inequalities ever strictly raise exact operational memory
  lower bounds once transition structure/reachability is included? Find the
  smallest causal witness or certify impossibility for small `n`.
- Is there a canonical multi-time tensor (classical process tensor) whose
  factorization strata exactly correspond to causal architectures/orders, and
  what is the smallest order-fiber separation?
- Do exact, border and asymptotic tensor ranks produce distinct causal exponents
  on growing behavior families, or do presentation/port symmetries collapse them?
- Which of cut-rank, Boolean rank, branchwidth, partition bound, or entropy LP
  is the strongest baseline for a fair causal-resource comparison?

## 8. Prior-art honesty and novelty boundary

- **Prior art, not new here:** matroid connectivity and cut-rank (Oxley; Van den
  Nest et al.; Hein–Eisert–Briegel); rank-width=branchwidth of cut-rank (Oum;
  Oum–Seymour); treewidth/branchwidth contraction and multilinear-map bounds
  (Markov–Shi; O'Gorman; Austrin–Kaski–Kubjas; Jakes-Schauer et al.);
  deterministic/one-way/rectangle/partition communication bounds (Mehlhorn–
  Schmidt; Yao; Jain–Klauck); nonnegative rank vs communication (Faenza–Fiorini;
  Watson); lossless join/acyclic schemes/running intersection (Aho–Beeri–Ullman;
  Beeri–Fagin–Howard; Kask–Dechter et al.); Shannon cone, Ingleton, Zhang–Yeung,
  Matúš non-polyhedrality, Vámos, matroidal networks (Oxley; Ingleton; Zhang–
  Yeung; Matúš; DFZ); non-Shannon causal-strructure entropy constraints
  (Weilenmann–Colbeck; Chaves–Luft–Gross); sheaf contextuality (Abramsky–
  Brandenburger); process tensors/combs (Pollock et al.; Chiribella et al.;
  Oreshkov et al.); asymptotic tensor spectra (Strassen; Christandl–Vrana–
  Zuiddam) and tensor-network non-closure/area-law ansatz bounds (Landsberg–Qi–
  Ye; Barthel–Lu–Friesecke; Verstraete–Murg–Cirac; Eisert–Cramer–Plenio; Merbis–
  Bakker). None is claimed as a new theorem.
- **Repo-local certified contributions:** Round-32 counterexample; Round-33
  three-layer projection loss, `r`-wise closures, parity/diagonal loss families;
  Round-34 exact budget classification, Lean filters and `+3` correlation
  premium; Round-18/TA-P1 duality mechanism; TA-P2/P2c destruction accounting;
  Round-19 class-count Ingleton violation; Round-5B bundling collapse; Round-16
  cut-span collapse. These are finite/certified facts; do not extrapolate scans
  to all `n`, do not conflate fields or entropy/class-count units.
- **Literature method:** OpenAlex and arXiv metadata/abstract checks were run on
  2026-12-28 for tensor-network contraction/branchwidth, cut-rank/rank-width,
  communication complexity, non-Shannon/matroid entropy, marginal/lossless-join
  and causal-tensor topics. `web_search` was not available in this subagent; new
  2026 preprints found as leads (e.g. `arXiv:2603.12283`, `arXiv:2609.30066`)
  are not load-bearing and were not full-text audited.
- **No physics claim:** tensor-network/MERA/PEPS geometry and area laws are
  ansatz properties or conditional physics analogies, not derivations of
  physical spacetime. No new `ω` claim; `omega_F` remains symbolic.

## 9. Sources

**Repo (read-only):** `notes/round26_round32_counterexample_errata.md`;
`notes/round26_round32_round33_manuscript.md`;
`notes/round26_round32_round33_round34_manuscript.md`;
`notes/nstc_inaugural/stage2/approaches/information_organization.md` (TA-P1/P2/P2c);
`experiments/matroids/notes.md`, `experiments/geometry/notes.md`,
`experiments/round18_spectral_no_go3/notes.md`,
`experiments/round19_algebra/notes.md`,
`experiments/round16_arithmetic_geom/notes.md`,
`experiments/round16_separations/notes.md`,
`experiments/r5b_partition/notes.md`; `sources.md`; `sources/round17_sources.md`.

**External standards:** Oxley, *Matroid Theory* 2nd ed., DOI
10.1093/acprof:oso/9780198566946.001.0001; Hein–Eisert–Briegel,
arXiv:quant-ph/0307130; Van den Nest et al., arXiv:quant-ph/0608060; Oum,
JCTB 2005, DOI 10.1016/j.jctb.2005.03.003; Oum–Seymour, JCTB 2006, DOI
10.1016/j.jctb.2005.10.006; Markov–Shi, SIAM J. Comput. 2008, DOI
10.1137/050644756, arXiv:quant-ph/0511069; O'Gorman, TQC 2019, DOI
10.4230/LIPIcs.TQC.2019.10; Austrin–Kaski–Kubjas, TOCT 2022, DOI
10.4086/toc.2022.v018a016; Jakes-Schauer–Anekstein–Wocjan, arXiv:1908.11034;
Mehlhorn–Schmidt 1982 (standard log-rank lower bound; see Lovett,
arXiv:1403.8106); Yao 1979 rectangle-cover bound; Jain–Klauck, CCC 2010, DOI
10.1109/CCC.2010.31; Faenza–Fiorini, Math. Program. 2014, DOI
10.1007/s10107-014-0755-3; Watson, CJTCS 2016, DOI 10.4086/cjtcs.2016.002;
Zhang–Yeung, IEEE Trans. IT 1998, DOI 10.1109/18.681320; Matúš, ISIT 2007, DOI
10.1109/ISIT.2007.4557201, and TIT 2007, DOI 10.1109/TIT.2006.887090;
Ingleton 1971; Dougherty–Freiling–Zeger, IEEE Trans. IT 2007, DOI
10.1109/TIT.2007.896862; Abbe–Spirkl, Entropy 2019, DOI 10.3390/e21100948;
Weilenmann–Colbeck, Quantum 2018, DOI 10.22331/q-2018-03-14-57;
Chaves–Luft–Gross, New J. Phys. 2014, DOI 10.1088/1367-2630/16/4/043001;
Abramsky–Brandenburger, New J. Phys. 2011, DOI 10.1088/1367-2630/13/11/113036;
Beeri–Fagin–Howard 1977 / Aho–Beeri–Ullman 1979 / Beeri–Fagin–Howard 1983, DOI
10.1145/2402.322389; Kask–Dechter et al., Artif. Intell. 2005, DOI
10.1016/j.artint.2005.04.004; Pollock et al., PRA 2018, DOI
10.1103/PhysRevA.97.012127; Chiribella–D'Ariano–Perinotti, PRL 2008, DOI
10.1103/PhysRevLett.101.060401; Oreshkov–Costa–Brukner, Nat. Commun. 2012, DOI
10.1038/ncomms2076; Strassen, J. reine angew. Math. 1988, DOI
10.1515/crll.1988.384.102; Christandl–Vrana–Zuiddam, JAMS 2023, DOI
10.1090/jams/996; Landsberg–Qi–Ye, QIC 2012, DOI 10.26421/QIC12.3-4-12;
Barthel–Lu–Friesecke, Lett. Math. Phys. 2022, DOI 10.1007/s11005-022-01552-z;
Verstraete–Murg–Cirac, Adv. Phys. 2008, DOI 10.1080/14789940801912366;
Eisert–Cramer–Plenio, RMP 2010, DOI 10.1103/RevModPhys.82.277; Merbis–Bakker,
arXiv:2406.04895. Unreviewed leads only: arXiv:2603.12283, arXiv:2609.30066.
