# What does it cost to realize a pattern of dependence?

> **Latest update:** Round 7/7B are synthesized in **`report_round7.md`**: clock-free interaction/interface realization, exact explicit-clock cost relations, async protocol/observation/control semantics, Lean cores, and compressed spacetime prediction for additive/affine and 66–74 nonlinear structural classes with explicit hardness boundaries. The goal contract is tracked in `GOALS.md`, `GOAL_SPEC.md`, `ASSUMPTIONS.md`, `COUNTEREXAMPLES.md`, `REFINEMENT.md`, `STATUS.md`, and `mission_queue*.json`.
>
> Round 6 frontier results remain in **`report_round6.md`**.: time-invariant vs free-clock contextual quotient (unbounded additive bit gap, tight characterization), partial/feedback lower-bound split, exact unary predictor + query/communication lower bounds, general port-partition cut/CP theorem, polynomial additive-CA grammar compression with query costs, library NP-hardness reductions, cascade error theory, and an unbounded causal-state vs 2-state-generator separation.
>
> Round 5/5B remain in **`report_round5.md`**.: exact amortized threshold formulas and convention sensitivity, temporally correlated boundary-process witnesses, grammar/DAG compression benchmarks and exact incompressibility distributions, plus ten secondary nodes (predictors, port partitions, approximation, unknown environments, lower bounds, causal/stochastic, library caching, grammar inference). Twenty agents ran in two concurrent waves and completed with 616 passing tests; no universal amortization/compression winner survives full accounting.
>
> Round 4 remains in **`report_round4.md`**.: for any intrinsic/behavior-defined replacement class, identical environment-restricted response implies identical minimum cost (proved, Lean-checked); quotient-of-source cost can differ under partial observation/don’t-care and has a genuine coupled CA witness (Rule 6, 2→1 bits) subject to interface accounting; h≥2 response-matched scans find 0 cost differences; constrained tensor rank is strictly harder and often NP-hard; operational full-state storage wins all 8,288/8,288 streaming rows once tables are counted. The Round-3 account remains in **`report_round3.md`**. Its main result is a task-relative collapse: deterministic finite-state contextual quotient = relative Moore/Myhill–Nerode minimization; linear context = restricted observability/Hankel rank; unrestricted linear tensor replacement rank = `rank(W T|_U)`. Context dependence produces real ordering reversals under observation/input/feedback restrictions, but no demonstrated operational advantage survives full interface/storage accounting, and the cut-matched CA witnesses are separated by conventional output behavior.

**Round 1–2 scientific account.** Status labels follow `claims.tsv`: proved, independently reproduced, numerically supported, conjectural, refuted. “Proved” in this report means proved under the stated assumptions and allowed operations; externally cited theorems are identified as such.

## 1. Scope and allowed operations

The object is a finite region of spacetime regarded as a transducer: its interior is discarded and only the exact boundary relation on declared ports is retained. Three questions were kept separate:

- **Structure:** which dependencies are present and which transformations preserve them?
- **Cost:** under specified free operations, what resource must every realization consume?
- **Use:** does the invariant improve a concrete prediction, simulation, observation or control decision over a strong baseline?

The calibration uses complex tensor amplitudes and Boolean dynamics over GF(2). Its static free operations are arbitrary invertible local linear maps on the three declared parties, possibly followed by restrictions (local linear maps that need not be invertible). This is **not** a causal wiring model and need not respect time. Output translations/reflections, nearest-neighbor wiring charges, observer access to past and future, and classical probabilities are kept as separate models. No claim here is a physical-energy bound or a lower bound on running a cellular automaton.

## 2. The calibration, exactly

On the 3-cell periodic ring with party \(A=(x_0,y_0)\), \(B=(x_1,y_1)\), \(C=(x_2,y_2)\):

| rule | static normal form | exact tensor rank | \(g\) | \(e_{AB}=e_{BC}=e_{CA}\) | party cuts | output entropy |
|---|---|---:|---:|---:|---|---:|
| 170 | triangle of three equality pairs / \(M_2\) | 7 | 0 | 1 | flat rank 4, \(1/4^4\) | 3 bits |
| 102 | locally CNOT-equivalent to Rule 170 / \(M_2\) | 7 | 0 | 1 | flat rank 4, \(1/4^4\) | 2 bits |
| 90 | \(4\,\Delta_4=4\,G^{\otimes 2}\) | 4 | 2 | 0 | flat rank 4, \(1/4^4\) | 2 bits |

Here \(G=|000\rangle+|111\rangle\) and \(\Delta_4=\sum_{q\in\{0,1\}^2}|q,q,q\rangle\). With unnormalized integer Hadamards, the Rule-90 local map (XOR, Hadamard on each input bit, diagonal sign gate at one party) equals **exactly** \(4\Delta_4\), including the scalar. All three party cuts have Gram matrix \(2I_4\), four equal nonzero squared Schmidt coefficients \(1/4\), and entropy 2 bits; this was checked by exact integer/Fraction arithmetic in two independent implementations and by the supplied `seed.py`.

This is an **ordered structural fact**, not just a matching entropy profile:
- At \(t=1\), Rule 90 has exact tensor rank 4 (flattening lower bound 4 plus an explicit 4-term protocol). Rule 102/170 is locally equivalent to the \(2\times2\) matrix-multiplication tensor \(M_2\); its explicit Strassen 7-term decomposition was verified exactly, and its exact rank is 7 (Winograd 1971), border rank 7 (Landsberg 2006), and asymptotic rank \(2^\omega\). The exact-rank lower bounds are external literature inputs, not re-proved in Lean.
- On the six ungrouped legs, all six single-leg cuts are rank-2 flat for all three rules. Across all 31 bipartitions, Rules 90 and 102 have the same **unlabeled** multiset (6 rank-2, 19 rank-4, 6 rank-8) but differ on six **labeled** 3-vs-3 cuts; the smallest witness is \(\{x_0,y_0,x_1\}\), rank 8 for Rule 90 versus 4 for Rule 102. Thus “every cut looks identical” is true only for the declared three-party grouping, not for all leg bipartitions.

For \(t=2^k\), \(N=3t\), over GF(2) the \(t\)-step maps are
\[
F_{170}^t=S^t,\qquad F_{102}^t=I+S^t,\qquad F_{90}^t=S^{-t}+S^t,
\]
with \(S^{3t}=I\) and \(F_{90}^t=S^tF_{102}^t\). Each residue modulo \(t\) is an independent 3-site copy. After grouping each block of \(t\) cells into a party, every party cut has rank \(4^t=2^{2t}\) with flat squared spectrum \(4^{-t}\), and entropy \(2t\) bits; Rules 90 and 102 have output entropy \(2t\). Rule 90 is \(2t\) GHZ triples; Rule 102 is \(t\) triangles, i.e. \(M_2^{\otimes t}=M_{2^t}\) up to local relabeling.

The many-copy comparison is therefore \(2t\) shared GHZ bits versus \(\log_2\operatorname{rank}(M_{2^t})\), with asymptotic rate \(2\) versus \(\omega\). At finite \(t\), the Alder–Strassen bound gives
\(\operatorname{rank}(M_{2^t})\ge 2\cdot4^t-1\), so the fixed-lab separation is strict for every finite \(t\) conditional on that standard theorem; exact, border and asymptotic ranks must not be interchanged. The source audit found that the OpenAI matrix-multiplication release **claims** \(\omega=9/4\) and has independent expositions of the upper bound, but **no independent verification of the lower bound was found**; its Lean formalization is partial and not human-checked against the paper. All \(9/4\)-specific numeric statements in this report are therefore conditional on that unverified preprint claim. Parameterized by \(\omega\), the statement remains \(2\) versus \(\omega\).

## 3. The separation is frame- and port-bundling-dependent

This is the central negative result.

**Free output translations/reflections collapse the tuned power-of-two difference.** Because \(F_{90}^t=S^tF_{102}^t\), allowing output translations at zero cost makes Rules 90 and 102 equivalent; both reach exact shared-diagonal price \(2t\), and their dihedral frame orbits coincide for \(t=1,2,4,8,16\). Rule 170 reaches the product frame at zero cost. The worst frames remain locally equivalent to \(t\) copies of \(M_2\). Charging the shift repairs the fixed-frame accounting, but the charge is model-dependent:
- nearest-neighbor wire-hop total \(C_{\mathrm{hop}}=3t^2\), boundary crossings \(C_{\mathrm{cut}}=3t\), light-cone depth \(D_{\mathrm{lb}}=t\), and exact translation SWAP count \(C_{\mathrm{swap}}=2t^2\) for the block shift are explicit;
- these are distinct resource units, not interchangeable with log-rank bits; no physical exchange rate is claimed.

**Observer access changes the apparent structure.** Static three-party grouping distinguishes Rule 90 (\(g=2t\)) from Rule 102/170 (\(e=t\) per edge) but identifies 102 with 170. Two-party past|future access identifies 90 with 102 (same map rank) and separates 170 (full rank \(3t\)). Six separate boundary registers distinguish all three at small \(t\) only with labeled access; the unlabeled profile up to register permutation coincides for 90/102 at \(t=1,\dots,4\).

**The smallest connected dihedral-robust witness is finite and conditional.** At \(N=9,t=3\), both Rules 90 and 102 have a single connected 18-vertex original dependency graph (no repeated 3-cell components). Over all 18 dihedral output frames:
- Rule 90 reaches its minimum at frame \((0,4)\) with \(g=2,e=(1,1,1)\), \(\log_2\) party-cut rank 4 (actual flattening rank 16). Its normal form is \(\Delta_4\otimes M_2\), with an explicit 28-term decomposition; under Alder–Strassen its exact tensor rank is 28, so exact log-rank cost \(\log_2 28=4.80735\).
- Rule 102 has all three cut log-ranks equal to 6 in every frame; its minimum is the GHZ frame \((1,1)\) with \(g=6,e=0\), exact rank \(64=2^6\).
- Hence the exact dihedral gap is \(\log_2(64/28)=\log_2(16/7)=1.192645\) bits. Even without the Alder–Strassen lower-bound theorem, the explicit 28-term upper construction and Rule 102's flattening lower bound 64 certify the same gap.

This witness survives **all dihedral frames** and all 1680 assignments of output bits into the three declared party blocks (where the exact gap shrinks to 1 bit conditional on Alder–Strassen; fixed lab gives a certified gap \(\ge\log_2 127-6=0.988685\) bits conditional on Alder–Strassen). But it fails the stronger tests:
1. **Arbitrary port rebundling refutes invariance.** Residue-orbit bundling \(\{0,3,6\},\{1,4,7\},\{2,5,8\}\) makes both rules optimize to \([6,6]\); another bundling \(\{0,4,8\},\{1,5,6\},\{2,3,7\}\) reverses the ordering. The gap is relative to the declared contiguous block grouping, not a bare dependency-graph invariant.
2. **It is not algebraically irreducible.** Under local Clifford/invertible equivalence, Rule 90 at frame \((0,4)\) decomposes as Rule 90 at \(t=1\) \(\otimes M_2\) \(\otimes\) local \(|0\rangle^2\); the other frames similarly decompose into bounded \(t=1\) GHZ/EPR/local factors. Connectivity of the original cell-dependency graph is therefore only a narrow graph-theoretic sense of “nonfactorized.”
3. **Charged one-shot wiring favors the lab frame** under 1:1 additive accounting conventions, so the moving-frame advantage is not an immediate operational gain.

No extensive family of certified gaps beyond repeated bounded factors was found. The ring scan found connected certified dihedral gaps only at isolated \(t=3,7,13\) under elementary rank bounds; even \(t=2^a m\) factorizes into repeated size-\(6m\) blocks, and odd \(t\) instances remain decomposable under local invertibles.

## 4. Structure: matroids, stabilizers and ordinary times

For a binary support code \(C\le\mathrm{GF}(2)^n\), \(\dim C=k\), the exact flattening identity
\[
\log_2\operatorname{rank}(T_{C,U\mid V})
 =\dim\operatorname{proj}_U C+\dim\operatorname{proj}_V C-k
 =\lambda_M(U)
\]
was proved by coset grouping and tests all 16 subspaces of \(\mathrm{GF}(2)^3\) and all 67 of \(\mathrm{GF}(2)^4\), including flat-spectrum certificates. This is the represented-matroid connectivity function; the support code is binary while flattening ranks are over C/Q. For graph tensors the observation rows are \([I;F]\). General Shannon entropy need not be a matroid rank.

For pure tripartite stabilizer states, with the full binary stabilizer space \(L\) and \(g=\dim L-\dim(\hat L_A+\hat L_B+\hat L_C)\), the normal-form counts are
\(e_{AB}=(s_A+s_B-s_C-g)/2\). Exhaustive verification covered all 135 tripartite 3-qubit Lagrangian spaces and 2295 spaces with party sizes \((2,1,1)\); reconstruction and random local-Clifford invariance were tested. The full labeled Pauli matroid determines \(L\), hence \(g\); party-block ranks alone do not (`GHZ^2` and the EPR triangle share all block ranks but have \(g=2\) versus \(0\)); naive inclusion-exclusion is identically \(\dim L\), while the three-way defect still equals \(g\).

Two corrections to naive scaling emerged:
- Periodic Rule 90 at ordinary times does **not** have \(g=2t\): \(t=5\) gives \(g=6\), \(t=7\) gives \(g=2\). An exact Toeplitz/kernel characterization was proved: with \(q_k=[k\text{ even and }k/2\text{ a submask of }t]\) and \(M=L^{-1}L^{T}\), \(g(t)=2\gamma(t)\) with \(\gamma(t)=\operatorname{nullity}_{\mathrm{GF}(2)}(I+M^3)\), \(e_{AB}=t-\gamma(t)\), \(s_A=s_B=s_C=2t\). Powers of two give \(\gamma=t\).
- The open interval breaks the symmetric cut ranks (border cuts are \(t\), not \(2t\) for Rule 102/170), showing that torus boundary conditions were doing real work.

## 5. Cost geometry and operational baselines

**Euclidean price is a negative control.** On EPR/GHZ normal forms it reduces exactly to
\[
H_{\mathrm{Euclid}}=\sum_{i<j}d_{ij}\frac{s_i+s_j-s_k}{2},
\]
so it is a function of party cut ranks and distances only and cannot distinguish Rules 90 and 102. The tripod expression \(2\sum e_{ij}+\frac83 g=s_A+s_B+s_C-\frac13g\) predicts \(6t\) versus \(16t/3\) (normalized to \(9t/4\) versus \(2t\)), but its \(8/3\) contact value is produced inside a proof by contradiction in the unverified matrix-multiplication preprint; it is not an unconditional price. Even granting it, on stabilizer triples it is an algebraic function of existing \((s_i,g)\): an obstruction/conditional lower bound, not a protocol, a new predictor beyond \(g\), or physical energy. The Euclidean leaf geometry gives half-perimeter 3 for the same unit-arm leaf distances, while the tripod has a branch point at distance 1 from each tip; pairwise distances alone do not select the functional.

**Use experiments.** Exact causal/operational baselines were implemented rather than replaced by a decorative metric:
- **Causal quotient (Experiment B):** spatial gluing passed 64/64 exact checks including \(w=1,h=1\). Backward residual-function signatures give the exact worst-case persistent-bit cost with a free clock/layer transition; e.g. Rule 110 \((w,h,0,\text{no final})\) needs 1 bit, Rule 90 \((3,2,0)\) needs 0 bits without final interior but 3 with it. Linear observability rank matched the quotient on 192/192 affine cases. Ordinary time-cut flattening rank was not tight (Rule 102: rank 8, 3-bit proxy, versus exact quotient 1 bit). Free-boundary quotients are sound worst-case upper bounds; ring exterior restrictions reduce reachable states (Rule 90 free 2 bits versus restricted 1 bit). Rules 1 vs 50 at \(w=2,h=1\) share chosen cut ranks \((3,3,7)\) but differ in split cuts (4 vs 5), and this survives small ring embeddings; it remains a static cut distinction only.
- **Alice/Bob apex prediction:** exact one-message count is the number \(D\) of distinct truth-table rows. Field rank is a proved lower bound (\(\operatorname{rank}_{\mathbb F}(M_f)\le D\)) but can be loose (Rule 30 \(h=1\): \(D=4\), rank 2). No bridge from stabilizer \(g/e\) or tensor prices to causal message cost was proved.
- **Observing/controlling (Experiment C):** grouped sensor traces are a subspace-cover problem, not a matroid on locations; explicit linear witnesses show greedy cost 3 versus exact 2, while greedy matched exact in all scanned CA cell-location passive cases. Same-dynamics sensor libraries with identical observable dimension/individual cost require 2 versus 3 grouped sensors, proving static entropy/\(g\) does not determine grouped cost. Nonlinear active probing and feedback give measured gains (Rule 29: 3 passive sensors versus 1 sensor + 1 intervention; Rule 9: 1 versus 3 interventions; Rule 30 forcing open-loop impossible versus 1 feedback intervention) in a small finite model. The advertised Rule 15 vs Rule 30 static-cut pair was corrected: Rule 15 is affine linear, not nonlinear, and conventional affineness/bijectivity already separates it.
- **Composition (Experiment D):** equal party ranks/spectra (`[2,2,2]`, Gram charpoly \(\lambda^2-8\lambda+8\)) do not guarantee equal composite cuts: the W-like \(T_1\) and GHZ-like \(T_2\) blocks separate after gluing to a parity neighbor (rank 3 versus 4 on \(AD|BE\)), while a copy neighbor hides the difference. The conventional 3-tangle already separates \(T_1,T_2\), and the smaller support-4 collision is a local-interface artifact. Exact coarse-graining \(PF^k=GP\): Rule 90 parity is exact and cheaper on the closed 3-ring (12 versus 32 table bits) but has **no** nontrivial exact trace-aware quotient when the block is opened and glued; Rule 45 shows distributional equality can hold without pointwise exactness, while Rules 30/54 accumulate error.
- **MPO baseline:** for linear rules contiguous MPO bond dimensions are exact flattening ranks. Rule 90 and 102 have identical MPO profiles, so MPO bond dimension cannot separate this calibration pair; that baseline is reported as an exact optimum for the same ordering, not beaten.

## 6. Source-audit boundary: classical versus conditional

**Classical/established:** BFG tripartite stabilizer normal form and count formulas (Theorems 3 and 5, qubits, full local ranks); Looi–Griffiths squarefree-qudit normal form; linear-code cut-rank/matroid connectivity; exact ranks \(4\) and \(7\), border rank \(7\), and asymptotic rank \(2^\omega\); the static asymptotic irreversibility gap \(2\) versus \(\omega\); Euclidean price reducing to cut ranks on EPR/GHZ normal forms.

**Preprint/conditional or unverified:** OpenAI Euclidean Theorem 1.1 (spectral prices and normalized mean width; revised Dec 10 2026 only for diversity citations; Lean family 379 covers a finite-dimensional CAT(0) chart, not the infinite-dimensional Hilbert case, and has not been human-checked); OpenAI matrix-multiplication lower bound \(\omega=9/4\) (upper bound independently exposited, lower bound not independently verified, Lean partial); tripod contact \(8/3\) (obtained inside a proof by contradiction, not unconditional). Arithmetic tensor geometry and adelic comparison were reviewed but are out of scope: no mixed-approximation model arises for a Boolean CA.

**Not implied:** generic CA complexity, a new matrix-multiplication algorithm, a CA runtime lower bound, or a causal/prediction advantage from tensor geometry.

## 7. Reproduction, artifacts and checks

From the repository root:
```bash
bash tools/reproduce.sh --quick   # seed, full pytest suite, Lean build, manifest hashes
bash tools/reproduce.sh --full    # also regenerates all lane data and checks manifests
```
Key locations: `seed.py`; `experiments/{reference,matroids,geometry,ring_atlas,transducer,observability,composition,adversarial,frames}/`; `proofs/lean/Geometry.lean`; `sources.md` and `sources/`; `claims.tsv`; `tests/`; `data/` manifests and SHA-256 records. `tools/build_claims.py` deterministically merges the lane claim ledgers into `claims.tsv`; `tools/verify_manifests.py` checks the ring-atlas and frames manifests. The merged suite includes independent exact implementations, 31-cut enumeration, all-256 small-ring enumeration, linear scaling to \(N=48\), exact causal quotients, exhaustive small sensor/coarse-graining scans, adversarial Round-2 replays, and Lean algebraic certificates.

## 8. Conclusions

**Strongest defensible one-sentence answer:** Under a fixed declared party partition and static local-invertible/restriction operations, cut-identical tensors can indeed require different shared-label ranks (Rule 90 rank 4 versus Rule 102 rank 7 at \(t=1\), with exact rank \(2t\) versus at least \(2\cdot4^t-1\) in the scaled family), but every audited separation is a static tensor-rank/frame effect that collapses or reverses under free dihedral relabeling or arbitrary port rebundling, and no causal, compositional, predictive, simulation or control advantage has been established.

**Worked example:** On the 3-ring, Rule 170 is the equality triangle (the \(2\times2\) matrix-multiplication tensor, rank 7); Rule 102 is locally CNOT-equivalent to it; Rule 90 maps under local invertibles with unnormalized Hadamards and a sign gate exactly to \(4\Delta_4\), two GHZ triples, rank 4. All three have identical three-party cut spectra (rank 4, \(1/4\) each, entropy 2 bits), and Rules 90 and 102 have identical uniform-input output distributions (uniform on even parity, entropy 2 bits), yet their static shared-label costs are 2 versus \(\log_2 7\) bits. The entire difference is moved by a cyclic output translation \(S^t\) at scale \(t=2^k\).

**Most damaging counterexample:** For the strongest finite dihedral-robust candidate \(N=9,t=3\) (gap at least \(\log_2(16/7)=1.193\) bits, exact conditional on Alder–Strassen), arbitrary port rebundling either collapses or reverses the gap, and local Clifford/invertible equivalence decomposes the witness into bounded \(t=1\) factors. Thus the port-bundling objection is not defeated; it is confirmed for every audited example, and the extensive irreducible family remains open.

**Precise allowed operations:** Static comparison = arbitrary invertible local maps on the declared three parties, with restrictions (arbitrary local linear maps) for obstruction direction; output dihedral relabeling and port rebundling are separately declared operations with separate costs. Causal/operational claims use explicit nearest-neighbor wiring charges, free-clock/layer causal quotients, grouped sensor traces, or explicit active/feedback policies, never silently mixed with tensor-rank bits.

**Next experiment most likely to change the answer:** Search for a genuinely bounded-factor-irreducible non-stabilizer (or open-boundary nonlinear) graph tensor with matched declared party cuts whose tensor-rank separation survives the full allowed port-relabeling group and is measurable in a concrete charged-wiring or causal-state task; simultaneously audit whether any non-stabilizer invariant separates the pair before tensor rank. A single such witness with an explicit protocol and lower bound would move the result from a static, partition-relative separation to a robust compositional/operational one.
