# R1 — Contextual Boundary Lab (Wave 4)

*Research-worker note, Wave 4. Timeboxed pass; exact code/tests/results only, no commit. No novelty is claimed for the standard finite objects, for the OCB process/protocol, for Mermin's square, or for the pinching/conditional-expectation retraction; the lab supplies exact finite computations, a tested embedding/forgetting boundary, and a primary-source ledger.*

**Evidence tags.** **[P]** primary text read in this pass (specific equations/pages stated); **[W2]/[W3]** Wave-2/Wave-3 internal note read in this pass with primary trail inherited; **[D]** derived/verified here by exact computation or proof; **[OPEN]** unresolved.

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question (`DIRECTION.md`).** What must a causal fabric possess for coherent, extended, generative computation, and which structures are compatible with local computational relationships? The immediate question is where the classical definite history/possibility fabric sits relative to two non-classical boundaries: (A) compatible local sections with no global Boolean section (contextuality), and (B) a global operator process with no definite-order decomposition (causal nonseparability). The lab also tests the proposed diagonal embedding/pinching relation between them.
2. **Alternatives, assumptions, competing formulations.** (i) Classical definite possibility fabric `(E,C)` as the whole ontology; (ii) acyclic/join-tree relational compatibility as positive control; (iii) contextual empirical models with local sections on a cover and `Γ=∅` (parity triangle, Mermin square); (iv) finite bipartite process matrices and the OCB causal-inequality witness; (v) diagonal pinching `Π` and embedding `E` with a chosen pointer basis and declared laboratory partition. No global clock, metric, dimension, graph topology or physical lift is assumed. Process matrices here are an operational finite-dimensional model with declared local laboratories, not a spacetime/gravity theory.
3. **What counts as advance, boundary, failure.** Advance: one exact lab containing classical fabrics, two contextual empty-section models, a stochastic diagonal no-go, and an exact OCB operator witness with the diagonal shadow's change of causal status and game value. Boundary: parity/Mermin clear only finitely (arity 3 and 6); diagonal pinching cannot repair empty sections and forgets causal nonseparability; the embedding is non-canonical (pointer basis) and non-functorial under channel composition. Failure would be claiming that the diagonal classical shadow is still nonseparable, that contextuality implies indefinite causal order, or that process-matrix validity is checked by normalization alone without positivity/allowed-term structure.
4. **Proxy avoidance.** The deliverable is not a count of models or tests. The load-bearing items are the exact global-section counts (`4,4,24,0,0`), obstruction arities (`3,6`), the exact process values (`(2+√2)/4 > 3/4` vs pinched `(4+√2)/8 ≤ 3/4`), and the exact failure of functoriality/non-injectivity of `Π`.
5. **Unresolved / redirection.** No generativity predicate is defined here. The operator-valued/unbounded and pure-state boundaries of Wave-3 T4 remain open. Whether contextuality and indefinite order can be unified in one presheaf of operator-valued contexts remains `[OPEN]`; this lab only separates Axes A and B and tests the declared diagonal map.

## 1. What the lab computes

Location: `experiments/computation_as_spacetime/wave4/R1_contextual_boundary/`.

- `experiment.py`: exact SymPy computation over `Q` and `Q(√2)`; writes `results.json`.
- `tests/test_r1_contextual_boundary.py`: 12 stdlib `unittest` checks, including recomputation.
- `README.md`: run instructions and summary.
- `results.json`: full exact tables.

Run from repo root:

```bash
python3 experiments/computation_as_spacetime/wave4/R1_contextual_boundary/experiment.py
python3 -m unittest experiments/computation_as_spacetime/wave4/R1_contextual_boundary/tests/test_r1_contextual_boundary.py -v
```

Exact runtimes in this pass: experiment ≈3.3 s; tests 12/12 pass in ≈3.1 s.

### 1.1 Classical definite possibility fabrics and acyclic positive control

- `definite_chain`: downsets of `a<b<c` — 4 configurations, unique maximal `{a,b,c}`, union- and intersection-closed, no conflict.
- `branching_conflict`: `C={∅,{a},{a,b},{a,c}}` — 4 configurations, 2 maximal, b and c conflict, `b` and `c` each appear in a configuration, not all events co-occur. This is a nonempty possibility fabric with alternative histories, not an empty-section model.
- `join_tree_acyclic_control`: cliques `ABC` (all distinct), `BCD` (b≠c,c≠d), `CDE` (c≠d,d≠e), join tree Q1—Q2—Q3 with separators `{B,C}`, `{C,D}`. Local section counts `[6,12,12]`, pairwise projections agree, every local section extends, global sections = **24**, GYO α-acyclic = true, `|J_1|=243`, `|J_2|=24`, `decomposable_level=2`. This reproduces the load-bearing L4 join-tree counts.
  - Local cross-check note: our independent primal graph includes all seven edges `AB,AC,BC,BD,CD,CE,DE` (Q3 contains `d≠e`), giving primal cycle rank `7−5+1=3`. L4's stored value `2` appears to come from a 6-edge list omitting `DE`; the L4 load-bearing values (24, `J_1=243`, `J_2=24`, treewidth 2) are unaffected.

### 1.2 Contextual models with empty global Boolean section

- **Parity triangle:** variables `x,y,z∈{0,1}`; factors `x⊕y=0`, `y⊕z=0`, `x⊕z=1`. Each factor has 2 local sections; every pair agrees on the shared singleton (`{0,1}`), so pairwise projection agreement holds. Global sections = **0**; `every_local_section_extends=false`; GF(2) coefficient rank 2, augmented rank 3; unique minimal unsatisfiable context subset = all 3 contexts; non-Helly/cyclic; primal cycle rank 1; local support box size 8 vs 0 global sections.
- **Mermin square:** nine ±1 observables in six ternary contexts (three rows with product +1; columns with products +1,+1,−1). This is Mermin's six product constraints [P: Mermin 1990, Eqs. (4), pp. 3374–3375], with row/column operator product signs +I for all rows and first two columns, −I for the third column. Every context has 4 sections; every single observable appears in exactly 2 contexts and has full marginal `{+1,−1}`; pairwise projection agreement holds. Global sections = **0**; `every_local_section_extends=false`; GF(2) coefficient rank 5, augmented rank 6; unique minimal unsatisfiable context subset = all 6 contexts; local support box size 512 vs 0 global; α-acyclic false.

This gives an exact finite separation of type-I satisfiability obstructions: pairwise consistency is necessary but not sufficient; the parity obstruction closes at arity 3, the Mermin obstruction requires all 6 contexts (though each single-variable overlap is trivially consistent).

### 1.3 Stochastic parity obstruction on the diagonal sector

The parity local pair marginals—uniform on `{00,11}` for XY, uniform on `{00,11}` for YZ, uniform on `{01,10}` for XZ—are no-signalling-compatible on singleton overlaps. The exact rational system (12 marginal equations + normalization) has coefficient rank **7**, augmented rank **7**, one free parameter `t`, and signed solutions, but nonnegativity forces `t ≥ 1/2` and `t ≤ 0`: **no nonnegative joint distribution exists**. Thus the diagonal stochastic sector cannot repair the empty Boolean section (cross-check of L4 §2.1).

### 1.4 OCB process matrix: exact validity and causal-inequality violation

OCB process [P: OCB arXiv:1105.4464v3, Eq. (7), p. 5]:

```
W_OCB = 1/4 [ I^{A1A2B1B2} + (1/√2)( Z^{A2} Z^{B1} + Z^{A1} X^{B1} Z^{B2} ) ]
```

with `A1,A2,B1,B2` two-level systems. Verified exactly:

- `Tr W_OCB = 4 = d_{A2} d_{B1}` (OCB Eq. (5) trace condition).
- Hermitian; `T1=Z^{A2}Z^{B1}`, `T2=Z^{A1}X^{B1}Z^{B2}` satisfy `T1²=T2²=I` and `T1T2+T2T1=0`. Hence `U=(T1+T2)/√2` is a Hermitian unitary and `P_+=(I+U)/2` is a projection of trace 8; `W_OCB=P_+/2 ≥ 0`, with eigenvalues 0 (mult. 8) and 1/2 (mult. 8). This is an exact PSD certificate, not a numerical eigenvalue check.
- Pauli expansion contains no forbidden OCB Hilbert–Schmidt terms; nonzero terms are identity, `A2B1` (A≼B allowed) and `A1B1B2` (B≼A allowed). By OCB Appendix §.3 this is exactly the allowed form whose contractions with all local CPTP maps give 1; two CPTP maps (measure-and-prepare and identity channel) are additionally checked directly to give 1.
- OCB protocol (Appendix §.5, Eqs. (20)–(27)): all 32 outcome probabilities sum to 1. `P(x=b|b'=0) = P(y=a|b'=1) = 1/2 + √2/4`, hence `p_succ = (2+√2)/4 = 0.853553... > 3/4`. Exact violation margin `(√2−1)/4 = 0.103553...`.

Since every causally separable (definite-order, possibly probabilistic mixture) process satisfies the causal inequality `p_succ ≤ 3/4` (OCB Eqs. (1)–(2), (6), Appendix §.1), `W_OCB` is causally nonseparable by an exact causal-inequality witness. No separate SDP causal witness is needed for this claim.

### 1.5 Diagonal embedding/pinching relation: exact test

Let `E` embed a classical probability vector/deterministic history into a diagonal density/process operator in a fixed product pointer basis, and let `Π` pinch to the diagonal (conditional expectation/CPTP readout; Wave-3 T8 Prop. 1 [W3]).

Verified exactly:

1. **Retraction on diagonal sector:** `Π(E(p))=p` for rational `p` and for deterministic histories; `Π²=Π`; `Π(W_OCB)=W_pinch`.
2. **Non-injectivity:** `W_OCB ≠ W_pinch`, yet `Π(W_OCB)=Π(W_pinch)=W_pinch`. Coherences are not determined by the diagonal shadow; `W_OCB` has nonzero off-diagonal entries while `W_pinch` is diagonal.
3. **Pinched operator:** `W_pinch = 1/4[I + (1/√2) Z^{A2}Z^{B1}]`. Trace 4; diagonal; no forbidden terms; only non-identity term is `A2B1`; hence valid and in the causally ordered cone A≼B. Under the same OCB protocol, `P(x=b|b'=0)=1/2`, `P(y=a|b'=1)=1/2+√2/4`, so `p_succ=(4+√2)/8 = 0.676777... ≤ 3/4`. The diagonal shadow is causally ordered and no longer violates the causal inequality.
4. **Not a functor on channel composition:** with `H=(X+Z)/√2`, `ρ=|0><0|`, `H²=I`, direct composition then pinching gives `Π(H H ρ H H)=|0><0|`, while pinching between the two Hadamards gives `Π(H Π(H ρ H) H)=I/2`. So `Π` is a retraction on the diagonal sector and compatible with restrictions of process tables in the declared basis, but not a functor on the full channel category (qualification in T8 Prop. 1(4) is sharpened to an exact finite witness).
5. **Image boundary:** the diagonal embedding has as its domain nonempty global sections (4, 4, 24 for the classical controls; 0 for parity/Mermin). Contextual models lie outside its image; the stochastic parity no-go shows even the convex/diagonal stochastic extension has empty image. The OCB operator shows the opposite boundary: a global operator section exists (`W_OCB ≥ 0`), while no definite-order decomposition exists; `Π` produces a causally ordered diagonal process.

### 1.6 Exact invariant differences (summary)

| Object | Global section / operator | Order / decomposition | Exact invariant | Diagonal shadow |
|---|---|---|---|---|
| `definite_chain` | 4 configurations | definite chain | unique maximal; union/intersection closed | 4 diagonal rank-one images |
| `branching_conflict` | 4 configurations | definite root + conflict | 2 maximal; b/c conflict; nonempty | 4 images |
| `join_tree_control` | 24 sections | 2-decomposable | `|J_1|=243`, `|J_2|=24`; α-acyclic | 24 images |
| `parity_triangle` | 0 Boolean sections | pairwise consistent only | GF(2) rank 2/3; MUS arity 3 | no image; no nonnegative diagonal joint |
| `mermin_square` | 0 Boolean sections | pairwise consistent; 6-context parity | GF(2) rank 5/6; MUS arity 6; box 512 | no image |
| `W_OCB` | valid global operator | causally nonseparable | `p_succ=(2+√2)/4 > 3/4`; eigenvalues 0×8, 1/2×8 | `W_pinch` ordered A≼B, `p_succ=(4+√2)/8`, no violation |

There is no single scalar ordering these models: Boolean section existence, causal-order decomposability, GF(2) rank defect, obstruction arity and process-matrix game value are inequivalent invariants.

## 2. Primary-source and internal evidence ledger

1. **[P]** O. Oreshkov, F. Costa, Č. Brukner, "Quantum correlations with no causal order," *Nature Communications* **3**, 1092 (2012); arXiv:1105.4464v3. Read HTML in this pass: causal inequality Eqs. (1)–(2), process probability and definition Eqs. (3)–(5), causal separability Eq. (6), OCB process Eq. (7), value Eq. (8); Appendix §.1 derivation, §.3 allowed Hilbert–Schmidt terms, §.5 protocol Eqs. (20)–(27), §.6 classical limit. URL: https://arxiv.org/abs/1105.4464. Used for exact process, protocol, allowed-term validity and causal bound.
2. **[P]** N. D. Mermin, "Simple unified form for the major no-hidden-variables theorems," *Physical Review Letters* **65**(27), 3373–3376 (1990); DOI 10.1103/PhysRevLett.65.3373. Read full 4-page PDF in this pass: Peres nine-operator construction, six constraints Eq. (4), pp. 3374–3375; product of left sides +1 vs right sides −1. URL: https://cpb-us-e1.wpmucdn.com/blog.umd.edu/dist/0/196/files/2015/10/Mermin1990-2jvtdbh.pdf. Used for the Mermin square sign pattern (rows +,+,+; columns +,+,−).
3. **[P abstract / W2 primary]** S. Abramsky, A. Brandenburger, "The sheaf-theoretic structure of non-locality and contextuality," *New Journal of Physics* **13**, 113036 (2011); arXiv:1102.0264v7. Abstract read this pass (contextuality/non-locality as obstructions to global sections; maximal contextuality = no global sections in support); detailed sections inherited from Wave-2 L4/T4 primary reads (Theorem 8.1, Prop. 3.1). URL: https://arxiv.org/abs/1102.0264.
4. **[W2]** Wave-2 L4 `L4_compatibility_obstructions.md` and `experiments/computation_as_spacetime/wave2/L4_compatibility/`: parity-triangle pairwise/no-global-section construction, stochastic parity exact signed-vs-nonnegative distinction, join-tree positive control and closure profile. Reused and independently recomputed here; primal-edge note in §1.1.
5. **[W3]** Wave-3 T8 `T8_quantum_observer_generativity.md` §2.2 Prop. 1: diagonal embedding `E`, pinching `Π`, `Π∘E=id`, non-injectivity, and non-functoriality qualification; Wave-3 T4 finite-witness/operator-section boundary context.
6. **[D]** All exact numbers in `results.json` and tests: the five classical global-section counts; parity/Mermin GF(2) ranks and MUS arities; stochastic parity rank/bounds; OCB PSD projection identities, Pauli expansion, 32 protocol probabilities and exact values; pinching retraction, non-injectivity, pinched game value, and Hadamard non-functoriality.

**Novelty check (done before drafting).** The finite parity and Mermin support models, the OCB process/protocol, and the diagonal pinching/conditional-expectation retraction are standard. No priority or novelty claim is made. The lab's contribution is an exact, tested packaging of the classical-definite / empty-Boolean-section / causal-nonseparability / pinching boundaries, including the explicit `(2+√2)/4 → (4+√2)/8` drop and non-functoriality witness.

## 3. Limits and residual risks

- All objects are finite and small; results are relative to declared factorizations, pointer bases and laboratory partitions.
- Process-matrix validity is certified by exact PSD plus OCB's allowed Hilbert–Schmidt term characterization (and spot CPTP checks), not by an exhaustive SDP over all CPTP maps; the allowed-term equivalence is quoted from OCB Appendix §.3 [P] and is the standard exact criterion.
- Mermin's model is encoded as six abstract ±1 product constraints; the operator realization is standard (Mermin 1990) and not re-verified inside the lab code beyond the sign pattern.
- `Π` depends on the chosen product pointer basis; pinching in a different basis gives a different diagonal shadow. The non-injectivity and functoriality failures are established for the stated computational basis, not as basis-independent claims.
- No claim is made about infinite-dimensional operator algebras, pure-state sections, unbounded operators, or physical/quantum-gravity interpretations.
- The join-tree primal cycle rank differs from L4's stored value because of the missing `DE` edge noted in §1.1; this is not load-bearing for the lab's conclusions.
- No generativity predicate is defined; no claim that either contextuality or causal nonseparability is necessary for sustained computation.

## 4. Manifest

- **Created:** `experiments/computation_as_spacetime/wave4/R1_contextual_boundary/experiment.py`, `results.json`, `README.md`, `tests/test_r1_contextual_boundary.py`; this note `notes/computation_as_spacetime/wave4/R1_contextual_boundary.md`.
- **Modified:** no other files; no commit.
- **Validation:** `python3 experiment.py` (exact, writes results.json); `python3 -m unittest ... -v` (12/12 pass).
- **Timebox:** completed within the strict 22-minute lane; no staged files.
