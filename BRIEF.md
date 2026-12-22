# Full research brief

## Question

Treat a finite region of spacetime as a transducer. Forget its interior and retain the exact relation among ports on its boundary. How much of the interior can be replaced? Can two regions indistinguishable by every bipartite cut of a specified set of ports require different resources to realize? Can that difference survive composition, changes of frame, and increasing scale? Does it buy anything for prediction, simulation, observation or control?

Keep three questions distinct:

- **Structure.** Which dependencies are present, and which transformations preserve them?
- **Cost.** Under specified free operations, what resource must any realization consume? Exhibit an allowed construction as well as a lower bound whenever possible.
- **Use.** Does the invariant guide a concrete decision such as where to partition a simulator, what state to retain, or where to place a sensor? Compare with a strong inexpensive baseline.

The central bet is that multipartite dependence matters even when every cut looks identical. The strongest objection is that the distinction may come entirely from how we bundle the ports. Investigate both seriously.

## Calibration problem

Work over complex amplitudes, with Boolean dynamics computed over GF(2). On a periodic ring of three cells, group the initial and final bit at each site into one party. For one step define the unnormalized graph tensor

`T_F = sum_x |x_0,y_0>_A |x_1,y_1>_B |x_2,y_2>_C,  y = F(x)`.

Each party has dimension four. In this experiment a party may mix its input and output arbitrarily by an invertible linear transformation. This is a static equivalence and need not respect time.

Rule 170 has `y_i = x_(i+1)`. Reorder the legs. Every x occurs at two neighboring parties. This is a triangle of three independent equality pairs `E = |00> + |11>`, one per edge. It is the 2 by 2 matrix multiplication tensor up to local relabeling.

Rule 102 has `y_i = x_i XOR x_(i+1)`. The local permutation `(x_i,y_i) -> (x_i,y_i XOR x_i)` gives Rule 170. This is the stronger comparator for Rule 90.

Rule 90 has `y_i = x_(i-1) XOR x_(i+1)`. The same permutation gives `(x_i,p)` with `p = x_0 XOR x_1 XOR x_2` shared by everyone. Apply a Hadamard to each x register. The sum over x of parity p vanishes except when all three transformed bits equal a common b. The remaining sign is `(-1)^(pb)`. Cancel it at one party by a diagonal sign gate on `(b,p)`. Up to a nonzero scalar this is two copies of `G = |000> + |111>`.

Verify by explicit array equality using unnormalized integer Hadamards, including the scalar. Check the normalized Schmidt spectra for all three party cuts. Each has four equal nonzero squared Schmidt coefficients 1/4. Thus every such flattening has rank four and entropy two bits. The six ungrouped legs have more cuts. Never claim equality on those without testing. Under uniform classical inputs Rules 90 and 102 also have the same output distribution on this ring, uniform on even parity. Their maps differ by a cyclic permutation of the output ports. That fact is central.

## Scale it

Let `t = 2^k`, `N = 3t`, evolve t steps, partition into three consecutive blocks of t cells, pairing input and output at the same coordinates. With S the shift, over GF(2) the three iterates are `S^t`, `I + S^t` and `S^(-t) + S^t` by Frobenius. Each residue mod t contributes an independent copy of the three-site example. Prove or refute the resulting statements:

- All three party cuts have `log2 rank = 2t` and flat spectra.
- Rules 90 and 102 have output entropy `2t`.
- Their full maps differ by an output shift because `S^(3t) = I`.
- Rule 90 has exactly `2t` global GHZ bits in this normal form. Rule 102 has t pairs per edge. The cost to generate the latter from a shared diagonal tensor by arbitrary local linear maps is `log2 tensor rank`.
- In the many-copy limit the comparison should be `2 versus omega` per triple, with omega the matrix multiplication exponent. At t=1 check exact ranks 4 and 7 using established 2 by 2 results. Distinguish exact rank, border rank and asymptotic rank.

This example is extensive but factorizes. The ring circumference, time and three-party grouping were tuned. Do not present it as evidence for generic complexity, a new matrix multiplication algorithm or a lower bound on running a CA. Determine which conclusions follow from classical results alone.

Try to destroy the example immediately. Give output translations zero cost and recompute. Then charge for them using a specific nearest-neighbor wiring or causal model. Give an observer access separately to the past and future. Compare a fixed laboratory frame, the best moving frame and the worst frame. Which operational task makes a given choice appropriate? Can one find an extensive gap that survives optimization over translations and reflections, with no decomposition into repeated bounded-size triples in the original dependency graph? Make this the first open target.

## Mathematical background and source audit

Record exact versions, theorem numbers, fields, hypotheses, source URLs and formalization scope in `sources.md`. Start from primary papers, check corrections and independent expositions. Follow citations both ways. Do not infer a theorem from a headline or equate a formalized statement with every claim in the prose. If a dependency is inaccessible, keep that conclusion conditional and continue independent experiments.

### Matroids and information

For linear observations of uniform independent binary inputs, stack coefficient rows. Their GF(2) rank equals joint entropy in bits. Individual rows form a representable matroid. Closure means linear predictability, circuits are minimal dependencies, exchange permits optimal greedy basis selection. Multi-bit ports give a polymatroid. Entropy also obeys submodularity, but general entropy functions need not be matroid ranks. For nonlinear rules distinguish deterministic closure, entropy, local Boolean derivatives and exact global dependence. Test exchange explicitly before invoking it.

For a linear graph tensor indexed by a binary subspace C of dimension k, prove

`log2 rank(flattening U | V) = dim proj_U C + dim proj_V C - k`.

Group rows and columns by cosets of the subcodes supported on each side. Show the nonzero singular values coincide. This is the connectivity function of a represented matroid. For graph tensors use rows of `[I; F]` as observations. Scalar amplitudes here are complex even though support code is binary. Test the identity on all small linear cases. Avoid conflating ranks over the two fields.

The equal superposition on C is a stabilizer state. Use X generators from C and Z generators from its orthogonal complement. For a pure tripartite stabilizer state, local Clifford transformations decompose it into local factors, pairwise EPR pairs and GHZ triples. Read Bravyi, Fattal and Gottesman and Looi and Griffiths. Implement the candidate calculation after checking conventions:

`g = dim L - dim(L_hatA + L_hatB + L_hatC)`

`e_AB = (s_A + s_B - s_C - g)/2`

where L is the binary stabilizer generator space ignoring phases, L_hatA acts trivially on A, and s_A is log2 Schmidt rank. Use cyclic permutations for the other pairs. Validate nonnegative integral counts, reconstruct small states and test invariance under random local Cliffords. Ask whether g can be recovered from the full labeled matroid, from just block ranks, or from a cheap intersection formula. State precisely what is given. Three-party classification does not extend unchanged to four parties.

Warning about meaning: the XOR support tensor and GHZ are related by local Hadamards over complex numbers. Measuring in the original basis gives different classical entropy profiles. Keep classical probabilities, tensor amplitudes and allowed local operations separate.

### Tensor geometry

For tensors with corresponding parties, T restricts to U when `U = (tensor product of local linear maps) T`. A logarithmic price P should be additive under grouped tensor products and nonincreasing under restriction. A shared label of d values is the diagonal tensor `sum_j |j,...,j>`. Its price in relevant constructions scales with `log2 d`. A price inequality obstructs conversions; it need not give a protocol or physical energy.

Read OpenAI releases on Euclidean geometry in the asymptotic spectrum of tensors and formalization scope for family 379; Euclidean charts; arithmetic tensor geometry; simultaneous adelic comparison. Trace antecedents in Strassen's asymptotic spectrum, tensor restriction, graph tensors and quantum functionals. In Euclidean charts, one shared bit between two sites costs their distance. For multiple sites the diagonal cost is normalized mean width of their convex hull, half its perimeter in the plane. Inspect path, tree and grid techniques for transfer to spacetime networks.

The matrix multiplication exponent is nine fourths in the report. Audit the tripod construction and normalization, distinction between lower bound and matching algorithm, and precise scope of the Lean result. Keep results parameterized by omega.

Arithmetic tensor geometry and simultaneous adelic comparison address approximations at different places of a number field. Investigate only if a specific mixed approximation model arises. A Boolean CA alone gives no reason to invoke adelic machinery.

Important negative control: on the EPR/GHZ normal form, Euclidean price is exactly

`sum_{i<j} e_ij d_ij + g (d_AB+d_BC+d_CA)/2 = sum_{i<j} d_ij (s_i+s_j-s_k)/2`.

Thus changing Euclidean coordinates cannot distinguish the calibration pair. Prove this and explore extension to products of arbitrary shared labels using a projection or hyperplane cut integral. Identify where a proof stops for general tensors.

For the reported unit-arm tripod functional, verify pair price 2 and triple price 8/3 directly against the paper. If applicable the price becomes

`2 sum e_ij + (8/3) g = s_A + s_B + s_C - g/3`.

This predicts 6t versus 16t/3. Dividing by 8/3 converts to global shared-bit lower bounds. A tripod with its branch point has different geometry from an equilateral triangle of the same leaf distances. Explain extra structure required to select the functional. Do not assign a price to an arbitrary nonlinear tensor from the picture of its wires. On stabilizer triples the price here is a function of existing counts. Identify exactly what new operational conclusion it supplies beyond computing g.

### Automata and operational baselines

Read Merbis and Bakker, Operator entanglement growth quantifies complexity of cellular automata; Communication Complexity and Intrinsic Universality in Cellular Automata; Israeli and Goldenfeld on coarse-graining CA. Search for prior results on additive CA as Laurent polynomials, stabilizer dynamics, spacetime duality, exact transducer minimization, computational mechanics, causal states, CA observability, tensor network max-flow/min-cut, graph tensor asymptotic rank and network coding. Locate closest existing result before claiming novelty. Reproduce one published baseline under its actual conventions.

## Parallel work program

Coordinator assigns independent owners to lanes. Merge lanes if necessary. Give replication and criticism separate ownership. First integration point is a shared fixture for the three-site pair. Do not make simulation wait for literature review.

Lanes:

- **Source and theorem audit.** Maintain a claim ledger recording source, statement, assumptions, evidence, status and strongest objection. Check surprising new claims against actual documents. Locate work that already answers our questions.
- **Reference implementation.** Write minimal exact interpreter and independent tensor contraction implementation. Supply fixtures and conventions to all lanes. Verify local copy tensors where a cell fans out. Compare temporal and spatial gluing with direct simulation.
- **Matroids and stabilizers.** Implement packed GF(2) elimination and tripartite normal form counts. Derive symbolic formulas using polynomial shifts, intersections or gcds. Search for infinite families at ordinary times and on open intervals.
- **Geometry and bounds.** Verify flat cancellation and tripod formula. Produce checkable restriction, decomposition or inequality for each interesting case. For nonlinear tensors seek local projections onto known resources, including block restrictions across copies. A successful restriction gives a lower bound. Failure of a search proves little.
- **Nonlinear dynamics.** Screen Rules 30 and 110 alongside 90, 102, 150, 170, identity 204 and constant 0. Then enumerate all 256 elementary rules where feasible. Search for matched pairs. Do not equate universality with a high score or a short random trajectory with a theorem.
- **Operational transducers.** Build an exact causal benchmark and compare it with static invariants. Analyze observer and actuator placement as a second task.
- **Adversarial replication.** Independently derive smallest witnesses, challenge boundary choices, search for cheaper protocols, test whether a conventional invariant explains everything, minimize counterexamples. Report directly to coordinator.
- **Synthesis.** Preserve negative results and contradictions. Select one general theorem target and one measurable implementation target after the first round. Allocate further work by expected information gained.

## Experiment A — finite ring atlas

Use synchronous finite binary radius-one rules with `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`.

Start with N = 3, 6, 9 and t = 1 through N, exact where feasible. Use all three contiguous nearly equal blocks, then unequal blocks and output offsets. Include N near 3t, times `2^k +/- 1`, nonpowers, pre-wraparound `N > 3t` and several aspect ratios. For linear rules scale far beyond enumeration using packed algebra. Record binary popcount of time and factorization of the shift polynomial. Compare controls with the same aspect ratio and comparable light cones.

For each case record output image size, preimage multiplicities, output entropy for independent uniform inputs, party cut ranks and normalized squared singular spectra, classical block entropy profiles, exact g and e where justified, and certified cost intervals. Compute contiguous matrix product operator bond dimensions as a separate baseline. For a fixed open chain ordering exact minimal bond dimensions follow from the corresponding flattening ranks. A new invariant cannot improve that optimum for that same task.

Normalize graph tensor by `2^(-N/2)` for entropies. Enumerate the `2^N` input rows as sparse coordinates, avoiding dense `4^N` allocation. Estimate memory before materializing any cut. Use exact rational or integer methods on small cases. Modular ranks provide lower bounds on rational rank, and numerical SVD needs tolerance sweeps. Never silently turn estimates into certificates.

Match cut profiles before comparing geometry. Increase control set in stages from party ranks, to full party spectra, to classical statistics, to optimized frame and finer ports. Publish smallest surviving pair and first additional statistic that separates it. A local invertible equivalence rules out a restriction-monotone separation.

## Experiment B — an open spacetime transducer

Take w internal cells for h steps. Inputs are the w initial bits and two exogenous neighbor bits per step. Outputs are the w final bits and both internal endpoint traces at times 0 through h-1. State all time indices. Tensor is indicator of consistent input-output relation. When joining adjacent rectangles, identify each outgoing trace with corresponding incoming trace of neighbor. Sum over internal labels. Test against whole rectangle, including h=1 and w=1. Synchronous evolution makes internal history unique with exterior fixed. Investigate reachability when an exterior is itself a CA.

Compare three partitions chosen in advance, such as left wall, right wall and both time faces together, then split time faces to obtain four parties. Vary aspect ratio, crop light cones, move boundary. Test whether a distinction survives when same block sits inside different environments.

Exact memory benchmark: fix initial state to zero first, then vary it. Each step reads two external bits and emits two endpoint bits after updating. Decide separately whether final interior must be returned. For a fixed horizon, group reachable states at each time by equality of their residual functions on every possible future boundary stream. Compute backward signatures from terminal output, then ordered tuples of immediate output and successor class for four inputs. Retain reachable states only. With a free clock and layer-specific transitions, ceiling log2 of maximum class count is exact worst-case persistent bit cost. Supply quotient machine and distinguishing suffixes. Compare with retaining all w bits, linear observability rank, ordinary time-cut matrix rank, and caching repeated boundary queries. Count transition-table storage and runtime separately. Changing output timing changes the task.

For a simple second task, give Alice and Bob the two halves of an initial light cone. Alice sends one deterministic message and Bob predicts the apex. Exact message count is number of distinct rows of truth table. Compare log row count with log rank and with multipartite quantities on a declared grouping. Prove any bridge between models before using a tensor bound on a causal protocol.

## Experiment C — observing and controlling a region

For linear update `x' = Ax + Bu` and sensors C, compute observability rows `C A^j` and reachability columns `A^j B` over GF(2). Compare individual independent spacetime observations with grouped sensor locations that incur one charge for a whole trace. Solve small grouped instances exactly before evaluating greedy selection. For nonlinear rules compare exact indistinguishability classes under passive observation and active probing. Ask how many interventions or sensors suffice to identify hidden initial state or force one output at a deadline. Use exhaustive small cases and explicit policies. Compare with entropy, cut profiles and g. A causal gain requires a measured improvement or proof.

## Experiment D — replacement under composition

Find blocks with same proposed summary and compare them after gluing to identical neighbors. Seek minimal counterexample to sufficiency. Test exact coarse-graining maps satisfying `P F^k = G P` on all configurations in a stated domain, with P nonconstant and retaining a specified observable. Check whether cheaper representation remains cheaper after accounting for interface maps. Separate exact, distributional and approximate claims. For approximate replacement report error metric, input law, horizon and accumulation under reuse.

## How to decide what matters

Prioritize:

1. A theorem or counterexample showing precisely when all cut information misses an operational cost. A proof of collapse for a broad family is valuable.
2. A robust family beyond the tuned three-cell construction, or proof that chosen symmetries eliminate the effect. Seek a nonlinear example with verifiable certificate.
3. A useful simulator, observer or controller improvement at fixed correctness, including preprocessing and memory costs. Test on held-out rules and sizes. Compare proposed geometry with simply using g and best conventional baseline.
4. An atlas only if it exposes a reproducible phenomenon motivating a concrete conjecture.

Never rank rules by a vague scalar called complexity. A shift can be expensive in a fixed frame and trivial in a moving one. A single counterexample can settle a universal claim. A fit to small sizes cannot establish an exponent. If a metric is algebraically determined by the baseline, stop benchmarking it as an independent predictor.

## Execution and handoff

Use shared repository with one integration owner, isolated branches/directories, deterministic seeds and bounded resource use. Establish small CPU-only test target before scaling. Respect available compute and storage. Checkpoint each completed round. Avoid waiting on blocked agents when independent tasks remain.

Round 1: deliver integer witness, three independent checks of conventions, source audit, and smallest causal quotient. Have a skeptic reproduce from definitions. Round 2: report matched-pair search and frame ablation, linear scaling data, one open-boundary replication, best failed conjecture with counterexample. Later rounds attack most consequential unresolved step; split proof and disproof. After two rounds without progress on a branch, record obstruction and redirect. Do not multiply agents doing same search.

Maintain README.md, sources.md, claims.tsv, experiments/, proofs/, tests/, data/ and report.md. Include commands for quick reproduction and full run, machine-readable parameters, hashes, resource logs and checker for each central certificate. Label proved, independently reproduced, numerically supported, conjectural and refuted claims separately.

End report with strongest defensible one-sentence answer, a worked example, most damaging counterexample, precise allowed operations, and next experiment most likely to change answer. If only surviving result concerns static tensor conversion, say exactly that. If causal application survives, show actual machine or protocol.
